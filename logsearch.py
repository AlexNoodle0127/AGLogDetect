import os 
import platform 
import time 
import psutil 
import re
from datetime import datetime
from collections import defaultdict

brute_force_threshold = 5
# ======================================================
# Utility Functions (Functions I use to simplify coding)
# ======================================================

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def header(title='AGLogSearch'):
    print('=' * 60)
    print(title.center(60))
    print('=' * 60)

# =====================================================
# IP Banner
# =====================================================
def ban_ip(ip, os_name):
    try:
        if os_name == "Linux":
            os.system(f"sudo iptables -A INPUT -s {ip} -j DROP")

        elif os_name == "Darwin":
            os.system(f"echo 'block drop from {ip} to any' | sudo pfctl -ef -")
        
        elif os_name == "Windows":
            os.system(
                f'netsh advfirewall firewall add rule '
                f'name="AGLogDetect Block {ip}"'
                f'dir=in action=block remoteip={ip}'
            )
        else:
            print("Unsupported OS for banning IP")
            return False 
        
        print(f"[+] IP {ip} has been banned")
        return True 
    
    except Exception as e:
        print(f"Failed to ban IP {ip}: {e}")
        return False 

# =====================================================
# Log Parser Dependening on OS
# =====================================================
def parse_log_file(log_path, os_name):
    attempts = defaultdict(int)

    if not os.path.exists(log_path):
        print(f"Log not found: {log_path}")
        return {}

    try:
        with open(log_path, 'r', errors='ignore') as f:
            for line in f:
                line = line.strip()

                if os_name == "Linux" or os_name == "Darwin":
                    if re.search(f"failed password|authentication failure|Failed login", line, re.I):
                        ip_match = re.search(r'(\d{1,3}\.){3}\d{1,3}', line)
                        user_match = re.search(r'for\s+(\S+)', line)
                        key = ip_match.group() if ip_match else (user_match.group(1) if user_match else "unknown")
                        attempts[key] += 1
                elif os_name == "Windows":
                    if "Failed login" in line:
                        user_match = re.search(r'Account:\s+(\S+)', line)
                        key = user_match.group(1) if user_match else "unknown"
                        attempts[key] +=1 

        suspicious_results = {k: v for k, v in attempts.items() if v >= brute_force_threshold}
        return suspicious_results
    except Exception as e:
        print(f"Error reading log {log_path}: {e}")
        return {}
    

# =====================================================
# System Information Gatherer
# =====================================================

def system_gatherer():
    system = platform.system()
    release = platform.release()
    version = platform.version()
    arch = platform.machine()
    cpu_count = os.cpu_count()
    ram_gb = round(psutil.virtual_memory().total / (1024**3), 2)
    hostname = platform.node()

    info = {
        "Operating System": f"{system} {release}",
        "OS Version": version,
        "Architecture": arch,
        "CPU Cores": cpu_count,
        "RAM": f"{ram_gb} GB",
        "Hostname": hostname
    }

    return info 

def display_sys_info():
    header("System Information")

    info = system_gatherer()
    for key, value in info.items():
        print(f"{key}: {value}")

    print("=" * 60)
    input("Press Enter to Continue..")

# ==========================================
# Default Logs Per OS
# ==========================================

DEFAULT_LOG_PATHS = {
    "Linux": [
        "/var/log/auth.log",
        "/var/log/secure",
        "/var/log/vsftpd.log"
    ],
    "Windows": [

    ],
    "Darwin": [
        "/var/log/system.log"
    ]
}

# User Configurable settings, in settings of this you can change log paths
enabled_logs = {
    "Linux": set(DEFAULT_LOG_PATHS["Linux"]),
    "Windows": set(DEFAULT_LOG_PATHS["Windows"]),
    "Darwin": set(DEFAULT_LOG_PATHS["Darwin"])
}

# ==================================================================
# Settings Menu
# ==================================================================
def aglogsearch_settings(os_name):
    while True:
        clear_screen()
        header("AGLogSearch Settings")

        print(f"Detected OS: {os_name}\n")
        print("Enabled Logs:")
        for idx, log in enumerate(enabled_logs.get(os_name, []), start=1):
            print(f"{idx}. {log}")
        
        print("\nOptions:")
        print("(1) Add custom log file")
        print("(2) Remove Log File to Search")
        print("(3) Reset to defaults")
        print("(4) Back")

        choice = input("\nSelect an option: ").strip()

        if choice == '1':
            new_log = input("Enter full path of log file: ").strip()
            enabled_logs[os_name].add(new_log)
            print("Added!")
            time.sleep(1)

        elif choice == '2':
            remove = input("Enter full path of log file to remove: ").strip()
            if remove in enabled_logs[os_name]:
                enabled_logs[os_name].remove(remove)
                print("Removed!")
            else:
                print("Log not found!")
            time.sleep(1)
            
        elif choice == '3':
            enabled_logs[os.name] = set(DEFAULT_LOG_PATHS[os_name])
            print("Defaults restored.")
            time.sleep(1)
        
        elif choice == '4':
            return 
        
        else:
            print("Invalid Selection")
            time.sleep(1)

# =======================================================================
# Log Scanning Logic (placeholder)
# =======================================================================
def begin_aglogscan(os_name):
    clear_screen()
    header("Starting Log Scan")

    logs = list(enabled_logs[os_name])

    if not logs:
        print("No Logs enabled for scanning")
        input("\nPress Enter to return....")
        return
    
    print("Scanning the following logs...")
    for log in logs:
        print(f" -> {log}")

    
    time.sleep(1)
    print("\nParsing logs...")

    scan_results = []

    for log in logs:
        suspicious = parse_log_file(log, os_name)
        if suspicious:
            print(f"\n<> > Brute force attack detected in {log}")

            for key, count in suspicious.items():
                print(f"    <> >{key}: {count} failed attempts")

                scan_results.append({
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "log_file": log,
                    "ip": key,
                    "attempts": count,
                    "os": os_name
                })

                if re.match(r'^(\d{1,3}\.){3}\d{1,3}$', key):
                    choice = input(f"Do You want to Ban the IP of {key}? (y/n) <> > ").strip().lower()
                    if choice == "y":
                        ban_ip(key, os_name)
        
    input("\nPress Enter to return...")
    return scan_results

# ==========================================================================
# AGLogSearch Main Function
# ==========================================================================

def start_aglogsearch():
    clear_screen()

    os_name = platform.system()

    display_sys_info()

    while True:
        clear_screen()
        header("AGLogSearch Menu")

        print("(1) Start AGLogSearch")
        print("(2) AGLogSearch Settings")
        print("(3) Back to Main Menu")

        choice = input("\nselect an option (1-3): ").strip()

        if choice == '1':
            results = begin_aglogscan(os_name)
            return results

        elif choice == '2':
            aglogsearch_settings(os_name)

        elif choice == '3':
            return 
        
        else:
            print("Invalid option.")
            time.sleep(1)

        