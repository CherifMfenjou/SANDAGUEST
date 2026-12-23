#!/usr/bin/env python3
"""
Étape 1 : Télécharger le vrai dataset MNIST sur le disque.

MNIST = 70 000 images de chiffres manuscrits (0-9), taille 28x28 pixels.
- 60 000 images d'entraînement
- 10 000 images de test

Créé par Yann LeCun (1998), c'est LE dataset de référence en deep learning.
Après exécution, les fichiers seront dans fedavg_reel/data/MNIST/
"""

import torchvision
import torchvision.transforms as transforms
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

print("=" * 60)
print("TÉLÉCHARGEMENT DU DATASET MNIST")
print("=" * 60)

transform = transforms.Compose([
    transforms.ToTensor(),
    transforms.Normalize((0.1307,), (0.3081,))
])

print("\n1. Téléchargement des images d'entraînement (60 000 images)...")
train = torchvision.datasets.MNIST(root=DATA_DIR, train=True, download=True, transform=transform)
print(f"   ✓ {len(train)} images d'entraînement téléchargées")

print("\n2. Téléchargement des images de test (10 000 images)...")
test = torchvision.datasets.MNIST(root=DATA_DIR, train=False, download=True, transform=transform)
print(f"   ✓ {len(test)} images de test téléchargées")

# Vérification
img, label = train[0]
print(f"\n3. Vérification :")
print(f"   - Première image : forme {img.shape}, label = {label}")
print(f"   - Fichiers stockés dans : {os.path.join(DATA_DIR, 'MNIST')}")
print(f"   - Taille sur disque : ", end="")

total_size = 0
for dirpath, dirnames, filenames in os.walk(os.path.join(DATA_DIR, 'MNIST')):
    for f in filenames:
        total_size += os.path.getsize(os.path.join(dirpath, f))
print(f"{total_size / (1024*1024):.1f} Mo")

print("\n✓ Dataset MNIST prêt à l'emploi !")
print("=" * 60)
