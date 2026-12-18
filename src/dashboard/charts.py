"""Plotly charts. Every builder returns None when there is nothing real to
plot, so the caller can show an honest empty state instead."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.dashboard.styles import (
    BORDER, MUTED, SOURCE_COLORS, STATUS_COLORS, TEXT, status_color,
)

SERIES_PALETTE = ["#38bdf8", "#f472b6", "#a3e635", "#fb923c", "#a78bfa", "#2dd4bf", "#facc15", "#60a5fa"]


def _style(fig, height=300):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=TEXT, size=12),
        margin=dict(l=10, r=10, t=10, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(color=MUTED),
                    title_text=""),
        hoverlabel=dict(bgcolor="#111a2e", bordercolor=BORDER),
    )
    fig.update_xaxes(gridcolor=BORDER, zerolinecolor=BORDER, linecolor=BORDER)
    fig.update_yaxes(gridcolor=BORDER, zerolinecolor=BORDER, linecolor=BORDER)
    return fig


def show(fig):
    """Render a Plotly figure full-width across Streamlit versions."""
    config = {"displayModeBar": False}
    try:
        st.plotly_chart(fig, width="stretch", config=config)
    except Exception:
        st.plotly_chart(fig, use_container_width=True, config=config)


def source_chart(df):
    if df.empty:
        return None
    counts = df["Source"].value_counts().rename_axis("Source").reset_index(name="Observations")
    fig = px.bar(
        counts, x="Source", y="Observations", color="Source",
        color_discrete_map=SOURCE_COLORS, text="Observations",
    )
    fig.update_traces(textposition="outside", marker_line_width=0, cliponaxis=False)
    fig.update_layout(showlegend=False, bargap=0.45)
    fig.update_yaxes(title=None)
    fig.update_xaxes(title=None)
    return _style(fig)


def status_chart(latest):
    if latest.empty:
        return None
    counts = latest["Status"].astype(str).str.lower().value_counts()
    fig = go.Figure(go.Pie(
        labels=[s.capitalize() for s in counts.index],
        values=counts.values,
        hole=0.62,
        marker=dict(colors=[status_color(s) for s in counts.index],
                    line=dict(color="#0b1220", width=2)),
        textinfo="value",
        textfont=dict(color="#0b1220", size=14),
        sort=False,
    ))
    return _style(fig)


def _bucket_frequency(span):
    if span <= pd.Timedelta(hours=1):
        return "1min"
    if span <= pd.Timedelta(hours=6):
        return "5min"
    if span <= pd.Timedelta(days=2):
        return "1h"
    return "1D"


def history_chart(df):
    """Observation count over time, by source. Needs parseable timestamps."""
    dated = df.dropna(subset=["Time"])
    if len(dated) < 2 or dated["Time"].nunique() < 2:
        return None
    freq = _bucket_frequency(dated["Time"].max() - dated["Time"].min())
    grouped = (
        dated.set_index("Time")
        .groupby("Source")
        .resample(freq)
        .size()
        .reset_index(name="Observations")
    )
    grouped = grouped[grouped["Observations"] > 0]
    fig = px.bar(
        grouped, x="Time", y="Observations", color="Source",
        color_discrete_map=SOURCE_COLORS, barmode="stack",
    )
    fig.update_traces(marker_line_width=0)
    fig.update_xaxes(title=None)
    fig.update_yaxes(title=None)
    return _style(fig)


def metric_trend_chart(df, metric):
    """Stored values of one metric over time, one line per device and source."""
    subset = df[(df["Metric"] == metric)].dropna(subset=["Time", "Value"]).sort_values("Time")
    if len(subset) < 2:
        return None
    subset = subset.assign(Series=subset["Device Name"] + " · " + subset["Source"])
    fig = px.line(subset, x="Time", y="Value", color="Series", markers=True,
                  color_discrete_sequence=SERIES_PALETTE)
    if metric == "device_availability":
        fig.update_traces(line_shape="hv")
    unit = subset["Unit"].iloc[0]
    fig.update_xaxes(title=None)
    fig.update_yaxes(title=unit or None)
    return _style(fig, height=320)


def usage_chart(latest, metric):
    """Latest CPU / memory per device, coloured by the engine's own severity."""
    subset = latest[latest["Metric"] == metric].dropna(subset=["Value"])
    if subset.empty:
        return None
    subset = subset.sort_values("Value")
    colors = [STATUS_COLORS.get(s, STATUS_COLORS["other"]) for s in subset["Severity"]]
    fig = go.Figure(go.Bar(
        x=subset["Value"], y=subset["Device Name"], orientation="h",
        marker_color=colors, text=[f"{v:.0f}%" for v in subset["Value"]],
        textposition="outside", cliponaxis=False,
    ))
    fig.update_layout(bargap=0.55)
    fig.update_xaxes(range=[0, 105], title=None)
    fig.update_yaxes(title=None)
    return _style(fig, height=max(200, 46 * len(subset) + 60))
