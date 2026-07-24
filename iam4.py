import subprocess
import re

def get_wifi_rssi_windows():
    try:
        # Menjalankan perintah netsh untuk mendapatkan informasi jaringan WiFi
        result = subprocess.check_output(["netsh", "wlan", "show", "network", "mode=Bssid"], text=True, encoding="utf-8")

        # Memisahkan output per baris
        lines = result.split("\n")

        wifi_data = []
        ssid = None

        # Parsing data output
        for line in lines:
            line = line.strip()

            # Mendeteksi SSID
            ssid_match = re.match(r"^SSID\s+\d+\s+:\s(.+)$", line)
            if ssid_match:
                ssid = ssid_match.group(1)

            # Mendeteksi Signal Strength (RSSI)
            signal_match = re.match(r"^Signal\s+:\s(\d+)%$", line)
            if signal_match and ssid:
                signal_strength = int(signal_match.group(1))
                # Konversi ke dBm menggunakan perkiraan (0% ≈ -100 dBm, 100% ≈ -50 dBm)
                rssi = (signal_strength / 2) - 100
                wifi_data.append((ssid, rssi))
        
        # Menampilkan hasil
        for ssid, rssi in wifi_data:
            print(f"SSID: {ssid}, RSSI: {rssi} dBm")
        
        return wifi_data

    except subprocess.CalledProcessError as e:
        print(f"Error executing netsh command: {e}")
        return None

# Menjalankan fungsi
get_wifi_rssi_windows()
