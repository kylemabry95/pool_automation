from __future__ import annotations

from fastapi import APIRouter, Request
from pydantic import BaseModel

from auth.dependencies import require_pool_operate, require_pool_view


router = APIRouter(prefix="/v1/pools/{pool_id}/components", tags=["components"])
_components_by_pool: dict[str, list[dict]] = {}
_gpio_mappings: dict[str, list[dict]] = {}  # pool_id -> list of GPIO mappings


class CreateComponentRequest(BaseModel):
    adapterType: str
    category: str
    displayName: str
    capabilityProfile: dict


class GPIOMappingRequest(BaseModel):
    """Request to save GPIO mapping for chlorine hardware."""
    componentId: str
    gpioPin: int
    role: str  # 'sensor' or 'actuator'
    adapterType: str


@router.post("")
def create_component(pool_id: str, payload: CreateComponentRequest, request: Request) -> dict:
    require_pool_operate(request, pool_id)
    item = {
        "componentId": f"cmp-{len(_components_by_pool.get(pool_id, [])) + 1}",
        "category": payload.category,
        "displayName": payload.displayName,
        "operationalState": "enabled",
        "capabilityProfile": payload.capabilityProfile,
    }
    _components_by_pool.setdefault(pool_id, []).append(item)
    return item


@router.get("")
def list_components(pool_id: str, request: Request) -> dict:
    require_pool_view(request, pool_id)
    return {"items": _components_by_pool.get(pool_id, [])}


# GPIO Mapping Endpoints (T039)

@router.post("/{component_id}/gpio-mapping")
def save_gpio_mapping(
    pool_id: str,
    component_id: str,
    payload: GPIOMappingRequest,
    request: Request,
) -> dict:
    """Save or update GPIO pin mapping for a chlorine component."""
    require_pool_operate(request, pool_id)
    
    # Validate GPIO pin range
    if not (0 <= payload.gpioPin <= 27):
        raise ValueError(f"Invalid GPIO pin: {payload.gpioPin}; must be 0-27")
    
    # Initialize pool GPIO mappings if needed
    if pool_id not in _gpio_mappings:
        _gpio_mappings[pool_id] = []
    
    # Check for conflicts
    for existing in _gpio_mappings[pool_id]:
        if existing["gpioPin"] == payload.gpioPin:
            raise ValueError(f"GPIO pin {payload.gpioPin} already assigned in pool {pool_id}")
    
    # Save or update mapping
    mapping = {
        "componentId": payload.componentId,
        "gpioPin": payload.gpioPin,
        "role": payload.role,
        "adapterType": payload.adapterType,
        "enabled": True,
    }
    
    # Update if exists, otherwise add
    existing_idx = next(
        (i for i, m in enumerate(_gpio_mappings[pool_id]) if m["componentId"] == component_id),
        -1,
    )
    if existing_idx >= 0:
        _gpio_mappings[pool_id][existing_idx] = mapping
    else:
        _gpio_mappings[pool_id].append(mapping)
    
    return mapping


@router.get("/{component_id}/gpio-mapping")
def get_gpio_mapping(pool_id: str, component_id: str, request: Request) -> dict:
    """Retrieve GPIO pin mapping for a component."""
    require_pool_view(request, pool_id)
    
    if pool_id not in _gpio_mappings:
        return {"error": "no mappings found"}
    
    for mapping in _gpio_mappings[pool_id]:
        if mapping["componentId"] == component_id:
            return mapping
    
    return {"error": f"mapping not found for component {component_id}"}


@router.get("/gpio-mappings")
def list_gpio_mappings(pool_id: str, request: Request) -> dict:
    """List all GPIO mappings for a pool."""
    require_pool_view(request, pool_id)
    return {"items": _gpio_mappings.get(pool_id, [])}
