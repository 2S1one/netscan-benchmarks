# Penetration Testing Demo Stand

Ansible-based deployment system that creates a realistic multi-service environment for penetration testing practice and network scanning benchmarks.

## Purpose

Deploys diverse services across multiple hosts to simulate real-world network environments for:
- Penetration testing practice and training
- Network scanning tool benchmarks (nmap, masscan, rustscan)
- Security assessment methodology validation

## Architecture

- **4 target hosts** with different service configurations
- **Automated deployment** via Ansible playbooks
- **Containerized services** using Docker Compose
- **Auto-restart** cron jobs for service reliability

## Deployed Services

### Config 1 (Host 1)
- **PostgreSQL** (5432) - Database with demo credentials
- **Redis** (6379) - In-memory cache with password auth
- **OpenSSH** (2222) - SSH service with password access
- **HTTP Server** (50500) - Static file server
- **Echo TCP** (50999) - TCP echo service

### Config 2 (Host 2) 
- **MongoDB** (27017) - NoSQL database with admin user
- **FTP** (2121) - File transfer with demo credentials
- **JSON-RPC** (50443) - Mock RPC service
- **DNS over TCP** (53000) - Custom DNS responder
- **Echo TCP** (50777) - TCP echo service

### Config 3 (Host 3)
- **MariaDB** (3306) - MySQL-compatible database
- **SMTP** (40999) - MailHog SMTP server
- **gRPC Mock** (43210) - Simulated gRPC service
- **HTTP Index** (44888) - Directory listing server  
- **FTP Simulator** (49222) - HTTP-based FTP simulation
- **Echo TCP** (58777) - TCP echo service

### Config 4 (Host 4)
- **MySQL** (33060) - Standard MySQL database
- **OpenLDAP** (43890) - Directory service
- **SMB Mock** (44500) - Simulated SMB service
- **NATS** (44222) - Message queue system
- **SOCKS5 Proxy** (45555) - Proxy service with auth

## Usage

### Deploy Stand
```bash
ansible-playbook -i ansible/inventory/hosts.ini ansible/deploy.yml
```

### Target Configuration
Update `ansible/inventory/hosts.ini` with your target host IPs before deployment.

## Security Notes

- **Demo credentials only** - All passwords are dummy values for testing
- **Isolated environment recommended** - Deploy in controlled lab networks
- **Regular restarts** - Services automatically restart every 6 hours
- **No production use** - Designed exclusively for testing and education

## Testing Applications

This stand provides realistic targets for:
- **Port scanning** optimization and benchmarking
- **Service enumeration** practice
- **Authentication testing** against various protocols
- **Network reconnaissance** methodology development