"""
Stratégies d'agrégation fédérée interchangeables et idempotentes.

Stratégies supportées :
  - `fedavg`            : moyenne pondérée par la taille d'échantillon n_k (McMahan et al., 2017).
  - `fedprox`           : agrégation FedAvg associée à la régularisation proximale μ côté client (Li et al., 2020).
  - `resource_weighted` : pondération hybride combinant volume n_k et fiabilité/efficacité réelle du nœud.

Invariants :
  - Toute contribution doit avoir la dimension exacte `NUM_PARAMS` et ne contenir aucun NaN/Inf.
  - L'agrégation s'effectue en précision float64 avant conversion finale en float32.
  - Le registre `RoundContributionLedger` garantit l'idempotence (aucune double prise en compte).
"""

from __future__ import annotations

from dataclasses import dataclass, field
import numpy as np

from .schemas import AggregationMethod


@dataclass(frozen=True)
class Contribution:
    """Contribution validée d'un nœud volontaire pour un round donné."""

    tache_id: str
    noeud_id: str
    part: int
    nb_samples: int
    ms_calcul: float
    perte: float
    poids: np.ndarray
    fiabilite: float = 1.0
    octets_recus: int = 0


@dataclass
class RoundContributionLedger:
    """Registre idempotent des contributions acceptées pour le round courant."""

    round_num: int
    accepted_task_ids: set[str] = field(default_factory=set)
    accepted_node_ids: set[str] = field(default_factory=set)
    contributions: list[Contribution] = field(default_factory=list)

    def try_record(self, contrib: Contribution, expected_dim: int) -> tuple[bool, str]:
        """Enregistre une contribution si elle est valide et non dupliquée.

        Returns:
            Tuple (acceptee, raison).
        """
        if contrib.tache_id in self.accepted_task_ids:
            return False, "soumission dupliquée ignorée (idempotence)"
        if contrib.poids.shape != (expected_dim,):
            return False, f"dimension invalide ({contrib.poids.shape}, attendu ({expected_dim},))"
        if not np.all(np.isfinite(contrib.poids)):
            return False, "valeurs non finies (NaN/Inf) détectées"
        if contrib.nb_samples <= 0:
            return False, "nb_samples doit être strictement positif"

        self.accepted_task_ids.add(contrib.tache_id)
        self.accepted_node_ids.add(contrib.noeud_id)
        self.contributions.append(contrib)
        return True, "ok"


def aggregate_contributions(
    contributions: list[Contribution],
    method: AggregationMethod,
    dim: int,
) -> np.ndarray:
    """Agrège une liste non vide de contributions selon la stratégie choisie.

    Args:
        contributions: Contributions validées du round courant.
        method: Méthode d'agrégation (`FEDAVG`, `FEDPROX`, `RESOURCE_WEIGHTED`).
        dim: Dimension du vecteur de paramètres.

    Returns:
        Nouveau vecteur global de poids `float32` de taille `dim`.

    Complexity:
        Temps O(|S_t| * d), mémoire O(d).
    """
    if not contributions:
        raise ValueError("Impossible d'agréger une liste vide de contributions")

    if method == AggregationMethod.RESOURCE_WEIGHTED:
        raw_weights = [c.nb_samples * max(c.fiabilite, 0.1) for c in contributions]
    else:
        # FedAvg et FedProx partagent l'agrégation pondérée par n_k (FedProx agit sur le gradient local)
        raw_weights = [float(c.nb_samples) for c in contributions]

    total = sum(raw_weights)
    if total <= 0.0:
        raise ValueError("Somme des poids d'agrégation nulle")

    acc = np.zeros(dim, dtype=np.float64)
    for contrib, w_k in zip(contributions, raw_weights):
        acc += (w_k / total) * contrib.poids.astype(np.float64)
    return acc.astype(np.float32)
