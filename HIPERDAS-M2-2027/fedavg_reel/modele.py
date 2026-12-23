#!/usr/bin/env python3
"""
Étape 2 : Le modèle CNN (identique à la simulation, mais réutilisé ici).

C'est le même réseau de neurones :
  Image 28x28 → Conv(16) → Pool → Conv(32) → Pool → Dense(64) → Dense(10) → Prédiction

105 962 paramètres au total, 419 Ko quand on sérialise les poids.
"""

import io
import torch
import torch.nn as nn
import torch.nn.functional as F


class FederatedCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv1 = nn.Conv2d(1, 16, kernel_size=3, padding=1)
        self.bn1 = nn.BatchNorm2d(16)
        self.pool = nn.MaxPool2d(2, 2)
        self.conv2 = nn.Conv2d(16, 32, kernel_size=3, padding=1)
        self.bn2 = nn.BatchNorm2d(32)
        self.fc1 = nn.Linear(32 * 7 * 7, 64)
        self.dropout = nn.Dropout(0.25)
        self.fc2 = nn.Linear(64, 10)

    def forward(self, x):
        x = self.pool(F.relu(self.bn1(self.conv1(x))))
        x = self.pool(F.relu(self.bn2(self.conv2(x))))
        x = x.view(-1, 32 * 7 * 7)
        x = F.relu(self.fc1(x))
        x = self.dropout(x)
        x = self.fc2(x)
        return x

    def get_weights(self):
        """Retourne les poids sous forme de dictionnaire (prêt à envoyer sur le réseau)."""
        return {k: v.cpu().detach().clone() for k, v in self.state_dict().items()}

    def set_weights(self, weights):
        """Charge les poids reçus du serveur."""
        self.load_state_dict(weights)

    def get_model_size_bytes(self):
        buf = io.BytesIO()
        torch.save(self.get_weights(), buf)
        return buf.tell()
