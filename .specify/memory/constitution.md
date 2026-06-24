<!--
Sync Impact Report
- Version change: template placeholder -> 1.0.0
- Version change: 1.0.0 -> 1.1.0
- Modified principles:
	- principle slot 1 -> I. Safety-First Automation Control
	- principle slot 2 -> II. Modular Pool Component Model
	- principle slot 3 -> III. Edge Reliability on Raspberry Pi
	- principle slot 4 -> IV. Hosted Multi-Pool Visibility
	- principle slot 5 -> V. Verifiable Quality and Telemetry
- Added sections:
	- Technical and Security Standards
	- Delivery Workflow and Quality Gates
- Added requirements:
	- feature work must begin on a dedicated branch
	- all user-facing documentation files must be updated when a feature is complete
- Removed sections:
	- None
- Templates requiring updates:
	- ✅ updated: .specify/templates/plan-template.md
	- ✅ updated: .specify/templates/spec-template.md
	- ✅ updated: .specify/templates/tasks-template.md
	- ⚠ pending: .specify/templates/commands/*.md (directory not present)
- Deferred TODOs:
	- None
-->

# Pool Automation Kit Constitution

## Core Principles

### I. Safety-First Automation Control
All control logic for heaters, pumps, chlorination, valves, and actuators MUST default
to safe states on error, timeout, sensor invalidation, or process restart. Any command
that can increase heat, pressure, or chemical dosing MUST have explicit guardrails,
upper bounds, and emergency disable behavior. Rationale: pool systems affect physical
equipment and water quality, so failure modes must be non-hazardous and predictable.

### II. Modular Pool Component Model
Each pool integration MUST be composed of explicit component modules (for example:
heaters, pumps, filters, chemical dosing, lights, temperature sensors, flow sensors,
pressure sensors, and water-level sensors) with clear capabilities and constraints.
New hardware support MUST be added via component adapters without rewriting core
control or dashboard logic. Rationale: modularity enables incremental hardware support
for diverse pool setups and reduces regression risk when adding device types.

### III. Edge Reliability on Raspberry Pi
Core pool control MUST continue operating on Raspberry Pi during intermittent or absent
internet connectivity. Automation schedules, safety interlocks, and local telemetry
buffering MUST run locally with automatic state reconciliation after reconnect. Resource
use MUST remain within hardware limits of the target Raspberry Pi profile. Rationale:
pool operation depends on continuous local control, not hosted-service availability.

### IV. Hosted Multi-Pool Visibility
The hosted dashboard MUST support viewing and managing multiple pools, each with clear
tenant and ownership boundaries. Remote operations MUST be authenticated, authorized,
audited, and synchronized with edge devices using conflict-aware rules. Local control
policy on Raspberry Pi MUST define which commands remain possible when cloud links fail.
Rationale: centralized fleet visibility is a core product requirement and must be secure.

### V. Verifiable Quality and Telemetry
Every feature MUST include test coverage aligned to risk: unit tests for control logic,
integration tests for device adapters and API contracts, and scenario tests for safety
transitions and offline/online synchronization. Structured logs, metrics, and traceable
events MUST exist for command execution, device state changes, and failures. Rationale:
automation software requires confidence under real-world fault conditions.

## Technical and Security Standards

- The reference edge target is Raspberry Pi running Linux, with hardware access isolated
	behind adapter interfaces.
- Device communications MUST use explicit retry/backoff policies and idempotent command
	semantics where protocol support allows.
- Secrets and credentials MUST never be committed to source control and MUST be loaded
	through environment or secure secret storage mechanisms.
- Hosted APIs MUST enforce least-privilege access, tenant isolation, and immutable audit
	trails for state-changing actions.
- Time-series sensor and event records MUST include UTC timestamps and pool identifiers.

## Delivery Workflow and Quality Gates

- Specs and plans MUST map requirements to both edge behavior and hosted dashboard impact.
- Work for any new component type MUST include contract definitions, simulator or fixture
	strategy, and rollback/safe-disable behavior.
- Feature work MUST begin on a dedicated branch created for that feature before any
	implementation changes are made.
- Pull requests MUST include evidence of safety checks, offline behavior validation,
	and multi-pool authorization verification when applicable.
- When a feature is fully implemented, all user-facing documentation files that describe
	the affected behavior MUST be updated to reflect the change.
- Release notes MUST declare schema changes, control-rule changes, and migration steps for
	edge agents and hosted services.
- No feature is complete until observability hooks (logs/metrics/events) and operational
	runbook updates are included.

## Governance

This constitution overrides conflicting engineering conventions for this repository.
Amendments require: (1) a documented proposal, (2) explicit impact analysis on safety,
edge reliability, and hosted multi-pool operations, and (3) approval by project owners.

Versioning policy:
- MAJOR: incompatible principle removals/redefinitions or governance model changes.
- MINOR: new principle/section or materially expanded mandatory guidance.
- PATCH: clarifications, wording improvements, and non-semantic edits.

Compliance review expectations:
- Every plan MUST pass Constitution Check gates before implementation begins.
- Every PR review MUST verify changed code and tests against applicable principles.
- Violations require documented exceptions with rationale, owner, and expiry/remediation.

**Version**: 1.1.0 | **Ratified**: 2026-06-24 | **Last Amended**: 2026-06-24
