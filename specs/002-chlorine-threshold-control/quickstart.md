# Quickstart: Chlorine Threshold Control

## Prerequisites
- Python 3.11
- Raspberry Pi OS on the target device or a local simulator that can emulate GPIO
- The existing pool automation repository
- Access to the dashboard and local controller

## Scenario 1: View Chlorine Level in the UI

**Objective**: Validate that a chlorine sensor reading is accessible and correctly displayed in the pool dashboard.

**Prerequisites**:
- A pool configured with a chlorine sensor on a GPIO input pin
- The edge controller is running and connected to the GPIO hardware
- The dashboard is accessible at the pool detail view

**Steps**:
1. Configure a pool with a chlorine sensor (e.g., GPIO pin 17 for sensor input).
2. Start the edge controller and report a chlorine reading (e.g., 1.5 ppm measured at a specific time).
3. Open the pool detail page in the dashboard.
4. Locate the chlorine level display in the pool status section.
5. Verify the displayed value matches the latest reading from the sensor.
6. Wait for the sensor to report a new reading and confirm the dashboard updates automatically (within 5 seconds per SC-004).
7. Disconnect the sensor and verify the dashboard shows "Unavailable" instead of a stale or fake value.

**Expected Outcomes**:
- The chlorine reading is visible to the operator with sensor status and reading quality indicators.
- A missing or disconnected sensor is shown as unavailable (not 0.0 ppm or other misleading value).
- The UI updates within 5 seconds of a new reading being reported (SC-004 validation).
- Reading quality (valid/invalid/stale/missing) is visible to help operators make decisions.

**Success Criteria**:
- ✅ Chlorine level visible in pool detail view
- ✅ Missing sensor displayed as unavailable
- ✅ UI latency < 5 seconds (SC-004)
- ✅ Reading quality/sensor status shown alongside value

## Scenario 2: Trigger the Chlorine Pump at Threshold

**Objective**: Validate that the chlorine pump activate automatically when chlorine levels fall below the configured threshold, and that the pump remains off when levels are safe.

**Prerequisites**:
- A pool with chlorine threshold configured (e.g., 1.0 ppm)
- A chlorine pump connected to a GPIO output pin (e.g., pin 22)
- The edge controller running with the threshold rule engine enabled
- Ability to simulate chlorine sensor readings

**Steps**:
1. Configure a chlorine threshold of 1.0 ppm for pool_a.
2. Verify automatic dosing is enabled in the pool configuration.
3. Report a chlorine reading of 0.8 ppm (below threshold).
4. Wait up to 100ms (SC-004 baseline) for the rule engine to evaluate.
5. Confirm the pump GPIO pin command is sent and the pump transitions to ON state.
6. Report a chlorine reading of 2.0 ppm (above threshold).
7. Verify the pump transitions back to OFF (no longer needed).
8. Simulate a stale reading (measured 6+ minutes ago with stale_timeout_seconds=300).
9. Verify the pump does NOT activate despite being below threshold (safety policy blocks it).

**Expected Outcomes**:
- Pump activates when reading < threshold AND reading is fresh/valid.
- Pump deactivates when reading >= threshold.
- Pump does not activate if reading is stale/invalid/missing (SC-003 safety requirement).
- All state changes are logged with telemetry events for cloud sync.

**Success Criteria**:
- ✅ Pump activates at threshold
- ✅ Pump deactivates above threshold
- ✅ Stale readings block activation (safety policy)
- ✅ Rule evaluation latency < 100ms (SC-004)
- ✅ Local operation without requiring cloud connectivity

## Scenario 3: Safe-State Behavior for Bad Readings

**Objective**: Validate that the system prioritizes safety by preventing pump activation when sensor readings are unreliable or stale.

**Prerequisites**:
- A pool with chlorine threshold configured
- Automatic dosing enabled
- The edge controller running
- Ability to simulate sensor failures and disconnections

**Steps**:
1. Configure chlorine threshold to 1.0 ppm.
2. Verify the system has a stale_timeout_seconds setting of 300 (default).
3. Simulate a chlorine reading of 0.5 ppm (below threshold, fresh).
4. Confirm the pump activates as expected.
5. Simulate a sensor disconnection or no new readings for 6 minutes (exceeding stale timeout).
6. Verify the reading is marked as STALE quality.
7. Confirm the pump remains OFF (safety policy blocks activation with stale data).
8. Check the dashboard and logs for a safety alert about stale readings.
9. Re-enable the sensor and report a fresh reading.
10. Verify the pump can activate again once fresh data is available.

**Expected Outcomes**:
- Stale readings prevent automatic pump activation.
- An alert is generated and visible to the operator (with timestamp and reason).
- Pump remains in a safe state (OFF) until fresh data is received.
- Manual override can be requested by the operator (see Scenario 4).

**Success Criteria**:
- ✅ Stale readings block activation
- ✅ Safety alert generated and visible
- ✅ Pump remains OFF during sensor faults
- ✅ Normal operation resumes when sensor recovers
- ✅ Alert lifecycle tracked (creation, resolution)

## Scenario 4: GPIO Mapping Recovery After Restart

**Objective**: Validate that GPIO pin mappings persist across edge controller restart, enabling recovery of chlorine hardware configuration.

**Prerequisites**:
- Chlorine sensor configured on GPIO pin 17
- Chlorine pump configured on GPIO pin 22
- GPIO mappings persisted in edge controller's configuration store
- Edge controller can be restarted safely

**Steps**:
1. Configure chlorine sensor on GPIO pin 17 and pump on GPIO pin 22.
2. Verify mappings are stored in edge/src/sync/queue.py persistence layer.
3. Report a chlorine reading from the sensor to verify hardware works.
4. Gracefully restart the edge controller.
5. After restart, verify GPIO mappings are restored from persistent store.
6. Confirm sensor can report new readings (GPIO still functional).
7. Verify threshold rule re-evaluates with fresh readings.
8. Check edge controller logs for successful mapping recovery (no conflicts logged).

**Expected Outcomes**:
- GPIO mappings persist in database/configuration file across restart
- Sensor and pump GPIO pins correctly restored
- Chlorine control workflow (monitoring + threshold) resumes without operator intervention
- No GPIO pin conflicts detected on recovery
- Telemetry queue survives restart and resumes sync

**Success Criteria**:
- ✅ GPIO mappings restored after restart
- ✅ Sensor reading functional post-restart
- ✅ Threshold rule active without reconfiguration
- ✅ No conflict detection errors in logs
- ✅ Offline telemetry queues preserved

## Scenario 5: Offline Operation

**Objective**: Validate that the chlorine workflow continues when cloud connectivity is unavailable.

**Prerequisites**:
- Edge controller configured with chlorine threshold automation
- GPIO sensor and pump mappings persisted locally
- Network connectivity can be disabled

**Steps**:
1. Disconnect the Raspberry Pi from the network.
2. Continue reporting chlorine readings locally.
3. Re-evaluate the threshold rule using local edge automation.
4. Confirm the pump still follows local dosing logic.
5. Reconnect the network and confirm queued telemetry syncs.

**Expected Outcomes**:
- Chlorine monitoring continues locally.
- Automatic dosing does not depend on cloud connectivity.
- Telemetry events queue while offline and replay later.

**Success Criteria**:
- ✅ Local threshold logic continues offline
- ✅ Pump follows the cached local rule
- ✅ Telemetry queues during disconnect
- ✅ Telemetry sync resumes after reconnect
