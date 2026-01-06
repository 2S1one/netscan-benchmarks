import re
import os
import time
import subprocess
from enum import Enum

LOG_FILE = "scan_comparison.csv"
PARALLEL = 2  # number of concurrent processes

class ReportHeaders(Enum):
    runid = 'RUNID'
    procid = 'PROC_ID'
    tool = 'tool'
    estimated_time = 'estimated_time'
    cmd = 'cmd'
    port_number = 'ports_number'

KNOWN_PORTS_LIST = [
    {"ip": "138.197.134.30", "ports": [5432, 2222, 6379, 50500, 50999]},
    {"ip": "68.183.199.208", "ports": [27017, 2121, 50443, 53000, 50777]},
    {"ip": "165.227.35.55", "ports": [3306, 40998, 40999, 43210, 44888, 49222, 58777]},
    {"ip": "147.182.153.178", "ports": [33060, 43890, 44222, 44500, 45555]},
]

TARGET_GROUPS = [
    KNOWN_PORTS_LIST[0:2],
    KNOWN_PORTS_LIST[2:4],
]

nmap_cmd = "nmap --exclude-ports 22 -p- {hosts} --open -Pn -n --min-rate {nmap_rate} --max-rate {nmap_rate} --max-retries {max_retries} --max-rtt-timeout {nmap_timeout}"
masscan_cmd = "masscan -p 1-21,23-65535 {hosts} --rate {masscan_rate} --wait 0 --retries {max_retries}"
rustscan_cmd = "rustscan -e 22 -r 1-65535 -a {hosts} -b {batch_size} --tries {max_retries} -- --no-nmap"

RUNS = 30  # Number of times to run each configuration

scan_configs = {
    'nmap': [
        {'scan_rate': 4500, 'max_retries': 1, 'timeout': '1500ms'},
        {'scan_rate': 3800, 'max_retries': 1, 'timeout': '1500ms'},
        {'scan_rate': 3100, 'max_retries': 1, 'timeout': '1500ms'},
    ],
    'masscan': [
        {'scan_rate': 2000, 'max_retries': 0},
        {'scan_rate': 1600, 'max_retries': 0},
        {'scan_rate': 1200, 'max_retries': 0},
    ]
}

def ensure_csv_with_headers(pathfile):
    if not os.path.exists(pathfile):
        with open(pathfile, 'w') as f:
            f.write('RUNID,PROC_ID,tool,estimated_time,cmd,ports_number\n')

def get_ips_string_from_group(target_group, delimiter=' '):
    return delimiter.join(entry['ip'] for entry in target_group)

def count_open_ports_from_stream(process, tool):
    """Стриминговый подсчет портов без загрузки всего вывода в RAM"""
    count = 0
    masscan_unique = set()
    
    
    for line in iter(process.stdout.readline, ''):
        if tool == 'nmap':
            if re.search(r'^\d+/tcp\s+open\b', line):
                count += 1
        elif tool == 'masscan':
            match = re.search(r'Discovered open port (\d+)/tcp on ([\d.]+)', line)
            if match:
                port, ip = match.groups()
                pair = f"{ip}:{port}"
                if pair not in masscan_unique:
                    masscan_unique.add(pair)
            count = len(masscan_unique)
        elif tool == 'rustscan':
            if line.startswith('Open '):
                count += 1
    return count

def write_csv_row(pathfile, run_id, proc_id, tool, estimated_time, cmd, ports_number):
    with open(pathfile, 'a') as f:
        f.write(f'{run_id},{proc_id},{tool},{estimated_time},"{cmd}",{ports_number}\n')

def build_scan_command(tool, hosts, rate, max_retries, timeout=None):
    if tool == 'nmap':
        return nmap_cmd.format(hosts=hosts, nmap_rate=rate, max_retries=max_retries, nmap_timeout=timeout or '1500ms')
    elif tool == 'masscan':
        return masscan_cmd.format(hosts=hosts, masscan_rate=rate, max_retries=max_retries)
    raise ValueError(f"Unknown tool: {tool}")

def main():
    ensure_csv_with_headers(LOG_FILE)
    tools = ['nmap', 'masscan']
    run_counter = 0
    
    # Get maximum number of configurations across tools
    max_configs = max(len(scan_configs[tool]) for tool in tools)
    
    # Run configurations, alternating between tools for each run
    for config_idx in range(max_configs):
        for run in range(RUNS):
            for tool in tools:
                # Skip if this tool doesn't have this configuration index
                if config_idx >= len(scan_configs[tool]):
                    continue
                    
                config = scan_configs[tool][config_idx]
                scan_rate = config['scan_rate']
                max_retries = config['max_retries']
                timeout = config.get('timeout')
                
                run_counter += 1
                
                print(f"[RUN {run_counter}] {tool} - Config {config_idx + 1} - Iteration {run + 1}/{RUNS} (rate={scan_rate})")
                
                # Prepare commands for each target group
                commands = []
                for group_idx, target_group in enumerate(TARGET_GROUPS):
                    hosts = get_ips_string_from_group(target_group, delimiter=' ')
                    cmd = build_scan_command(tool, hosts, scan_rate, max_retries, timeout)
                    commands.append(cmd)
                
                # Execute commands in parallel (store per-process start time)
                processes = []
                for cmd in commands:
                    start_ts = time.time()
                    p = subprocess.Popen(
                        cmd, shell=True,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.DEVNULL,
                        text=True,
                        bufsize=1
                    )
                    processes.append((p, cmd, start_ts))

                # Wait for processes and collect results (per-process elapsed)
                max_elapsed = 0.0
                for idx, (p, cmd, start_ts) in enumerate(processes):
                    count_ports = count_open_ports_from_stream(p, tool)
                    p.wait()

                    elapsed = round(time.time() - start_ts, 2)
                    if elapsed > max_elapsed:
                        max_elapsed = elapsed

                    write_csv_row(LOG_FILE, run_counter, idx + 1, tool, elapsed, cmd, count_ports)

                print(f"[RUN {run_counter}] Completed in {round(max_elapsed, 2)}s")


if __name__ == "__main__":
    main()
