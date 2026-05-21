import time
import paho.mqtt.client as mqtt

BROKER = "10.10.1.1"  # Change if needed
PORT = 1883
TOPIC = "/box/sensor-box/ping"
MESSAGE = "ping"
INTERVAL = 0.5  # seconds between pings

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"[INFO] Connected to {BROKER}:{PORT}")
    else:
        print(f"[ERROR] Connection failed, code: {rc}")

def on_publish(client, userdata, mid):
    print(f"[INFO] Ping sent to {TOPIC}")

def main():
    client = mqtt.Client("hermes-ping-loop")
    client.on_connect = on_connect
    client.on_publish = on_publish

    try:
        client.connect(BROKER, PORT)
    except Exception as e:
        print(f"[ERROR] Failed to connect to broker: {e}")
        return

    client.loop_start()  # run network loop in background

    print(f"[INFO] Starting ping loop: topic={TOPIC}, interval={INTERVAL}s")
    try:
        while True:
            client.publish(TOPIC, MESSAGE)
            time.sleep(INTERVAL)
    except KeyboardInterrupt:
        print("\n[INFO] Stopping ping loop...")
    finally:
        client.loop_stop()
        client.disconnect()

if __name__ == "__main__":
    main()
