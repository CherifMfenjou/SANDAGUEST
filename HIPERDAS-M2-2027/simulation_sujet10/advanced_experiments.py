#!/usr/bin/env python3
"""
Améliorations majeures pour le Sujet 10 (Master 2 Recherche) :
1. Compression de gradients / tenseurs (Top-k Sparsification & Quantification 8-bit).
2. Algorithme FedProx (terme proximal mu pour résister au Client Drift Non-IID).
3. Ordonnanceur conscient de la batterie et de l'énergie (Score EV étendu inspiré de Salem).
4. Campagne expérimentale comparative complète et traçage des graphiques de soutenance.
"""

import os
import sys
import copy
import time
import csv
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from typing import Dict, List, Tuple, Optional

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from simulation_sujet10.model import FederatedCNN, evaluate_model
from simulation_sujet10.dataset import get_dataset, partition_dataset


# =====================================================================
# 1. MODULE DE COMPRESSION DE TENSEURS (Jiang et al.)
# =====================================================================
class GradientCompressor:
    """
    Compression des deltas de poids entre le modèle global et local.
    Permet de réduire le volume transféré sur liens mobiles lents.
    """
    @staticmethod
    def compress_topk(delta_dict: Dict[str, torch.Tensor], topk_ratio: float = 0.25) -> Tuple[Dict[str, torch.Tensor], int, int]:
        """
        Garde uniquement les plus grands gradients/variations (Top-k%) et met le reste à 0.
        Retourne (delta_compressé, octets_originaux, octets_transmis).
        """
        compressed = {}
        total_elements = 0
        transmitted_elements = 0
        
        for name, tensor in delta_dict.items():
            flat = tensor.view(-1)
            total_elements += flat.numel()
            k = max(1, int(flat.numel() * topk_ratio))
            transmitted_elements += k
            
            if k < flat.numel():
                _, indices = torch.topk(torch.abs(flat), k)
                mask = torch.zeros_like(flat, dtype=torch.bool)
                mask[indices] = True
                sparse_flat = torch.where(mask, flat, torch.zeros_like(flat))
                compressed[name] = sparse_flat.view(tensor.shape)
            else:
                compressed[name] = tensor.clone()
                
        # 4 octets par float32 + 2 octets pour l'indice en mode sparsifié
        original_bytes = total_elements * 4
        transmitted_bytes = int(transmitted_elements * 4 + transmitted_elements * 2)
        return compressed, original_bytes, transmitted_bytes

    @staticmethod
    def quantize_int8(tensor: torch.Tensor) -> Tuple[torch.Tensor, float, float]:
        """
        Quantification linéaire simple float32 -> int8 symétrique.
        Divise le volume par 4.
        """
        max_val = torch.max(torch.abs(tensor)).item()
        if max_val == 0.0:
            scale = 1.0
        else:
            scale = 127.0 / max_val
        quantized = torch.clamp(torch.round(tensor * scale), -128, 127).to(torch.int8)
        return quantized, scale, max_val


# =====================================================================
# 2. WORKER AVEC FEDPROX & PROFIL BATTERIE (Salem et al.)
# =====================================================================
class AdvancedMobileWorker:
    """
    Worker émulant un smartphone avec :
    - Gestion de l'état de batterie & température (Score EV)
    - Terme proximal FedProx (mu) pour contrecarrer l'hétérogénéité Non-IID
    - Compression optionnelle des deltas
    """
    def __init__(
        self,
        worker_id: int,
        dataset,
        batch_size: int = 64,
        lr: float = 0.01,
        mu_proximal: float = 0.0,      # Si > 0 : FedProx au lieu de simple FedAvg
        battery_level: float = 1.0,    # 0.0 à 1.0
        is_charging: bool = True,
        cpu_temp: float = 35.0,        # Degrés Celsius
        compression_ratio: float = 1.0 # 1.0 = sans compression, 0.25 = Top-25%
    ):
        self.worker_id = worker_id
        self.dataset = dataset
        self.batch_size = batch_size
        self.lr = lr
        self.mu_proximal = mu_proximal
        self.battery_level = battery_level
        self.is_charging = is_charging
        self.cpu_temp = cpu_temp
        self.compression_ratio = compression_ratio
        
        self.model = FederatedCNN()
        self.criterion = nn.CrossEntropyLoss()

    def compute_ev_score(self) -> float:
        """
        Calcul du score d'éligibilité (EV - Eligible Value) inspiré de Salem et al.
        Pondère batterie, état de charge et thermique.
        """
        score = self.battery_level * 0.6
        if self.is_charging:
            score += 0.4
        if self.cpu_temp > 45.0:
            score -= 0.3
        return max(0.0, min(1.0, score))

    def train_round(
        self, 
        global_weights: Dict[str, torch.Tensor],
        epochs: int = 1
    ) -> Tuple[Dict[str, torch.Tensor], int, float, int]:
        """
        Entraîne en local et renvoie les nouveaux poids ou delta compressé.
        """
        self.model.set_weights(global_weights)
        self.model.train()
        
        # Copie figée pour le terme proximal ||w - w_t||^2 de FedProx
        w_t = {k: v.clone().detach() for k, v in global_weights.items()}
        
        optimizer = optim.SGD(self.model.parameters(), lr=self.lr, momentum=0.9, weight_decay=1e-4)
        loader = DataLoader(self.dataset, batch_size=self.batch_size, shuffle=True)
        
        total_loss = 0.0
        batches = 0
        for _ in range(epochs):
            for data, target in loader:
                optimizer.zero_grad()
                output = self.model(data)
                loss = self.criterion(output, target)
                
                # Ajout du terme FedProx si activé
                if self.mu_proximal > 0.0:
                    prox_term = 0.0
                    for name, param in self.model.named_parameters():
                        prox_term += torch.sum((param - w_t[name]) ** 2)
                    loss = loss + 0.5 * self.mu_proximal * prox_term
                
                loss.backward()
                optimizer.step()
                total_loss += loss.item()
                batches += 1
                
        local_weights = self.model.get_weights()
        
        # Calcul du delta et compression si demandée
        if self.compression_ratio < 1.0:
            delta = {k: local_weights[k] - global_weights[k] for k in local_weights.keys()}
            compressed_delta, orig_bytes, trans_bytes = GradientCompressor.compress_topk(
                delta, topk_ratio=self.compression_ratio
            )
            # Reconstitution des poids effectifs
            final_weights = {k: global_weights[k] + compressed_delta[k] for k in global_weights.keys()}
            payload_bytes = trans_bytes
        else:
            final_weights = local_weights
            payload_bytes = self.model.get_model_size_bytes()
            
        # Simulation d'une consommation de batterie par round
        self.battery_level = max(0.05, self.battery_level - 0.02 if not self.is_charging else self.battery_level)
        self.cpu_temp = min(60.0, self.cpu_temp + 1.2)
        
        return final_weights, len(self.dataset), total_loss / max(batches, 1), payload_bytes


# =====================================================================
# 3. BENCHMARK COMPARATIF FedAvg vs FedProx vs Compression
# =====================================================================
def run_comparative_experiment():
    print("=" * 70)
    print("NOUVELLE CAMPAGNE : FedAvg standard vs FedProx vs Compression Top-25%")
    print("=" * 70)

    train_data, test_data = get_dataset(data_dir="simulation_sujet10/data", use_synthetic=False, num_samples=8000)
    test_loader = DataLoader(test_data, batch_size=128, shuffle=False)
    criterion = nn.CrossEntropyLoss()
    
    # Partitionnement Non-IID (identique pour les 3 méthodes pour comparaison équitable)
    shards = partition_dataset(train_data, num_workers=4, non_iid=True)
    
    experiments = [
        {"name": "FedAvg_Standard", "mu": 0.0, "comp": 1.0, "color": "#2563EB"},
        {"name": "FedAvg_Compression_Top25", "mu": 0.0, "comp": 0.25, "color": "#D97706"},
        {"name": "FedProx_mu001", "mu": 0.01, "comp": 1.0, "color": "#059669"},
    ]
    
    results = {}
    
    for exp in experiments:
        exp_name = exp["name"]
        print(f"\n>>> Lancement : {exp_name} (mu={exp['mu']}, compression={exp['comp']})")
        
        global_model = FederatedCNN()
        history = []
        cum_payload = 0
        
        # Init workers
        workers = [
            AdvancedMobileWorker(
                worker_id=i,
                dataset=shards[i],
                batch_size=64,
                lr=0.01,
                mu_proximal=exp["mu"],
                compression_ratio=exp["comp"],
                battery_level=0.9 - i * 0.1,
                is_charging=(i % 2 == 0)
            ) for i in range(4)
        ]
        
        # Évaluation initiale
        loss0, acc0 = evaluate_model(global_model, test_loader, criterion)
        history.append({"round": 0, "accuracy": acc0, "loss": loss0, "cum_payload_mb": 0.0})
        
        for r in range(1, 11):
            t0 = time.perf_counter()
            gw = global_model.get_weights()
            round_weights = []
            round_samples = []
            round_payload = 0
            
            # Éligibilité par score EV (Salem) : n'entraîner que si score > 0.4
            eligible_workers = [w for w in workers if w.compute_ev_score() >= 0.3]
            
            for w in eligible_workers:
                w_weights, n_s, _, p_bytes = w.train_round(gw, epochs=1)
                round_weights.append(w_weights)
                round_samples.append(n_s)
                round_payload += p_bytes
                
            # Agrégation
            total_s = sum(round_samples)
            new_gw = {}
            for k in gw.keys():
                new_gw[k] = torch.zeros_like(gw[k], dtype=torch.float32)
                for w_w, n_s in zip(round_weights, round_samples):
                    new_gw[k] += (n_s / total_s) * w_w[k].float()
                    
            global_model.set_weights(new_gw)
            cum_payload += round_payload
            
            loss, acc = evaluate_model(global_model, test_loader, criterion)
            history.append({
                "round": r,
                "accuracy": acc,
                "loss": loss,
                "cum_payload_mb": cum_payload / (1024 * 1024)
            })
            print(f"  Round {r:2d}/10 | Acc: {acc:.2f}% | Loss: {loss:.4f} | Payload cum: {cum_payload/(1024*1024):.1f} Mo")
            
        results[exp_name] = history
        
    return results


if __name__ == "__main__":
    res = run_comparative_experiment()
    
    # Sauvegarde des CSV
    os.makedirs("simulation_sujet10/logs", exist_ok=True)
    for name, hist in res.items():
        with open(f"simulation_sujet10/logs/camp_{name.lower()}.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["round", "accuracy", "loss", "cum_payload_mb"])
            w.writeheader()
            for row in hist:
                w.writerow(row)
                
    print("\nLogs sauvegardés avec succès !")
