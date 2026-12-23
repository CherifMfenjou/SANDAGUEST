"""Tests d'équivalence stricte entre web/cnn.js (Node.js) et serveur/modele_np.py + compression.py."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
PLATEFORME = os.path.dirname(ICI)
CNN_JS = os.path.join(PLATEFORME, "web", "cnn.js")
if PLATEFORME not in sys.path:
    sys.path.insert(0, PLATEFORME)

from serveur import compression, mnist
from serveur import modele_np as m


def test_js_vs_numpy_sgd_step() -> None:
    """Un pas SGD complet dans cnn.js doit égaler modele_np.py à < 1e-5 près."""
    xtr, ytr, _, _ = mnist.charger()
    n, lr = 32, 0.05
    p0 = m.init_params(3)
    imgs, labs = xtr[:n], ytr[:n]

    _, g = m.loss_and_grad(p0.astype(np.float64), m.normaliser(imgs).astype(np.float64), labs)
    attendu = (p0.astype(np.float64) - lr * g).astype(np.float32)

    with tempfile.TemporaryDirectory() as d:
        p0.tofile(os.path.join(d, "p.bin"))
        imgs.astype(np.uint8).tofile(os.path.join(d, "x.bin"))
        labs.astype(np.uint8).tofile(os.path.join(d, "y.bin"))
        script = f"""
const fs = require('fs');
const CNN = require({CNN_JS!r});
const rd = f => fs.readFileSync({d!r} + '/' + f);
const pBuf = rd('p.bin');
const p = new Float32Array(pBuf.buffer, pBuf.byteOffset, pBuf.byteLength / 4);
const r = CNN.entrainer(p, new Uint8Array(rd('x.bin')), new Uint8Array(rd('y.bin')), {{epochs:1, batch:{n}, lr:{lr}, seed:0, muProx:0}});
fs.writeFileSync({d!r} + '/out.bin', Buffer.from(r.params.buffer));
"""
        subprocess.run(["node", "-e", script], check=True, capture_output=True, text=True)
        obtenu = np.fromfile(os.path.join(d, "out.bin"), dtype=np.float32)

    assert float(np.abs(obtenu - attendu).max()) < 1e-5


def test_js_topk_binary_compatible_with_python_decoder() -> None:
    """Un payload topk_u16 encodé par cnn.js doit être décodé exactement par compression.py."""
    rng = np.random.default_rng(11)
    w_global = rng.standard_normal(m.NUM_PARAMS).astype(np.float32)
    w_local = w_global + (rng.standard_normal(m.NUM_PARAMS).astype(np.float32) * 0.05)

    with tempfile.TemporaryDirectory() as d:
        w_global.tofile(os.path.join(d, "wg.bin"))
        w_local.tofile(os.path.join(d, "wl.bin"))
        script = f"""
const fs = require('fs');
const CNN = require({CNN_JS!r});
const rdF32 = f => {{ const b = fs.readFileSync({d!r} + '/' + f); return new Float32Array(b.buffer, b.byteOffset, b.byteLength / 4); }};
const wg = rdF32('wg.bin'), wl = rdF32('wl.bin');
const ef = new CNN.ErrorFeedbackBuffer(CNN.NUM_PARAMS);
const comp = ef.compress(wg, wl, 0.25);
fs.writeFileSync({d!r} + '/topk.bin', Buffer.from(comp.bytes.buffer));
fs.writeFileSync({d!r} + '/res.bin', Buffer.from(ef.residual.buffer));
"""
        subprocess.run(["node", "-e", script], check=True, capture_output=True, text=True)
        raw = open(os.path.join(d, "topk.bin"), "rb").read()
        residual_js = np.fromfile(os.path.join(d, "res.bin"), dtype=np.float32)

    delta_decoded = compression.decode_sparse_update(raw, m.NUM_PARAMS)
    delta_true = w_local - w_global
    # Conservation exacte : transmis + résidu == delta_true
    assert np.allclose(delta_decoded + residual_js, delta_true, atol=1e-6)
    assert compression.compression_savings_pct(m.NUM_PARAMS, len(raw)) > 60.0
