# Tasks: Pool Automation Software Kit

**Input**: Design documents from `/specs/001-pool-automation-kit/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/hosted-api.yaml, quickstart.md

**Tests**: Included due to constitutional quality gate requiring unit, integration, and contract coverage for safety-critical and synchronization behavior.

**Organization**: Tasks are grouped by user story for independent implementation and validation.

## Format: `[ID] [P?] [Story] Description`

- `[P]`: Parallelizable (different files, no blocking dependency)
- `[Story]`: Present only for user-story tasks (`[US1]`, `[US2]`, `[US3]`)

## Phase 1: Setup (Shared Infrastructure)

- [X] T001 Create monorepo folder skeleton in edge/src/.gitkeep, cloud/src/.gitkeep, shared/schemas/.gitkeep
- [X] T002 Initialize Python dependency manifests in edge/pyproject.toml and cloud/pyproject.toml
- [X] T003 Configure baseline lint/test tooling in edge/pytest.ini and cloud/pytest.ini
- [X] T004 [P] Add local development orchestration for cloud dependencies in cloud/docker-compose.yml
- [X] T005 [P] Create environment variable templates in edge/.env.example and cloud/.env.example

## Phase 2: Foundational (Blocking Prerequisites)

- [X] T006 Define shared command and telemetry schema contracts in shared/schemas/command_envelope.schema.json and shared/schemas/telemetry_event.schema.json
- [X] T007 Implement cloud tenant and RBAC domain models in cloud/src/auth/models.py
- [X] T008 Implement cloud authorization middleware for pool and pool-group scopes in cloud/src/auth/middleware.py
- [X] T009 Implement immutable audit record repository foundation in cloud/src/audit/repository.py
- [X] T010 Implement hosted API app bootstrap and common error handling in cloud/src/api/app.py and cloud/src/api/errors.py
- [X] T011 Implement edge local SQLite connection/session management in edge/src/lib/db.py
- [X] T012 Implement component adapter interface and registry foundation in edge/src/adapters/base.py and edge/src/adapters/registry.py
- [X] T013 Implement edge safety policy evaluator foundation in edge/src/safety/policy.py
- [X] T014 Implement edge command dispatcher skeleton with safety hooks in edge/src/automation/dispatcher.py
- [X] T015 Implement edge offline queue and replay skeleton in edge/src/sync/queue.py and edge/src/sync/replay.py
- [X] T016 Implement telemetry de-duplication key utility in edge/src/sync/dedupe.py
- [X] T017 Add cloud database migrations for tenant/pool/component/audit/telemetry core tables in cloud/alembic/versions/0001_core_tables.py
- [X] T018 Add edge database migrations for pool/component/rule/local_queue tables in edge/alembic/versions/0001_edge_core_tables.py

**Checkpoint**: Foundational platform complete; user story phases can begin.

## Phase 3: User Story 1 - Operate A Single Pool Safely (Priority: P1)

**Goal**: Enable safe single-pool local automation that continues during internet outages.

**Independent Test Criteria**: Onboard one pool with pump/heater/temperature sensor, execute schedule and condition rules locally, block unsafe commands on stale sensor input, and continue operation while cloud is unavailable.

### Tests (US1)

- [X] T019 [P] [US1] Add unit tests for safety fallback and stale-sensor blocking in edge/tests/unit/test_safety_policy.py
- [X] T020 [P] [US1] Add unit tests for schedule and condition rule evaluation in edge/tests/unit/test_rule_engine.py
- [X] T021 [P] [US1] Add integration test for offline local automation continuity in edge/tests/integration/test_offline_local_automation.py
- [X] T022 [P] [US1] Add tests for pool profile create/update validation (metadata, timezone, operating policies) in edge/tests/unit/test_pool_profile_service.py and cloud/tests/contract/test_pool_profiles_contract.py

### Implementation (US1)

- [X] T023 [US1] Implement pool and rule domain models for edge execution in edge/src/automation/models.py
- [X] T024 [US1] Implement schedule and condition rule engine in edge/src/automation/rule_engine.py
- [X] T025 [US1] Implement safety interlock enforcement in command dispatcher in edge/src/automation/dispatcher.py
- [X] T026 [US1] Implement alert generation for blocked unsafe commands in edge/src/safety/alerts.py
- [X] T027 [US1] Implement local telemetry event emission for rule and command outcomes in edge/src/sync/events.py
- [X] T028 [US1] Expose edge local control endpoints for health/status and manual override in edge/src/api/routes_local_control.py and edge/src/api/app.py
- [X] T029 [US1] Implement pool profile CRUD service and API handlers in edge/src/automation/pool_profile_service.py and cloud/src/api/routes_pool_profiles.py

**Checkpoint**: US1 can be demonstrated independently on edge.

## Phase 4: User Story 2 - Manage Components Per Pool (Priority: P2)

**Goal**: Support component registration, updates, disable/remove lifecycle, and capability-aware validation.

**Independent Test Criteria**: Add, edit, disable, and remove multiple component types in one pool; verify rules cannot target disabled/unsupported components.

### Tests (US2)

- [X] T030 [P] [US2] Add unit tests for adapter capability discovery and validation in edge/tests/unit/test_adapter_capabilities.py
- [X] T031 [P] [US2] Add integration tests for component lifecycle operations in edge/tests/integration/test_component_lifecycle.py
- [X] T032 [P] [US2] Add contract tests for component registration/list APIs in cloud/tests/contract/test_components_contract.py
- [X] T033 [P] [US2] Add simulator/fixture-based adapter integration tests for new component types in edge/tests/integration/test_component_simulator_fixtures.py
- [X] T034 [P] [US2] Add rollback and safe-disable behavior tests for failed component onboarding in edge/tests/integration/test_component_rollback_safe_disable.py

### Implementation (US2)

- [X] T035 [US2] Implement concrete component repository and service on edge in edge/src/adapters/component_repository.py and edge/src/adapters/component_service.py
- [X] T036 [US2] Implement component lifecycle hosted API handlers in cloud/src/api/routes_components.py
- [X] T037 [US2] Implement rule-target validation against component enabled state and capabilities in edge/src/automation/validators.py
- [X] T038 [US2] Implement component disable/remove conflict handling in edge/src/adapters/component_service.py
- [X] T039 [US2] Implement component state synchronization payload mapping in edge/src/sync/component_sync.py
- [X] T040 [US2] Implement reusable component simulator/fixture harness for adapter conformance in edge/tests/fixtures/component_simulator.py
- [X] T041 [US2] Implement rollback-safe-disable workflow for failed component registration and adapter initialization in edge/src/adapters/rollback.py and edge/src/adapters/component_service.py

**Checkpoint**: US2 can be demonstrated independently with capability-aware component management.

## Phase 5: User Story 3 - Monitor And Control Multiple Pools From Hosted Dashboard (Priority: P3)

**Goal**: Provide multi-pool hosted visibility, scoped RBAC access, and audited remote command workflows.

**Independent Test Criteria**: Connect multiple pools, enforce scope-based visibility/control boundaries, record immutable audits for remote actions, and reject state-changing hosted commands when edge is offline.

### Tests (US3)

- [X] T042 [P] [US3] Add contract tests for pool status/alerts/audit endpoints in cloud/tests/contract/test_pool_status_alerts_audit_contract.py
- [X] T043 [P] [US3] Add integration tests for RBAC scope enforcement in cloud/tests/integration/test_rbac_pool_scope.py
- [X] T044 [P] [US3] Add integration tests for hosted command rejection during edge offline in cloud/tests/integration/test_offline_command_rejection.py
- [X] T045 [P] [US3] Add integration tests for edge replay de-duplication after reconnect in edge/tests/integration/test_replay_deduplication.py
- [X] T046 [P] [US3] Add integration test for command submission to activity-history/audit visibility <=10 seconds in cloud/tests/integration/test_command_history_slo.py
- [X] T047 [P] [US3] Add frontend integration tests for fleet overview and pool detail authorization boundaries in frontend/tests/integration/test_dashboard_access.spec.ts

### Implementation (US3)

- [X] T048 [US3] Implement hosted pool status, alerts, and audit API routes in cloud/src/api/routes_pools.py and cloud/src/api/routes_audit.py
- [X] T049 [US3] Implement hosted command submission endpoint with conflict and offline checks in cloud/src/api/routes_commands.py
- [X] T050 [US3] Implement role-priority conflict resolver for local vs hosted commands in edge/src/safety/conflict_resolver.py
- [X] T051 [US3] Integrate RBAC authorization checks into hosted API route dependencies in cloud/src/auth/dependencies.py
- [X] T052 [US3] Implement immutable audit write-path for all state-changing hosted operations in cloud/src/audit/service.py
- [X] T053 [US3] Implement edge online/offline state reporting for hosted read-only visibility in edge/src/sync/edge_presence.py
- [X] T054 [US3] Implement command rejection logging and reason codes for offline/safety/conflict outcomes in cloud/src/telemetry/command_events.py
- [X] T055 [US3] Implement hosted dashboard fleet overview and pool detail pages in frontend/src/pages/FleetOverview.tsx and frontend/src/pages/PoolDetail.tsx
- [X] T056 [US3] Implement frontend API client/services for status, alerts, and remote commands in frontend/src/services/poolsApi.ts

**Checkpoint**: US3 can be demonstrated independently for multi-pool operations and secure remote control behavior.

## Phase 6: Polish & Cross-Cutting Concerns

- [X] T057 [P] Add telemetry and audit retention policy enforcement (>=365 days) in cloud/src/telemetry/retention.py and cloud/src/audit/retention.py
- [X] T058 [P] Add runbook for safety fallback, offline operations, and reconciliation in docs/operations/pool-automation-runbook.md
- [X] T059 [P] Add release notes template covering schema/control-rule/migration changes in docs/releases/pool-automation-template.md
- [X] T060 Execute quickstart validation scenarios and document outcomes in specs/001-pool-automation-kit/quickstart.md

## Dependencies & Story Order

- Setup (Phase 1) -> Foundational (Phase 2) -> User Stories (Phases 3-5) -> Polish (Phase 6)
- User story completion order for MVP-first delivery: US1 -> US2 -> US3
- US2 depends on foundational adapter/service scaffolding from Phase 2 but is independently testable from US3.
- US3 depends on foundational RBAC/audit scaffolding from Phase 2 and conflict/sync capabilities from US1 foundations.

## Parallel Execution Examples

### US1

- Run T019, T020, and T021 in parallel (different test files).
- After tests are in place, run T023 and T026 in parallel (model vs alerts modules).

### US2

- Run T030, T031, and T032 in parallel.
- Run T035 and T036 in parallel (edge service and cloud route layer).

### US3

- Run T042, T043, T044, T045, T046, and T047 in parallel.
- Run T048, T051, and T052 in parallel (API routes, auth dependency, audit service).
- Run T055 and T056 in parallel after API endpoints are available.

## Implementation Strategy

### MVP First

1. Complete Phase 1 and Phase 2.
2. Complete Phase 3 (US1) and validate single-pool safe local automation.
3. Pause for stakeholder review and edge soak testing.

### Incremental Delivery

1. Add US2 for component lifecycle breadth.
2. Add US3 for hosted multi-pool operations and secure remote control.
3. Complete Phase 6 polish tasks and quickstart validation.

### Quality Gates

- Unit tests must cover safety policy and rule execution paths.
- Contract tests must validate hosted API behavior against `contracts/hosted-api.yaml`.
- Integration tests must cover offline rejection, replay dedupe, and RBAC boundaries.
- No feature phase closes until structured telemetry and audit traces are verifiable.
