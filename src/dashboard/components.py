"""Reusable UI components. HTML is built as single-line strings because
Markdown treats indented lines as code blocks."""

import html
from datetime import datetime

import pandas as pd
import streamlit as st

from src.dashboard.styles import ACCENT, STATUS_COLORS, status_color, status_key

ICONS = {
    "activity": '<polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>',
    "server": (
        '<rect x="2" y="2" width="20" height="8" rx="2" ry="2"/>'
        '<rect x="2" y="14" width="20" height="8" rx="2" ry="2"/>'
        '<line x1="6" y1="6" x2="6.01" y2="6"/><line x1="6" y1="18" x2="6.01" y2="18"/>'
    ),
    "critical": (
        '<polygon points="7.86 2 16.14 2 22 7.86 22 16.14 16.14 22 7.86 22 2 16.14 2 7.86 7.86 2"/>'
        '<line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/>'
    ),
    "warning": (
        '<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>'
        '<line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>'
    ),
    "unknown": (
        '<circle cx="12" cy="12" r="10"/>'
        '<path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><line x1="12" y1="17" x2="12.01" y2="17"/>'
    ),
    "globe": (
        '<circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/>'
        '<path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>'
    ),
}


def esc(value):
    return html.escape(str(value), quote=True)


def icon(name, color, size=18):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>'
    )


def pill(text, status=None):
    """Coloured status pill. `status` defaults to the text itself."""
    color = status_color(status if status is not None else text)
    label = esc(str(text).strip().capitalize() or "—")
    return (
        f'<span class="na-pill" style="color:{color};background:{color}1f;'
        f'border-color:{color}55"><span class="na-dot" style="background:{color}"></span>'
        f'{label}</span>'
    )


def source_tag(source):
    return f'<span class="na-tag">{esc(source)}</span>'


def fmt_value(value, unit=""):
    if value is None or pd.isna(value):
        return "—"
    number = float(value)
    text = str(int(number)) if number.is_integer() else f"{number:.2f}"
    return f"{text} {esc(unit)}".strip()


def section_header(title, subtitle=""):
    sub = f"<p>{esc(subtitle)}</p>" if subtitle else ""
    st.markdown(
        f'<div class="na-section"><h3>{esc(title)}</h3>{sub}</div>',
        unsafe_allow_html=True,
    )


def empty_state(title, message):
    st.markdown(
        f'<div class="na-empty"><b>{esc(title)}</b>{esc(message)}</div>',
        unsafe_allow_html=True,
    )


def note(message):
    st.markdown(f'<div class="na-note">{esc(message)}</div>', unsafe_allow_html=True)


# Header ---------------------------------------------------------------------

def render_header(data):
    now = datetime.now()
    connected = data.connected
    db_pill = pill("Connected" if connected else "Disconnected",
                   "normal" if connected else "critical")
    last = esc(data.newest_timestamp) if data.newest_timestamp else "No data yet"
    st.markdown(
        '<div class="na-header"><div>'
        '<div class="na-title">NetAgent AI</div>'
        '<div class="na-subtitle">Enterprise Network Monitoring</div></div>'
        '<div class="na-chips">'
        f'<div class="na-chip"><b>Date &amp; time</b>{now:%a %d %b %Y, %H:%M:%S}</div>'
        f'<div class="na-chip"><b>Last data update</b>{last}</div>'
        f'<div class="na-chip"><b>Database</b>{db_pill}</div>'
        '</div></div>',
        unsafe_allow_html=True,
    )


# KPI cards --------------------------------------------------------------------

def _kpi_card(label, value, note_text, icon_name, color, highlight=False):
    border = f"border-color:{color}88;" if highlight else ""
    return (
        f'<div class="na-kpi" style="{border}"><div class="na-kpi-top">'
        f'<span class="na-kpi-label">{esc(label)}</span>'
        f'<span class="na-kpi-icon" style="background:{color}1f">{icon(icon_name, color)}</span>'
        f'</div><div class="na-kpi-value" style="color:{color if highlight else "inherit"}">{value}</div>'
        f'<div class="na-kpi-note">{esc(note_text)}</div></div>'
    )


def render_kpis(data):
    diag = data.diagnoses
    counts = (
        diag["severity"].value_counts().to_dict() if not diag.empty else {}
    )
    critical = int(counts.get("critical", 0))
    warning = int(counts.get("warning", 0))
    unknown = int(counts.get("unknown", 0))

    inventory_note = (
        f"of {data.inventory_count} in inventory" if data.inventory_count else "seen in database"
    )
    cards = [
        ("Total Observations", f"{data.total_observations:,}", "stored in database",
         "activity", ACCENT, False),
        ("Total Devices", f"{data.total_devices:,}", inventory_note,
         "server", ACCENT, False),
        ("Critical Alerts", critical, "latest checks rated critical",
         "critical", STATUS_COLORS["critical"], critical > 0),
        ("Warnings", warning, "latest checks rated warning",
         "warning", STATUS_COLORS["warning"], warning > 0),
        ("Unknown Status", unknown, "could not be verified",
         "unknown", STATUS_COLORS["unknown"], unknown > 0),
    ]
    for column, card in zip(st.columns(5), cards):
        column.markdown(_kpi_card(*card), unsafe_allow_html=True)
    st.caption(
        "Alert counts come from the rule-based diagnosis of the most recent observation "
        "for each device, metric and source in the loaded window."
    )


# Device health ------------------------------------------------------------------

def render_device_health(health):
    if health.empty:
        empty_state("No devices to display", "Device health will appear once observations are stored.")
        return

    head = "".join(
        f"<th>{h}</th>" for h in
        ["Device", "Type", "Source", "Latest status", "Latest observation", "Last update"]
    )
    body = []
    for r in health.itertuples():
        sub = " · ".join(x for x in [r.device_id if r.device_id != r.device_name else "", r.ip] if x)
        device_cell = f"<b>{esc(r.device_name)}</b>" + (f'<div class="na-sub">{esc(sub)}</div>' if sub else "")
        if r.metric:
            obs = f"<b>{fmt_value(r.value, r.unit)}</b>"
            detail = " · ".join(x for x in [r.metric, r.reading] if x)
            obs += f'<div class="na-sub">{esc(detail)}</div>'
        else:
            obs = '<span class="na-sub">No observations stored</span>'
        source_cell = source_tag(r.source) if r.source != "—" else "—"
        status_cell = pill(r.status)
        # Show the engine's verdict when it is more severe than the stored status.
        if r.severity in ("critical", "warning") and status_key(r.status) != r.severity:
            status_cell += (
                f'<div class="na-sub" style="color:{status_color(r.severity)}">'
                f"Diagnosis: {esc(r.severity)}</div>"
            )
        body.append(
            f"<tr><td>{device_cell}</td><td>{esc(r.device_type) or '—'}</td>"
            f"<td>{source_cell}</td><td>{status_cell}</td><td>{obs}</td>"
            f"<td>{esc(r.timestamp) or '—'}</td></tr>"
        )
    st.markdown(
        f'<div class="na-table-wrap"><table class="na-table"><thead><tr>{head}</tr></thead>'
        f'<tbody>{"".join(body)}</tbody></table></div>',
        unsafe_allow_html=True,
    )
    st.caption(
        "Status is the value recorded by the collector. A missing SNMP or ICMP response "
        "means the collector received no reply; it does not by itself prove the device is offline."
    )


# Diagnosis ------------------------------------------------------------------------

MAX_DIAGNOSIS_CARDS = 100
REACHABILITY_METRICS = {"device_availability", "gateway_ping"}


def _diagnosis_card(r):
    color = status_color(r.severity)
    caveat = ""
    if (r.source == "ICMP" and r.severity == "critical"
            and r.metric in REACHABILITY_METRICS):
        caveat = (
            '<div class="na-diag-caveat">ICMP can be blocked or rate-limited. '
            "Confirm with another monitoring method before treating the device as down.</div>"
        )
    return (
        f'<div class="na-diag" style="border-left-color:{color}">'
        f'<div class="na-diag-top"><span class="na-diag-dev">{esc(r.device)}</span>'
        f'<span>{source_tag(r.source)} {pill(r.severity, r.severity)}</span></div>'
        f'<div class="na-diag-problem">{esc(r.problem)}</div>'
        f'<div class="na-diag-action"><b>Recommended action:</b> {esc(r.recommendation)}</div>'
        f"{caveat}</div>"
    )


def render_diagnosis(diagnoses):
    note(
        "Diagnosis is produced by a rule-based engine using fixed thresholds. "
        "It is not a trained machine-learning model."
    )
    if diagnoses.empty:
        empty_state("No diagnoses yet", "Diagnoses are generated from stored observations.")
        return

    show_normal = st.toggle("Show normal findings", value=False, key="diag_show_normal")
    shown = diagnoses if show_normal else diagnoses[diagnoses["severity"] != "normal"]

    if shown.empty:
        st.markdown(
            f'<div class="na-empty"><b style="color:{STATUS_COLORS["normal"]}">No issues detected</b>'
            f"All {len(diagnoses)} latest checks are within normal thresholds.</div>",
            unsafe_allow_html=True,
        )
        return

    cards = "".join(_diagnosis_card(r) for r in shown.head(MAX_DIAGNOSIS_CARDS).itertuples())
    st.markdown(cards, unsafe_allow_html=True)
    if len(shown) > MAX_DIAGNOSIS_CARDS:
        st.caption(f"Showing the {MAX_DIAGNOSIS_CARDS} most severe of {len(shown)} findings.")


# Sidebar blocks -----------------------------------------------------------------------

def sidebar_brand():
    st.sidebar.markdown(
        f'<div class="na-brand"><div class="na-logo">{icon("globe", ACCENT, 20)}</div>'
        '<div><div class="na-brand-name">NetAgent AI</div>'
        '<div class="na-brand-sub">Network Operations</div></div></div>',
        unsafe_allow_html=True,
    )


def side_rows(rows):
    return "".join(
        f'<div class="na-side-row"><span>{esc(k)}</span><span>{v}</span></div>'
        for k, v in rows
    )


def monitoring_status_html(data, refresh_label):
    if not data.connected:
        feed = pill("Unavailable", "critical")
        db = pill("Disconnected", "critical")
    else:
        db = pill("Connected", "normal")
        feed = pill("Observations stored", "normal") if data.has_data else pill("No observations", "unknown")
    return side_rows([
        ("Database", db),
        ("Data feed", feed),
        ("Auto-refresh", esc(refresh_label)),
        ("Refreshed", datetime.now().strftime("%H:%M:%S")),
    ])
