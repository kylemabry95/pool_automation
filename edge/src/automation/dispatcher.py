from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from adapters.base import AdapterCommandResult
from adapters.registry import AdapterRegistry
from safety.policy import SafetyPolicyEvaluator


@dataclass
class DispatchResult:
    status: str
    reason: str | None = None


class CommandDispatcher:
    def __init__(self, registry: AdapterRegistry, safety_policy: SafetyPolicyEvaluator) -> None:
        self.registry = registry
        self.safety_policy = safety_policy

    def dispatch(
        self,
        adapter_type: str,
        command_type: str,
        parameters: dict | None = None,
        sensor_timestamp: datetime | None = None,
        emergency_stop: bool = False,
    ) -> DispatchResult:
        decision = self.safety_policy.evaluate(
            command_type=command_type,
            sensor_timestamp=sensor_timestamp,
            emergency_stop=emergency_stop,
        )
        if not decision.approved:
            return DispatchResult(status="blocked", reason=decision.reason)

        adapter = self.registry.get(adapter_type)
        outcome: AdapterCommandResult = adapter.execute(command_type, parameters)
        if outcome.success:
            return DispatchResult(status="applied")
        return DispatchResult(status="failed", reason=outcome.reason)
