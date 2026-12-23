"""
Contrats de données typés (Pydantic v2) pour la plateforme HIPERDAS.

Définit l'ensemble des schémas d'entrée/sortie de l'API REST, les énumérations
des machines à états et les vues sérialisées consommées par le tableau de bord
et les clients mobiles.
"""

from __future__ import annotations

from enum import Enum
from typing import Literal
from pydantic import BaseModel, Field


class NodePhase(str, Enum):
    """États possibles d'un terminal volontaire dans le cluster."""

    REGISTERED = "REGISTERED"
    READY = "READY"
    COMPUTING = "COMPUTING"
    PAUSED = "PAUSED"
    STALE = "STALE"
    DROPPED = "DROPPED"


class RoundPhase(str, Enum):
    """États explicites du cycle de vie d'un round d'entraînement fédéré."""

    IDLE = "IDLE"
    RECRUITING = "RECRUITING"
    DISTRIBUTING = "DISTRIBUTING"
    AGGREGATING = "AGGREGATING"
    EVALUATING = "EVALUATING"
    COMPLETED = "COMPLETED"
    ABORTED = "ABORTED"


class AggregationMethod(str, Enum):
    """Stratégies d'agrégation supportées par le coordinateur."""

    FEDAVG = "fedavg"
    FEDPROX = "fedprox"
    RESOURCE_WEIGHTED = "resource_weighted"


class PartitionStrategy(str, Enum):
    """Stratégies de découpage statistique du jeu de données."""

    IID = "iid"
    NON_IID_SHARDS = "non_iid_shards"
    NON_IID_DIRICHLET = "non_iid_dirichlet"


class ConsentPolicy(BaseModel):
    """Politique de consentement explicite déclarée par le volontaire."""

    ram_mo: int = Field(default=256, ge=64, le=4096)
    minutes_jour: int = Field(default=120, ge=5, le=1440)
    en_charge_seulement: bool = Field(default=False)
    batterie_min: int = Field(default=20, ge=20, le=95)


class RegistrationRequest(BaseModel):
    """Requête d'inscription d'un smartphone ou nœud simulé."""

    nom: str = Field(default="Smartphone Volontaire", min_length=1, max_length=60)
    appareil: str = Field(default="Navigateur Web", max_length=160)
    ram_mo: int = Field(default=256, ge=64, le=4096)
    minutes_jour: int = Field(default=120, ge=5, le=1440)
    en_charge_seulement: bool = Field(default=False)
    batterie_min: int = Field(default=20, ge=20, le=95)
    simule: bool = Field(default=False)


class RegistrationResponse(BaseModel):
    """Réponse d'inscription contenant l'identifiant et le jeton de session."""

    status: Literal["ok"] = "ok"
    noeud_id: str
    token: str
    phase: NodePhase


class HeartbeatRequest(BaseModel):
    """Télémétrie périodique transmise par le client volontaire."""

    batterie: float | None = Field(default=None, ge=0.0, le=1.0)
    en_charge: bool | None = None
    pause: bool = False
    vitesse: float | None = Field(default=None, gt=0.0)
    debit_kbps: float | None = Field(default=None, gt=0.0)
    rtt_ms: float | None = Field(default=None, ge=0.0)
    temperature_c: float | None = Field(default=None, ge=0.0, le=100.0)


class TaskAssignment(BaseModel):
    """Charge utile complète envoyée une seule fois au démarrage d'une tâche."""

    tache_id: str
    job_id: str
    round: int
    part: int
    nb_samples: int
    epochs: int
    batch_size: int
    lr: float
    algorithme: AggregationMethod
    mu_prox: float
    topk_ratio: float
    seed: int
    echeance_s: float
    poids_b64: str
    x_b64: str
    y_b64: str


class HeartbeatResponse(BaseModel):
    """Réponse au battement de cœur, portant éventuellement une nouvelle tâche."""

    status: Literal["ok"] = "ok"
    phase: NodePhase
    tache: TaskAssignment | None = None


class ResultRequest(BaseModel):
    """Soumission du résultat d'entraînement local (dense ou sparsifié Top-k)."""

    tache_id: str
    round: int = Field(ge=1)
    nb_samples: int = Field(ge=1)
    ms_calcul: float = Field(ge=0.0)
    perte: float
    format: Literal["dense", "topk_u16"] = "dense"
    poids_b64: str
    topk_ratio: float = Field(default=1.0, gt=0.0, le=1.0)
    nb_elements: int | None = None


class ResultResponse(BaseModel):
    """Accusé de réception idempotent d'une soumission de poids."""

    status: Literal["accepted", "ignored", "rejected"]
    raison: str = ""
    octets_recus: int = 0


class JobCreateRequest(BaseModel):
    """Configuration reproductible d'une expérience d'entraînement fédéré."""

    nom: str = Field(default="Expérience CNN MNIST", min_length=1, max_length=80)
    proprietaire: str = Field(default="Cherif", min_length=1, max_length=40)
    dataset: Literal["mnist"] = "mnist"
    rounds: int = Field(default=5, ge=1, le=200)
    noeuds_par_round: int = Field(default=3, ge=1, le=100)
    taille_part: int = Field(default=200, ge=32, le=5000)
    nb_parts: int = Field(default=6, ge=1, le=200)
    epochs: int = Field(default=1, ge=1, le=20)
    batch_size: int = Field(default=32, ge=8, le=256)
    lr: float = Field(default=0.05, gt=0.0, le=1.0)
    algorithme: AggregationMethod = AggregationMethod.FEDAVG
    mu_prox: float = Field(default=0.01, ge=0.0, le=1.0)
    topk_ratio: float = Field(default=0.25, gt=0.0, le=1.0)
    partition: PartitionStrategy = PartitionStrategy.NON_IID_SHARDS
    dirichlet_alpha: float = Field(default=0.5, gt=0.0, le=100.0)
    seed: int = Field(default=42, ge=0, le=2**31 - 1)
    echeance_s: float = Field(default=35.0, ge=5.0, le=600.0)


class FleetSpawnRequest(BaseModel):
    """Configuration du lancement rapide d'une flotte simulée en un clic."""

    nb_noeuds: int = Field(default=4, ge=1, le=20)


class PivotAnalyzeRequest(BaseModel):
    """Paramètres d'analyse du modèle de coût et Dijkstra (UT-CERC-24-02)."""

    profile: Literal[
        "smartphones_4g",
        "pi3_100mbps",
        "jetson_10gbps",
        "jetson_netem_2mbps",
        "figure_5_1_cp01",
        "figure_5_1_cp05",
    ] = "smartphones_4g"
    grid_m: int = Field(default=3, ge=1, le=8)
    grid_n: int = Field(default=3, ge=1, le=8)
    batch_size: int = Field(default=32, ge=1, le=256)
    ram_budget_mo: float = Field(default=256.0, ge=64.0, le=4096.0)
    topk_ratio: float = Field(default=0.25, gt=0.0, le=1.0)
    cp: float | None = Field(default=None, ge=0.0, le=100.0)
    cc: float | None = Field(default=None, ge=0.0, le=100.0)
    cf: float | None = Field(default=None, ge=0.0, le=100.0)


