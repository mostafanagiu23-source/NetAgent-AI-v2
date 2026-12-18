
import sqlite3
from pathlib import Path


DATABASE_PATH = Path(__file__).resolve().parents[2] / "netagent.db"


def get_connection():
    """Create a connection to the NetAgent database."""
    return sqlite3.connect(DATABASE_PATH)


def initialize_database():
    """Create the observations table if it does not exist."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS observations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id TEXT NOT NULL,
                device_name TEXT NOT NULL,
                device_type TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                source TEXT NOT NULL,
                metric TEXT NOT NULL,
                value REAL NOT NULL,
                unit TEXT NOT NULL,
                status TEXT NOT NULL
            )
        """)

        connection.commit()

    finally:
        connection.close()


def save_observation(observation):
    """Save one validated observation."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO observations (
                device_id, device_name, device_type,
                timestamp, source, metric, value,
                unit, status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            observation["device_id"],
            observation["device_name"],
            observation["device_type"],
            observation["timestamp"],
            observation["source"],
            observation["metric"],
            observation["value"],
            observation["unit"],
            observation["status"]
        ))

        connection.commit()
        return cursor.lastrowid

    finally:
        connection.close()


def get_observations(limit=100):
    """Get the latest observations."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT * FROM observations
            ORDER BY id DESC
            LIMIT ?
        """, (limit,))

        return cursor.fetchall()

    finally:
        connection.close()
