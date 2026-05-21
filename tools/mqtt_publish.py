import paho.mqtt.client as paho
import sys


def on_publish(client, userdata, result):
    print(f"Data published: {result}")
    pass


def main():
    if len(sys.argv) != 5:
        print("Usage: python3 mqtt_publish.py <ip> <port> <topic> <message>")
        print('Example:       python3 mqtt_publish.py 10.10.1.1 1883 /box/control-box/ping "empty"')
        print('Example:       python3 mqtt_publish.py 10.10.1.1 1883 /box/control-box/status "empty"')
        print('Example:       python3 mqtt_publish.py 10.10.1.1 1883 /box/control-box/relay "vl1 1"')
        print('Example:       python3 mqtt_publish.py 10.10.1.1 1883 /box/control-box/relay "vc4 0"')
        print(
            'Example:       python3 mqtt_publish.py 10.10.1.1 1883 /box/control-box/pyro "pr1 0"'
        )
        print(
            'Example:       python3 mqtt_publish.py 10.10.1.1 1883 /box/control-box/sequence "set pr1-1 1000 vl1-1 5000 pr1-0 vl1-0"'
        )
        print(
            'Example:       python3 mqtt_publish.py 10.10.1.1 1883 /box/control-box/sequence "set pr1-1 2000 pr2-1 3000 pr1-0 pr2-0"'
        )
        print(
            'Example:       python3 mqtt_publish.py 10.10.1.1 1883 /box/control-box/sequence "start"'
        )
        print('Example:       python3 mqtt_publish.py 10.10.1.1 1883 /box/sensor-box/ping "empty"')
        print('Example:       python3 mqtt_publish.py 10.10.1.1 1883 /box/sensor-box/buzz "empty"')
        print('Example:       python3 mqtt_publish.py 10.10.1.1 1883 /box/sensor-box/status "empty"')
        print(
            'Example:       python3 mqtt_publish.py 10.10.1.1 1883 /devices/servo-controller-3/servo1 "90"'
        )
        print(
            'Example:       python3 mqtt_publish.py 10.10.1.1 1883 /devices/servo-controller-3/servo2 "0"'
        )
        sys.exit(1)

    broker = sys.argv[1]
    port = int(sys.argv[2])
    topic = sys.argv[3]
    message = sys.argv[4]

    client = paho.Client("hame-mqtt-publish-example-client")
    client.on_publish = on_publish

    try:
        client.connect(broker, port)
        client.publish(topic, message)
        print(f"Message '{message}' published to topic '{topic}'")
    except Exception as e:
        print(f"Failed to publish message: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
