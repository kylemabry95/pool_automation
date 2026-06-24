# Implementation Plan: Pool Automation Software Kit

**Branch**: `[001-pool-automation-kit]` | **Date**: 2026-06-24 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-pool-automation-kit/spec.md`

## Summary

Deliver a safety-first pool automation platform that runs core control logic on Raspberry Pi while exposing a hosted multi-pool dashboard for monitoring and authorized remote operations. The implementation uses an edge-first architecture with local decisioning, deterministic conflict handling, scoped RBAC, and eventual cloud reconciliation for telemetry/audit data.

## Technical Context

**Language/Version**: Python 3.11

**Primary Dependencies**: FastAPI, Pydantic v2, SQLModel, Alembic, APScheduler, MQTT client (paho-mqtt), pytest

**Storage**: SQLite on edge (local control state + command queue), PostgreSQL in cloud (multi-pool metadata, telemetry index, audit)

**Testing**: pytest, pytest-asyncio, contract tests (OpenAPI validation), integration tests for edge/cloud sync and safety transitions

**Target Platform**: Raspberry Pi OS (64-bit Linux) for edge controller, Linux containerized cloud services for hosted dashboard APIs

**Project Type**: Web application + backend services + edge agent (monorepo)

**Performance Goals**: 
- Edge control loop evaluates and applies safety-critical rules every <= 2 seconds.
- 99% hosted command acknowledgments visible in activity history within 10 seconds.
- Fleet overview API p95 <= 800 ms for 200 pools per tenant.

**Constraints**:
- Offline-first edge operation is mandatory.
- Hosted state-changing commands must be rejected while edge is offline.
- Telemetry + immutable audit retention must be >= 365 days.
- Edge runtime memory budget target <= 200 MB RSS on Raspberry Pi.

**Scale/Scope**:
- Initial release supports up to 500 pools across tenants.
- Each pool supports 10-40 components and 100 automation rules.
- Cloud ingest target: 50 events/sec sustained, 200 events/sec burst per tenant.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- Safety-first control: PASS. Plan defines fail-safe defaults, emergency-stop precedence, and stale-sensor command blocking.
- Modular component model: PASS. Plan defines adapter interface, capability discovery, and per-component constraints.
- Edge reliability: PASS. Plan defines local queueing, offline execution, and replay with de-duplication keys.
- Hosted multi-pool visibility: PASS. Plan defines tenant isolation plus scoped RBAC (owner/operator/viewer) at pool/pool-group level.
- Verifiable quality/telemetry: PASS. Plan defines unit/integration/contract test requirements and structured event schema.

No constitutional violations detected. Complexity Tracking not required.

## Project Structure

### Documentation (this feature)

```text
specs/001-pool-automation-kit/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── hosted-api.yaml
└── tasks.md
```

### Source Code (repository root)

```text
edge/
├── src/
│   ├── adapters/
│   ├── automation/
│   ├── safety/
│   ├── sync/
│   └── api/
└── tests/
  ├── integration/
  └── unit/

cloud/
├── src/
│   ├── api/
│   ├── auth/
│   ├── telemetry/
│   └── audit/
└── tests/
  ├── contract/
  └── integration/

shared/
└── schemas/

frontend/
├── src/
│   ├── pages/
│   ├── components/
│   └── services/
└── tests/
  └── integration/
```

**Structure Decision**: Use a monorepo with edge controller, cloud APIs, and hosted frontend dashboard, with shared schemas for telemetry/audit and command envelopes.

## Phase 0 Research Plan

- Confirm conflict policy implementation patterns for edge/local priority with hosted command channels.
- Confirm robust edge offline buffering and replay/idempotency practices for intermittent connectivity.
- Confirm RBAC scope modeling for pool and pool-group authorization boundaries.
- Confirm telemetry/audit retention strategy for 365-day minimum with query performance.

## Phase 1 Design Plan

- Produce entity and state model in data-model.md.
- Produce external API contract in contracts/hosted-api.yaml.
- Produce quickstart validation scenarios for single-pool safety, component management, and multi-pool dashboard workflows.
- Define frontend dashboard scope and API consumption boundaries for fleet overview, pool detail, alerts, and remote command UX.

## Post-Design Constitution Re-Check

- Safety-first control: PASS
- Modular component model: PASS
- Edge reliability: PASS
- Hosted multi-pool visibility: PASS
- Verifiable quality/telemetry: PASS
