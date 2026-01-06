import sys
import re
import pandas as pd
from collections import defaultdict

try:
    from tabulate import tabulate
except ImportError:
    print("Please install tabulate: pip install tabulate")
    sys.exit(1)


def parse_rate(tool, cmd):
    if tool == "nmap":
        m = re.search(r"--min-rate\s+(\d+)", cmd)
        if m:
            return int(m.group(1))
        m = re.search(r"--max-rate\s+(\d+)", cmd)
        if m:
            return int(m.group(1))
    elif tool == "masscan":
        m = re.search(r"-r\s*(\d+)", cmd)
        if m:
            return int(m.group(1))
        m = re.search(r"--rate\s+(\d+)", cmd)
        if m:
            return int(m.group(1))
    elif tool == "rustscan":
        m = re.search(r"--rate\s+(\d+)", cmd)
        if m:
            return int(m.group(1))
        m = re.search(r"-b\s*(\d+)", cmd)
        if m:
            return int(m.group(1))
    return None


def parse_tries(tool, cmd):
    if tool == "nmap":
        m = re.search(r"--max-retries\s+(\d+)", cmd)
        return int(m.group(1)) if m else None
    elif tool == "masscan":
        m = re.search(r"--retries\s+(\d+)", cmd)
        return int(m.group(1)) if m else None
    elif tool == "rustscan":
        m = re.search(r"--tries\s+(\d+)", cmd)
        return (int(m.group(1)) - 1) if m else None
    return None


def main():
    if len(sys.argv) < 2 or len(sys.argv) > 3:
        print(f"Usage: {sys.argv[0]} <input_csv_file> [min_accuracy_percent]")
        sys.exit(1)

    input_file = sys.argv[1]
    min_accuracy = None
    if len(sys.argv) == 3:
        min_accuracy = float(sys.argv[2]) / 100.0

    df = pd.read_csv(input_file)

    required = ["RUNID", "tool", "cmd", "estimated_time", "ports_number"]
    for c in required:
        if c not in df.columns:
            raise KeyError(f"Missing column '{c}'. Found: {list(df.columns)}")

    df["tool"] = df["tool"].astype(str).str.strip()
    df["cmd"] = df["cmd"].fillna("").astype(str)

    df["rate"] = df.apply(lambda r: parse_rate(r["tool"], r["cmd"]), axis=1)
    df["tries"] = df.apply(lambda r: parse_tries(r["tool"], r["cmd"]), axis=1)

    df["ports_number"] = pd.to_numeric(df["ports_number"], errors="coerce")
    df["estimated_time"] = pd.to_numeric(df["estimated_time"], errors="coerce")

    df = df[df["ports_number"].notna()]
    df = df[df["ports_number"] != 0]

    # FIX: sum ports, but DO NOT sum time
    per_run = (
        df.groupby(["RUNID", "tool", "rate", "tries"], as_index=False)
          .agg(
              ports=("ports_number", "sum"),
              time=("estimated_time", "mean"),   # <-- FIX HERE
          )
    )

    table = []
    for (tool, rate, tries), g in per_run.groupby(["tool", "rate", "tries"]):
        runs = g["RUNID"].nunique()
        if runs < 20:
            continue

        avg_time = g["time"].mean()
        avg_ports = g["ports"].mean()
        avg_accuracy = avg_ports / 22.0

        if min_accuracy is not None and avg_accuracy < min_accuracy:
            continue

        table.append([
            tool,
            int(rate) if pd.notna(rate) else None,
            int(tries) if pd.notna(tries) else None,
            int(runs),
            float(avg_time),
            float(avg_ports),
            float(avg_accuracy),
        ])

    if min_accuracy is not None:
        table.sort(key=lambda x: x[4])
    else:
        table.sort(key=lambda x: (-x[6], x[4]))

    table_print = [
        [t, r, tr, rn, f"{tm:.2f}", f"{p:.2f}", f"{acc:.1%}"]
        for t, r, tr, rn, tm, p, acc in table
    ]

    headers = ["Tool", "Rate", "Tries", "Runs", "Time", "Ports", "Acc"]
    print(tabulate(table_print, headers=headers, tablefmt="github", numalign="right"))
    print(f"\nTotal groups: {len(table_print)}")


if __name__ == "__main__":
    main()
