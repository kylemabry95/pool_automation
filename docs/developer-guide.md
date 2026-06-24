# Developer Guide

## Local Development

Use the editable installs in `.venv` so imports resolve consistently across edge and cloud packages.

### Edge

```bash
cd edge
python -m uvicorn api.app:app --reload --host 0.0.0.0 --port 8001
```

### Cloud

```bash
cd cloud
python -m uvicorn api.app:app --reload --host 0.0.0.0 --port 8000
```

## Test Commands

Run the test suites from the repository root:

```bash
PYTHONPATH=edge/src:edge/tests python -m pytest -q edge/tests
PYTHONPATH=cloud/src python -m pytest -q cloud/tests
```

## Code Organization

- `edge/src/api/` contains the local control API
- `edge/src/automation/` contains pool rules and profiles
- `edge/src/adapters/` contains component support and rollback logic
- `edge/src/sync/` contains queueing and replay helpers
- `cloud/src/api/` contains hosted endpoints
- `cloud/src/auth/` contains RBAC and identity helpers
- `cloud/src/audit/` contains immutable audit support
- `cloud/src/telemetry/` contains command and retention utilities
- `frontend/src/pages/` contains the main operator views
- `frontend/src/services/` contains the dashboard API client

## Contribution Notes

- Keep control logic in the edge layer.
- Keep tenancy and authorization in the cloud layer.
- Update docs whenever a command, schema, or workflow changes.
- Use the runbook for operational procedures.

Chlorine-specific implementation now spans the edge automation rule engine, GPIO adapter registry, cloud chlorine endpoints, and the pool detail dashboard.