# Quickstart: Chlorine Threshold Control

## Prerequisites
- Python 3.11
- Raspberry Pi OS on the target device or a local simulator that can emulate GPIO
- The existing pool automation repository
- Access to the dashboard and local controller

## Scenario 1: View Chlorine Level in the UI
1. Configure a pool with a chlorine sensor on a GPIO input pin.
2. Start the edge controller and report a chlorine reading.
3. Open the pool detail page in the dashboard.
4. Confirm the chlorine level is visible and matches the latest reading.

Expected outcomes:
- The chlorine reading is visible to the operator.
- A missing sensor is shown as unavailable instead of a fake value.

## Scenario 2: Trigger the Chlorine Pump at Threshold
1. Configure a chlorine pump on a GPIO output pin.
2. Set a chlorine threshold in the pool configuration.
3. Simulate chlorine readings below the threshold.
4. Confirm the pump turns on locally.
5. Raise the reading above the threshold and confirm the pump no longer needs activation.

Expected outcomes:
- The pump responds to the threshold rule.
- Activation remains local to the Raspberry Pi.

## Scenario 3: Safe-State Behavior for Bad Readings
1. Simulate a stale chlorine sensor reading.
2. Evaluate the threshold rule.
3. Confirm the pump does not activate.
4. Review the alert generated for the operator.

Expected outcomes:
- Unsafe readings prevent automatic dosing.
- Operators receive a visible alert.

## Scenario 4: GPIO Mapping Recovery After Restart
1. Save GPIO mappings for the chlorine sensor and pump.
2. Restart the controller.
3. Confirm the mappings are restored.
4. Confirm the chlorine reading and threshold rule still function.

Expected outcomes:
- GPIO mappings persist across restart.
- The chlorine control workflow remains operational.

## Scenario 5: Offline Operation
1. Disconnect the Raspberry Pi from the network.
2. Continue reporting chlorine readings.
3. Re-evaluate the threshold rule.
4. Confirm the pump still follows local logic.

Expected outcomes:
- Chlorine monitoring continues locally.
- Automatic dosing does not depend on cloud connectivity.
