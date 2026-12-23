#!/usr/bin/env python3
"""
Étape 4 : LE CLIENT (un smartphone / worker).

C'est un VRAI client réseau qui se connecte au serveur via HTTP.
Tu en lances autant que tu veux dans des terminaux séparés.

Ce que fait le client à chaque round :
  1. Demande le modèle global au serveur         (GET http://serveur:8000/modele)
  2. Charge son morceau de MNIST local
  3. Entraîne le CNN sur ses données (2 époques)
  4. Renvoie ses poids au serveur                 (POST http://serveur:8000/contribution)
  5. Attend le round suivant

Pour le lancer :
    .venv/bin/python fedavg_reel/03_client.py --id 1 --shard 0
    .venv/bin/python fedavg_reel/03_client.py --id 2 --shard 1
"""

import os
import io
import sys
import time
import json
import base64
import argparse
import requests
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Subset
import torchvision
import torchvision.transforms as transforms
import numpy as np

# Ajouter le dossier parent au path pour importer le modèle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modele import FederatedCNN


def charger_shard(shard_id: int, nb_shards_total: int = 2):
    """
    Charge un morceau (shard) du dataset MNIST.
    
    Si nb_shards_total = 2 :
      - shard 0 = les 30 000 premières images
      - shard 1 = les 30 000 dernières images
    
    C'est comme si chaque téléphone avait pris ses propres photos.
    """
    DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    transform = transforms.Compose([
        transforms.ToTensor(),
        transforms.Normalize((0.1307,), (0.3081,))
    ])

    dataset = torchvision.datasets.MNIST(
        root=DATA_DIR, train=True, download=False, transform=transform
    )

    # Découper en shards
    total = len(dataset)
    taille_shard = total // nb_shards_total
    debut = shard_id * taille_shard
    fin = debut + taille_shard if shard_id < nb_shards_total - 1 else total

    indices = list(range(debut, fin))
    shard = Subset(dataset, indices)

    print(f"  Shard {shard_id} : images {debut} à {fin-1} ({len(shard)} images)")
    return shard


def entrainer_local(modele, dataset, epochs=2, batch_size=32, lr=0.01):
    """
    Entraînement local du CNN sur les données du client.
    C'est la boucle classique de ML :
      pour chaque époque :
        pour chaque batch d'images :
          1. prédiction (forward)
          2. calcul de l'erreur (loss)
          3. rétropropagation (backward)
          4. mise à jour des poids (step)
    """
    modele.train()
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.SGD(modele.parameters(), lr=lr, momentum=0.9)
    loader = DataLoader(dataset, batch_size=batch_size, shuffle=True)

    total_loss = 0.0
    batches = 0

    for epoch in range(epochs):
        for images, labels in loader:
            optimizer.zero_grad()         # 1. remettre les gradients à zéro
            predictions = modele(images)  # 2. passe avant (le CNN prédit)
            loss = criterion(predictions, labels)  # 3. mesurer l'erreur
            loss.backward()               # 4. calculer les gradients
            optimizer.step()              # 5. ajuster les poids
            total_loss += loss.item()
            batches += 1

    return total_loss / max(batches, 1)


def main():
    parser = argparse.ArgumentParser(description="Client FedAvg (smartphone simulé)")
    parser.add_argument("--id", type=int, default=1, help="Identifiant du client (1, 2, 3...)")
    parser.add_argument("--shard", type=int, default=0, help="Numéro du shard de données (0, 1, 2...)")
    parser.add_argument("--shards-total", type=int, default=2, help="Nombre total de shards")
    parser.add_argument("--serveur", type=str, default="http://localhost:8000", help="URL du serveur")
    parser.add_argument("--epochs", type=int, default=2, help="Époques locales par round")
    args = parser.parse_args()

    print("╔══════════════════════════════════════════════════════════════╗")
    print(f"║  CLIENT {args.id} — FedAvg Worker                                ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print(f"  Serveur : {args.serveur}")
    print(f"  Shard : {args.shard} / {args.shards_total}")

    # Charger le morceau de données de ce client
    dataset = charger_shard(args.shard, args.shards_total)
    modele = FederatedCNN()

    round_num = 0
    while True:
        round_num += 1
        print(f"\n{'='*50}")
        print(f"  ROUND {round_num}")
        print(f"{'='*50}")

        # --- ÉTAPE 1 : Demander le modèle global au serveur ---
        print("  1. Demande du modèle global au serveur...")
        try:
            reponse = requests.get(f"{args.serveur}/modele", timeout=30)
            data = reponse.json()
        except requests.exceptions.ConnectionError:
            print("  ✗ Impossible de joindre le serveur. Réessai dans 3s...")
            time.sleep(3)
            continue

        if data.get("termine", False):
            print("  ✓ Entraînement terminé ! Le serveur a fini tous les rounds.")
            break

        # Décoder les poids reçus (base64 → bytes → tenseurs PyTorch)
        poids_bytes = base64.b64decode(data["poids"])
        poids_serveur = torch.load(io.BytesIO(poids_bytes), weights_only=True)
        modele.set_weights(poids_serveur)
        print(f"  ✓ Modèle reçu du serveur ({len(poids_bytes) / 1024:.0f} Ko)")

        # --- ÉTAPE 2 : Entraîner localement ---
        print(f"  2. Entraînement local ({args.epochs} époques sur {len(dataset)} images)...")
        debut = time.perf_counter()
        loss = entrainer_local(modele, dataset, epochs=args.epochs)
        duree = time.perf_counter() - debut
        print(f"  ✓ Entraînement terminé en {duree:.1f}s (loss locale = {loss:.4f})")

        # --- ÉTAPE 3 : Renvoyer les poids au serveur ---
        print("  3. Envoi des poids entraînés au serveur...")
        buf = io.BytesIO()
        torch.save(modele.get_weights(), buf)
        poids_base64 = base64.b64encode(buf.getvalue()).decode("utf-8")

        try:
            reponse = requests.post(
                f"{args.serveur}/contribution",
                json={
                    "worker_id": args.id,
                    "poids": poids_base64,
                    "nb_samples": len(dataset)
                },
                timeout=30
            )
            print(f"  ✓ Poids envoyés ({buf.tell() / 1024:.0f} Ko)")
        except requests.exceptions.ConnectionError:
            print("  ✗ Erreur d'envoi. Le serveur est peut-être tombé.")
            break

        # Petite pause avant le prochain round
        time.sleep(1)

    print("\n✓ Client terminé.")


if __name__ == "__main__":
    main()
