"""
Script to benchmark nmap performance by testing different scan rates
against known open ports to find the optimal rate for complete port discovery.
"""


import os
import re
import time
import subprocess

LOG_FILE = "scan_results/nmap.csv"
NMAP_OUTPUT_FILE = "nmap_output.txt"
START_MIN_RATE = 53000
MIN_RATE_STEP = 2000
N_RUNS = 30

KNOWN_PORTS_LIST = [
    {"ip": "143.110.223.7", "ports": [5432, 2222, 6379, 50500, 50999]},
    {"ip": "147.182.157.118", "ports": [27017, 2121, 50443, 53000, 50777]},
    {"ip": "165.22.231.248", "ports": [3306, 40998, 40999, 43210, 44888, 49222, 58777]},
    {"ip": "142.93.156.194", "ports": [33060, 43890, 44222, 44500, 45555]},
]

def get_ips_string():
    return ' '.join(entry['ip'] for entry in KNOWN_PORTS_LIST)

def ensure_csv_with_headers(pathfile):
    if not os.path.exists(pathfile):
        with open(pathfile, 'w') as f:
            f.write('tool,estimated_time,cmd,ports_number\n')

def write_csv_row(pathfile, tool, estimated_time, cmd, ports_number):
    with open(pathfile, 'a') as f:
        f.write(f'{tool},{estimated_time},"{cmd}",{ports_number}\n')

def count_open_ports_by_regex(output):
    matches = re.findall(r'^\d+/tcp\s+open\b', output, re.MULTILINE)
    return len(matches)

def execute_os_command(cmd):
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.returncode, result.stdout, result.stderr

def count_total_ports():
    return sum(len(entry["ports"]) for entry in KNOWN_PORTS_LIST)

def read_file(path):
    with open(path, 'r') as f:
        return f.read()

def run_nmap_confirmation():
    hosts = get_ips_string()
    total_ports = count_total_ports()
    ensure_csv_with_headers(LOG_FILE)
    min_rate = START_MIN_RATE
    while True:
        for run in range(N_RUNS):
            cmd = f"sudo nmap --exclude-ports 22 -p- {hosts} --open -Pn -n --min-rate {min_rate} --max-retries 1 -oN {NMAP_OUTPUT_FILE}"
            print(f"Running: {cmd}")
            t0 = time.time()
            ret, _, err = execute_os_command(cmd)
            t1 = time.time()
            estimated_time = round(t1 - t0, 2)
            if ret != 0:
                print(f"Error: {err}")
                continue
            nmap_out = read_file(NMAP_OUTPUT_FILE)
            discovered_ports = count_open_ports_by_regex(nmap_out)
            write_csv_row(LOG_FILE, "nmap", estimated_time, cmd, discovered_ports)
            if discovered_ports < total_ports:
                print(f"Run {run+1}: discovered_ports={discovered_ports} < total_ports={total_ports}. Decreasing min-rate and retrying.")
                # Copy NMAP_OUTPUT_FILE to a new file for this failed run
                failed_report = f"nmap_output_failed_minrate{min_rate}_run{run+1}.txt"
                import shutil
                shutil.copy(NMAP_OUTPUT_FILE, failed_report)
                min_rate -= MIN_RATE_STEP
                if min_rate <= 0:
                    print("Min-rate reached zero. Stopping.")
                    return
                break
        else:
            print(f"All ports found for min-rate {min_rate} in all {N_RUNS} runs.")
            break

if __name__ == "__main__":
    run_nmap_confirmation()
