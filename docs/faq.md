# FAQ

## Can I demo this on a Raspberry Pi?

Yes. The edge and cloud services can bind to `0.0.0.0`, which makes them accessible from the Pi browser and from other devices on the same LAN.

## Does the system keep working without the cloud?

Yes. The edge controller keeps automation running locally and buffers telemetry for replay.

## What happens if a command is unsafe?

Unsafe commands are blocked, logged, and surfaced as alerts.

## What happens if the edge controller is offline?

Hosted state-changing commands are rejected, but read-only status remains available.

Chlorine dosing continues locally at the edge when the controller has a fresh valid reading and persisted GPIO mappings, even if the cloud is offline.

## Can I automate chlorine dosing safely?

Yes. Automatic dosing is blocked when readings are stale, invalid, or missing, and manual override follows the same safety gate.

## Where do I start?

Read [Getting Started](getting-started.md) and then run the [Raspberry Pi Demo Guide](raspberry-pi-demo.md).
