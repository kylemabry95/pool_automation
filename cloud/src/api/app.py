from __future__ import annotations

from fastapi import FastAPI

from api.errors import register_error_handlers
from api.routes_audit import router as audit_router
from api.routes_commands import router as commands_router
from api.routes_components import router as components_router
from api.routes_pools import router as pools_router
from api.routes_pool_profiles import router as pool_profile_router
from auth.middleware import inject_identity


def create_app() -> FastAPI:
    application = FastAPI(title="Pool Automation Cloud API", version="0.1.0")
    application.middleware("http")(inject_identity)
    register_error_handlers(application)
    application.include_router(pools_router)
    application.include_router(components_router)
    application.include_router(commands_router)
    application.include_router(audit_router)
    application.include_router(pool_profile_router)

    @application.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return application


app = create_app()
