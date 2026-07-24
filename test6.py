import subprocess
import re

def get_wifi_bssids():
    """Scan WiFi dan ambil daftar BSSID (MAC Address) serta SSID yang valid."""
    result = subprocess.check_output(["netsh", "wlan", "show", "network", "mode=Bssid"], text=True)
    
    wifi_list = []
    ssid = None

    for line in result.split("\n"):
        line = line.strip()

        # Cari SSID
        if line.lower().startswith("ssid"):
            ssid_match = re.search(r"SSID\s\d+\s*:\s(.+)", line)
            if ssid_match:
                ssid = ssid_match.group(1).strip()

        # Cari BSSID yang valid (MAC Address)
        elif "BSSID" in line:
            bssid_match = re.search(r"([0-9A-Fa-f]{2}:[0-9A-Fa-f]{2}:[0-9A-Fa-f]{2}:[0-9A-Fa-f]{2}:[0-9A-Fa-f]{2}:[0-9A-Fa-f]{2})", line)
            if bssid_match:
                bssid = bssid_match.group(1)
                wifi_list.append({"ssid": ssid, "bssid": bssid})

    return wifi_list

wifi_aps = get_wifi_bssids()
for ap in wifi_aps:
    print(f"SSID: {ap['ssid']} - BSSID: {ap['bssid']}")
