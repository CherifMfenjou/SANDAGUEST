"""Tests du modèle analytique UT-CERC-24-02 (Dijkstra, Éq. 4.1-5.1), flotte simulée et archives."""

from __future__ import annotations

import os
import sys
import numpy as np
from fastapi.testclient import TestClient

ICI = os.path.dirname(os.path.abspath(__file__))
PLATEFORME = os.path.dirname(ICI)
if PLATEFORME not in sys.path:
    sys.path.insert(0, PLATEFORME)

from serveur.coordinateur import Coordinateur
from serveur.pivot_cost_model import (
    TileBounds,
    YOLOV2_INITIAL_16_LAYERS,
    backward_tile_bounds_forward_pass,
    forward_tile_bounds_backward_pass,
    solve_dijkstra_layer_grouping,
    verify_figure_5_1_example,
)
from serveur.serveur import create_app


def _synthetic_dataset(n_train: int = 240, n_test: int = 80):
    rng = np.random.default_rng(7)
    xtr = rng.integers(0, 255, size=(n_train, 784), dtype=np.uint8)
    ytr = np.arange(n_train, dtype=np.int64) % 10
    xte = rng.integers(0, 255, size=(n_test, 784), dtype=np.uint8)
    yte = np.arange(n_test, dtype=np.int64) % 10
    return xtr, ytr, xte, yte


def test_recursive_tile_bounds_eq_4_1_to_4_4() -> None:
    """Vérifie les récurrences exactes de tuiles (Éq. 4.1a-4.4d) en conv et pooling."""
    t_out = TileBounds(x1=2, y1=2, x2=5, y2=5)
    t_conv = backward_tile_bounds_forward_pass(t_out, kernel=3, stride=1, kind="conv")
    assert t_conv == TileBounds(x1=1, y1=1, x2=6, y2=6)

    t_pool = backward_tile_bounds_forward_pass(t_out, kernel=2, stride=2, kind="pool")
    assert t_pool == TileBounds(x1=4, y1=4, x2=11, y2=11)

    t_bwd_conv = forward_tile_bounds_backward_pass(TileBounds(x1=2, y1=2, x2=9, y2=9), kernel=3, stride=2, kind="conv")
    assert t_bwd_conv == TileBounds(x1=1, y1=1, x2=5, y2=5)

    t_bwd_pool = forward_tile_bounds_backward_pass(TileBounds(x1=4, y1=4, x2=11, y2=11), kernel=2, stride=2, kind="pool")
    assert t_bwd_pool == TileBounds(x1=2, y1=2, x2=5, y2=5)


def test_figure_5_1_numerical_verification() -> None:
    """Reproduit exactement l'exemple de coût Figure 5.1 du rapport UT-CERC-24-02."""
    res_cp01 = verify_figure_5_1_example(cp=0.1, cc=2.0, cf=0.0)
    assert res_cp01["optimal_num_groups"] == 1
    assert res_cp01["optimal_cost"] == 60.9
    assert res_cp01["all_layer_sync_cost"] == 70.8

    res_cp05 = verify_figure_5_1_example(cp=0.5, cc=2.0, cf=0.0)
    assert res_cp05["optimal_num_groups"] == 2
    assert res_cp05["optimal_cost"] == 186.0
    assert res_cp05["one_group_cost"] == 208.5


def test_dijkstra_regimes_pi3_jetson_and_section_6_6() -> None:
    """Vérifie les bascules Pi3 (16 grps), Jetson 10 Gbps (1 grp), NetEm 2 Mbps et Sec. 6.6."""
    assert len(YOLOV2_INITIAL_16_LAYERS) == 16

    pi3 = solve_dijkstra_layer_grouping(profile="pi3_100mbps", grid_m=3, grid_n=3, batch_size=1, ram_budget_mo=128)
    assert pi3["optimal_num_groups"] >= 10
    assert pi3["tile_ram_mb_with_tiling"] < 120.0
    assert "Tiling" in pi3["section_6_6_regime"]

    jetson_fast = solve_dijkstra_layer_grouping(profile="jetson_10gbps", grid_m=2, grid_n=2, batch_size=1, ram_budget_mo=256)
    assert jetson_fast["optimal_num_groups"] == 1

    jetson_netem = solve_dijkstra_layer_grouping(profile="jetson_netem_2mbps", grid_m=3, grid_n=3, batch_size=32, ram_budget_mo=512)
    assert jetson_fast["optimal_num_groups"] < jetson_netem["optimal_num_groups"] < pi3["optimal_num_groups"]
    assert jetson_netem["optimal_cost"] <= jetson_netem["one_group_cost"]
    assert jetson_netem["optimal_cost"] <= jetson_netem["all_layer_sync_cost"]
    assert "Parallélisme de données" in jetson_netem["section_6_6_regime"]


def test_api_pivot_fleet_and_runs_archives(tmp_path) -> None:
    """Teste /api/pivot/analyser, /api/flotte/simuler|/arreter et /api/runs."""
    coord = Coordinateur(runs_root=str(tmp_path), eval_subset=40, dataset=_synthetic_dataset())
    app = create_app(coordinateur=coord, tick_interval_s=0.1)

    with TestClient(app) as client:
        r_pv = client.post(
            "/api/pivot/analyser",
            json={"profile": "figure_5_1_cp05", "grid_m": 3, "grid_n": 3, "batch_size": 32, "ram_budget_mo": 256},
        )
        assert r_pv.status_code == 200
        assert r_pv.json()["optimal_cost"] == 186.0

        r_spawn = client.post("/api/flotte/simuler", json={"nb_noeuds": 3})
        assert r_spawn.status_code == 200
        assert r_spawn.json()["nb_noeuds"] == 3

        r_state = client.get("/api/etat")
        assert r_state.status_code == 200
        assert r_state.json()["flotte_simulee_active"] is True
        assert r_state.json()["stats"]["en_ligne"] == 3

        r_runs = client.get("/api/runs")
        assert r_runs.status_code == 200
        assert isinstance(r_runs.json()["runs"], list)

        r_bad = client.get("/api/runs/bad$run/metrics.csv")
        assert r_bad.status_code == 400

        r_stop = client.post("/api/flotte/arreter", json={})
        assert r_stop.status_code == 200
        assert r_stop.json()["arretes"] == 3
