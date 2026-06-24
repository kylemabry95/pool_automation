# API Reference

This project uses a hosted cloud API and a local edge API.

## Cloud API

Base path: `/v1`

### Pools

- `GET /v1/pools` - list pools visible to the caller
- `GET /v1/pools/{poolId}/status` - get pool status and component state
- `PUT /v1/pools/{poolId}/chlorine-threshold` - update chlorine threshold and automatic dosing setting
- `POST /v1/pools/{poolId}/chlorine-pump-override` - request a manual chlorine pump override
- `GET /v1/pools/{poolId}/alerts` - list alerts for a pool
- `GET /v1/pools/{poolId}/audit` - list audit records for a pool
- `POST /v1/pools/{poolId}/components` - register a component
- `POST /v1/pools/{poolId}/commands` - submit a hosted command

### Pool Profiles

- `POST /v1/pool-profiles` - create or update a pool profile

### Components

- `POST /v1/pools/{poolId}/components` - register a component with capabilities

## Edge API

Base path: `/local`

- `GET /local/health` - edge service health
- `GET /local/status` - local controller status
- `GET /local/pools/{pool_id}/chlorine` - read the latest local chlorine status
- `POST /local/manual-override` - submit a local manual override
- `POST /local/pool-profiles` - create or update a local pool profile

## Contract Source

The canonical hosted API contract lives in [specs/001-pool-automation-kit/contracts/hosted-api.yaml](../specs/001-pool-automation-kit/contracts/hosted-api.yaml).
