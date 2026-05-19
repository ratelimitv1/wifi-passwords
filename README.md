# WiFi Passwords

Extracts saved WiFi network passwords from your Windows machine. Reads from netsh wlan profiles and displays SSID, password, authentication type, and cipher. Exports to text or JSON.

---

## Features

- Extracts all saved WiFi passwords on your machine
- Shows authentication type and cipher for each network
- Export to text, JSON, or both
- No admin required for most profiles
- Windows only (uses netsh)

---

## Requirements

- Python 3.8+
- Windows OS
- colorama

---

## Installation

```bash
git clone https://github.com/yourusername/wifi-passwords.git
cd wifi-passwords
pip install -r requirements.txt
```

---

## Usage

```bash
python main.py
```

Output:

```
12:04:31  SYS  WiFi Password Extractor
12:04:31  SYS  Platform | Windows

12:04:31  INF  Found 8 saved network(s)

12:04:31  COP  HomeNetwork               | MyP@ssw0rd123 | WPA2-Personal
12:04:31  COP  CoffeeShop_5G             | coffee2024 | WPA2-Personal
12:04:31  WAR  Airport_Free              | No password (open/enterprise)
12:04:31  COP  Office_WiFi               | 0ff1c3Pass | WPA2-Enterprise

12:04:31  INF  Total networks | 8
12:04:31  COP  With password | 7
12:04:31  WAR  Without password | 1

[?] Save format - (1) Text, (2) JSON, (3) Both, (4) Skip:
```

---

## Output Formats

### Text (output/wifi_TIMESTAMP.txt)

```
SSID: HomeNetwork
Password: MyP@ssw0rd123
Auth: WPA2-Personal
Cipher: CCMP
----------------------------------------
```

### JSON (output/wifi_TIMESTAMP.json)

```json
[
  {
    "ssid": "HomeNetwork",
    "password": "MyP@ssw0rd123",
    "auth": "WPA2-Personal",
    "cipher": "CCMP"
  }
]
```

---

## Notes

- This tool only reads passwords saved on YOUR machine
- Some enterprise networks may not expose passwords
- Open networks will show "No password"
- Run as admin if some profiles are not showing

---

## File Structure

```
wifi-passwords/
  main.py            - Main script
  requirements.txt   - Dependencies
  output/            - Saved results (auto-created)
  README.md          - This file
```

---

## License

MIT
