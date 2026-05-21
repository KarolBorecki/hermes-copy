import paho.mqtt.client as mqtt
import datetime
import sys
import re
import os
import argparse

# ANSI colors
COLOR_RESET = "\033[0m"
COLOR_INFO = "\033[0m\033[92m"     # Green
COLOR_WARN = "\033[0m\033[93m"     # Yellow
COLOR_ERROR = "\033[0m\033[91m"    # Red
COLOR_SENSOR = "\033[0m\033[96m"   # Cyan
COLOR_CONTROL = "\033[0m\033[95m"  # Magenta
COLOR_SERVER = "\033[0m\033[94m"   # Blue
COLOR_ROCKET = "\033[0m\033[91m"   # Red

BROKER_HOST = "10.10.1.1"
BROKER_PORT = 1883

# --- CONFIG ---

DEVICES = [
    {"name": "sensor-box", "type": "box"},
    {"name": "control-box", "type": "box"},
    {"name": "server-box", "type": "box"},
    {"name": "server-box", "type": "device"},
    {"name": "servo-controller-3", "type": "device"},
    {"name": "twr2", "type": "rocket"},
]

LOG_TOPICS = [
    (f"/{dev['type']}/{dev['name']}/log", 0) for dev in DEVICES
]

MANAGEMENT_TOPICS = [
    ("/box/control-box/reset", 0),
    ("/box/control-box/status", 0),
    ("/box/control-box/ping", 0),
    ("/box/control-box/buzz", 0),
    ("/box/control-box/relay", 0),
    ("/box/control-box/pyro", 0),
    ("/box/control-box/sequence", 0),
    ("/box/control-box/mngmnt", 0),
    ("/box/sensor-box/reset", 0),
    ("/box/sensor-box/status", 0),
    ("/box/sensor-box/ping", 0),
    ("/box/sensor-box/buzz", 0),
    ("/box/base-box/reset", 0),
    ("/box/base-box/status", 0),
    ("/box/base-box/ping", 0),
    ("/box/base-box/buzz", 0),
    ("/box/server-box/reset", 0),
    ("/box/server-box/status", 0),
    ("/box/server-box/ping", 0),
    ("/box/server-box/buzz", 0),
    ("/box/server-box/time", 0),
    ("/box/server-box/request_time", 0),
    ("/device/servo-controler-3/servo1", 0),
    ("/device/servo-controler-3/servo2", 0),
    ("/device/servo-controler-3/status", 0),
    ("/rocket/twr2/commands", 0),
    ("/rocket/twr2/status", 0),
]

DEVICE_COLORS = {
    "sensor-box": COLOR_SENSOR,
    "control-box": COLOR_CONTROL,
    "server-box": COLOR_SERVER,
    "servo-controller-3": COLOR_CONTROL,
    "twr2": COLOR_ROCKET,
}

# --- LOGGING ---

LOG_FOLDER_BASE = "logs"
timestamp_dir = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
LOG_FOLDER = os.path.join(LOG_FOLDER_BASE, timestamp_dir)
os.makedirs(LOG_FOLDER, exist_ok=True)


def colorize_log(payload, device_color):
    """Apply color to log level and message separately."""
    level_match = re.match(r"^\[(INFO|WARN|ERROR)\]\s*(.*)", payload)
    if not level_match:
        return f"{device_color}{payload}{COLOR_RESET}"

    level, message = level_match.groups()
    if level == "INFO":
        level_color = COLOR_INFO
    elif level == "WARN":
        level_color = COLOR_WARN
    else:
        level_color = COLOR_ERROR

    return f"{level_color}[{level}]{COLOR_RESET} {device_color}{message}{COLOR_RESET}"


def log_to_file(device_name, payload, timestamp):
    """Append log line to device-specific file (no colors)."""
    file_path = os.path.join(LOG_FOLDER, f"{device_name}.log")
    with open(file_path, "a") as f:
        f.write(f"[{timestamp}] [{device_name}] {payload}\n")


# --- MQTT HANDLERS ---

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"[INFO] Connected to MQTT broker at {BROKER_HOST}:{BROKER_PORT}")
        print("[INFO] Subscribing to topics:")

        for topic, _ in userdata["topics"]:
            print(f"  {topic}")
        client.subscribe(userdata["topics"])

    else:
        print(f"[ERROR] Connection failed with code {rc}")
        sys.exit(1)


def on_message(client, userdata, message):
    topic_parts = message.topic.split("/")
    device_name = topic_parts[2] if len(topic_parts) >= 3 else "unknown"
    payload = message.payload.decode("utf-8")
    device_color = DEVICE_COLORS.get(device_name, COLOR_RESET)
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S:%f")

    colored_payload = colorize_log(payload, device_color)
    print(f"[{timestamp}] [{device_name}] {colored_payload}")

    log_to_file(device_name, payload, timestamp)


# --- MAIN ---

def main():
    global BROKER_HOST, BROKER_PORT

    parser = argparse.ArgumentParser(description="MQTT log/management subscriber")
    parser.add_argument(
        "--mode",
        choices=["logs", "management", "both"],
        default="logs",
        help="Which topics to subscribe to (default: logs)",
    )
    args = parser.parse_args()

    if args.mode == "logs":
        topics = LOG_TOPICS
    elif args.mode == "management":
        topics = MANAGEMENT_TOPICS
    else:
        topics = LOG_TOPICS + MANAGEMENT_TOPICS

    # Ask user for host and port, use defaults if empty
    host_input = input(f"Enter MQTT broker host [{BROKER_HOST}]: ").strip()
    if host_input:
        BROKER_HOST = host_input

    port_input = input(f"Enter MQTT broker port [{BROKER_PORT}]: ").strip()
    if port_input:
        try:
            BROKER_PORT = int(port_input)
        except ValueError:
            print(f"[WARN] Invalid port '{port_input}', using default {BROKER_PORT}")

    client = mqtt.Client(userdata={"topics": topics})
    client.on_connect = on_connect
    client.on_message = on_message

    try:
        client.connect(BROKER_HOST, BROKER_PORT, keepalive=60)
        print(f"[INFO] Logs are saved in folder: {LOG_FOLDER}")
        print(f"[INFO] Subscribing mode: {args.mode}")
        print(f"[INFO] Waiting for messages... Press Ctrl+C to exit.")
        client.loop_forever()
    except KeyboardInterrupt:
        print("\n[INFO] Exiting...")
    except Exception as e:
        print(f"[ERROR] Could not connect to MQTT at {BROKER_HOST}:{BROKER_PORT}: {e}")


if __name__ == "__main__":
    main()
