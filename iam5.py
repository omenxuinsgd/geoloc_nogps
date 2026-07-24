import subprocess
import re
import pandas as pd
from sklearn.preprocessing import LabelEncoder
from sklearn.neighbors import KNeighborsClassifier
import pickle
import os

# File penyimpanan dataset untuk pembelajaran lokasi
DATASET_FILE = "wifi_location_data.pkl"

def get_wifi_networks():
    """Mengambil data jaringan WiFi yang tersedia."""
    try:
        result = subprocess.run(["netsh", "wlan", "show", "networks", "mode=bssid"], capture_output=True, text=True)
        output = result.stdout

        networks = []
        ssid = None
        for line in output.split("\n"):
            line = line.strip()

            ssid_match = re.match(r"^SSID\s+\d+\s+:\s(.+)", line)
            bssid_match = re.match(r"^BSSID\s+\d+\s+:\s(.+)", line)
            signal_match = re.match(r"^Signal\s+:\s(\d+)%", line)

            if ssid_match:
                ssid = ssid_match.group(1)
            elif bssid_match and ssid:
                bssid = bssid_match.group(1)
            elif signal_match and ssid:
                signal_strength = int(signal_match.group(1))
                networks.append((ssid, bssid, signal_strength))

        return networks
    except Exception as e:
        print(f"Error: {e}")
        return []

def preprocess_data(networks):
    """Mengonversi data jaringan WiFi menjadi DataFrame yang siap untuk model ML."""
    df = pd.DataFrame(networks, columns=["SSID", "BSSID", "Signal Strength"])

    le_ssid = LabelEncoder()
    le_bssid = LabelEncoder()

    df["SSID_encoded"] = le_ssid.fit_transform(df["SSID"])
    df["BSSID_encoded"] = le_bssid.fit_transform(df["BSSID"])

    return df

def load_dataset():
    """Memuat dataset WiFi sebelumnya untuk pelatihan KNN."""
    if os.path.exists(DATASET_FILE):
        with open(DATASET_FILE, "rb") as f:
            return pickle.load(f)
    return pd.DataFrame(columns=["SSID_encoded", "BSSID_encoded", "Signal Strength", "Location"])

def save_dataset(df):
    """Menyimpan dataset yang diperbarui ke dalam file."""
    with open(DATASET_FILE, "wb") as f:
        pickle.dump(df, f)

def predict_location(df, dataset):
    """Memprediksi lokasi berdasarkan data WiFi yang terdeteksi menggunakan KNN."""
    if dataset.empty:
        print("Dataset kosong. Tambahkan data lokasi terlebih dahulu!")
        return None

    # Pisahkan fitur (X) dan label lokasi (y)
    X_train = dataset[["SSID_encoded", "BSSID_encoded", "Signal Strength"]]
    y_train = dataset["Location"]

    model = KNeighborsClassifier(n_neighbors=3)
    model.fit(X_train, y_train)

    # Prediksi lokasi berdasarkan data terbaru
    X_test = df[["SSID_encoded", "BSSID_encoded", "Signal Strength"]]
    predicted_location = model.predict(X_test)

    return predicted_location[0] if len(predicted_location) > 0 else None

def add_location_data(location):
    """Menambahkan data lokasi baru ke dataset."""
    networks = get_wifi_networks()
    if not networks:
        print("Tidak ada jaringan WiFi yang terdeteksi.")
        return

    df = preprocess_data(networks)
    df["Location"] = location  # Tambahkan label lokasi

    dataset = load_dataset()
    dataset = pd.concat([dataset, df], ignore_index=True)

    save_dataset(dataset)
    print(f"Data lokasi '{location}' berhasil ditambahkan!")

if __name__ == "__main__":
    networks = get_wifi_networks()
    if networks:
        df = preprocess_data(networks)
        dataset = load_dataset()

        location = predict_location(df, dataset)
        if location:
            print(f"\n📍 Perkiraan lokasi: {location}")
        else:
            print("\n⚠️ Tidak bisa memprediksi lokasi. Butuh lebih banyak data pelatihan!")

    else:
        print("No networks found.")
