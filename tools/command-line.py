import tkinter as tk
from tkinter import ttk
import paho.mqtt.client as mqtt

# -------------------------
# Defaults
# -------------------------
BROKER_DEFAULT = "10.10.1.1"
PORT_DEFAULT = 1883

DEVICES = ["server-box", "sensor-box", "control-box"]
COMMON_TOPICS = ["reset", "status", "buzz", "ping"]
CONTROL_TOPICS = ["relay", "pyro"]
MGMT_ACTIONS = ["all_on", "all_off", "seq"]
SEQUENCE_ACTIONS = ["set", "start"]

# -------------------------
# Device colors
# -------------------------
DEVICE_ACCENTS = {
    "sensor-box":  "#00B5D8",  # teal cyan (modern cyan)
    "control-box": "#D946EF",  # orchid/purple (vivid but softer than pure magenta)
    "server-box":  "#3B82F6",  # bright indigo blue
}

# -------------------------
# General colors
# -------------------------
ACCENT = "#A10015"
BG_COLOR = "#333333"
FG_COLOR = "#FFFFFF"

# -------------------------
# MQTT client setup
# -------------------------
client = mqtt.Client("hermes-mqtt-command")

def on_publish(client, userdata, result):
    print(f"[INFO] Published (rc={result})")

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        status_var.set(f"Connected to {client._host}:{client._port}")
        status_label.config(fg="green")
    else:
        status_var.set(f"Connection failed (rc={rc})")
        status_label.config(fg="red")

def on_disconnect(client, userdata, rc):
    status_var.set("Disconnected")
    status_label.config(fg="red")

client.on_publish = on_publish
client.on_connect = on_connect
client.on_disconnect = on_disconnect

# -------------------------
# Functions
# -------------------------
def connect_broker():
    try:
        broker = broker_entry.get() or BROKER_DEFAULT
        port = int(port_entry.get() or PORT_DEFAULT)
        client.connect(broker, port)
        client.loop_start()
        log_var.set(f"Connecting to {broker}:{port}...")
    except Exception as e:
        tk.messagebox.showerror("Connection Error", str(e))

def publish_topic(device, topic, payload=""):
    full_topic = f"/box/{device}/{topic}"
    try:
        client.publish(full_topic, payload)
        log_var.set(f"Published: {full_topic} (payload='{payload}')")
    except Exception as e:
        tk.messagebox.showerror("Publish Error", str(e))

# -------------------------
# Nested Popups
# -------------------------
def open_mngmnt_popup(device):
    accent = DEVICE_ACCENTS.get(device, ACCENT)
    win = tk.Toplevel(root)
    win.title(f"{device} /mngmnt")
    win.configure(bg=BG_COLOR)

    tk.Label(win, text=f"{device} Management", font=("Arial", 16, "bold"), bg=BG_COLOR, fg=accent).pack(pady=5)

    for action in MGMT_ACTIONS:
        tk.Button(win, text=action, width=12, bg=accent, fg=FG_COLOR,
                  command=lambda act=action: publish_topic(device, "mngmnt", act)).pack(padx=5, pady=5)

def open_sequence_popup(device):
    accent = DEVICE_ACCENTS.get(device, ACCENT)
    win = tk.Toplevel(root)
    win.title(f"{device} /sequence")
    win.configure(bg=BG_COLOR)

    tk.Label(win, text=f"{device} Sequence", font=("Arial", 16, "bold"), bg=BG_COLOR, fg=accent).pack(pady=5)
    tk.Label(win, text="Enter sequence steps:", bg=BG_COLOR, fg=FG_COLOR).pack(pady=2)

    seq_var = tk.StringVar()
    tk.Entry(win, textvariable=seq_var, width=25, bg="#555555", fg=FG_COLOR, insertbackground=FG_COLOR).pack(pady=2)

    btn_frame = tk.Frame(win, bg=BG_COLOR)
    btn_frame.pack(pady=5)
    tk.Button(btn_frame, text="Set", width=10, bg=accent, fg=FG_COLOR,
              command=lambda: publish_topic(device, "sequence", f"set {seq_var.get().strip()}")).pack(side="left", padx=5)
    tk.Button(btn_frame, text="Start", width=10, bg=accent, fg=FG_COLOR,
              command=lambda: publish_topic(device, "sequence", "start")).pack(side="left", padx=5)

# -------------------------
# Relay popup with VL & CL side by side
# -------------------------
def open_relay_popup(device):
    accent = DEVICE_ACCENTS.get(device, ACCENT)
    win = tk.Toplevel(root)
    win.title(f"{device} /relay")
    win.configure(bg=BG_COLOR)
    tk.Label(win, text=f"{device} Relay Control", font=("Arial", 16, "bold"), bg=BG_COLOR, fg=accent).pack(pady=5)

    # VL & CL relays in same rows
    for i in range(1, 9):
        frame = tk.Frame(win, bg=BG_COLOR)
        frame.pack(pady=2)

        # VL relay
        tk.Label(frame, text=f"VL{i}", bg=BG_COLOR, fg=FG_COLOR, width=8).pack(side="left")
        tk.Button(frame, text="OFF", width=4, bg=accent, fg=FG_COLOR,
                  command=lambda idx=i: publish_topic(device, "relay", f"vl{idx} 0")).pack(side="left", padx=1)
        tk.Button(frame, text="ON", width=4, bg=accent, fg=FG_COLOR,
                  command=lambda idx=i: publish_topic(device, "relay", f"vl{idx} 1")).pack(side="left", padx=1)

        # CL relay
        tk.Label(frame, text=f"CL{i}", bg=BG_COLOR, fg=FG_COLOR, width=8).pack(side="left", padx=(20,2))
        tk.Button(frame, text="OFF", width=4, bg=accent, fg=FG_COLOR,
                  command=lambda idx=i: publish_topic(device, "relay", f"cl{idx} 0")).pack(side="left", padx=1)
        tk.Button(frame, text="ON", width=4, bg=accent, fg=FG_COLOR,
                  command=lambda idx=i: publish_topic(device, "relay", f"cl{idx} 1")).pack(side="left", padx=1)

def open_pyro_popup(device):
    accent = DEVICE_ACCENTS.get(device, ACCENT)
    win = tk.Toplevel(root)
    win.title(f"{device} /pyro")
    win.configure(bg=BG_COLOR)
    tk.Label(win, text=f"{device} Pyro Control", font=("Arial", 16, "bold"), bg=BG_COLOR, fg=accent).pack(pady=5)

    for i in range(1, 7):
        frame = tk.Frame(win, bg=BG_COLOR)
        frame.pack(pady=2)
        tk.Label(frame, text=f"PR{i}", bg=BG_COLOR, fg=FG_COLOR, width=10).pack(side="left")
        tk.Button(frame, text="OFF", width=6, bg=accent, fg=FG_COLOR,
                  command=lambda idx=i: publish_topic(device, "pyro", f"pr{idx} 0")).pack(side="left", padx=2)
        tk.Button(frame, text="ON", width=6, bg=accent, fg=FG_COLOR,
                  command=lambda idx=i: publish_topic(device, "pyro", f"pr{idx} 1")).pack(side="left", padx=2)

# -------------------------
# Device popup windows
# -------------------------
def open_device_window(device):
    accent = DEVICE_ACCENTS.get(device, ACCENT)
    win = tk.Toplevel(root)
    win.title(f"{device} Control Panel")
    win.configure(bg=BG_COLOR)
    tk.Label(win, text=f"{device} Topics", font=("Arial", 16, "bold"), bg=BG_COLOR, fg=accent).pack(pady=5)

    # --- Common topics ---
    common_frame = tk.Frame(win, bg=BG_COLOR)
    common_frame.pack(pady=5)
    for topic in COMMON_TOPICS:
        tk.Button(common_frame, text=f"/{topic}", width=10, bg=accent, fg=FG_COLOR,
                  command=lambda t=topic: publish_topic(device, t)).pack(side="left", padx=5, pady=2)

    # --- Mngmnt, Sequence, Pyro and Relays (only for control-box) ---
    if device == "control-box":
        control_frame = tk.Frame(win, bg=BG_COLOR)
        control_frame.pack(pady=5)
        tk.Button(control_frame, text="/relay", width=12, bg=accent, fg=FG_COLOR,
                command=lambda: open_relay_popup(device)).pack(side="left", padx=5)
        tk.Button(control_frame, text="/pyro", width=12, bg=accent, fg=FG_COLOR,
                command=lambda: open_pyro_popup(device)).pack(side="left", padx=5)
        tk.Button(control_frame, text="/sequence", width=12, bg=accent, fg=FG_COLOR,
            command=lambda: open_sequence_popup(device)).pack(side="left", padx=5)
        tk.Button(control_frame, text="/mngmnt", width=12, bg=accent, fg=FG_COLOR,
                  command=lambda: open_mngmnt_popup(device)).pack(side="left", padx=5)

# -------------------------
# -------------------------
# GUI Setup
# -------------------------
root = tk.Tk()
root.title("Hermes MQTT Control Panel")
root.configure(bg=BG_COLOR)
DEFAULT_FONT = ("Arial", 14)
root.option_add("*Font", DEFAULT_FONT)

# Connection frame
conn_frame = tk.Frame(root, padx=10, pady=10, bg=BG_COLOR)
conn_frame.pack(fill="x")

tk.Label(conn_frame, text="Broker:", bg=BG_COLOR, fg=FG_COLOR).grid(row=0, column=0, sticky="w")
broker_entry = tk.Entry(conn_frame)
broker_entry.insert(0, BROKER_DEFAULT)
broker_entry.grid(row=0, column=1, padx=5)

tk.Label(conn_frame, text="Port:", bg=BG_COLOR, fg=FG_COLOR).grid(row=0, column=2, sticky="w")
port_entry = tk.Entry(conn_frame, width=6)
port_entry.insert(0, str(PORT_DEFAULT))
port_entry.grid(row=0, column=3, padx=5)

tk.Button(conn_frame, text="Connect", command=connect_broker, bg=ACCENT, fg=FG_COLOR).grid(row=0, column=4, padx=5)

status_var = tk.StringVar(value="Not connected")
status_label = tk.Label(conn_frame, textvariable=status_var, fg="red", bg=BG_COLOR)
status_label.grid(row=1, column=0, columnspan=5, sticky="w")

# Log frame
log_frame = tk.Frame(root, padx=10, pady=10, bg=BG_COLOR)
log_frame.pack(fill="x")
log_var = tk.StringVar(value="-")
tk.Label(log_frame, textvariable=log_var, fg=FG_COLOR, bg=BG_COLOR, anchor="w").pack(fill="x")

# Device buttons
device_frame = tk.Frame(root, padx=10, pady=10, bg=BG_COLOR)
device_frame.pack(fill="x")
for device in DEVICES:
    tk.Button(device_frame, text=device, width=15, bg=ACCENT, fg=FG_COLOR,
              command=lambda d=device: open_device_window(d)).pack(side="left", padx=5, pady=5)

root.mainloop()
