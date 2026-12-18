"""Page sections that combine data, charts and widgets."""

import streamlit as st

from src.dashboard import charts
from src.dashboard.components import empty_state, section_header


def _panel_title(text):
    st.markdown(f'<div class="na-sub" style="margin-bottom:.2rem">{text}</div>', unsafe_allow_html=True)


def render_analytics(data):
    df = data.observations
    if df.empty:
        empty_state("No analytics yet", "Charts appear once observations are stored in the database.")
        return

    left, right = st.columns(2)
    with left:
        _panel_title("Observations by monitoring source (loaded window)")
        fig = charts.source_chart(df)
        charts.show(fig) if fig else empty_state("No source data", "Nothing to chart.")
    with right:
        _panel_title("Device status distribution (latest check per device, metric and source)")
        fig = charts.status_chart(data.latest)
        charts.show(fig) if fig else empty_state("No status data", "Nothing to chart.")

    _panel_title("Observations over time, by source")
    fig = charts.history_chart(df)
    if fig:
        charts.show(fig)
    else:
        empty_state(
            "Not enough history",
            "At least two observations with different, readable timestamps are needed for a time series.",
        )

    metrics = sorted(df["Metric"].dropna().unique())
    if metrics:
        default = next((m for m in metrics if m != "device_availability"), metrics[0])
        choice = st.selectbox(
            "Metric history", metrics, index=metrics.index(default), key="trend_metric",
            help="Stored values of the selected metric over time.",
        )
        fig = charts.metric_trend_chart(df, choice)
        if fig:
            charts.show(fig)
        else:
            empty_state("Not enough history", f"Fewer than two timestamped values are stored for '{choice}'.")

    section_header("Resource utilisation", "Latest stored CPU and memory measurements per device")
    cpu_col, mem_col = st.columns(2)
    for column, metric, label in ((cpu_col, "cpu_usage", "CPU usage"),
                                  (mem_col, "memory_usage", "Memory usage")):
        with column:
            _panel_title(label)
            fig = charts.usage_chart(data.latest, metric)
            if fig:
                charts.show(fig)
            else:
                empty_state(
                    f"No {label.lower()} measurements",
                    f"No '{metric}' observations exist in the database, so nothing is plotted.",
                )


def _status_style(value):
    from src.dashboard.styles import status_color
    return f"color: {status_color(value)}; font-weight: 600"


def render_observations(data):
    df = data.observations
    if df.empty:
        empty_state("No observations", "The observations table is empty.")
        return

    c_search, c_device, c_source, c_status = st.columns([2, 2, 1.4, 1.4])
    search = c_search.text_input("Search", placeholder="Any column…", key="obs_search")
    devices = c_device.multiselect("Device", sorted(df["Device Name"].unique()), key="obs_device")
    sources = c_source.multiselect("Source", sorted(df["Source"].unique()), key="obs_source")
    statuses = c_status.multiselect("Status", sorted(df["Status"].unique()), key="obs_status")

    view = df
    if devices:
        view = view[view["Device Name"].isin(devices)]
    if sources:
        view = view[view["Source"].isin(sources)]
    if statuses:
        view = view[view["Status"].isin(statuses)]
    if search.strip():
        needle = search.strip().lower()
        haystack = view[["Device Name", "Source", "Metric", "Value", "Unit", "Status", "Timestamp"]]
        mask = haystack.astype(str).apply(lambda col: col.str.lower().str.contains(needle, regex=False))
        view = view[mask.any(axis=1)]

    table = view.rename(columns={"Device Name": "Device"})[
        ["Device", "Source", "Metric", "Value", "Unit", "Status", "Timestamp"]
    ]
    st.caption(f"Showing {len(table):,} of {len(df):,} loaded observations (newest first).")

    if table.empty:
        empty_state("No matching observations", "Try clearing one or more filters.")
        return

    styler = table.style
    apply_map = getattr(styler, "map", None) or styler.applymap
    styled = apply_map(_status_style, subset=["Status"])
    config = {"Value": st.column_config.NumberColumn("Value", format="%.2f")}
    try:
        st.dataframe(styled, width="stretch", hide_index=True, height=420, column_config=config)
    except Exception:
        st.dataframe(styled, use_container_width=True, hide_index=True, height=420, column_config=config)

    st.download_button(
        "Download filtered rows (CSV)", table.to_csv(index=False).encode("utf-8"),
        file_name="netagent_observations.csv", mime="text/csv", key="obs_download",
    )
