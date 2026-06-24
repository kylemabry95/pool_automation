from __future__ import annotations

from dataclasses import dataclass

from fastapi import Request

from auth.models import OperatorIdentity, Role, RoleBinding, ScopeType


@dataclass
class AuthorizationError(Exception):
    message: str


def _identity_from_headers(request: Request) -> OperatorIdentity:
    tenant_id = request.headers.get("x-tenant-id", "tenant-dev")
    operator_id = request.headers.get("x-operator-id", "operator-dev")
    display_name = request.headers.get("x-operator-name", "Local Operator")
    pool_scope = request.headers.get("x-pool-scope")
    role = request.headers.get("x-role", "owner")
    bindings = []
    if pool_scope:
        bindings.append(RoleBinding(role=Role(role), scope_type=ScopeType.POOL, scope_id=pool_scope))
    return OperatorIdentity(
        operator_id=operator_id,
        tenant_id=tenant_id,
        display_name=display_name,
        role_bindings=bindings,
    )


async def inject_identity(request: Request, call_next):
    request.state.identity = _identity_from_headers(request)
    response = await call_next(request)
    return response


def require_pool_scope(request: Request, pool_id: str, minimum: Role = Role.VIEWER) -> OperatorIdentity:
    identity: OperatorIdentity = request.state.identity
    if identity.has_pool_access(pool_id, minimum=minimum):
        return identity
    raise AuthorizationError(f"No access to pool {pool_id}")
