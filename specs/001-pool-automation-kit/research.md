# Research: Pool Automation Software Kit

## Decision 1: Edge-First Control Engine
- Decision: Execute automation rules and safety interlocks locally on Raspberry Pi; cloud never directly controls actuators without edge acknowledgement.
- Rationale: Meets offline operation and safety-first constitutional requirements and avoids cloud-link dependency for physical control.
- Alternatives considered:
  - Cloud-primary control with edge proxy: rejected due to outage risk for safety-critical workflows.
  - Fully local with no hosted remote control: rejected because multi-pool operations are a core product goal.

## Decision 2: Conflict Resolution Model
- Decision: Use role-priority conflict policy where local safety interlocks always win, hosted commands apply only when safe, and emergency stop has highest precedence.
- Rationale: Converts earlier clarification into deterministic behavior suitable for audit and test automation.
- Alternatives considered:
  - Last-write-wins: rejected due to unsafe race outcomes.
  - Manual-only arbitration: rejected due to operational latency and poor recoverability.

## Decision 3: Authorization Model
- Decision: Use RBAC with tenant isolation and scope binding at pool/pool-group level (owner/operator/viewer).
- Rationale: Provides least-privilege access and straightforward operational delegation while keeping policy evaluation tractable.
- Alternatives considered:
  - Global admin model: rejected due to over-privilege risk.
  - Pure ABAC for v1: rejected due to complexity for first release.

## Decision 4: Offline Hosted Command Handling
- Decision: Reject hosted state-changing commands while edge is offline; allow read-only views and log rejected attempts.
- Rationale: Prevents stale or delayed actuator operations while preserving operational visibility and auditability.
- Alternatives considered:
  - Queue-all-on-reconnect: rejected due to delayed unsafe actuation risk.
  - Emergency-stop-only mode as sole allowance: kept as emergency path within command policy but too restrictive as a global rule.

## Decision 5: Data Strategy (Edge + Cloud)
- Decision: Use SQLite on edge for local rule state, component state, and sync queue; use PostgreSQL in cloud for tenants, pools, telemetry index, and audit records.
- Rationale: SQLite is robust for embedded edge writes; PostgreSQL supports relational integrity and multi-tenant query requirements.
- Alternatives considered:
  - PostgreSQL everywhere: rejected for edge footprint/ops complexity.
  - Time-series DB only in cloud: rejected because relational RBAC/audit joins are first-class needs.

## Decision 6: Telemetry/Audit Retention
- Decision: Retain telemetry events and immutable audit records for at least 365 days.
- Rationale: Satisfies clarified requirement and supports incident investigation over seasonal pool operation cycles.
- Alternatives considered:
  - 90 days: rejected as insufficient for annual operational comparisons.
  - Indefinite retention: deferred due to cost and lifecycle policy complexity.

## Decision 7: External Contract Style
- Decision: Define hosted APIs with OpenAPI 3.1 contract and explicit request/response schemas for pool status, component management, and remote command submission.
- Rationale: Enables contract testing, clear integration boundaries, and reusable SDK generation.
- Alternatives considered:
  - Ad-hoc REST documentation: rejected due to ambiguity.
  - GraphQL-first: deferred to future expansion.

## Decision 8: Validation Strategy
- Decision: Enforce three tiers of tests: unit (safety/rule logic), integration (edge/cloud sync and offline transitions), contract (hosted API schema and behavior).
- Rationale: Aligns with constitution principle V and addresses core product risk areas.
- Alternatives considered:
  - Unit-only testing: rejected as insufficient for integration-heavy failure modes.
  - End-to-end only: rejected due to debugging and coverage gaps.
