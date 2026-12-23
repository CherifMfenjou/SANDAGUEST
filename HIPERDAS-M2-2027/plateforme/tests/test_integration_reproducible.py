"""Test d'intégration bout en bout : reproductibilité stricte à graine fixe et télémétrie."""

from __future__ import annotations

import csv
import json
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
PLATEFORME = os.path.dirname(ICI)
if PLATEFORME not in sys.path:
    sys.path.insert(0, PLATEFORME)

from serveur.schemas import AggregationMethod, PartitionStrategy
from simuler_flotte import run_standalone_simulation


def test_deterministic_multi_round_simulation_and_telemetry(tmp_path) -> None:
    """Deux simulations à graine fixe doivent produire exactement les mêmes métriques."""
    run1 = run_standalone_simulation(
        rounds=2,
        nodes_count=3,
        taille_part=96,
        algo=AggregationMethod.FEDPROX,
        mu_prox=0.01,
        topk_ratio=0.25,
        partition=PartitionStrategy.NON_IID_SHARDS,
        seed=42,
        runs_root=str(tmp_path / "r1"),
        eval_subset=500,
    )
    run2 = run_standalone_simulation(
        rounds=2,
        nodes_count=3,
        taille_part=96,
        algo=AggregationMethod.FEDPROX,
        mu_prox=0.01,
        topk_ratio=0.25,
        partition=PartitionStrategy.NON_IID_SHARDS,
        seed=42,
        runs_root=str(tmp_path / "r2"),
        eval_subset=500,
    )

    assert run1["phase"] == "COMPLETED"
    assert run2["phase"] == "COMPLETED"
    assert run1["final_accuracy"] == run2["final_accuracy"]
    assert run1["final_loss"] == run2["final_loss"]
    assert run1["compression_savings_pct"] == run2["compression_savings_pct"]
    assert run1["compression_savings_pct"] > 60.0

    # Vérification des artefacts scientifiques générés
    for fname in ("config.json", "rounds.jsonl", "metrics.csv", "events.jsonl"):
        assert os.path.isfile(os.path.join(run1["run_dir"], fname))

    with open(os.path.join(run1["run_dir"], "config.json"), encoding="utf-8") as f:
        cfg = json.load(f)
        assert cfg["seed"] == 42
        assert cfg["algorithme"] == "fedprox"

    with open(os.path.join(run1["run_dir"], "metrics.csv"), encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
        assert len(rows) == 2
        assert float(rows[-1]["compression_savings_pct"]) > 60.0
