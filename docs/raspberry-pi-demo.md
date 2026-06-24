# Raspberry Pi Demo Guide

This guide shows how to demonstrate the system directly from a Raspberry Pi.

## Demo Goal

Demonstrate that the Raspberry Pi can:

- Run the edge controller locally
- View pool status and alerts
- Show the dashboard in a browser on the Pi itself
- Continue safe local automation when the cloud is unavailable

For chlorine demos, include a GPIO-connected chlorine sensor and pump so you can show threshold-triggered dosing and stale-reading blocking.

## Hardware Setup

Recommended demo hardware:

- Raspberry Pi 4 or Raspberry Pi 5
- Raspberry Pi OS 64-bit
- Network access on the same LAN as the cloud services
- Optional simulator hardware for pumps, heaters, and sensors

## Demo Steps

### 1. Prepare the Pi

On the Pi, clone the repository and activate the virtual environment.

```bash
source .venv/bin/activate
```

If the repository is not already present on the Pi, clone it first and then install the editable packages:

```bash
python -m pip install -e edge -e cloud
```

### 2. Start the edge controller

Run the edge API so the Pi can control local pool behavior:

```bash
cd edge
python -m uvicorn api.app:app --host 0.0.0.0 --port 8001
```

### 3. Start or point to the cloud API

If you are demoing the full system, run the cloud API on the Pi or point the Pi to a reachable cloud instance on the network:

```bash
cd cloud
python -m uvicorn api.app:app --host 0.0.0.0 --port 8000
```

### 4. View the application from the Pi

Open the browser on the Pi and navigate to the service URLs:

- Cloud API health: `http://127.0.0.1:8000/health`
- Edge API health: `http://127.0.0.1:8001/local/health`

If you connect a frontend dev server later, open it in the Pi browser as well.

### 5. Demo the main flows

Use these flows during the demo:

- Show the fleet overview of pools and online/offline status
- Open a pool detail view and review alerts
- Trigger a local manual override from the edge service
- Submit a hosted command and show that safety/offline policy is enforced
- Disconnect the Pi from the network and show that local automation still runs

## What To Show

A good demo should prove the following:

- Local control still works when the network drops
- Unsafe commands are blocked with a visible reason
- The dashboard can be opened on the Pi itself
- Operators can monitor multiple pools from a single view
- Reconnect behavior preserves telemetry without duplicate events

## Troubleshooting

- If the Pi cannot open the service, confirm the app is bound to `0.0.0.0`.
- If a browser cannot reach the Pi, verify the LAN IP address.
- If a command is rejected, check whether the pool is offline or a sensor is stale.
- If tests fail, confirm the virtual environment is active and the editable installs are present.
