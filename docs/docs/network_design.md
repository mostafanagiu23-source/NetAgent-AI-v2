
# NetAgent AI - University Network Design

## 1. Purpose
The university enterprise network is the primary testing environment for NetAgent AI.

The system is designed to support different enterprise environments, not universities only.

## 2. Network Architecture
The network follows a hierarchical design using:
- Core Layer
- Access Layer
- Edge Router

The Distribution Layer is initially integrated into the Core Layer.

## 3. Network Devices

| Device | Model | Quantity |
|---|---|---:|
| Core Multilayer Switch | Cisco 3560 | 1 |
| Access Switch | Cisco 2960 | 4 |
| Edge Router | Cisco 2911 | 1 |
| Servers | Server-PT | 3 |
| End Devices | PC-PT | As required |

## 4. VLAN Design

| VLAN ID | Department | Network |
|---|---|---|
| 10 | Administration | 192.168.10.0/24 |
| 20 | Faculty | 192.168.20.0/24 |
| 30 | Computer Labs | 192.168.30.0/24 |
| 40 | Students Wi-Fi | 192.168.40.0/24 |
| 50 | Servers | 192.168.50.0/24 |
| 99 | Management | 192.168.99.0/24 |

Each VLAN will use the .1 address as its default gateway.

Guest VLAN 60 is planned as a future extension.

## 5. Server Infrastructure

| Server | IP Address | Role |
|---|---|---|
| DHCP/DNS Server | 192.168.50.10 | DHCP and DNS |
| Web Server | 192.168.50.20 | University Web Service |
| Syslog Server | 192.168.50.30 | Network Event Logging |

NetAgent AI monitoring host:
192.168.99.10

## 6. Network Services
- DHCP
- DNS
- HTTP
- Syslog
- Inter-VLAN Routing
- NAT
- Access Control Lists

## 7. Security Requirements
- Department network segmentation.
- Controlled inter-VLAN communication.
- Management network isolation.
- Access Control Lists.
- Secure administrative access where supported.

## 8. Monitoring Requirements
NetAgent AI should monitor:
- Device availability.
- Server availability.
- Gateway connectivity.
- Latency and packet loss.
- Network link failures.
- Service availability.
- Network events and anomalies.

## 9. Testing Scenarios
- Router failure.
- Network link failure.
- VLAN connectivity failure.
- DHCP service failure.
- DNS resolution failure.
- Web server failure.

## 10. Implementation Environment
Cisco Packet Tracer will be used for the initial network design and simulation.

Additional real-device integrations will be implemented and tested using supported management protocols and interfaces.

## 11. Future Extensions
- Guest VLAN.
- Additional network departments.
- SNMP monitoring.
- Remote device management.
- Advanced network analytics.
