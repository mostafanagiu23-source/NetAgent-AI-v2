# NetAgent AI
## Universal Enterprise Network Monitoring and Intelligent Troubleshooting System

NetAgent AI is a network monitoring and intelligent troubleshooting prototype designed to collect network observations, validate monitoring data, store results, and identify potential network issues through an explainable rule-based diagnosis engine.

The project demonstrates a modular architecture for enterprise network monitoring using Python, SQLite, SNMP, ICMP, and Streamlit.

## 1. Project Objectives

- Monitor a predefined inventory of network devices.
- Collect device availability observations using SNMP and ICMP.
- Validate observations before storing them.
- Maintain a historical record of monitoring results.
- Detect potential network issues using rule-based diagnosis.
- Display monitoring results through a web dashboard.

## 2. System Architecture

The system consists of the following main components:

### Data Collection
- SNMP Collector: attempts to retrieve device information through SNMP.
- ICMP Collector: checks device reachability using ping.

### Core Processing
- Data Validator: validates observation fields, metrics, sources, and values.
- Data Processor: converts collector results into standardized observations.
- Database: stores validated observations in SQLite.
- Diagnosis Engine: analyzes observations and generates diagnostic results.

### Dashboard
- Streamlit dashboard.
- Device health overview.
- Monitoring observations.
- Monitoring source statistics.
- Intelligent diagnosis results.
- Automatic dashboard refresh.

## 3. Technologies Used

- Python
- SQLite
- Streamlit
- PySNMP
- ICMP / Windows Ping
- Pandas
- Cisco Packet Tracer
- GNS3

## 4. Project Structure

```text
NetAgent-AI-v2/
│
├── docs/
│   ├── data_contract.md
│   ├── development_rules.md
│   ├── network_design.md
│   ├── project_overview.md
│   └── system_architecture.md
│
├── network/
│   ├── NetAgent_Lab/
│   └── NetAgent_AI_University_Network.pkt
│
├── src/
│   ├── collector/
│   │   ├── device_inventory.py
│   │   ├── snmp_collector.py
│   │   ├── icmp_collector.py
│   │   └── monitoring_worker.py
│   │
│   ├── core/
│   │   ├── database.py
│   │   ├── data_processor.py
│   │   ├── data_validator.py
│   │   └── diagnosis_engine.py
│   │
│   ├── dashboard/
│   ├── main.py
│   └── test_validator.py
│
├── netagent.db
├── requirements.txt
└── README.md
```

## 5. Installation

Clone the repository:

```bash
git clone https://github.com/mostafanagiu23-source/NetAgent-AI-v2.git
cd NetAgent-AI-v2
```

Create and activate a virtual environment:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
py -m pip install -r requirements.txt
```

## 6. Running the System

### Run the Monitoring Worker

```powershell
py -m src.collector.monitoring_worker
```

The worker periodically:
1. Collects SNMP results.
2. Collects ICMP results.
3. Converts results into standardized observations.
4. Validates observations.
5. Stores accepted records in the database.

The monitoring interval is configured in `monitoring_worker.py`.

### Run the Dashboard

Open another terminal with the virtual environment activated:

```powershell
py -m streamlit run src/main.py
```

The dashboard displays the monitoring data stored in the SQLite database.

## 7. Testing

Run the data validation tests:

```powershell
py -m src.test_validator
```

Run a single monitoring cycle:

```powershell
py -c "from src.collector.monitoring_worker import run_monitoring_cycle; run_monitoring_cycle()"
```

The monitoring cycle reports:
- Number of devices checked.
- SNMP observations.
- ICMP observations.
- Total observations.
- Successfully saved records.
- Rejected observations.
- Database save errors.

## 8. Current Implementation Status

The implemented prototype supports:

- Modular SNMP and ICMP collectors.
- Standardized observation processing.
- Batch data validation.
- SQLite historical storage.
- Rule-based diagnostic analysis.
- Continuous monitoring worker.
- Streamlit monitoring dashboard.

A successful monitoring cycle has been tested with six configured devices, generating twelve observations (six SNMP and six ICMP), with records successfully saved and no rejected observations in that test.

## 9. Current Limitations

- SNMP and ICMP results depend on device accessibility and network configuration.
- The configured Packet Tracer device addresses did not return ICMP responses to the Windows monitoring host during testing.
- Lack of an ICMP response does not conclusively prove that a device is offline; ICMP may be blocked or unavailable.
- SNMP responses were not successfully received from the configured devices by the Python monitoring environment during testing.
- CPU and memory utilization, DNS performance, and latency metrics are not yet collected from the configured network devices.
- The diagnosis engine currently uses explainable rule-based logic; it does not use a trained machine learning model.
- The current implementation is a functional prototype and requires further integration and testing before production deployment.

## 10. Future Improvements

- Improve SNMP connectivity and device information collection.
- Add real CPU, memory, interface, and traffic monitoring.
- Integrate Syslog monitoring.
- Add historical trend analysis.
- Develop machine learning-based anomaly detection.
- Expand troubleshooting recommendations.
- Add controlled network configuration actions with administrator approval.

## 11. Project Goal

NetAgent AI aims to provide a unified platform for enterprise network monitoring and intelligent troubleshooting by combining automated data collection, structured processing, historical storage, and explainable diagnostic analysis.