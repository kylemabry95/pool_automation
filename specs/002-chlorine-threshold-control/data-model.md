# Data Model: Chlorine Threshold Control

## 1. Pool
- Fields:
  - pool_id (UUID, primary key)
  - name (string, required)
  - chlorine_threshold (decimal, nullable)
  - chlorine_units (string, required, default: ppm)
  - created_at_utc (timestamp, required)
  - updated_at_utc (timestamp, required)
- Relationships:
  - Pool 1..1 ChlorineSensorConfiguration
  - Pool 1..1 ChlorinePumpConfiguration
  - Pool 1..* ChlorineReading
  - Pool 1..* Alert

## 2. ChlorineSensorConfiguration
- Fields:
  - sensor_id (UUID, primary key)
  - pool_id (UUID, foreign key, required)
  - adapter_type (string, required)
  - gpio_pin (string or integer, required)
  - enabled (boolean, required)
  - last_reading_value (decimal, nullable)
  - last_reading_at_utc (timestamp, nullable)
  - stale_timeout_seconds (integer, default: 300)
  - status (enum: active, disconnected, invalid, stale, unknown)
- Validation rules:
  - gpio_pin must be unique within the Raspberry Pi GPIO mapping set.
  - sensor readings must be recorded with UTC timestamps.
  - A reading is marked stale if (now_utc - last_reading_at_utc) > stale_timeout_seconds. Default: 300 seconds (5 minutes).
  - stale or missing readings must be marked unsafe for dosing decisions.

## 3. ChlorinePumpConfiguration
- Fields:
  - pump_id (UUID, primary key)
  - pool_id (UUID, foreign key, required)
  - adapter_type (string, required)
  - gpio_pin (string or integer, required)
  - enabled (boolean, required)
  - state (enum: off, on, faulted, unknown)
  - last_command_at_utc (timestamp, nullable)
  - fault_timeout_seconds (integer, default: 30)
- State transitions:
  - **off ↔ on**: Valid under threshold rule and safety policy
  - **{off,on} → faulted**: Triggered when GPIO command unacknowledged for fault_timeout_seconds (default: 30s)
  - **{any} → unknown**: Triggered on loss of communication with GPIO subsystem
  - **faulted → off**: Requires explicit operator intervention or reset command
- Validation rules:
  - gpio_pin must be unique within the Raspberry Pi GPIO mapping set.
  - pump control must respect the chlorine threshold and safety state.
  - pump transitions to faulted state if last_command_at_utc is older than fault_timeout_seconds and state == on.

## 4. GPIOMapping
- Fields:
  - mapping_id (UUID, primary key)
  - pool_id (UUID, foreign key, required)
  - component_type (enum: chlorine_sensor, chlorine_pump)
  - gpio_pin (string or integer, required)
  - role (enum: input, output)
  - enabled (boolean, required)
- Validation rules:
  - the same GPIO pin cannot be assigned to more than one active mapping.
  - input mappings must correspond to sensor components.
  - output mappings must correspond to actuator components.

## 5. ChlorineReading
- Fields:
  - reading_id (UUID, primary key)
  - pool_id (UUID, foreign key, required)
  - sensor_id (UUID, foreign key, required)
  - value (decimal, required)
  - units (string, required)
  - measured_at_utc (timestamp, required)
  - ingested_at_utc (timestamp, required)
  - quality (enum: valid, invalid, stale, missing)
- Retention and Indexing:
  - Latest reading MUST be indexed and queryable for fast UI access (used by pool status endpoint)
  - Readings SHOULD be retained for historical telemetry and audit purposes
  - A materialized view or in-memory cache MAY store latest reading per sensor for O(1) UI lookups
- Validation rules:
  - readings must retain the latest known value for UI display, including measured_at_utc for age calculation
  - invalid or stale readings must not trigger dosing (quality check is mandatory in rule engine)
  - reading quality must be re-evaluated on access using (now_utc - measured_at_utc) > stale_timeout_seconds rule
  - units must match pool.chlorine_units (enforce on insert)

## 6. ChlorineControlRule
- Fields:
  - rule_id (UUID, primary key)
  - pool_id (UUID, foreign key, required)
  - threshold_value (decimal, required)
  - comparison (enum: below_threshold, below_or_equal_threshold)
  - enabled (boolean, required)
  - automatic_dosing_enabled (boolean, required)
  - manual_override_active (boolean, default: false)
- Semantics:
  - **automatic_dosing_enabled**: Controls whether threshold rule automatically activates the pump when sensor < threshold.
  - **manual_override_active**: When true, allows operator to activate pump independent of threshold; safety policy (stale/invalid reads) still applies.
  - Both flags can be independently toggled. Pump remains OFF only if both automatic_dosing_enabled=false AND manual_override_active=false (plus safety constraints).
- State transitions:
  - automatic_dosing: enabled -> disabled (or vice versa via API)
  - manual_override: inactive -> active -> inactive (or gated by operator action)
- Validation rules:
  - the rule must reference a configured chlorine sensor.
  - the rule must reference a configured chlorine pump.
  - threshold values must be stored using the pool's configured chlorine units (match pool.chlorine_units).
  - pump activation is blocked if sensor quality is stale, invalid, or missing (overrides both automatic_dosing_enabled and manual_override_active).

## 7. Alert
- Fields:
  - alert_id (UUID, primary key)
  - pool_id (UUID, required)
  - category (enum: sensor, dosing, connectivity, configuration)
  - severity (enum: info, warning, critical)
  - message (string, required)
  - created_at_utc (timestamp, required)
  - resolved_at_utc (timestamp, nullable)
- Validation rules:
  - disconnected, stale, invalid, and out-of-range chlorine readings should generate alerts.

## 8. TelemetryEvent
- Fields:
  - event_id (UUID, primary key)
  - pool_id (UUID, required)
  - event_type (enum: chlorine_reading, threshold_eval, pump_command, alert, sync_status)
  - payload (JSON object, required)
  - event_time_utc (timestamp, required)
  - ingest_time_utc (timestamp, required)
- Validation rules:
  - telemetry must preserve the latest chlorine state for UI and reconciliation.
