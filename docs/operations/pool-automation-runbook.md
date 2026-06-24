# Pool Automation Runbook

## Chlorine Safety and Recovery

- Stale chlorine readings older than 300 seconds must block pump activation.
- Manual override is allowed only when the reading quality is valid and sensor status is active.
- If GPIO pin conflicts are detected during restart, disable affected mappings and log the conflict.
- To recover from a chlorine pump fault, verify the GPIO pin, inspect the edge queue, and clear manual override state.
- To tune stale timeout, update `stale_timeout_seconds` in the chlorine sensor configuration and restart the edge controller.

## Safety Fallback
- If stale or missing sensor input is detected, block actuator-affecting commands.
- Raise a critical safety alert and require operator acknowledgement before retry.

## Offline Operations
- Continue evaluating local rules on edge while cloud is unavailable.
- Buffer telemetry and audit-like events into local queue for replay on reconnect.

## Reconciliation
- Replay queued events in deterministic order with de-duplication keys.
- Verify hosted status returns online and queue depth drains to zero.
