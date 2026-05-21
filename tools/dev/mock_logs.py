import random
import re
import sys
import time

import paho.mqtt.client as mqtt
from paho.mqtt.enums import CallbackAPIVersion

# --- Configuration ---
LOG_TOPICS = {
    "sensor": "/box/sensor-box/log",
    "control": "/box/control-box/log",
    "base": "/box/base-box/log",
    "server": "/box/server-box/log",
    "servo": "/device/servo-controler-3/log",
    "twr2": "/rocket/twr2/log",
}

CONFIG_TOPICS = [
    "/box/sensor-box/config",
    "/box/control-box/relay",
    "/box/control-box/pyro",
    "/box/control-box/sequence",
    "/device/servo-controler-3/command",
    "/device/servo-controler-3/config",
    "/rocket/twr2/commands",
]

STATUS_TOPICS = [
    "/box/control-box/status",
    "/box/sensor-box/status",
    "/rocket/twr2/status",
]

TWR2_SERVO_HARDCODED_ON = 134
TWR2_SERVO_HARDCODED_OFF = 23

# --- State Mock ---
# Sensor State (Using 1/0 instead of ON/OFF for easier regex parsing)
sensor_state = {
    "frequency": "0",
    "sensors": {f"s{i}": {"state": 0, "a": "1.0", "b": "0.0"} for i in range(1, 15)},
    "thermocouples": {
        f"t{i}": {"state": 0, "a": "1.0", "b": "0.0", "delay": "0"} for i in range(1, 4)
    },
}

# Control State
control_state = {
    "valves": {f"vl{i}": 0 for i in range(1, 9)},
    "pyros": {f"pr{i}": 0 for i in range(1, 5)},
}

# TWR2 State - dynamically mapped to mirror your React mapConfig names and types
twr2_state = {
    "vent": {"type": "coil", "state": 0},
    "servo": {
        "type": "servo",
        "state": 0,
        "pos": TWR2_SERVO_HARDCODED_OFF,
        "open": TWR2_SERVO_HARDCODED_ON,
        "closed": TWR2_SERVO_HARDCODED_OFF,
    },
    "mityczny": {
        "type": "servo",
        "state": 0,
        "pos": TWR2_SERVO_HARDCODED_OFF,
        "open": TWR2_SERVO_HARDCODED_ON,
        "closed": TWR2_SERVO_HARDCODED_OFF,
    },
}


# --- Helpers ---
def map_state(val):
    # Returns integer 1 or 0 instead of "ON" / "OFF" string
    return 1 if str(val) in ["1", "ON"] else 0


# --- Callbacks ---
def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        topics_to_subscribe = CONFIG_TOPICS + STATUS_TOPICS
        print(f"Connected. Subscribing to {len(topics_to_subscribe)} topics...")
        for topic in topics_to_subscribe:
            client.subscribe(topic)
    else:
        print(f"Connection failed: {reason_code}")


def on_message(client, userdata, msg):
    payload = msg.payload.decode().strip()
    topic = msg.topic
    print(f"📩 CMD/REQ: {topic} -> {payload}")

    responses = []

    # ==========================================
    # 1. STATUS REQUESTS (Dump internal state)
    # ==========================================
    if topic in STATUS_TOPICS and payload == "update":
        # A. Sensor Box Status
        if topic == "/box/sensor-box/status":
            tl = LOG_TOPICS["sensor"]
            responses.append((tl, f"frequency: {sensor_state['frequency']} Hz"))

            for key, data in sensor_state["sensors"].items():
                responses.append((tl, f"{key} {data['state']}"))
                responses.append((tl, f"{key} a={data['a']} b={data['b']}"))

            for key, data in sensor_state["thermocouples"].items():
                responses.append((tl, f"{key} {data['state']}"))
                responses.append(
                    (tl, f"{key} a={data['a']} b={data['b']} delay={data['delay']}")
                )

        # B. Control Box Status
        elif topic == "/box/control-box/status":
            tl = LOG_TOPICS["control"]
            for key, state in control_state["valves"].items():
                responses.append((tl, f"{key} {state}"))
            for key, state in control_state["pyros"].items():
                responses.append((tl, f"{key} {state}"))

        # C. TWR2 Status - Handled dynamically by config type
        elif topic == "/rocket/twr2/status":
            tl = LOG_TOPICS["twr2"]
            for name, dev in twr2_state.items():
                if dev["type"] in ["coil", "pyro"]:
                    responses.append((tl, f"{name} {dev['state']}"))
                elif dev["type"] == "servo":
                    # Output the bounds and the current state dynamically
                    responses.append((tl, f"{name} o={dev['open']} c={dev['closed']}"))
                    responses.append((tl, f"{name} {dev['state']} {dev['pos']}"))

    # ==========================================
    # 2. CONFIG / COMMAND REQUESTS (Update state)
    # ==========================================

    # A. Sensor Box Logic
    elif topic == "/box/sensor-box/config":
        tl = LOG_TOPICS["sensor"]
        if payload.startswith("freq "):
            val = payload.split(" ")[1]
            sensor_state["frequency"] = val
            responses.append((tl, f"frequency: {val} Hz"))

        # State update (ON/OFF or 1/0)
        elif re.match(r"([st])(\d+)\s([01])", payload):
            m = re.match(r"([st])(\d+)\s([01])", payload)
            prefix, num, st_val = m.groups()
            state_int = map_state(st_val)
            key = f"{prefix}{num}"

            if prefix == "s" and key in sensor_state["sensors"]:
                sensor_state["sensors"][key]["state"] = state_int
            elif prefix == "t" and key in sensor_state["thermocouples"]:
                sensor_state["thermocouples"][key]["state"] = state_int

            responses.append((tl, f"{key} {state_int}"))

        # Calibration & Delay update
        elif re.match(
            r"([st])(\d+)\s+a=([\d.-]+)\s+b=([\d.-]+)(?:\s+delay=(\d+))?", payload
        ):
            m = re.match(
                r"([st])(\d+)\s+a=([\d.-]+)\s+b=([\d.-]+)(?:\s+delay=(\d+))?", payload
            )
            prefix, num, a, b, delay = m.groups()
            key = f"{prefix}{num}"

            if prefix == "s" and key in sensor_state["sensors"]:
                sensor_state["sensors"][key]["a"] = a
                sensor_state["sensors"][key]["b"] = b
                responses.append((tl, f"{key} a={a} b={b}"))

            elif prefix == "t" and key in sensor_state["thermocouples"]:
                sensor_state["thermocouples"][key]["a"] = a
                sensor_state["thermocouples"][key]["b"] = b
                if delay:
                    sensor_state["thermocouples"][key]["delay"] = delay
                responses.append(
                    (
                        tl,
                        f"{key} a={a} b={b} delay={sensor_state['thermocouples'][key]['delay']}",
                    )
                )

    # B. Control Box Logic
    elif topic in ["/box/control-box/relay", "/box/control-box/pyro"]:
        tl = LOG_TOPICS["control"]
        m = re.match(r"(vl|cl|pr)(\d+)\s([01])", payload)
        if m:
            prefix, num, st_val = m.groups()
            state_int = map_state(st_val)
            key = f"{prefix}{num}"

            if prefix in ["vl", "cl"]:
                control_state["valves"][key] = state_int
            elif prefix == "pr":
                control_state["pyros"][key] = state_int

            responses.append((tl, f"{key} {state_int}"))

    # C. Servo Logic (Standalone Servo-controller-3)
    elif topic.startswith("/device/servo-controler-3/command"):
        tl = LOG_TOPICS["servo"]
        parts = payload.split(" ")

        # Ensure we have at least "name" and "value"
        if len(parts) >= 2:
            name = parts[0]
            val = parts[1]
            if len(parts) >= 3:
                valAngle = parts[2]
                if valAngle.isdigit():
                    angle = int(valAngle)
                    # Determine state: 1=open(180), 0=closed(0), 2=other
                    state = "1" if angle == 180 else ("0" if angle == 0 else "2")
                    # Matches: <config.name> <state> <angle>
                    responses.append((tl, f"{name} {state} {angle}"))

            # 1. Handle configuration format: "name o=180 c=0"
            elif "o=" in payload and "c=" in payload:
                # Extract o=X and c=Y to pass back to the log
                # This matches: <config.name> o=<angle open> c=<angle closed>
                responses.append((tl, f"{payload}"))

            # 2. Handle binary state command: "name 1" or "name 0"
            elif val in ["1", "0"]:
                state = val
                angle = 120 if state == "1" else 32
                # Matches: <config.name> <state> <angle>
                responses.append((tl, f"{name} {state} {angle}"))

    # D. Umbillical (Twardowsky 2) Logic - Handled dynamically
    elif topic == "/rocket/twr2/commands":
        tl = LOG_TOPICS["twr2"]
        parts = payload.split(" ")

        if len(parts) >= 2:
            name = parts[0]
            val = parts[1]

            if name in twr2_state:
                dev = twr2_state[name]

                if dev["type"] in ["coil", "pyro"]:
                    dev["state"] = map_state(val)
                    responses.append((tl, f"{name} {dev['state']}"))

                elif dev["type"] == "servo":
                    if val in ["1", "0", "ON", "OFF"]:
                        dev["state"] = map_state(val)
                        dev["pos"] = dev["open"] if dev["state"] == 1 else dev["closed"]
                        responses.append((tl, f"{name} {dev['state']} {dev['pos']}"))

                    elif val.isdigit():
                        dev["pos"] = int(val)
                        # Derive state dynamically based on if it matches boundaries exactly
                        dev["state"] = (
                            1
                            if dev["pos"] == dev["open"]
                            else (0 if dev["pos"] == dev["closed"] else 2)
                        )
                        responses.append((tl, f"{name} {dev['state']} {dev['pos']}"))

    # E. Sequence Logic
    elif topic == "/box/control-box/sequence":
        tl = LOG_TOPICS["control"]
        if payload == "start":
            responses.append((tl, "sequence STARTED"))
        elif payload.startswith("set"):
            responses.append((tl, f"sequence ACK: {payload}"))

    # --- Send the Responses ---
    for target_log, line in responses:
        splitted = line.split()
        print(splitted)
        client.publish(target_log, f"[INFO] {line}")
        print(f"📤 LOG: {target_log} <- {line}")


def main():
    if len(sys.argv) != 3:
        print("Usage: python3 mock_logs.py <broker_ip> <port>")
        sys.exit(1)

    broker, port = sys.argv[1], int(sys.argv[2])
    client = mqtt.Client(callback_api_version=CallbackAPIVersion.VERSION2)
    client.on_connect = on_connect
    client.on_message = on_message

    try:
        client.connect(broker, port)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

    client.loop_start()
    try:
        while True:
            # Heartbeat tylko na twr2 dla testów
            client.publish(
                LOG_TOPICS["twr2"],
                f"[INFO] TWR2 System Heartbeat {random.randint(10, 99)}",
            )
            time.sleep(15)
    except KeyboardInterrupt:
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()
