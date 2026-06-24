# Feature Specification: Chlorine Threshold Control

**Feature Branch**: `[002-chlorine-threshold-control]`

**Created**: 2026-06-24

**Status**: Draft

**Input**: User description: "Add a Chlorine sensor to the Raspberry Pi GPIO header, add this sensor's readings to the UI, and integrate the readings to the Chlorine pump so that a user can set a threshold Chlorine level at which the pump will turn on to add chlorine to the pool. The Chlorine pump will also be attached to the Raspberry Pi's GPIO header."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Monitor Chlorine Levels (Priority: P1)

A pool operator views the current chlorine level from the pool dashboard and confirms whether the pool is within the desired chemical range.

**Why this priority**: Seeing the current chlorine level is the core value of the feature and is required before automation can be trusted.

**Independent Test**: Can be fully tested by attaching a chlorine sensor to the Raspberry Pi GPIO header, publishing sensor readings, and confirming the chlorine value appears in the UI for an assigned pool.

**Acceptance Scenarios**:

1. **Given** a pool has an attached chlorine sensor, **When** the sensor reports a reading, **Then** the dashboard displays the current chlorine level for that pool.
2. **Given** a pool has no chlorine sensor configured, **When** the operator opens the pool detail view, **Then** the UI shows chlorine as unavailable rather than showing a misleading value.
3. **Given** the chlorine sensor reading changes, **When** the dashboard refreshes, **Then** the displayed value reflects the most recent available reading.

---

### User Story 2 - Automate Chlorine Pump Activation (Priority: P2)

A pool operator configures a chlorine threshold so the chlorine pump turns on automatically when chlorine levels fall below the selected value.

**Why this priority**: Automatic chlorine replenishment reduces manual intervention and keeps the pool within the desired chemical range.

**Independent Test**: Can be tested by setting a threshold, simulating low chlorine readings, and verifying the chlorine pump turns on through the Raspberry Pi GPIO header.

**Acceptance Scenarios**:

1. **Given** a chlorine threshold is configured, **When** the sensor reading drops below the threshold, **Then** the chlorine pump turns on.
2. **Given** the chlorine reading returns to or above the configured threshold, **When** the control rule is re-evaluated, **Then** the system stops calling for chlorine pump activation according to the configured operating policy.
3. **Given** the chlorine sensor reading is missing or stale, **When** the threshold rule is evaluated, **Then** the system does not turn on the pump and records a safe-state alert.

---

### User Story 3 - Manage GPIO-Connected Chlorine Hardware (Priority: P3)

A technician maps the chlorine sensor and chlorine pump to Raspberry Pi GPIO header pins so the system can read the sensor and drive the pump on the local controller.

**Why this priority**: GPIO wiring is the physical integration step that makes the sensor and pump usable on the Raspberry Pi.

**Independent Test**: Can be tested by assigning GPIO pin mappings to the chlorine sensor and pump, then confirming the controller reads sensor input and toggles the pump output without requiring cloud connectivity.

**Acceptance Scenarios**:

1. **Given** a chlorine sensor and chlorine pump are assigned GPIO pins, **When** the controller starts, **Then** it loads the mappings and exposes the hardware as pool components.
2. **Given** a GPIO pin mapping is invalid or unavailable, **When** the technician saves the configuration, **Then** the system rejects the mapping and explains the error.
3. **Given** the Raspberry Pi is operating offline, **When** the chlorine automation rule runs, **Then** the GPIO-connected pump still responds to the local threshold logic.

---

### Edge Cases

- If the chlorine sensor reports an out-of-range value, the system treats it as invalid and does not turn on the pump.
- If the chlorine sensor becomes disconnected from the GPIO header, the dashboard shows the chlorine reading as unavailable and the automation falls back to safe behavior.
- If the chlorine pump GPIO output fails to respond, the system records a fault and shows an operator-visible alert.
- If the chlorine threshold is changed while the pump is already running, the next control cycle uses the updated threshold.
- If the Raspberry Pi restarts, the chlorine sensor and pump GPIO mappings are restored from saved configuration.
- If cloud connectivity is unavailable, chlorine monitoring and pump control continue locally on the Raspberry Pi.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST allow a chlorine sensor to be configured as a Raspberry Pi GPIO-connected pool component.
- **FR-002**: System MUST allow a chlorine pump to be configured as a Raspberry Pi GPIO-connected pool component.
- **FR-003**: System MUST display the current chlorine sensor reading in the pool user interface for authorized users.
- **FR-004**: System MUST allow an operator to set a chlorine threshold level that controls when the chlorine pump turns on.
- **FR-005**: System MUST turn on the chlorine pump when the chlorine reading falls below the configured threshold and the configuration permits automatic dosing.
- **FR-006**: System MUST keep chlorine pump control local to the Raspberry Pi so threshold behavior continues during cloud outages.
- **FR-007**: System MUST treat stale, missing, or invalid chlorine sensor readings as unsafe and prevent automatic pump activation.
- **FR-008**: System MUST record and surface an alert when chlorine sensor readings are unavailable, stale, invalid, or out of range.
- **FR-009**: System MUST store chlorine sensor readings so the most recent known value is available to the UI and local control logic.
- **FR-010**: System MUST support saving and restoring GPIO pin mappings for the chlorine sensor and chlorine pump.
- **FR-011**: System MUST reject GPIO pin mappings that conflict with unavailable or already-assigned pins.
- **FR-012**: System MUST allow the chlorine pump to be manually overridden by an authorized operator while preserving the safety policy for invalid sensor states.

### Key Entities *(include if feature involves data)*

- **Pool**: A managed pool installation with ownership, location, timezone, and control policy.
- **Chlorine Sensor**: A GPIO-connected sensor that reports the current chlorine level for a pool.
- **Chlorine Pump**: A GPIO-connected actuator that adds chlorine to the pool when control logic determines it is needed.
- **GPIO Mapping**: The pin assignment that binds a physical Raspberry Pi header pin to a sensor or actuator.
- **Chlorine Threshold**: The configured minimum chlorine level that triggers pump activation.
- **Telemetry Event**: A timestamped record of sensor readings, threshold evaluations, pump actions, and faults.
- **Alert**: A user-visible notification that chlorine readings are unavailable, invalid, or require attention.
- **Operator Identity**: A user or service identity with permission to view chlorine levels and configure chlorine automation.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 95% of operators can find the current chlorine reading in the pool view within 10 seconds.
- **SC-002**: 100% of threshold-triggered chlorine pump activations occur when the chlorine reading is below the configured threshold.
- **SC-003**: 100% of stale, missing, or invalid chlorine readings result in safe-state behavior rather than automatic pump activation.
- **SC-004**: 95% of valid chlorine sensor updates appear in the UI within 5 seconds of being received by the controller.
- **SC-005**: 100% of chlorine sensor and pump GPIO configuration changes are saved and restored after a controller restart.

## Assumptions

- The chlorine sensor reports a usable chlorine-level value that can be interpreted by the Raspberry Pi controller.
- The chlorine pump is controlled through a GPIO output on the Raspberry Pi and is intended for local automation.
- The operator wants to view chlorine levels in the same pool UI used for other pool status information.
- The threshold is a simple minimum chlorine level for v1 and does not require a multi-step dosing schedule.
- Local chlorine control is preferred over cloud-managed activation when the Raspberry Pi is operating normally.
- Authorized users already have access to the pool dashboard and configuration tools.
