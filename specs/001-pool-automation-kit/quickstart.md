# Quickstart Validation Guide: Pool Automation Software Kit

## Prerequisites
- Python 3.11
- Docker (for local cloud service stack)
- Raspberry Pi test target or edge simulator mode
- Access to generated contract: [contracts/hosted-api.yaml](./contracts/hosted-api.yaml)
- Data model reference: [data-model.md](./data-model.md)

## Scenario 1: Single-Pool Safe Local Automation (P1)
1. Start edge service in simulator mode with one pool profile and three components (pump, heater, temperature sensor).
2. Create one schedule-based rule that starts pump and conditionally enables heater based on temperature threshold.
3. Simulate normal sensor data flow and confirm rule execution.
4. Inject stale sensor value condition and confirm heater command is blocked.
5. Simulate internet outage and confirm local schedule execution continues.

Expected outcomes:
- Local automation continues without cloud dependency.
- Unsafe actuator commands are blocked with an alert.
- Telemetry events are buffered for replay.

## Scenario 2: Component Lifecycle Management (P2)
1. Register a new component via hosted API using adapter type and capability profile.
2. Verify component appears in pool component listing.
3. Disable component and attempt to execute a rule targeting it.
4. Re-enable and update capability profile.

Expected outcomes:
- Disabled components cannot be targeted by rule execution.
- Validation errors are explicit and operator-visible.
- Capability updates influence available rule actions.

## Scenario 3: Multi-Pool Hosted Dashboard + RBAC (P3)
1. Create two pools under one tenant and assign one operator scoped to Pool A only.
2. Request fleet overview and per-pool status as owner and scoped operator.
3. Submit hosted command to Pool A as scoped operator.
4. Attempt hosted command to Pool B as scoped operator.

Expected outcomes:
- Scoped operator can view/control only authorized pool(s).
- Unauthorized operations are denied and audited.
- Authorized operations are logged in activity history within target latency.

## Scenario 4: Hosted Command Handling During Edge Offline
1. Mark edge controller offline for Pool A.
2. Attempt a hosted state-changing command for Pool A.
3. Request read-only status for Pool A.

Expected outcomes:
- State-changing command is rejected and logged.
- Read-only status remains available.
- Audit record captures rejection reason.

## Scenario 5: Reconnect Reconciliation + De-duplication
1. While offline, generate telemetry backlog on edge.
2. Restore connectivity and trigger sync replay.
3. Verify cloud ingest and de-duplication behavior.

Expected outcomes:
- Replay preserves event integrity without duplicate critical events.
- Sync status events indicate completion and backlog drain.
- Audit/telemetry retention policy supports 365-day query horizon.

## Validation Commands (example)
- Contract validation: run OpenAPI lint/validation against [contracts/hosted-api.yaml](./contracts/hosted-api.yaml).
- Unit tests: execute safety and rule-engine unit suites.
- Integration tests: execute offline/online, conflict policy, and RBAC scope suites.

Pass criteria for planning handoff:
- All scenarios execute with expected outcomes.
- No constitutional gate regressions (safety, modularity, edge reliability, multi-pool auth, telemetry quality).

## Implementation Validation Outcomes (2026-06-24)
- Scenario 1: Basic local schedule + stale sensor blocking covered by edge unit/integration tests.
- Scenario 2: Component lifecycle and capability validation covered by edge integration tests.
- Scenario 3: Hosted RBAC visibility and command scope covered by cloud integration tests.
- Scenario 4: Offline hosted command rejection scaffolded and validated in cloud integration tests.
- Scenario 5: Replay de-duplication covered by edge integration tests.
