import tkinter as tk
from tkinter import ttk
import paho.mqtt.client as mqtt
import re

# -------------------------
# MQTT Setup
# -------------------------
BROKER = "10.10.1.1"
PORT = 1883
TOPIC = "/box/control-box/log"

# -------------------------
# Relay & Pyro state
# -------------------------
RELAY_COUNT = 8
PYRO_COUNT = 6

vl_state = [0] * (RELAY_COUNT + 1)
cl_state = [0] * (RELAY_COUNT + 1)
pr_state = [0] * (PYRO_COUNT + 1)

# -------------------------
# Tkinter GUI
# -------------------------
root = tk.Tk()
root.title("🚀 Control-Box Status Monitor")
root.geometry("900x550")
root.configure(bg="#1e1e1e")  # Dark background

style = ttk.Style()
style.theme_use("clam")

# Force dark theme for ttk widgets
style.configure("TFrame", background="#1e1e1e")
style.configure("TLabelframe", font=("Segoe UI", 14, "bold"), foreground="white", background="#1e1e1e")
style.configure("TLabelframe.Label", foreground="white", background="#1e1e1e")
style.configure("TLabel", font=("Segoe UI", 12), foreground="white", background="#1e1e1e")
style.configure("Status.TLabel", font=("Segoe UI", 10), background="#111", foreground="#ddd")

# Main frame
main_frame = ttk.Frame(root, padding=15, style="TFrame")
main_frame.pack(fill="both", expand=True)

vl_frame = ttk.LabelFrame(main_frame, text="VL Relays", padding=10, style="TLabelframe")
vl_frame.grid(row=0, column=0, sticky="ew", pady=10)

cl_frame = ttk.LabelFrame(main_frame, text="CL Relays", padding=10, style="TLabelframe")
cl_frame.grid(row=1, column=0, sticky="ew", pady=10)

pr_frame = ttk.LabelFrame(main_frame, text="PR Pyros", padding=10, style="TLabelframe")
pr_frame.grid(row=2, column=0, sticky="ew", pady=10)

# Indicators
vl_indicators = []
cl_indicators = []
pr_indicators = []

def make_indicator(frame, text, col):
    lbl = tk.Label(
        frame, text=text, width=8, height=2,
        font=("Segoe UI", 12, "bold"),
        bg="#550000", fg="white", relief="ridge", bd=3
    )
    lbl.grid(row=0, column=col, padx=5, pady=5, sticky="nsew")
    return lbl

for i in range(1, RELAY_COUNT + 1):
    vl_indicators.append(make_indicator(vl_frame, f"VL{i}", i - 1))

for i in range(1, RELAY_COUNT + 1):
    cl_indicators.append(make_indicator(cl_frame, f"CL{i}", i - 1))

for i in range(1, PYRO_COUNT + 1):
    pr_indicators.append(make_indicator(pr_frame, f"PR{i}", i - 1))

# Status bar
status_var = tk.StringVar(value="🔌 Connecting to MQTT...")
status_bar = ttk.Label(root, textvariable=status_var, style="Status.TLabel", anchor="w")
status_bar.pack(side="bottom", fill="x")

# -------------------------
# Request Status Button
# -------------------------
def send_status_request():
    client.publish("/box/control-box/status", " ")
    status_var.set("📡 Sent status request to /box/control-box/status")

btn_frame = ttk.Frame(root, style="TFrame")
btn_frame.pack(side="bottom", fill="x", pady=5)

status_btn = tk.Button(
    btn_frame,
    text="🔄 Request Status",
    font=("Segoe UI", 12, "bold"),
    bg="#444",
    fg="white",
    activebackground="#666",
    activeforeground="white",
    relief="raised",
    command=send_status_request
)
status_btn.pack(side="left", padx=10, pady=5, anchor="w")

# -------------------------
# MQTT callbacks
# -------------------------
def update_indicator(type_, index, state):
    color = "#228B22" if state == "ON" else "#550000"
    if type_ == "vl" and 1 <= index <= RELAY_COUNT:
        vl_indicators[index - 1].config(bg=color)
        vl_state[index] = 1 if state == "ON" else 0
    elif type_ == "cl" and 1 <= index <= RELAY_COUNT:
        cl_indicators[index - 1].config(bg=color)
        cl_state[index] = 1 if state == "ON" else 0
    elif type_ == "pr" and 1 <= index <= PYRO_COUNT:
        pr_indicators[index - 1].config(bg=color)
        pr_state[index] = 1 if state == "ON" else 0

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        status_var.set("✅ Connected to MQTT broker")
        client.subscribe(TOPIC)
    else:
        status_var.set(f"❌ Connection failed (code {rc})")

log_regex = re.compile(r"\[INFO\] (vl|cl|pr)(\d+) (ON|OFF)")

def on_message(client, userdata, msg):
    payload = msg.payload.decode("utf-8")
    for line in payload.splitlines():
        match = log_regex.search(line)
        if match:
            type_, idx, state = match.groups()
            update_indicator(type_, int(idx), state)

# -------------------------
# Start MQTT client
# -------------------------
client = mqtt.Client("ControlBoxGUI")
client.on_connect = on_connect
client.on_message = on_message
client.connect(BROKER, PORT)
client.loop_start()

# -------------------------
# Run Tkinter
# -------------------------
root.mainloop()
