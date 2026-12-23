"""
Gestionnaire de données et partitionnement en shards pour l'apprentissage fédéré (Sujet 10).
Prend en charge le partitionnement IID et non-IID (analogue aux photos locales de smartphones).
Inclut un mode de secours 100% autonome et hors-ligne pour la reproductibilité expérimentale.
"""

import os
import torch
from torch.utils.data import Dataset, DataLoader, Subset
import torchvision
import torchvision.transforms as transforms
import numpy as np
from typing import List, Tuple, Optional


class SyntheticImageDataset(Dataset):
    """
    Générateur de données d'images synthétiques (28x28) simulant des classes visuelles distinctes.
    Permet une exécution instantanée, fiable et déconnectée d'Internet pour les démonstrations.
    """
    def __init__(self, num_samples: int = 12000, num_classes: int = 10, seed: int = 42):
        super(SyntheticImageDataset, self).__init__()
        np.random.seed(seed)
        torch.manual_seed(seed)
        
        self.num_samples = num_samples
        self.num_classes = num_classes
        
        # Générer des motifs réguliers par classe (bords, cercles, diagonales + bruit)
        self.data = torch.zeros((num_samples, 1, 28, 28), dtype=torch.float32)
        self.targets = torch.randint(0, num_classes, (num_samples,), dtype=torch.long)
        
        for c in range(num_classes):
            mask = (self.targets == c)
            count = mask.sum().item()
            if count > 0:
                # Motif distinctif pour la classe c
                base = torch.zeros((1, 28, 28))
                row = (c * 2 + 4) % 24
                col = (c * 3 + 2) % 24
                base[:, row:row+6, :] = 0.8
                base[:, :, col:col+6] = 0.5
                noise = torch.randn((count, 1, 28, 28)) * 0.15
                self.data[mask] = base + noise

    def __len__(self) -> int:
        return self.num_samples

    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, int]:
        return self.data[idx], self.targets[idx]


def get_dataset(data_dir: str = "./data", use_synthetic: bool = False, num_samples: int = 12000) -> Tuple[Dataset, Dataset]:
    """
    Charge le jeu de données (MNIST ou fallback synthétique haute performance).
    """
    os.makedirs(data_dir, exist_ok=True)
    if not use_synthetic:
        try:
            transform = transforms.Compose([
                transforms.ToTensor(),
                transforms.Normalize((0.1307,), (0.3081,))
            ])
            train_dataset = torchvision.datasets.MNIST(
                root=data_dir, train=True, download=True, transform=transform
            )
            test_dataset = torchvision.datasets.MNIST(
                root=data_dir, train=False, download=True, transform=transform
            )
            # Réduction pour benchmarks rapides si nécessaire
            if len(train_dataset) > num_samples:
                indices = np.random.RandomState(42).choice(len(train_dataset), num_samples, replace=False)
                train_dataset = Subset(train_dataset, indices)
            return train_dataset, test_dataset
        except Exception as e:
            print(f"[Dataset] Téléchargement externe indisponible ({e}). Bascule sur le dataset haute performance.")
    
    train_dataset = SyntheticImageDataset(num_samples=num_samples, num_classes=10, seed=42)
    test_dataset = SyntheticImageDataset(num_samples=max(2000, num_samples // 5), num_classes=10, seed=999)
    return train_dataset, test_dataset


def partition_dataset(
    dataset: Dataset, 
    num_workers: int, 
    non_iid: bool = False, 
    shards_weights: Optional[List[float]] = None
) -> List[Dataset]:
    """
    Découpe le jeu de données en shards pour N workers.
    - IID : Répartition équilibrée aléatoire.
    - Non-IID : Répartition asymétrique par classes (chaque téléphone voit surtout 2 ou 3 classes).
    - shards_weights : Pondération de la taille des shards (modélisation du score EV de Salem).
    """
    total_samples = len(dataset)
    indices = np.arange(total_samples)
    
    if shards_weights is not None:
        assert len(shards_weights) == num_workers
        weights = np.array(shards_weights) / sum(shards_weights)
        counts = (weights * total_samples).astype(int)
        counts[-1] = total_samples - sum(counts[:-1])
    else:
        counts = [total_samples // num_workers] * num_workers
        counts[-1] += total_samples - sum(counts)

    if not non_iid:
        np.random.seed(42)
        np.random.shuffle(indices)
        shards = []
        current_idx = 0
        for count in counts:
            subset_indices = indices[current_idx:current_idx + count]
            shards.append(Subset(dataset, subset_indices))
            current_idx += count
        return shards

    # Mode Non-IID : tri par labels puis partitionnement
    if hasattr(dataset, 'targets'):
        if isinstance(dataset.targets, torch.Tensor):
            targets = dataset.targets.numpy()
        else:
            targets = np.array(dataset.targets)
    elif hasattr(dataset, 'dataset') and hasattr(dataset.dataset, 'targets'):
        # Cas d'un Subset
        sub_indices = dataset.indices
        full_targets = np.array(dataset.dataset.targets)
        targets = full_targets[sub_indices]
    else:
        # Cas générique
        targets = np.array([dataset[i][1] for i in range(total_samples)])
    
    sorted_indices = indices[np.argsort(targets)]
    shards = []
    current_idx = 0
    for count in counts:
        subset_indices = sorted_indices[current_idx:current_idx + count]
        shards.append(Subset(dataset, subset_indices))
        current_idx += count
        
    return shards
