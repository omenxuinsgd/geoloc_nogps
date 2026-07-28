import asyncio
import json
import time
import paho.mqtt.client as mqtt
import winsdk.windows.devices.geolocation as wdg

# ==========================================
# KONFIGURASI MQTT BROKER
# ==========================================
BROKER_ADDRESS = "broker.hivemq.com"  # Ganti dengan IP/Domain Broker MQTT Anda
PORT = 1883
TOPIC_LOCATION = "device/laptop/location"
CLIENT_ID = "Laptop-Geo-Publisher"
PUBLISH_INTERVAL = 10  # Interval pengiriman data dalam detik


# ==========================================
# FUNGSI MENGAMBIL LOKASI WINDOWS
# ==========================================
async def get_coords_async():
    """Mengambil geolokasi asli dari Windows API (WiFi/IP based)."""
    locator = wdg.Geolocator()
    # Meminta posisi koordinat terkini
    pos = await locator.get_geoposition_async()
    return pos.coordinate.latitude, pos.coordinate.longitude


def get_location():
    """Wrapper synchronous untuk memanggil fungsi geolocation async."""
    try:
        return asyncio.run(get_coords_async())
    except PermissionError:
        print(
            "ERROR: Akses lokasi ditolak. Silakan aktifkan 'Location Service' "
            "dan izinkan aplikasi di Windows Settings."
        )
        return None, None
    except Exception as e:
        print(f"Error saat mengambil lokasi: {e}")
        return None, None


# ==========================================
# CALLBACK PAHO MQTT
# ==========================================
def on_connect(client, userdata, flags, rc, properties=None):
    if rc == 0:
        print(" Successfully connected to MQTT Broker!")
    else:
        print(f" Failed to connect, return code: {rc}")


def on_publish(client, userdata, mid, reason_code, properties=None):
    # Ditambahkan 'reason_code' agar sesuai dengan paho-mqtt v2 Callback API VERSION2
    print(
        f" Message ID {mid} published successfully (Reason Code: {reason_code})."
    )


# ==========================================
# MAIN PROGRAM
# ==========================================
def main():
    # Setup MQTT Client (Paho v2.x compatible)
    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        client_id=CLIENT_ID,
    )

    client.on_connect = on_connect
    client.on_publish = on_publish

    print(f"Connecting to MQTT broker: {BROKER_ADDRESS}...")
    try:
        client.connect(BROKER_ADDRESS, PORT, keepalive=60)
    except Exception as e:
        print(f"Connection failed: {e}")
        return

    # Jalankan loop MQTT di background thread
    client.loop_start()

    try:
        while True:
            lat, lon = get_location()

            if lat is not None and lon is not None:
                # Format payload sebagai JSON agar rapi dan mudah di-parse
                payload = {
                    "client_id": CLIENT_ID,
                    "latitude": lat,
                    "longitude": lon,
                    "timestamp": int(time.time()),
                }

                json_payload = json.dumps(payload)

                # Publish data ke topik MQTT
                result = client.publish(
                    TOPIC_LOCATION, json_payload, qos=1, retain=True
                )
                print(f" Published Payload: {json_payload}")
            else:
                print(" Skipping publish due to missing location data.")

            time.sleep(PUBLISH_INTERVAL)

    except KeyboardInterrupt:
        print("\nStopping publisher...")
    finally:
        client.loop_stop()
        client.disconnect()
        print("Disconnected from MQTT Broker.")


if __name__ == "__main__":
    main()