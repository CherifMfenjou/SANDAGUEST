"""
Architecture CNN et gestion des tenseurs pour l'apprentissage distribué (Sujet 10).
Conçu pour l'émulation de nœuds mobiles (légèreté, sérialisation des poids, mesure des transferts).
"""

import io
import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import Dict, Any


class FederatedCNN(nn.Module):
    """
    Réseau de neurones convolutif adapté à l'entraînement sur terminaux mobiles.
    Inspiré de Guebou (2023) : extraction convolutive + classification dense.
    """
    def __init__(self, in_channels: int = 1, num_classes: int = 10):
        super(FederatedCNN, self).__init__()
        self.conv1 = nn.Conv2d(in_channels, 16, kernel_size=3, padding=1)
        self.bn1 = nn.BatchNorm2d(16)
        self.pool = nn.MaxPool2d(2, 2)
        self.conv2 = nn.Conv2d(16, 32, kernel_size=3, padding=1)
        self.bn2 = nn.BatchNorm2d(32)
        
        # Pour une image d'entrée 28x28 :
        # Après conv1 + pool -> 14x14 x 16
        # Après conv2 + pool -> 7x7 x 32 = 1568
        self.fc1 = nn.Linear(32 * 7 * 7, 64)
        self.dropout = nn.Dropout(0.25)
        self.fc2 = nn.Linear(64, num_classes)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.pool(F.relu(self.bn1(self.conv1(x))))
        x = self.pool(F.relu(self.bn2(self.conv2(x))))
        x = x.view(-1, 32 * 7 * 7)
        x = F.relu(self.fc1(x))
        x = self.dropout(x)
        x = self.fc2(x)
        return x

    def get_weights(self) -> Dict[str, torch.Tensor]:
        """Extrait les poids du modèle (sur CPU) prêts à être sérialisés et transmis sur le réseau."""
        return {k: v.cpu().detach().clone() for k, v in self.state_dict().items()}

    def set_weights(self, weights: Dict[str, torch.Tensor]):
        """Injecte les poids agrégés reçus du coordinateur."""
        self.load_state_dict(weights)

    def get_model_size_bytes(self) -> int:
        """Calcule la taille exacte en octets du modèle sérialisé pour le transfert réseau."""
        buffer = io.BytesIO()
        torch.save(self.get_weights(), buffer)
        return buffer.tell()

    def get_total_params(self) -> int:
        """Nombre total de paramètres entraînables."""
        return sum(p.numel() for p in self.parameters() if p.requires_grad)


def evaluate_model(model: nn.Module, test_loader: torch.utils.data.DataLoader, criterion: nn.Module = None) -> tuple[float, float]:
    """
    Évalue la précision (accuracy) et la perte (loss) globale sur un jeu de test.
    """
    if criterion is None:
        criterion = nn.CrossEntropyLoss()
    model.eval()
    total_loss = 0.0
    correct = 0
    total = 0
    with torch.no_grad():
        for data, targets in test_loader:
            outputs = model(data)
            loss = criterion(outputs, targets)
            total_loss += loss.item() * data.size(0)
            _, predicted = torch.max(outputs.data, 1)
            total += targets.size(0)
            correct += (predicted == targets).sum().item()
    
    avg_loss = total_loss / max(total, 1)
    accuracy = 100.0 * correct / max(total, 1)
    return avg_loss, accuracy
