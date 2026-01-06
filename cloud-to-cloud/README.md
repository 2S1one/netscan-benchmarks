# Port Scanner Performance Benchmark

This repository contains scripts for benchmarking the open port discovery performance of `nmap`, `masscan`, and `rustscan`. The benchmarks focus on parameter optimization to achieve reliable port discovery against known targets.

## Purpose

This repository is designed for reproducible benchmarks and performance comparisons between scanning tools. **It is not intended as a production scanning framework.** The scripts systematically test parameter configurations to identify optimal settings for complete port discovery.

## Scripts

### run_nmap.py
Benchmarks nmap's `--min-rate` parameter by iteratively adjusting scan rates until all target ports are consistently discovered.

### run_masscan.py
Tests masscan's `--rate` parameter optimization, decreasing scan rates when port discovery is incomplete.

### run_rustscan.py
Evaluates rustscan's batch size parameter with nmap integration disabled to isolate port discovery performance.

### analyze_scan_results.py
Processes benchmark results to identify scan configurations that achieve complete port discovery and calculates performance statistics.

## CSV Output

The CSV files in `scan_results/` contain benchmark data with execution times, command parameters, and discovered port counts for each test run. This data enables analysis of the trade-offs between scan speed and discovery reliability.

## Scope

The benchmarks focus exclusively on **open port discovery** performance. Service detection, OS fingerprinting, and other scanning phases are disabled to isolate port scanning efficiency.