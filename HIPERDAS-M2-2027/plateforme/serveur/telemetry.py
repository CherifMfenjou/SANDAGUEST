"""
Journalisation scientifique déterministe des expériences dans `plateforme/runs/<run_id>/`.

Pour chaque job lancé, crée un répertoire dédié contenant :
  - `config.json`  : hyperparamètres complets, graine aléatoire, horodatage UTC.
  - `rounds.jsonl` : enregistrement JSON structuré par round.
  - `metrics.csv`  : tableau tabulaire directement exploitable (Pandas / LaTeX pgfplots).
  - `events.jsonl` : journal chronologique des transitions d'état et pannes.
"""

from __future__ import annotations

import csv
import json
import os
from datetime import datetime, timezone
from typing import Any

RUNS_ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "runs")

CSV_FIELDS = [
    "round",
    "accuracy_pct",
    "loss",
    "participants",
    "dropped_tasks",
    "duration_s",
    "mean_compute_s",
    "compute_ratio",
    "bytes_down",
    "bytes_up",
    "dense_bytes_up_ref",
    "compression_savings_pct",
    "timestamp_utc",
]


class ExperimentLogger:
    """Enregistreur de télémétrie scientifique sur disque pour un job."""

    def __init__(self, run_id: str, config: dict[str, Any], runs_root: str | None = None) -> None:
        self.run_id = run_id
        root = runs_root or RUNS_ROOT
        self.run_dir = os.path.join(root, run_id)
        os.makedirs(self.run_dir, exist_ok=True)

        self.config_path = os.path.join(self.run_dir, "config.json")
        self.rounds_path = os.path.join(self.run_dir, "rounds.jsonl")
        self.csv_path = os.path.join(self.run_dir, "metrics.csv")
        self.events_path = os.path.join(self.run_dir, "events.jsonl")

        payload = {
            "run_id": run_id,
            "created_at_utc": datetime.now(timezone.utc).isoformat(),
            **config,
        }
        with open(self.config_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)

        with open(self.csv_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
            writer.writeheader()

    def log_round(self, record: dict[str, Any]) -> None:
        """Ajoute un enregistrement de round dans `rounds.jsonl` et `metrics.csv`."""
        enriched = {
            **record,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        }
        with open(self.rounds_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(enriched, ensure_ascii=False) + "\n")

        row = {field: enriched.get(field, "") for field in CSV_FIELDS}
        with open(self.csv_path, "a", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
            writer.writerow(row)

    def log_event(self, event_type: str, message: str, meta: dict[str, Any] | None = None) -> None:
        """Enregistre un événement structuré (transition, panne, reprise) dans `events.jsonl`."""
        entry = {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "type": event_type,
            "message": message,
            "meta": meta or {},
        }
        with open(self.events_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

