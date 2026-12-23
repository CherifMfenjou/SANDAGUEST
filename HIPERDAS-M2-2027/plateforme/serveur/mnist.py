"""
Chargement et partitionnement statistique déterministe du jeu de données MNIST.

Supporte trois régimes expérimentaux :
  - `iid`               : tirage uniforme sans remise.
  - `non_iid_shards`    : 2 classes dominantes par partition (Label Skew sévère).
  - `non_iid_dirichlet` : distribution de Dirichlet Dir(alpha) sur les classes.
"""

from __future__ import annotations

import os
import numpy as np

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DOSSIER = os.environ.get("MNIST_DIR", os.path.join(RACINE, "fedavg_reel", "data", "MNIST", "raw"))


def _lire_images(chemin: str) -> np.ndarray:
    with open(chemin, "rb") as f:
        _, n, h, w = np.frombuffer(f.read(16), dtype=">i4")
        return np.frombuffer(f.read(), dtype=np.uint8).reshape(n, h * w)


def _lire_labels(chemin: str) -> np.ndarray:
    with open(chemin, "rb") as f:
        f.read(8)
        return np.frombuffer(f.read(), dtype=np.uint8).astype(np.int64)


def charger() -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Charge MNIST brut depuis les fichiers IDX locaux.

    Returns:
        Tuple (x_train uint8 (60000, 784), y_train, x_test uint8 (10000, 784), y_test).
    """
    xtr = _lire_images(os.path.join(DOSSIER, "train-images-idx3-ubyte"))
    ytr = _lire_labels(os.path.join(DOSSIER, "train-labels-idx1-ubyte"))
    xte = _lire_images(os.path.join(DOSSIER, "t10k-images-idx3-ubyte"))
    yte = _lire_labels(os.path.join(DOSSIER, "t10k-labels-idx1-ubyte"))
    return xtr, ytr, xte, yte


def partitionner(
    y: np.ndarray,
    nb_parts: int,
    taille: int,
    non_iid: bool = False,
    seed: int = 0,
    strategy: str | None = None,
    dirichlet_alpha: float = 0.5,
) -> list[np.ndarray]:
    """Découpe le jeu d'entraînement en `nb_parts` partitions reproductibles.

    Args:
        y: Vecteur des étiquettes (0..9).
        nb_parts: Nombre de fragments à créer.
        taille: Nombre d'échantillons visé par fragment.
        non_iid: Rétrocompatibilité booléenne (utilisée si `strategy` est None).
        seed: Graine déterministe.
        strategy: 'iid', 'non_iid_shards' ou 'non_iid_dirichlet'.
        dirichlet_alpha: Paramètre de concentration α pour Dirichlet.

    Returns:
        Liste de `nb_parts` tableaux d'indices NumPy.
    """
    mode = strategy or ("non_iid_shards" if non_iid else "iid")
    rng = np.random.default_rng(seed)

    if mode == "iid":
        total = min(len(y), nb_parts * taille)
        idx = rng.permutation(len(y))[:total]
        return [idx[i * taille:(i + 1) * taille] for i in range(nb_parts) if i * taille < total]

    par_classe = [rng.permutation(np.where(y == c)[0]) for c in range(10)]
    curseurs = [0] * 10
    parts: list[np.ndarray] = []

    if mode == "non_iid_dirichlet":
        for _ in range(nb_parts):
            props = rng.dirichlet(np.full(10, max(dirichlet_alpha, 1e-3)))
            counts = np.floor(props * taille).astype(int)
            # Compléter l'arrondi sur la classe dominante
            counts[int(np.argmax(props))] += taille - int(counts.sum())
            morceaux = []
            for c, n in enumerate(counts):
                if n <= 0:
                    continue
                pool_c = par_classe[c]
                debut = curseurs[c] % max(1, len(pool_c) - n)
                morceaux.append(pool_c[debut:debut + n])
                curseurs[c] += n
            parts.append(rng.permutation(np.concatenate(morceaux)))
        return parts

    # Par défaut : non_iid_shards (2 classes par fragment)
    for i in range(nb_parts):
        classes = [(2 * i) % 10, (2 * i + 1) % 10]
        morceaux = []
        for c in classes:
            n = taille // 2
            pool_c = par_classe[c]
            debut = curseurs[c] % max(1, len(pool_c) - n)
            morceaux.append(pool_c[debut:debut + n])
            curseurs[c] += n
        parts.append(rng.permutation(np.concatenate(morceaux)))
    return parts
