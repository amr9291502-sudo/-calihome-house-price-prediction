"""CaliHome — Real Estate Intelligence Platform."""
import streamlit as st

from calihome.config import APP_NAME, APP_TAGLINE
from calihome.ui import inject_custom_css, render_sidebar_brand

st.set_page_config(
    page_title=f"{APP_NAME} | {APP_TAGLINE}",
    page_icon=":material/apartment:",
    layout="wide",
    initial_sidebar_state="expanded",
)

if "ch_theme" not in st.session_state:
    st.session_state["ch_theme"] = "Light"

with st.sidebar:
    render_sidebar_brand()
    st.markdown("##### Appearance")
    st.segmented_control(
        "Choose appearance",
        options=["Light", "Dark"],
        format_func=lambda value: "☀️ Light" if value == "Light" else "🌙 Dark",
        key="ch_theme",
        label_visibility="collapsed",
    )

inject_custom_css()

# Runtime appearance layer, applied consistently across every page.
dark = st.session_state["ch_theme"] == "Dark"
bg = "#101018" if dark else "#FFFFFF"
surface = "#181824" if dark else "#FFFFFF"
surface_alt = "#211F2D" if dark else "#FBFAFF"
ink = "#F4F1FA" if dark else "#17131F"
muted = "#B7AEC5" if dark else "#716B7C"
line = "#383344" if dark else "#EAE5F2"
hover = "#38264F" if dark else "#F1E8FF"
shadow = "rgba(0,0,0,.24)" if dark else "rgba(101,0,204,.07)"

st.html(f"""
<style>
:root {{ color-scheme: {"dark" if dark else "light"}; }}
html, body, .stApp, [data-testid="stAppViewContainer"],
[data-testid="stMain"], [data-testid="stMainBlockContainer"] {{
    background: {bg} !important; color: {ink} !important;
}}
[data-testid="stSidebar"] {{ background: {surface_alt} !important; border-right-color: {line} !important; }}
[data-testid="stHeader"] {{ background: {bg} !important; }}
h1, h2, h3, h4, h5, p, label, li, [data-testid="stMarkdownContainer"],
[data-testid="stCaptionContainer"], [data-testid="stMetricLabel"],
[data-testid="stMetricValue"], [data-testid="stMetricDelta"] {{ color: {ink}; }}
[data-testid="stCaptionContainer"], .ch-page-subtitle, .ch-section-sub,
.ch-kpi-label, .ch-kpi-sub, .ch-sidebar-sub {{ color: {muted} !important; }}
.ch-sidebar-brand, .ch-kpi-card, [data-testid="stMetric"],
[data-testid="stVerticalBlockBorderWrapper"], .ch-welcome-card,
.ch-insight-card, .ch-empty-state {{
    background: {surface} !important; border-color: {line} !important;
    box-shadow: 0 8px 24px {shadow};
}}
.ch-sidebar-title, .ch-page-title, .ch-welcome-title, .ch-kpi-value,
.ch-insight-title, .ch-empty-state h4 {{ color: {ink} !important; }}
.ch-page-header {{ border-bottom-color: {line} !important; }}
[data-testid="stSidebarNav"] a {{ color: {ink} !important; }}
[data-testid="stSidebarNav"] a:hover,
[data-testid="stSidebarNav"] a[aria-current="page"] {{
    background: {hover} !important; color: #B98BFF !important;
    border-left-color: #A64DFF !important;
}}
[data-baseweb="select"] > div, [data-baseweb="input"] > div,
input, textarea {{ background: {surface} !important; color: {ink} !important; border-color: {line} !important; }}
[data-baseweb="popover"], [data-baseweb="menu"], [role="listbox"] {{
    background: {surface} !important; color: {ink} !important;
}}
[data-testid="stExpander"], [data-testid="stAlert"] {{
    background: {surface} !important; border-color: {line} !important;
}}
[data-testid="stTabs"] button {{ color: {muted} !important; }}
[data-testid="stTabs"] button[aria-selected="true"] {{ color: #B98BFF !important; }}
[data-testid="stDataFrame"], [data-testid="stTable"] {{ border-color: {line} !important; }}
</style>
""")

pages = st.navigation(
    {
        "Workspace": [
            st.Page("app_pages/dashboard.py", title="Overview", icon=":material/dashboard:", default=True),
            st.Page("app_pages/exploration.py", title="Explore Data", icon=":material/query_stats:"),
            st.Page("app_pages/prediction.py", title="Price Prediction", icon=":material/calculate:"),
        ],
        "Modeling & Analytics": [
            st.Page("app_pages/regression.py", title="Regression Lab", icon=":material/trending_up:"),
            st.Page("app_pages/classification.py", title="Classification Lab", icon=":material/category:"),
            st.Page("app_pages/clustering.py", title="Market Segments", icon=":material/hub:"),
            st.Page("app_pages/feature_importance.py", title="Model Insights", icon=":material/bar_chart:"),
        ],
        "Documentation": [
            st.Page("app_pages/about.py", title="About Project", icon=":material/info:"),
        ],
    },
    position="sidebar",
)

with st.sidebar:
    st.divider()
    st.caption(
        "**Pipeline Context**\n\n"
        "20,640 CA census block groups · 80/20 split · Training-fitted IQR capping."
    )

try:
    pages.run()
except Exception as exc:
    st.error(
        "An unexpected error occurred while rendering this view. "
        "Please verify your inputs or reload the page."
    )
    with st.expander("Technical Details"):
        st.exception(exc)