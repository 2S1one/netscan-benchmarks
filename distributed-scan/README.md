# Falcoria Scan Performance Benchmarks

This repository contains benchmark data and analysis tools for evaluating [Falcoria](https://falcoria.github.io/falcoria-docs/) distributed cloud scanning performance. The benchmarks focus specifically on the open port discovery phase of network scanning operations.

## Purpose

This repository provides reproducible benchmarks for comparing Falcoria's scanning performance under different configurations. It is designed for research and development purposes to optimize scanning parameters and worker configurations, not for production use.

## Files

### Scripts

- **[analyze_scan_results.py](analyze_scan_results.py)** - Data analysis tool that processes CSV benchmark files to calculate average execution times and port discovery statistics for scan rates with sufficient sample sizes.

### Benchmark Data

- **[scan_results/4_workers.csv](scan_results/4_workers.csv)** - Performance measurements from scanning runs using 4 worker instances
- **[scan_results/8_workers_sharding.csv](scan_results/8_workers_sharding.csv)** - Performance measurements from scanning runs using 8 worker instances with sharding enabled

## CSV Data Format

Each CSV file contains scan performance metrics with the following columns:

- `run` - Sequential run identifier for the test iteration
- `rate` - Scanning rate (packets per second) used for the test
- `tries` - Number of retry attempts (configuration parameter)
- `time` - Total execution time in seconds for the scan
- `ports` - Number of open ports discovered during the scan

## Benchmark Scope

These benchmarks measure only the **open port discovery phase** of network scanning. They do not include service detection, OS fingerprinting, or other advanced scanning features that Falcoria may support.

## Usage

Run the analysis script to process benchmark data:

```bash
python3 analyze_scan_results.py
```

The script identifies scan configurations with sufficient statistical samples and reports average performance metrics for reproducible comparison between different worker configurations.

## Note

This repository is intended for benchmarking and comparison purposes only. For production deployments of Falcoria, refer to the [official documentation](https://falcoria.github.io/falcoria-docs/).