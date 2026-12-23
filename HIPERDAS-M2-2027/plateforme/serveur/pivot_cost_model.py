"""
Modèle analytique de coût, équations récursives de tuiles et groupement optimal
par algorithme de Dijkstra sur DAG (Rama, Threadgill & Gerstlauer).

Référence pivot exacte :
  - P. Rama, M. Threadgill, A. Gerstlauer, "Distributed Convolutional Neural
    Network Training on Mobile and Edge Clusters", IESS 2024 / IFIPAICT vol. 760,
    pp. 61-73, Springer, 2026. DOI: 10.1007/978-3-032-07102-6_6.
  - P. Rama, A. Gerstlauer, "Distributed Convolutional Neural Network Training
    on Resource-Constrained Mobile and Edge Clusters", Technical Report
    UT-CERC-24-02 (45 pages), University of Texas at Austin, May 2024.

Implémente fidèlement :
  1. Les récurrences de bornes rectangulaires de tuiles (Éq. 4.1a-4.4d) en passe
     avant et en rétropropagation pour convolutions et pooling ;
  2. Le coût de calcul redondant P_g, le coût frontière C_g et la pénalité fixe c_f
     (Éq. 5.1), résolus par plus court chemin de Dijkstra sur DAG (Algorithme 2) ;
  3. La vérification exacte de l'exemple numérique de la Figure 5.1 du rapport ;
  4. Le profil des 16 premières couches de YOLOv2 (608x608x3 -> 38x38x512) et
     le conseiller de régime issu de la Section 6.6 (couplé au `topk_u16` sur
     les couches finales pour répondre au Future Work p. 40).
"""

from __future__ import annotations

from dataclasses import dataclass
import heapq
import math
from typing import Any, Literal


@dataclass(frozen=True)
class TileBounds:
    """Coordonnées inclusives [(x1, y1), (x2, y2)] d'une tuile à une couche donnée."""

    x1: int
    y1: int
    x2: int
    y2: int

    @property
    def width(self) -> int:
        return max(1, self.x2 - self.x1 + 1)

    @property
    def height(self) -> int:
        return max(1, self.y2 - self.y1 + 1)

    @property
    def area(self) -> int:
        return self.width * self.height


@dataclass(frozen=True)
class LayerSpec:
    """Descripteur d'une couche convolutive ou de pooling (YOLOv2 / CNN profond)."""

    index: int
    name: str
    kind: Literal["conv", "pool"]
    kernel: int
    stride: int
    in_channels: int
    out_channels: int
    in_w: int
    in_h: int
    out_w: int
    out_h: int


def _build_yolov2_initial_16_layers() -> tuple[LayerSpec, ...]:
    """Construit le profil exact des 16 premières couches de YOLOv2 (608x608x3)."""
    specs_raw: list[tuple[str, Literal["conv", "pool"], int, int, int, int, int]] = [
        ("Conv1 (3x3)", "conv", 3, 1, 3, 32, 608),
        ("MaxPool1 (2x2)", "pool", 2, 2, 32, 32, 608),
        ("Conv2 (3x3)", "conv", 3, 1, 32, 64, 304),
        ("MaxPool2 (2x2)", "pool", 2, 2, 64, 64, 304),
        ("Conv3 (3x3)", "conv", 3, 1, 64, 128, 152),
        ("Conv4 (1x1)", "conv", 1, 1, 128, 64, 152),
        ("Conv5 (3x3)", "conv", 3, 1, 64, 128, 152),
        ("MaxPool3 (2x2)", "pool", 2, 2, 128, 128, 152),
        ("Conv6 (3x3)", "conv", 3, 1, 128, 256, 76),
        ("Conv7 (1x1)", "conv", 1, 1, 256, 128, 76),
        ("Conv8 (3x3)", "conv", 3, 1, 128, 256, 76),
        ("MaxPool4 (2x2)", "pool", 2, 2, 256, 256, 76),
        ("Conv9 (3x3)", "conv", 3, 1, 256, 512, 38),
        ("Conv10 (1x1)", "conv", 1, 1, 512, 256, 38),
        ("Conv11 (3x3)", "conv", 3, 1, 256, 512, 38),
        ("Conv12 (1x1)", "conv", 1, 1, 512, 256, 38),
    ]
    layers: list[LayerSpec] = []
    for idx, (name, kind, k, s, cin, cout, dim) in enumerate(specs_raw, start=1):
        out_dim = dim // s
        layers.append(
            LayerSpec(
                index=idx,
                name=name,
                kind=kind,
                kernel=k,
                stride=s,
                in_channels=cin,
                out_channels=cout,
                in_w=dim,
                in_h=dim,
                out_w=out_dim,
                out_h=out_dim,
            )
        )
    return tuple(layers)


YOLOV2_INITIAL_16_LAYERS: tuple[LayerSpec, ...] = _build_yolov2_initial_16_layers()


def backward_tile_bounds_forward_pass(
    out_tile: TileBounds,
    kernel: int,
    stride: int,
    kind: Literal["conv", "pool"] = "conv",
) -> TileBounds:
    """Calcule les bornes d'entrée requises lors de la passe avant (Éq. 4.1a-4.2d).

    Traversée arrière (couche l -> l-1) pour déterminer la zone d'entrée
    (centre + halo frontière) nécessaire au calcul de `out_tile`.
    """
    half = (kernel // 2) if kind == "conv" else 0
    return TileBounds(
        x1=out_tile.x1 * stride - half,
        y1=out_tile.y1 * stride - half,
        x2=out_tile.x2 * stride + half + (stride - 1),
        y2=out_tile.y2 * stride + half + (stride - 1),
    )


def forward_tile_bounds_backward_pass(
    in_tile: TileBounds,
    kernel: int,
    stride: int,
    kind: Literal["conv", "pool"] = "conv",
) -> TileBounds:
    """Propage les bornes dépendantes en rétropropagation (Éq. 4.3a-4.4d).

    Traversée avant (couche l -> l+1) sur les cartes de gradients delta.
    """
    if kind == "pool":
        return TileBounds(
            x1=in_tile.x1 // stride,
            y1=in_tile.y1 // stride,
            x2=in_tile.x2 // stride,
            y2=in_tile.y2 // stride,
        )
    half = kernel // 2
    return TileBounds(
        x1=math.ceil((in_tile.x1 - half) / stride),
        y1=math.ceil((in_tile.y1 - half) / stride),
        x2=math.floor((in_tile.x2 + half) / stride),
        y2=math.floor((in_tile.y2 + half) / stride),
    )


def _clamp_tile(tile: TileBounds, max_w: int, max_h: int) -> TileBounds:
    """Borne une tuile au domaine valide de la carte [0, W-1] x [0, H-1] (zero-padding hors bord)."""
    return TileBounds(
        x1=max(0, tile.x1),
        y1=max(0, tile.y1),
        x2=min(max_w - 1, tile.x2),
        y2=min(max_h - 1, tile.y2),
    )


def _group_cost_on_layers(
    layers: tuple[LayerSpec, ...],
    start_idx: int,
    end_idx: int,
    grid_m: int,
    grid_n: int,
    cp: float,
    cc: float,
    cf: float,
) -> dict[str, float]:
    """Évalue le coût (P_g, C_g, c_f) d'un groupe contigu de couches [start_idx, end_idx)."""
    num_tiles = grid_m * grid_n
    last = layers[end_idx - 1]
    # Tuile centrale représentative au milieu de la grille M x N
    ci = grid_m // 2
    cj = grid_n // 2
    tile_w = max(1, math.ceil(last.out_w / grid_m))
    tile_h = max(1, math.ceil(last.out_h / grid_n))
    cur = TileBounds(
        x1=ci * tile_w,
        y1=cj * tile_h,
        x2=min(last.out_w - 1, (ci + 1) * tile_w - 1),
        y2=min(last.out_h - 1, (cj + 1) * tile_h - 1),
    )

    total_macs = 0.0
    halo_elems_per_tile = 0.0

    for l_idx in range(end_idx - 1, start_idx - 1, -1):
        spec = layers[l_idx]
        # Dimension nominale sans frontière à l'entrée de spec
        nom_w = max(1, math.ceil(spec.in_w / grid_m))
        nom_h = max(1, math.ceil(spec.in_h / grid_n))
        req = _clamp_tile(
            backward_tile_bounds_forward_pass(cur, spec.kernel, spec.stride, spec.kind),
            spec.in_w,
            spec.in_h,
        )
        # Opérations MAC de la couche (sur la tuile avec halos x nombre de tuiles)
        mac_tile = (req.width * req.height * spec.in_channels * (spec.kernel ** 2) * spec.out_channels) / (
            spec.stride ** 2
        )
        # Normalisation en millions de MACs pour des ordres de grandeur lisibles
        total_macs += (mac_tile * num_tiles) / 1e6

        if l_idx == start_idx:
            # Données frontières échangées uniquement à l'entrée s du groupe
            halo_area = max(0, req.area - nom_w * nom_h)
            # En float32 (4 octets/élément), exprimé en Mo sur l'ensemble de la grille M x N
            halo_elems_per_tile = float(spec.in_channels * halo_area)

        cur = req

    halo_mb = (halo_elems_per_tile * num_tiles * 4.0) / 1e6
    comp_cost = cp * total_macs
    comm_cost = cc * halo_mb
    total_cost = comp_cost + comm_cost + cf
    return {
        "macs_m": total_macs,
        "halo_mb": halo_mb,
        "compute_cost": comp_cost,
        "comm_cost": comm_cost,
        "sync_cost": cf,
        "total_cost": total_cost,
    }


def _dijkstra_dag(num_nodes: int, edges: dict[tuple[int, int], dict[str, float]]) -> tuple[list[tuple[int, int]], float]:
    """Résout le plus court chemin de 0 à num_nodes - 1 sur un DAG à poids positifs (Algorithme 2)."""
    dist = [math.inf] * num_nodes
    prev: list[int | None] = [None] * num_nodes
    dist[0] = 0.0
    heap: list[tuple[float, int]] = [(0.0, 0)]

    adj: list[list[int]] = [[] for _ in range(num_nodes)]
    for u, v in edges:
        adj[u].append(v)

    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        if u == num_nodes - 1:
            break
        for v in adj[u]:
            w = edges[(u, v)]["total_cost"]
            if d + w < dist[v]:
                dist[v] = d + w
                prev[v] = u
                heapq.heappush(heap, (dist[v], v))

    path: list[tuple[int, int]] = []
    cur = num_nodes - 1
    while cur > 0 and prev[cur] is not None:
        u = prev[cur]
        path.append((u, cur))
        cur = u
    path.reverse()
    return path, dist[num_nodes - 1]


def verify_figure_5_1_example(cp: float = 0.1, cc: float = 2.0, cf: float = 0.0) -> dict[str, Any]:
    """Reproduit exactement l'exemple de DAG à 3 couches de la Figure 5.1 (UT-CERC-24-02).

    Sommets : 0 -> couche l+3, 1 -> couche l+2, 2 -> couche l+1, 3 -> couche l.
    Pour cp=0.1, cc=2, cf=0 :
      - 1 groupe (0 -> 3) : 369 * 0.1 + 12 * 2 = 60.90 (OPTIMAL)
      - 2 groupes (0 -> 2, 2 -> 3) : 32.40 + 38.40 = 70.80
    Pour cp=0.5, cc=2, cf=0 :
      - 1 groupe (0 -> 3) : 369 * 0.5 + 12 * 2 = 208.50
      - 2 groupes (0 -> 2, 2 -> 3) : (144*0.5 + 9*2) + (144*0.5 + 12*2) = 90.0 + 96.0 = 186.0 (OPTIMAL)
    """
    raw_edges = {
        (0, 1): (0.0, 0.0),
        (1, 2): (225.0, 12.0),
        (2, 3): (144.0, 12.0),
        (0, 2): (144.0, 9.0),
        (1, 3): (369.0, 12.0),
        (0, 3): (369.0, 12.0),
    }
    edges: dict[tuple[int, int], dict[str, float]] = {}
    for (u, v), (macs, bd) in raw_edges.items():
        comp = cp * macs
        comm = cc * bd
        edges[(u, v)] = {
            "macs": macs,
            "boundary_elems": bd,
            "compute_cost": round(comp, 4),
            "comm_cost": round(comm, 4),
            "sync_cost": round(cf, 4),
            "total_cost": round(comp + comm + cf, 4),
        }

    path, best_cost = _dijkstra_dag(4, edges)
    cost_1_group = edges[(0, 3)]["total_cost"]
    cost_2_groups = edges[(0, 2)]["total_cost"] + edges[(2, 3)]["total_cost"]

    return {
        "profile": "figure_5_1",
        "label": f"Vérification Figure 5.1 UT-CERC-24-02 (cp={cp}, cc={cc}, cf={cf})",
        "num_layers": 3,
        "optimal_num_groups": len(path),
        "optimal_groups": [{"start": u + 1, "end": v, "label": f"({u} -> {v})", **edges[(u, v)]} for u, v in path],
        "optimal_cost": round(best_cost, 2),
        "one_group_cost": round(cost_1_group, 2),
        "all_layer_sync_cost": round(cost_2_groups, 2),
        "tile_ram_mb_no_tiling": 400.0,
        "tile_ram_mb_with_tiling": 400.0,
        "memory_reduction_x": 1.0,
        "halo_mb_total": round(sum(edges[e]["boundary_elems"] for e in path), 2),
        "compute_share_pct": round(100.0 * sum(edges[e]["compute_cost"] for e in path) / max(best_cost, 1e-9), 1),
        "comm_share_pct": round(
            100.0 * sum(edges[e]["comm_cost"] + edges[e]["sync_cost"] for e in path) / max(best_cost, 1e-9), 1
        ),
        "section_6_6_regime": "Validation exacte des équations 5.1 de Dijkstra sur DAG",
        "recommendation": (
            f"Chemin Dijkstra optimal : {len(path)} groupe(s) pour un coût de {best_cost:.2f} "
            f"(vs 1 groupe = {cost_1_group:.2f} ; coupure = {cost_2_groups:.2f})."
        ),
    }


PIVOT_PROFILES: dict[str, dict[str, Any]] = {
    "pi3_100mbps": {
        "label": "Cluster 6× Raspberry Pi 3 (CPU ARM lent, Ethernet 100 Mbps)",
        # Calcul CPU très coûteux par MAC comparé au transfert réseau et à une faible latence fixe
        "cp": 3.5,
        "cc": 0.45,
        "cf": 0.02,
    },
    "jetson_10gbps": {
        "label": "Cluster 2× Jetson Nano (GPU CUDA rapide, Ethernet 10 Gbps)",
        # Calcul GPU ultra-rapide et lien 10 Gbps -> latence fixe de barrière cf dominante -> 1 groupe
        "cp": 0.00015,
        "cc": 0.002,
        "cf": 2.5,
    },
    "jetson_netem_2mbps": {
        "label": "Cluster 2× Jetson Nano + NetEm bridé (2 Mbps)",
        # Calcul rapide, bande passante sévèrement bridée (cc élevé) -> compromis intermédiaire
        "cp": 0.004,
        "cc": 1.8,
        "cf": 1.2,
    },
    "smartphones_4g": {
        "label": "Flotte Smartphones UY1 (ARM mobile + liaison Wi-Fi/4G asymétrique)",
        # Calcul modéré sur smartphone + coût réseau cellulaire élevé et latence radio
        "cp": 0.04,
        "cc": 2.2,
        "cf": 1.4,
    },
}


def solve_dijkstra_layer_grouping(
    profile: str = "smartphones_4g",
    grid_m: int = 3,
    grid_n: int = 3,
    batch_size: int = 32,
    ram_budget_mo: float = 256.0,
    topk_ratio: float = 0.25,
    cp_override: float | None = None,
    cc_override: float | None = None,
    cf_override: float | None = None,
) -> dict[str, Any]:
    """Exécute l'Algorithme 2 (Dijkstra sur DAG) sur YOLOv2 (16 premières couches)
    et applique le critère de sélection de régime de la Section 6.6.
    """
    if profile == "figure_5_1_cp01":
        return verify_figure_5_1_example(cp=0.1, cc=2.0, cf=0.0)
    if profile == "figure_5_1_cp05":
        return verify_figure_5_1_example(cp=0.5, cc=2.0, cf=0.0)

    cfg = PIVOT_PROFILES.get(profile, PIVOT_PROFILES["smartphones_4g"])
    cp = cp_override if cp_override is not None else cfg["cp"]
    cc = cc_override if cc_override is not None else cfg["cc"]
    cf = cf_override if cf_override is not None else cfg["cf"]

    layers = YOLOV2_INITIAL_16_LAYERS
    n_layers = len(layers)
    edges: dict[tuple[int, int], dict[str, float]] = {}

    for s in range(n_layers):
        for e in range(s + 1, n_layers + 1):
            edges[(s, e)] = _group_cost_on_layers(layers, s, e, grid_m, grid_n, cp, cc, cf)

    path, best_cost = _dijkstra_dag(n_layers + 1, edges)

    # Comparaison avec les deux extrêmes : 1 seul groupe (0->L) et L groupes (couche par couche)
    cost_1_group = edges[(0, n_layers)]["total_cost"]
    cost_per_layer = sum(edges[(i, i + 1)]["total_cost"] for i in range(n_layers))

    # Empreinte mémoire YOLOv2 (référence ~400 Mo sans tiling pour les 16 couches)
    num_tiles = max(1, grid_m * grid_n)
    base_fmap_ram_mb = 355.0
    filter_ram_mb = 45.0
    ram_no_tiling = round(base_fmap_ram_mb + filter_ram_mb, 1)
    # Plus les groupes sont fusionnés, plus le halo augmente légèrement la mémoire par tuile
    funnel_factor = 1.0 + 0.18 * (1.0 - (len(path) - 1) / max(1, n_layers - 1))
    ram_with_tiling = round((base_fmap_ram_mb / num_tiles) * funnel_factor + filter_ram_mb, 1)
    reduction_x = round(ram_no_tiling / max(ram_with_tiling, 1.0), 2)

    total_comp = sum(edges[e]["compute_cost"] for e in path)
    total_comm = sum(edges[e]["comm_cost"] + edges[e]["sync_cost"] for e in path)
    total_halo_mb = sum(edges[e]["halo_mb"] for e in path)

    # Critère de la Section 6.6 + couplage Future Work p. 40 (Top-k sur poids finaux)
    if ram_no_tiling > ram_budget_mo or batch_size < num_tiles:
        regime = "Tiling spatial (couches initiales) + Top-k (poids finaux)"
        reason = (
            f"Pour batch_size={batch_size} < {num_tiles} travailleurs ou une RAM cible ({ram_budget_mo:.0f} Mo) "
            f"< {ram_no_tiling:.0f} Mo, le découpage en {num_tiles} tuiles et {len(path)} groupe(s) "
            f"ramène la mémoire à {ram_with_tiling:.1f} Mo/appareil ({reduction_x}x)."
        )
    else:
        regime = "Parallélisme de données fédéré + Compression Top-k"
        reason = (
            f"Conformément à la Section 6.6 (batch_size={batch_size} >= {num_tiles} travailleurs) et sous "
            f"budget RAM suffisant, le parallélisme de données égale la vitesse du tiling sans échange de "
            f"frontières entre tuiles ; la compression topk_u16 économise {100.0 * (1.0 - 1.5 * topk_ratio):.1f}% d'uplink sur les poids."
        )

    return {
        "profile": profile,
        "label": cfg["label"],
        "cp": cp,
        "cc": cc,
        "cf": cf,
        "num_layers": n_layers,
        "grid": f"{grid_m}x{grid_n}",
        "num_tiles": num_tiles,
        "optimal_num_groups": len(path),
        "optimal_groups": [
            {
                "start": u + 1,
                "end": v,
                "label": f"{layers[u].name} -> {layers[v - 1].name}" if v - u > 1 else layers[u].name,
                "macs_m": round(edges[(u, v)]["macs_m"], 2),
                "halo_mb": round(edges[(u, v)]["halo_mb"], 2),
                "total_cost": round(edges[(u, v)]["total_cost"], 2),
            }
            for u, v in path
        ],
        "optimal_cost": round(best_cost, 2),
        "one_group_cost": round(cost_1_group, 2),
        "all_layer_sync_cost": round(cost_per_layer, 2),
        "tile_ram_mb_no_tiling": ram_no_tiling,
        "tile_ram_mb_with_tiling": ram_with_tiling,
        "memory_reduction_x": reduction_x,
        "halo_mb_total": round(total_halo_mb, 2),
        "compute_share_pct": round(100.0 * total_comp / max(best_cost, 1e-9), 1),
        "comm_share_pct": round(100.0 * total_comm / max(best_cost, 1e-9), 1),
        "section_6_6_regime": regime,
        "recommendation": reason,
    }
