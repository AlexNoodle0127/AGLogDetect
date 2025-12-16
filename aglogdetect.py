import os 
import time 

from logsearch import start_aglogsearch
from AGLogExport import ExportLog


# =============================================
# Utitly Functions used by me for easier coding
# ============================================

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def header(title="AGLogDetect"):
    print("=" * 60)
    print(title.center(60))
    print("=" * 60)


# ================================================
# Main Menu Logic
# ===============================================

def main_menu():
    while True:
        clear_screen()
        header("AGLogDetect v1.0.0")

        print("(1) AGLogSearch")
        print("(2) AGLogExport")
        print("(3) Exit AGLogDetect")
        print("=" * 60)

        choice = input("Select an option (1-6): ").strip()

        if choice == '1':
            last_scan_results = start_aglogsearch()
            
        elif choice == '2':
            clear_screen()
            ExportLog(last_scan_results)

        elif choice == '3':
            clear_screen()
            header("Exiting AGLogDetect...")
            time.sleep(1)
            return 
                 
        else:
            print("\n Invalid Option, please enter a number between 1-6")
            input("Press Enter to continue")

if __name__ == "__main__":
    clear_screen()
    header("Starting AGLogDetect...")
    time.sleep(1)
    main_menu()
    