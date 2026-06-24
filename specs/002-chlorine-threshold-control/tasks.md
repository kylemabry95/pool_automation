# Tasks: Chlorine Threshold Control

**Input**: Design documents from `/specs/002-chlorine-threshold-control/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: Included because this feature spans safety-critical control, GPIO hardware integration, dashboard visibility, and offline/local operation. Performance tests added for SC-001 and SC-004.

**Updates**: Data-model.md now specifies stale_timeout_seconds (default 300s), pump state transitions, and manual_override_active flag semantics.

**Organization**: Tasks are grouped by user story for independent implementation and validation. Task IDs reflect phase + sequence.

## Format: `[ID] [P?] [Story] Description`

- `[P]`: Parallelizable (different files, no inter-task dependency within phase)
- `[Story]`: Present only for user-story tasks (`[US1]`, `[US2]`, `[US3]`)
- **NEW**: Task counts updated from 37 to 44 tasks (added 7: 4 for manual override/perf, 1 for offline test, 2 for Phase 6 automation)

## Phase 1: Setup (Shared Infrastructure)

- [x] T001 Create chlorine feature folder structure in specs/002-chlorine-threshold-control/contracts/ and specs/002-chlorine-threshold-control/checklists/
- [x] T002 Update feature metadata pointers in .specify/feature.json and .github/copilot-instructions.md
- [x] T003 [P] Add chlorine feature spec and planning artifacts in specs/002-chlorine-threshold-control/spec.md, plan.md, research.md, data-model.md, quickstart.md, and contracts/chlorine-api.yaml

## Phase 2: Foundational (Blocking Prerequisites)

- [x] T004 Define chlorine sensor, pump, mapping, reading, and threshold schemas in specs/002-chlorine-threshold-control/data-model.md
- [x] T005 Define chlorine status and threshold API contract in specs/002-chlorine-threshold-control/contracts/chlorine-api.yaml
- [x] T006 Capture chlorine sensor, threshold, and GPIO recovery validation scenarios in specs/002-chlorine-threshold-control/quickstart.md
- [x] T007 Document GPIO-first control, local threshold evaluation, safe-state handling, and mapping persistence decisions in specs/002-chlorine-threshold-control/research.md

**Checkpoint**: Foundational documentation complete; user story phases can begin.

## Phase 3: User Story 1 - Monitor Chlorine Levels (Priority: P1)

**Goal**: Display the current chlorine level in the pool UI for authorized users.

**Independent Test Criteria**: Attach a chlorine sensor to the Raspberry Pi GPIO header, publish readings, and confirm the chlorine value appears in the pool detail view.

### Tests (US1)

- [x] T008 [P] [US1] Add contract coverage for chlorine status response shape in specs/002-chlorine-threshold-control/contracts/chlorine-api.yaml (include sensor status and reading quality)
- [x] T009 [P] [US1] Add dashboard validation scenario for chlorine level display in specs/002-chlorine-threshold-control/quickstart.md (Scenario 1)
- [x] T010 [P] [US1] Add data-model coverage for chlorine sensor reading retention in specs/002-chlorine-threshold-control/data-model.md
- [x] T011 [P] [US1] Add performance assertion test in frontend/tests/unit/PoolDetail.test.tsx (assert chlorine value renders within 500ms of props update for SC-001 validation)

### Implementation (US1)

- [x] T012 [US1] Extend pool status payload with chlorine reading fields in cloud/src/api/routes_pools.py (include sensor status, reading value, units, measured_at_utc)
- [x] T013 [US1] Extend pool detail dashboard to render chlorine level in frontend/src/pages/PoolDetail.tsx (display as unavailable if sensor status != active)
- [x] T014 [US1] Add chlorine reading client helpers in frontend/src/services/poolsApi.ts
- [x] T015 [US1] Store latest chlorine reading in edge/src/automation/models.py and edge/src/sync/events.py (capture measured_at_utc for stale timeout calculation)
- [x] T016 [US1] Expose chlorine reading telemetry from edge controller in edge/src/api/app.py and edge/src/api/routes_local_control.py

**Checkpoint**: ✅ US1 COMPLETE - Chlorine level visibility implemented across cloud API, frontend UI, and edge telemetry.

## Phase 4: User Story 2 - Automate Chlorine Pump Activation (Priority: P2)

**Goal**: Turn on the chlorine pump automatically when the chlorine reading falls below the configured threshold, with manual override capability and safety gating.

**Independent Test Criteria**: Configure a threshold, simulate low chlorine readings, confirm the GPIO-connected pump activates locally, test manual override capability, and verify safe-state behavior for stale/invalid readings.

**Dependencies**: Requires T016 (US1 telemetry) complete. Blocks T030-T036 (US3 GPIO binding).

### Tests (US2)

- [x] T017 [P] [US2] Add threshold rule coverage for low-chlorine activation in edge/tests/unit/test_rule_engine.py (include stale timeout validation: assert pump blocked if reading_age > stale_timeout_seconds)
- [x] T018 [P] [US2] Add safety policy coverage for stale and invalid chlorine readings in edge/tests/unit/test_safety_policy.py (test blocking for stale/invalid/missing states; verify manual override still respects safety)
- [x] T019 [P] [US2] Add threshold activation scenario in specs/002-chlorine-threshold-control/quickstart.md (Scenario 2: pump activates at threshold; stale reading prevents activation)
- [x] T020 [P] [US2] Add contract coverage for threshold update endpoint in specs/002-chlorine-threshold-control/contracts/chlorine-api.yaml (PUT /v1/pools/{poolId}/chlorine-threshold)
- [x] T021 [P] [US2] Add contract coverage for manual override endpoint in specs/002-chlorine-threshold-control/contracts/chlorine-api.yaml (POST /v1/pools/{poolId}/chlorine-pump-override)
- [x] T022 [P] [US2] Add performance assertion test in edge/tests/integration/test_chlorine_latency.py (assert threshold rule evaluation latency < 100ms for SC-004)

### Implementation (US2)

-[x] T023 [US2] Implement chlorine threshold rule evaluation in edge/src/automation/rule_engine.py (load stale_timeout_seconds from sensor config; block activation if (now_utc - last_reading_at_utc) > timeout)
- [x] T024 [US2] Implement chlorine pump safety dispatch in edge/src/automation/dispatcher.py (block any activation if sensor status != active; respect both automatic_dosing_enabled and manual_override_active per data-model)
- [x] T025 [US2] Implement chlorine alert generation for unsafe readings in edge/src/safety/alerts.py (generate alerts for stale/invalid/missing conditions)
- [x] T026 [US2] Implement chlorine threshold update endpoint in cloud/src/api/routes_pools.py (PUT /v1/pools/{poolId}/chlorine-threshold with automatic_dosing_enabled flag; validate threshold units match pool.chlorine_units)
- [x] T027 [US2] Implement manual override pump activation endpoint in cloud/src/api/routes_pools.py (POST /v1/pools/{poolId}/chlorine-pump-override with manual_override_active flag; apply safety policy enforcement on edge)
- [x] T028 [US2] Implement manual override UI modal in frontend/src/components/ChlorineOverrideModal.tsx (render with safety warnings; disable button if sensor status invalid/stale)
- [x] T029 [US2] Implement chlorine control state tracking in edge/src/automation/pool_profile_service.py and edge/src/sync/component_sync.py (persist automatic_dosing_enabled and manual_override_active; sync with cloud)

**Checkpoint**: ✅ US2 COMPLETE - Chlorine pump threshold automation implemented with manual override capability and safety gating.

## Phase 5: User Story 3 - Manage GPIO-Connected Chlorine Hardware (Priority: P3)

**Goal**: Bind the chlorine sensor and chlorine pump to Raspberry Pi GPIO pins, persist those mappings, and validate safe recovery after restart.

**Independent Test Criteria**: Save GPIO mappings for sensor and pump, restart the controller, confirm mappings restored and usable, verify offline operation continues, and test conflict detection for pin conflicts.

**Dependencies**: Requires T029 (US2 control state) complete.

### Tests (US3)

- [ ] T030 [P] [US3] Add GPIO mapping validation coverage in edge/tests/unit/test_adapter_capabilities.py (test pin conflict detection; validate min viable pin count)
- [ ] T031 [P] [US3] Add GPIO persistence and recovery scenario in specs/002-chlorine-threshold-control/quickstart.md (Scenario 4: mappings survive restart)
- [ ] T032 [P] [US3] Add simulator fixture coverage for chlorine GPIO components in edge/tests/integration/test_component_simulator_fixtures.py
- [ ] T033 [P] [US3] Add rollback-safe-disable scenario for failed GPIO onboarding in edge/tests/integration/test_component_rollback_safe_disable.py
- [ ] T034 [P] [US3] Add offline operation scenario in edge/tests/integration/test_chlorine_offline_behavior.py (disconnect network; verify pump still follows threshold rule locally; verify telemetry queues for later sync)

### Implementation (US3)

- [ ] T035 [US3] Implement chlorine GPIO mapping model in edge/src/adapters/base.py and edge/src/adapters/registry.py (component_type, gpio_pin, role validation)
- [ ] T036 [US3] Implement chlorine sensor and pump adapter support in edge/src/adapters/component_service.py and edge/src/adapters/component_repository.py
- [ ] T037 [US3] Implement GPIO pin assignment validation in edge/src/automation/validators.py (reject conflicts, validate role matches component type)
- [ ] T038 [US3] Persist and restore chlorine GPIO mappings in edge/src/sync/queue.py and edge/src/sync/replay.py (validate pin availability on restore; skip disabled pools; log conflicts)
- [ ] T039 [US3] Implement pool configuration save/load for chlorine hardware in cloud/src/api/routes_components.py and cloud/src/api/routes_pool_profiles.py

**Checkpoint**: US3 can be demonstrated independently with GPIO-connected chlorine hardware and offline resilience.

## Phase 6: Polish & Cross-Cutting Concerns

- [ ] T040 [P] Add chlorine telemetry retention and alert lifecycle support in cloud/src/telemetry/retention.py and cloud/src/audit/retention.py
- [ ] T041 [P] Add chlorine safety and recovery runbook updates in docs/operations/pool-automation-runbook.md (cover safe-state behavior, stale timeout tuning, fault recovery)
- [ ] T042 [P] Add chlorine release notes template updates in docs/releases/pool-automation-template.md (document schema changes, stale timeout default, manual override policy)
- [ ] T043 [P] Implement automated chlorine quickstart validation in edge/tests/integration/test_chlorine_quickstart_scenarios.py (cover Scenarios 1-5 with synthetic GPIO and offline simulation; CI-gated)
- [ ] T044 [P] Validate performance test results against SC-001 and SC-004 (assert 95%ile UI latency < 5s, UI discovery within 10s; document baseline metrics)

## Dependencies & Story Order

**Phase Dependencies**: Phase 1 -> Phase 2 -> Phase 3 -> Phase 4 -> Phase 5 -> Phase 6

**Task-Level Dependencies**:
- T016 (US1 telemetry) BLOCKS T017-T029 (US2 implementation)
- T029 (US2 control state) BLOCKS T035-T039 (US3 implementation)
- T043 (quickstart tests) BLOCKS T044 (performance validation)

**User Story Order**: US1 -> US2 -> US3 (sequential for MVP-first delivery; validate safety at each checkpoint)

## Parallel Execution Examples

### Phase 3 (US1)

- Run T008, T009, T010 in parallel (documentation/contracts).
- Run T011 in parallel with implementation (performance test fixture).
- Run T012-T016 in sequence (T012 requires T011; T016 requires T015).

### Phase 4 (US2)

- Run T017, T018, T019, T020, T021, T022 in parallel (all tests/contracts).
- Run T023, T024 in parallel (independent modules).
- Run T025-T029 sequentially (T026-T027 require T025 safety model; T028 requires T027; T029 depends on T028).

### Phase 5 (US3)

- Run T030, T031, T032, T033, T034 in parallel (all tests).
- Run T035, T036 in parallel (adapter implementation).
- Run T037-T039 sequentially (T037 requires T036; T038 requires T037; T039 depends on T038).

## Implementation Strategy

### MVP First

1. Complete Phase 1 and Phase 2 (Setup + Foundational).
2. Complete Phase 3 (US1: Monitor Levels). Checkpoint: Validate chlorine visibility in the UI.
3. Pause for stakeholder review and sensor calibration before proceeding.

### Incremental Delivery

1. Complete Phase 4 (US2: Automate Pump). Checkpoint: Verify threshold-driven dosing and manual override safety.
2. Complete Phase 5 (US3: GPIO Management). Checkpoint: Confirm offline resilience and persistent mappings.
3. Complete Phase 6 (Polish). Checkpoint: Execute automated quickstart scenarios and validate performance baselines (SC-001, SC-004).

### Quality Gates

- Unit tests must cover threshold evaluation, safe-state behavior, and stale timeout logic (T017-T018, T023).
- Contract tests must validate chlorine status shape, threshold/override endpoints, and safety policy (T020-T021).
- Integration tests must cover GPIO mapping persistence, conflict detection, offline operation, and latency assertions (T022, T034, T043, T044).
- Manual override UX must visually warn operators when sensor is unsafe/stale (T028).
- No feature phase closes until chlorine telemetry and alerts are verifiable and performance metrics meet targets.
