
from datetime import datetime, timezone

from src.core.data_validator import validate_batch
from src.core.database import save_observation


def process_observations(observations):
    """
    Validate observations, save valid records,
    and return a processing summary.
    """

    accepted, rejected = validate_batch(observations)

    saved_count = 0
    failed_to_save = []

    for observation in accepted:
        try:
            save_observation(observation)
            saved_count += 1

        except Exception as error:
            failed_to_save.append({
                "observation": observation,
                "reason": str(error)
            })

    return {
        "received": len(observations),
        "valid": len(accepted),
        "rejected": rejected,
        "saved": saved_count,
        "save_errors": failed_to_save
    }


def convert_snmp_results(snmp_results):
    """
    Convert SNMP results into standardized observations.
    """

    observations = []

    for device in snmp_results:
        is_available = device["status"] == "success"

        observations.append({
            "device_id": device["device_id"],
            "device_name": device["device_name"],
            "device_type": device["device_type"],
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "source": "SNMP",
            "metric": "device_availability",
            "value": 1 if is_available else 0,
            "unit": "boolean",
            "status": "normal" if is_available else "unknown"
        })

    return observations


def convert_icmp_results(icmp_results):
    """
    Convert ICMP results into standardized observations.
    """

    observations = []

    for device in icmp_results:
        is_available = device["reachable"] is True

        observations.append({
            "device_id": device["device_id"],
            "device_name": device["device_name"],
            "device_type": device["device_type"],
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "source": "ICMP",
            "metric": "device_availability",
            "value": 1 if is_available else 0,
            "unit": "boolean",
            "status": "normal" if is_available else "critical"
        })

    return observations
