"""
Coordinateur central d'agrégation FedAvg pour l'apprentissage fédéré (Sujet 10).
Orchestre les rounds de communication, agrège les poids des workers, gère
la tolérance aux pannes et journalise toutes les métriques dans un fichier CSV.

Analogue fonctionnel du motif PhoneFleet (Zhang et al.) et des Cloud Functions (Salem).
"""

import os
import csv
import copy
import time
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from typing import List, Dict, Any, Optional, Tuple
from multiprocessing import Process, Queue

from simulation_sujet10.model import FederatedCNN, evaluate_model
from simulation_sujet10.worker import MobileWorker, worker_process_entry
from simulation_sujet10.dataset import partition_dataset, get_dataset


class FedAvgCoordinator:
    """
    Serveur d'agrégation FedAvg.

    Protocole d'un round :
    1. Diffusion du modèle global W_t à tous les workers sélectionnés.
    2. Chaque worker entraîne localement sur son shard (E époques).
    3. Réception des poids locaux w_k avec gestion du timeout (stragglers/pannes).
    4. Agrégation pondérée : W_{t+1} = Σ (n_k / n_total) * w_k
    5. Évaluation sur le jeu de test global.
    6. Enregistrement des métriques dans le journal CSV.
    """

    def __init__(
        self,
        num_workers: int = 4,
        num_rounds: int = 20,
        local_epochs: int = 1,
        batch_size: int = 32,
        lr: float = 0.01,
        worker_profiles: Optional[List[Dict[str, float]]] = None,
        non_iid: bool = False,
        use_multiprocessing: bool = False,
        use_synthetic: bool = False,
        num_train_samples: int = 12000,
        log_dir: str = "./logs",
        experiment_name: str = "fedavg_default"
    ):
        self.num_workers = num_workers
        self.num_rounds = num_rounds
        self.local_epochs = local_epochs
        self.batch_size = batch_size
        self.lr = lr
        self.non_iid = non_iid
        self.use_multiprocessing = use_multiprocessing
        self.use_synthetic = use_synthetic
        self.num_train_samples = num_train_samples
        self.log_dir = log_dir
        self.experiment_name = experiment_name

        # Profils matériels des workers (hétérogénéité smartphone)
        if worker_profiles is None:
            self.worker_profiles = [
                {"compute_factor": 1.0, "network_delay_ms": 10.0, "dropout_prob": 0.0}
                for _ in range(num_workers)
            ]
        else:
            assert len(worker_profiles) == num_workers
            self.worker_profiles = worker_profiles

        # Modèle global
        self.global_model = FederatedCNN()
        self.criterion = nn.CrossEntropyLoss()

        # Données
        self.train_dataset = None
        self.test_dataset = None
        self.shards = None
        self.test_loader = None

        # Journal de bord
        os.makedirs(log_dir, exist_ok=True)
        self.log_path = os.path.join(log_dir, f"{experiment_name}.csv")
        self.metrics_history = []

    def setup_data(self):
        """Charge et partitionne les données entre les workers."""
        data_dir = os.path.join(os.path.dirname(self.log_dir), "data")
        self.train_dataset, self.test_dataset = get_dataset(
            data_dir=data_dir,
            use_synthetic=self.use_synthetic,
            num_samples=self.num_train_samples
        )
        self.shards = partition_dataset(
            self.train_dataset, self.num_workers, non_iid=self.non_iid
        )
        self.test_loader = DataLoader(self.test_dataset, batch_size=128, shuffle=False)
        print(f"[Coordinateur] Données prêtes : {len(self.train_dataset)} échantillons → "
              f"{self.num_workers} shards ({[len(s) for s in self.shards]})")

    def aggregate_weights(
        self, 
        contributions: List[Tuple[int, Dict[str, torch.Tensor], int]]
    ) -> Dict[str, torch.Tensor]:
        """
        Agrégation FedAvg pondérée par le nombre d'échantillons locaux :
            W_{t+1} = Σ_{k∈K} (n_k / n_total) * w_k
        """
        total_samples = sum(n for _, _, n in contributions)
        
        aggregated = {}
        for key in contributions[0][1].keys():
            aggregated[key] = torch.zeros_like(contributions[0][1][key], dtype=torch.float32)
            for _, weights, n_samples in contributions:
                aggregated[key] += (n_samples / total_samples) * weights[key].float()
        
        return aggregated

    def run_round_sequential(self, round_num: int, global_weights: Dict[str, torch.Tensor]):
        """Exécute un round en mode séquentiel (1 seul cœur, baseline)."""
        contributions = []
        round_losses = []
        round_times = []
        total_payload = 0
        absent_count = 0

        for i in range(self.num_workers):
            profile = self.worker_profiles[i]
            worker = MobileWorker(
                worker_id=i,
                dataset=self.shards[i],
                batch_size=self.batch_size,
                lr=self.lr,
                local_epochs=self.local_epochs,
                compute_factor=profile["compute_factor"],
                network_delay_ms=profile["network_delay_ms"],
                dropout_prob=profile["dropout_prob"]
            )
            result = worker.train_round(global_weights, round_num)
            if result is None:
                absent_count += 1
                continue
            wid, weights, n_samples, loss, exec_time, payload = result
            contributions.append((wid, weights, n_samples))
            round_losses.append(loss)
            round_times.append(exec_time)
            total_payload += payload

        return contributions, round_losses, round_times, total_payload, absent_count

    def run_round_parallel(self, round_num: int, global_weights: Dict[str, torch.Tensor]):
        """Exécute un round en mode parallèle multi-processus (utilisation réelle des N cœurs)."""
        result_queue = Queue()
        processes = []

        for i in range(self.num_workers):
            profile = self.worker_profiles[i]
            worker_kwargs = {
                "worker_id": i,
                "dataset": self.shards[i],
                "batch_size": self.batch_size,
                "lr": self.lr,
                "local_epochs": self.local_epochs,
                "compute_factor": profile["compute_factor"],
                "network_delay_ms": profile["network_delay_ms"],
                "dropout_prob": profile["dropout_prob"]
            }
            p = Process(
                target=worker_process_entry,
                args=(worker_kwargs, global_weights, round_num, result_queue)
            )
            processes.append(p)
            p.start()

        # Collecte des résultats avec timeout
        contributions = []
        round_losses = []
        round_times = []
        total_payload = 0
        absent_count = 0

        for p in processes:
            p.join(timeout=120)

        while not result_queue.empty():
            result = result_queue.get_nowait()
            if result is None:
                absent_count += 1
            elif isinstance(result, dict) and "error" in result:
                print(f"  [Erreur Worker {result['worker_id']}] {result['error']}")
                absent_count += 1
            else:
                wid, weights, n_samples, loss, exec_time, payload = result
                contributions.append((wid, weights, n_samples))
                round_losses.append(loss)
                round_times.append(exec_time)
                total_payload += payload

        return contributions, round_losses, round_times, total_payload, absent_count

    def run(self) -> List[Dict[str, Any]]:
        """
        Lance la boucle complète d'entraînement fédéré.
        """
        if self.train_dataset is None:
            self.setup_data()

        model_size_bytes = self.global_model.get_model_size_bytes()
        total_params = self.global_model.get_total_params()
        print(f"[Coordinateur] Modèle CNN : {total_params:,} paramètres, "
              f"{model_size_bytes / 1024:.1f} Ko par transfert")
        print(f"[Coordinateur] Configuration : {self.num_workers} workers, "
              f"{self.num_rounds} rounds, {self.local_epochs} époque(s) locale(s)")
        print(f"[Coordinateur] Mode : {'PARALLÈLE (multi-cœurs)' if self.use_multiprocessing else 'SÉQUENTIEL'}")
        print(f"[Coordinateur] {'='*60}")

        # Évaluation initiale (modèle aléatoire)
        init_loss, init_acc = evaluate_model(self.global_model, self.test_loader, self.criterion)
        print(f"  Round 0 (init) | Loss: {init_loss:.4f} | Accuracy: {init_acc:.2f}%")

        self.metrics_history = [{
            "round": 0, "test_loss": init_loss, "test_accuracy": init_acc,
            "avg_worker_loss": 0, "round_time_s": 0, "num_contributors": 0,
            "num_absent": 0, "total_payload_bytes": 0,
            "cum_payload_bytes": 0, "max_worker_time_s": 0
        }]

        cumulative_payload = 0

        for r in range(1, self.num_rounds + 1):
            round_start = time.perf_counter()
            global_weights = self.global_model.get_weights()

            if self.use_multiprocessing:
                contributions, losses, times, payload, absent = self.run_round_parallel(r, global_weights)
            else:
                contributions, losses, times, payload, absent = self.run_round_sequential(r, global_weights)

            # Agrégation si au moins un worker a contribué
            if len(contributions) > 0:
                new_weights = self.aggregate_weights(contributions)
                self.global_model.set_weights(new_weights)

            round_time = time.perf_counter() - round_start
            cumulative_payload += payload

            # Évaluation du modèle agrégé
            test_loss, test_acc = evaluate_model(self.global_model, self.test_loader, self.criterion)
            avg_worker_loss = sum(losses) / len(losses) if losses else 0.0
            max_worker_time = max(times) if times else 0.0

            metrics = {
                "round": r,
                "test_loss": test_loss,
                "test_accuracy": test_acc,
                "avg_worker_loss": avg_worker_loss,
                "round_time_s": round_time,
                "num_contributors": len(contributions),
                "num_absent": absent,
                "total_payload_bytes": payload,
                "cum_payload_bytes": cumulative_payload,
                "max_worker_time_s": max_worker_time
            }
            self.metrics_history.append(metrics)

            status = "✓" if len(contributions) == self.num_workers else f"⚠ {absent} absent(s)"
            print(f"  Round {r:3d}/{self.num_rounds} | Loss: {test_loss:.4f} | "
                  f"Acc: {test_acc:.2f}% | Temps: {round_time:.2f}s | "
                  f"Workers: {len(contributions)}/{self.num_workers} {status}")

        # Sauvegarde du journal CSV
        self._save_log()
        
        final = self.metrics_history[-1]
        print(f"\n[Coordinateur] {'='*60}")
        print(f"[Coordinateur] TERMINÉ — Accuracy finale : {final['test_accuracy']:.2f}%")
        print(f"[Coordinateur] Temps total : {sum(m['round_time_s'] for m in self.metrics_history):.1f}s")
        print(f"[Coordinateur] Volume total échangé : {cumulative_payload / (1024*1024):.2f} Mo")
        print(f"[Coordinateur] Journal sauvegardé : {self.log_path}")
        
        return self.metrics_history

    def _save_log(self):
        """Sauvegarde les métriques détaillées dans un fichier CSV."""
        fieldnames = [
            "round", "test_loss", "test_accuracy", "avg_worker_loss",
            "round_time_s", "num_contributors", "num_absent",
            "total_payload_bytes", "cum_payload_bytes", "max_worker_time_s"
        ]
        with open(self.log_path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for m in self.metrics_history:
                writer.writerow(m)
