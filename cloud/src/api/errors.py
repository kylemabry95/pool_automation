from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from auth.middleware import AuthorizationError


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AuthorizationError)
    async def _handle_auth_error(_, exc: AuthorizationError):
        return JSONResponse(status_code=403, content={"detail": exc.message})

    @app.exception_handler(ValueError)
    async def _handle_value_error(_, exc: ValueError):
        return JSONResponse(status_code=400, content={"detail": str(exc)})
