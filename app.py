"""Streamlit entry point for the uploaded, self-contained CaliHome app."""
import ast
from pathlib import Path

import streamlit as st

# Load the editable application source, including the integrated Market Map page.
_source = Path(__file__).with_name("app_source_unpacked.py").read_text(encoding="utf-8")

# Shared interaction styling: sidebar active state + responsive hover cards.
_CALIHOME_NAV_CSS = """
<style>
/* Responsive sidebar sizing: desktop rail, tablet rail, mobile drawer.
   Streamlit retains control of visibility, slide-in transform and toggle buttons. */
[data-testid="stSidebar"] {
    box-sizing: border-box !important;
    width: clamp(14.5rem, 22vw, 17.5rem) !important;
    min-width: 0 !important;
    max-width: min(17.5rem, 88vw) !important;
}
[data-testid="stSidebar"] > div:first-child {
    box-sizing: border-box !important;
    width: 100% !important;
    min-width: 0 !important;
    max-width: 100% !important;
}
[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
    box-sizing: border-box !important;
    height: 100% !important;
    overflow-x: hidden !important;
    overflow-y: auto !important;
}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"],
[data-testid="stSidebar"] [data-testid="stRadio"],
[data-testid="stSidebar"] [role="radiogroup"] {
    box-sizing: border-box !important;
    width: 100% !important;
    min-width: 0 !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label {
    max-width: 100% !important;
    min-width: 0 !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label p,
[data-testid="stSidebar"] [role="radiogroup"] label span {
    min-width: 0 !important;
    overflow-wrap: anywhere !important;
}

/* Medium split-screen / tablet: slightly narrower sidebar and fluid content. */
@media (min-width: 769px) and (max-width: 1100px) {
    [data-testid="stSidebar"] {
        width: clamp(13.5rem, 23vw, 15.5rem) !important;
        max-width: 30vw !important;
    }
}

/* Phones and narrow split-screen windows: use Streamlit's native slide-over drawer. */
@media (max-width: 768px) {
    [data-testid="stSidebar"] {
        width: min(86vw, 19rem) !important;
        min-width: 0 !important;
        max-width: 86vw !important;
    }
    [data-testid="stSidebar"] > div:first-child {
        width: 100% !important;
        min-width: 0 !important;
        max-width: 100% !important;
    }
    [data-testid="stMain"],
    [data-testid="stMainBlockContainer"] {
        box-sizing: border-box !important;
        min-width: 0 !important;
        width: 100% !important;
        max-width: 100% !important;
    }
    [data-testid="stMainBlockContainer"] {
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }
}

/* Keep content from forcing the sidebar or main canvas wider than the viewport. */
[data-testid="stMain"] {
    flex: 1 1 0 !important;
    min-width: 0 !important;
    max-width: 100% !important;
}
[data-testid="stMainBlockContainer"] {
    box-sizing: border-box !important;
    min-width: 0 !important;
    max-width: 100% !important;
}

/* Responsive KPI layout:
   Keep Streamlit's column components as flex items so cards retain real width.
   Four columns on wide screens, two on medium screens, and one on phones. */
div[data-testid="stHorizontalBlock"]:has(.metric-card) {
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: wrap !important;
    gap: 16px !important;
    align-items: stretch !important;
}

div[data-testid="stHorizontalBlock"]:has(.metric-card) > div[data-testid="column"] {
    flex: 1 1 calc(25% - 12px) !important;
    width: auto !important;
    min-width: 200px !important;
    max-width: calc(25% - 12px) !important;
    box-sizing: border-box !important;
}

div[data-testid="column"]:has(.metric-card) > div,
div[data-testid="column"]:has(.metric-card) [data-testid="stVerticalBlock"] {
    width: 100% !important;
    min-width: 0 !important;
}

.metric-card {
    display: block !important;
    width: 100% !important;
    min-width: 0 !important;
    max-width: 100% !important;
    min-height: 120px !important;
    height: 100% !important;
    box-sizing: border-box !important;
    overflow-wrap: normal !important;
}

.metric-label {
    line-height: 1.45 !important;
    overflow-wrap: break-word !important;
    word-break: normal !important;
}

.metric-value {
    font-size: clamp(18px, 1.8vw, 27px) !important;
    line-height: 1.2 !important;
    overflow-wrap: break-word !important;
    word-break: normal !important;
}

@media (max-width: 900px) {
    div[data-testid="stHorizontalBlock"]:has(.metric-card) > div[data-testid="column"] {
        flex-basis: calc(50% - 8px) !important;
        max-width: calc(50% - 8px) !important;
        min-width: 200px !important;
    }
}

@media (max-width: 560px) {
    div[data-testid="stHorizontalBlock"]:has(.metric-card) > div[data-testid="column"] {
        flex-basis: 100% !important;
        max-width: 100% !important;
        min-width: 0 !important;
    }
}

/* Global glass surfaces aligned with the CaliHome night background. */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(145deg, rgba(12,43,70,.82), rgba(6,27,49,.88)) !important;
    border: 1px solid rgba(105,205,224,.24) !important;
    border-radius: 18px !important;
    box-shadow: 0 12px 32px rgba(0,8,22,.20), inset 0 1px 0 rgba(210,243,255,.04) !important;
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
}
[data-testid="stDataFrame"], [data-testid="stTable"], [data-testid="stPlotlyChart"] {
    background: rgba(7,29,51,.70) !important;
    border: 1px solid rgba(105,205,224,.20) !important;
    border-radius: 16px !important;
}

/* Sidebar navigation interaction states. */
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label,
[data-testid="stSidebar"] [role="radiogroup"] > label {
    position: relative !important;
    display: flex !important;
    align-items: center !important;
    width: 100% !important;
    box-sizing: border-box !important;
    border: 1px solid transparent !important;
    border-radius: 10px !important;
    padding: 10px 12px !important;
    margin: 4px 0 !important;
    overflow: hidden !important;
    transition:
        background-color 220ms ease,
        border-color 220ms ease,
        box-shadow 220ms ease,
        transform 220ms ease !important;
}

[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:hover,
[data-testid="stSidebar"] [role="radiogroup"] > label:hover {
    background: rgba(59, 130, 246, 0.12) !important;
    border-color: rgba(96, 165, 250, 0.24) !important;
}

[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:has(input:checked),
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:has([aria-checked="true"]),
[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked),
[data-testid="stSidebar"] [role="radiogroup"] > label:has([aria-checked="true"]) {
    background: linear-gradient(
        100deg,
        rgba(37, 99, 235, 0.50) 0%,
        rgba(37, 99, 235, 0.27) 100%
    ) !important;
    border-color: rgba(96, 165, 250, 0.55) !important;
    box-shadow:
        inset 5px 0 0 #3B82F6,
        0 4px 14px rgba(15, 23, 42, 0.16) !important;
    transform: translateX(3px) !important;
    animation: calihome-banner-arrive 300ms cubic-bezier(.2,.8,.2,1) both;
}

@keyframes calihome-banner-arrive {
    from {
        opacity: .55;
        transform: translateX(-8px);
        filter: brightness(.85);
    }
    to {
        opacity: 1;
        transform: translateX(3px);
        filter: brightness(1);
    }
}

/* Dashboard cards: subtle hover lift on devices that support hover. */
[data-testid="stMetric"],
[data-testid="stVerticalBlockBorderWrapper"],
div[class*="metric-card"],
div[class*="kpi-card"],
div[class*="stat-card"],
div[class*="dashboard-card"],
div[class*="insight-card"],
div[class*="model-card"],
div[class*="feature-card"],
div[class*="info-card"],
div[class*="custom-card"],
div[class*="card-container"] {
    transition:
        transform 240ms cubic-bezier(.2,.8,.2,1),
        box-shadow 240ms ease,
        border-color 240ms ease,
        filter 240ms ease !important;
    transform-origin: center center;
}

@media (hover: hover) and (pointer: fine) {
    [data-testid="stMetric"]:hover,
    [data-testid="stVerticalBlockBorderWrapper"]:hover,
    div[class*="metric-card"]:hover,
    div[class*="kpi-card"]:hover,
    div[class*="stat-card"]:hover,
    div[class*="dashboard-card"]:hover,
    div[class*="insight-card"]:hover,
    div[class*="model-card"]:hover,
    div[class*="feature-card"]:hover,
    div[class*="info-card"]:hover,
    div[class*="custom-card"]:hover,
    div[class*="card-container"]:hover {
        transform: translateY(-5px) scale(1.012) !important;
        border-color: rgba(71, 153, 190, 0.55) !important;
        box-shadow:
            0 12px 28px rgba(31, 91, 121, 0.16),
            0 0 0 1px rgba(92, 177, 207, 0.18) !important;
        filter: brightness(1.015);
        z-index: 5;
    }
}

@media (prefers-reduced-motion: reduce) {
    [data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label,
    [data-testid="stSidebar"] [role="radiogroup"] > label,
    [data-testid="stMetric"],
    [data-testid="stVerticalBlockBorderWrapper"],
    div[class*="metric-card"],
    div[class*="kpi-card"],
    div[class*="stat-card"],
    div[class*="dashboard-card"],
    div[class*="insight-card"],
    div[class*="model-card"],
    div[class*="feature-card"],
    div[class*="info-card"],
    div[class*="custom-card"],
    div[class*="card-container"] {
        transition: none !important;
        animation: none !important;
    }
}
</style>
"""

_tree = ast.parse(_source)
_page_config_end = None

for _node in _tree.body:
    if (
        isinstance(_node, ast.Expr)
        and isinstance(_node.value, ast.Call)
        and isinstance(_node.value.func, ast.Attribute)
        and isinstance(_node.value.func.value, ast.Name)
        and _node.value.func.value.id == "st"
        and _node.value.func.attr == "set_page_config"
    ):
        _page_config_end = _node.end_lineno
        break

_lines = _source.splitlines(keepends=True)
_injection = "st.markdown(_CALIHOME_NAV_CSS, unsafe_allow_html=True)\n"

if _page_config_end is not None:
    _lines.insert(_page_config_end, _injection)
else:
    _lines.insert(0, _injection)

_source = "".join(_lines)
exec(compile(_source, "app.py", "exec"), globals())
