from __future__ import annotations

from fastapi import Request

from auth.middleware import require_pool_scope
from auth.models import OperatorIdentity, Role


def require_pool_view(request: Request, pool_id: str) -> OperatorIdentity:
    return require_pool_scope(request, pool_id=pool_id, minimum=Role.VIEWER)


def require_pool_operate(request: Request, pool_id: str) -> OperatorIdentity:
    return require_pool_scope(request, pool_id=pool_id, minimum=Role.OPERATOR)
