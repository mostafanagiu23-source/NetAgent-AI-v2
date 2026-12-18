
from datetime import datetime, timezone


VALID_STATUSES = {"normal", "warning", "critical", "unknown"}

VALID_SOURCES = {
    "SNMP",
    "Syslog",
    "ICMP",
    "SSH",
    "REST API"
}

VALID_METRICS = {
    "cpu_usage",
    "memory_usage",
    "gateway_ping",
    "dns_resolution",
    "latency",
    "device_availability"
}


def validate_observation(observation):
    """
    Validate one network observation.
    Returns (True, None) if valid,
    otherwise (False, error_message).
    """

    if not isinstance(observation, dict):
        return False, "Observation must be a dictionary"

    required_fields = {
        "device_id",
        "device_name",
        "device_type",
        "timestamp",
        "source",
        "metric",
        "value",
        "unit",
        "status"
    }

    missing_fields = required_fields - observation.keys()

    if missing_fields:
        return False, f"Missing fields: {', '.join(sorted(missing_fields))}"

    for field in ("device_id", "device_name", "device_type", "timestamp", "unit"):
        if not isinstance(observation[field], str) or not observation[field].strip():
            return False, f"{field} must be a non-empty string"

    if observation["source"] not in VALID_SOURCES:
        return False, "Invalid observation source"

    if observation["metric"] not in VALID_METRICS:
        return False, "Invalid metric"

    if observation["status"] not in VALID_STATUSES:
        return False, "Invalid status"

    try:
        datetime.fromisoformat(
            observation["timestamp"].replace("Z", "+00:00")
        )
    except ValueError:
        return False, "Invalid timestamp format"

    metric = observation["metric"]
    value = observation["value"]
    unit = observation["unit"]

    if metric in {"cpu_usage", "memory_usage"}:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return False, "CPU and memory values must be numeric"

        if not 0 <= value <= 100:
            return False, "CPU and memory values must be between 0 and 100"

        if unit != "percent":
            return False, "CPU and memory unit must be percent"

    elif metric in {"gateway_ping", "dns_resolution"}:
        if value not in (0, 1, True, False):
            return False, "Ping and DNS values must be 0 or 1"

        if unit != "boolean":
            return False, "Ping and DNS unit must be boolean"

    elif metric == "latency":
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return False, "Latency must be numeric"

        if value < 0:
            return False, "Latency cannot be negative"

        if unit != "ms":
            return False, "Latency unit must be ms"

    elif metric == "device_availability":
        if isinstance(value, bool) or value not in (0, 1):
            return False, "Device availability must be 0 or 1"

        if unit != "boolean":
            return False, "Device availability unit must be boolean"

    return True, None


def validate_batch(observations):
    """
    Validate a batch without stopping when one observation is invalid.
    """

    if not isinstance(observations, list):
        raise TypeError("Observations must be provided as a list")

    accepted = []
    rejected = []

    for observation in observations:
        is_valid, error = validate_observation(observation)

        if is_valid:
            accepted.append(observation)
        else:
            rejected.append({
                "observation": observation,
                "reason": error
            })

    return accepted, rejected
