"""
Démonstration — Webinaire 3 « Garbage in, garbage out »
Base A (95 % complète mais biaisée) vs Base B (70 % complète mais représentative)

DONNÉES ENTIÈREMENT SYNTHÉTIQUES ET FICTIVES : aucune donnée réelle de surveillance
du choléra n'est utilisée. Le générateur est un modèle jouet conçu pour illustrer
un mécanisme (biais de sélection + extrapolation), pas pour estimer un risque réel.

Auteur : MFENJOU Anas Cherif — UY1 / HIPERDAS
Exécution : ../../../.venv/bin/python demo_base_A_vs_B.py
Dépendances : numpy, matplotlib
"""
import json
import os

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.dirname(os.path.abspath(__file__))
STRATES = ["Urbain", "Périurbain", "Rural inondable", "Rural enclavé"]
# Accès moyen à l'eau améliorée et densité (log, centrée) par strate — valeurs fictives
EAU_MOY = np.array([0.85, 0.65, 0.35, 0.25])
DENS_MOY = np.array([1.5, 0.5, -0.5, -1.2])
FEATURES = ["cas_sem_prec", "anomalie_pluie", "acces_eau", "densite"]


def generer(n, poids_strates, rng):
    """Génère n enregistrements « aire de santé × semaine » (fictifs)."""
    s = rng.choice(4, size=n, p=poids_strates)
    a = 12 * EAU_MOY[s]
    eau = rng.beta(a, 12 - a)                      # accès à l'eau ∈ (0,1)
    pluie = rng.normal(0, 1, n)                     # anomalie pluviométrique standardisée
    dens = DENS_MOY[s] + rng.normal(0, 0.4, n)
    cas = rng.normal(0, 1, n)                       # log-cas semaine précédente (standardisé)
    # Vrai mécanisme (inconnu du modélisateur) : la pluie n'est dangereuse
    # que là où l'accès à l'eau est faible  -> interaction pluie × (1 - eau)
    logit = -2.2 + 0.9 * cas + 2.2 * pluie * (1 - eau) + 0.3 * dens - 1.0 * eau
    y = rng.random(n) < 1 / (1 + np.exp(-logit))   # flambée la semaine suivante
    X = np.column_stack([cas, pluie, eau, dens])
    return X, y.astype(float), s


def masquer(X, taux, rng):
    Xm = X.copy()
    Xm[rng.random(X.shape) < taux] = np.nan
    return Xm


def preparer(Xm, strategie, med=None):
    """Retourne la matrice prête pour le modèle selon la stratégie de traitement des manquants."""
    if med is None:
        med = np.nanmedian(Xm, axis=0)
    miss = np.isnan(Xm)
    Xi = np.where(miss, med, Xm)
    if strategie == "indicateurs":
        Xi = np.column_stack([Xi, miss.astype(float)])
    return Xi, med


def ajuster(X, y, l2=1e-3, it=3000, lr=0.5):
    """Régression logistique (descente de gradient, NumPy pur)."""
    mu, sd = X.mean(0), X.std(0) + 1e-9
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    w = np.zeros(Z.shape[1])
    for _ in range(it):
        p = 1 / (1 + np.exp(-Z @ w))
        g = Z.T @ (p - y) / len(y) + l2 * np.r_[0, w[1:]]
        w -= lr * g
    return w, mu, sd


def predire(modele, X):
    w, mu, sd = modele
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    return 1 / (1 + np.exp(-Z @ w))


def auc(y, p):
    """AUC ROC via la statistique de Mann–Whitney."""
    ordre = np.argsort(p)
    rangs = np.empty(len(p))
    rangs[ordre] = np.arange(1, len(p) + 1)
    n1 = y.sum()
    n0 = len(y) - n1
    return (rangs[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def sensibilite_budget(y, p, budget=0.20):
    """Part des flambées réelles captées si l'on n'alerte que les 20 % d'aires les plus à risque."""
    seuil = np.quantile(p, 1 - budget)
    return (p[y == 1] >= seuil).mean()


def une_experience(graine):
    rng = np.random.default_rng(graine)
    Xt, yt, st = generer(20000, [0.25] * 4, rng)               # population cible (test)
    XA, yA, _ = generer(4000, [0.55, 0.35, 0.07, 0.03], rng)   # Base A : biais de couverture
    XB, yB, _ = generer(4000, [0.25] * 4, rng)                 # Base B : représentative
    XA = masquer(XA, 0.05, rng)                                # 95 % de cellules renseignées
    XB = masquer(XB, 0.30, rng)                                # 70 % de cellules renseignées

    configs = {}
    XAi, medA = preparer(XA, "mediane")
    configs["A : imputation médiane"] = (ajuster(XAi, yA), "mediane", medA)
    cc = ~np.isnan(XB).any(1)
    configs["B : cas complets"] = (ajuster(XB[cc], yB[cc]), "mediane", np.nanmedian(XB, 0))
    XBi, medB = preparer(XB, "mediane")
    configs["B : imputation médiane"] = (ajuster(XBi, yB), "mediane", medB)
    XBk, _ = preparer(XB, "indicateurs", medB)
    configs["B : médiane + indicateurs"] = (ajuster(XBk, yB), "indicateurs", medB)

    res = {"n_cas_complets_B": int(cc.sum())}
    for nom, (mod, strat, med) in configs.items():
        Xtt = Xt if strat == "mediane" else np.column_stack([Xt, np.zeros_like(Xt)])
        p = predire(mod, Xtt)
        r = {"auc": auc(yt, p), "sens20": sensibilite_budget(yt, p)}
        for k in range(4):
            m = st == k
            r[f"auc_{k}"] = auc(yt[m], p[m])
            r[f"pred_{k}"] = p[m].mean()
            r[f"obs_{k}"] = yt[m].mean()
            r[f"part_alertes_{k}"] = (p[m] >= np.quantile(p, 0.8)).mean()
        res[nom] = r
    return res


def main():
    runs = [une_experience(g) for g in range(20)]
    noms = [k for k in runs[0] if k != "n_cas_complets_B"]
    cles = list(runs[0][noms[0]].keys())
    synth = {}
    for n in noms:
        synth[n] = {c: (float(np.mean([r[n][c] for r in runs])),
                        float(np.std([r[n][c] for r in runs]))) for c in cles}
    synth["n_cas_complets_B_moyen"] = float(np.mean([r["n_cas_complets_B"] for r in runs]))
    with open(os.path.join(OUT, "resultats.json"), "w") as f:
        json.dump(synth, f, indent=2, ensure_ascii=False)

    # ---------- Affichage console ----------
    print(f"Lignes complètes conservées dans B (cas complets) : {synth['n_cas_complets_B_moyen']:.0f} / 4000")
    print(f"{'Configuration':32s} {'AUC':>12s} {'Sens@20%':>12s} " +
          " ".join(f"{'AUC '+s[:9]:>14s}" for s in STRATES))
    for n in noms:
        d = synth[n]
        print(f"{n:32s} {d['auc'][0]:.3f}±{d['auc'][1]:.3f} {d['sens20'][0]:.3f}±{d['sens20'][1]:.3f} " +
              " ".join(f"{d[f'auc_{k}'][0]:>14.3f}" for k in range(4)))
    print("\nCalibration (incidence prédite / observée) par strate :")
    for n in noms:
        d = synth[n]
        print(f"  {n:32s} " + "  ".join(f"{d[f'pred_{k}'][0]:.3f}/{d[f'obs_{k}'][0]:.3f}" for k in range(4)))

    # ---------- Figure 1 : AUC par strate ----------
    sel = ["A : imputation médiane", "B : cas complets", "B : imputation médiane"]
    couleurs = ["#e11d48", "#94a3b8", "#0e7490"]
    x = np.arange(4)
    fig, ax = plt.subplots(figsize=(8, 3.6))
    for i, (n, c) in enumerate(zip(sel, couleurs)):
        v = [synth[n][f"auc_{k}"][0] for k in range(4)]
        e = [synth[n][f"auc_{k}"][1] for k in range(4)]
        ax.bar(x + (i - 1) * 0.27, v, 0.27, yerr=e, color=c, label=n, capsize=2)
    ax.set_xticks(x, STRATES)
    ax.set_ylim(0.5, 0.9)
    ax.set_ylabel("AUC (population cible)")
    ax.set_title("Discrimination par strate — données fictives, 20 répétitions")
    ax.legend(fontsize=8, loc="upper right")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_auc_strates.png"), dpi=200)

    # ---------- Figure 2 : calibration par strate ----------
    fig, ax = plt.subplots(figsize=(8, 3.6))
    obs = [synth["B : imputation médiane"][f"obs_{k}"][0] for k in range(4)]
    ax.plot(x, obs, "k--o", label="Incidence observée (vérité simulée)")
    for n, c in zip(["A : imputation médiane", "B : imputation médiane"], ["#e11d48", "#0e7490"]):
        ax.plot(x, [synth[n][f"pred_{k}"][0] for k in range(4)], "-s", color=c, label=f"Prédit — {n}")
    ax.set_xticks(x, STRATES)
    ax.set_ylabel("Probabilité moyenne de flambée")
    ax.set_title("Calibration par strate — données fictives")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_calibration_strates.png"), dpi=200)


if __name__ == "__main__":
    main()

