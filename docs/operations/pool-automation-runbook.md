# Pool Automation Runbook

## Safety Fallback
- If stale or missing sensor input is detected, block actuator-affecting commands.
- Raise a critical safety alert and require operator acknowledgement before retry.

## Offline Operations
- Continue evaluating local rules on edge while cloud is unavailable.
- Buffer telemetry and audit-like events into local queue for replay on reconnect.

## Reconciliation
- Replay queued events in deterministic order with de-duplication keys.
- Verify hosted status returns online and queue depth drains to zero.
