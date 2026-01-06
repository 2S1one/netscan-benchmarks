# Single-Machine Network Scanner Parallelization Benchmarks

This repository contains benchmarking scripts to evaluate and compare the performance of network port scanning tools (nmap, masscan, rustscan) using single-machine parallelization strategies.

## Purpose

Provides reproducible performance benchmarks for network scanning tools focused on optimizing open port discovery across multiple hosts. The benchmarks measure execution time, port detection accuracy, and resource efficiency under different parallelization configurations.

**Note**: This is intended for benchmark comparison and research purposes only, not for production network scanning.

## Scripts

### scan.py

Main benchmark execution script that:
- Orchestrates parallel scanning of predefined target groups across multiple IP addresses
- Tests various tool configurations with different scan rates, retry policies, and timeout settings
- Executes multiple benchmark runs to ensure statistical significance
- Captures performance metrics including execution time and detected port counts
- Outputs results to CSV format for analysis

### group_stats.py

Post-processing analysis script that:
- Parses and aggregates benchmark results from CSV files
- Extracts scan parameters (rates, retries) from command strings
- Calculates statistical summaries including average execution times and port detection rates
- Filters results by accuracy thresholds and run count requirements
- Generates formatted tables comparing tool performance across configurations

## Data Files

The `scan_results/` directory contains CSV files with benchmark data:

- **Columns**: Run ID, process ID, tool name, execution time, command string, detected port count
- **Content**: Raw timing and accuracy measurements from multiple benchmark iterations
- **Usage**: Input data for statistical analysis and performance comparison between scanning tools

## Benchmark Scope

These benchmarks focus exclusively on the **open port discovery phase** of network scanning. They do not include service detection, version scanning, or vulnerability assessment phases that scanning tools may perform in production environments.

The measurements capture only the time and accuracy required to identify which ports are open on target systems, providing a baseline comparison of tool efficiency for this specific scanning task.