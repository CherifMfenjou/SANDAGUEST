#!/usr/bin/env python3
"""
Étape 3 : LE SERVEUR (coordinateur FedAvg).

C'est un VRAI serveur réseau qui écoute sur le port 8000.
Les clients (smartphones / workers) s'y connectent via HTTP.

Le serveur fait 3 choses :
  1. Distribue le modèle global aux clients qui le demandent  (GET /modele)
  2. Reçoit les poids entraînés par chaque client             (POST /contribution)
  3. Quand assez de clients ont contribué → agrège (FedAvg)    (automatique)

Pour le lancer :
    .venv/bin/python fedavg_reel/02_serveur.py
"""

import os
import io
import time
import json
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
import torchvision
import torchvision.transforms as transforms
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
import uvicorn
import base64
import threading

from modele import FederatedCNN

# =====================================================================
# CONFIGURATION
# =====================================================================
NUM_WORKERS_ATTENDUS = 2    # Combien de clients on attend avant d'agréger
NUM_ROUNDS = 10             # Nombre total de rounds d'entraînement
PORT = 8000                 # Port du serveur

# =====================================================================
# ÉTAT DU SERVEUR
# =====================================================================
app = FastAPI(title="Serveur FedAvg — Sujet 10")

# Le modèle global (celui qu'on partage et qu'on agrège)
modele_global = FederatedCNN()
criterion = nn.CrossEntropyLoss()

# Stockage des contributions reçues pour le round en cours
contributions = []   # liste de (poids, nb_samples)
lock = threading.Lock()

# Compteurs
round_actuel = 1
historique = []

# Charger le jeu de test pour évaluer le modèle après chaque agrégation
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
transform = transforms.Compose([
    transforms.ToTensor(),
    transforms.Normalize((0.1307,), (0.3081,))
])


def evaluer_modele():
    """Évalue le modèle global sur le jeu de test MNIST."""
    try:
        test_dataset = torchvision.datasets.MNIST(
            root=DATA_DIR, train=False, download=False, transform=transform
        )
    except:
        return 0.0, 0.0

    test_loader = DataLoader(test_dataset, batch_size=128, shuffle=False)
    modele_global.eval()
    total_loss = 0.0
    correct = 0
    total = 0

    with torch.no_grad():
        for data, target in test_loader:
            output = modele_global(data)
            loss = criterion(output, target)
            total_loss += loss.item() * data.size(0)
            _, predicted = torch.max(output, 1)
            total += target.size(0)
            correct += (predicted == target).sum().item()

    return total_loss / max(total, 1), 100.0 * correct / max(total, 1)


def agreger_fedavg():
    """
    Agrégation FedAvg : W_new = Σ (n_k / n_total) * w_k
    Moyenne pondérée des poids reçus, proportionnelle au nombre d'images
    de chaque client.
    """
    global round_actuel, contributions

    total_samples = sum(n for _, n in contributions)
    nouveaux_poids = {}

    for key in contributions[0][0].keys():
        nouveaux_poids[key] = torch.zeros_like(contributions[0][0][key], dtype=torch.float32)
        for poids_client, n_samples in contributions:
            nouveaux_poids[key] += (n_samples / total_samples) * poids_client[key].float()

    modele_global.set_weights(nouveaux_poids)

    # Évaluer le nouveau modèle
    loss, accuracy = evaluer_modele()

    print(f"\n  ╔══════════════════════════════════════════════════╗")
    print(f"  ║  ROUND {round_actuel} TERMINÉ — AGRÉGATION FedAvg          ║")
    print(f"  ║  Contributors : {len(contributions)} clients                       ║")
    print(f"  ║  Test Accuracy : {accuracy:.2f}%                       ║")
    print(f"  ║  Test Loss     : {loss:.4f}                          ║")
    print(f"  ╚══════════════════════════════════════════════════╝\n")

    historique.append({
        "round": round_actuel,
        "accuracy": accuracy,
        "loss": loss,
        "nb_contributors": len(contributions),
        "total_samples": total_samples
    })

    contributions = []
    round_actuel += 1

    if round_actuel > NUM_ROUNDS:
        print("=" * 60)
        print(f"ENTRAÎNEMENT TERMINÉ après {NUM_ROUNDS} rounds !")
        print(f"Accuracy finale : {accuracy:.2f}%")
        print("=" * 60)


# =====================================================================
# ROUTES HTTP (ce que les clients appellent)
# =====================================================================

@app.get("/")
def accueil():
    """Page d'accueil — vérifier que le serveur tourne."""
    return {
        "serveur": "FedAvg Coordinateur — Sujet 10",
        "round_actuel": round_actuel,
        "contributions_recues": len(contributions),
        "workers_attendus": NUM_WORKERS_ATTENDUS,
        "termine": round_actuel > NUM_ROUNDS
    }


@app.get("/modele")
def envoyer_modele():
    """
    Le client appelle cette route pour RECEVOIR le modèle global.
    On sérialise les poids en bytes, puis en base64 pour le transport HTTP.
    """
    if round_actuel > NUM_ROUNDS:
        return JSONResponse({"termine": True, "message": "Entraînement terminé"})

    buf = io.BytesIO()
    torch.save(modele_global.get_weights(), buf)
    poids_base64 = base64.b64encode(buf.getvalue()).decode("utf-8")

    print(f"  → Modèle envoyé à un client (round {round_actuel}, {len(buf.getvalue()) / 1024:.0f} Ko)")

    return {
        "round": round_actuel,
        "poids": poids_base64,
        "termine": False
    }


@app.post("/contribution")
async def recevoir_contribution(request: Request):
    """
    Le client appelle cette route pour ENVOYER ses poids entraînés.
    C'est ici que la magie du fédéré se passe :
    on stocke la contribution, et quand on en a assez → on agrège.
    """
    global contributions

    body = await request.json()
    poids_bytes = base64.b64decode(body["poids"])
    poids_client = torch.load(io.BytesIO(poids_bytes), weights_only=True)
    nb_samples = body["nb_samples"]
    worker_id = body.get("worker_id", "inconnu")

    with lock:
        contributions.append((poids_client, nb_samples))
        nb = len(contributions)
        print(f"  ← Contribution reçue du client {worker_id} "
              f"({nb_samples} images, {len(poids_bytes) / 1024:.0f} Ko) "
              f"[{nb}/{NUM_WORKERS_ATTENDUS}]")

        if nb >= NUM_WORKERS_ATTENDUS:
            agreger_fedavg()

    return {"status": "ok", "round": round_actuel}


@app.get("/resultats")
def resultats():
    """Affiche l'historique complet des rounds."""
    return {"historique": historique}


# =====================================================================
# DÉMARRAGE
# =====================================================================
if __name__ == "__main__":
    loss, acc = evaluer_modele()
    taille = modele_global.get_model_size_bytes()

    print("╔══════════════════════════════════════════════════════════════╗")
    print("║  SERVEUR FedAvg — Sujet n°10 : CNN distribués              ║")
    print("║  MFENJOU ANAS CHERIF — HIPERDAS M2 — UYI 2026/2027        ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print(f"\n  Modèle CNN : {sum(p.numel() for p in modele_global.parameters()):,} paramètres")
    print(f"  Taille par transfert : {taille / 1024:.1f} Ko")
    print(f"  Accuracy initiale (aléatoire) : {acc:.2f}%")
    print(f"  Workers attendus par round : {NUM_WORKERS_ATTENDUS}")
    print(f"  Nombre de rounds : {NUM_ROUNDS}")
    print(f"\n  En attente de connexions sur http://localhost:{PORT}")
    print(f"  Les clients doivent se connecter à cette adresse.\n")

    uvicorn.run(app, host="0.0.0.0", port=PORT, log_level="warning")
