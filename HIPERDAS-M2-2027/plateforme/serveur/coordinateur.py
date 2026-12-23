"""
Orchestrateur central de la plateforme HIPERDAS (Sujet 10).

Assemble les modules spécialisés :
  - `state_machine` : transitions validées des nœuds et des rounds ;
  - `scheduler`     : sélection consciente de la capacité réelle (EMA) et du consentement ;
  - `aggregator`    : agrégation idempotente (FedAvg, FedProx, ResourceWeighted) ;
  - `compression`   : décodage dense ou Top-k binaire `topk_u16` ;
  - `telemetry`     : persistance déterministe (`config.json`, `rounds.jsonl`, `metrics.csv`, `events.jsonl`).

Concurrence :
  Toute mutation d'état est protégée par `self.lock` (`asyncio.Lock`).
  Les calculs lourds (agrégation et évaluation sur le jeu de test) s'exécutent
  hors verrou dans un thread séparé sur des copies immuables.
"""

from __future__ import annotations

import asyncio
import base64
import csv
import json
import os
import secrets
import time
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from typing import Any

import numpy as np

from . import mnist
from . import modele_np as M
from .aggregator import Contribution, RoundContributionLedger, aggregate_contributions
from .compression import compression_savings_pct, decode_update_b64
from .scheduler import AdaptiveScheduler, NodeRecord
from .schemas import (
    AggregationMethod,
    ConsentPolicy,
    HeartbeatRequest,
    JobCreateRequest,
    NodePhase,
    RoundPhase,
    TaskAssignment,
)
from .state_machine import transition_round
from .telemetry import ExperimentLogger, RUNS_ROOT

DELAI_HORS_LIGNE_S = 10.0     # Sans battement depuis 10 s -> nœud considéré STALE
MAX_TENTATIVES_TACHE = 3
SURCOUT_JS_MO = 25.0          # Empreinte estimée du moteur JS + onglet navigateur


def _now() -> float:
    return time.time()


@dataclass
class TaskRecord:
    """Descripteur typé d'une tâche d'entraînement local assignée à un nœud."""

    id: str
    job_id: str
    round: int
    part: int
    noeud_id: str
    emise_a: float
    echeance: float
    tentative: int = 1
    statut: str = "assignee"  # assignee | terminee | perdue | abandonnee
    dispatched: bool = False
    octets_envoyes: int = 0
    ms_calcul: float = 0.0


@dataclass
class JobRecord:
    """État complet d'une session d'entraînement fédéré reproductible."""

    id: str
    run_id: str
    config: JobCreateRequest
    parts: list[np.ndarray]
    poids: np.ndarray
    logger: ExperimentLogger
    phase: RoundPhase = RoundPhase.IDLE
    round: int = 1
    cree_a: float = field(default_factory=_now)
    debut_round: float | None = None
    termine_a: float | None = None
    acc_initiale: float = 0.0
    perte_initiale: float = 0.0
    taches: dict[str, TaskRecord] = field(default_factory=dict)
    ledger: RoundContributionLedger = field(default_factory=lambda: RoundContributionLedger(round_num=1))
    historique: list[dict[str, Any]] = field(default_factory=list)
    message: str = "Initialisé"

    def set_phase(self, target: RoundPhase) -> None:
        """Valide et applique la transition d'état du round courant."""
        self.phase = transition_round(self.phase, target)
        self.logger.log_event("phase", f"Round {self.round} -> {target.value}", {"round": self.round})

    def besoin_mo(self) -> float:
        """Mémoire estimée (Mo) requise sur le smartphone pour exécuter un fragment."""
        return (self.config.taille_part * 785 + 3 * M.DENSE_BYTES) / 1e6 + SURCOUT_JS_MO

    def vue(self) -> dict[str, Any]:
        """Représentation sérialisable pour l'API et le tableau de bord."""
        h = self.historique
        total_up = sum(r["bytes_up"] for r in h)
        total_ref = sum(r["dense_bytes_up_ref"] for r in h)
        mean_savings = (
            max(0.0, 100.0 * (1.0 - total_up / total_ref)) if total_ref > 0 else 0.0
        )
        return {
            "id": self.id,
            "run_id": self.run_id,
            "nom": self.config.nom,
            "proprietaire": self.config.proprietaire,
            "params": self.config.model_dump(mode="json"),
            "phase": self.phase.value,
            "statut": self.phase.value,
            "round": self.round,
            "rounds_completes": len(h),
            "message": self.message,
            "acc_initiale": round(self.acc_initiale, 2),
            "perte_initiale": round(self.perte_initiale, 4),
            "accuracy": round(h[-1]["accuracy_pct"], 2) if h else round(self.acc_initiale, 2),
            "perte": round(h[-1]["loss"], 4) if h else round(self.perte_initiale, 4),
            "bytes_up_total": total_up,
            "dense_bytes_up_ref_total": total_ref,
            "compression_savings_pct": round(mean_savings, 1),
            "historique": h,
            "cree_a": self.cree_a,
            "termine_a": self.termine_a,
            "taches": [
                {
                    "id": t.id,
                    "part": t.part,
                    "noeud": t.noeud_id,
                    "statut": t.statut,
                    "tentative": t.tentative,
                    "dispatched": t.dispatched,
                }
                for t in self.taches.values()
            ],
        }


class Coordinateur:
    """Coordinateur central léger de la plateforme VolunSys Mobile (HIPERDAS).

    Invariant :
      - Toutes les méthodes publiques qui mutent l'état doivent être appelées
        sous `self.lock` en contexte asynchrone (ou en mono-thread dans les tests).
    """

    def __init__(
        self,
        runs_root: str | None = None,
        eval_subset: int = 2000,
        dataset: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray] | None = None,
    ) -> None:
        self.lock = asyncio.Lock()
        self.runs_root = runs_root
        self.eval_subset = eval_subset
        if dataset is not None:
            self.xtr, self.ytr, self.xte, self.yte = dataset
        else:
            self.xtr, self.ytr, self.xte, self.yte = mnist.charger()

        self.scheduler = AdaptiveScheduler()
        self.noeuds: dict[str, NodeRecord] = {}
        self.jobs: dict[str, JobRecord] = {}
        self.taches: dict[str, TaskRecord] = {}
        self.evenements: list[dict[str, Any]] = []
        self.dernier_tick: float = _now()

    # ---------------- Journalisation globale ----------------
    def log(self, type_: str, msg: str) -> None:
        """Ajoute un événement au journal circulaire en mémoire."""
        self.evenements.append({"t": _now(), "type": type_, "msg": msg})
        if len(self.evenements) > 250:
            self.evenements = self.evenements[-250:]

    # ---------------- Gestion des nœuds ----------------
    def inscrire(
        self,
        nom: str,
        appareil: str,
        consent: ConsentPolicy,
        simule: bool = False,
    ) -> NodeRecord:
        """Inscrit un nouveau terminal volontaire dans l'état REGISTERED."""
        nid = secrets.token_hex(3)
        node = NodeRecord(
            id=nid,
            token=secrets.token_urlsafe(16),
            nom=nom[:60].strip() or f"node-{nid}",
            appareil=appareil[:160],
            simule=simule,
            consent=consent,
            phase=NodePhase.REGISTERED,
        )
        self.noeuds[nid] = node
        self.log(
            "noeud",
            f"{node.nom} inscrit ({'simulé' if simule else 'web'}) : "
            f"RAM {consent.ram_mo} Mo, quota {consent.minutes_jour} min/j, bat >= {consent.batterie_min}%",
        )
        return node

    def battement(
        self,
        node: NodeRecord,
        payload: HeartbeatRequest,
    ) -> TaskAssignment | None:
        """Met à jour la télémétrie du nœud et retourne sa tâche si non encore distribuée."""
        now = _now()
        today = date.today().isoformat()
        if node.jour != today:
            node.jour = today
            node.s_calcul_jour = 0.0

        node.derniere_vue = now
        node.batterie = payload.batterie
        node.en_charge = payload.en_charge
        if payload.temperature_c is not None:
            node.temperature_c = payload.temperature_c
        if payload.vitesse is not None:
            node.vitesse_bench = payload.vitesse
        if payload.debit_kbps is not None:
            node.debit_kbps = payload.debit_kbps
        if payload.rtt_ms is not None:
            node.rtt_ms = payload.rtt_ms

        # Transition d'état du nœud
        if payload.pause:
            if node.phase != NodePhase.PAUSED:
                node.set_phase(NodePhase.PAUSED)
        elif node.tache_id is not None and node.tache_id in self.taches:
            if node.phase != NodePhase.COMPUTING:
                node.set_phase(NodePhase.COMPUTING)
        else:
            if node.phase in (NodePhase.REGISTERED, NodePhase.PAUSED, NodePhase.STALE, NodePhase.DROPPED):
                was_offline = node.phase in (NodePhase.STALE, NodePhase.DROPPED)
                node.set_phase(NodePhase.READY)
                if was_offline:
                    self.log("noeud", f"{node.nom} est de retour en ligne")

        # Distribution unique de la charge utile de la tâche assignée
        if node.tache_id and node.tache_id in self.taches:
            tache = self.taches[node.tache_id]
            if tache.statut == "assignee" and not tache.dispatched:
                job = self.jobs[tache.job_id]
                indices = job.parts[tache.part]
                x_bytes = self.xtr[indices].tobytes()
                y_bytes = self.ytr[indices].astype(np.uint8).tobytes()
                poids_bytes = job.poids.astype("<f4").tobytes()

                tache.dispatched = True
                sent_bytes = len(poids_bytes) + len(x_bytes) + len(y_bytes)
                tache.octets_envoyes = sent_bytes
                node.octets_envoyes += sent_bytes
                if node.phase != NodePhase.COMPUTING:
                    node.set_phase(NodePhase.COMPUTING)

                mu = job.config.mu_prox if job.config.algorithme == AggregationMethod.FEDPROX else 0.0
                return TaskAssignment(
                    tache_id=tache.id,
                    job_id=job.id,
                    round=tache.round,
                    part=tache.part,
                    nb_samples=len(indices),
                    epochs=job.config.epochs,
                    batch_size=job.config.batch_size,
                    lr=job.config.lr,
                    algorithme=job.config.algorithme,
                    mu_prox=mu,
                    topk_ratio=job.config.topk_ratio,
                    seed=job.config.seed + tache.round * 1000 + tache.part,
                    echeance_s=job.config.echeance_s,
                    poids_b64=base64.b64encode(poids_bytes).decode("ascii"),
                    x_b64=base64.b64encode(x_bytes).decode("ascii"),
                    y_b64=base64.b64encode(y_bytes).decode("ascii"),
                )
        return None

    def retirer(self, node: NodeRecord) -> None:
        """Déconnexion volontaire propre d'un terminal."""
        self.log("noeud", f"{node.nom} a quitté la plateforme")
        self._perdre_tache_du_noeud(node, "départ volontaire")
        if node.phase != NodePhase.DROPPED:
            node.set_phase(NodePhase.DROPPED)

    def _perdre_tache_du_noeud(self, node: NodeRecord, raison: str) -> None:
        if node.tache_id and node.tache_id in self.taches:
            tache = self.taches[node.tache_id]
            if tache.statut == "assignee":
                tache.statut = "perdue"
                node.enregistrer_echec(_now() - tache.emise_a)
                job = self.jobs.get(tache.job_id)
                msg = f"Tâche part {tache.part} (round {tache.round}) perdue sur {node.nom} : {raison}"
                self.log("panne", msg)
                if job is not None:
                    job.logger.log_event("panne", msg, {"node_id": node.id, "part": tache.part})
        node.tache_id = None

    # ---------------- Gestion des jobs ----------------
    def creer_job(self, config: JobCreateRequest) -> JobRecord:
        """Initialise un nouveau job déterministe et son répertoire de télémétrie."""
        jid = secrets.token_hex(3)
        ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        run_id = f"{ts}_{config.algorithme.value}_s{config.seed}_{jid}"

        parts = mnist.partitionner(
            self.ytr,
            nb_parts=config.nb_parts,
            taille=config.taille_part,
            seed=config.seed,
            strategy=config.partition.value,
            dirichlet_alpha=config.dirichlet_alpha,
        )
        poids = M.init_params(seed=config.seed)
        n_eval = min(self.eval_subset, len(self.yte))
        perte0, acc0 = M.evaluer(poids, self.xte[:n_eval], self.yte[:n_eval])

        logger = ExperimentLogger(
            run_id=run_id,
            config=config.model_dump(mode="json"),
            runs_root=self.runs_root,
        )
        job = JobRecord(
            id=jid,
            run_id=run_id,
            config=config,
            parts=parts,
            poids=poids,
            logger=logger,
            phase=RoundPhase.IDLE,
            round=1,
            acc_initiale=acc0,
            perte_initiale=perte0,
            ledger=RoundContributionLedger(round_num=1),
        )
        job.set_phase(RoundPhase.RECRUITING)
        job.message = "En attente de téléphones éligibles"
        self.jobs[jid] = job
        self.log(
            "job",
            f"Job « {config.nom} » ({run_id}) : {config.rounds} rounds, "
            f"{config.algorithme.value}, Top-{int(config.topk_ratio * 100)}%, seed={config.seed}",
        )
        return job

    def arreter(self, job: JobRecord) -> None:
        """Interrompt proprement un job et libère tous les nœuds mobilisés."""
        if job.phase in (RoundPhase.COMPLETED, RoundPhase.ABORTED):
            return
        job.set_phase(RoundPhase.ABORTED)
        job.message = "Arrêté par l'opérateur"
        job.termine_a = _now()
        for t in job.taches.values():
            if t.statut == "assignee":
                t.statut = "abandonnee"
                n = self.noeuds.get(t.noeud_id)
                if n and n.tache_id == t.id:
                    n.tache_id = None
                    if n.phase == NodePhase.COMPUTING:
                        n.set_phase(NodePhase.READY)
        self.log("job", f"Job « {job.config.nom} » arrêté")

    def estimer(self, config: JobCreateRequest) -> dict[str, Any]:
        """Estime le temps d'un round (borné par le nœud le plus lent) et le volume réseau."""
        besoin = (config.taille_part * 785 + 3 * M.DENSE_BYTES) / 1e6 + SURCOUT_JS_MO
        candidats = self.scheduler.selectionner(list(self.noeuds.values()), config.noeuds_par_round, besoin)
        if not candidats:
            return {"possible": False, "message": "Aucun terminal éligible actuellement."}

        up_bytes = M.DENSE_BYTES if config.topk_ratio >= 1.0 else int(M.NUM_PARAMS * config.topk_ratio) * 6
        down_bytes = M.DENSE_BYTES + config.taille_part * 785
        temps = []
        for n in candidats:
            debit_o_s = max(n.debit_kbps or 500.0, 1.0) * 1000.0 / 8.0
            com = (down_bytes + up_bytes) / debit_o_s + 2.0 * (n.rtt_ms or 80.0) / 1000.0
            calc = (config.taille_part * config.epochs) / max(n.vitesse_effective, 1.0)
            temps.append((com, calc))

        t_round = max(c + k for c, k in temps)
        return {
            "possible": True,
            "noeuds": [n.nom for n in candidats],
            "nb_noeuds": len(candidats),
            "capacite_declaree_mo": sum(n.consent.ram_mo for n in candidats),
            "capacite_reelle": round(sum(n.capacite_reelle() for n in candidats), 1),
            "t_round_s": round(t_round, 2),
            "t_total_s": round(t_round * config.rounds, 2),
            "octets_montants_par_noeud": up_bytes,
            "economie_uplink_pct": round(compression_savings_pct(M.NUM_PARAMS, up_bytes), 1),
            "besoin_mo": round(besoin, 1),
        }

    # ---------------- Ordonnancement & Tick ----------------
    def _assigner(self, job: JobRecord, part: int, node: NodeRecord, tentative: int = 1) -> TaskRecord:
        now = _now()
        tid = secrets.token_hex(4)
        tache = TaskRecord(
            id=tid,
            job_id=job.id,
            round=job.round,
            part=part,
            noeud_id=node.id,
            emise_a=now,
            echeance=now + job.config.echeance_s,
            tentative=tentative,
        )
        self.taches[tid] = tache
        job.taches[tid] = tache
        node.tache_id = tid
        node.set_phase(NodePhase.COMPUTING)
        return tache

    def tick(self) -> list[JobRecord]:
        """Exécute un cycle de supervision (timeouts, recrutement, réaffectation).

        Returns:
            Liste des jobs passés en phase `AGGREGATING` prêts pour l'exécuteur.
        """
        now = _now()
        dt = max(0.0, now - self.dernier_tick)
        self.dernier_tick = now

        # 1. Détection des nœuds silencieux (STALE)
        for node in self.noeuds.values():
            if node.en_ligne and (now - node.derniere_vue) > DELAI_HORS_LIGNE_S:
                self._perdre_tache_du_noeud(node, "timeout battement de cœur")
                node.set_phase(NodePhase.STALE)
                self.log("panne", f"{node.nom} silencieux > {DELAI_HORS_LIGNE_S:.0f}s (STALE)")
            elif node.en_ligne:
                node.s_en_ligne += dt

        ready_to_aggregate: list[JobRecord] = []

        # 2. Avancement de chaque job actif
        for job in self.jobs.values():
            if job.phase not in (RoundPhase.RECRUITING, RoundPhase.DISTRIBUTING):
                continue

            # Vérification des échéances de tâches
            for tache in list(job.taches.values()):
                if tache.statut == "assignee" and now > tache.echeance:
                    node = self.noeuds.get(tache.noeud_id)
                    if node is not None:
                        self._perdre_tache_du_noeud(node, "échéance dépassée")
                        if node.phase == NodePhase.COMPUTING:
                            node.set_phase(NodePhase.READY)
                    else:
                        tache.statut = "perdue"

            # Phase RECRUITING : recrutement déterministe pour le round courant
            if job.phase == RoundPhase.RECRUITING and not job.taches:
                k_target = min(job.config.noeuds_par_round, len(job.parts))
                selected = self.scheduler.selectionner(
                    list(self.noeuds.values()), k=k_target, besoin_mo=job.besoin_mo()
                )
                if not selected:
                    job.message = f"Round {job.round}/{job.config.rounds} : attente de terminaux éligibles"
                    continue

                rng = np.random.default_rng(job.config.seed + job.round)
                parts = rng.choice(len(job.parts), size=len(selected), replace=False)
                for part_idx, node in zip(parts, selected):
                    self._assigner(job, int(part_idx), node)

                job.debut_round = now
                job.ledger = RoundContributionLedger(round_num=job.round)
                job.set_phase(RoundPhase.DISTRIBUTING)
                job.message = f"Round {job.round}/{job.config.rounds} : {len(selected)} terminal(aux) en calcul"
                self.log(
                    "round",
                    f"Job « {job.config.nom} » round {job.round}/{job.config.rounds} -> "
                    f"{', '.join(n.nom for n in selected)}",
                )
                continue

            # Réaffectation des tâches perdues (tolérance aux pannes)
            for tache in list(job.taches.values()):
                if tache.statut == "perdue":
                    remplacants = self.scheduler.selectionner(
                        list(self.noeuds.values()), k=1, besoin_mo=job.besoin_mo()
                    )
                    if remplacants and tache.tentative < MAX_TENTATIVES_TACHE:
                        tache.statut = "abandonnee"
                        nv = self._assigner(job, tache.part, remplacants[0], tache.tentative + 1)
                        msg = f"Part {nv.part} réaffectée à {remplacants[0].nom} (tentative {nv.tentative})"
                        self.log("reprise", msg)
                        job.logger.log_event("reprise", msg, {"part": nv.part, "node_id": remplacants[0].id})
                    else:
                        tache.statut = "abandonnee"

            # Tous les statuts de tâches du round sont terminaux ?
            if job.taches and all(t.statut in ("terminee", "abandonnee") for t in job.taches.values()):
                if job.ledger.contributions:
                    job.set_phase(RoundPhase.AGGREGATING)
                    ready_to_aggregate.append(job)
                else:
                    # Aucune contribution reçue : relance propre du round
                    job.taches = {}
                    job.set_phase(RoundPhase.RECRUITING)
                    job.message = f"Round {job.round} sans contribution, relance"
                    self.log("panne", f"Job « {job.config.nom} » round {job.round} sans résultat, relance")

        return ready_to_aggregate

    # ---------------- Réception idempotente des résultats ----------------
    def recevoir_resultat(
        self,
        tache: TaskRecord,
        node: NodeRecord,
        round_num: int,
        nb_samples: int,
        ms_calcul: float,
        perte: float,
        fmt: str,
        poids_b64: str,
    ) -> tuple[str, str, int]:
        """Valide, décode et enregistre une contribution de manière idempotente.

        Returns:
            Tuple (status: 'accepted'|'ignored'|'rejected', raison, octets_recus).
        """
        now = _now()
        job = self.jobs.get(tache.job_id)

        # Libère le nœud s'il portait encore cette tâche
        if node.tache_id == tache.id:
            node.tache_id = None
            if node.phase == NodePhase.COMPUTING:
                node.set_phase(NodePhase.READY)

        if job is None or job.phase != RoundPhase.DISTRIBUTING:
            return "ignored", "job non actif en phase DISTRIBUTING", 0
        if tache.round != job.round or round_num != job.round:
            return "ignored", f"round périmé ({round_num} != {job.round})", 0
        if tache.id in job.ledger.accepted_task_ids:
            return "ignored", "soumission dupliquée ignorée (idempotence)", 0
        if tache.statut != "assignee":
            return "ignored", f"tâche déjà close ({tache.statut})", 0

        try:
            w_local, octets_recus = decode_update_b64(poids_b64, fmt, job.poids)
        except Exception as exc:
            tache.statut = "perdue"
            node.enregistrer_echec(now - tache.emise_a)
            return "rejected", f"décodage invalide : {exc}", 0

        node.octets_recus += octets_recus
        contrib = Contribution(
            tache_id=tache.id,
            noeud_id=node.id,
            part=tache.part,
            nb_samples=nb_samples,
            ms_calcul=ms_calcul,
            perte=perte,
            poids=w_local,
            fiabilite=node.fiabilite(),
            octets_recus=octets_recus,
        )
        ok, raison = job.ledger.try_record(contrib, expected_dim=M.NUM_PARAMS)
        if not ok:
            if "dupliquée" in raison:
                return "ignored", raison, octets_recus
            tache.statut = "perdue"
            node.enregistrer_echec(now - tache.emise_a)
            return "rejected", raison, octets_recus

        tache.statut = "terminee"
        tache.ms_calcul = ms_calcul
        duree = now - tache.emise_a
        node.enregistrer_succes(nb_samples=nb_samples, ms_calcul=ms_calcul, duree_totale_s=duree)
        self.log(
            "resultat",
            f"{node.nom} -> part {tache.part} (round {tache.round}, {fmt}, {octets_recus} o, "
            f"calc {ms_calcul / 1000:.2f}s, perte {perte:.3f})",
        )
        return "accepted", "ok", octets_recus

    # ---------------- Agrégation & Évaluation (hors verrou) ----------------
    def preparer_agregation(self, job: JobRecord) -> tuple[list[Contribution], AggregationMethod]:
        """Extrait un instantané immuable des contributions pour le thread d'agrégation."""
        job.set_phase(RoundPhase.EVALUATING)
        return list(job.ledger.contributions), job.config.algorithme

    def executer_agregation_et_eval(
        self,
        contributions: list[Contribution],
        method: AggregationMethod,
    ) -> tuple[np.ndarray, float, float]:
        """Agrège les poids et évalue le nouveau modèle global sur le jeu de test."""
        w_new = aggregate_contributions(contributions, method=method, dim=M.NUM_PARAMS)
        n_eval = min(self.eval_subset, len(self.yte))
        perte, acc = M.evaluer(w_new, self.xte[:n_eval], self.yte[:n_eval])
        return w_new, float(perte), float(acc)

    def appliquer_agregation(
        self,
        job: JobRecord,
        contributions: list[Contribution],
        w_new: np.ndarray,
        perte: float,
        acc: float,
    ) -> dict[str, Any]:
        """Enregistre les métriques du round, persiste CSV/JSONL et fait avancer le job."""
        now = _now()
        dropped = sum(1 for t in job.taches.values() if t.statut == "abandonnee")
        bytes_down = sum(t.octets_envoyes for t in job.taches.values())
        bytes_up = sum(c.octets_recus for c in contributions)
        dense_ref = len(contributions) * M.DENSE_BYTES
        savings_pct = max(0.0, 100.0 * (1.0 - bytes_up / dense_ref)) if dense_ref > 0 else 0.0

        duree = max(now - (job.debut_round or now), 1e-3)
        mean_calc = float(np.mean([c.ms_calcul / 1000.0 for c in contributions]))

        record = {
            "round": job.round,
            "accuracy_pct": round(acc, 4),
            "loss": round(perte, 6),
            "participants": len(contributions),
            "dropped_tasks": dropped,
            "duration_s": round(duree, 3),
            "mean_compute_s": round(mean_calc, 3),
            "compute_ratio": round(min(1.0, mean_calc / duree), 4),
            "bytes_down": bytes_down,
            "bytes_up": bytes_up,
            "dense_bytes_up_ref": dense_ref,
            "compression_savings_pct": round(savings_pct, 2),
        }

        job.poids = w_new
        job.historique.append(record)
        job.logger.log_round(record)
        self.log(
            "agregation",
            f"Job « {job.config.nom} » round {job.round} ({job.config.algorithme.value}, "
            f"{len(contributions)} ok, {dropped} perdues, -{savings_pct:.1f}% uplink) -> {acc:.2f}%",
        )

        job.taches = {}
        if job.round >= job.config.rounds:
            job.set_phase(RoundPhase.COMPLETED)
            job.termine_a = now
            job.message = f"Terminé : précision finale {acc:.2f} %"
            self.log("job", f"Job « {job.config.nom} » TERMINÉ — précision {acc:.2f} %")
        else:
            job.round += 1
            job.set_phase(RoundPhase.RECRUITING)
            job.message = f"Prêt pour le round {job.round}/{job.config.rounds}"

        return record

    # ---------------- Instantané global pour le Dashboard ----------------
    def etat(self) -> dict[str, Any]:
        """Construit l'instantané complet et strictement réel de l'état du cluster."""
        now = _now()
        nodes_list = list(self.noeuds.values())
        vmax = max((n.vitesse_effective for n in nodes_list), default=1.0)
        rtts = sorted(n.rtt_ms for n in nodes_list if n.rtt_ms is not None)
        med_rtt = rtts[len(rtts) // 2] if rtts else 50.0

        nodes_views = []
        for n in nodes_list:
            raison = n.raison_ineligible()
            nodes_views.append(
                {
                    "id": n.id,
                    "nom": n.nom,
                    "appareil": n.appareil,
                    "simule": n.simule,
                    "phase": n.phase.value,
                    "en_ligne": n.en_ligne,
                    "eligible": raison is None,
                    "raison": raison,
                    "batterie": n.batterie,
                    "en_charge": n.en_charge,
                    "temperature_c": n.temperature_c,
                    "declare": n.consent.model_dump(),
                    "vitesse_bench": round(n.vitesse_bench, 1) if n.vitesse_bench else None,
                    "vitesse_ema": round(n.vitesse_ema, 1) if n.vitesse_ema else None,
                    "vitesse": round(n.vitesse_effective, 1),
                    "efficacite_ema": round(n.efficacite_ema, 3),
                    "fiabilite": round(n.fiabilite(), 3),
                    "disponibilite": round(n.disponibilite(now), 3),
                    "capacite_reelle": round(n.capacite_reelle(), 1),
                    "score": round(self.scheduler.score(n, vmax, med_rtt), 3),
                    "rtt_ms": round(n.rtt_ms, 1) if n.rtt_ms is not None else None,
                    "taches_ok": n.taches_ok,
                    "taches_perdues": n.taches_perdues,
                    "minutes_donnees": round(n.s_calcul / 60.0, 2),
                    "octets": n.octets_envoyes + n.octets_recus,
                }
            )

        en_ligne = [n for n in nodes_views if n["en_ligne"]]
        jobs_sorted = sorted(self.jobs.values(), key=lambda j: -j.cree_a)
        active_job = next(
            (j for j in jobs_sorted if j.phase not in (RoundPhase.COMPLETED, RoundPhase.ABORTED)),
            jobs_sorted[0] if jobs_sorted else None,
        )

        return {
            "t": now,
            "cluster_phase": active_job.phase.value if active_job else RoundPhase.IDLE.value,
            "stats": {
                "inscrits": len(nodes_views),
                "en_ligne": len(en_ligne),
                "eligibles": sum(1 for n in nodes_views if n["eligible"]),
                "occupes": sum(1 for n in nodes_views if n["phase"] == NodePhase.COMPUTING.value),
                "perdus": sum(1 for n in nodes_views if not n["en_ligne"]),
                "capacite_declaree_mo": sum(n["declare"]["ram_mo"] for n in en_ligne),
                "capacite_brute": round(sum(n["vitesse"] for n in en_ligne), 1),
                "capacite_reelle": round(sum(n["capacite_reelle"] for n in en_ligne), 1),
                "jobs_actifs": sum(
                    1 for j in self.jobs.values()
                    if j.phase in (RoundPhase.RECRUITING, RoundPhase.DISTRIBUTING, RoundPhase.AGGREGATING, RoundPhase.EVALUATING)
                ),
            },
            "noeuds": sorted(nodes_views, key=lambda n: (not n["en_ligne"], -n["score"], n["id"])),
            "jobs": [j.vue() for j in jobs_sorted],
            "evenements": self.evenements[-80:][::-1],
        }

    def lister_runs_archives(self, limit: int = 12) -> list[dict[str, Any]]:
        """Scanne le dossier `plateforme/runs/` et synthétise les campagnes persistées."""
        root = self.runs_root or RUNS_ROOT
        if not os.path.isdir(root):
            return []

        entries: list[dict[str, Any]] = []
        for name in sorted(os.listdir(root), reverse=True):
            run_dir = os.path.join(root, name)
            cfg_path = os.path.join(run_dir, "config.json")
            csv_path = os.path.join(run_dir, "metrics.csv")
            if not os.path.isdir(run_dir) or not os.path.isfile(cfg_path):
                continue
            try:
                with open(cfg_path, "r", encoding="utf-8") as f:
                    cfg = json.load(f)
            except (OSError, json.JSONDecodeError):
                continue

            rounds_logged = 0
            final_acc = None
            final_loss = None
            total_up = 0
            total_ref = 0
            if os.path.isfile(csv_path):
                try:
                    with open(csv_path, "r", encoding="utf-8") as f:
                        reader = list(csv.DictReader(f))
                    rounds_logged = len(reader)
                    if reader:
                        last = reader[-1]
                        final_acc = float(last["accuracy_pct"]) if last.get("accuracy_pct") else None
                        final_loss = float(last["loss"]) if last.get("loss") else None
                        total_up = sum(int(float(r["bytes_up"])) for r in reader if r.get("bytes_up"))
                        total_ref = sum(int(float(r["dense_bytes_up_ref"])) for r in reader if r.get("dense_bytes_up_ref"))
                except (OSError, ValueError):
                    pass

            savings_pct = (
                round(max(0.0, 100.0 * (1.0 - total_up / total_ref)), 1) if total_ref > 0 else 0.0
            )
            entries.append(
                {
                    "run_id": name,
                    "nom": cfg.get("nom", name),
                    "created_at_utc": cfg.get("created_at_utc", ""),
                    "algorithme": cfg.get("algorithme", "fedavg"),
                    "partition": cfg.get("partition", "non_iid_shards"),
                    "topk_ratio": cfg.get("topk_ratio", 1.0),
                    "seed": cfg.get("seed", 42),
                    "rounds_target": cfg.get("rounds", 0),
                    "rounds_logged": rounds_logged,
                    "final_accuracy": round(final_acc, 2) if final_acc is not None else None,
                    "final_loss": round(final_loss, 4) if final_loss is not None else None,
                    "bytes_up_total": total_up,
                    "savings_pct": savings_pct,
                }
            )
            if len(entries) >= limit:
                break
        return entries
