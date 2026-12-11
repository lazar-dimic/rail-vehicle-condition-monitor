
import csv
import json
import random
import time

from datetime import datetime
from pathlib import Path


# ==========================================
# CONFIGURATION
# ==========================================

DEVICE_ID = "ESP32-DEMO-01"

WARNING_TEMP_C = 35.0
SAMPLE_INTERVAL = 1.0

CSV_FILE = Path(__file__).with_name("simulated_telemetry.csv")


# ==========================================
# STATE MACHINE
# ==========================================

def evaluate_state(
    temperature_c,
    sensor_ok,
    doors_closed,
    motor_requested
):
    """
    Determines the operating state of the vehicle subsystem.
    """

    if not sensor_ok:
        state = "FAULT"
        reason = "SENSOR_ERROR"

    elif temperature_c is None:
        state = "FAULT"
        reason = "MISSING_TEMPERATURE"

    elif temperature_c >= WARNING_TEMP_C:
        state = "WARNING"
        reason = "HIGH_TEMPERATURE"

    elif not doors_closed:
        state = "READY"
        reason = "DOORS_OPEN"

    elif motor_requested:
        state = "RUNNING"
        reason = "NORMAL"

    else:
        state = "READY"
        reason = "IDLE"

    # Demonstration interlock:
    # The motor is not permitted to run if the sensor
    # is faulty or the simulated doors are open.
    motor_enabled = (
        motor_requested
        and doors_closed
        and sensor_ok
        and temperature_c is not None
    )

    return state, reason, motor_enabled


# ==========================================
# SENSOR SIMULATION
# ==========================================

def generate_sensor_data(sample_number):

    phase = sample_number % 24

    # Scenario 1: Normal operation
    if phase < 6:

        temperature = 25.0 + random.uniform(-0.5, 0.5)

        sensor_ok = True
        doors_closed = True
        motor_requested = True

    # Scenario 2: High temperature
    elif phase < 12:

        temperature = 38.0 + random.uniform(-0.5, 0.5)

        sensor_ok = True
        doors_closed = True
        motor_requested = True

    # Scenario 3: Simulated open doors
    elif phase < 18:

        temperature = 27.0 + random.uniform(-0.5, 0.5)

        sensor_ok = True
        doors_closed = False
        motor_requested = True

    # Scenario 4: Sensor failure
    else:

        temperature = None

        sensor_ok = False
        doors_closed = True
        motor_requested = True

    return (
        temperature,
        sensor_ok,
        doors_closed,
        motor_requested
    )


# ==========================================
# TELEMETRY GENERATION
# ==========================================

def generate_telemetry(sample_number):

    (
        temperature,
        sensor_ok,
        doors_closed,
        motor_requested
    ) = generate_sensor_data(sample_number)

    state, reason, motor_enabled = evaluate_state(
        temperature,
        sensor_ok,
        doors_closed,
        motor_requested
    )

    telemetry = {

        "device_id": DEVICE_ID,

        "timestamp": datetime.now().astimezone().isoformat(),

        "sequence": sample_number,

        "source": "SIMULATION",

        "temperature_c": (
            round(temperature, 2)
            if temperature is not None
            else None
        ),

        "sensor_ok": sensor_ok,

        "doors_closed": doors_closed,

        "motor_requested": motor_requested,

        "motor_enabled": motor_enabled,

        "state": state,

        "reason": reason
    }

    return telemetry


# ==========================================
# MAIN PROGRAM
# ==========================================

def main():

    print("RAIL VEHICLE CONDITION MONITOR")
    print("SIMULATOR STARTED")
    print("Press CTRL+C to stop.\n")

    fieldnames = [
        "device_id",
        "timestamp",
        "sequence",
        "temperature_c",
        "sensor_ok",
        "doors_closed",
        "motor_requested",
        "motor_enabled",
        "state",
        "reason"
    ]

    sample_number = 0

    try:

        with CSV_FILE.open(
            "w",
            newline="",
            encoding="utf-8"
        ) as csv_file:

            writer = csv.DictWriter(
                csv_file,
                fieldnames=fieldnames
            )

            writer.writeheader()

            while True:

                telemetry = generate_telemetry(
                    sample_number
                )

                # Display JSON telemetry
                print(json.dumps(telemetry))

                # Save measurement to CSV
                writer.writerow({
                    key: value
                    for key, value in telemetry.items()
                    if key != "source"
                })

                csv_file.flush()

                sample_number += 1

                time.sleep(SAMPLE_INTERVAL)

    except KeyboardInterrupt:

        print("\nSIMULATOR STOPPED")

        print(f"Data saved to: {CSV_FILE}")


if __name__ == "__main__":
    main()
