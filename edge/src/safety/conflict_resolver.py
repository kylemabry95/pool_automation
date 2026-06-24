from __future__ import annotations


def resolve_command_conflict(local_intent: str, hosted_intent: str, emergency_stop: bool = False) -> str:
    if emergency_stop:
        return "emergency_stop"
    if local_intent == "safety_block":
        return "local_safety"
    if hosted_intent:
        return "hosted"
    return "local"
