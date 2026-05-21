import paho.mqtt.client as paho
import sys

def on_publish(client, userdata, result):
    print(f"Data published: {result}")
    pass

def main():
    if len(sys.argv) != 5:
        # ... (keeping your print statements for brevity)
        sys.exit(1)

    broker = sys.argv[1]
    port = int(sys.argv[2])
    topic = sys.argv[3]
    message = sys.argv[4]

    # FIX: Added paho.CallbackAPIVersion.VERSION1
    client = paho.Client(paho.CallbackAPIVersion.VERSION1, "hame-mqtt-publish-example-client")
    client.on_publish = on_publish

    try:
        client.connect(broker, port)
        # It's good practice to run a loop or wait for the publish to complete
        # but for a quick script, this works:
        client.publish(topic, message)
        print(f"Message '{message}' published to topic '{topic}'")
    except Exception as e:
        print(f"Failed to publish message: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()