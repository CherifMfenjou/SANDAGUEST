"""Tests de la machine à états, de l'ordonnanceur, de la tolérance aux pannes et de l'API."""

from __future__ import annotations

import base64
import os
import sys
import numpy as np
import pytest
from fastapi.testclient import TestClient

ICI = os.path.dirname(os.path.abspath(__file__))
PLATEFORME = os.path.dirname(ICI)
if PLATEFORME not in sys.path:
    sys.path.insert(0, PLATEFORME)

from serveur import modele_np as M
from serveur.coordinateur import Coordinateur, DELAI_HORS_LIGNE_S
from serveur.schemas import (
    ConsentPolicy,
    HeartbeatRequest,
    JobCreateRequest,
    NodePhase,
    RoundPhase,
)
from serveur.serveur import create_app
from serveur.state_machine import InvalidTransitionError, transition_node, transition_round


def _synthetic_dataset(n_train: int = 300, n_test: int = 100):
    rng = np.random.default_rng(0)
    xtr = rng.integers(0, 255, size=(n_train, 784), dtype=np.uint8)
    ytr = np.arange(n_train, dtype=np.int64) % 10
    xte = rng.integers(0, 255, size=(n_test, 784), dtype=np.uint8)
    yte = np.arange(n_test, dtype=np.int64) % 10
    return xtr, ytr, xte, yte


def test_state_machine_rejects_illegal_transitions() -> None:
    """Les transitions interdites doivent lever InvalidTransitionError."""
    assert transition_round(RoundPhase.IDLE, RoundPhase.RECRUITING) == RoundPhase.RECRUITING
    with pytest.raises(InvalidTransitionError):
        transition_round(RoundPhase.COMPLETED, RoundPhase.DISTRIBUTING)
    with pytest.raises(InvalidTransitionError):
        transition_node(NodePhase.DROPPED, NodePhase.COMPUTING)


def test_scheduler_enforces_battery_and_consent_guards(tmp_path) -> None:
    """Batterie < 20 % hors secteur et mode 'en charge uniquement' doivent être exclus."""
    coord = Coordinateur(runs_root=str(tmp_path), eval_subset=50, dataset=_synthetic_dataset())

    n_low_bat = coord.inscrire("LowBat", "Android", ConsentPolicy(ram_mo=256, batterie_min=20))
    coord.battement(n_low_bat, HeartbeatRequest(batterie=0.15, en_charge=False, vitesse=500.0))

    n_chg_only = coord.inscrire("PluggedOnly", "Android", ConsentPolicy(ram_mo=256, en_charge_seulement=True))
    coord.battement(n_chg_only, HeartbeatRequest(batterie=0.90, en_charge=False, vitesse=600.0))

    n_ok = coord.inscrire("Healthy", "Android", ConsentPolicy(ram_mo=256, batterie_min=20))
    coord.battement(n_ok, HeartbeatRequest(batterie=0.75, en_charge=False, vitesse=450.0))

    selected = coord.scheduler.selectionner(list(coord.noeuds.values()), k=3, besoin_mo=30.0)
    assert [n.id for n in selected] == [n_ok.id]
    assert "batterie faible" in (n_low_bat.raison_ineligible() or "")
    assert "secteur requis" in (n_chg_only.raison_ineligible() or "")


def test_timeout_reassignment_and_idempotent_submission(tmp_path) -> None:
    """Teste : timeout heartbeat -> STALE -> réaffectation, double soumission ignorée, NaN rejeté."""
    coord = Coordinateur(runs_root=str(tmp_path), eval_subset=50, dataset=_synthetic_dataset())

    n1 = coord.inscrire("Node1", "Sim", ConsentPolicy(ram_mo=256))
    n2 = coord.inscrire("Node2", "Sim", ConsentPolicy(ram_mo=256))
    coord.battement(n1, HeartbeatRequest(batterie=0.9, en_charge=True, vitesse=700.0, rtt_ms=20.0))
    coord.battement(n2, HeartbeatRequest(batterie=0.8, en_charge=True, vitesse=500.0, rtt_ms=25.0))

    job = coord.creer_job(JobCreateRequest(rounds=2, noeuds_par_round=1, taille_part=40, nb_parts=4, seed=1))
    coord.tick()
    assert job.phase == RoundPhase.DISTRIBUTING
    assert n1.phase == NodePhase.COMPUTING

    # Simulation d'une perte de battement de n1 -> STALE + réaffectation à n2
    n1.derniere_vue -= (DELAI_HORS_LIGNE_S + 2.0)
    coord.tick()
    assert n1.phase == NodePhase.STALE
    assert n2.phase == NodePhase.COMPUTING

    task = coord.battement(n2, HeartbeatRequest(batterie=0.8, en_charge=True, vitesse=500.0))
    assert task is not None
    # Un deuxième battement ne doit PAS renvoyer la charge utile
    assert coord.battement(n2, HeartbeatRequest(batterie=0.8, en_charge=True, vitesse=500.0)) is None

    # Soumission d'un payload contenant NaN -> rejetée
    bad_w = np.full(M.NUM_PARAMS, np.nan, dtype="<f4")
    st_bad, _, _ = coord.recevoir_resultat(
        coord.taches[task.tache_id], n2, task.round, task.nb_samples, 100.0, 1.0,
        "dense", base64.b64encode(bad_w.tobytes()).decode("ascii"),
    )
    assert st_bad == "rejected"

    # Réassignation manuelle propre d'un round valide pour tester l'idempotence
    coord.taches[task.tache_id].statut = "assignee"
    n2.tache_id = task.tache_id
    n2.set_phase(NodePhase.COMPUTING)
    good_b64 = base64.b64encode(job.poids.astype("<f4").tobytes()).decode("ascii")

    st1, _, _ = coord.recevoir_resultat(
        coord.taches[task.tache_id], n2, task.round, task.nb_samples, 120.0, 0.9, "dense", good_b64
    )
    st2, raison2, _ = coord.recevoir_resultat(
        coord.taches[task.tache_id], n2, task.round, task.nb_samples, 120.0, 0.9, "dense", good_b64
    )
    assert st1 == "accepted"
    assert st2 == "ignored"
    assert "dupliquée" in raison2


def test_fastapi_endpoints_and_token_guard(tmp_path) -> None:
    """Vérifie les routes REST, la garde de jeton 401 et l'export CSV."""
    coord = Coordinateur(runs_root=str(tmp_path), eval_subset=50, dataset=_synthetic_dataset())
    app = create_app(coordinateur=coord, tick_interval_s=0.1)

    with TestClient(app) as client:
        r = client.post("/api/noeuds/inscription", json={"nom": "TestPhone", "ram_mo": 256})
        assert r.status_code == 200
        nid, token = r.json()["noeud_id"], r.json()["token"]

        # Mauvais jeton -> 401
        r_bad = client.post(
            f"/api/noeuds/{nid}/battement",
            headers={"X-Node-Token": "wrong-token"},
            json={"vitesse": 400.0},
        )
        assert r_bad.status_code == 401

        # Bon jeton -> 200
        r_ok = client.post(
            f"/api/noeuds/{nid}/battement",
            headers={"X-Node-Token": token},
            json={"batterie": 0.8, "en_charge": True, "vitesse": 400.0},
        )
        assert r_ok.status_code == 200

        # Création job + export CSV
        r_job = client.post("/api/jobs/creer", json={"nom": "API Test", "rounds": 1, "noeuds_par_round": 1, "taille_part": 40, "nb_parts": 2})
        assert r_job.status_code == 200
        jid = r_job.json()["job_id"]

        r_csv = client.get(f"/api/jobs/{jid}/metrics.csv")
        assert r_csv.status_code == 200
        assert "accuracy_pct" in r_csv.text
