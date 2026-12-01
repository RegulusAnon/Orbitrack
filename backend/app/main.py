"""FastAPI application factory.

Run locally with::

    uvicorn app.main:app --reload

The built web UI (``frontend/dist``) is served from ``STATIC_DIR`` when set,
so a single process/container serves both the API and the UI.
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles

from . import __version__
from .api import router
from .config import Settings, get_settings
from .sources.celestrak import CelestrakClient
from .store import Store
from .updater import Updater


def create_app(
    settings: Settings | None = None, client: CelestrakClient | None = None, start_updater: bool = True
) -> FastAPI:
    """Build the application. Tests inject settings and a fake CelesTrak client."""
    settings = settings or get_settings()
    logging.basicConfig(
        level=settings.log_level.upper(),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        store = Store(settings.db_path)
        updater = Updater(settings, store, client)
        updater.bootstrap()
        app.state.settings = settings
        app.state.store = store
        app.state.updater = updater
        if start_updater:
            updater.start()
        try:
            yield
        finally:
            await updater.stop()
            store.close()

    app = FastAPI(
        title="Orbitrack API",
        version=__version__,
        description=(
            "Real-time satellite tracking: element sets (OMM/TLE) from CelesTrak, "
            "SGP4/SDP4 propagation, ground tracks and pass predictions."
        ),
        license_info={"name": "MIT", "url": "https://opensource.org/licenses/MIT"},
        lifespan=lifespan,
    )
    app.add_middleware(GZipMiddleware, minimum_size=1024)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(router)

    static_dir = settings.static_dir
    if static_dir and Path(static_dir).is_dir():
        app.mount("/", StaticFiles(directory=static_dir, html=True), name="ui")
    return app


app = create_app()
