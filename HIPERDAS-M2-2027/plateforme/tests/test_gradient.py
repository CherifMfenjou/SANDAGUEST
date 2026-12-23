"""Tests d'équivalence mathématique du CNN NumPy contre PyTorch (SGD et FedProx)."""

from __future__ import annotations

import os
import sys
import numpy as np
import torch
import torch.nn.functional as Fn

ICI = os.path.dirname(os.path.abspath(__file__))
PLATEFORME = os.path.dirname(ICI)
if PLATEFORME not in sys.path:
    sys.path.insert(0, PLATEFORME)

from serveur import mnist
from serveur import modele_np as m


def test_numpy_gradient_matches_pytorch() -> None:
    """Vérifie que loss_and_grad() en NumPy coïncide avec autograd PyTorch (< 1e-6)."""
    xtr, ytr, _, _ = mnist.charger()
    p = m.init_params(1).astype(np.float64)
    x = m.normaliser(xtr[:16]).astype(np.float64)
    y = ytr[:16]
    loss, g = m.loss_and_grad(p, x, y)

    w1, b1, w2, b2 = [torch.tensor(a.copy(), requires_grad=True) for a in m.unpack(p)]
    z = Fn.conv2d(torch.tensor(x).unsqueeze(1), w1.view(m.C, 1, m.K, m.K), b1)
    logits = Fn.max_pool2d(Fn.relu(z), 2).flatten(1) @ w2.T + b2
    lt = Fn.cross_entropy(logits, torch.tensor(y))
    lt.backward()
    gt = np.concatenate([t.grad.numpy().ravel() for t in (w1, b1, w2, b2)])

    assert abs(loss - lt.item()) < 1e-6
    assert float(np.abs(gt - g).max()) < 1e-5


def test_fedprox_proximal_term_shrinks_drift() -> None:
    """Vérifie que mu_prox > 0 rapproche les poids locaux de w_global (FedProx)."""
    xtr, ytr, _, _ = mnist.charger()
    p0 = m.init_params(2)
    w_avg, _ = m.entrainer(p0, xtr[:64], ytr[:64], epochs=2, batch=32, lr=0.05, seed=7, mu_prox=0.0)
    w_prox, _ = m.entrainer(p0, xtr[:64], ytr[:64], epochs=2, batch=32, lr=0.05, seed=7, mu_prox=0.5)

    drift_avg = float(np.linalg.norm(w_avg - p0))
    drift_prox = float(np.linalg.norm(w_prox - p0))
    assert drift_prox < drift_avg
