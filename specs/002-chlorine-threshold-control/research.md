# Research: Chlorine Threshold Control

## Decision 1: GPIO-First Hardware Integration
- Decision: Model the chlorine sensor and chlorine pump as Raspberry Pi GPIO-connected components with saved pin mappings.
- Rationale: The feature explicitly requires both the sensor and pump to attach to the Pi header, and GPIO mappings make the hardware configuration portable and restorable.
- Alternatives considered:
  - USB or network-connected peripherals: rejected because the feature request is specifically GPIO-based.
  - Hard-coded pin assignments: rejected because the operator needs configurable, restorable mappings.

## Decision 2: Local Chlorine Threshold Evaluation
- Decision: Evaluate chlorine threshold logic locally on the Raspberry Pi using the most recent sensor reading and configured threshold.
- Rationale: This preserves operation during cloud outages and keeps dosing behavior close to the hardware.
- Alternatives considered:
  - Cloud-evaluated threshold logic: rejected because it would create outage dependency for actuator control.
  - Manual-only dosing reminders: rejected because the request calls for automatic pump activation.

## Decision 3: UI Exposure of Sensor Readings
- Decision: Surface the current chlorine reading in the pool detail view and pool status payload so the dashboard can render it without requiring a separate workflow.
- Rationale: The feature explicitly requires the chlorine reading to be visible in the UI and the existing dashboard already centers on pool detail and fleet views.
- Alternatives considered:
  - Separate chlorine-only page: rejected because it adds navigation overhead and duplicates pool context.
  - Dashboard-only summary without status payload support: rejected because the UI needs a queryable data source.

## Decision 4: Safe-State Handling for Bad Readings
- Decision: Treat stale, missing, invalid, or out-of-range chlorine readings as unsafe and suppress automatic pump activation.
- Rationale: Chlorine dosing is a chemical safety workflow, and unsafe reads must never trigger dosing.
- Alternatives considered:
  - Fail-open dosing when the sensor is unavailable: rejected due to safety risk.
  - Retry until a reading appears without an alert: rejected because operators need visibility into failures.

## Decision 5: GPIO Mapping Persistence
- Decision: Persist chlorine sensor and pump mappings alongside pool configuration so they survive controller restarts.
- Rationale: The feature requires saved/restored mappings and predictable recovery after a Raspberry Pi reboot.
- Alternatives considered:
  - Reconfigure pins on every boot: rejected because it increases recovery time and operator burden.
  - Store mappings only in memory: rejected because restarts would lose configuration.

## Decision 6: Data Path for Readings
- Decision: Use the existing edge-to-cloud telemetry path for chlorine sensor readings, with the latest reading exposed to the dashboard through the cloud API.
- Rationale: The current architecture already uses edge-local control plus cloud-visible pool status and telemetry, so this keeps the feature aligned with the platform.
- Alternatives considered:
  - Direct browser-to-edge polling only: rejected because the cloud dashboard also needs visibility.
  - Separate chlorine message bus: rejected as unnecessary for a first version.

## Decision 7: Control Policy for Manual Override
- Decision: Allow authorized manual override for the chlorine pump, but still block activation when the sensor state is invalid or stale.
- Rationale: Operators may need control flexibility, but the safety policy must remain authoritative for unsafe sensor conditions.
- Alternatives considered:
  - Full manual bypass of safety rules: rejected as unsafe.
  - No manual control at all: rejected because the platform already supports operator overrides.

## Decision 8: Validation Strategy
- Decision: Cover the feature with unit tests for threshold logic and GPIO mapping validation, integration tests for edge/cloud/UI data flow, and contract tests for pool status updates.
- Rationale: The feature spans hardware, UI, and cloud boundaries and needs layered test coverage.
- Alternatives considered:
  - UI-only validation: rejected because it misses edge safety behavior.
  - Hardware-only validation: rejected because it misses dashboard behavior and API contracts.
