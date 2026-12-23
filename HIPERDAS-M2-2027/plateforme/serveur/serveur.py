"""
Couche API FastAPI mince pour la plateforme HIPERDAS (Sujet 10).

Responsabilités strictes :
  - Validation des entrées via Pydantic v2 (`schemas.py`) ;
  - Protection de toutes les mutations d'état via `coord.lock` (`asyncio.Lock`) ;
  - Cycle de vie propre (`lifespan`) pour la boucle de supervision ;
  - Exposition des routes REST, des exports CSV et des fichiers statiques web.
"""

from __future__ import annotations

import asyncio
import base64
from contextlib import asynccontextmanager
import os
import re
import socket
import sys

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
PLATEFORME_DIR = os.path.dirname(ICI)
WEB_DIR = os.path.join(PLATEFORME_DIR, "web")
WORKSPACE_ROOT = os.path.dirname(PLATEFORME_DIR)
if PLATEFORME_DIR not in sys.path:
    sys.path.insert(0, PLATEFORME_DIR)

from serveur import modele_np as M
from serveur.compression import ErrorFeedbackBuffer, encode_update_b64
from serveur.coordinateur import Coordinateur
from serveur.pivot_cost_model import solve_dijkstra_layer_grouping
from serveur.schemas import (
    ConsentPolicy,
    FleetSpawnRequest,
    HeartbeatRequest,
    HeartbeatResponse,
    JobCreateRequest,
    NodePhase,
    PivotAnalyzeRequest,
    RegistrationRequest,
    RegistrationResponse,
    ResultRequest,
    ResultResponse,
)
from serveur.telemetry import RUNS_ROOT

PROFILS_FLOTTE_INTEGREE = [
    {"nom": "Galaxy S22 (Simulé)", "bat": 0.88, "chg": True, "vitesse": 680.0, "ram": 512, "rtt": 18.0},
    {"nom": "Pixel 7 (Simulé)", "bat": 0.64, "chg": False, "vitesse": 540.0, "ram": 256, "rtt": 35.0},
    {"nom": "Redmi Note (Simulé)", "bat": 0.48, "chg": False, "vitesse": 390.0, "ram": 256, "rtt": 72.0},
    {"nom": "Tecno Spark (Simulé)", "bat": 0.35, "chg": False, "vitesse": 280.0, "ram": 128, "rtt": 115.0},
]

_SAFE_RUN_ID_RE = re.compile(r"^[A-Za-z0-9._-]+$")


def get_lan_ip() -> str:
    """Détermine l'adresse IP locale LAN pour la connexion des smartphones."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"


def create_app(coordinateur: Coordinateur | None = None, tick_interval_s: float = 0.5) -> FastAPI:
    """Fabrique l'application FastAPI (facilite l'injection de dépendances en tests)."""
    coord = coordinateur if coordinateur is not None else Coordinateur()
    fleet_tasks: list[asyncio.Task] = []
    fleet_node_ids: list[str] = []

    async def _stop_simulated_fleet() -> int:
        stopped = 0
        for task in list(fleet_tasks):
            if not task.done():
                task.cancel()
        for task in list(fleet_tasks):
            try:
                await task
            except asyncio.CancelledError:
                pass
        fleet_tasks.clear()
        async with coord.lock:
            for nid in list(fleet_node_ids):
                node = coord.noeuds.get(nid)
                if node is not None and node.en_ligne:
                    coord.retirer(node)
                    stopped += 1
        fleet_node_ids.clear()
        return stopped

    async def _simulated_worker_loop(node_id: str, profil: dict) -> None:
        ef = ErrorFeedbackBuffer(M.NUM_PARAMS)
        loop = asyncio.get_running_loop()
        hb = HeartbeatRequest(
            batterie=profil["bat"],
            en_charge=profil["chg"],
            pause=False,
            vitesse=profil["vitesse"],
            rtt_ms=profil["rtt"],
        )
        while True:
            async with coord.lock:
                node = coord.noeuds.get(node_id)
                if node is None or node.phase == NodePhase.DROPPED:
                    return
                tache = coord.battement(node, hb)
            if tache is not None:
                w_global = np.frombuffer(base64.b64decode(tache.poids_b64), dtype="<f4").copy()
                x_u8 = np.frombuffer(base64.b64decode(tache.x_b64), dtype=np.uint8).reshape(-1, 784)
                y = np.frombuffer(base64.b64decode(tache.y_b64), dtype=np.uint8)

                def _train_and_encode() -> tuple[str, str, float, float]:
                    import time as _time
                    t0 = _time.perf_counter()
                    w_local, perte = M.entrainer(
                        w_global,
                        x_u8,
                        y,
                        epochs=tache.epochs,
                        batch=tache.batch_size,
                        lr=tache.lr,
                        seed=tache.seed,
                        mu_prox=tache.mu_prox,
                    )
                    ms_calc = (_time.perf_counter() - t0) * 1000.0
                    fmt, b64, _raw, _nb_el = encode_update_b64(w_global, w_local, tache.topk_ratio, ef)
                    return fmt, b64, ms_calc, float(perte)

                train_fut = loop.run_in_executor(None, _train_and_encode)
                while not train_fut.done():
                    await asyncio.sleep(2.0)
                    async with coord.lock:
                        cur_node = coord.noeuds.get(node_id)
                        if cur_node is not None and cur_node.phase != NodePhase.DROPPED:
                            coord.battement(cur_node, hb)
                fmt, b64, ms_calc, perte = await train_fut
                async with coord.lock:
                    node = coord.noeuds.get(node_id)
                    tache_rec = coord.taches.get(tache.tache_id)
                    if node is not None and tache_rec is not None:
                        coord.recevoir_resultat(
                            tache=tache_rec,
                            node=node,
                            round_num=tache.round,
                            nb_samples=tache.nb_samples,
                            ms_calcul=ms_calc,
                            perte=perte,
                            fmt=fmt,
                            poids_b64=b64,
                        )
            await asyncio.sleep(1.0)

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        stop_event = asyncio.Event()

        async def supervisor_loop() -> None:
            loop = asyncio.get_running_loop()
            while not stop_event.is_set():
                try:
                    async with coord.lock:
                        to_aggregate = coord.tick()
                        snapshots = [
                            (job, *coord.preparer_agregation(job)) for job in to_aggregate
                        ]
                    for job, contribs, method in snapshots:
                        w_new, perte, acc = await loop.run_in_executor(
                            None, coord.executer_agregation_et_eval, contribs, method
                        )
                        async with coord.lock:
                            coord.appliquer_agregation(job, contribs, w_new, perte, acc)
                except Exception as exc:  # pragma: no cover - garde-fou boucle de fond
                    coord.log("erreur", f"Superviseur : {exc}")
                await asyncio.sleep(tick_interval_s)

        task = asyncio.create_task(supervisor_loop())
        try:
            yield
        finally:
            stop_event.set()
            await _stop_simulated_fleet()
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass

    app = FastAPI(
        title="UY1 DistCNN Studio — Apprentissage Distribué Mobile",
        version="2.5.0",
        lifespan=lifespan,
    )
    app.state.coord = coord

    @app.middleware("http")
    async def no_cache_static_middleware(request: Request, call_next):
        response = await call_next(request)
        if request.url.path in ("/", "/volontaire") or request.url.path.startswith("/static/"):
            response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
            response.headers["Pragma"] = "no-cache"
        return response

    def _verifier_token(node_token: str, header_token: str | None) -> None:
        if header_token is not None and header_token != node_token:
            raise HTTPException(status_code=401, detail="Jeton de session invalide")

    # ---------------- Routes Nœuds Volontaires ----------------
    @app.post("/api/noeuds/inscription", response_model=RegistrationResponse)
    async def inscrire_noeud(p: RegistrationRequest) -> RegistrationResponse:
        consent = ConsentPolicy(
            ram_mo=p.ram_mo,
            minutes_jour=p.minutes_jour,
            en_charge_seulement=p.en_charge_seulement,
            batterie_min=p.batterie_min,
        )
        async with coord.lock:
            node = coord.inscrire(p.nom, p.appareil, consent, simule=p.simule)
            return RegistrationResponse(noeud_id=node.id, token=node.token, phase=node.phase)

    @app.post("/api/noeuds/{noeud_id}/battement", response_model=HeartbeatResponse)
    async def battement_noeud(
        noeud_id: str,
        p: HeartbeatRequest,
        x_node_token: str | None = Header(default=None),
    ) -> HeartbeatResponse:
        async with coord.lock:
            node = coord.noeuds.get(noeud_id)
            if node is None:
                raise HTTPException(status_code=404, detail="Nœud non trouvé")
            _verifier_token(node.token, x_node_token)
            tache = coord.battement(node, p)
            return HeartbeatResponse(phase=node.phase, tache=tache)

    @app.post("/api/noeuds/{noeud_id}/resultat", response_model=ResultResponse)
    async def soumettre_resultat(
        noeud_id: str,
        p: ResultRequest,
        x_node_token: str | None = Header(default=None),
    ) -> ResultResponse:
        async with coord.lock:
            node = coord.noeuds.get(noeud_id)
            if node is None:
                raise HTTPException(status_code=404, detail="Nœud non trouvé")
            _verifier_token(node.token, x_node_token)
            tache = coord.taches.get(p.tache_id)
            if tache is None:
                raise HTTPException(status_code=404, detail="Tâche introuvable")
            status, raison, octets = coord.recevoir_resultat(
                tache=tache,
                node=node,
                round_num=p.round,
                nb_samples=p.nb_samples,
                ms_calcul=p.ms_calcul,
                perte=p.perte,
                fmt=p.format,
                poids_b64=p.poids_b64,
            )
            return ResultResponse(status=status, raison=raison, octets_recus=octets)

    @app.post("/api/noeuds/{noeud_id}/quitter")
    async def quitter_plateforme(
        noeud_id: str,
        x_node_token: str | None = Header(default=None),
    ) -> dict[str, str]:
        async with coord.lock:
            node = coord.noeuds.get(noeud_id)
            if node is not None:
                _verifier_token(node.token, x_node_token)
                coord.retirer(node)
        return {"status": "ok"}

    # ---------------- Routes Supervision & Expériences ----------------
    @app.get("/api/etat")
    async def etat_global() -> dict:
        async with coord.lock:
            data = coord.etat()
        data["lan_ip"] = get_lan_ip()
        data["flotte_simulee_active"] = any(not t.done() for t in fleet_tasks)
        return data

    @app.post("/api/flotte/simuler")
    async def simuler_flotte_integree(p: FleetSpawnRequest) -> dict:
        await _stop_simulated_fleet()
        created = []
        async with coord.lock:
            for i in range(p.nb_noeuds):
                profil = PROFILS_FLOTTE_INTEGREE[i % len(PROFILS_FLOTTE_INTEGREE)]
                consent = ConsentPolicy(ram_mo=profil["ram"], minutes_jour=120, batterie_min=20)
                node = coord.inscrire(
                    f"{profil['nom']} #{i + 1}",
                    "Simulateur Intégré HIPERDAS v2.5",
                    consent,
                    simule=True,
                )
                coord.battement(
                    node,
                    HeartbeatRequest(
                        batterie=profil["bat"],
                        en_charge=profil["chg"],
                        pause=False,
                        vitesse=profil["vitesse"],
                        rtt_ms=profil["rtt"],
                    ),
                )
                fleet_node_ids.append(node.id)
                created.append(node.id)
        for idx, nid in enumerate(created):
            profil = PROFILS_FLOTTE_INTEGREE[idx % len(PROFILS_FLOTTE_INTEGREE)]
            fleet_tasks.append(asyncio.create_task(_simulated_worker_loop(nid, profil)))
        return {"status": "ok", "nb_noeuds": len(created), "noeud_ids": created}

    @app.post("/api/flotte/arreter")
    async def arreter_flotte_integree() -> dict:
        stopped = await _stop_simulated_fleet()
        return {"status": "ok", "arretes": stopped}

    @app.post("/api/pivot/analyser")
    async def analyser_modele_pivot(p: PivotAnalyzeRequest) -> dict:
        return solve_dijkstra_layer_grouping(
            profile=p.profile,
            grid_m=p.grid_m,
            grid_n=p.grid_n,
            batch_size=p.batch_size,
            ram_budget_mo=p.ram_budget_mo,
            topk_ratio=p.topk_ratio,
            cp_override=p.cp,
            cc_override=p.cc,
            cf_override=p.cf,
        )

    @app.get("/api/runs")
    async def lister_runs() -> dict:
        return {"runs": coord.lister_runs_archives()}

    @app.get("/api/runs/{run_id}/metrics.csv", response_class=FileResponse)
    async def telecharger_run_csv(run_id: str) -> FileResponse:
        if not _SAFE_RUN_ID_RE.match(run_id):
            raise HTTPException(status_code=400, detail="Identifiant de run invalide")
        root = coord.runs_root or RUNS_ROOT
        csv_path = os.path.join(root, run_id, "metrics.csv")
        if not os.path.isfile(csv_path):
            raise HTTPException(status_code=404, detail="Fichier metrics.csv introuvable")
        return FileResponse(csv_path, media_type="text/csv", filename=f"{run_id}_metrics.csv")

    @app.post("/api/jobs/estimer")
    async def estimer_job(p: JobCreateRequest) -> dict:
        async with coord.lock:
            return coord.estimer(p)

    @app.post("/api/jobs/creer")
    async def creer_job(p: JobCreateRequest) -> dict[str, str]:
        async with coord.lock:
            job = coord.creer_job(p)
            return {"status": "ok", "job_id": job.id, "run_id": job.run_id}

    @app.post("/api/jobs/{job_id}/arreter")
    async def arreter_job(job_id: str) -> dict[str, str]:
        async with coord.lock:
            job = coord.jobs.get(job_id)
            if job is None:
                raise HTTPException(status_code=404, detail="Job non trouvé")
            coord.arreter(job)
        return {"status": "ok"}

    @app.get("/api/jobs/{job_id}/metrics.csv", response_class=FileResponse)
    async def exporter_metrics_csv(job_id: str) -> FileResponse:
        async with coord.lock:
            job = coord.jobs.get(job_id)
            if job is None:
                raise HTTPException(status_code=404, detail="Job non trouvé")
            csv_path = job.logger.csv_path
            filename = f"{job.run_id}_metrics.csv"
        if not os.path.exists(csv_path):
            raise HTTPException(status_code=404, detail="Fichier CSV introuvable")
        return FileResponse(csv_path, media_type="text/csv", filename=filename)

    # ---------------- Pages Web & Statiques ----------------
    @app.get("/", response_class=FileResponse)
    async def index_page() -> FileResponse:
        return FileResponse(os.path.join(WEB_DIR, "index.html"))

    @app.get("/volontaire", response_class=FileResponse)
    async def volontaire_page() -> FileResponse:
        return FileResponse(os.path.join(WEB_DIR, "volontaire.html"))

    @app.get("/doc/etat-de-l-art.pdf", response_class=FileResponse)
    async def doc_etat_de_l_art() -> FileResponse:
        path = os.path.join(WORKSPACE_ROOT, "Etat_de_l_Art", "etat_de_l_art.pdf")
        return FileResponse(path, media_type="application/pdf", filename="Etat_de_l_Art_Cherif_Anas.pdf")

    app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")
    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn

    print("Démarrage du serveur DistCNN Studio v2.5 sur http://0.0.0.0:8000 ...")
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
