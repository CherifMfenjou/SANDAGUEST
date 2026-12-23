#!/usr/bin/env python3
"""
Campagne expérimentale automatisée pour la soutenance du 16 septembre 2026.
Lance les 4 séries de tests et produit les fichiers CSV de résultats.

Campagne 1 — Scalabilité et Speedup (N=1,2,4,8 workers)
Campagne 2 — Convergence FedAvg (accuracy et loss au fil des rounds)
Campagne 3 — Impact de l'hétérogénéité mobile (stragglers)
Campagne 4 — Résilience aux déconnexions (0%, 20%, 40%)

Usage :
    .venv/bin/python -m simulation_sujet10.run_benchmark
"""

import os
import sys
import time

# Ajout du répertoire parent au PYTHONPATH
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from simulation_sujet10.coordinator import FedAvgCoordinator


LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
NUM_ROUNDS = 15
LOCAL_EPOCHS = 2
BATCH_SIZE = 32
LR = 0.01
NUM_TRAIN_SAMPLES = 10000
# MNIST réel (chiffres manuscrits LeCun). False = dataset synthétique trop facile (100 % dès le round 1).
USE_SYNTHETIC = False


def campaign_1_scalability():
    """
    Campagne 1 — Scalabilité et Speedup.
    Compare le temps d'exécution pour N ∈ {1, 2, 4, 8} workers.
    Tous les workers sont homogènes (compute_factor=1.0, pas de dropout).
    """
    print("\n" + "=" * 70)
    print("CAMPAGNE 1 — SCALABILITÉ ET SPEEDUP (N = 1, 2, 4, 8)")
    print("=" * 70)

    for n_workers in [1, 2, 4, 8]:
        print(f"\n--- N = {n_workers} worker(s) ---")
        profiles = [
            {"compute_factor": 1.0, "network_delay_ms": 5.0, "dropout_prob": 0.0}
            for _ in range(n_workers)
        ]
        coordinator = FedAvgCoordinator(
            num_workers=n_workers,
            num_rounds=NUM_ROUNDS,
            local_epochs=LOCAL_EPOCHS,
            batch_size=BATCH_SIZE,
            lr=LR,
            worker_profiles=profiles,
            non_iid=False,
            use_multiprocessing=False,  # Séquentiel pour mesurer le vrai travail CPU
            use_synthetic=USE_SYNTHETIC,
            num_train_samples=NUM_TRAIN_SAMPLES,
            log_dir=LOG_DIR,
            experiment_name=f"camp1_N{n_workers}"
        )
        coordinator.run()


def campaign_2_convergence():
    """
    Campagne 2 — Convergence FedAvg.
    4 workers homogènes, 25 rounds, suivi détaillé de l'accuracy et de la loss.
    """
    print("\n" + "=" * 70)
    print("CAMPAGNE 2 — CONVERGENCE FedAvg (4 workers, 25 rounds)")
    print("=" * 70)

    profiles = [
        {"compute_factor": 1.0, "network_delay_ms": 5.0, "dropout_prob": 0.0}
        for _ in range(4)
    ]
    coordinator = FedAvgCoordinator(
        num_workers=4,
        num_rounds=25,
        local_epochs=LOCAL_EPOCHS,
        batch_size=BATCH_SIZE,
        lr=LR,
        worker_profiles=profiles,
        non_iid=False,
        use_multiprocessing=False,
        use_synthetic=USE_SYNTHETIC,
        num_train_samples=NUM_TRAIN_SAMPLES,
        log_dir=LOG_DIR,
        experiment_name="camp2_convergence"
    )
    coordinator.run()


def campaign_3_heterogeneity():
    """
    Campagne 3 — Impact de l'hétérogénéité mobile.
    Compare une flotte homogène vs hétérogène (25% et 50% de stragglers).
    """
    print("\n" + "=" * 70)
    print("CAMPAGNE 3 — HÉTÉROGÉNÉITÉ MOBILE (stragglers)")
    print("=" * 70)

    configs = {
        "homogene": [
            {"compute_factor": 1.0, "network_delay_ms": 5.0, "dropout_prob": 0.0}
            for _ in range(4)
        ],
        "hetero_25pct": [
            {"compute_factor": 1.0, "network_delay_ms": 5.0, "dropout_prob": 0.0},
            {"compute_factor": 1.0, "network_delay_ms": 5.0, "dropout_prob": 0.0},
            {"compute_factor": 1.0, "network_delay_ms": 5.0, "dropout_prob": 0.0},
            {"compute_factor": 0.3, "network_delay_ms": 80.0, "dropout_prob": 0.0},  # Straggler
        ],
        "hetero_50pct": [
            {"compute_factor": 1.0, "network_delay_ms": 5.0, "dropout_prob": 0.0},
            {"compute_factor": 0.4, "network_delay_ms": 60.0, "dropout_prob": 0.0},  # Straggler
            {"compute_factor": 1.0, "network_delay_ms": 5.0, "dropout_prob": 0.0},
            {"compute_factor": 0.25, "network_delay_ms": 120.0, "dropout_prob": 0.0},  # Straggler fort
        ],
    }

    for label, profiles in configs.items():
        print(f"\n--- Configuration : {label} ---")
        coordinator = FedAvgCoordinator(
            num_workers=4,
            num_rounds=NUM_ROUNDS,
            local_epochs=LOCAL_EPOCHS,
            batch_size=BATCH_SIZE,
            lr=LR,
            worker_profiles=profiles,
            non_iid=False,
            use_multiprocessing=False,
            use_synthetic=USE_SYNTHETIC,
            num_train_samples=NUM_TRAIN_SAMPLES,
            log_dir=LOG_DIR,
            experiment_name=f"camp3_{label}"
        )
        coordinator.run()


def campaign_4_fault_tolerance():
    """
    Campagne 4 — Résilience aux déconnexions.
    4 workers avec 0%, 20% et 40% de probabilité de panne par round.
    """
    print("\n" + "=" * 70)
    print("CAMPAGNE 4 — RÉSILIENCE AUX DÉCONNEXIONS")
    print("=" * 70)

    for dropout_pct in [0, 20, 40]:
        dropout_prob = dropout_pct / 100.0
        print(f"\n--- Taux de déconnexion : {dropout_pct}% ---")
        profiles = [
            {"compute_factor": 1.0, "network_delay_ms": 10.0, "dropout_prob": dropout_prob}
            for _ in range(4)
        ]
        coordinator = FedAvgCoordinator(
            num_workers=4,
            num_rounds=20,
            local_epochs=LOCAL_EPOCHS,
            batch_size=BATCH_SIZE,
            lr=LR,
            worker_profiles=profiles,
            non_iid=False,
            use_multiprocessing=False,
            use_synthetic=USE_SYNTHETIC,
            num_train_samples=NUM_TRAIN_SAMPLES,
            log_dir=LOG_DIR,
            experiment_name=f"camp4_dropout{dropout_pct}pct"
        )
        coordinator.run()


def main():
    os.makedirs(LOG_DIR, exist_ok=True)
    
    global_start = time.perf_counter()
    print("╔══════════════════════════════════════════════════════════════════════╗")
    print("║  BANC DE SIMULATION FedAvg — Sujet n°10 : CNN distribués           ║")
    print("║  MFENJOU ANAS CHERIF — HIPERDAS M2 — UYI 2026/2027                ║")
    print("╚══════════════════════════════════════════════════════════════════════╝")

    campaign_1_scalability()
    campaign_2_convergence()
    campaign_3_heterogeneity()
    campaign_4_fault_tolerance()

    elapsed = time.perf_counter() - global_start
    print(f"\n{'='*70}")
    print(f"TOUTES LES CAMPAGNES TERMINÉES en {elapsed:.1f}s")
    print(f"Fichiers CSV générés dans : {LOG_DIR}")
    print(f"{'='*70}")


if __name__ == "__main__":
    main()
