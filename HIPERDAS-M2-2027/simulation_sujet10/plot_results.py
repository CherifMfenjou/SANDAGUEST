#!/usr/bin/env python3
"""
Génération automatique des graphiques scientifiques à partir des résultats expérimentaux.
Produit les figures haute résolution pour les diapositives de soutenance.

Usage :
    .venv/bin/python -m simulation_sujet10.plot_results
"""

import os
import sys
import csv
import matplotlib
matplotlib.use('Agg')  # Backend non-interactif pour serveur / headless
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
FIG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figures")

# Palette professionnelle
COLORS = {
    "primary": "#2563EB",
    "secondary": "#7C3AED",
    "accent": "#059669",
    "warning": "#D97706",
    "danger": "#DC2626",
    "neutral": "#6B7280",
    "ideal": "#9CA3AF",
}
COLOR_CYCLE = ["#2563EB", "#7C3AED", "#059669", "#D97706", "#DC2626"]


def load_csv(filepath):
    """Charge un fichier CSV de résultats en liste de dictionnaires."""
    rows = []
    with open(filepath, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            parsed = {}
            for k, v in row.items():
                try:
                    parsed[k] = float(v)
                except ValueError:
                    parsed[k] = v
            rows.append(parsed)
    return rows


def setup_figure(figsize=(10, 6)):
    """Configure une figure avec un style scientifique professionnel."""
    fig, ax = plt.subplots(figsize=figsize)
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    return fig, ax


def fig1_speedup_scaling():
    """
    Figure 1 — Temps d'exécution et Speedup pour N ∈ {1, 2, 4, 8} workers.
    """
    print("[Figure 1] Speedup et scalabilité...")
    worker_counts = []
    total_times = []

    for n in [1, 2, 4, 8]:
        path = os.path.join(LOG_DIR, f"camp1_N{n}.csv")
        if not os.path.exists(path):
            print(f"  ⚠ Fichier manquant : {path}")
            continue
        data = load_csv(path)
        t = sum(row["round_time_s"] for row in data if row["round"] > 0)
        worker_counts.append(n)
        total_times.append(t)

    if len(worker_counts) < 2:
        print("  ⚠ Données insuffisantes pour la figure 1.")
        return

    baseline = total_times[0]
    speedups = [baseline / t for t in total_times]
    ideal_speedups = [1.0 * n / worker_counts[0] for n in worker_counts]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))
    
    # Sous-figure gauche : Temps d'exécution
    bars = ax1.bar(range(len(worker_counts)), total_times, color=COLOR_CYCLE[:len(worker_counts)],
                   width=0.6, edgecolor='white', linewidth=1.5)
    ax1.set_xticks(range(len(worker_counts)))
    ax1.set_xticklabels([f"N={n}" for n in worker_counts])
    ax1.set_ylabel("Temps total (secondes)", fontsize=11)
    ax1.set_title("Temps d'exécution par configuration", fontsize=12, fontweight='bold')
    ax1.grid(True, alpha=0.3, axis='y', linestyle='--')
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)
    for bar, t in zip(bars, total_times):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
                 f"{t:.1f}s", ha='center', va='bottom', fontsize=10, fontweight='bold')

    # Sous-figure droite : Speedup
    ax2.plot(worker_counts, speedups, 'o-', color=COLORS["primary"], linewidth=2.5,
             markersize=10, label="Speedup mesuré", zorder=5)
    ax2.plot(worker_counts, ideal_speedups, '--', color=COLORS["ideal"], linewidth=1.5,
             label="Speedup idéal (linéaire)", alpha=0.7)
    ax2.fill_between(worker_counts, speedups, alpha=0.1, color=COLORS["primary"])
    ax2.set_xlabel("Nombre de workers (N)", fontsize=11)
    ax2.set_ylabel("Facteur d'accélération (Sp)", fontsize=11)
    ax2.set_title("Speedup parallèle FedAvg", fontsize=12, fontweight='bold')
    ax2.legend(loc='upper left', framealpha=0.9)
    ax2.grid(True, alpha=0.3, linestyle='--')
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)
    ax2.set_xticks(worker_counts)

    fig.suptitle("Campagne 1 — Scalabilité du Banc FedAvg", fontsize=14, fontweight='bold', y=1.02)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "fig1_speedup_scaling.png"), dpi=300, bbox_inches='tight')
    plt.close(fig)
    print("  ✓ fig1_speedup_scaling.png")


def fig2_convergence():
    """
    Figure 2 — Courbes de convergence (Test Accuracy & Test Loss) au fil des rounds.
    """
    print("[Figure 2] Convergence FedAvg...")
    path = os.path.join(LOG_DIR, "camp2_convergence.csv")
    if not os.path.exists(path):
        print(f"  ⚠ Fichier manquant : {path}")
        return

    data = load_csv(path)
    rounds = [row["round"] for row in data]
    acc = [row["test_accuracy"] for row in data]
    loss = [row["test_loss"] for row in data]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))

    # Accuracy
    ax1.plot(rounds, acc, 'o-', color=COLORS["accent"], linewidth=2.5, markersize=5, label="Test Accuracy")
    ax1.fill_between(rounds, acc, alpha=0.1, color=COLORS["accent"])
    ax1.set_xlabel("Round de communication", fontsize=11)
    ax1.set_ylabel("Accuracy (%)", fontsize=11)
    ax1.set_title("Précision sur le jeu de test", fontsize=12, fontweight='bold')
    ax1.legend(loc='lower right', framealpha=0.9)
    ax1.grid(True, alpha=0.3, linestyle='--')
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)

    # Loss
    ax2.plot(rounds, loss, 's-', color=COLORS["danger"], linewidth=2.5, markersize=5, label="Test Loss")
    ax2.fill_between(rounds, loss, alpha=0.1, color=COLORS["danger"])
    ax2.set_xlabel("Round de communication", fontsize=11)
    ax2.set_ylabel("Cross-Entropy Loss", fontsize=11)
    ax2.set_title("Perte sur le jeu de test", fontsize=12, fontweight='bold')
    ax2.legend(loc='upper right', framealpha=0.9)
    ax2.grid(True, alpha=0.3, linestyle='--')
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)

    fig.suptitle("Campagne 2 — Convergence FedAvg (4 workers, IID)", fontsize=14, fontweight='bold', y=1.02)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "fig2_convergence_rounds.png"), dpi=300, bbox_inches='tight')
    plt.close(fig)
    print("  ✓ fig2_convergence_rounds.png")


def fig3_heterogeneity():
    """
    Figure 3 — Impact de l'hétérogénéité (stragglers) sur le temps par round et l'accuracy finale.
    """
    print("[Figure 3] Hétérogénéité mobile...")
    labels = ["Homogène", "25% stragglers", "50% stragglers"]
    names = ["camp3_homogene", "camp3_hetero_25pct", "camp3_hetero_50pct"]
    
    avg_round_times = []
    final_accuracies = []
    all_round_times = []
    available_labels = []

    for label, name in zip(labels, names):
        path = os.path.join(LOG_DIR, f"{name}.csv")
        if not os.path.exists(path):
            print(f"  ⚠ Fichier manquant : {path}")
            continue
        data = load_csv(path)
        times = [row["round_time_s"] for row in data if row["round"] > 0]
        avg_round_times.append(np.mean(times))
        final_accuracies.append(data[-1]["test_accuracy"])
        all_round_times.append(times)
        available_labels.append(label)

    if len(available_labels) < 2:
        print("  ⚠ Données insuffisantes pour la figure 3.")
        return

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))

    # Temps moyen par round
    colors_bar = [COLORS["accent"], COLORS["warning"], COLORS["danger"]][:len(available_labels)]
    bars = ax1.bar(range(len(available_labels)), avg_round_times, color=colors_bar,
                   width=0.55, edgecolor='white', linewidth=1.5)
    ax1.set_xticks(range(len(available_labels)))
    ax1.set_xticklabels(available_labels, fontsize=10)
    ax1.set_ylabel("Temps moyen par round (s)", fontsize=11)
    ax1.set_title("Durée des rounds selon l'hétérogénéité", fontsize=12, fontweight='bold')
    ax1.grid(True, alpha=0.3, axis='y', linestyle='--')
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)
    for bar, t in zip(bars, avg_round_times):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02,
                 f"{t:.3f}s", ha='center', va='bottom', fontsize=10, fontweight='bold')

    # Accuracy finale
    bars2 = ax2.bar(range(len(available_labels)), final_accuracies, color=colors_bar,
                    width=0.55, edgecolor='white', linewidth=1.5)
    ax2.set_xticks(range(len(available_labels)))
    ax2.set_xticklabels(available_labels, fontsize=10)
    ax2.set_ylabel("Accuracy finale (%)", fontsize=11)
    ax2.set_title("Précision finale selon l'hétérogénéité", fontsize=12, fontweight='bold')
    ax2.grid(True, alpha=0.3, axis='y', linestyle='--')
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)
    for bar, a in zip(bars2, final_accuracies):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                 f"{a:.1f}%", ha='center', va='bottom', fontsize=10, fontweight='bold')

    fig.suptitle("Campagne 3 — Impact de l'hétérogénéité des smartphones", fontsize=14, fontweight='bold', y=1.02)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "fig3_heterogeneity_stragglers.png"), dpi=300, bbox_inches='tight')
    plt.close(fig)
    print("  ✓ fig3_heterogeneity_stragglers.png")


def fig4_fault_tolerance():
    """
    Figure 4 — Résilience aux déconnexions.
    Courbes de convergence avec 0%, 20% et 40% de pannes.
    """
    print("[Figure 4] Tolérance aux pannes...")
    configs = {
        "0% dropout": "camp4_dropout0pct",
        "20% dropout": "camp4_dropout20pct",
        "40% dropout": "camp4_dropout40pct",
    }

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))
    colors = [COLORS["accent"], COLORS["warning"], COLORS["danger"]]
    found = 0

    for i, (label, name) in enumerate(configs.items()):
        path = os.path.join(LOG_DIR, f"{name}.csv")
        if not os.path.exists(path):
            print(f"  ⚠ Fichier manquant : {path}")
            continue
        data = load_csv(path)
        rounds = [row["round"] for row in data]
        acc = [row["test_accuracy"] for row in data]
        loss = [row["test_loss"] for row in data]
        
        ax1.plot(rounds, acc, 'o-', color=colors[i], linewidth=2, markersize=4, label=label)
        ax2.plot(rounds, loss, 's-', color=colors[i], linewidth=2, markersize=4, label=label)
        found += 1

    if found < 2:
        print("  ⚠ Données insuffisantes pour la figure 4.")
        plt.close(fig)
        return

    ax1.set_xlabel("Round de communication", fontsize=11)
    ax1.set_ylabel("Accuracy (%)", fontsize=11)
    ax1.set_title("Précision face aux déconnexions", fontsize=12, fontweight='bold')
    ax1.legend(framealpha=0.9)
    ax1.grid(True, alpha=0.3, linestyle='--')
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)

    ax2.set_xlabel("Round de communication", fontsize=11)
    ax2.set_ylabel("Cross-Entropy Loss", fontsize=11)
    ax2.set_title("Perte face aux déconnexions", fontsize=12, fontweight='bold')
    ax2.legend(framealpha=0.9)
    ax2.grid(True, alpha=0.3, linestyle='--')
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)

    fig.suptitle("Campagne 4 — Tolérance aux pannes réseau", fontsize=14, fontweight='bold', y=1.02)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "fig4_fault_tolerance.png"), dpi=300, bbox_inches='tight')
    plt.close(fig)
    print("  ✓ fig4_fault_tolerance.png")


def fig5_network_overhead():
    """
    Figure 5 — Volume réseau cumulé échangé (Mo).
    """
    print("[Figure 5] Volume réseau cumulé...")
    path = os.path.join(LOG_DIR, "camp2_convergence.csv")
    if not os.path.exists(path):
        print(f"  ⚠ Fichier manquant : {path}")
        return

    data = load_csv(path)
    rounds = [row["round"] for row in data]
    cum_mb = [row["cum_payload_bytes"] / (1024 * 1024) for row in data]

    fig, ax = setup_figure(figsize=(10, 5.5))

    ax.plot(rounds, cum_mb, 'o-', color=COLORS["secondary"], linewidth=2.5, markersize=6, label="Volume cumulé")
    ax.fill_between(rounds, cum_mb, alpha=0.15, color=COLORS["secondary"])
    ax.set_xlabel("Round de communication", fontsize=11)
    ax.set_ylabel("Volume cumulé échangé (Mo)", fontsize=11)
    ax.set_title("Campagne 5 — Coût réseau du protocole FedAvg", fontsize=14, fontweight='bold')
    ax.legend(framealpha=0.9)

    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "fig5_network_overhead.png"), dpi=300, bbox_inches='tight')
    plt.close(fig)
    print("  ✓ fig5_network_overhead.png")


def main():
    os.makedirs(FIG_DIR, exist_ok=True)

    print("╔══════════════════════════════════════════════════════════════════════╗")
    print("║  GÉNÉRATION DES GRAPHIQUES — Sujet n°10 : CNN distribués           ║")
    print("╚══════════════════════════════════════════════════════════════════════╝")
    print()

    fig1_speedup_scaling()
    fig2_convergence()
    fig3_heterogeneity()
    fig4_fault_tolerance()
    fig5_network_overhead()

    print(f"\nToutes les figures ont été générées dans : {FIG_DIR}")


if __name__ == "__main__":
    main()
