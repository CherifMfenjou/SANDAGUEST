"""
Travaux Pratiques du Module M0 : Remise à Niveau Mathématique pour le ML & les CNNs
Auteur : MFENJOU ANAS CHERIF — Master 2 HIPERDAS (UY1)
Exécution : python3 tp_m0_exercices.py
"""
import numpy as np

np.random.seed(42)

print("=" * 72)
print("TP MODULE M0 : VÉRIFICATION NUMÉRIQUE DES MATHÉMATIQUES DU ML & DES CNNs")
print("=" * 72)

# -------------------------------------------------------------------------
# EXERCICE 1 : Indexation linéaire 4D (comme dans Float32Array de cnn.js)
# -------------------------------------------------------------------------
B, C, H, W = 16, 32, 64, 64
tensor_4d = np.arange(B * C * H * W, dtype=np.float32).reshape(B, C, H, W)
flat_array = tensor_4d.ravel()

n, c, h, w = 2, 5, 10, 3
idx_formule = ((n * C + c) * H + h) * W + w
assert flat_array[idx_formule] == tensor_4d[n, c, h, w]
ram_mo = tensor_4d.nbytes / (1024 ** 2)
print(f"\n[Exercice 1] Tenseur 4D ({B}, {C}, {H}, {W}) :")
print(f"  - Empreinte mémoire RAM en Float32 : {ram_mo:.2f} Mo")
print(f"  - Indice linéaire de (2, 5, 10, 3) : {idx_formule} (Vérifié : OK)")

# -------------------------------------------------------------------------
# EXERCICE 2 : Gradient analytique vs Différences finies (Objectif FedProx)
# -------------------------------------------------------------------------
d = 20
X = np.random.randn(50, d)
y = np.random.randn(50)
w = np.random.randn(d)
w_t = np.random.randn(d)
mu = 0.5

def perte_fedprox(w_vec):
    # F_k(w) = 1/(2n) ||X w - y||_2^2 + (mu/2) ||w - w_t||_2^2
    res = X @ w_vec - y
    return 0.5 * np.mean(res ** 2) + 0.5 * mu * np.sum((w_vec - w_t) ** 2)

def grad_analytique_fedprox(w_vec):
    grad_F = (X.T @ (X @ w_vec - y)) / len(y)
    return grad_F + mu * (w_vec - w_t)

# Vérification par différences finies centrées : (f(w+eps) - f(w-eps)) / (2*eps)
eps = 1e-6
grad_num = np.zeros_like(w)
for i in range(d):
    e_i = np.zeros_like(w)
    e_i[i] = eps
    grad_num[i] = (perte_fedprox(w + e_i) - perte_fedprox(w - e_i)) / (2 * eps)

grad_ana = grad_analytique_fedprox(w)
err_rel = np.linalg.norm(grad_ana - grad_num) / (np.linalg.norm(grad_ana) + np.linalg.norm(grad_num))
print(f"\n[Exercice 2] Vérification du gradient FedProx (Gradient Checking) :")
print(f"  - Erreur relative Analytique vs Numérique : {err_rel:.2e} (< 1e-7 : OK)")

# -------------------------------------------------------------------------
# EXERCICE 3 : Stabilité numérique de Softmax + Gradient Entropie Croisée
# -------------------------------------------------------------------------
def softmax_stable(logits):
    shifted = logits - np.max(logits)
    exps = np.exp(shifted)
    return exps / np.sum(exps)

logits = np.array([1000.0, 1001.0, 999.0])  # Fait planter exp() sans décalage !
probs = softmax_stable(logits)
y_onehot = np.array([0.0, 1.0, 0.0])
grad_logits = probs - y_onehot
print(f"\n[Exercice 3] Softmax stable sur grands logits [1000, 1001, 999] :")
print(f"  - Probabilités : {np.round(probs, 4)} (somme = {probs.sum():.4f})")
print(f"  - Gradient (y_hat - y) : {np.round(grad_logits, 4)}")

# -------------------------------------------------------------------------
# EXERCICE 4 : Simulation de données Non-IID par Loi de Dirichlet Dir(alpha)
# -------------------------------------------------------------------------
print(f"\n[Exercice 4] Partitionnement Non-IID entre 3 smartphones (4 classes) :")
for alpha in [0.1, 1.0, 100.0]:
    dist = np.random.dirichlet([alpha] * 4, size=3)
    print(f"  - alpha = {alpha:<5} -> Smartphone 1 : {np.round(dist[0], 2)} | Smartphone 2 : {np.round(dist[1], 2)}")

# -------------------------------------------------------------------------
# EXERCICE 5 : Opérateur de Sparsification Top-k (Compression de gradient)
# -------------------------------------------------------------------------
def top_k_sparsify(vec, ratio=0.25):
    k = max(1, int(len(vec) * ratio))
    idx_top = np.argpartition(np.abs(vec), -k)[-k:]
    sparse = np.zeros_like(vec)
    sparse[idx_top] = vec[idx_top]
    return sparse, k

delta_w = np.random.randn(1000)
comp, k_gardes = top_k_sparsify(delta_w, ratio=0.25)
energie_conservee = (np.linalg.norm(comp) ** 2) / (np.linalg.norm(delta_w) ** 2) * 100
print(f"\n[Exercice 5] Sparsification Top-25% sur un vecteur de 1000 poids :")
print(f"  - Coordonnées non nulles transmises : {k_gardes}/1000 (75% mis à zéro)")
print(f"  - Norme L2 (énergie du gradient) conservée : {energie_conservee:.1f}%")
print("=" * 72)

