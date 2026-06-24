from __future__ import annotations

from fastapi import FastAPI

from api.routes_local_control import router as local_control_router


def create_app() -> FastAPI:
    app = FastAPI(title="Pool Automation Edge API", version="0.1.0")
    app.include_router(local_control_router)
    return app


app = create_app()
