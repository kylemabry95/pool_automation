# Data Model: Pool Automation Software Kit

## 1. Pool
- Fields:
  - pool_id (UUID, primary key)
  - tenant_id (UUID, required)
  - name (string, required)
  - timezone (IANA tz string, required)
  - status (enum: active, maintenance, offline, decommissioned)
  - edge_controller_id (UUID, required)
  - created_at_utc (timestamp, required)
  - updated_at_utc (timestamp, required)
- Relationships:
  - Pool 1..* Component
  - Pool 1..* AutomationRule
  - Pool 1..* TelemetryEvent
  - Pool 1..* Alert
  - Pool 1..* AuditRecord

## 2. Component
- Fields:
  - component_id (UUID, primary key)
  - pool_id (UUID, foreign key, required)
  - adapter_type (string, required)
  - category (enum: heater, pump, valve, chlorinator, light, sensor, other)
  - display_name (string, required)
  - capability_profile (JSON object, required)
  - operational_state (enum: enabled, disabled, faulted, unknown)
  - last_seen_at_utc (timestamp, nullable)
- Validation rules:
  - capability_profile must expose only adapter-supported operations.
  - disabling a component must prevent rule execution against it.

## 3. ComponentAdapter
- Fields:
  - adapter_type (string, primary key)
  - protocol (enum: gpio, modbus, mqtt, http, vendor_sdk)
  - supported_categories (array of enums)
  - supported_capabilities (array of strings)
  - command_timeout_ms (integer, required)
  - retry_policy (JSON object: max_retries, backoff_ms)
- Validation rules:
  - adapter_type must be unique.
  - each supported capability maps to an explicit command contract.

## 4. AutomationRule
- Fields:
  - rule_id (UUID, primary key)
  - pool_id (UUID, foreign key, required)
  - name (string, required)
  - trigger_type (enum: schedule, condition)
  - trigger_definition (JSON object, required)
  - action_definition (JSON object, required)
  - safety_guardrails (JSON object, required)
  - enabled (boolean, required)
  - priority (integer, default 100)
- State transitions:
  - draft -> enabled -> suspended -> enabled
  - enabled -> disabled
- Validation rules:
  - action_definition must target existing enabled components.
  - safety_guardrails required for all actuator-impacting actions.

## 5. CommandEnvelope
- Fields:
  - command_id (UUID, primary key)
  - pool_id (UUID, required)
  - target_component_id (UUID, nullable)
  - source (enum: local_rule, local_operator, hosted_operator)
  - command_type (string, required)
  - requested_at_utc (timestamp, required)
  - safety_evaluation (enum: approved, blocked)
  - blocked_reason (string, nullable)
  - execution_status (enum: pending, applied, rejected, failed)
- Validation rules:
  - hosted_operator commands rejected when edge offline unless read-only.
  - emergency_stop commands always evaluate before other commands.

## 6. TelemetryEvent
- Fields:
  - event_id (UUID, primary key)
  - tenant_id (UUID, required)
  - pool_id (UUID, required)
  - event_type (enum: sensor_update, command_applied, command_rejected, component_fault, sync_status)
  - payload (JSON object, required)
  - event_time_utc (timestamp, required)
  - ingest_time_utc (timestamp, required)
  - dedupe_key (string, required)
- Validation rules:
  - dedupe_key must be unique per pool within retention window.
  - event_time_utc and ingest_time_utc must be UTC.

## 7. Alert
- Fields:
  - alert_id (UUID, primary key)
  - pool_id (UUID, required)
  - severity (enum: info, warning, critical)
  - category (enum: safety, connectivity, component, conflict)
  - message (string, required)
  - status (enum: open, acknowledged, resolved)
  - created_at_utc (timestamp, required)
  - resolved_at_utc (timestamp, nullable)

## 8. OperatorIdentity
- Fields:
  - operator_id (UUID, primary key)
  - tenant_id (UUID, required)
  - principal_type (enum: user, service)
  - display_name (string, required)
  - role_bindings (array of objects: role, scope_type, scope_id)
  - auth_status (enum: active, suspended)
- Validation rules:
  - roles limited to owner/operator/viewer for v1.
  - each binding scope_type is pool or pool_group.

## 9. AuditRecord
- Fields:
  - audit_id (UUID, primary key)
  - tenant_id (UUID, required)
  - pool_id (UUID, required)
  - actor_id (UUID, required)
  - action (string, required)
  - target_type (string, required)
  - target_id (string, required)
  - outcome (enum: success, blocked, failure)
  - reason (string, nullable)
  - occurred_at_utc (timestamp, required)
- Validation rules:
  - records are immutable after write.
  - retention >= 365 days.
