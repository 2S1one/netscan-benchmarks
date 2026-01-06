TARGETS_BASE = 4
TARGETS = 1000
SCALE = TARGETS / TARGETS_BASE  # 250.0

DISTRIBUTED_BASE_NODES = 4
DISTRIBUTED_TARGET_NODES = 10

tools_4 = [
    ("Nmap (home, default)", 464.70),
    ("Nmap (home)", 71.27),
    ("Masscan (home)", 85.72),
    ("RustScan (home)", 787.75),
    ("Nmap (cloud)", 17.49),
    ("Masscan (cloud)", 18.03),
    ("RustScan (cloud)", 16.39),
    ("Distributed, 4 nodes", 5.38),
]


def human_time(seconds: float) -> str:
    s = int(round(seconds))
    h = s // 3600
    m = (s % 3600) // 60
    sec = s % 60
    return f"{h}h {m:02d}m {sec:02d}s"


def ascii_table(headers, rows):
    widths = [len(h) for h in headers]
    for r in rows:
        for i, v in enumerate(r):
            widths[i] = max(widths[i], len(str(v)))

    def fmt(r):
        return "| " + " | ".join(str(v).ljust(widths[i]) for i, v in enumerate(r)) + " |"

    sep = "|-" + "-|-".join("-" * w for w in widths) + "-|"
    out = [fmt(headers), sep]
    out += [fmt(r) for r in rows]
    return "\n".join(out)


def add_distributed_scaled_row(items, base_nodes, target_nodes, base_label):
    base_time_4 = None
    for name, t4 in items:
        if name == base_label:
            base_time_4 = t4
            break
    if base_time_4 is None:
        raise ValueError(f"Base distributed row not found: {base_label}")

    scaled_time_4 = base_time_4 * (base_nodes / target_nodes)
    items.append((f"Distributed, {target_nodes} nodes", scaled_time_4))


add_distributed_scaled_row(
    tools_4,
    DISTRIBUTED_BASE_NODES,
    DISTRIBUTED_TARGET_NODES,
    "Distributed, 4 nodes",
)

baseline_time_4 = next(t for name, t in tools_4 if name == "Nmap (home, default)")
baseline_1000 = baseline_time_4 * SCALE

rows = []
for tool, t4 in tools_4:
    t1000 = t4 * SCALE
    speedup = baseline_1000 / t1000
    rows.append([
        tool,
        f"{t4:.2f}s",
        human_time(t1000),
        f"x{speedup:.1f}",
    ])

headers = ["Tool", "T@4", f"T@{TARGETS}", "Speed"]
print(ascii_table(headers, rows))
