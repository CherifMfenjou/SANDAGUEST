"""
Démonstration — Webinaire 8 « Prédire les épidémies : Peut-on vraiment prédire une épidémie avec l'IA ? »
Modèle mécaniste compartimental SIWR (Choléra + Pluviométrie + Eau) vs Machine Learning + Incertitude

DONNÉES ENTIÈREMENT SYNTHÉTIQUES ET PÉDAGOGIQUES illustrant le cas pratique du Webinaire 8 :
Choléra au Cameroun (pluviométrie + population + historique des cas + accès à l'eau + mobilité -> risque).
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.dirname(os.path.abspath(__file__))

def simuler_cholera_siwr(T=120, seed=42):
    rng = np.random.default_rng(seed)
    t = np.arange(T)
    # Pluviométrie saisonnière avec un choc de fortes pluies à t=45..65
    pluie = np.clip(0.3 + 0.4 * np.sin(2 * np.pi * t / 52.0) + 1.4 * np.exp(-0.5 * ((t - 52) / 5.0) ** 2) + rng.normal(0, 0.08, T), 0, None)
    
    N = 100000.0
    S, I, R, W = np.zeros(T), np.zeros(T), np.zeros(T), np.zeros(T)
    S[0], I[0], R[0], W[0] = N - 25.0, 25.0, 0.0, 0.1
    
    beta_h = 0.22      # transmission inter-humaine directe
    beta_w = 0.45      # transmission hydrique (eau contaminée)
    gamma = 0.35       # taux de guérison hebdomadaire
    xi = 0.25          # décroissance bactérienne dans l'eau
    
    incidences = np.zeros(T)
    for k in range(T - 1):
        # La pluie accrue par le manque d'accès à l'eau augmente la contamination hydrique
        force_infection = (beta_h * I[k] / N) + beta_w * (W[k] / (1.0 + W[k])) * (1.0 + 0.8 * pluie[k])
        nouveaux_cas = rng.poisson(max(1.0, S[k] * force_infection))
        nouveaux_cas = min(nouveaux_cas, S[k])
        gueris = min(I[k], rng.poisson(max(0.5, gamma * I[k])))
        
        S[k + 1] = S[k] - nouveaux_cas
        I[k + 1] = I[k] + nouveaux_cas - gueris
        R[k + 1] = R[k] + gueris
        W[k + 1] = max(0.0, (1.0 - xi) * W[k] + 0.002 * I[k] * (1.0 + pluie[k]))
        incidences[k + 1] = nouveaux_cas

    return t, pluie, incidences

def main():
    t, pluie, cas = simuler_cholera_siwr()
    split = 75
    
    # Modèle ML autoregressif avec covariable pluie (Moindres carrés régularisés sur log-cas)
    y_log = np.log1p(cas)
    X_list, y_list = [], []
    for k in range(3, len(cas)):
        X_list.append([1.0, y_log[k-1], y_log[k-2], pluie[k-1], pluie[k-2]])
        y_list.append(y_log[k])
    X = np.array(X_list)
    y = np.array(y_list)
    
    X_tr, y_tr = X[:split-3], y[:split-3]
    w = np.linalg.solve(X_tr.T @ X_tr + 0.1 * np.eye(X.shape[1]), X_tr.T @ y_tr)
    y_pred_log = X @ w
    resid_std = np.std(y_tr - y_pred_log[:split-3])
    
    cas_pred = np.expm1(y_pred_log)
    cas_up = np.expm1(y_pred_log + 1.96 * resid_std)
    cas_low = np.expm1(np.maximum(0, y_pred_log - 1.96 * resid_std))
    t_pred = t[3:]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.5, 4.8), sharex=True, gridspec_kw={"height_ratios": [1, 2.2]})
    ax1.bar(t, pluie, color="#0284c7", alpha=0.65, label="Indice pluviométrique & inondation")
    ax1.axvline(split, color="#e11d48", linestyle="--", linewidth=1.2)
    ax1.set_ylabel("Pluie (norm.)")
    ax1.legend(loc="upper left", fontsize=8)
    ax1.grid(alpha=0.25)
    ax1.set_title("Cas pratique Choléra (Cameroun) : Couplage Pluviométrie — Modèle SIWR & Prévision avec Incertitude (IC 95%)", fontsize=9.5)

    ax2.plot(t, cas, "k-o", markersize=3, linewidth=1.2, label="Cas hebdomadaires observés (vérité terrain simulée)")
    ax2.plot(t_pred[split-3:], cas_pred[split-3:], color="#e11d48", linewidth=2.0, label="Prévision hybride ML + Pluie (hors échantillon)")
    ax2.fill_between(t_pred[split-3:], cas_low[split-3:], cas_up[split-3:], color="#e11d48", alpha=0.22, label="Intervalle de prédiction à 95% (Quantification d'incertitude)")
    ax2.axvline(split, color="#e11d48", linestyle="--", linewidth=1.2, label="Horizon de coupure (Début de prévision)")
    ax2.set_xlabel("Semaine épidémiologique")
    ax2.set_ylabel("Nouveaux cas / semaine")
    ax2.legend(loc="upper left", fontsize=8)
    ax2.grid(alpha=0.25)

    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_prevision_cholera_incertitude.png"), dpi=200)
    print("Figure générée avec succès : fig_prevision_cholera_incertitude.png")

if __name__ == "__main__":
    main()

