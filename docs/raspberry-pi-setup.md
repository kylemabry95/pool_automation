# Raspberry Pi Setup

This page describes the minimum setup for running the system on a Raspberry Pi.

## Recommended Hardware

- Raspberry Pi 4 or later
- Raspberry Pi OS 64-bit
- Reliable power supply
- Network access for dashboard and cloud connectivity
- Optional connected display and keyboard for local demos

## Setup Steps

1. Install Raspberry Pi OS 64-bit.
2. Clone the repository onto the Pi.
3. Create and activate the virtual environment.
4. Install the editable Python packages.
5. Start the edge service with `--host 0.0.0.0`.
6. Optionally start the cloud service on the Pi or point to a reachable cloud instance.
7. Open the dashboard or API endpoints from the Pi browser.

If you are setting up chlorine hardware, reserve separate BCM pins for the chlorine sensor and chlorine pump and confirm they are saved in the controller configuration.

## Demo Access

The key demo requirement is that the application must be reachable from the Pi itself. That is satisfied by binding services to `0.0.0.0` and using the Pi browser to load the service URLs.

Example local URLs:

- `http://127.0.0.1:8000/health`
- `http://127.0.0.1:8001/local/health`
