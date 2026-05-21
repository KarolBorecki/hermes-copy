
## Debugging

| Disclaimer: Use *Linux*, most commands will work from *Windows*, but some will not.

If you don't have linux you can always use Debian installed on hermes server (`ssh hermes@10.10.1.1` - refer to password section to login)

### Basics

1. **Does server exists in the network?**

* Use IP scanner - refer to How to be an operator section!
* Using terminal type: `ping 10.10.1.1` or `10.10.0.1` - refer to network scheme to ping other devices and see wheter they are alive!
  
1. **Does all expected ports are open on hermes server?**

We want to check if all services are available on the network

* From your computer run:

```bash
nmap 192.168.0.188 -p "8086,1883,9001,3000,8000,8080,22"
```

This will list all open ports - all should have state = `open`

* From hermes server (login using ssh) execute:

```bash
sudo lsof -i -P -n
```

This will also list all hermes-related ports should `LISTEN` - if not present on the list then it doesn't listen!

| **Notice** that ports corresspond to *8086=influx; 1883,9001=mqtt; 3000=grafana; 8000=discovery; 8080=hermes-ui; 22=ssh*

3. **Does docker service is up and running?**

* *Is docker service is running?*

```bash
sudo systemctl status docker
```

should show running. What are docker logs if not running?

* *Are all services properly running on docker?*

```bash
sudo docker ps
```

Will list all services, what ports they present and their status (notice that some services have healthy and some not - don't worry, as long something is not "unhealthy it's okay)

#### Debug InfluxDB

1. Refer to previous section to check wheter **influx service is running**
2. **Check logs:**

```bash
sudo docker logs -f hermes-influxdb
```

`-f` will follow logs, ctrl+c to end

3. **Check data inside the database**

- Login to the database:

```bash
sudo docker exec -it hermes-influxdb bash
```

* Check if DB exists:

```bash
influx bucket list --org ska --token hermes10
```

default (ie for sensor-box) is "default"
* Query all data:

```bash
influx query --token "hermes10" --org "ska" 'from(bucket: "default") |> range(start: 0)'
```

#### Debug MQTT

1. Refer to previous section to check wheter **MQTT service is running**
2. **Check logs:**

```bash
sudo docker logs -f hermes-influxdb
```

`-f` will follow logs, ctrl+c to end

3. **Manually recieve the command** - using `mqtt_recieve.py`

Go to `tools/` and run

```bash
python3 ./mqtt_publish.py --host 10.10.1.1 --port 1883 --topic <topic>
```

remember to install requirements.txt using pip

I will subscribe to the given topic and listen to it. If new message will appear then it will be shown here

4. **Send command manually** - using `mqtt_publish.py` script

Go to `tools/` and run

```bash
python3 ./mqtt_publish.py 10.10.1.1 1883 <topic> <message>
```

remember to install requirements.txt using pip

| **Notice** that if you are unsure what to send you can always type: `python3 ./mqtt_publish.py` - it will recognise you are having troubles and will prompt you with help and some examples ;p

This script will publish your exact message in the given topic and will be visible to other devices.

| **Notice** that this means you can use both `mqtt_recieve.py` and `mqtt_publish.py` to check wheter anything is working!

***Example:***
* In one terminal type: `python3 mqtt_recieve.py --host 10.10.1.1 --port 1883 --topic dupa`
* In the second one type: `python3 mqtt_publish.py 10.10.1.1 1883 dupa "dupa"`
* You should see `dupa` in the first topic
* Feel free to change topics and see if you are doing everything correctly

5. **Listen for all topics inside hermes network** - using `log_printer.py` script
Go to `tools/` and run `python3 ./log_printer.py --mode both` - remember to install requirements.txt using pip
This will start listening to all **hermes-relevant topics**

| **Notice** you can also listen to `management` or `logs` - type `--help`!

This will allow you to see what device is seeing - if i.e you are sending a command to the **control-box** / **servo-controller** / **sensor-box** and it does not seem to react you can see wheter your message is on the correct topic - if you don't see it there then propably something is wrong with your message sending setup!

#### ***EXAMPLES: check specificly if devices are working with the MQTT***

Please note that this section only contains device-specific commands and instructions above reagrding general-pupose MQTT debugging is still relevant and ***much more imporatnt than this section***!

##### ✅ ***What if I have a device that requires another device to work?***

I.e. you are developing an `hermes-ui` webpage and you want to know wheter your UI responds correctly to what would be happening with a real hardware.

You can user `mock_logs.py` - this script can be found inside `tools/dev` folder and can be used to simulate most of the bahaviours of the hermes system! If you add new devices you can add more functionalities to it, but keep in mind that it is pretty poorly written.

##### ✅ ***sensor-box:***
  
Start the data printing:

```bash
python3 ./log_printer.py --mode both
```

keep it in seperate terminal - it will print everything (what you are sending and what you are recieving)

Ask for the ping:

```bash
python3 mqtt_publish.py 10.10.1.1 1883 /box/sensor-box/ping "empty"
```

You should see in the logs "pong"

Ask for buzz:

```bash
python3 mqtt_publish.py 10.10.1.1 1883 /box/sensor-box/buzz "empty"
```

You should see in the logs "buzzing" and hear the buzz

Ask for it's status:

```bash
python3 mqtt_publish.py 10.10.1.1 1883 /box/sensor-box/status "empty"
```

You should see in the logs device status

##### ✅ **control-box**

Start the log printer in a separate terminal:
```bash
python3 ./log_printer.py --mode both
```

Ping the device:
```bash
python3 mqtt_publish.py 10.10.1.1 1883 /box/control-box/ping "empty"
```

You should see in the logs:
pong

Buzz command:
```bash
python3 mqtt_publish.py 10.10.1.1 1883 /box/control-box/buzz "empty"
```

You should see in the logs:
buzzing
| **Note:** control-box buzzer is non function for quite some time now.

Request status:
```bash
python3 mqtt_publish.py 10.10.1.1 1883 /box/control-box/status "empty"
```

You should see the device status printed in logs.

Relay & pyro management:
```bash
python3 mqtt_publish.py 10.10.1.1 1883 /box/control-box/mngmnt "all_on"
```

Turns all relays and pyros ON
```bash
python3 mqtt_publish.py 10.10.1.1 1883 /box/control-box/mngmnt "all_off"
```

Turns all relays and pyros OFF
```bash
python3 mqtt_publish.py 10.10.1.1 1883 /box/control-box/mngmnt "all_seqoff"
```

Runs checkup sequence

##### ✅ **servo-controller**

| Please note that this device log topic is: /devices/servo-controler-3/log and it will show also error logs there (not only info), so please listen to it

Start the log printer:
```bash
python3 ./log_printer.py --mode both
```

Move servo 1:
```bash
python3 mqtt_publish.py 10.10.1.1 1883 /devices/servo-controler-3/servo1 "90"
```

Servo 1 should move to 90°, and logs should show an acknowledgment.

Move servo 2:
```bash
python3 mqtt_publish.py 10.10.1.1 1883 /devices/servo-controler-3/servo2 "0"
```

Servo 2 should move to 0°, and logs should confirm receipt.

Set servo 1 OFF and ON positions:
```bash
python3 mqtt_publish.py 10.10.1.1 1883 /devices/servo-controler-3/servo1 "34 146"
```
Should change the internal configuration. No position change.

Turn servo to ON position
```bash
python3 mqtt_publish.py 10.10.1.1 1883 /devices/servo-controler-3/servo1 "ON"
```
Should move to the ON position (set internally).

Ask for status:
```bash
python3 mqtt_publish.py 10.10.1.1 1883 /devices/servo-controler-3/status "empty"
```
Should respond with few logs on a log topic