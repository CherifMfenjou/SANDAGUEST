"""Tests unitaires pour la sparsification Top-k et la mémoire résiduelle (Error Feedback)."""

from __future__ import annotations

import os
import sys
import numpy as np
import pytest

ICI = os.path.dirname(os.path.abspath(__file__))
PLATEFORME = os.path.dirname(ICI)
if PLATEFORME not in sys.path:
    sys.path.insert(0, PLATEFORME)

from serveur import compression
from serveur import modele_np as M


def test_error_feedback_mass_conservation_over_multiple_rounds() -> None:
    """Invariant : sum(transmis) + résidu_final == sum(deltas_originaux)."""
    rng = np.random.default_rng(123)
    dim = M.NUM_PARAMS
    ef = compression.ErrorFeedbackBuffer(dim)

    sum_deltas = np.zeros(dim, dtype=np.float64)
    sum_transmitted = np.zeros(dim, dtype=np.float64)

    for _ in range(10):
        delta = (rng.standard_normal(dim) * 0.02).astype(np.float32)
        sum_deltas += delta.astype(np.float64)

        idx, vals = ef.compress(delta, ratio=0.25)
        raw = compression.encode_sparse_update(idx, vals)
        reconstructed = compression.decode_sparse_update(raw, dim)
        sum_transmitted += reconstructed.astype(np.float64)

    assert np.allclose(sum_transmitted + ef.residual.astype(np.float64), sum_deltas, atol=1e-4)


def test_bandwidth_reduction_exact_ratios() -> None:
    """Vérifie le volume binaire topk_u16 pour 25 % (-62,5 %) et 10 % (-85,0 %)."""
    rng = np.random.default_rng(7)
    wg = np.zeros(M.NUM_PARAMS, dtype=np.float32)
    wl = rng.standard_normal(M.NUM_PARAMS).astype(np.float32)

    fmt25, b64_25, raw25, k25 = compression.encode_update_b64(wg, wl, ratio=0.25)
    assert fmt25 == "topk_u16"
    assert k25 == int(M.NUM_PARAMS * 0.25)
    assert raw25 == k25 * 6
    assert 62.0 <= compression.compression_savings_pct(M.NUM_PARAMS, raw25) <= 63.0

    w_rec, n_bytes = compression.decode_update_b64(b64_25, fmt25, wg)
    assert n_bytes == raw25
    assert int(np.count_nonzero(w_rec)) == k25

    _, _, raw10, _ = compression.encode_update_b64(wg, wl, ratio=0.10)
    assert 84.5 <= compression.compression_savings_pct(M.NUM_PARAMS, raw10) <= 85.5


def test_decode_rejects_corrupted_payload() -> None:
    """Un payload de taille non multiple de 6 ou à indice hors bornes est rejeté."""
    with pytest.raises(ValueError):
        compression.decode_sparse_update(b"\x00\x01\x02\x03\x04", M.NUM_PARAMS)

    bad_idx = np.array([M.NUM_PARAMS + 5], dtype="<u2")
    bad_val = np.array([1.0], dtype="<f4")
    with pytest.raises(ValueError):
        compression.decode_sparse_update(bad_idx.tobytes() + bad_val.tobytes(), M.NUM_PARAMS)
