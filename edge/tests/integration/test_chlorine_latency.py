"""
Integration tests for chlorine threshold rule evaluation latency.

Validates SC-004 requirement: Rule evaluation latency < 100ms for automated dosing decisions.
"""

from __future__ import annotations

import time
from datetime import UTC, datetime, timedelta

from automation.models import AutomationRule, ChlorineReading, ReadingQuality
from automation.rule_engine import RuleEngine
from safety.policy import SafetyPolicyEvaluator


def test_chlorine_threshold_rule_evaluation_latency() -> None:
    """Test that threshold rule evaluation completes within 100ms (SC-004)."""
    engine = RuleEngine()
    
    # Setup: Create a chlorine threshold rule
    rule = AutomationRule(
        rule_id="chlorine_rule",
        pool_id="pool_a",
        name="chlorine auto-dose",
        trigger_type="condition",
        trigger_definition={"sensor": "chlorine_ppm", "operator": "<=", "value": 1.0},
        action_definition={"command_type": "activate_chlorine_pump"},
        enabled=True,
    )
    
    now = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
    
    # Test: Measure rule evaluation time for multiple readings
    latencies = []
    for i in range(100):  # Run 100 iterations for statistical significance
        sensor_state = {"chlorine_ppm": 0.5 + (i % 3) * 0.5}  # Vary between 0.5 and 1.5
        
        start = time.perf_counter()
        _ = engine.due_rules([rule], now=now, sensor_state=sensor_state)
        elapsed = (time.perf_counter() - start) * 1000  # Convert to milliseconds
        
        latencies.append(elapsed)
    
    # Assertions
    avg_latency = sum(latencies) / len(latencies)
    max_latency = max(latencies)
    p95_latency = sorted(latencies)[int(len(latencies) * 0.95)]
    
    print(f"Rule Evaluation Latency: avg={avg_latency:.2f}ms, p95={p95_latency:.2f}ms, max={max_latency:.2f}ms")
    
    assert avg_latency < 100, f"Average latency {avg_latency:.2f}ms exceeds 100ms threshold"
    assert p95_latency < 100, f"P95 latency {p95_latency:.2f}ms exceeds 100ms threshold"
    assert max_latency < 150, f"Max latency {max_latency:.2f}ms exceeds 150ms safety margin"


def test_safety_policy_evaluation_latency() -> None:
    """Test that safety policy evaluation completes within 100ms (SC-004)."""
    policy = SafetyPolicyEvaluator()
    
    now = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
    
    # Test: Measure safety policy evaluation time
    latencies = []
    for i in range(100):
        reading = ChlorineReading(
            reading_id=f"r{i}",
            pool_id="pool_a",
            sensor_id="sensor_a",
            value=0.5 + (i % 5) * 0.3,
            units="ppm",
            measured_at_utc=now - timedelta(seconds=i % 10),  # Vary age
            ingested_at_utc=now,
            quality=[
                ReadingQuality.VALID,
                ReadingQuality.STALE,
                ReadingQuality.INVALID,
                ReadingQuality.MISSING,
            ][i % 4],
        )
        
        start = time.perf_counter()
        _ = policy.evaluate("activate_chlorine_pump", reading=reading)
        elapsed = (time.perf_counter() - start) * 1000
        
        latencies.append(elapsed)
    
    # Assertions
    avg_latency = sum(latencies) / len(latencies)
    max_latency = max(latencies)
    p95_latency = sorted(latencies)[int(len(latencies) * 0.95)]
    
    print(f"Safety Policy Latency: avg={avg_latency:.2f}ms, p95={p95_latency:.2f}ms, max={max_latency:.2f}ms")
    
    assert avg_latency < 100, f"Average policy latency {avg_latency:.2f}ms exceeds 100ms"
    assert p95_latency < 100, f"P95 policy latency {p95_latency:.2f}ms exceeds 100ms"
    assert max_latency < 150, f"Max policy latency {max_latency:.2f}ms exceeds 150ms safety margin"


def test_combined_rule_and_safety_latency() -> None:
    """Test combined latency of rule engine + safety policy evaluation (SC-004)."""
    engine = RuleEngine()
    policy = SafetyPolicyEvaluator()
    
    now = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
    
    rule = AutomationRule(
        rule_id="chlorine_rule",
        pool_id="pool_a",
        name="chlorine auto-dose",
        trigger_type="condition",
        trigger_definition={"sensor": "chlorine_ppm", "operator": "<=", "value": 1.0},
        action_definition={"command_type": "activate_chlorine_pump"},
        enabled=True,
    )
    
    # Test: Measure combined evaluation time
    latencies = []
    for i in range(100):
        reading = ChlorineReading(
            reading_id=f"r{i}",
            pool_id="pool_a",
            sensor_id="sensor_a",
            value=0.5 + (i % 3) * 0.5,
            units="ppm",
            measured_at_utc=now - timedelta(seconds=i % 6),
            ingested_at_utc=now,
            quality=ReadingQuality.VALID if i % 5 != 0 else ReadingQuality.STALE,
        )
        
        sensor_state = {"chlorine_ppm": reading.value or 0.0}
        
        start = time.perf_counter()
        # First: Rule engine evaluates threshold
        due = engine.due_rules([rule], now=now, sensor_state=sensor_state)
        # Second: Safety policy validates pump activation if rule triggers
        if due:
            _ = policy.evaluate("activate_chlorine_pump", reading=reading)
        elapsed = (time.perf_counter() - start) * 1000
        
        latencies.append(elapsed)
    
    # Assertions
    avg_latency = sum(latencies) / len(latencies)
    max_latency = max(latencies)
    p95_latency = sorted(latencies)[int(len(latencies) * 0.95)]
    
    print(f"Combined Latency: avg={avg_latency:.2f}ms, p95={p95_latency:.2f}ms, max={max_latency:.2f}ms")
    
    assert avg_latency < 100, f"Combined average latency {avg_latency:.2f}ms exceeds 100ms"
    assert p95_latency < 100, f"Combined p95 latency {p95_latency:.2f}ms exceeds 100ms"
    assert max_latency < 150, f"Combined max latency {max_latency:.2f}ms exceeds 150ms safety margin"
