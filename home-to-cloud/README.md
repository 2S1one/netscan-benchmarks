# Network Scanning Tool Benchmarks

This repository provides reproducible benchmarks comparing open port discovery performance across different network scanning tools and environments. The analysis focuses specifically on the port scanning phase and is designed for research and comparison purposes, not production deployments.

## Repository Structure

### Scripts

- **[scan_bare_metal.py](scan_bare_metal.py)** - Automated benchmark execution script optimized for native host environments with higher performance configurations
- **[scan_docker.py](scan_docker.py)** - Automated benchmark execution script configured for containerized Docker environments with adjusted parameters
- **[commands_to_json.py](commands_to_json.py)** - Converts raw benchmark CSV data into structured JSON format by extracting tool configurations (rate limits, retry counts) from command lines and normalizing performance metrics
- **[group_stats.py](group_stats.py)** - Aggregates benchmark results from JSON files by tool configuration and generates statistical summaries with accuracy and performance metrics

### Data

- **[bare_metal/](bare_metal/)** - Contains benchmark results from native host execution
  - `scan_comparison.csv` - Raw benchmark data with tool commands, execution times, and port discovery counts
  - `scan_comparison.json` - Processed data in normalized JSON format
- **[docker/](docker/)** - Contains benchmark results from containerized execution
  - `merged.csv` - Raw benchmark data from Docker environment
  - `merged.json` - Processed containerized benchmark data

## CSV Data Format

The CSV files contain benchmark execution records with the following fields:
- `tool` - Scanner tool name (nmap, masscan, rustscan)
- `estimated_time` - Scan execution time in seconds
- `cmd` - Complete command line with parameters used for the scan
- `ports_number` - Number of open ports discovered during the scan

## Benchmark Scope

These benchmarks evaluate only the **open port discovery phase** of network scanning. Service detection, OS fingerprinting, and vulnerability scanning phases are excluded from the analysis. Results provide comparative performance data for scanning tool selection and configuration optimization in controlled research environments.

## Tools Compared

- **nmap** - Traditional network mapper with comprehensive scanning capabilities
- **masscan** - High-speed port scanner optimized for large-scale scanning
- **rustscan** - Modern Rust-based scanner focused on speed and efficiency

Performance metrics include scan duration, port discovery accuracy.