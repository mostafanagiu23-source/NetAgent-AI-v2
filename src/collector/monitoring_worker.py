
import time
from datetime import datetime, timezone

from src.collector.snmp_collector import (
    collect_all_devices as collect_snmp_devices
)
from src.collector.icmp_collector import (
    collect_all_devices as collect_icmp_devices
)

from src.core.data_processor import (
    convert_snmp_results,
    convert_icmp_results,
    process_observations
)


MONITORING_INTERVAL = 60


def run_monitoring_cycle():
    print("\nStarting monitoring cycle...")

    # Collect SNMP results
    snmp_results = collect_snmp_devices()

    # Collect ICMP results
    icmp_results = collect_icmp_devices()

    # Convert results into standardized observations
    snmp_observations = convert_snmp_results(snmp_results)
    icmp_observations = convert_icmp_results(icmp_results)

    # Combine all observations
    observations = snmp_observations + icmp_observations

    # Validate and save observations
    summary = process_observations(observations)

    print("Timestamp:", datetime.now(timezone.utc).isoformat())
    print("Devices checked:", len(snmp_results))
    print("SNMP observations:", len(snmp_observations))
    print("ICMP observations:", len(icmp_observations))
    print("Total observations:", len(observations))
    print("Records saved:", summary["saved"])
    print("Rejected:", len(summary["rejected"]))
    print("Save errors:", len(summary["save_errors"]))

    return summary


def start_monitoring():
    print("NetAgent AI Continuous Monitoring Started")
    print("Monitoring interval:", MONITORING_INTERVAL, "seconds")

    while True:
        try:
            run_monitoring_cycle()

        except Exception as error:
            print("Monitoring error:", error)

        print("Waiting for next monitoring cycle...")
        time.sleep(MONITORING_INTERVAL)


if __name__ == "__main__":
    start_monitoring()
