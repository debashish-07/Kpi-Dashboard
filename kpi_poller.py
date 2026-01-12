import time
import os
import configparser
from datetime import datetime
from kpi_report import generate_report

# Load Config
config = configparser.ConfigParser()
config.read('config/config.properties')

DATA_DIR = config['General']['DATA_DIR']
PROMPT_FILE = os.path.join(DATA_DIR, config['General']['PROMPT_FILE'])
WORK_ORDERS_FILE = os.path.join(DATA_DIR, config['General']['WORK_ORDERS_FILE'])
DELIVERIES_FILE = os.path.join(DATA_DIR, config['General']['DELIVERIES_FILE'])

def log(message):
    print(f"[{datetime.now().strftime('%a %b %d %H:%M:%S %Y')}] --- {message} ---")

def main():
    print("Monitoring files:")
    print(f" - {PROMPT_FILE}")
    print(f" - {WORK_ORDERS_FILE}")
    print(f" - {DELIVERIES_FILE}")
    print("\nPoller started. Checking every 2 seconds.")
    print("Press Ctrl+C to stop.\n")
    
    last_mtime = 0
    
    while True:
        try:
            if os.path.exists(PROMPT_FILE):
                current_mtime = os.path.getmtime(PROMPT_FILE)
                
                if current_mtime > last_mtime:
                    if last_mtime != 0:
                        log("CHANGE DETECTED in initial startup. EXECUTING kpi_report.py")
                    else:
                        log("CHANGE DETECTED in initial startup. EXECUTING kpi_report.py")
                    
                    print("\n--- KPI Script Output ---")
                    
                    start_time = time.time()
                    metrics = generate_report(PROMPT_FILE)
                    end_time = time.time()
                    total_time = end_time - start_time
                    
                    print("\n========== EXECUTION SUMMARY ==========")
                    print(f"Gemini API call time : {metrics['ai_time']:.2f} sec")
                    print(f"JSON parse time      : 0.00 sec")
                    print(f"Output (CSV+PDF) time: {metrics['output_time']:.2f} sec")
                    print(f"TOTAL execution time : {total_time:.2f} sec")
                    print("=======================================\n")
                    
                    last_mtime = current_mtime
            
            time.sleep(2)
            
        except KeyboardInterrupt:
            print("\nStopping poller.")
            break
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(2)

if __name__ == "__main__":
    main()
