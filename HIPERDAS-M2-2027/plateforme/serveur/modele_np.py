"""
CNN minimal en NumPy pur — miroir mathématique exact de `web/cnn.js`.

Architecture (11 738 paramètres float32, soit 46 952 octets en dense) :
  - Entrée  : 1 x 28 x 28 (normalisée avec MEAN=0.1307, STD=0.3081)
  - Conv2D  : 8 filtres 5x5, stride 1, valid -> 8 x 24 x 24 -> ReLU
  - MaxPool : fenêtre 2x2, stride 2          -> 8 x 12 x 12 (1 152 features)
  - Dense   : 1 152 -> 10                    -> Softmax + Entropie croisée

Supporte l'entraînement local SGD (FedAvg) ainsi que la régularisation proximale
FedProx (Li et al., MLSys 2020) :
  g_prox = g_local + mu_prox * (w - w_global)

Ordre du vecteur plat : W1[8, 25] | b1[8] | W2[10, 1152] | b2[10].
"""

from __future__ import annotations

import numpy as np

C = 8                 # Nombre de filtres convolutifs
K = 5                 # Taille du noyau de convolution
H = 28                # Hauteur / largeur de l'image d'entrée
HC = H - K + 1        # 24 : dimension spatiale post-convolution
HP = HC // 2          # 12 : dimension spatiale post-pooling
F = C * HP * HP       # 1152 : dimension du vecteur aplati
NCLS = 10             # Nombre de classes (MNIST)

SIZES = [C * K * K, C, NCLS * F, NCLS]
NUM_PARAMS = int(sum(SIZES))  # 11 738 paramètres
DENSE_BYTES = NUM_PARAMS * 4  # 46 952 octets

MEAN, STD = 0.1307, 0.3081


def init_params(seed: int = 0) -> np.ndarray:
    """Initialisation He/Xavier uniforme strictement déterministe.

    Args:
        seed: Graine du générateur pseudo-aléatoire NumPy.

    Returns:
        Vecteur plat float32 de taille NUM_PARAMS (11 738).
    """
    rng = np.random.default_rng(seed)
    w1 = rng.uniform(-1.0, 1.0, C * K * K) * np.sqrt(6.0 / (K * K))
    b1 = np.zeros(C)
    w2 = rng.uniform(-1.0, 1.0, NCLS * F) * np.sqrt(6.0 / (F + NCLS))
    b2 = np.zeros(NCLS)
    return np.concatenate([w1, b1, w2, b2]).astype(np.float32)


def unpack(p: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Découpe le vecteur plat en vues (W1, b1, W2, b2)."""
    o = np.cumsum([0] + SIZES)
    w1 = p[o[0]:o[1]].reshape(C, K * K)
    b1 = p[o[1]:o[2]]
    w2 = p[o[2]:o[3]].reshape(NCLS, F)
    b2 = p[o[3]:o[4]]
    return w1, b1, w2, b2


def normaliser(x_u8: np.ndarray) -> np.ndarray:
    """Convertit un lot uint8 (N, 784) en float32 (N, 28, 28) normalisé."""
    return ((x_u8.reshape(-1, H, H).astype(np.float32) / 255.0) - MEAN) / STD


def _patches(x: np.ndarray) -> np.ndarray:
    """Extrait les fenêtres im2col : (N, 28, 28) -> (N, 576, 25)."""
    n = x.shape[0]
    s = x.strides
    view = np.lib.stride_tricks.as_strided(
        x, shape=(n, HC, HC, K, K), strides=(s[0], s[1], s[2], s[1], s[2]), writeable=False
    )
    return view.reshape(n, HC * HC, K * K)


def _forward(p: np.ndarray, x: np.ndarray):
    """Passe avant complète retournant les activations intermédiaires."""
    w1, b1, w2, b2 = unpack(p)
    pt = _patches(x)                                   # (N, 576, 25)
    z1 = pt @ w1.T + b1                                # (N, 576, 8)
    z1 = z1.transpose(0, 2, 1).reshape(-1, C, HC, HC)  # (N, 8, 24, 24)
    a1 = np.maximum(z1, 0)
    blocs = a1.reshape(-1, C, HP, 2, HP, 2)
    pool = blocs.max(axis=(3, 5))                      # (N, 8, 12, 12)
    flat = pool.reshape(-1, F)
    logits = flat @ w2.T + b2
    return pt, z1, a1, pool, flat, logits


def _softmax(z: np.ndarray) -> np.ndarray:
    """Softmax numériquement stable par soustraction du maximum."""
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def loss_and_grad(p: np.ndarray, x: np.ndarray, y: np.ndarray) -> tuple[float, np.ndarray]:
    """Calcule la perte moyenne (entropie croisée) et son gradient exact.

    Complexity:
        Temps O(N * C * HC^2 * K^2 + N * NCLS * F), mémoire O(N * C * HC^2).
    """
    n = x.shape[0]
    w1, b1, w2, b2 = unpack(p)
    pt, z1, a1, pool, flat, logits = _forward(p, x)
    prob = _softmax(logits)
    loss = -np.log(prob[np.arange(n), y] + 1e-12).mean()

    d = prob.copy()
    d[np.arange(n), y] -= 1.0
    d /= n                                             # (N, 10)
    gw2 = d.T @ flat
    gb2 = d.sum(0)
    dflat = d @ w2                                     # (N, 1152)

    # Routage déterministe du gradient vers le premier maximum de chaque fenêtre 2x2
    fen = a1.reshape(-1, C, HP, 2, HP, 2).transpose(0, 1, 2, 4, 3, 5).reshape(-1, C, HP, HP, 4)
    arg = fen.argmax(axis=-1)
    un = (np.arange(4) == arg[..., None]).astype(a1.dtype)
    da1 = un * dflat.reshape(-1, C, HP, HP, 1)
    da1 = da1.reshape(-1, C, HP, HP, 2, 2).transpose(0, 1, 2, 4, 3, 5).reshape(-1, C, HC, HC)
    dz1 = da1 * (z1 > 0)
    dz1 = dz1.reshape(-1, C, HC * HC)                  # (N, 8, 576)
    gw1 = np.einsum("ncp,npk->ck", dz1, pt)
    gb1 = dz1.sum(axis=(0, 2))
    g = np.concatenate([gw1.ravel(), gb1, gw2.ravel(), gb2]).astype(np.float32)
    return float(loss), g


def entrainer(
    p: np.ndarray,
    x_u8: np.ndarray,
    y: np.ndarray,
    epochs: int = 1,
    batch: int = 32,
    lr: float = 0.05,
    seed: int = 0,
    mu_prox: float = 0.0,
) -> tuple[np.ndarray, float]:
    """Entraînement local SGD (FedAvg si mu_prox == 0, FedProx si mu_prox > 0).

    Args:
        p: Vecteur de poids globaux initiaux w_t (non muté).
        x_u8: Images uint8 (N, 784).
        y: Étiquettes entières (N,).
        epochs: Nombre d'époques locales E.
        batch: Taille de mini-lot B.
        lr: Taux d'apprentissage η.
        seed: Graine déterministe pour la permutation des mini-lots.
        mu_prox: Coefficient proximal μ de FedProx (0.0 pour FedAvg).

    Returns:
        Tuple (poids_locaux float32, perte_moyenne).
    """
    w_global = p.astype(np.float32).copy()
    w_local = w_global.copy()
    x = normaliser(x_u8)
    rng = np.random.default_rng(seed)
    pertes: list[float] = []
    for _ in range(epochs):
        idx = rng.permutation(len(y))
        for s in range(0, len(idx), batch):
            b = idx[s:s + batch]
            loss, g = loss_and_grad(w_local, x[b], y[b])
            if mu_prox > 0.0:
                g = g + mu_prox * (w_local - w_global)
            w_local -= lr * g
            pertes.append(loss)
    return w_local, float(np.mean(pertes)) if pertes else 0.0


def evaluer(
    p: np.ndarray,
    x_u8: np.ndarray,
    y: np.ndarray,
    lot: int = 1000,
) -> tuple[float, float]:
    """Évalue un vecteur de poids sur un jeu de test et retourne (perte, précision %)."""
    pertes, ok = 0.0, 0
    for s in range(0, len(y), lot):
        x = normaliser(x_u8[s:s + lot])
        yy = y[s:s + lot]
        *_, logits = _forward(p, x)
        prob = _softmax(logits)
        pertes += float(-np.log(prob[np.arange(len(yy)), yy] + 1e-12).sum())
        ok += int((logits.argmax(1) == yy).sum())
    return pertes / len(y), 100.0 * ok / len(y)
