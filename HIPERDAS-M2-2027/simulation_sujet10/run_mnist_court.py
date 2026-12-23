#!/usr/bin/env python3
"""Campagne MNIST courte pour tableaux de soutenance."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from simulation_sujet10.coordinator import FedAvgCoordinator

LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
os.makedirs(LOG, exist_ok=True)

COMMON = dict(
    local_epochs=2,
    batch_size=32,
    lr=0.01,
    non_iid=False,
    use_multiprocessing=False,
    use_synthetic=False,
    num_train_samples=10000,
    log_dir=LOG,
)


def homog(n, delay=5.0, drop=0.0):
    return [{"compute_factor": 1.0, "network_delay_ms": delay, "dropout_prob": drop} for _ in range(n)]


def run(name, n, rounds, profiles):
    print(f"\n>>> {name}  N={n}  rounds={rounds}", flush=True)
    FedAvgCoordinator(
        num_workers=n,
        num_rounds=rounds,
        worker_profiles=profiles,
        experiment_name=name,
        **COMMON,
    ).run()


if __name__ == "__main__":
    run("camp1_N4", 4, 8, homog(4))
    run("camp1_N8", 8, 8, homog(8))
    run("camp3_hetero_50pct", 4, 8, [
        {"compute_factor": 1.0, "network_delay_ms": 5.0, "dropout_prob": 0.0},
        {"compute_factor": 0.4, "network_delay_ms": 60.0, "dropout_prob": 0.0},
        {"compute_factor": 1.0, "network_delay_ms": 5.0, "dropout_prob": 0.0},
        {"compute_factor": 0.25, "network_delay_ms": 120.0, "dropout_prob": 0.0},
    ])
    run("camp4_dropout40pct", 4, 8, homog(4, delay=10.0, drop=0.4))
    print("\nOK court termine", flush=True)
