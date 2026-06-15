import requests
from dotenv import load_dotenv

import platform
import argparse
import subprocess
import sys
import random
import csv
import time
import os
from datetime import datetime as dt
from typing import Dict, List, Optional

# Argument parsing
parser = argparse.ArgumentParser()
parser.add_argument("-p", "--page", type=int, required=False, default=1)
parser.add_argument("-s", "--start", type=int, required=False, default=201801)
parser.add_argument("-e", "--end", type=int, required=False, default=202622)
parser.add_argument("-w", "--wait", type=int, required=False, default=3)
parser.add_argument("-u", "--uf", required=False)
args = parser.parse_args()

# Configuration
load_dotenv()

API_KEY = os.environ["MOSQLIMATE_API_KEY"]
BASE_URL = "https://api.mosqlimate.org/api/datastore/climate/weekly"
START_EPIWEEK = args.start
END_EPIWEEK = args.end
START_PAGE = args.page
PER_PAGE = 300  # Maximum allowed
WAIT_SECONDS = args.wait  # Delay between requests to avoid rate limiting
CSV_FILENAME = "climate_weekly.csv"
LOG_FILENAME = "mosqlimate_scraper.log"

# All Brazilian states (UF codes)
BRAZILIAN_UFS = [ args.uf ] if args.uf else [
    'SC', 'SP', 'RS', 'BA', 'CE', 'DF', 'ES', 'GO', 'MA', 
    'MT', 'MS', 'TO', 'PA', 'PB', 'AC', 'PE', 'PI', 'RJ',
    'AM', 'RO', 'RR', 'AL', 'AP', 'SE', 'MG', 'RN', 'PR',
]

# CSV columns (based on API response fields)
CSV_COLUMNS = [
    "epiweek",
    "geocodigo",
    "temp_min_avg",
    "temp_med_avg",
    "temp_max_avg",
    "temp_amplit_avg",
    "precip_tot_sum",
    "umid_min_avg",
    "umid_med_avg",
    "umid_max_avg"
]

def play_error_sound():
    """
    Play a system beep or error sound when a request fails.
    Works on Windows, macOS, and Linux.
    """
    system = platform.system()
    
    try:
        if system == "Windows":
            # Windows: Use winsound
            import winsound
            winsound.Beep(1000, 500)  # Frequency 1000Hz, Duration 500ms
        elif system == "Darwin":  # macOS
            # macOS: Use system beep
            subprocess.run(['osascript', '-e', 'beep'], check=False)
        else:  # Linux and other Unix-like
            # Linux: Print bell character or use printf
            print('\a', end='', flush=True)  # ASCII bell character
            # Alternative: use 'beep' command if installed (uncomment if needed)
            # subprocess.run(['beep', '-f', '1000', '-l', '500'], check=False)
    except Exception as e:
        # Silent fail - don't let sound errors crash the script
        pass

def log_failed_request(uf: str, page: int, error_message: str, status_code: Optional[int] = None) -> None:
    """
    Log failed API requests to a plain text file with timestamp.
    """
    play_error_sound()

    timestamp = dt.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] UF: {uf}, Page: {page}"
    
    if status_code:
        log_entry += f", Status Code: {status_code}"
    
    log_entry += f", Error: {error_message}\n"
    
    try:
        with open(LOG_FILENAME, mode='a', encoding='utf-8') as log_file:
            log_file.write(log_entry)
    except Exception as e:
        print(f"  Warning: Could not write to log file: {e}")

def log_completed_uf(uf: str, total_pages: Optional[int] = None) -> None:
    """
    Log to a plain text file with timestamp when all data for a given UF has finished scraping.
    """

    timestamp = dt.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] Success: finished scraping data for {uf}."
    if total_pages:
        log_entry += f" Total pages: {total_pages}"
    log_entry += "\n"

    try:
        with open(LOG_FILENAME, mode='a', encoding='utf-8') as log_file:
            log_file.write(log_entry)
    except Exception as e:
        print(f"  Warning: Could not write to log file: {e}")

def fetch_page(uf: str, page: int) -> Optional[Dict]:
    """
    Fetch a single page of data from the API.
    Returns the JSON response dictionary, or None if request fails.
    """
    params = {
        "page": page,
        "per_page": PER_PAGE,
        "start": START_EPIWEEK,
        "end": END_EPIWEEK,
        "uf": uf,
    }
    headers = {
        "X-UID-Key": API_KEY,
    }
    try:
        response = requests.get(BASE_URL, params=params, headers=headers, timeout=60)
        response.raise_for_status()

        # Check for HTTP errors (4xx, 5xx)
        if response.status_code != 200:
            error_msg = f"HTTP {response.status_code}: {response.reason}"
            log_failed_request(uf, page, error_msg, response.status_code)
            return None

        consecutive_errors = 0
        return response.json()

    # Other error handling
    except requests.exceptions.Timeout as e:
        error_msg = f"Timeout error: {str(e)}"
        log_failed_request(uf, page, error_msg)
        return None
        
    except requests.exceptions.ConnectionError as e:
        error_msg = f"Connection error: {str(e)}"
        log_failed_request(uf, page, error_msg)
        return None
        
    except requests.exceptions.RequestException as e:
        error_msg = f"Request exception: {str(e)}"
        log_failed_request(uf, page, error_msg)
        return None
        
    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        log_failed_request(uf, page, error_msg)
        return None

def append_to_csv(items: List[Dict]) -> None:
    """
    Append a list of climate data items to the CSV file.
    Creates the file with header if it doesn't exist.
    """
    file_exists = os.path.isfile(CSV_FILENAME)
    
    with open(CSV_FILENAME, mode='a', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=CSV_COLUMNS)
        if not file_exists:
            writer.writeheader()
        for item in items:
            # Keep only the columns we want, in order
            row = {col: item.get(col) for col in CSV_COLUMNS}
            writer.writerow(row)

def process_uf(uf: str) -> int:
    """
    Process all pages for a single UF.
    Returns the number of items fetched for this UF.
    """
    print(f"\n{'='*60}")
    print(f"Processing UF: {uf}")
    print(f"{'='*60}")
    
    page = START_PAGE
    uf_total_items = 0
    consecutive_errors = 0
    
    while consecutive_errors <= 5:
        print(f"  Requesting page {page}...", end=" ", flush=True)
        data = fetch_page(uf, page)
        
        if not data:
            consecutive_errors += 1
            wait_time_error = 2*consecutive_errors*WAIT_SECONDS
            print(f"\nFailed. Waiting {wait_time_error} seconds before retry number {consecutive_errors}...", end=" ", flush=True)
            time.sleep(wait_time_error)
            continue
        
        consecutive_errors = 0
        items = data.get("items", [])
        if not items:
            print("No more items. Done with this UF.")
            break
        
        # Pagination info
        pagination = data.get("pagination")
        if pagination:
            current_page = pagination.get("page")
            total_pages = pagination.get("total_pages")
            total_items = pagination.get("total_items")
            if current_page and total_pages and current_page >= total_pages:
                print(f"  Completed UF {uf} - Last page ({current_page}/{total_pages})")
                log_completed_uf(uf, total_pages)
                break
        else:
            # If no pagination info and items < PER_PAGE, assume last page
            if len(items) < PER_PAGE:
                print(f"  Received fewer items than requested, assuming last page for UF {uf}.")
                log_completed_uf(uf)
                break

        # Append current page's data
        append_to_csv(items)
        uf_total_items += len(items)
        print(f"page {current_page}/{total_pages} -- received {len(items)} items of {total_items} (total for {uf}: {uf_total_items})")
        
        # Move to next page
        page += 1
        current_wait_time = random.uniform(WAIT_SECONDS*0.75, WAIT_SECONDS*1.25)
        print(f"  Waiting {current_wait_time} seconds before next page...")
        time.sleep(current_wait_time)
    else:
        print("Failed too many times, moving to next UF.")
    
    return uf_total_items

def main():
    print(f"Climate Data Fetcher for All Brazilian Municipalities")
    print(f"Epiweek range: {START_EPIWEEK} to {END_EPIWEEK}")
    print(f"Total UFs to process: {len(BRAZILIAN_UFS)}")
    print(f"Saving to: {CSV_FILENAME}")
    print(f"Error log: {LOG_FILENAME}")
    print(f"Delay between requests: {WAIT_SECONDS} seconds\n")

    # Initialize log file with header
    with open(LOG_FILENAME, mode='a', encoding='utf-8') as log_file:
        log_file.write(f"\n{'='*80}\n")
        log_file.write(f"NEW SESSION STARTED: {dt.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    total_items_all = 0
    start_time = time.time()
    
    for idx, uf in enumerate(BRAZILIAN_UFS, 1):
        print(f"\n[UF {idx}/{len(BRAZILIAN_UFS)}]")
        
        uf_items = process_uf(uf)
        total_items_all += uf_items
        
        # Wait between UFs to be respectful to the API
        if idx < len(BRAZILIAN_UFS):
            print(f"\nWaiting {WAIT_SECONDS} seconds before next UF...")
            time.sleep(WAIT_SECONDS)
    
    elapsed_time = time.time() - start_time
    print(f"\n{'='*60}")
    print(f"COMPLETED!")
    print(f"{'='*60}")
    print(f"Total items saved: {total_items_all}")
    print(f"Total UFs processed: {len(BRAZILIAN_UFS)}")
    print(f"Output file: {CSV_FILENAME}")
    print(f"Error log: {LOG_FILENAME}")
    print(f"Time elapsed: {elapsed_time:.2f} seconds")

    with open(LOG_FILENAME, mode='a', encoding='utf-8') as log_file:
        log_file.write(f"\nSESSION FINISHED: {dt.now().strftime('%Y-%m-%d %H:%M:%S')}. Time elapsed: {elapsed_time:.2f} seconds\n")
        log_file.write(f"{'='*80}\n\n")

if __name__ == "__main__":
    main()