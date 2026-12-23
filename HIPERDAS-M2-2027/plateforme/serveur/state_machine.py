"""
Machines à états explicites et validées pour les nœuds volontaires et les rounds.

Garantit qu'aucune transition illégale ne peut corrompre l'état du coordinateur.
Chaque transition est tracée et vérifiée par invariant.
"""

from __future__ import annotations

from .schemas import NodePhase, RoundPhase


class InvalidTransitionError(RuntimeError):
    """Levée lorsqu'une transition d'état non autorisée est tentée."""


ALLOWED_NODE_TRANSITIONS: dict[NodePhase, frozenset[NodePhase]] = {
    NodePhase.REGISTERED: frozenset({NodePhase.READY, NodePhase.PAUSED, NodePhase.STALE, NodePhase.DROPPED}),
    NodePhase.READY: frozenset({NodePhase.READY, NodePhase.COMPUTING, NodePhase.PAUSED, NodePhase.STALE, NodePhase.DROPPED}),
    NodePhase.COMPUTING: frozenset({NodePhase.COMPUTING, NodePhase.READY, NodePhase.PAUSED, NodePhase.STALE, NodePhase.DROPPED}),
    NodePhase.PAUSED: frozenset({NodePhase.PAUSED, NodePhase.READY, NodePhase.STALE, NodePhase.DROPPED}),
    NodePhase.STALE: frozenset({NodePhase.STALE, NodePhase.READY, NodePhase.PAUSED, NodePhase.DROPPED}),
    NodePhase.DROPPED: frozenset({NodePhase.DROPPED, NodePhase.READY}),
}

ALLOWED_ROUND_TRANSITIONS: dict[RoundPhase, frozenset[RoundPhase]] = {
    RoundPhase.IDLE: frozenset({RoundPhase.RECRUITING, RoundPhase.ABORTED}),
    RoundPhase.RECRUITING: frozenset({RoundPhase.RECRUITING, RoundPhase.DISTRIBUTING, RoundPhase.ABORTED}),
    RoundPhase.DISTRIBUTING: frozenset({RoundPhase.DISTRIBUTING, RoundPhase.AGGREGATING, RoundPhase.RECRUITING, RoundPhase.ABORTED}),
    RoundPhase.AGGREGATING: frozenset({RoundPhase.EVALUATING, RoundPhase.ABORTED}),
    RoundPhase.EVALUATING: frozenset({RoundPhase.RECRUITING, RoundPhase.COMPLETED, RoundPhase.ABORTED}),
    RoundPhase.COMPLETED: frozenset({RoundPhase.COMPLETED}),
    RoundPhase.ABORTED: frozenset({RoundPhase.ABORTED}),
}


def transition_node(current: NodePhase, target: NodePhase) -> NodePhase:
    """Valide et effectue une transition d'état d'un nœud volontaire."""
    allowed = ALLOWED_NODE_TRANSITIONS.get(current, frozenset())
    if target not in allowed:
        raise InvalidTransitionError(f"Transition nœud interdite : {current.value} -> {target.value}")
    return target


def transition_round(current: RoundPhase, target: RoundPhase) -> RoundPhase:
    """Valide et effectue une transition d'état d'un round d'entraînement."""
    allowed = ALLOWED_ROUND_TRANSITIONS.get(current, frozenset())
    if target not in allowed:
        raise InvalidTransitionError(f"Transition round interdite : {current.value} -> {target.value}")
    return target
