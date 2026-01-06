import json
import sys
from collections import defaultdict
try:
    from tabulate import tabulate
except ImportError:
    print("Please install tabulate: pip install tabulate")
    exit(1)

def main():
    if len(sys.argv) < 2 or len(sys.argv) > 3:
        print(f"Usage: {sys.argv[0]} <input_json_file> [min_accuracy_percent]")
        sys.exit(1)
    input_file = sys.argv[1]
    min_accuracy = None
    if len(sys.argv) == 3:
        try:
            min_accuracy = float(sys.argv[2]) / 100.0
        except ValueError:
            print("Second argument must be a float representing percent accuracy (e.g., 99)")
            sys.exit(1)

    # Load data
    with open(input_file, "r") as f:
        data = json.load(f)

    # Group by (tool, rate, tries)
    groups = defaultdict(list)
    for entry in data:
        key = (entry["tool"], entry["rate"], entry["tries"])
        groups[key].append(entry)

    table = []
    for (tool, rate, tries), entries in groups.items():
        num_entries = len(entries)
        if num_entries < 20:
            continue
        avg_time = sum(e["time"] for e in entries if e["time"] is not None) / num_entries
        avg_ports = sum(e["ports"] for e in entries if e["ports"] is not None) / num_entries
        avg_accuracy = avg_ports / 22 if avg_ports is not None else None
        if min_accuracy is not None and (avg_accuracy is None or avg_accuracy < min_accuracy):
            continue
        table.append([
            tool,
            rate,
            tries,
            num_entries,
            avg_time,
            avg_ports,
            avg_accuracy
        ])

    # Sort by avg time if min_accuracy is provided, else by accuracy (desc), then time (asc)
    if min_accuracy is not None:
        table.sort(key=lambda x: x[4] if x[4] is not None else float('inf'))
    else:
        table.sort(key=lambda x: (-x[6] if x[6] is not None else float('-inf'), x[4] if x[4] is not None else float('inf')))

    # Format for printing with narrower columns
    table_print = [
        [row[0], row[1], row[2], row[3], f"{row[4]:.2f}", f"{row[5]:.2f}", f"{row[6]:.1%}" if row[6] is not None else "N/A"]
        for row in table
    ]
    headers = ["Tool", "Rate", "Tries", "Entries", "Time", "Ports", "Acc"]
    print(tabulate(table_print, headers=headers, tablefmt="github", numalign="right"))
    print(f"\nTotal groups: {len(table_print)}")

if __name__ == "__main__":
    main()
