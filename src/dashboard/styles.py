"""Visual theme for the NetAgent AI dashboard (colors + custom CSS)."""

import streamlit as st

# Colour tokens -------------------------------------------------------------
BG = "#0b1220"
SURFACE = "#111a2e"
SURFACE_ALT = "#0e1627"
BORDER = "#1f2b45"
TEXT = "#e6edf7"
MUTED = "#8da2c0"
ACCENT = "#38bdf8"

# One colour per status, used everywhere (pills, cards, charts).
STATUS_COLORS = {
    "normal": "#34d399",
    "warning": "#fbbf24",
    "critical": "#f87171",
    "unknown": "#94a3b8",
    "other": "#64748b",
}

SOURCE_COLORS = {
    "SNMP": "#38bdf8",
    "ICMP": "#a78bfa",
}

_NORMALIZED = {
    "normal": "normal",
    "ok": "normal",
    "warning": "warning",
    "critical": "critical",
    "unknown": "unknown",
}


def status_key(status):
    """Map a raw status string to one of the known status keys."""
    return _NORMALIZED.get(str(status).strip().lower(), "other")


def status_color(status):
    return STATUS_COLORS[status_key(status)]


CSS = f"""
<style>
.stApp {{ background: {BG}; color: {TEXT}; }}
header[data-testid="stHeader"] {{ background: transparent; }}
#MainMenu, footer {{ visibility: hidden; }}
[data-testid="stAppDeployButton"], .stDeployButton {{ display: none; }}
.block-container {{ padding-top: 2rem; padding-bottom: 3rem; max-width: 1500px; }}

/* Sidebar */
[data-testid="stSidebar"] {{ background: {SURFACE_ALT}; border-right: 1px solid {BORDER}; }}
.na-brand {{ display:flex; align-items:center; gap:.65rem; padding:.2rem 0 .4rem 0; }}
.na-logo {{ width:36px; height:36px; border-radius:9px; background:{ACCENT}22;
            border:1px solid {ACCENT}66; display:flex; align-items:center; justify-content:center; }}
.na-brand-name {{ font-size:1.15rem; font-weight:700; letter-spacing:.02em; line-height:1.1; }}
.na-brand-sub {{ font-size:.68rem; color:{MUTED}; text-transform:uppercase; letter-spacing:.08em; }}
.na-side-label {{ font-size:.68rem; color:{MUTED}; text-transform:uppercase;
                  letter-spacing:.1em; margin:1.1rem 0 .4rem 0; font-weight:600; }}
.na-side-row {{ display:flex; justify-content:space-between; gap:.5rem; font-size:.8rem;
                padding:.22rem 0; border-bottom:1px dashed {BORDER}; }}
.na-side-row span:first-child {{ color:{MUTED}; }}
.na-side-row span:last-child {{ text-align:right; }}

/* Header */
.na-header {{ display:flex; justify-content:space-between; align-items:flex-end; gap:1rem;
              flex-wrap:wrap; padding-bottom:1rem; margin-bottom:1.1rem;
              border-bottom:1px solid {BORDER}; }}
.na-title {{ font-size:1.9rem; font-weight:700; letter-spacing:.01em; margin:0; line-height:1.15; }}
.na-subtitle {{ color:{MUTED}; font-size:.95rem; margin-top:.2rem; }}
.na-chips {{ display:flex; gap:.5rem; flex-wrap:wrap; }}
.na-chip {{ background:{SURFACE}; border:1px solid {BORDER}; border-radius:8px;
            padding:.4rem .7rem; font-size:.78rem; line-height:1.25; }}
.na-chip b {{ display:block; font-size:.62rem; color:{MUTED}; text-transform:uppercase;
              letter-spacing:.09em; font-weight:600; }}

/* KPI cards */
.na-kpi {{ background:{SURFACE}; border:1px solid {BORDER}; border-radius:12px;
           padding:1rem 1.1rem; height:100%; position:relative; }}
.na-kpi-top {{ display:flex; justify-content:space-between; align-items:center; gap:.4rem; min-height:2.2rem; }}
.na-kpi-label {{ color:{MUTED}; font-size:.68rem; text-transform:uppercase;
                 letter-spacing:.06em; font-weight:600; line-height:1.25; }}
.na-kpi-icon {{ width:30px; height:30px; border-radius:8px; display:flex;
                align-items:center; justify-content:center; }}
.na-kpi-value {{ font-size:2.1rem; font-weight:700; line-height:1.1; margin-top:.5rem; }}
.na-kpi-note {{ color:{MUTED}; font-size:.74rem; margin-top:.25rem; }}

@media (max-width: 1250px) {{
  .na-kpi {{ padding:.8rem .8rem; }}
  .na-kpi-icon {{ display:none; }}
  .na-kpi-top {{ min-height:2.4rem; }}
  .na-kpi-value {{ font-size:1.7rem; }}
  .na-title {{ font-size:1.6rem; }}
}}

/* Section headers */
.na-section {{ margin:2rem 0 .75rem 0; }}
.na-section h3 {{ margin:0; font-size:1.15rem; font-weight:650; padding:0; }}
.na-section p {{ margin:.15rem 0 0 0; color:{MUTED}; font-size:.82rem; }}

/* Cards / panels */
.na-panel {{ background:{SURFACE}; border:1px solid {BORDER}; border-radius:12px; padding:1rem 1.1rem; }}
.na-note {{ background:{ACCENT}12; border:1px solid {ACCENT}40; border-radius:10px;
            padding:.6rem .85rem; font-size:.8rem; color:{TEXT}; margin-bottom:.9rem; }}
.na-empty {{ background:{SURFACE}; border:1px dashed {BORDER}; border-radius:12px;
             padding:1.6rem 1rem; text-align:center; color:{MUTED}; font-size:.88rem; }}
.na-empty b {{ color:{TEXT}; display:block; margin-bottom:.25rem; font-size:.95rem; }}
.na-error {{ background:{STATUS_COLORS['critical']}14; border:1px solid {STATUS_COLORS['critical']}66;
             border-radius:12px; padding:1rem 1.1rem; font-size:.9rem; }}

/* Pills */
.na-pill {{ display:inline-flex; align-items:center; gap:.38rem; border-radius:999px;
            padding:.12rem .6rem; font-size:.72rem; font-weight:600; white-space:nowrap;
            border:1px solid transparent; }}
.na-dot {{ width:7px; height:7px; border-radius:50%; display:inline-block; }}
.na-tag {{ display:inline-block; border-radius:6px; padding:.08rem .45rem; font-size:.7rem;
           font-weight:600; background:{BORDER}; color:{TEXT}; }}

/* Device table */
.na-table-wrap {{ background:{SURFACE}; border:1px solid {BORDER}; border-radius:12px;
                  overflow-x:auto; }}
table.na-table {{ width:100%; border-collapse:collapse; font-size:.84rem; }}
table.na-table th {{ text-align:left; color:{MUTED}; font-size:.68rem; text-transform:uppercase;
                     letter-spacing:.09em; font-weight:600; padding:.7rem .9rem;
                     border-bottom:1px solid {BORDER}; background:{SURFACE_ALT}; white-space:nowrap; }}
table.na-table td {{ padding:.62rem .9rem; border-bottom:1px solid {BORDER}; vertical-align:middle; }}
table.na-table tr:last-child td {{ border-bottom:none; }}
table.na-table tr:hover td {{ background:{ACCENT}0a; }}
.na-sub {{ color:{MUTED}; font-size:.72rem; }}

/* Diagnosis cards */
.na-diag {{ background:{SURFACE}; border:1px solid {BORDER}; border-left-width:4px;
            border-radius:10px; padding:.8rem 1rem; margin-bottom:.6rem; }}
.na-diag-top {{ display:flex; justify-content:space-between; align-items:center;
                gap:.6rem; flex-wrap:wrap; }}
.na-diag-dev {{ font-weight:650; font-size:.95rem; }}
.na-diag-problem {{ margin-top:.35rem; font-size:.9rem; }}
.na-diag-action {{ margin-top:.3rem; font-size:.82rem; color:{MUTED}; }}
.na-diag-action b {{ color:{TEXT}; font-weight:600; }}
.na-diag-caveat {{ margin-top:.35rem; font-size:.72rem; color:{MUTED}; font-style:italic; }}

/* Streamlit widgets */
div[data-testid="stDataFrame"] {{ border:1px solid {BORDER}; border-radius:10px; overflow:hidden; }}
hr {{ border-color:{BORDER}; }}
</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)
