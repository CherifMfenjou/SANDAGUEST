/*
 * cnn.js — Moteur CNN et compression Top-k + Error Feedback en JavaScript pur.
 * Zéro dépendance externe : fonctionne dans tout navigateur (Chrome Android, Safari iOS, Node.js).
 *
 * Miroir mathématique exact de serveur/modele_np.py et serveur/compression.py :
 *   1x28x28 -> Conv5x5 (8 filtres) -> ReLU -> MaxPool2x2 -> Dense 1152->10 -> Softmax
 *   Vecteur plat : W1[8,1,5,5] | b1[8] | W2[10,1152] | b2[10]   (11 738 float32)
 */
(function (racine) {
  "use strict";

  const C = 8, K = 5, H = 28, HC = 24, HP = 12, F = C * HP * HP, NCLS = 10;
  const O_W1 = 0, O_B1 = C * K * K, O_W2 = O_B1 + C, O_B2 = O_W2 + NCLS * F;
  const NUM_PARAMS = O_B2 + NCLS; // 11 738
  const MEAN = 0.1307, STD = 0.3081;

  // Tampons pré-alloués pour éviter la pression sur le garbage collector
  const x = new Float32Array(H * H);
  const z1 = new Float32Array(C * HC * HC);
  const pool = new Float32Array(F);
  const argPool = new Int32Array(F);
  const logits = new Float32Array(NCLS);
  const dlog = new Float32Array(NCLS);
  const dz1 = new Float32Array(C * HC * HC);

  function chargerImage(imagesU8, n) {
    const base = n * H * H;
    for (let i = 0; i < H * H; i++) {
      x[i] = (imagesU8[base + i] / 255 - MEAN) / STD;
    }
  }

  function forward(p) {
    for (let c = 0; c < C; c++) {
      const wb = O_W1 + c * K * K;
      const b = p[O_B1 + c];
      for (let i = 0; i < HC; i++) {
        for (let j = 0; j < HC; j++) {
          let s = b;
          for (let u = 0; u < K; u++) {
            const xr = (i + u) * H + j;
            const wr = wb + u * K;
            for (let v = 0; v < K; v++) s += p[wr + v] * x[xr + v];
          }
          z1[(c * HC + i) * HC + j] = s;
        }
      }
    }

    for (let c = 0; c < C; c++) {
      for (let i = 0; i < HP; i++) {
        for (let j = 0; j < HP; j++) {
          let best = -Infinity;
          let bi = 0;
          for (let a = 0; a < 2; a++) {
            for (let b = 0; b < 2; b++) {
              const idx = (c * HC + 2 * i + a) * HC + 2 * j + b;
              const v = z1[idx] > 0 ? z1[idx] : 0;
              if (v > best) { best = v; bi = idx; }
            }
          }
          const o = (c * HP + i) * HP + j;
          pool[o] = best;
          argPool[o] = bi;
        }
      }
    }

    for (let k = 0; k < NCLS; k++) {
      let s = p[O_B2 + k];
      const wr = O_W2 + k * F;
      for (let f = 0; f < F; f++) s += p[wr + f] * pool[f];
      logits[k] = s;
    }
  }

  function softmaxPerte(label) {
    let mx = -Infinity;
    for (let k = 0; k < NCLS; k++) if (logits[k] > mx) mx = logits[k];
    let somme = 0;
    for (let k = 0; k < NCLS; k++) {
      dlog[k] = Math.exp(logits[k] - mx);
      somme += dlog[k];
    }
    for (let k = 0; k < NCLS; k++) dlog[k] /= somme;
    const perte = -Math.log(dlog[label] + 1e-12);
    dlog[label] -= 1;
    return perte;
  }

  function backward(p, g, echelle) {
    dz1.fill(0);
    for (let k = 0; k < NCLS; k++) {
      const d = dlog[k] * echelle;
      g[O_B2 + k] += d;
      const wr = O_W2 + k * F;
      for (let f = 0; f < F; f++) g[wr + f] += d * pool[f];
    }
    for (let f = 0; f < F; f++) {
      let dp = 0;
      for (let k = 0; k < NCLS; k++) dp += dlog[k] * p[O_W2 + k * F + f];
      const idx = argPool[f];
      if (z1[idx] > 0) dz1[idx] += dp * echelle;
    }
    for (let c = 0; c < C; c++) {
      const wb = O_W1 + c * K * K;
      for (let i = 0; i < HC; i++) {
        for (let j = 0; j < HC; j++) {
          const d = dz1[(c * HC + i) * HC + j];
          if (d === 0) continue;
          g[O_B1 + c] += d;
          for (let u = 0; u < K; u++) {
            const xr = (i + u) * H + j;
            const wr = wb + u * K;
            for (let v = 0; v < K; v++) g[wr + v] += d * x[xr + v];
          }
        }
      }
    }
  }

  function rngSeed(seed) {
    let a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  /**
   * Entraînement local SGD / FedProx.
   * @param {Float32Array} params  poids globaux initiaux w_t (non mutés)
   * @param {Uint8Array} images    N * 784 pixels uint8
   * @param {Uint8Array} labels    N étiquettes uint8
   * @param {object} opt           {epochs, batch, lr, seed, muProx, onProgress}
   */
  function entrainer(params, images, labels, opt) {
    if (!params || params.length !== NUM_PARAMS) {
      throw new Error(`Dimension de poids invalide : attendu ${NUM_PARAMS}`);
    }
    const n = labels.length;
    if (images.length !== n * H * H) {
      throw new Error("Taille du tampon d'images incohérente avec le nombre d'étiquettes");
    }

    const epochs = opt.epochs || 1;
    const batch = opt.batch || 32;
    const lr = opt.lr !== undefined ? opt.lr : 0.05;
    const muProx = opt.muProx || 0.0;
    const wGlobal = Float32Array.from(params);
    const p = Float32Array.from(params);
    const g = new Float32Array(NUM_PARAMS);
    const rnd = rngSeed(opt.seed || 0);
    const ordre = new Int32Array(n);

    let somme = 0, nb = 0, fait = 0;
    const total = n * epochs;

    for (let e = 0; e < epochs; e++) {
      for (let i = 0; i < n; i++) ordre[i] = i;
      for (let i = n - 1; i > 0; i--) {
        const j = Math.floor(rnd() * (i + 1));
        const tmp = ordre[i];
        ordre[i] = ordre[j];
        ordre[j] = tmp;
      }
      for (let s = 0; s < n; s += batch) {
        const fin = Math.min(n, s + batch);
        const bs = fin - s;
        g.fill(0);
        for (let q = s; q < fin; q++) {
          chargerImage(images, ordre[q]);
          forward(p);
          somme += softmaxPerte(labels[ordre[q]]);
          nb++;
          backward(p, g, 1 / bs);
        }
        if (muProx > 0) {
          for (let k = 0; k < NUM_PARAMS; k++) {
            p[k] -= lr * (g[k] + muProx * (p[k] - wGlobal[k]));
          }
        } else {
          for (let k = 0; k < NUM_PARAMS; k++) {
            p[k] -= lr * g[k];
          }
        }
        fait += bs;
        if (opt.onProgress) opt.onProgress(fait / total, somme / nb);
      }
    }
    return { params: p, perte: nb ? somme / nb : 0 };
  }

  /**
   * Accumulateur de résidus Error Feedback + sparsification Top-k (format binaire topk_u16).
   */
  class ErrorFeedbackBuffer {
    constructor(dim) {
      this.dim = dim || NUM_PARAMS;
      this.residual = new Float32Array(this.dim);
    }

    reset() {
      this.residual.fill(0);
    }

    compress(wGlobal, wLocal, ratio) {
      const dim = this.dim;
      const acc = new Float32Array(dim);
      for (let i = 0; i < dim; i++) {
        acc[i] = (wLocal[i] - wGlobal[i]) + this.residual[i];
      }

      const k = Math.max(1, Math.min(dim, Math.floor(ratio * dim)));
      const idxAll = new Int32Array(dim);
      for (let i = 0; i < dim; i++) idxAll[i] = i;
      idxAll.sort((a, b) => Math.abs(acc[b]) - Math.abs(acc[a]));

      const selected = idxAll.subarray(0, k);
      selected.sort((a, b) => a - b);

      const indices = new Uint16Array(k);
      const values = new Float32Array(k);
      this.residual.set(acc);
      for (let i = 0; i < k; i++) {
        const pos = selected[i];
        indices[i] = pos;
        values[i] = acc[pos];
        this.residual[pos] = 0;
      }

      // Encodage binaire little-endian identique à compression.py : [uint16 * k][float32 * k]
      const out = new Uint8Array(k * 6);
      const view = new DataView(out.buffer);
      for (let i = 0; i < k; i++) view.setUint16(i * 2, indices[i], true);
      const valOffset = k * 2;
      for (let i = 0; i < k; i++) view.setFloat32(valOffset + i * 4, values[i], true);
      return { bytes: out, nbElements: k };
    }
  }

  /** Encodage base64 rapide par blocs (évite la concaténation quadratique). */
  function bytesToBase64(u8) {
    if (typeof Buffer !== "undefined") {
      return Buffer.from(u8.buffer, u8.byteOffset, u8.byteLength).toString("base64");
    }
    const chunk = 0x8000;
    const parts = [];
    for (let i = 0; i < u8.length; i += chunk) {
      parts.push(String.fromCharCode.apply(null, u8.subarray(i, i + chunk)));
    }
    return btoa(parts.join(""));
  }

  function base64ToBytes(b64) {
    if (typeof Buffer !== "undefined") {
      const buf = Buffer.from(b64, "base64");
      return new Uint8Array(buf.buffer, buf.byteOffset, buf.byteLength);
    }
    const bin = atob(b64);
    const out = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
    return out;
  }

  /** Mini-benchmark local : échantillons traités par seconde (forward + backward). */
  function benchmark(nbEchantillons) {
    const n = nbEchantillons || 120;
    const p = new Float32Array(NUM_PARAMS);
    const r = rngSeed(42);
    for (let i = 0; i < NUM_PARAMS; i++) p[i] = (r() - 0.5) * 0.1;
    const imgs = new Uint8Array(n * H * H);
    for (let i = 0; i < imgs.length; i++) imgs[i] = Math.floor(r() * 256);
    const labs = new Uint8Array(n);
    const t0 = (typeof performance !== "undefined" ? performance : Date).now();
    entrainer(p, imgs, labs, { epochs: 1, batch: 16, lr: 0.0, seed: 1 });
    const dt = ((typeof performance !== "undefined" ? performance : Date).now() - t0) / 1000;
    return n / Math.max(dt, 1e-3);
  }

  const CNN = {
    NUM_PARAMS,
    entrainer,
    benchmark,
    ErrorFeedbackBuffer,
    bytesToBase64,
    base64ToBytes,
  };
  if (typeof module !== "undefined" && module.exports) module.exports = CNN;
  else racine.CNN = CNN;
})(typeof self !== "undefined" ? self : this);
