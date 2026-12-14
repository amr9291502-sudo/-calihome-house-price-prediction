"""Streamlit entry point for CaliHome with optional feature modules and theme controls."""
import base64
import gzip
from pathlib import Path
import streamlit as st

_payload = Path(__file__).with_name("app_source.py.gz.b64").read_text(encoding="utf-8").strip()
_source = gzip.decompress(base64.b64decode(_payload)).decode("utf-8")

_old_nav = '["Overview", "Explore Data", "Price Prediction", "Regression Lab",\n         "Market Segments", "Model Insights", "About the Project"]'
_new_nav = '["Overview", "Explore Data", "Market Map", "Price Prediction", "Regression Lab",\n         "Market Segments", "Model Insights", "About the Project"]'
if _old_nav not in _source:
    raise RuntimeError("CaliHome navigation hook was not found.")
_source = _source.replace(_old_nav, _new_nav, 1)

_old_page = 'elif page == "Price Prediction":'
_new_page = '''elif page == "Market Map":
    from market_map import render_market_map
    render_market_map(df, TARGET, money_from_target, hero, section, metric)

elif page == "Price Prediction":'''
if _old_page not in _source:
    raise RuntimeError("CaliHome page insertion point was not found.")
_source = _source.replace(_old_page, _new_page, 1)

_css_anchor = '</style>\n""", unsafe_allow_html=True)\n\nFEATURES = ['
_theme_css = r'''</style>
""", unsafe_allow_html=True)

# Light / Dark appearance
if st.session_state.get("calihome_dark_mode", False):
    st.markdown("""
    <style>
    :root { color-scheme: dark; }
    .stApp, [data-testid="stAppViewContainer"] {
      background:linear-gradient(135deg,#0D1421 0%,#121B2C 100%) !important;
      color:#F2F4FA !important;
    }
    [data-testid="stHeader"] {background:rgba(13,20,33,.92) !important;}
    [data-testid="stSidebar"] {background:#0B1423 !important; border-right:1px solid #26344A;}
    [data-testid="stSidebar"] * {color:#E8EDF7 !important;}
    .section-title, h1, h2, h3, h4, p, label, .stMarkdown,
    [data-testid="stCaptionContainer"] {color:#E8EDF7;}
    .section-sub, .small-note {color:#AAB4C5 !important;}
    .metric-card, .panel, div[data-testid="stDataFrame"] {
      background:#192235 !important; border-color:#2B3850 !important;
      color:#F2F4FA !important; box-shadow:0 8px 24px rgba(0,0,0,.18) !important;
    }
    .metric-label, .metric-note {color:#AAB4C5 !important;}
    .metric-value {color:#FFFFFF !important;}
    div[data-baseweb="input"] > div, div[data-baseweb="select"] > div,
    div[data-baseweb="textarea"] > div, [data-testid="stNumberInput"] input,
    [data-testid="stTextInput"] input {
      background:#202C41 !important; color:#F2F4FA !important; border-color:#3A4962 !important;
    }
    [data-testid="stDataFrame"] *, [data-testid="stTable"] * {color:#E8EDF7 !important;}
    [data-testid="stTabs"] button {color:#DCE5F4 !important;}
    [data-testid="stExpander"] {border-color:#34435B !important;}
    [data-testid="stAlert"] {background:#1B2940 !important; color:#E8EDF7 !important;}
    hr {border-color:#34435B !important;}
    </style>
    """, unsafe_allow_html=True)

FEATURES = ['''
if _css_anchor not in _source:
    raise RuntimeError("CaliHome style insertion point was not found.")
_source = _source.replace(_css_anchor, _theme_css, 1)

_sidebar_anchor = 'with st.sidebar:\n    st.markdown("## ⌂ CaliHome")'
_sidebar_replacement = '''# Standalone appearance switch at the very top of the sidebar.
st.markdown("""
<style>
[data-testid="stSidebar"] [data-testid="stToggle"] {
  margin: 0.25rem 0 1rem 0;
  padding: 0.75rem 0.85rem;
  border: 1px solid rgba(138,5,255,.28);
  border-radius: 12px;
  background: rgba(138,5,255,.07);
}
[data-testid="stSidebar"] [data-testid="stToggle"] label {
  font-weight: 650;
}
</style>
""", unsafe_allow_html=True)
st.sidebar.toggle(
    "🌙  Dark mode",
    value=st.session_state.get("calihome_dark_mode", False),
    key="calihome_dark_mode",
    help="Switch between CaliHome light and dark appearance."
)

with st.sidebar:
    st.markdown("## ⌂ CaliHome")'''
if _sidebar_anchor not in _source:
    raise RuntimeError("CaliHome sidebar insertion point was not found.")
_source = _source.replace(_sidebar_anchor, _sidebar_replacement, 1)
_source = _source.replace('template="plotly_white"', 'template=("plotly_dark" if st.session_state.get("calihome_dark_mode", False) else "plotly_white")')

exec(compile(_source, "app.py", "exec"), globals())
