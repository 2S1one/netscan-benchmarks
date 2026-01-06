# Network Scanning Performance Extrapolation Analysis

This repository contains scripts for extrapolating network scanning performance metrics from small-scale benchmarks to larger target sets. The analysis projects scanning times and speedup comparisons across different tools and environments.

## Purpose

This repository provides performance extrapolation calculations to estimate scanning times for larger target sets based on smaller benchmark results. The analysis compares various scanning tools and deployment scenarios to project performance at scale. **This is intended for performance modeling and research purposes, not for production planning.**

## Scripts

### 1000_table.py

Performance extrapolation script that:
- Takes baseline benchmark results from 4-target scans
- Extrapolates performance to 1000-target scenarios using linear scaling
- Compares scanning tools across different environments (home, cloud, distributed)
- Calculates speedup factors relative to baseline Nmap performance
- Generates formatted ASCII tables with projected execution times
- Includes distributed scaling calculations for multi-node deployments

## Analysis Scope

The extrapolation analysis focuses on **open port discovery performance** scaling across different tools and environments:

### Tools Compared
- **Nmap** - Traditional network mapper in default and optimized configurations
- **Masscan** - High-speed port scanner optimized for large-scale scanning  
- **RustScan** - Modern Rust-based scanner focused on speed and efficiency

### Environment Scenarios
- **Home Environment** - Local network scanning from single host
- **Cloud Environment** - Cloud-based scanning with optimized network performance
- **Distributed** - Multi-node distributed scanning using 4 and 10 worker nodes

## Output Format

The script generates comparison tables showing:
- **T@4** - Baseline execution time for 4-target scans
- **T@1000** - Extrapolated execution time for 1000-target scans (formatted as human-readable time)
- **Speed** - Performance speedup factor compared to baseline Nmap default configuration

## Extrapolation Method

Performance scaling uses linear extrapolation based on target count ratio (250x scale factor from 4 to 1000 targets). Distributed scaling incorporates inverse linear scaling based on node count for parallel processing efficiency.

## Limitations

- Linear scaling assumptions may not reflect real-world network conditions
- Does not account for network congestion or rate limiting at scale
- Distributed scaling assumes perfect parallelization without overhead
- Results are projections based on controlled benchmark environments