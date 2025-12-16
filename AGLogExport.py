import os 
import json
import csv 
from datetime import datetime 


def FancyHeader():
    print("=" * 50)

def ClearScreen():
    if os.name == "nt":
        os.system('cls')
    else:
        os.system('clear')

def export_data(data, export_type, filename):
    try:
        if export_type == "json":
            with open(filename, "w") as f:
                json.dump(data, f, indent=4)
            return True 
        
        elif export_type == "csv":
            if len(data) == 0:                                        
                return False
            
            keys = data[0].keys()

            with open(filename, "w", newline='') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=keys)
                writer.writeheader()
                writer.writerows(data)

            return True 
        
        else:
            return False 
        
    except Exception as e:
        print("Export failed:", e)
        return False 
    
def ExportLog(scan_results):
    log_data = scan_results

    if not log_data:
        print("No scan data available. Run AGLogSearch first to get data [AGExport]")
        input("Press Enter to continue... <> > ")
        return 

    loop = True
    while loop:
        ClearScreen()
        FancyHeader()
        print("AGLogDetect - Export Logs")
        FancyHeader()
        print("(1). Export as CSV")
        print("(2). Export as JSON")
        print("(3). Back to Main Menu")
        FancyHeader()

        choice = input("Select option (1-3): ")


        if choice == '1':
            export_type = "csv"
        elif choice == '2':
            export_type = "json"
        elif choice == '3':
            return 
        else:
            print("Invalid Choice!")
            input("Press Enter to continue...")
            continue 

        total_attempts = sum(item["attempts"] for item in log_data)
        unique_ips = len(set(item["ip"] for item in log_data))

        print("\nScan Data > ")
        print(f"    > Total brute-force attempts > {total_attempts}")
        print(f"    > Suspicious IPs detected > {unique_ips}")
        
        default_name = f"AGLogs_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.{export_type}"
        print(f"\nDefault filename: {default_name}")
        filename = input("Enter filename or press Enter to use default filename: ")

        if filename.strip() == "":
            filename = default_name

        full_path = os.path.join(os.getcwd(), filename)

        success = export_data(log_data, export_type, full_path)
        
        FancyHeader()

        if success:
            print(f"Logs exported successfully to:\n{full_path}")
        else:
            print("Failed to export logs")

        FancyHeader()
        input("Press Enter to continue...")