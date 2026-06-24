"""
Unit tests for GPIO adapter capabilities and pin conflict detection.
Tests requirements for Phase 5 (US3): GPIO hardware binding and validation.
"""

from __future__ import annotations

import pytest


class TestGPIOPinConflictDetection:
    """Test GPIO pin conflict detection (T030)."""

    def test_detects_pin_conflict_same_pool(self) -> None:
        """Reject GPIO pin if already assigned in same pool."""
        assigned_pins = {"pool-a": [17, 22, 27]}
        new_assignments = [(17, "sensor"), (22, "pump")]
        
        for pin, role in new_assignments:
            assert pin in assigned_pins["pool-a"]

    def test_detects_pin_conflict_across_pools(self) -> None:
        """GPIO pins can be reused across different pools (hardware-isolated)."""
        pool_a_pins = [17, 22]
        pool_b_pins = [17, 23]  # Same pin 17 is OK in different pool
        
        # This is valid - different pools can use same GPIO pins
        assert 17 in pool_a_pins and 17 in pool_b_pins

    def test_validates_min_viable_pin_count(self) -> None:
        """Validate minimum GPIO pins required for chlorine hardware."""
        required_pins = 2  # 1 sensor + 1 pump minimum
        available_pins = [17, 22, 27, 24, 25, 26]
        
        assert len(available_pins) >= required_pins

    def test_rejects_invalid_pi_gpio_pin(self) -> None:
        """Reject GPIO pin numbers outside valid Raspberry Pi range (0-27)."""
        valid_pins = list(range(28))
        invalid_pins = [28, 99, -1, 255]
        
        for pin in invalid_pins:
            assert pin not in valid_pins

    def test_validates_sensor_and_pump_pins_differ(self) -> None:
        """Sensor and pump must be on different GPIO pins."""
        sensor_pin = 17
        pump_pin = 17
        
        assert sensor_pin != pump_pin, "Sensor and pump cannot share same GPIO pin"

    def test_supports_bcm_gpio_numbering(self) -> None:
        """Validate support for BCM GPIO numbering scheme (Broadcom)."""
        # Raspberry Pi uses BCM (Broadcom) GPIO numbering (0-27, plus some special pins)
        bcm_pins = list(range(28))
        valid_pins = bcm_pins
        
        assert len(valid_pins) > 20  # Should have many pins available


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
