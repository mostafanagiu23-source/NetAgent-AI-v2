
def diagnose_observation(observation):
    """
    Analyze a network observation and return an explainable diagnosis.
    """

    metric = observation["metric"]
    value = float(observation["value"])
    device_name = observation["device_name"]
    source = observation.get("source", "")
    observation_status = observation.get("status", "unknown")

    if observation_status == "unknown":
        return {
            "device": device_name,
            "severity": "unknown",
            "problem": "Device status could not be verified",
            "recommendation": (
                "Verify the device using another monitoring method "
                "such as ICMP, SSH, or REST API."
            )
        }

    if metric == "device_availability":

        if source == "ICMP":
            if value == 0:
                return {
                    "device": device_name,
                    "severity": "critical",
                    "problem": "Device is unreachable through ICMP",
                    "recommendation": (
                        "Check device connectivity, network links, "
                        "and routing."
                    )
                }

            return {
                "device": device_name,
                "severity": "normal",
                "problem": "Device is reachable through ICMP",
                "recommendation": "Continue monitoring the device."
            }

        if source == "SNMP":
            if value == 0:
                return {
                    "device": device_name,
                    "severity": "unknown",
                    "problem": "No SNMP response received",
                    "recommendation": (
                        "Check SNMP configuration and verify connectivity "
                        "using ICMP or another monitoring method."
                    )
                }

            return {
                "device": device_name,
                "severity": "normal",
                "problem": "Device responded to SNMP",
                "recommendation": "Continue monitoring the device."
            }

    if metric == "cpu_usage":
        if value >= 90:
            return {
                "device": device_name,
                "severity": "critical",
                "problem": "Very high CPU usage",
                "recommendation": "Investigate processes and device load immediately."
            }
        elif value >= 80:
            return {
                "device": device_name,
                "severity": "warning",
                "problem": "High CPU usage",
                "recommendation": "Monitor CPU usage and investigate heavy processes."
            }

    elif metric == "memory_usage":
        if value >= 90:
            return {
                "device": device_name,
                "severity": "critical",
                "problem": "Very high memory usage",
                "recommendation": "Investigate memory consumption immediately."
            }
        elif value >= 85:
            return {
                "device": device_name,
                "severity": "warning",
                "problem": "High memory usage",
                "recommendation": "Monitor memory usage and identify high-consumption processes."
            }

    elif metric == "gateway_ping" and value == 0:
        return {
            "device": device_name,
            "severity": "critical",
            "problem": "Gateway unreachable through ICMP",
            "recommendation": "Check gateway availability, network links, and routing."
        }

    elif metric == "dns_resolution" and value == 0:
        return {
            "device": device_name,
            "severity": "warning",
            "problem": "DNS resolution failed",
            "recommendation": "Check DNS server availability and DNS configuration."
        }

    elif metric == "latency":
        if value >= 200:
            return {
                "device": device_name,
                "severity": "critical",
                "problem": "Very high network latency",
                "recommendation": "Investigate congestion, routing, and network links."
            }
        elif value >= 100:
            return {
                "device": device_name,
                "severity": "warning",
                "problem": "High network latency",
                "recommendation": "Monitor network latency and inspect network congestion."
            }

    return {
        "device": device_name,
        "severity": "normal",
        "problem": "No issue detected",
        "recommendation": "Continue normal monitoring."
    }


def diagnose_batch(observations):
    return [
        diagnose_observation(observation)
        for observation in observations
    ]
