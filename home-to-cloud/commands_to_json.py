
import sys
import re
import json
import csv

# Helper functions to parse command line

# Parse rate for each tool
def parse_rate(tool, cmd):
    if tool == 'nmap':
        # Try --min-rate, then --max-rate
        match = re.search(r'--min-rate\s+(\d+)', cmd)
        if match:
            return int(match.group(1))
        match = re.search(r'--max-rate\s+(\d+)', cmd)
        if match:
            return int(match.group(1))
    elif tool == 'masscan':
        match = re.search(r'-r\s*(\d+)', cmd)
        if match:
            return int(match.group(1))
        match = re.search(r'--rate\s+(\d+)', cmd)
        if match:
            return int(match.group(1))
    elif tool == 'rustscan':
            match = re.search(r'--rate\s+(\d+)', cmd)
            if match:
                return int(match.group(1))
            # Also check for -b argument
            match = re.search(r'-b\s*(\d+)', cmd)
            if match:
                return int(match.group(1))
    return None

def parse_time(cmd):
    match = re.search(r'--time\s+(\d+)', cmd)
    return int(match.group(1)) if match else None

def parse_tries(tool, cmd):
    if tool == 'nmap':
        match = re.search(r'--max-retries\s+(\d+)', cmd)
        return int(match.group(1)) if match else None
    elif tool == 'masscan':
        match = re.search(r'--retries\s+(\d+)', cmd)
        return int(match.group(1)) if match else None
    elif tool == 'rustscan':
        match = re.search(r'--tries\s+(\d+)', cmd)
        return int(match.group(1)) - 1 if match else None
    return None

def main():
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <input_file> <output_file>")
        sys.exit(1)
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    results = []
    with open(input_file, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            tool = row.get('tool')
            cmd = row.get('cmd', '')
            rate = parse_rate(tool, cmd)
            ports_val = row.get('ports_number')
            ports = int(ports_val) if ports_val not in (None, "") else None
            # Skip entries with 0 detected ports
            if ports == 0:
                continue
            time_val = row.get('estimated_time')
            time = float(time_val) if time_val not in (None, "") else None
            tries = parse_tries(tool, cmd)
            entry = {
                "tool": tool,
                "rate": rate,
                "ports": ports,
                "time": time,
                "tries": tries
            }
            results.append(entry)
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)

if __name__ == "__main__":
    main()
