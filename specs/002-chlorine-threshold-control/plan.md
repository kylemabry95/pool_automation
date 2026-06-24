# Implementation Plan: Chlorine Threshold Control

**Branch**: `[002-chlorine-threshold-control]` | **Date**: 2026-06-24 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/002-chlorine-threshold-control/spec.md`

## Summary

Add GPIO-connected chlorine sensor and chlorine pump support to the Raspberry Pi edge controller, surface chlorine readings in the pool dashboard, and enforce a local threshold rule that turns the pump on when chlorine falls below the configured level while preserving safe behavior for stale or invalid readings.

## Technical Context

**Language/Version**: Python 3.11

**Primary Dependencies**: FastAPI, Pydantic v2, SQLModel, Alembic, pytest, pytest-asyncio

**Storage**: SQLite on the Raspberry Pi edge controller; PostgreSQL in the cloud for pool metadata, readings, and audit/telemetry

**Testing**: pytest, contract tests, and integration tests for edge/cloud sync, dashboard display, and GPIO threshold behavior

**Target Platform**: Raspberry Pi OS 64-bit for the edge controller, Linux containerized cloud services, and a browser-based dashboard

**Project Type**: Web application + backend services + edge agent (monorepo)

**Performance Goals**: Chlorine readings should appear in the UI within 5 seconds of controller receipt; threshold evaluation should remain local on the Raspberry Pi

**Constraints**: Must continue dosing logic locally during cloud outages; chlorine pump activation must remain safe when the sensor is stale, missing, or invalid; GPIO mappings must survive restarts

**Scale/Scope**: Single feature slice for one chlorine sensor and one chlorine pump per pool, scalable to the existing multi-pool architecture

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- Safety-first control: PASS. Chlorine pump activation is blocked for stale, missing, or invalid sensor readings and uses a safe default state.
- Modular component model: PASS. The plan defines chlorine sensor and chlorine pump as separate GPIO-connected components with explicit mappings.
- Edge reliability: PASS. Chlorine threshold logic is evaluated locally on Raspberry Pi and GPIO mappings persist across restarts.
- Hosted multi-pool visibility: PASS. The dashboard exposes chlorine state through the existing tenant-scoped pool views and API contracts.
- Verifiable quality/telemetry: PASS. The plan requires unit, integration, and contract tests plus telemetry for readings, pump actions, and alerts.

## Project Structure

### Documentation (this feature)

```text
specs/002-chlorine-threshold-control/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
└── tasks.md
```

### Source Code (repository root)

```text
edge/
├── src/
│   ├── automation/
│   ├── adapters/
│   ├── safety/
│   ├── sync/
│   └── api/
└── tests/

cloud/
├── src/
│   ├── api/
│   ├── auth/
│   ├── telemetry/
│   └── audit/
└── tests/

frontend/
├── src/
│   ├── pages/
│   ├── services/
│   └── components/
└── tests/

shared/
└── schemas/
```

**Structure Decision**: Use the existing monorepo layout with edge, cloud, frontend, and shared directories, extending the dashboard and edge controller to support chlorine readings and GPIO threshold control.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No constitutional violations detected.
