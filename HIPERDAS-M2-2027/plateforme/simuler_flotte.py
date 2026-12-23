#!/usr/bin/env python3
"""
Simulateur déterministe de flotte de smartphones volontaires (HIPERDAS v2.0).

Deux modes d'exécution :
  1. `standalone` (par défaut) : exécute une simulation complète reproductible en mémoire
     avec le vrai `Coordinateur`, génère les journaux scientifiques dans `plateforme/runs/<run_id>/`
     (`config.json`, `rounds.jsonl`, `metrics.csv`, `events.jsonl`) et affiche un résumé chiffré.
  2. `http` : connecte N smartphones simulés à un serveur FastAPI en cours d'exécution
     (`serveur.py`), avec jeton `X-Node-Token`, `FedProx` et compression `Top-k` + Error Feedback.
"""

from __future__ import annotations

import argparse
import base64
import os
import sys
import threading
import time
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)

from serveur import modele_np as M
from serveur.compression import ErrorFeedbackBuffer, encode_update_b64
from serveur.coordinateur import Coordinateur
from serveur.schemas import (
    AggregationMethod,
    ConsentPolicy,
    HeartbeatRequest,
    JobCreateRequest,
    PartitionStrategy,
    RoundPhase,
)

PROFILS_DEFAUT = [
    {"nom": "Galaxy S22 (Simulé)", "bat": 0.88, "chg": True, "vitesse": 680.0, "ram": 512, "rtt": 18.0},
    {"nom": "Pixel 7 (Simulé)",    "bat": 0.64, "chg": False, "vitesse": 540.0, "ram": 256, "rtt": 35.0},
    {"nom": "Redmi Note (Simulé)", "bat": 0.48, "chg": False, "vitesse": 390.0, "ram": 256, "rtt": 72.0},
    {"nom": "Tecno Spark (Simulé)","bat": 0.35, "chg": False, "vitesse": 280.0, "ram": 128, "rtt": 115.0},
]


def run_standalone_simulation(
    rounds: int = 5,
    nodes_count: int = 3,
    taille_part: int = 200,
    algo: AggregationMethod = AggregationMethod.FEDPROX,
    mu_prox: float = 0.01,
    topk_ratio: float = 0.25,
    partition: PartitionStrategy = PartitionStrategy.NON_IID_SHARDS,
    seed: int = 42,
    churn_rate: float = 0.0,
    runs_root: str | None = None,
    eval_subset: int = 2000,
    dataset=None,
) -> dict:
    """Exécute une simulation multi-rounds strictement déterministe de bout en bout.

    Returns:
        Dictionnaire de synthèse contenant `run_id`, `run_dir`, `final_accuracy`,
        `compression_savings_pct` et `historique`.
    """
    coord = Coordinateur(runs_root=runs_root, eval_subset=eval_subset, dataset=dataset)
    rng = np.random.default_rng(seed)

    # Inscription de la flotte simulée
    node_records = []
    ef_buffers: dict[str, ErrorFeedbackBuffer] = {}
    for i in range(nodes_count):
        p = PROFILS_DEFAUT[i % len(PROFILS_DEFAUT)]
        nom = f"{p['nom']} #{i + 1}"
        consent = ConsentPolicy(
            ram_mo=p["ram"],
            minutes_jour=120,
            en_charge_seulement=False,
            batterie_min=20,
        )
        node = coord.inscrire(nom, "Simulateur Déterministe HIPERDAS", consent, simule=True)
        coord.battement(
            node,
            HeartbeatRequest(
                batterie=p["bat"],
                en_charge=p["chg"],
                pause=False,
                vitesse=p["vitesse"],
                rtt_ms=p["rtt"],
            ),
        )
        node_records.append((node, p))
        ef_buffers[node.id] = ErrorFeedbackBuffer(M.NUM_PARAMS)

    config = JobCreateRequest(
        nom=f"Sim {algo.value} Top-{int(topk_ratio * 100)}% (seed={seed})",
        proprietaire="Simulateur",
        rounds=rounds,
        noeuds_par_round=min(nodes_count, max(1, nodes_count)),
        taille_part=taille_part,
        nb_parts=max(6, nodes_count * 2),
        epochs=1,
        batch_size=32,
        lr=0.05,
        algorithme=algo,
        mu_prox=mu_prox,
        topk_ratio=topk_ratio,
        partition=partition,
        seed=seed,
        echeance_s=60.0,
    )
    job = coord.creer_job(config)

    max_iterations = rounds * 6
    iteration = 0
    while job.phase not in (RoundPhase.COMPLETED, RoundPhase.ABORTED) and iteration < max_iterations:
        iteration += 1
        to_agg = coord.tick()
        if to_agg:
            for j in to_agg:
                contribs, method = coord.preparer_agregation(j)
                w_new, perte, acc = coord.executer_agregation_et_eval(contribs, method)
                coord.appliquer_agregation(j, contribs, w_new, perte, acc)
            continue

        # Chaque nœud envoie son battement et exécute sa tâche s'il en reçoit une
        for node, p in node_records:
            task = coord.battement(
                node,
                HeartbeatRequest(
                    batterie=p["bat"],
                    en_charge=p["chg"],
                    pause=False,
                    vitesse=p["vitesse"],
                    rtt_ms=p["rtt"],
                ),
            )
            if task is None:
                continue

            # Simulation optionnelle de décrochage (churn)
            if churn_rate > 0.0 and rng.random() < churn_rate:
                coord._perdre_tache_du_noeud(node, "décrochage simulé (churn)")
                continue

            w_global = np.frombuffer(base64.b64decode(task.poids_b64), dtype="<f4").copy()
            x_u8 = np.frombuffer(base64.b64decode(task.x_b64), dtype=np.uint8).reshape(-1, 784)
            y = np.frombuffer(base64.b64decode(task.y_b64), dtype=np.uint8)

            t0 = time.perf_counter()
            w_local, perte = M.entrainer(
                w_global,
                x_u8,
                y,
                epochs=task.epochs,
                batch=task.batch_size,
                lr=task.lr,
                seed=task.seed,
                mu_prox=task.mu_prox,
            )
            ms_calc = (time.perf_counter() - t0) * 1000.0

            fmt, payload_b64, _raw_len, _nb_el = encode_update_b64(
                w_global=w_global,
                w_local=w_local,
                ratio=task.topk_ratio,
                ef_buffer=ef_buffers[node.id],
            )
            tache_rec = coord.taches[task.tache_id]
            coord.recevoir_resultat(
                tache=tache_rec,
                node=node,
                round_num=task.round,
                nb_samples=task.nb_samples,
                ms_calcul=ms_calc,
                perte=perte,
                fmt=fmt,
                poids_b64=payload_b64,
            )

        # Traitement immédiat de l'agrégation si toutes les tâches du round sont rentrées
        to_agg = coord.tick()
        for j in to_agg:
            contribs, method = coord.preparer_agregation(j)
            w_new, perte, acc = coord.executer_agregation_et_eval(contribs, method)
            coord.appliquer_agregation(j, contribs, w_new, perte, acc)

    vue = job.vue()
    return {
        "run_id": job.run_id,
        "run_dir": job.logger.run_dir,
        "phase": job.phase.value,
        "acc_initiale": vue["acc_initiale"],
        "final_accuracy": vue["accuracy"],
        "final_loss": vue["perte"],
        "compression_savings_pct": vue["compression_savings_pct"],
        "historique": vue["historique"],
    }


def _http_worker(url: str, profil: dict, idx: int) -> None:
    import httpx

    nom = f"{profil['nom']} #{idx + 1}"
    ef = ErrorFeedbackBuffer(M.NUM_PARAMS)
    with httpx.Client(base_url=url, timeout=30.0) as client:
        reg = client.post(
            "/api/noeuds/inscription",
            json={
                "nom": nom,
                "appareil": "Simulateur HTTP HIPERDAS v2",
                "ram_mo": profil["ram"],
                "minutes_jour": 120,
                "en_charge_seulement": False,
                "batterie_min": 20,
                "simule": True,
            },
        ).json()
        nid, token = reg["noeud_id"], reg["token"]
        headers = {"X-Node-Token": token}
        print(f"[{nom}] Inscrit (#{nid})")

        while True:
            try:
                hb = client.post(
                    f"/api/noeuds/{nid}/battement",
                    headers=headers,
                    json={
                        "batterie": profil["bat"],
                        "en_charge": profil["chg"],
                        "pause": False,
                        "vitesse": profil["vitesse"],
                        "rtt_ms": profil["rtt"],
                    },
                ).json()
                t = hb.get("tache")
                if t:
                    w_global = np.frombuffer(base64.b64decode(t["poids_b64"]), dtype="<f4").copy()
                    x_u8 = np.frombuffer(base64.b64decode(t["x_b64"]), dtype=np.uint8).reshape(-1, 784)
                    y = np.frombuffer(base64.b64decode(t["y_b64"]), dtype=np.uint8)
                    t0 = time.perf_counter()
                    w_local, perte = M.entrainer(
                        w_global, x_u8, y,
                        epochs=t["epochs"], batch=t["batch_size"], lr=t["lr"],
                        seed=t["seed"], mu_prox=t["mu_prox"],
                    )
                    ms = (time.perf_counter() - t0) * 1000.0
                    fmt, b64, _raw, nb_el = encode_update_b64(w_global, w_local, t["topk_ratio"], ef)
                    ack = client.post(
                        f"/api/noeuds/{nid}/resultat",
                        headers=headers,
                        json={
                            "tache_id": t["tache_id"],
                            "round": t["round"],
                            "nb_samples": t["nb_samples"],
                            "ms_calcul": ms,
                            "perte": perte,
                            "format": fmt,
                            "poids_b64": b64,
                            "topk_ratio": t["topk_ratio"],
                            "nb_elements": nb_el,
                        },
                    ).json()
                    print(f"[{nom}] Round {t['round']} ({fmt}) -> {ack['status']} ({ms:.0f} ms)")
            except Exception as exc:
                print(f"[{nom}] Erreur : {exc}")
            time.sleep(1.2)


def main() -> None:
    parser = argparse.ArgumentParser(description="Simulateur de flotte HIPERDAS v2.0")
    parser.add_argument("--mode", choices=["standalone", "http"], default="standalone")
    parser.add_argument("--url", default="http://localhost:8000")
    parser.add_argument("--nodes", type=int, default=3)
    parser.add_argument("--rounds", type=int, default=5)
    parser.add_argument("--taille-part", type=int, default=200)
    parser.add_argument("--algo", choices=[m.value for m in AggregationMethod], default="fedprox")
    parser.add_argument("--mu", type=float, default=0.01)
    parser.add_argument("--topk", type=float, default=0.25)
    parser.add_argument("--partition", choices=[p.value for p in PartitionStrategy], default="non_iid_shards")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--churn", type=float, default=0.0)
    args = parser.parse_args()

    if args.mode == "http":
        print(f"Connexion de {args.nodes} smartphones simulés vers {args.url} ...")
        for i in range(args.nodes):
            p = PROFILS_DEFAUT[i % len(PROFILS_DEFAUT)]
            threading.Thread(target=_http_worker, args=(args.url, p, i), daemon=True).start()
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("Arrêt de la flotte simulée.")
        return

    res = run_standalone_simulation(
        rounds=args.rounds,
        nodes_count=args.nodes,
        taille_part=args.taille_part,
        algo=AggregationMethod(args.algo),
        mu_prox=args.mu,
        topk_ratio=args.topk,
        partition=PartitionStrategy(args.partition),
        seed=args.seed,
        churn_rate=args.churn,
    )
    print(f"Run terminé : {res['run_id']}")
    print(f"Dossier     : {res['run_dir']}")
    print(f"Précision   : {res['acc_initiale']:.2f}% -> {res['final_accuracy']:.2f}% (perte {res['final_loss']:.4f})")
    print(f"Uplink      : -{res['compression_savings_pct']:.1f}% (Top-{int(args.topk * 100)}%)")


if __name__ == "__main__":
    main()
