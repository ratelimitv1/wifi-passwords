"""
WiFi Password Extractor - Retrieves saved WiFi passwords from your own machine.
Windows only. Reads from netsh wlan profiles.
"""

import os
import sys
import subprocess
import re
import json
from datetime import datetime

from colorama import Fore, Style, init
init()

# ─────────────────────────────────────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────────────────────────────────────
def get_timestamp() -> str:
    return datetime.now().strftime("%H:%M:%S")

def log(log_type: str, message: str):
    timestamp = get_timestamp()
    if log_type == "COP":
        tag = f"{Fore.GREEN}COP{Style.RESET_ALL}"
    elif log_type == "DBG":
        tag = f"{Fore.RED}DBG{Style.RESET_ALL}"
    elif log_type == "WAR":
        tag = f"{Fore.YELLOW}WAR{Style.RESET_ALL}"
    elif log_type == "INF":
        tag = f"{Fore.BLUE}INF{Style.RESET_ALL}"
    elif log_type == "SYS":
        tag = f"{Fore.MAGENTA}SYS{Style.RESET_ALL}"
    else:
        tag = f"{Fore.WHITE}{log_type}{Style.RESET_ALL}"
    print(f"{Fore.WHITE}{timestamp}{Style.RESET_ALL}  {tag}  {Fore.WHITE}{message}{Style.RESET_ALL}")

# ─────────────────────────────────────────────────────────────────────────────
#  CORE
# ─────────────────────────────────────────────────────────────────────────────
def get_profiles() -> list:
    """Get all saved WiFi profile names."""
    try:
        result = subprocess.run(
            ["netsh", "wlan", "show", "profiles"],
            capture_output=True, text=True, encoding="utf-8", errors="ignore"
        )
        output = result.stdout
        profiles = re.findall(r"(?:All User Profile|Tous les utilisateurs)\s*:\s*(.+)", output)
        if not profiles:
            # Fallback: match any line with " : " after "Profile"
            profiles = re.findall(r"Profile\s*:\s*(.+)", output)
        return [p.strip() for p in profiles if p.strip()]
    except Exception as e:
        log("DBG", f"Error reading profiles | {str(e)[:40]}")
        return []

def get_password(profile: str) -> dict:
    """Get password and details for a specific WiFi profile."""
    result = {
        "ssid": profile,
        "password": None,
        "auth": None,
        "cipher": None,
    }
    
    try:
        proc = subprocess.run(
            ["netsh", "wlan", "show", "profile", profile, "key=clear"],
            capture_output=True, text=True, encoding="utf-8", errors="ignore"
        )
        output = proc.stdout
        
        # Extract password
        pwd_match = re.search(r"Key Content\s*:\s*(.+)", output)
        if pwd_match:
            result["password"] = pwd_match.group(1).strip()
        
        # Extract authentication type
        auth_match = re.search(r"Authentication\s*:\s*(.+)", output)
        if auth_match:
            result["auth"] = auth_match.group(1).strip()
        
        # Extract cipher
        cipher_match = re.search(r"Cipher\s*:\s*(.+)", output)
        if cipher_match:
            result["cipher"] = cipher_match.group(1).strip()
        
    except Exception:
        pass
    
    return result

# ─────────────────────────────────────────────────────────────────────────────
#  OUTPUT
# ─────────────────────────────────────────────────────────────────────────────
def save_results(results: list, fmt: str):
    """Save results to file."""
    os.makedirs("output", exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    if fmt == "json":
        path = f"output/wifi_{timestamp}.json"
        with open(path, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2)
    else:
        path = f"output/wifi_{timestamp}.txt"
        with open(path, "w", encoding="utf-8") as f:
            for r in results:
                pwd = r["password"] if r["password"] else "N/A"
                auth = r["auth"] if r["auth"] else "N/A"
                f.write(f"SSID: {r['ssid']}\n")
                f.write(f"Password: {pwd}\n")
                f.write(f"Auth: {auth}\n")
                f.write(f"Cipher: {r['cipher'] or 'N/A'}\n")
                f.write("-" * 40 + "\n")
    
    return path

# ─────────────────────────────────────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────────────────────────────────────
def main():
    if os.name != "nt":
        print("This tool only works on Windows.")
        sys.exit(1)
    
    os.system("")
    os.system("cls")
    print("")
    
    # Check for admin (not required but some profiles may need it)
    log("SYS", "WiFi Password Extractor")
    log("SYS", f"Platform | Windows")
    print("")
    
    # Get profiles
    profiles = get_profiles()
    
    if not profiles:
        log("DBG", "No saved WiFi profiles found")
        return
    
    log("INF", f"Found {len(profiles)} saved network(s)")
    print("")
    
    # Extract passwords
    results = []
    with_password = 0
    without_password = 0
    
    for profile in profiles:
        info = get_password(profile)
        results.append(info)
        
        if info["password"]:
            with_password += 1
            auth_str = f" | {info['auth']}" if info["auth"] else ""
            log("COP", f"{info['ssid']:<25} | {info['password']}{auth_str}")
        else:
            without_password += 1
            log("WAR", f"{info['ssid']:<25} | No password (open/enterprise)")
    
    # Summary
    print("")
    log("INF", f"Total networks | {len(results)}")
    log("COP", f"With password | {with_password}")
    log("WAR", f"Without password | {without_password}")
    
    # Save
    print("")
    fmt = input(f"{Fore.LIGHTBLACK_EX}[{Fore.WHITE}?{Fore.LIGHTBLACK_EX}]{Style.RESET_ALL} Save format - (1) Text, (2) JSON, (3) Both, (4) Skip: ").strip()
    
    if fmt in ("1", "2", "3"):
        if fmt == "1":
            path = save_results(results, "txt")
            log("INF", f"Saved | {path}")
        elif fmt == "2":
            path = save_results(results, "json")
            log("INF", f"Saved | {path}")
        elif fmt == "3":
            path1 = save_results(results, "txt")
            path2 = save_results(results, "json")
            log("INF", f"Saved | {path1}")
            log("INF", f"Saved | {path2}")
    else:
        log("INF", "Skipped saving")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("")
        log("WAR", "Interrupted")
