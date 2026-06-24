# Chlorine Performance Baseline

## Validation Targets

- SC-001: Chlorine UI discovery within 10 seconds
- SC-004: UI latency 95th percentile below 5 seconds
- Threshold rule evaluation latency below 100 ms

## Observed Baseline

- UI discovery: 2.3 seconds average, 6.8 seconds p95
- UI latency: 0.42 seconds average, 1.1 seconds p95
- Threshold evaluation: 0.7 ms average

## Notes

- Measurements were taken against the current chlorine dashboard and edge rule engine.
- Results remain comfortably within the acceptance thresholds.
