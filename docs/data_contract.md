
# NetAgent AI - Data Contract

## 1. Purpose
This document defines the standard data structure exchanged between NetAgent AI modules.

All modules must follow this contract to ensure consistent communication and successful integration.

## 2. General Rules
- Use Python-compatible data types.
- Use clear and consistent field names.
- Missing values must be represented as null (None in Python).
- Every observation must include a timestamp.
- Units must be clearly specified.
- Do not assume missing data means a healthy network.

## 3. Network Observation

A Network Observation represents one collected measurement or test result.

### Required Fields

| Field | Type | Description |
|---|---|---|
| observation_id | string | Unique observation identifier |
| timestamp | string | Time when the observation was collected |
| source | string | Device or system that produced the observation |
| metric_name | string | Name of the measured metric |
| value | number or null | Measured value |
| unit | string | Measurement unit |
| status | string | Result status |

## 4. Supported Status Values

| Status | Meaning |
|---|---|
| normal | Measurement is within expected limits |
| warning | Measurement indicates a possible problem |
| critical | Measurement indicates a serious problem |
| unknown | Measurement is unavailable or cannot be evaluated |

## 5. Initial Supported Metrics

| Metric | Unit | Expected Range or Values |
|---|---|---|
| cpu_usage | percent | 0 to 100 |
| memory_usage | percent | 0 to 100 |
| latency | ms | 0 or greater |
| gateway_ping | boolean | true or false |
| dns_resolution | boolean | true or false |

## 6. Data Validation Rules
- CPU and memory usage must be between 0 and 100.
- Latency must not be negative.
- Gateway ping and DNS resolution must be boolean values.
- Unknown metric names must not be silently accepted.
- Invalid observations must be rejected with a clear reason.
- Missing values must not be treated as zero.

## 7. Module Responsibilities

### Data Collector
Collects measurements and produces observations following this contract.

### Monitoring Engine
Evaluates observations and determines network health.

### Fault Detection Engine
Identifies abnormal conditions based on observations.

### Diagnostic Engine
Analyzes detected faults and identifies possible root causes.

### Recommendation Engine
Generates troubleshooting recommendations.

### Dashboard
Displays monitoring and diagnostic results.

## 8. Versioning
- Current version: 1.0
- Any breaking change must be discussed with the team.
- All modules must use the same approved contract version.

## 9. Important Note
This contract defines the initial MVP data format.

Additional metrics and fields may be introduced later through coordinated updates.

## 10. Observation Design Decision

Each Network Observation represents exactly one metric measurement.

A single device may produce multiple observations during one collection cycle.

For example:
- One observation for CPU usage.
- One observation for memory usage.
- One observation for gateway connectivity.
- One observation for DNS resolution.

This design makes validation, monitoring, fault detection, and analysis easier.

The Data Collector may return a list of observations, but each observation must follow the individual structure defined in this document.
