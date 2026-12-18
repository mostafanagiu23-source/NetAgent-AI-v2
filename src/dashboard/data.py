"""Data access and preparation for the dashboard.

Everything here is read-only. It reuses the existing database functions
(`get_observations`, `get_connection`) and the existing rule-based
`diagnose_observation` function. No data is generated or modified.
"""

import sqlite3
from dataclasses import dataclass, field

import pandas as pd

from src.core.database import get_connection, get_observations
from src.core.diagnosis_engine import diagnose_observation

# Column order returned by `SELECT * FROM observations` (see database.py).
COLUMNS = [
    "ID", "Device ID", "Device Name", "Device Type",
    "Timestamp", "Source", "Metric", "Value", "Unit", "Status",
]

SEVERITY_ORDER = {"critical": 0, "warning": 1, "unknown": 2, "normal": 3}


def _empty(columns):
    return pd.DataFrame(columns=columns)


@dataclass
class DashboardData:
    connected: bool = False
    error: str = ""
    observations: pd.DataFrame = field(default_factory=lambda: _empty(COLUMNS))
    latest: pd.DataFrame = field(default_factory=lambda: _empty(COLUMNS))
    diagnoses: pd.DataFrame = field(default_factory=lambda: _empty([]))
    health: pd.DataFrame = field(default_factory=lambda: _empty([]))
    total_observations: int = 0
    total_devices: int = 0
    inventory_count: int = 0
    newest_timestamp: str = ""

    @property
    def has_data(self):
        return not self.observations.empty


def _load_inventory():
    """Optional device inventory (adds IP addresses; never required)."""
    try:
        from src.collector.device_inventory import DEVICES
        return {d["device_id"]: d for d in DEVICES}
    except Exception:
        return {}


def _count_totals():
    """Whole-database totals (the observation window is only a sample)."""
    connection = get_connection()
    try:
        row = connection.execute(
            "SELECT COUNT(*), COUNT(DISTINCT device_id) FROM observations"
        ).fetchone()
        return int(row[0]), int(row[1])
    finally:
        connection.close()


def _build_diagnoses(latest):
    """Run the existing diagnosis engine on the latest observation of each
    device / metric / source and keep the context needed for display."""
    rows = []
    for _, row in latest.iterrows():
        try:
            result = diagnose_observation({
                "device_name": row["Device Name"],
                "source": row["Source"],
                "metric": row["Metric"],
                "value": row["Value"],
                "status": row["Status"],
            })
        except Exception:
            result = {
                "device": row["Device Name"],
                "severity": "unknown",
                "problem": "Observation could not be evaluated",
                "recommendation": "Check the stored value for this observation.",
            }
        rows.append({
            "device": result.get("device", row["Device Name"]),
            "severity": result.get("severity", "unknown"),
            "problem": result.get("problem", ""),
            "recommendation": result.get("recommendation", ""),
            "source": row["Source"],
            "metric": row["Metric"],
            "value": row["Value"],
            "unit": row["Unit"],
            "timestamp": row["Timestamp"],
        })
    columns = ["device", "severity", "problem", "recommendation",
               "source", "metric", "value", "unit", "timestamp"]
    frame = pd.DataFrame(rows, columns=columns)
    if not frame.empty:
        frame["_rank"] = frame["severity"].map(SEVERITY_ORDER).fillna(9)
        frame = frame.sort_values(["_rank", "device"]).drop(columns="_rank")
        frame = frame.reset_index(drop=True)
    return frame


def interpret(metric, source, value):
    """Plain-language reading of an availability result.

    Wording is deliberately about what the collector received, not about
    whether the device is up or down.
    """
    if metric != "device_availability" or pd.isna(value):
        return ""
    answered = float(value) != 0
    if source == "ICMP":
        return "ICMP reply received" if answered else "No ICMP reply received"
    if source == "SNMP":
        return "SNMP response received" if answered else "No SNMP response received"
    return ""


def _build_health(latest, inventory):
    """One row per device and source: the latest availability observation
    (or, if the device has none, its latest observation of any metric)."""
    rows = []
    seen = set()
    for (device_id, source), group in latest.groupby(
        ["Device ID", "Source"], sort=False
    ):
        availability = group[group["Metric"] == "device_availability"]
        pool = availability if not availability.empty else group
        row = pool.sort_values("ID", ascending=False).iloc[0]
        rows.append({
            "device_id": device_id,
            "device_name": row["Device Name"],
            "device_type": row["Device Type"],
            "ip": inventory.get(device_id, {}).get("ip", ""),
            "source": source,
            "metric": row["Metric"],
            "value": row["Value"],
            "unit": row["Unit"],
            "status": row["Status"],
            "timestamp": row["Timestamp"],
            "reading": interpret(row["Metric"], source, row["Value"]),
            "severity": row.get("Severity", ""),
        })
        seen.add(device_id)

    # Inventory devices that have no stored observation yet.
    for device_id, device in inventory.items():
        if device_id not in seen:
            rows.append({
                "device_id": device_id,
                "device_name": device.get("device_name", device_id),
                "device_type": device.get("device_type", ""),
                "ip": device.get("ip", ""),
                "source": "—",
                "metric": "",
                "value": float("nan"),
                "unit": "",
                "status": "No data",
                "timestamp": "",
                "reading": "",
                "severity": "",
            })

    columns = ["device_id", "device_name", "device_type", "ip", "source",
               "metric", "value", "unit", "status", "timestamp", "reading", "severity"]
    frame = pd.DataFrame(rows, columns=columns)
    if not frame.empty:
        frame = frame.sort_values(["device_name", "source"]).reset_index(drop=True)
    return frame


def load_dashboard_data(limit):
    """Load everything the dashboard needs. Never raises."""
    data = DashboardData()
    inventory = _load_inventory()
    data.inventory_count = len(inventory)

    try:
        rows = get_observations(limit)
        data.total_observations, data.total_devices = _count_totals()
        data.connected = True
    except sqlite3.Error as exc:
        data.error = f"Database error: {exc}"
        return data
    except Exception as exc:  # unexpected, but the page must still render
        data.error = f"Unexpected error while reading the database: {exc}"
        return data

    if not rows:
        data.health = _build_health(_empty(COLUMNS), inventory)
        return data

    try:
        df = pd.DataFrame(rows, columns=COLUMNS)
        df["Value"] = pd.to_numeric(df["Value"], errors="coerce")
        df["Time"] = pd.to_datetime(df["Timestamp"], errors="coerce", utc=True)

        newest = df.sort_values("ID", ascending=False).iloc[0]
        data.newest_timestamp = str(newest["Timestamp"])

        latest = (
            df.sort_values("ID", ascending=False)
            .drop_duplicates(subset=["Device ID", "Metric", "Source"], keep="first")
            .reset_index(drop=True)
        )
        diagnoses = _build_diagnoses(latest)

        # Keep the severity next to each latest observation for charts.
        # `diagnoses` is re-sorted, so rebuild the lookup by key instead of by position.
        severity_lookup = {
            (r.device, r.source, r.metric): r.severity
            for r in diagnoses.itertuples()
        }
        latest["Severity"] = [
            severity_lookup.get((r["Device Name"], r["Source"], r["Metric"]), "unknown")
            for _, r in latest.iterrows()
        ]

        data.observations = df
        data.latest = latest
        data.diagnoses = diagnoses
        data.health = _build_health(latest, inventory)
    except Exception as exc:
        data.error = f"Could not prepare dashboard data: {exc}"
    return data
