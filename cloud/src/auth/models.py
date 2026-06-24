from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class Role(str, Enum):
    OWNER = "owner"
    OPERATOR = "operator"
    VIEWER = "viewer"


class ScopeType(str, Enum):
    POOL = "pool"
    POOL_GROUP = "pool_group"


@dataclass(frozen=True)
class RoleBinding:
    role: Role
    scope_type: ScopeType
    scope_id: str


@dataclass
class OperatorIdentity:
    operator_id: str
    tenant_id: str
    display_name: str
    role_bindings: list[RoleBinding] = field(default_factory=list)

    def has_pool_access(self, pool_id: str, minimum: Role = Role.VIEWER) -> bool:
        rank = {Role.VIEWER: 1, Role.OPERATOR: 2, Role.OWNER: 3}
        for binding in self.role_bindings:
            if binding.scope_type == ScopeType.POOL and binding.scope_id == pool_id:
                if rank[binding.role] >= rank[minimum]:
                    return True
        return False
