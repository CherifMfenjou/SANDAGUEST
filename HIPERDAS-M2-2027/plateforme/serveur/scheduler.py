"""
Ordonnanceur adaptatif conscient de la capacité réelle et du consentement.

Implémente la distinction fondamentale (Salem et al., 2023) entre :
  - Capacité déclarée : RAM autorisée, quota journalier, seuil batterie.
  - Capacité réelle   : estimée dynamiquement par Moyenne Mobile Exponentielle (EMA)
                        sur le débit utile observé (échantillons/s), l'efficacité
                        calcul/total et la fiabilité lissée de Laplace.

Invariants garantis :
  1. Aucun nœud dont la batterie est < max(20 %, batterie_min) hors secteur n'est sélectionné.
  2. Aucun nœud en mode `en_charge_seulement` hors secteur n'est sélectionné.
  3. Aucun nœud ayant épuisé son quota journalier ou sa RAM déclarée n'est sélectionné.
  4. Le classement est totalement déterministe (départage par ID de nœud).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
import time

from .schemas import ConsentPolicy, NodePhase
from .state_machine import transition_node

MIN_BATTERY_FLOOR_PCT = 20.0
EMA_ALPHA = 0.35
STRAGGLER_PENALTY_THRESHOLD = 1.5


@dataclass
class NodeRecord:
    """État complet, télémétrie et métriques EMA d'un nœud volontaire."""

    id: str
    token: str
    nom: str
    appareil: str
    simule: bool
    consent: ConsentPolicy
    phase: NodePhase = NodePhase.REGISTERED
    inscrit_a: float = field(default_factory=time.time)
    derniere_vue: float = field(default_factory=time.time)
    batterie: float | None = None
    en_charge: bool | None = None
    temperature_c: float | None = None
    vitesse_bench: float | None = None
    vitesse_ema: float | None = None
    efficacite_ema: float = 0.65
    debit_kbps: float | None = None
    rtt_ms: float | None = None
    tache_id: str | None = None
    taches_ok: int = 0
    taches_perdues: int = 0
    s_calcul: float = 0.0
    s_total: float = 0.0
    s_en_ligne: float = 0.0
    s_calcul_jour: float = 0.0
    jour: str = field(default_factory=lambda: date.today().isoformat())
    octets_envoyes: int = 0
    octets_recus: int = 0

    def set_phase(self, target: NodePhase) -> None:
        """Applique une transition d'état validée par la machine à états."""
        self.phase = transition_node(self.phase, target)

    @property
    def en_ligne(self) -> bool:
        """Retourne True si le nœud est activement connecté."""
        return self.phase not in (NodePhase.STALE, NodePhase.DROPPED)

    @property
    def vitesse_effective(self) -> float:
        """Débit de calcul estimé (EMA si disponible, sinon benchmark initial)."""
        if self.vitesse_ema is not None:
            return self.vitesse_ema
        return self.vitesse_bench or 0.0

    def fiabilite(self) -> float:
        """Probabilité de succès lissée de Laplace : (ok + 1) / (ok + fail + 2)."""
        return (self.taches_ok + 1.0) / (self.taches_ok + self.taches_perdues + 2.0)

    def disponibilite(self, now: float) -> float:
        """Fraction du temps passé en ligne depuis l'inscription."""
        duree = max(now - self.inscrit_a, 1.0)
        return min(1.0, self.s_en_ligne / duree)

    def capacite_reelle(self) -> float:
        """Capacité utile réelle (éch./s) = vitesse_ema * efficacite_ema * fiabilité."""
        v = self.vitesse_effective
        if v <= 0.0:
            return 0.0
        return v * self.efficacite_ema * self.fiabilite()

    def enregistrer_succes(self, nb_samples: int, ms_calcul: float, duree_totale_s: float) -> None:
        """Met à jour les moyennes mobiles exponentielles (EMA) après un round réussi."""
        calc_s = max(ms_calcul / 1000.0, 1e-3)
        tot_s = max(duree_totale_s, calc_s)
        obs_vitesse = nb_samples / calc_s
        obs_eff = min(1.0, calc_s / tot_s)

        if self.vitesse_ema is None:
            self.vitesse_ema = obs_vitesse
        else:
            self.vitesse_ema = EMA_ALPHA * obs_vitesse + (1.0 - EMA_ALPHA) * self.vitesse_ema

        self.efficacite_ema = EMA_ALPHA * obs_eff + (1.0 - EMA_ALPHA) * self.efficacite_ema
        self.taches_ok += 1
        self.s_calcul += calc_s
        self.s_calcul_jour += calc_s
        self.s_total += tot_s

    def enregistrer_echec(self, duree_ecoulee_s: float) -> None:
        """Pénalise la fiabilité et l'efficacité EMA lors d'un décrochage ou timeout."""
        self.taches_perdues += 1
        self.s_total += max(duree_ecoulee_s, 0.0)
        self.efficacite_ema = (1.0 - EMA_ALPHA) * self.efficacite_ema

    def raison_ineligible(self, besoin_mo: float = 0.0) -> str | None:
        """Vérifie l'ensemble des contraintes matérielles et de consentement.

        Returns:
            None si le nœud est éligible, sinon la raison explicite d'exclusion.
        """
        if self.phase == NodePhase.STALE:
            return "hors ligne (timeout)"
        if self.phase == NodePhase.DROPPED:
            return "déconnecté"
        if self.phase == NodePhase.PAUSED:
            return "en pause volontaire"
        if self.phase == NodePhase.COMPUTING or self.tache_id is not None:
            return "occupé"
        if self.vitesse_effective <= 0.0:
            return "benchmark en attente"
        if self.s_calcul_jour >= self.consent.minutes_jour * 60.0:
            return "quota journalier atteint"
        if self.consent.en_charge_seulement and self.en_charge is not True:
            return "secteur requis"
        seuil_bat = max(MIN_BATTERY_FLOOR_PCT, float(self.consent.batterie_min))
        if self.batterie is not None and not self.en_charge and self.batterie * 100.0 < seuil_bat:
            return f"batterie faible (< {int(seuil_bat)}%)"
        if besoin_mo > 0.0 and besoin_mo > self.consent.ram_mo:
            return f"RAM insuffisante ({self.consent.ram_mo} Mo < {besoin_mo:.0f} Mo)"
        return None


class AdaptiveScheduler:
    """Ordonnanceur conscient de la capacité réelle et de la pénalité straggler.

    Complexité : O(N log N) pour la sélection sur N nœuds inscrits.
    """

    def score(self, node: NodeRecord, vmax: float, median_rtt_ms: float) -> float:
        """Calcule le score composite dans [0, 1] d'un terminal volontaire.

        Formule :
          S(k) = (v_ema(k) / vmax) * eff_ema(k) * fiab(k) * f_bat(k) * f_net(k)
        """
        v = node.vitesse_effective
        if v <= 0.0:
            return 0.0
        f_bat = 1.0 if (node.en_charge or node.batterie is None) else (0.5 + 0.5 * node.batterie)
        rtt = node.rtt_ms if node.rtt_ms is not None else median_rtt_ms
        # Pénalité douce pour les terminaux à latence très supérieure à la médiane
        ratio_rtt = rtt / max(median_rtt_ms, 10.0)
        f_net = 1.0 if ratio_rtt <= STRAGGLER_PENALTY_THRESHOLD else max(0.4, 1.0 / ratio_rtt)
        return (v / max(vmax, 1e-9)) * node.efficacite_ema * node.fiabilite() * f_bat * f_net

    def selectionner(
        self,
        nodes: list[NodeRecord],
        k: int,
        besoin_mo: float = 0.0,
    ) -> list[NodeRecord]:
        """Sélectionne les k meilleurs nœuds éligibles de façon déterministe.

        Args:
            nodes: Ensemble des nœuds connus du coordinateur.
            k: Nombre maximal de nœuds à recruter pour le round.
            besoin_mo: Empreinte mémoire estimée de la tâche en Mo.

        Returns:
            Liste ordonnée d'au plus k `NodeRecord` éligibles.
        """
        eligibles = [n for n in nodes if n.raison_ineligible(besoin_mo) is None]
        if not eligibles or k <= 0:
            return []
        vmax = max((n.vitesse_effective for n in eligibles), default=1.0)
        rtts = sorted(n.rtt_ms for n in eligibles if n.rtt_ms is not None)
        med_rtt = rtts[len(rtts) // 2] if rtts else 50.0
        ranked = sorted(
            eligibles,
            key=lambda n: (-self.score(n, vmax, med_rtt), n.id),
        )
        return ranked[:k]
