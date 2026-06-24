# Architecture Overview

## System Summary

Pool Automation Kit uses an edge-first architecture:

- The Raspberry Pi edge controller runs the safety-critical automation logic locally.
- The cloud services host the multi-pool APIs, audit trail, and telemetry index.
- The frontend dashboard displays fleet health, component state, alerts, and remote command status.
- Shared schemas keep command and telemetry formats consistent across layers.

Chlorine threshold control extends this architecture with chlorine sensor visibility, local pump automation, and GPIO hardware mapping on the edge controller.

## Major Components

### Edge

The edge layer handles:

- Pool profiles
- Component registration and capability checks
- Local schedules and condition rules
- Safety interlocks and command blocking
- Offline queueing and replay
- Local status reporting

### Cloud

The cloud layer handles:

- Multi-tenant visibility
- RBAC enforcement
- Pool status aggregation
- Audit records
- Rejected-command logging
- Telemetry retention support

For chlorine pools, the cloud API also exposes chlorine status, threshold updates, and manual override controls.

### Frontend

The frontend layer handles:

- Fleet overview
- Pool detail pages
- Alerts display
- Operator command workflows

## Data Flow

1. The edge controller evaluates local automation.
2. Sensor and command events are written as structured telemetry.
3. The cloud ingests events when connectivity is available.
4. The frontend queries cloud APIs for fleet and pool views.
5. Remote commands are validated by cloud policy and edge safety policy.

## Safety Model

Safety always comes first:

- Local safety interlocks override remote commands.
- Emergency stop has the highest priority.
- Hosted commands are rejected while the edge is offline.
- Sensor invalidity blocks actuator-affecting actions.

## Offline Model

The edge controller is designed to keep operating without continuous internet access:

- Rules continue to run locally.
- Telemetry and audit-like events are buffered.
- Reconnect replay uses de-duplication keys.
- Safe state is preserved during errors and restarts.

## Viewing From A Raspberry Pi

The services bind to `0.0.0.0`, which means the Pi browser can open them directly using `localhost` or the Pi's LAN IP address. This is what makes the system demoable on-device.
