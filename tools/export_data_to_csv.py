import csv
from influxdb_client import InfluxDBClient

# ==== DOMYŚLNE PARAMETRY ====
DEFAULT_IP = "10.10.1.1"
DEFAULT_PORT = "8086"
DEFAULT_ORG = "ska"
DEFAULT_BUCKET = "default"
DEFAULT_TOKEN = "hermes10"  # <- wstaw swój token

# Pobranie adresu i portu od użytkownika (z domyślnymi wartościami)
ip = input(f"Podaj adres IP serwera InfluxDB [{DEFAULT_IP}]: ") or DEFAULT_IP
port = input(f"Podaj port serwera InfluxDB [{DEFAULT_PORT}]: ") or DEFAULT_PORT
token = input(f"Podaj token API [{DEFAULT_TOKEN}]: ") or DEFAULT_TOKEN
org = input(f"Podaj nazwę organizacji [{DEFAULT_ORG}]: ") or DEFAULT_ORG
bucket = input(f"Podaj nazwę bucketu [{DEFAULT_BUCKET}]: ") or DEFAULT_BUCKET

url = f"http://{ip}:{port}"

# Utworzenie klienta
client = InfluxDBClient(url=url, token=token, org=org)

# Proste zapytanie – pobierz wszystkie dane z bucketu
query = f'from(bucket:"{bucket}") |> range(start: -60)'

query_api = client.query_api()
tables = query_api.query(query, org=org)

# Nazwa pliku CSV zależna od bucketu
filename = f"influx_export_{bucket}.csv"

with open(filename, "w", newline="") as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow(["measurement", "field", "value", "time" ])
    for table in tables:
        for record in table.records:
            writer.writerow([
                record.get_measurement(),
                record.get_field(),
                record.get_value(),
                record.get_time() 
            ])
        print(f"Got {len(table.records)} from table: {table}")

print(f"✅ Dane zostały zapisane do {filename}")

# You can also login to docker: docker exec -it hermes-influxdb bash
# config it: influx config create --config-name ska_config --host-url http://localhost:8086 --org ska --token hermes10 --active
# query manually: 
# influx query 'from(bucket:"default") |> range(start: 2025-10-14T11:00:00Z, stop: 2025-10-14T12:00:00Z) |> filter(fn: (r) => r._measurement == "s")
# influx query 'from(bucket:"default") |> range(start: 2025-10-14T11:00:00Z, stop: 2025-10-14T12:00:00Z) |> filter(fn: (r) => r._measurement == "s") |> keep(columns: ["_time", "_value"])'
# influx query 'from(bucket:"default") |> range(start: 2025-10-14T11:00:00Z, stop: 2025-10-14T12:00:00Z) |> filter(fn: (r) => r._measurement == "s") |> aggregateWindow(every: 1s, fn: count)
