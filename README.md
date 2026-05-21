<div align="center">
    <img src="img/logo/full/hermes_logo_linear_small.png" alt="Logo" height=200 style="display: inline"/>
</div>

# Overview

THIS REPOSITORY IS A COPY FROM A UNIVERSITY SITE JUST FOR CV PURPOSES! THIS IS ONLY 1 REPOSITORY OUT OF MANY MORE FOR HERMES SYSTEM. ALL OF THE SUBSYSTEMS HAVE SIMILAR DOCUMENTATION, BUT THIS GIVES A GLANCE OF HOW IT WORKS

**Hermes 2** is a system designed to safely conduct flight and/or static rocket tests. It was primarily created for the Twardowsky 2 rocket but is highly expandable and can provide:

* **Power distribution** on +5 V, +12 V, and +24 V DC rails.
* **Sensor measurements** (via the sensor box or custom-built devices).
* **Valve and pyrotechnic control** (via the control box or custom-built devices).
* **Umbilical connection** (server box supports RS422).
* **IP camera** support.
* Stable **long-distance communication** with the launchpad.
* Many other features.

The key design principle of the project is **expandability** - the system can be adapted to nearly any use case.
This is achieved through an **IoT architecture**, where each device (called **“boxes”** or **IoT devices**) is a network node connecting to the **server box**, which provides **data storage**, **message routing**, and other services, that can be used by this device to interact with, store data etc.

<div align="center">
    <img src="img/whole_system_render.png" alt="system render"/>
</div>

<img src="img/whole_system_1.jpg" alt="system 1" style="width: 150px"/>
<img src="img/whole_system_2.jpeg" alt="system 2" style="width: 150px"/>
<img src="img/whole_system_3.jpeg" alt="system 3" style="width: 150px"/>

---

# Additional Information

Some documents are stored on **Hermes OneDrive**:
[Hermes OneDrive](https://wutwaw.sharepoint.com/sites/StudenckieKooAstronautyczne/Shared%20Documents/Forms/AllItems.aspx?id=%2Fsites%2FStudenckieKooAstronautyczne%2FShared%20Documents%2FSR%2FElectronics%2Fhermes%202&viewid=f8c778dd-6341-425e-b667-c292f45a9e3a&ga=1)

Especially those related to finances:
[“One Excel to Rule Them All”](https://wutwaw.sharepoint.com/:x:/s/StudenckieKooAstronautyczne/EYPJIl8MmWRJgKCoJfLvU6oBq2mwC0-4PQARoAAIazh1Hw?e=iyHxMe)

See tutorials that we made for hermes:
[HERMES VIDEO TUTORIALS](https://wutwaw.sharepoint.com/:f:/s/StudenckieKooAstronautyczne/IgBNa4nEqk7HS6qVV7qVNAFNAWedjRpwpnL4Mvd3OFyODsw?e=3pGkIf)

Each box has its own documentation:

* [server-box](https://gitlab.com/sekcja-rakietowa-ska/electronics/hermes-2/boxes/hermes-server/-/blob/develop/README.md?ref_type=heads)
* [control-box](https://gitlab.com/sekcja-rakietowa-ska/electronics/hermes-2/boxes/hermes-control/-/blob/develop/README.md?ref_type=heads)
* [sensor-box](https://gitlab.com/sekcja-rakietowa-ska/electronics/hermes-2/boxes/hermes-sensor-box/-/blob/develop/README.md?ref_type=heads)
* [power-box](https://gitlab.com/sekcja-rakietowa-ska/electronics/hermes-2/boxes/hermes-power-box/-/blob/develop/README.md?ref_type=heads)

And the IoT devices:

* [servo controller](https://gitlab.com/sekcja-rakietowa-ska/electronics/hermes-2/devices/hermes-servo-controller)
* [arming device](https://gitlab.com/sekcja-rakietowa-ska/electronics/hermes-2/devices/hermes-arming-device)
* [qc boom](https://gitlab.com/sekcja-rakietowa-ska/electronics/hermes-2/devices/hermes-qc-boom)

Also some supporting gear:

* [load cell adder](https://gitlab.com/sekcja-rakietowa-ska/electronics/hermes-2/supporting/load-cell-adder)
* [load cell opamp](https://gitlab.com/sekcja-rakietowa-ska/electronics/hermes-2/supporting/hermes-load-cell-opamp)

During the development some common code is needed (mostly for stm32 family), so additional repository fot this code was created: [hermes drivers](https://gitlab.com/sekcja-rakietowa-ska/electronics/hermes-2/hermes-drivers).

---

# System Concept

## Overall Scheme

Below are the main devices used within the **Hermes system**.

You may connect any number of **IoT devices** to the **Hermes network** (provided by the server box) and communicate via:

* **MQTT** - command and message exchange
* **InfluxDB** - data acquisition

<div align="center">
    <img src="schemes/system_concept.jpg" alt="concept" />
</div>

A clearer version of the scheme:

<div align="center">
    <img src="schemes/hermes_general.jpg" alt="general" />
</div>

---

# Hermes Network

The **Hermes network** is a standard LAN that all devices connect to.

It is maintained in the [Server Box Repository](https://gitlab.com/sekcja-rakietowa-ska/electronics/hermes-2/boxes/hermes-server).

## Basic Information

* Network: `10.10.X.Y/16`

  * `X` = device type
  * `Y` = device number
* Gateway & DNS: `10.10.0.1/16`
* Server: `10.10.1.1` (server-box ip, it's the IP of the computer that is inside that hosts all network services)

### IP Addressing

The network uses `10.10.X.Y` with mask `255.255.0.0`.

Device type index (`X`):

* `0` - network infrastructure (routers, switches, antennas…)
* `1` - boxes (server box, control box…)
* `2` - IoT small devices (servo controllers, etc.)
* `3` - IP cameras
* `4` - rockets
* `5` - operator computers (static IP)
* `6` - unknown devices (DHCP)

The device number is stored in the Y component.

Also note that if something exists in the lanuch site and has it's version in the base (for example: *lanuchpad antenna 1* and *base antenna 1*) it will have the same IP addres but a 100 will be added (for example: *10.10.0.5* adn *10.10.0.105*)

---

## Available Network Services

Web browser services:

* `https://10.10.1.1:3000` — Grafana (InfluxDB visualization)
* `http://10.10.1.1:8080` — Hermes UI (communication, logs, etc.)
* `https://10.10.1.1:8090` — iSpy agent

Non-web browser services:

* `10.10.1.1:1883` — MQTT
* `10.10.1.1:9001` — MQTT (WebSockets)
* `10.10.1.1:8086` — InfluxDB
* `10.10.1.1:8000` — Hermes discovery server (provides ip scanning)
  
## Detailed Network Scheme

<div align="center">
    <img src="schemes/hermes_network_devices.jpg" alt="network" />
</div>

---

## Credentials & Security

Security is based primarily on the closed nature of the network.

Where applicable, the following credentials are used:

* **Username:** `hermes`
* **Password:** `hermes10`

Table of known passwords:

| **Service**         | **IP**      | **Port** | **Username** | **Password** | **Comment**                       |
| ------------------- | ----------- | -------- | ------------ | ------------ | --------------------------------- |
| Server SSH          | 10.10.1.1   | 22       | hermes       | hermes10     | Use: `ssh hermes@10.10.1.1`       |
| Router config       | 10.10.0.1   | 80       | hermes       | hermes10     |                                   |
| Grafana             | 10.10.1.1   | 3000     | hermes       | hermes10     |                                   |
| InfluxDB            | 10.10.1.1   | 8086     | –            | hermes10     | Uses tokens (InfluxDB 2.x)        |
| MQTT                | 10.10.1.1   | 1883     | –            | –            | No auth (change config to enable) |
| hermes-ui           | 10.10.1.1   | 8080     | hermes       | hermes10     |                                   |
| base antenna 1      | 10.10.0.105 | 80       | hermes       | hermes101010 | Required by manufacturer          |
| base antenna 2      | 10.10.0.106 | 80       | hermes       | hermes101010 |                                   |
| launchpad switch 2  | 10.10.0.3   | 80       | admin        | hermes10     |                                   |
| launchpad ap        | 10.10.0.4   | 80       | hermes       | hermes10     |                                   |
| base ap             | 10.10.0.104 | 80       | hermes       | hermes10     |                                   |
| launchpad antenna 1 | 10.10.0.5   | 80       | hermes       | hermes101010 |                                   |
| launchpad antenna 2 | 10.10.0.6   | 80       | hermes       | hermes101010 |                                   |
| ip cam 1            | 10.10.3.1   | 554      | hermes       | hermes10     |                                   |
| ip cam 2            | 10.10.3.2   | 554      | admin        | hermes10     |                                   |
| ip cam 3            | 10.10.3.3   | 554      | admin        | hermes10     |                                   |
| ip cam 4            | 10.10.3.4   | 554      | hermes       | hermes10     |                                   |
| ip cam 5            | 10.10.3.5   | 554      | hermes       | hermes10     |                                   |
| ip cam 6            | 10.10.3.6   | 554      | hermes       | hermes10     |                                   |
| ip thermal cam (owner Mateusz Sochacki)|10.10.3.69|thermal||
| ip visible cam (owner Mateusz Sochacki)|10.10.3.69|visible||

---

## MQTT Topics

<div align="center">
    <img src="schemes/mqtt_topic_scheme.jpg" alt="topics"/>
</div>

---

## Hermes safety

Please refer to `SAFETY.md` file to learn how to maintain safe work environment with your electronics.

Here I will only mention `Hermes arming device`, this is a special device, and only one such device exists in the Hermes infrastructure. It publishes the `"ARMED"` | `"NOT ARMED"` status of the whole **EGSE infrastructure**. This device is present only in the base, so that any control device can be armed remotely from the base.

*This fills the scenarion that if someone is working on the launchpad, but has a key to a `Hermes arming device` inside his pocket he can be **sure** that control devices **will not fire***.

So while creating any pyro-controling device you need to implement arming it only when `Hermes arming device` allows you to.
  
---

# Becoming an Operator

## Required Software

To operate Hermes during tests, install:

* [**GIT**](https://git-scm.com/downloads)
* [**STM32 Cube IDE**](https://www.st.com/en/development-tools/stm32cubeide.html)
* **Network scanner**

  * Windows: [Advanced IP scanner](https://www.advanced-ip-scanner.com/pl/)
  * macOS: [LanScan](https://apps.apple.com/us/app/lanscan/id472226235?mt=12)
* **Python 3** (with required libraries; see the `tools/` directory and it's `requirements.txt`)
* **npm** (required libraries for hermes-ui)

You must also clone **all Hermes repositories**:
[Hermes Repositories](https://gitlab.com/sekcja-rakietowa-ska/electronics/hermes-2)

---

## What Can I Do?

### Server Box - Data, Communication & More

The server box handles:

* Networking (routing)
* Message dispatch
* Data aggregation
* System monitoring services

Services include:

* [InfluxDB2](https://www.influxdata.com/) @ `10.10.1.1:8086`
* [MQTT](https://mqtt.org/) @ `10.10.1.1:1883` or `:9001` (WebSockets)
* [Grafana](https://grafana.com/) @ `10.10.1.1:3000`
* [Discovery service](https://gitlab.com/sekcja-rakietowa-ska/electronics/hermes-2/boxes/hermes-server/-/tree/develop/hermes-discovery?ref_type=heads) @ `10.10.1.1:8000`
* [UI service](https://gitlab.com/sekcja-rakietowa-ska/electronics/hermes-2/boxes/hermes-server/-/tree/develop/hermes-ui?ref_type=heads) @ `10.10.1.1:8080`
* [Logging service](https://gitlab.com/sekcja-rakietowa-ska/electronics/hermes-2/boxes/hermes-server/-/tree/develop/hermes-logger?ref_type=heads)

### Sensor Measurements - Sensor Box

Measurements are stored in InfluxDB (`10.10.1.1:8086`) and viewed in Grafana (`https://10.10.1.1:3000`).
The operating of the specific measurement system depends on this device. Most commonly you will be using [sensor-box](https://gitlab.com/sekcja-rakietowa-ska/electronics/hermes-2/boxes/hermes-sensor-box) - visit it's repository to know more!

Interaction is typically done via MQTT (`10.10.1.1:1883` / `9001`) by sending commands to specific "topics" under address.

### Actuator Control — Control Box

Most likely you will be using [control-box](https://gitlab.com/sekcja-rakietowa-ska/electronics/hermes-2/boxes/hermes-control) to control your actuators (valves, pyros)

For control-box there is a hermes-ui (visit: <http://10.10.1.1:8000>) section created that allows you to do it via user-friendly interface - check [hermes-server-box repository](https://gitlab.com/sekcja-rakietowa-ska/electronics/hermes-2/boxes/hermes-server) for more information on that. But this UI might not be up-to-date with all hermes devices, for sure it provides interface for MQTT messages publishing, most logs printing, network status check and control box.

---

## Operator Manual

### Dumping InfluxDB

All data is stored in the influxDB, but please note that some systems (like sensor-box) contain on-board memory in which it can store some data (most commonly in higher resolution and frequency!), so you will propably have to take the data out also from there.

**Using grafana**

1. Go to grafana webpage
2. Find *Explore* page
3. Type your query
4. Click Query inspector -> Data
5. Click download CSV

You can also download directly from your dashboard:
1. On any dashboard click on the top-right corner of a panel (3 dots)
2. Select Inspect -> Data
3. Click download CSV

**Using curl:**

```bash
curl -X POST "http://10.10.1.1:8086/api/v2/query?org=ska" \
  -H "Authorization: Token hermes10" \
  -H "Accept: application/csv" \
  -H "Content-Type: application/vnd.flux" \
  --data 'from(bucket:"default") |> range(start: 0)' \
  -o dump.csv
```

**Using Python script:**

```bash
python3 ./export_data_to_csv.py
```

It will prompt you for the DB info - just hit enter (default values are ok for server-box's influx database).

### Debugging

Please refer to `DEBUGGING.md` document.

---

# Connection pinouts

Please use this conncetion pinouts. Do not use any other connectors. This system shall be coherent and there shall be no place for an error. So if you use wrong connector with different pinout it is possible that someone mistakenly use this cable for standard applicance and possibly damage the system.

| Note that if it is not mentioned the connection standard is not established yet and can be added, but the documentation needs to be adjusted

## Male or Female?

The easiest to say - if it is a **panel mount** connector always use **female**. Female are more robust for damage so we always use female here. It is also harder to make a short circuit with it while checking with a multimeter.

If it is not on a panel use **male for OUT connections** (where data goes out of something - from a sensors for example) and use **female for IN connection**.

This means that i.e. load cell and pressure sensor will have male and goes into cable that has female, because we are getting data (measurement) **out** of it. And putting it **INto** the cable that drives it fruther.

This is because we want to keep interface coherent, nothing can be wrongly connected, so if the panel mount (which is always an IN connector - data goes into it, not out of it) is female then all IN connectors shall be female.

| There is one exception to this rule and this is a load cell connection: connector from load cell op amp (3 pin mini jack) should be female, but due to historic reason it is as it is

## Pinout scheme

<div align="center">
    <img src="schemes/pinouts.jpg" alt="pinout"/>
</div>

---

# Contact

* **Karol Borecki** — [karol.boreck@gmail.com](mailto:karol.boreck@gmail.com)
* **Maciej Kaczkan**
