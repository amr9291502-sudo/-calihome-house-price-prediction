"""Streamlit entry point for the uploaded, self-contained CaliHome app."""
import ast
from pathlib import Path

import streamlit as st

# Load the editable application source, including the integrated Market Map page.
_source = Path(__file__).with_name("app_source_unpacked.py").read_text(encoding="utf-8")

# Shared interaction styling: sidebar active state + responsive hover cards.
_CALIHOME_NAV_CSS = """
<style>
/* Desktop: pin the sidebar open without forcing mobile drawer positioning. */
@media (min-width: 769px) {
    [data-testid="stSidebar"],
    section[data-testid="stSidebar"],
    [data-testid="stSidebar"][aria-expanded="false"] {
        display: block !important;
        visibility: visible !important;
        width: 280px !important;
        min-width: 280px !important;
        max-width: 280px !important;
        flex: 0 0 280px !important;
        margin-left: 0 !important;
        transform: none !important;
    }

    [data-testid="stSidebar"] > div:first-child,
    section[data-testid="stSidebar"] > div:first-child {
        width: 280px !important;
        min-width: 280px !important;
        max-width: 280px !important;
    }

    [data-testid="stSidebarCollapseButton"],
    [data-testid="stSidebarCollapsedControl"],
    [data-testid="collapsedControl"],
    [data-testid="stSidebarResizer"],
    [data-testid="stSidebarResizeHandle"] {
        display: none !important;
        visibility: hidden !important;
        pointer-events: none !important;
    }

    [data-testid="stMain"] {
        flex: 1 1 auto !important;
        min-width: 0 !important;
        width: auto !important;
    }

    [data-testid="stMainBlockContainer"] {
        width: 100% !important;
        max-width: 100% !important;
        min-width: 0 !important;
        box-sizing: border-box !important;
    }
}

/* Mobile: do not override Streamlit's native drawer width, position or transform. */
@media (max-width: 768px) {
    button[data-testid="stSidebarCollapseButton"],
    [data-testid="stSidebarCollapsedControl"],
    [data-testid="collapsedControl"] {
        display: flex !important;
        visibility: visible !important;
        pointer-events: auto !important;
    }

    [data-testid="stMain"],
    [data-testid="stMainBlockContainer"] {
        min-width: 0 !important;
        width: 100% !important;
        max-width: 100% !important;
        box-sizing: border-box !important;
    }
}

/* Responsive metric row: cards wrap cleanly instead of squeezing their labels. */
div[data-testid="stHorizontalBlock"]:has(.metric-card) {
    display: grid !important;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 190px), 1fr)) !important;
    gap: 16px !important;
    align-items: stretch !important;
}

div[data-testid="stHorizontalBlock"]:has(.metric-card) > div[data-testid="column"] {
    width: auto !important;
    min-width: 0 !important;
    max-width: 100% !important;
    flex: initial !important;
}

.metric-card {
    width: 100% !important;
    min-width: 0 !important;
    height: 100% !important;
    box-sizing: border-box !important;
}

.metric-label {
    line-height: 1.4 !important;
    overflow-wrap: normal !important;
    word-break: normal !important;
}

.metric-value {
    font-size: clamp(18px, 1.8vw, 27px) !important;
    line-height: 1.2 !important;
    overflow-wrap: anywhere !important;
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
