# Pool Automation Kit

Pool Automation Kit is a safety-first pool control platform built around a Raspberry Pi edge controller, a hosted multi-pool cloud API, and a web dashboard for operators.

The project is organized as a monorepo with three layers:

- `edge/` for local pool control, safety interlocks, and offline sync
- `cloud/` for multi-pool APIs, RBAC, audit, and telemetry ingestion
- `frontend/` for the operator dashboard
- `shared/` for common schemas

## What It Does

- Manages one or more pools from a single system
- Runs critical automation locally on the Raspberry Pi
- Shows pool status, alerts, and audit history in a hosted dashboard
- Supports component registration for heaters, pumps, valves, chlorinators, lights, and sensors
- Rejects unsafe or offline remote commands and records the outcome

The current feature set also includes chlorine sensor visibility, threshold-based dosing, manual override control, and GPIO binding for chlorine hardware.

## Documentation

- [Getting Started](docs/getting-started.md)
- [Raspberry Pi Demo Guide](docs/raspberry-pi-demo.md)
- [Architecture Overview](docs/architecture.md)
- [Developer Guide](docs/developer-guide.md)
- [Operations Runbook](docs/operations/pool-automation-runbook.md)
- [Release Template](docs/releases/pool-automation-template.md)
- Feature specification: [specs/001-pool-automation-kit/spec.md](specs/001-pool-automation-kit/spec.md)
- Implementation plan: [specs/001-pool-automation-kit/plan.md](specs/001-pool-automation-kit/plan.md)
- Data model: [specs/001-pool-automation-kit/data-model.md](specs/001-pool-automation-kit/data-model.md)
- API contract: [specs/001-pool-automation-kit/contracts/hosted-api.yaml](specs/001-pool-automation-kit/contracts/hosted-api.yaml)
- Quickstart scenarios: [specs/001-pool-automation-kit/quickstart.md](specs/001-pool-automation-kit/quickstart.md)

## Requirements

- Python 3.11
- A Python virtual environment at `.venv`
- Docker for the cloud database and local service stack
- A Raspberry Pi 4 or newer for on-device demo, or a local simulator
- A browser for the dashboard

## Repository Layout

```text
edge/       Raspberry Pi controller and local API
cloud/      Hosted API services and audit/telemetry stores
frontend/   Operator dashboard UI
shared/     Shared JSON schemas and contracts
docs/       User, developer, and operational documentation
specs/      Feature specification and planning artifacts
```

## Setup

Follow [Getting Started](docs/getting-started.md) for the complete setup flow.

Quick version:

1. Create and activate the virtual environment.
2. Install the Python packages for the edge and cloud services.
3. Start the cloud database stack.
4. Run the cloud API and edge API.
5. Open the dashboard in a browser.

## Raspberry Pi Demo

Follow [Raspberry Pi Demo Guide](docs/raspberry-pi-demo.md) to run the platform on a Pi and view it from the Pi itself or another machine on the same network.

The important demo detail is that the services bind to `0.0.0.0`, not only `localhost`, so the dashboard and APIs can be accessed from the Raspberry Pi browser or from another device using the Pi's LAN IP address.

For a live demo on the Pi:

1. Start the edge service on the Pi with `--host 0.0.0.0`.
2. Start the cloud service on the Pi or point the Pi to a reachable cloud instance.
3. Open the browser on the Pi and visit the local service URLs.
4. Show a pool status page, an alert, and a command submission.
5. Disconnect the network briefly to demonstrate local fallback behavior.

Useful demo URLs on the Pi:

- Cloud health: `http://127.0.0.1:8000/health`
- Edge health: `http://127.0.0.1:8001/local/health`
- Edge status: `http://127.0.0.1:8001/local/status`

## Development Commands

From the repository root:

```bash
source .venv/bin/activate
cd edge && python -m uvicorn api.app:app --reload --host 0.0.0.0 --port 8001
cd cloud && python -m uvicorn api.app:app --reload --host 0.0.0.0 --port 8000
```

If you want the Pi to be the viewing machine, keep the browser open on the Pi and access the services at the local URLs above or at the Pi's LAN IP address.

## Validation

- Edge tests: `PYTHONPATH=edge/src:edge/tests .venv/bin/python -m pytest -q edge/tests`
- Cloud tests: `PYTHONPATH=cloud/src .venv/bin/python -m pytest -q cloud/tests`

## Status

The implementation includes working edge and cloud API scaffolds, shared schemas, dashboard pages, and verified test suites.