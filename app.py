"""Streamlit entry point for the uploaded, self-contained CaliHome app."""
import ast
from pathlib import Path

import streamlit as st

# Load the editable application source, including the integrated Market Map page.
_source = Path(__file__).with_name("app_source_unpacked.py").read_text(encoding="utf-8")

# Shared interaction styling: sidebar active state + responsive hover cards.
_CALIHOME_NAV_CSS = """
<style>
/* Keep the left workspace sidebar permanently visible and expanded. */
[data-testid="stSidebar"],
[data-testid="stSidebar"][aria-expanded="false"] {
    display: block !important;
    visibility: visible !important;
    width: 285px !important;
    min-width: 285px !important;
    max-width: 285px !important;
    margin-left: 0 !important;
    transform: translateX(0) !important;
}
[data-testid="stSidebar"] > div:first-child {
    width: 285px !important;
    min-width: 285px !important;
}
[data-testid="stSidebarCollapseButton"],
[data-testid="stSidebarCollapsedControl"] {
    display: none !important;
    visibility: hidden !important;
    pointer-events: none !important;
}
/* Sidebar navigation */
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

/* Dashboard cards and KPI tiles: lift + soft blue highlight on hover.
   The normal colors are untouched; the effect disappears automatically on mouse leave. */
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
_injection = "st.markdown(_CALIHOME_NAV_CSS, unsafe_allow_html=True)\nst.html(\"<script>\\n(function () {\\n  const root = document.documentElement;\\n  const protect = () => {\\n    if (root.getAttribute(\\\"translate\\\") !== \\\"no\\\") root.setAttribute(\\\"translate\\\", \\\"no\\\");\\n    if (!root.classList.contains(\\\"notranslate\\\")) root.classList.add(\\\"notranslate\\\");\\n    if (document.body) {\\n      if (document.body.getAttribute(\\\"translate\\\") !== \\\"no\\\") document.body.setAttribute(\\\"translate\\\", \\\"no\\\");\\n      if (!document.body.classList.contains(\\\"notranslate\\\")) document.body.classList.add(\\\"notranslate\\\");\\n    }\\n    const app = document.querySelector(\\\".stApp\\\");\\n    if (app && !app.classList.contains(\\\"notranslate\\\")) app.classList.add(\\\"notranslate\\\");\\n    let meta = document.head.querySelector('meta[name=\\\"google\\\"]');\\n    if (!meta) {\\n      meta = document.createElement(\\\"meta\\\");\\n      meta.name = \\\"google\\\";\\n      document.head.appendChild(meta);\\n    }\\n    if (meta.content !== \\\"notranslate\\\") meta.content = \\\"notranslate\\\";\\n  };\\n  protect();\\n  new MutationObserver(protect).observe(root, {\\n    attributes: true,\\n    attributeFilter: [\\\"lang\\\", \\\"translate\\\", \\\"class\\\"]\\n  });\\n  if (document.body) {\\n    new MutationObserver(protect).observe(document.body, { childList: true, subtree: true });\\n  }\\n})();\\n</script>\", unsafe_allow_javascript=True)\n"

if _page_config_end is not None:
    _lines.insert(_page_config_end, _injection)
else:
    _lines.insert(0, _injection)

_source = "".join(_lines)
exec(compile(_source, "app.py", "exec"), globals())
