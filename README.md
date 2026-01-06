# Network Scanning Performance Benchmarks

Comprehensive benchmarks comparing network port scanning tools across different environments and deployment strategies. Focuses on **open port discovery performance** for research and optimization purposes.

**Note**: For benchmarking and research only, not production use.

## Repository Structure

### [scan-stand/](scan-stand/)
Ansible-based penetration testing demo stand that deploys realistic multi-service environments across 4 hosts. Provides diverse targets for scanning benchmarks including databases, web services, and network protocols.

### [cloud-to-cloud/](cloud-to-cloud/)
Benchmarks nmap, masscan, and rustscan with parameter optimization for reliable port discovery. Includes performance analysis and CSV output with execution times.

### [home-to-cloud/](home-to-cloud/)
Cross-environment comparison between bare metal and Docker execution environments. Includes CSV to JSON conversion and statistical analysis tools.

### [parallelization/](parallelization/)
Single-machine parallelization strategies across multiple target hosts. Measures execution time, accuracy, and resource efficiency.

### [distributed-scan/](distributed-scan/)
[Falcoria](https://falcoria.github.io/falcoria-docs/) distributed cloud scanning benchmarks across 4-worker and 8-worker configurations with performance metrics.

### [extrapolation/](extrapolation/)
Performance scaling analysis from small-scale benchmarks to larger target sets. Linear scaling calculations and distributed deployment projections.

## Tools Evaluated

- **[nmap](https://nmap.org/)** - Traditional network mapper with comprehensive capabilities
- **[masscan](https://github.com/robertdavidgraham/masscan)** - High-speed port scanner for large-scale operations  
- **[rustscan](https://github.com/RustScan/RustScan)** - Modern Rust-based scanner focused on speed
- **[Falcoria](https://falcoria.github.io/falcoria-docs/)** - Distributed cloud scanning platform

## Methodology

**Scope**: Focuses exclusively on open port discovery phase (excludes service detection, OS fingerprinting, etc.)

**Environments**: Home, cloud, containerized (Docker), and distributed deployments

**Data**: Execution times, port discovery accuracy, parameter configurations, statistical analysis across multiple runs

## Getting Started

1. **[scan-stand/](scan-stand/)** - Deploy realistic target environment for testing
2. **[cloud-to-cloud/](cloud-to-cloud/)** - Basic single-tool parameter optimization
3. **[home-to-cloud/](home-to-cloud/)** - Environment comparison analysis  
4. **[parallelization/](parallelization/)** - Multi-target benchmarks
5. **[distributed-scan/](distributed-scan/)** - Distributed scanning evaluation
6. **[extrapolation/](extrapolation/)** - Performance scaling projections