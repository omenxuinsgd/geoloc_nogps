import streamlit as st
import paho.mqtt.client as mqtt
import json
import threading

# Konfigurasi MQTT
MQTT_BROKER = "mqtt.eclipseprojects.io"
MQTT_TOPIC = "MIT/GPS/1"

# Inisialisasi Streamlit state untuk data lokasi
if "latitude" not in st.session_state:
    st.session_state["latitude"] = None
if "longitude" not in st.session_state:
    st.session_state["longitude"] = None
if "mqtt_started" not in st.session_state:
    st.session_state["mqtt_started"] = False

# Callback untuk menerima pesan MQTT
def on_message(client, userdata, msg):
    try:
        data = json.loads(msg.payload.decode())
        st.session_state["latitude"] = data.get("latitude")
        st.session_state["longitude"] = data.get("longitude")
    except Exception as e:
        print(f"Error decoding message: {e}")

# Fungsi untuk menjalankan MQTT dalam thread
def mqtt_thread():
    client = mqtt.Client()
    client.on_message = on_message
    client.connect(MQTT_BROKER)
    client.subscribe(MQTT_TOPIC)
    client.loop_forever()

# Pastikan thread MQTT hanya dijalankan sekali
if not st.session_state["mqtt_started"]:
    st.session_state["mqtt_started"] = True
    thread = threading.Thread(target=mqtt_thread, daemon=True)
    thread.start()

# UI Streamlit
st.title("Live MQTT Data Subscriber")

st.write("Menunggu data dari MQTT...")

# Menampilkan data secara real-time
while True:
    if st.session_state["latitude"] is not None and st.session_state["longitude"] is not None:
        st.write(f"📍 **Latitude**: {st.session_state['latitude']}")
        st.write(f"📍 **Longitude**: {st.session_state['longitude']}")
    st.rerun()  # Refresh UI agar data selalu terupdate
