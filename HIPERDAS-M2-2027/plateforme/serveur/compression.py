"""
Compression par sparsification Top-k avec mémoire résiduelle (Error Feedback).

Protocole mathématique (Aji & Heafield 2017, Stich et al. 2018, Karimireddy et al. 2019) :
  1. À partir de la mise à jour locale brute Δw_t = w_local - w_global :
     u_t = Δw_t + e_t               (accumulation du résidu précédent e_t)
  2. Sélection des k = max(1, floor(ratio * d)) coordonnées de plus grande magnitude :
     v_t = Top_k(u_t)
  3. Mise à jour du résidu conservé localement :
     e_{t+1} = u_t - v_t
  4. Invariant de conservation de masse :
     Pour toute séquence de mises à jour (Δw_0, ..., Δw_{T-1}),
     sum_{t=0}^{T-1} v_t + e_T == sum_{t=0}^{T-1} Δw_t  (à la précision float32 près).

Encodage binaire compact (`topk_u16`) :
  - Pour d <= 65535 (ici d = 11 738), chaque entrée non nulle est codée sur 6 octets :
    `uint16` pour l'indice (2 octets) + `float32` pour la valeur (4 octets).
  - En-tête : aucun surcoût fixe (les k indices uint16 suivis des k valeurs float32).
  - Volume : 6*k octets vs 4*d octets en dense (gain de 62,5 % pour ratio = 0.25).
"""

from __future__ import annotations

import base64
from dataclasses import dataclass, field
import numpy as np


@dataclass
class ErrorFeedbackBuffer:
    """Accumulateur local de résidus de compression pour un client donné.

    Attributes:
        dim: Dimension du vecteur de paramètres du modèle.
        residual: Vecteur float32 des composantes non transmises aux rounds précédents.
    """

    dim: int
    residual: np.ndarray = field(init=False)

    def __post_init__(self) -> None:
        self.residual = np.zeros(self.dim, dtype=np.float32)

    def reset(self) -> None:
        """Réinitialise la mémoire résiduelle à zéro."""
        self.residual.fill(0.0)

    def compress(self, delta: np.ndarray, ratio: float) -> tuple[np.ndarray, np.ndarray]:
        """Applique Top-k avec Error Feedback sur une mise à jour Δw.

        Args:
            delta: Vecteur float32 de taille `dim` représentant (w_local - w_global).
            ratio: Fraction de coordonnées conservées dans (0, 1].

        Returns:
            Tuple (indices uint16, values float32) triés par indice croissant.

        Complexity:
            Temps O(d) moyen via `np.argpartition`, mémoire O(d).
        """
        if delta.shape != (self.dim,):
            raise ValueError(f"Dimension attendue ({self.dim},), reçue {delta.shape}")
        if not (0.0 < ratio <= 1.0):
            raise ValueError(f"ratio doit appartenir à (0, 1], reçu {ratio}")

        accumulated = (delta.astype(np.float32) + self.residual).astype(np.float32)
        k = max(1, min(self.dim, int(np.floor(ratio * self.dim))))

        if k >= self.dim:
            indices = np.arange(self.dim, dtype=np.uint16)
            values = accumulated.copy()
            self.residual.fill(0.0)
            return indices, values

        abs_acc = np.abs(accumulated)
        # argpartition sélectionne les k plus grandes magnitudes en O(d)
        top_idx = np.argpartition(abs_acc, self.dim - k)[self.dim - k:]
        top_idx.sort()
        indices = top_idx.astype(np.uint16)
        values = accumulated[indices].copy()

        # Le résidu conserve exactement ce qui n'a pas été transmis
        self.residual = accumulated.copy()
        self.residual[indices] = 0.0
        return indices, values


def encode_sparse_update(indices: np.ndarray, values: np.ndarray) -> bytes:
    """Sérialise un vecteur creux Top-k au format binaire `topk_u16` (little-endian).

    Layout binaire : [indices: uint16 * k][values: float32 * k].
    """
    idx_u16 = np.ascontiguousarray(indices, dtype="<u2")
    val_f32 = np.ascontiguousarray(values, dtype="<f4")
    if idx_u16.shape != val_f32.shape:
        raise ValueError("indices et values doivent avoir la même longueur")
    return idx_u16.tobytes() + val_f32.tobytes()


def decode_sparse_update(raw: bytes, dim: int) -> np.ndarray:
    """Reconstruit un vecteur dense Δw de taille `dim` à partir du format `topk_u16`."""
    if len(raw) % 6 != 0:
        raise ValueError(f"Taille binaire topk_u16 invalide : {len(raw)} octets (doit être multiple de 6)")
    k = len(raw) // 6
    if k > dim:
        raise ValueError(f"Nombre d'éléments creux ({k}) supérieur à dim ({dim})")
    split = 2 * k
    indices = np.frombuffer(raw[:split], dtype="<u2")
    values = np.frombuffer(raw[split:], dtype="<f4")
    if k > 0 and int(indices.max()) >= dim:
        raise ValueError(f"Indice hors bornes : {int(indices.max())} >= {dim}")
    delta = np.zeros(dim, dtype=np.float32)
    delta[indices] = values
    return delta


def encode_update_b64(
    w_global: np.ndarray,
    w_local: np.ndarray,
    ratio: float,
    ef_buffer: ErrorFeedbackBuffer | None = None,
) -> tuple[str, str, int, int]:
    """Encode une mise à jour locale en base64 (dense si ratio >= 1, sinon topk_u16).

    Returns:
        Tuple (format_str, payload_b64, raw_bytes_len, nb_elements).
    """
    dim = w_global.shape[0]
    if ratio >= 1.0:
        raw = np.ascontiguousarray(w_local, dtype="<f4").tobytes()
        return "dense", base64.b64encode(raw).decode("ascii"), len(raw), dim

    delta = (w_local.astype(np.float32) - w_global.astype(np.float32)).astype(np.float32)
    buf = ef_buffer if ef_buffer is not None else ErrorFeedbackBuffer(dim)
    indices, values = buf.compress(delta, ratio)
    raw = encode_sparse_update(indices, values)
    return "topk_u16", base64.b64encode(raw).decode("ascii"), len(raw), int(len(indices))


def decode_update_b64(
    payload_b64: str,
    fmt: str,
    w_global: np.ndarray,
) -> tuple[np.ndarray, int]:
    """Décode une soumission (dense ou topk_u16) et retourne (w_local, octets_bruts)."""
    raw = base64.b64decode(payload_b64)
    dim = w_global.shape[0]
    if fmt == "dense":
        if len(raw) != dim * 4:
            raise ValueError(f"Payload dense invalide : {len(raw)} octets (attendu {dim * 4})")
        w_local = np.frombuffer(raw, dtype="<f4").copy()
        return w_local, len(raw)
    if fmt == "topk_u16":
        delta = decode_sparse_update(raw, dim)
        w_local = (w_global.astype(np.float32) + delta).astype(np.float32)
        return w_local, len(raw)
    raise ValueError(f"Format de mise à jour inconnu : {fmt}")


def compression_savings_pct(dim: int, actual_bytes: int) -> float:
    """Calcule le pourcentage réel d'économie réseau par rapport au transfert dense float32."""
    dense_bytes = dim * 4
    if dense_bytes <= 0:
        return 0.0
    return max(0.0, 100.0 * (1.0 - actual_bytes / dense_bytes))

