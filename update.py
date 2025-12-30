import schedule
import time
import subprocess
import datetime as dt
from pathlib import Path
import shutil
import sys
import traceback
import csv
import kagglehub

#config
DATASET_ID = "junaidmohammad9248/cisa-cve-vulnrichment"
TARGET_FILENAME = "cve_data.csv"

BASE_DIR = Path(__file__).resolve().parent
LOG_TXT = BASE_DIR / "last_update.log"
LOG_CSV = BASE_DIR / "update_history.csv"

#logging function...keeps a log of every update
def log_txt(msg: str) -> None:
    now = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{now}] {msg}"
    print(line)
    with open(LOG_TXT, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def log_csv(status: str, message: str) -> None:
    now = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    file_exists = LOG_CSV.exists()

    with open(LOG_CSV, "a", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["timestamp", "status", "message"])
        writer.writerow([now, status, message])

#update code
def find_source_csv(download_dir: Path) -> Path:
    candidate = download_dir / TARGET_FILENAME
    if candidate.exists():
        return candidate

    csv_files = list(download_dir.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError("No CSV files found after download.")

    #newest CSV file
    return max(csv_files, key=lambda p: p.stat().st_mtime)


def perform_update():
    """Runs the CVE update process and logs everything."""
    log_txt("=== CVE auto-update started ===")
    log_csv("START", "Auto-update started")

    try:
        #downloading dataset
        log_txt(f"Downloading dataset: {DATASET_ID}")
        download_path = Path(kagglehub.dataset_download(DATASET_ID))
        log_txt(f"Dataset downloaded to: {download_path}")

        #picking csv file
        src_csv = find_source_csv(download_path)
        log_txt(f"Using CSV: {src_csv.name}")

        #copying to project dir
        dest_csv = BASE_DIR / TARGET_FILENAME
        shutil.copy2(src_csv, dest_csv)
        log_txt(f"Updated local file: {dest_csv}")

        log_txt("=== Update completed successfully ===")
        log_csv("SUCCESS", f"Updated from {src_csv.name}")

    except Exception as e:
        msg = f"ERROR: {e}"
        log_txt(msg)
        traceback.print_exc(file=sys.stdout)
        log_csv("ERROR", str(e))
        log_txt("=== Update FAILED ===")

#schedular section
def run_scheduled_update():
    print("Running scheduled update...")
    perform_update()
    print("Done.\n")


#scedule daily
schedule.every().day.at("08:00").do(run_scheduled_update)

print("Auto-update scheduler started. Runs every day at 8:00.")
log_txt("Scheduler started (daily at 8:00).")

#loop forever
while True:
    schedule.run_pending()
    time.sleep(1)
