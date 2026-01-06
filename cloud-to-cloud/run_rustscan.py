"""
Script to benchmark rustscan performance by testing different batch sizes
against known open ports to find the optimal batch size for complete port discovery.
"""

import os
import re
import time
import subprocess

LOG_FILE = "scan_results/rustscan.csv"
RUSTSCAN_BATCH_START = 53000
RUSTSCAN_BATCH_STEP = 2000
N_RUNS = 30

KNOWN_PORTS_LIST = [
    {"ip": "143.110.223.7", "ports": [5432, 2222, 6379, 50500, 50999]},
    {"ip": "147.182.157.118", "ports": [27017, 2121, 50443, 53000, 50777]},
    {"ip": "165.22.231.248", "ports": [3306, 40998, 40999, 43210, 44888, 49222, 58777]},
    {"ip": "142.93.156.194", "ports": [33060, 43890, 44222, 44500, 45555]},
]

def ensure_csv_with_headers(pathfile):
    if not os.path.exists(pathfile):
        with open(pathfile, 'w') as f:
            f.write('tool,estimated_time,cmd,ports_number\n')

def write_csv_row(pathfile, tool, estimated_time, cmd, ports_number):
    with open(pathfile, 'a') as f:
        f.write(f'{tool},{estimated_time},"{cmd}",{ports_number}\n')

def count_open_ports_rustscan(output):
    matches = re.findall(r'^Open \d+\.\d+\.\d+\.\d+:\d+', output, re.MULTILINE)
    return len(matches)

def execute_os_command(cmd):
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.returncode, result.stdout, result.stderr

def count_total_ports():
    return sum(len(entry["ports"]) for entry in KNOWN_PORTS_LIST)

def run_rustscan_confirmation():
    total_ports = count_total_ports()
    ensure_csv_with_headers(LOG_FILE)
    batch_size = RUSTSCAN_BATCH_START
    while True:
        for run in range(N_RUNS):
            cmd = f"rustscan -e 22 -r 1-65535 -a hosts.txt -b {batch_size} -- --no-nmap"
            print(f"Running: {cmd}")
            t0 = time.time()
            ret, out, err = execute_os_command(cmd)
            t1 = time.time()
            estimated_time = round(t1 - t0, 2)
            if ret != 0:
                print(f"Error: {err}")
                continue
            discovered_ports = count_open_ports_rustscan(out)
            write_csv_row(LOG_FILE, "rustscan", estimated_time, cmd, discovered_ports)
            if discovered_ports < total_ports:
                print(f"Run {run+1}: discovered_ports={discovered_ports} < total_ports={total_ports}. Decreasing batch size and retrying.")
                batch_size -= RUSTSCAN_BATCH_STEP
                if batch_size <= 0:
                    print("Batch size reached zero. Stopping.")
                    return
                break
        else:
            print(f"All ports found for batch size {batch_size} in all {N_RUNS} runs.")
            break

if __name__ == "__main__":
    run_rustscan_confirmation()
