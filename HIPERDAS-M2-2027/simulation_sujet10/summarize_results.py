#!/usr/bin/env python3
"""Construit les tableaux de résultats à partir des CSV de logs/."""

import csv
import os
from statistics import mean

LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")


def load(name):
    path = os.path.join(LOG_DIR, name)
    with open(path) as f:
        return list(csv.DictReader(f))


def f(row, key):
    return float(row[key])


def main():
    print("=== CAMPAGNE 1 — Scalabilité (15 rounds, MNIST 10k, IID) ===")
    print(f"{'N':>4} {'Acc. finale %':>14} {'Loss finale':>12} {'Temps total s':>14} {'Temps/round s':>14} {'Speedup':>10} {'Volume Mo':>12}")
    t1 = None
    for n in [1, 2, 4, 8]:
        rows = [r for r in load(f"camp1_N{n}.csv") if int(float(r["round"])) > 0]
        last = rows[-1]
        total = sum(f(r, "round_time_s") for r in rows)
        avg = mean(f(r, "round_time_s") for r in rows)
        if t1 is None:
            t1 = total
        sp = t1 / total
        vol = f(last, "cum_payload_bytes") / (1024 * 1024)
        print(f"{n:4d} {f(last,'test_accuracy'):14.2f} {f(last,'test_loss'):12.4f} {total:14.1f} {avg:14.3f} {sp:10.2f} {vol:12.2f}")

    print("\n=== CAMPAGNE 2 — Convergence (4 workers, 25 rounds) ===")
    print(f"{'Round':>6} {'Acc. %':>10} {'Loss':>10} {'Temps s':>10} {'Workers':>8} {'Payload Ko':>12}")
    for r in load("camp2_convergence.csv"):
        rnd = int(float(r["round"]))
        if rnd in (0, 1, 2, 3, 5, 10, 15, 20, 25) or rnd == int(float(load("camp2_convergence.csv")[-1]["round"])):
            print(f"{rnd:6d} {f(r,'test_accuracy'):10.2f} {f(r,'test_loss'):10.4f} {f(r,'round_time_s'):10.2f} {int(float(r['num_contributors'])):8d} {f(r,'total_payload_bytes')/1024:12.1f}")

    print("\n=== CAMPAGNE 3 — Hétérogénéité (4 workers, 15 rounds) ===")
    print(f"{'Config':<18} {'Acc. finale %':>14} {'Temps/round s':>14} {'Temps max worker s':>20}")
    for label, name in [
        ("Homogène", "camp3_homogene.csv"),
        ("25% stragglers", "camp3_hetero_25pct.csv"),
        ("50% stragglers", "camp3_hetero_50pct.csv"),
    ]:
        rows = [r for r in load(name) if int(float(r["round"])) > 0]
        last = rows[-1]
        print(f"{label:<18} {f(last,'test_accuracy'):14.2f} {mean(f(r,'round_time_s') for r in rows):14.3f} {mean(f(r,'max_worker_time_s') for r in rows):20.3f}")

    print("\n=== CAMPAGNE 4 — Déconnexions (4 workers, 20 rounds) ===")
    print(f"{'Dropout':>8} {'Acc. finale %':>14} {'Absents moy.':>14} {'Rounds 0 contrib.':>18}")
    for pct in [0, 20, 40]:
        rows = [r for r in load(f"camp4_dropout{pct}pct.csv") if int(float(r["round"])) > 0]
        last = rows[-1]
        absents = mean(f(r, "num_absent") for r in rows)
        zero = sum(1 for r in rows if int(float(r["num_contributors"])) == 0)
        print(f"{pct:7d}% {f(last,'test_accuracy'):14.2f} {absents:14.2f} {zero:18d}")


if __name__ == "__main__":
    main()
