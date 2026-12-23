"""
Processus Worker émulant un smartphone Android dans le réseau fédéré (Sujet 10).
Prend en compte l'hétérogénéité matérielle, le délai réseau et les déconnexions inattendues.
"""

import time
import random
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Dataset
from typing import Dict, Any, Optional, Tuple

from simulation_sujet10.model import FederatedCNN


class MobileWorker:
    """
    Émulation d'un smartphone Android réalisant un entraînement local de CNN.
    """
    def __init__(
        self,
        worker_id: int,
        dataset: Dataset,
        batch_size: int = 32,
        lr: float = 0.01,
        local_epochs: int = 1,
        compute_factor: float = 1.0,     # Facteur de vitesse relative (1.0 = normal, 0.3 = straggler/entrée de gamme)
        network_delay_ms: float = 20.0,   # Latence réseau simulée en millisecondes
        dropout_prob: float = 0.0         # Probabilité de déconnexion / perte de réseau pendant le round
    ):
        self.worker_id = worker_id
        self.dataset = dataset
        self.batch_size = batch_size
        self.lr = lr
        self.local_epochs = local_epochs
        self.compute_factor = compute_factor
        self.network_delay_ms = network_delay_ms
        self.dropout_prob = dropout_prob
        
        self.model = FederatedCNN()
        self.criterion = nn.CrossEntropyLoss()

    def train_round(
        self, 
        global_weights: Dict[str, torch.Tensor],
        round_num: int = 1
    ) -> Optional[Tuple[int, Dict[str, torch.Tensor], int, float, float, int]]:
        """
        Effectue un round d'entraînement local :
        1. Réception et chargement des poids globaux W_t
        2. Vérification des conditions de connexion (dropout/panne)
        3. Entraînement local sur le shard (E époques)
        4. Émulation des retards matériels et réseaux
        5. Renvoi du tuple : (worker_id, weights, n_samples, loss, exec_time, payload_bytes)
        """
        # Simulation d'un incident réseau ou d'une batterie coupée
        if self.dropout_prob > 0.0 and random.random() < self.dropout_prob:
            # Le nœud est absent ou a planté ce round
            return None

        # Synchronisation du modèle local
        self.model.set_weights(global_weights)
        self.model.train()
        
        optimizer = optim.SGD(self.model.parameters(), lr=self.lr, momentum=0.9, weight_decay=1e-4)
        loader = DataLoader(self.dataset, batch_size=self.batch_size, shuffle=True)
        
        start_time = time.perf_counter()
        total_loss = 0.0
        batches_processed = 0

        for epoch in range(self.local_epochs):
            for data, target in loader:
                optimizer.zero_grad()
                output = self.model(data)
                loss = self.criterion(output, target)
                loss.backward()
                optimizer.step()
                
                total_loss += loss.item()
                batches_processed += 1

        calc_time = time.perf_counter() - start_time
        
        # Emulation de l'hétérogénéité matérielle (stragglers / SoC plus lent)
        # Si compute_factor < 1.0 (ex: 0.5), le téléphone prend plus de temps
        emulated_delay = 0.0
        if self.compute_factor < 1.0:
            extra_wait = calc_time * ((1.0 / max(self.compute_factor, 0.05)) - 1.0)
            # On applique une fraction de délai pour rendre le test réaliste sans bloquer indéfiniment
            sim_wait = min(extra_wait * 0.25, 1.5)
            if sim_wait > 0.001:
                time.sleep(sim_wait)
                emulated_delay += sim_wait

        # Emulation de la latence réseau (envoi des poids)
        if self.network_delay_ms > 0:
            net_wait = (self.network_delay_ms / 1000.0) * (0.8 + 0.4 * random.random())
            time.sleep(min(net_wait, 0.2))
            emulated_delay += net_wait

        total_exec_time = calc_time + emulated_delay
        avg_loss = total_loss / max(batches_processed, 1)
        updated_weights = self.model.get_weights()
        payload_bytes = self.model.get_model_size_bytes()
        num_samples = len(self.dataset)

        return (
            self.worker_id,
            updated_weights,
            num_samples,
            avg_loss,
            total_exec_time,
            payload_bytes
        )


def worker_process_entry(worker_kwargs: dict, global_weights: dict, round_num: int, result_queue):
    """
    Point d'entrée pour l'exécution d'un worker dans un sous-processus isolé.
    Permet une réelle utilisation multi-cœurs en parallèle.
    """
    try:
        worker = MobileWorker(**worker_kwargs)
        res = worker.train_round(global_weights, round_num)
        result_queue.put(res)
    except Exception as e:
        result_queue.put({"error": str(e), "worker_id": worker_kwargs.get("worker_id", -1)})
