"""NetAgent AI - Enterprise Network Monitoring Dashboard.

Run from the project root:
    streamlit run src/main.py
"""

import html
import sys
from pathlib import Path

# Make `src.*` imports work no matter how Streamlit is launched.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from src.core.database import DATABASE_PATH, initialize_database
from src.dashboard.components import (
    empty_state,
    monitoring_status_html,
    render_device_health,
    render_diagnosis,
    render_header,
    render_kpis,
    section_header,
    side_rows,
    sidebar_brand,
)
from src.dashboard.data import load_dashboard_data
from src.dashboard.sections import render_analytics, render_observations
from src.dashboard.styles import inject_css

st.set_page_config(
    page_title="NetAgent AI",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded",
)

PAGES = ["Overview", "Device Health", "Analytics", "Diagnosis", "Observations"]
REFRESH_OPTIONS = [5, 10, 30, 60]
WINDOW_OPTIONS = [100, 500, 1000, 5000]

inject_css()

try:
    initialize_database()
    startup_error = ""
except Exception as exc:  # keep the page alive and report it in the UI
    startup_error = f"Could not initialize the database: {exc}"


def database_size_label():
    try:
        return f"{DATABASE_PATH.stat().st_size / 1024:,.0f} KB"
    except OSError:
        return "n/a"


# Sidebar (widgets live outside the auto-refreshing fragment) ----------------
sidebar_brand()
st.sidebar.markdown('<div class="na-side-label">Navigation</div>', unsafe_allow_html=True)
page = st.sidebar.radio("Navigation", PAGES, key="nav_page", label_visibility="collapsed")

st.sidebar.markdown('<div class="na-side-label">Monitoring</div>', unsafe_allow_html=True)
auto_refresh = st.sidebar.toggle("Auto-refresh", value=True, key="auto_refresh")
interval = st.sidebar.select_slider(
    "Refresh interval (seconds)", options=REFRESH_OPTIONS, value=10,
    key="refresh_interval", disabled=not auto_refresh,
)
window = st.sidebar.selectbox(
    "Observation window", WINDOW_OPTIONS, index=1, key="obs_window",
    format_func=lambda n: f"Latest {n:,} rows",
    help="How many of the newest stored observations are loaded for tables and charts.",
)

st.sidebar.markdown('<div class="na-side-label">Current status</div>', unsafe_allow_html=True)
status_slot = st.sidebar.empty()

st.sidebar.markdown('<div class="na-side-label">System information</div>', unsafe_allow_html=True)
st.sidebar.markdown(
    side_rows([
        ("Database", f"{DATABASE_PATH.name} ({database_size_label()})"),
        ("Storage", "SQLite"),
        ("Diagnosis", "Rule-based engine"),
        ("Sources", "SNMP · ICMP"),
    ]),
    unsafe_allow_html=True,
)

refresh_label = f"every {interval}s" if auto_refresh else "paused"


# Main content (re-rendered on the refresh interval) ----------------------------
def render_dashboard(selected_page, row_limit, slot, label):
    data = load_dashboard_data(row_limit)
    slot.markdown(monitoring_status_html(data, label), unsafe_allow_html=True)

    render_header(data)

    if startup_error or data.error:
        st.markdown(
            f'<div class="na-error"><b>Database unavailable.</b><br>{html.escape(startup_error or data.error)}'
            "<br>The dashboard will keep retrying on the next refresh.</div>",
            unsafe_allow_html=True,
        )
        return

    render_kpis(data)

    if not data.has_data:
        section_header("Device Health Overview")
        render_device_health(data.health)
        empty_state(
            "No observations found in the database",
            "Charts, diagnosis and the observations table will populate once the "
            "monitoring worker has stored data.",
        )
        return

    show_all = selected_page == "Overview"

    if show_all or selected_page == "Device Health":
        section_header("Device Health Overview", "Latest collector result for each device and monitoring source")
        render_device_health(data.health)

    if show_all or selected_page == "Analytics":
        section_header("Network Monitoring Analytics", "Built only from observations stored in the database")
        render_analytics(data)

    if show_all or selected_page == "Diagnosis":
        section_header("Intelligent Diagnosis", "Findings and recommended actions, most severe first")
        render_diagnosis(data.diagnoses)

    if show_all or selected_page == "Observations":
        section_header("Raw Network Observations", "Search and filter stored observations")
        render_observations(data)


run_every = f"{interval}s" if auto_refresh else None
st.fragment(render_dashboard, run_every=run_every)(page, window, status_slot, refresh_label)
