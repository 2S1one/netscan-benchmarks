import re
import os
import time
import subprocess

from enum import Enum


LOG_FILE = "scan_comparison.csv"


class ReportHeaders(Enum):
	tool = 'tool'
	estimated_time = 'estimated_time'
	cmd = 'cmd'
	port_number = 'ports_number'


KNOWN_PORTS_LIST = [
	{"ip": "143.110.223.7", "ports": [5432, 2222, 6379, 50500, 50999]},
	{"ip": "147.182.157.118", "ports": [27017, 2121, 50443, 53000, 50777]},
	{"ip": "165.22.231.248", "ports": [3306, 40998, 40999, 43210, 44888, 49222, 58777]},
	{"ip": "142.93.156.194", "ports": [33060, 43890, 44222, 44500, 45555]},
]


nmap_cmd = "nmap --exclude-ports 22 -p- {hosts} --open -Pn -n --min-rate {nmap_rate} --max-rate {nmap_rate} --max-retries {max_retries} --max-rtt-timeout {nmap_timeout}"
masscan_cmd = "masscan -p 1-21,23-65535 {hosts} --rate {masscan_rate} --wait 0 --retries {max_retries}"
rustscan_cmd = "ulimit -n 10000; /home/ubuntu/.cargo/bin/rustscan -e 22 -r 1-65535 -a {hosts} -b {batch_size} --tries {max_retries} -- --no-nmap"

# ----
RUNS = 30

scan_configs = {
    'nmap': [
        
        {'bottom_rate': 6000, 'top_rate': 9200, 'rate_step': 400, 'max_retries': 1, 'max-rtt-timeout': '1500ms'},
        {'bottom_rate': 2000, 'top_rate': 6000, 'rate_step': 400, 'max_retries': 0, 'max-rtt-timeout': '1500ms'},
    ],
    'masscan': [
        {'bottom_rate': 6000, 'top_rate': 9200, 'rate_step': 400, 'max_retries': 1},
        {'bottom_rate': 2000, 'top_rate': 6000, 'rate_step': 400, 'max_retries': 0},
    ],
    'rustscan': [
        {'bottom_rate': 6000, 'top_rate': 7800, 'rate_step': 100, 'max_retries': 2},
        {'bottom_rate': 4000, 'top_rate': 6000, 'rate_step': 100, 'max_retries': 1},
    ]
}

# ----
def ensure_csv_with_headers(pathfile):
    if not os.path.exists(pathfile):
        with open(pathfile, 'w') as f:
            f.write('tool,estimated_time,cmd,ports_number\n')


def get_ips_string(delimiter=' '):
	"""Return a comma-separated string of IPs from KNOWN_PORTS_LIST."""
	return delimiter.join(entry['ip'] for entry in KNOWN_PORTS_LIST)


def count_total_ports():
    """Count the total number of ports from the KNOWN_PORTS_LIST variable."""
    return sum(len(entry["ports"]) for entry in KNOWN_PORTS_LIST)


def write_csv_row(pathfile, tool, estimated_time, cmd, ports_number):
    """Append a row to the CSV file with tool, estimated_time, cmd, and ports_number."""
    with open(pathfile, 'a') as f:
        f.write(f'{tool},{estimated_time},"{cmd}",{ports_number}\n')


def execute_os_command(cmd):
    """Executes an OS command and returns (exit_code, stdout, stderr)."""
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.returncode, result.stdout, result.stderr


def read_file(path):
    with open(path, 'r') as f:
        return f.read()


def count_open_ports_by_tool(output, tool):
    if tool == 'nmap':
        matches = re.findall(r'^\d+/tcp\s+open\b', output, re.MULTILINE)
    elif tool == 'masscan':
        matches = re.findall(r'Discovered open port (\d+)/tcp on ([\d.]+)', output)
        unique_pairs = {f"{ip}:{port}" for port, ip in matches}
        matches = unique_pairs
    elif tool == 'rustscan':
        matches = re.findall(r'^Open \d+\.\d+\.\d+\.\d+:\d+', output, re.MULTILINE)
    else:
        matches = []
    return len(matches)


def build_scan_command(tool, hosts, rate, max_retries, timeout):
    if tool == 'nmap':
        cmd = nmap_cmd.format(hosts=hosts, nmap_rate=rate, max_retries=max_retries, nmap_timeout=timeout)
    elif tool == 'masscan':
        cmd = masscan_cmd.format(hosts=hosts, masscan_rate=rate, max_retries=max_retries)
    elif tool == 'rustscan':
        cmd = rustscan_cmd.format(hosts=hosts, batch_size=rate, max_retries=max_retries)
    else:
        raise ValueError(f"Unknown tool: {tool}")
    return cmd


def run_scan_cycle(bottom_rate, top_rate, rate_step, max_retries, tool, timeout=''):
    if tool == "rustscan":
        hosts = get_ips_string(delimiter=',')
    else:
        hosts = get_ips_string()

    for rate in range(bottom_rate, top_rate + 1, rate_step):
        for run in range(RUNS):
            cmd = build_scan_command(tool, hosts, rate, max_retries, timeout)
            print(f"Running: {cmd}")
            t0 = time.time()
            ret, stdout, err = execute_os_command(cmd)
            t1 = time.time()
            estimated_time = round(t1 - t0, 2)
            if ret != 0:
                print(f"Error: {err}")
                continue
            discovered_ports = count_open_ports_by_tool(stdout, tool)
            write_csv_row(LOG_FILE, tool, estimated_time, cmd, discovered_ports)


def run_nmap_scan():
    for config in scan_configs['nmap']:
        run_scan_cycle(config['bottom_rate'], config['top_rate'], config['rate_step'], config['max_retries'], tool='nmap', timeout=config['max-rtt-timeout'])


def run_masscan_scan():
    for config in scan_configs['masscan']:
        run_scan_cycle(config['bottom_rate'], config['top_rate'], config['rate_step'], config['max_retries'], tool='masscan')

def run_rustscan_scan():
    for config in scan_configs['rustscan']:
        run_scan_cycle(config['bottom_rate'], config['top_rate'], config['rate_step'], config['max_retries'], tool='rustscan')


def main():
    ensure_csv_with_headers(LOG_FILE)
    # Parameters for each tool
    tool_params = {
        'nmap': {'bottom_rate': 2000, 'top_rate': 8000, 'rate_step': 400, 'timeout': '1500ms'},
        'masscan': {'bottom_rate': 6000, 'top_rate': 12000, 'rate_step': 400, 'timeout': ''},
        'rustscan': {'bottom_rate': 4000, 'top_rate': 8000, 'rate_step': 400, 'timeout': ''}
    }
    tools = ['nmap', 'masscan', 'rustscan']
    MAX_SCAN_TIME = 200
    num_configs = min(len(scan_configs[t]) for t in tools)
    for config_idx in range(num_configs):
        # Get config for each tool
        configs = {tool: scan_configs[tool][config_idx] for tool in tools}
        # Initialize rates and active flags
        rates = {tool: configs[tool]['top_rate'] for tool in tools}
        bottom_rates = {tool: configs[tool]['bottom_rate'] for tool in tools}
        rate_steps = {tool: configs[tool]['rate_step'] for tool in tools}
        max_retries = {tool: configs[tool]['max_retries'] for tool in tools}
        timeouts = {tool: configs[tool].get('max-rtt-timeout', '') for tool in tools}
        active = {tool: True for tool in tools}
        while all(rates[tool] >= bottom_rates[tool] and active[tool] for tool in tools):
            for run in range(RUNS):
                for tool in tools:
                    if not active[tool] or rates[tool] < bottom_rates[tool]:
                        continue
                    if tool == "rustscan":
                        hosts = get_ips_string(delimiter=',')
                    else:
                        hosts = get_ips_string()
                    cmd = build_scan_command(tool, hosts, rates[tool], max_retries[tool], timeouts[tool])
                    print(f"Running: {cmd}")
                    t0 = time.time()
                    ret, stdout, err = execute_os_command(cmd)
                    t1 = time.time()
                    estimated_time = round(t1 - t0, 2)
                    if ret != 0:
                        print(f"Error: {err}")
                        continue
                    if estimated_time > MAX_SCAN_TIME:
                        print(f"Scan time {estimated_time}s exceeded {MAX_SCAN_TIME}s for {tool}. Logging and stopping further scans for this tool/config.")
                        write_csv_row(LOG_FILE, tool, estimated_time, cmd, count_open_ports_by_tool(stdout, tool))
                        active[tool] = False
                        break
                    discovered_ports = count_open_ports_by_tool(stdout, tool)
                    write_csv_row(LOG_FILE, tool, estimated_time, cmd, discovered_ports)
            # After RUNS cycles, decrease rate for all tools
            for tool in tools:
                if active[tool]:
                    rates[tool] -= rate_steps[tool]


if __name__ == "__main__":
    main()
