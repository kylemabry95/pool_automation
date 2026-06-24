# Getting Started

This guide gets you from a clean checkout to a local demo environment.

## Prerequisites

- Python 3.11
- A Python virtual environment at `.venv`
- Docker Desktop or Docker Engine
- Git
- Optional: a Raspberry Pi on the same network for device testing

## 1. Activate the virtual environment

From the repository root:

```bash
source .venv/bin/activate
```

## 2. Install the local packages

Install the editable project packages so the edge and cloud apps import correctly:

```bash
python -m pip install -e edge -e cloud
```

## 3. Start the cloud database stack

Bring up the cloud support services first:

```bash
cd cloud
docker compose up -d
```

If you only want to inspect the environment variables, see `cloud/.env.example`.

If you are validating chlorine threshold control, confirm the edge controller can expose chlorine status locally before testing pump automation.

## 4. Run the cloud API

From the `cloud/` directory:

```bash
python -m uvicorn api.app:app --reload --host 0.0.0.0 --port 8000
```

The `0.0.0.0` host makes the service reachable from the Raspberry Pi and from other devices on the network.

## 5. Run the edge API

From the `edge/` directory:

```bash
python -m uvicorn api.app:app --reload --host 0.0.0.0 --port 8001
```

## 6. Open the dashboard

Open the frontend app in your browser or launch it from your local dev server if you connect it to a bundler later.

The current repository contains the dashboard pages and services used for the operator experience:

- Fleet overview: `frontend/src/pages/FleetOverview.tsx`
- Pool detail: `frontend/src/pages/PoolDetail.tsx`
- API client: `frontend/src/services/poolsApi.ts`

## 7. Validate the installation

Run the tests to confirm the setup:

```bash
PYTHONPATH=edge/src:edge/tests python -m pytest -q edge/tests
PYTHONPATH=cloud/src python -m pytest -q cloud/tests
```

## Expected Result

- The cloud API responds on port `8000`
- The edge API responds on port `8001`
- The dashboard code is available for operator views
- Tests complete successfully
