
import subprocess

from src.collector.device_inventory import DEVICES


PING_TIMEOUT_MS = 3000


def ping_device(device_ip):
    """
    Check whether a network device responds to ICMP Echo.
    """

    try:
        result = subprocess.run(
            ["ping", "-n", "1", "-w", str(PING_TIMEOUT_MS), device_ip],
            capture_output=True,
            text=True,
            timeout=5
        )

        if result.returncode == 0:
            return {
                "status": "success",
                "reachable": True,
                "error": None
            }

        return {
            "status": "failed",
            "reachable": False,
            "error": "No ICMP response received"
        }

    except subprocess.TimeoutExpired:
        return {
            "status": "unknown",
            "reachable": None,
            "error": "Ping command timed out"
        }

    except Exception as error:
        return {
            "status": "unknown",
            "reachable": None,
            "error": str(error)
        }


def collect_all_devices():
    """
    Perform ICMP checks on all registered devices.
    """

    results = []

    for device in DEVICES:
        ping_result = ping_device(device["ip"])

        results.append({
            **device,
            "source": "ICMP",
            **ping_result
        })

    return results
