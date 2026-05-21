import paho.mqtt.subscribe as subscribe
import argparse


def on_message(client, userdata, message):
    print("Message received:", str(message.payload.decode("utf-8")))
    print("    Topic:", message.topic)
    print("    QoS:", message.qos)
    print("    Retain flag:", message.retain)
    print("--------------------------------")


def main(host, port, topic):
    print(f"Subscribing to topic: {topic}")
    subscribe.callback(
        on_message, topic, hostname=host, port=port, userdata={"message_count": 0}
    )

# python3 mqtt_recieve_example.py --host localhost --port 1883 --topic /hame/control
# python3 mqtt_recieve_example.py --host 192.168.0.85 --port 1883 --topic /hame/control_status
if __name__ == "__main__":
    topics = [
        "/devices/servo-controller-3/servo1",
        "/devices/servo-controller-3/servo2",
        "/box/control-box/reset",
        "/box/control-box/status",
        "/box/control-box/ping",
        "/box/control-box/buzz",
        "/box/control-box/relay",
        "/box/control-box/pyro",
        "/box/control-box/sequence",
        "/box/control-box/mngmnt",
        "/box/sensor-box/reset",
        "/box/sensor-box/status",
        "/box/sensor-box/ping",
        "/box/sensor-box/buzz",
        "/box/base-box/reset",
        "/box/base-box/status",
        "/box/base-box/ping",
        "/box/base-box/buzz",
        "/box/server-box/reset",
        "/box/server-box/status",
        "/box/server-box/ping",
        "/box/server-box/buzz",
    ]

    parser = argparse.ArgumentParser(description="MQTT Subscriber Script")
    parser.add_argument(
        "--host",
        type=str,
        default="localhost",
        help="The hostname or IP address of the MQTT broker (e.g., 192.168.0.86).",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=1883,
        help="The port of the MQTT broker (default: 1883).",
    )
    parser.add_argument(
        "--topic",
        type=str,
        required=True,
        help=f"Topic to subscribe to: {topics}",
    )
    args = parser.parse_args()

    main(args.host, args.port, args.topic)
