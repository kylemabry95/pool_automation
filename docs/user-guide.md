# User Guide

## Operator Roles

- **Owner**: full control within assigned tenant or pool scope
- **Operator**: can manage pools and submit commands in assigned scope
- **Viewer**: read-only access to assigned scope

## Main Views

### Fleet Overview

Use the fleet overview to see all pools you can access, along with online/offline state.

### Pool Detail

Use the pool detail page to inspect alerts, review state, and confirm command outcomes.

For chlorine-enabled pools, the pool detail view also shows the latest chlorine reading, reading quality, and pump automation state.

## Common Tasks

### View a pool

Open the dashboard and select a pool from the list.

### Register a component

Register heaters, pumps, valves, lights, chlorinators, or sensors through the component workflow.

### Submit a command

Submit a hosted command only when the pool is online and the command is allowed by policy.

### Handle an alert

If a safety alert appears, review the sensor or component state before retrying any actuator command.

Chlorine safety alerts can indicate stale, invalid, or missing readings that block automatic dosing.

## Offline Behavior

If the edge controller is offline:

- Read-only visibility still works
- State-changing hosted commands are rejected
- Local automation continues on the Raspberry Pi
