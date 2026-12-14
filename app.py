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


# Replace only the prediction UI; the trained estimator and training pipeline remain untouched.
_old_prediction_ui = '''elif page == "Price Prediction":
    hero("PREDICTION STUDIO", "Estimate a property's market value.",
         "Adjust the property and neighborhood characteristics, then generate an estimate using the project's trained Random Forest model.")
    model = bundle["reg_models"]["Random Forest"]
    defaults = df[FEATURES].median()
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown("### Property characteristics")
    st.caption("Values are initialized to dataset medians. Change any input to explore a different scenario.")
    values = {}
    descriptions = {
        "MedInc": "Median income in the block group (in tens of thousands of USD).",
        "HouseAge": "Median house age in years.",
        "AveRooms": "Average number of rooms per household.",
        "AveBedrms": "Average number of bedrooms per household.",
        "Population": "Block-group population.",
        "AveOccup": "Average household occupancy.",
        "Latitude": "Geographic latitude.",
        "Longitude": "Geographic longitude.",
    }
    cols = st.columns(2)
    for i, feature in enumerate(FEATURES):
        low = float(df[feature].quantile(.01))
        high = float(df[feature].quantile(.99))
        default = float(np.clip(defaults[feature], low, high))
        with cols[i % 2]:
            values[feature] = st.number_input(
                feature, min_value=low, max_value=high, value=default,
                help=descriptions[feature], format="%.4f"
            )
    st.markdown('</div>', unsafe_allow_html=True)
    if st.button("Calculate estimated value", use_container_width=False):
        row = pd.DataFrame([values], columns=FEATURES)
        for col, (low, high) in bundle["limits"].items():
            row[col] = row[col].clip(low, high)
        prediction = float(model.predict(row)[0])
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown("#### Estimated median house value")
        st.markdown(f'<div style="font-family:Manrope;font-size:42px;font-weight:800;color:#2864DC">{money_from_target(prediction)}</div>',
                    unsafe_allow_html=True)
        st.caption(f"Model output: {prediction:.4f} × $100,000")
        st.progress(float(np.clip(prediction / 5.0, 0, 1)))
        st.info("This is a model estimate based on historical dataset patterns, not a formal appraisal or a live property quote.")
        st.markdown('</div>', unsafe_allow_html=True)
    st.caption("Note: the dataset target is expressed in units of $100,000. The displayed dollar amount converts that unit.")'''
_new_prediction_ui = '''elif page == "Price Prediction":
    hero("PREDICTION STUDIO", "Estimate a property's market value.",
         "Enter eight California Housing signals. The original Random Forest model and training-fitted preprocessing are retained.")
    model = bundle["reg_models"]["Random Forest"]
    defaults = df[FEATURES].median()
    labels = {
        "MedInc": ("Median household income", "In units of $10,000 USD; e.g. 8.5 means $85,000."),
        "HouseAge": ("Median house age", "Years."),
        "AveRooms": ("Average rooms per household", "Rooms per household."),
        "AveBedrms": ("Average bedrooms per household", "Bedrooms per household."),
        "Population": ("Neighborhood population", "People in the census block group."),
        "AveOccup": ("Average household occupancy", "People per household."),
        "Latitude": ("Latitude", "Decimal degrees; California coverage approximately 32–42° N."),
        "Longitude": ("Longitude", "Decimal degrees; California coverage approximately −125 to −114°."),
    }
    st.markdown("""
    <style>
    .prediction-panel {background:var(--secondary-background-color);border:1px solid rgba(138,5,255,.22);
      border-radius:18px;padding:1.1rem 1.2rem;margin:.4rem 0 1rem;}
    .prediction-submit button {background:linear-gradient(100deg,#8A05FF,#6500CC)!important;
      color:white!important;border:0!important;border-radius:12px!important;font-weight:700!important;
      min-height:3rem;box-shadow:0 7px 20px rgba(138,5,255,.2);}
    .prediction-result {border:1px solid rgba(138,5,255,.35);border-radius:18px;padding:1.4rem;
      background:linear-gradient(135deg,rgba(138,5,255,.12),rgba(101,0,204,.035));}
    </style>
    """, unsafe_allow_html=True)
    st.markdown('<div class="prediction-panel">', unsafe_allow_html=True)
    st.markdown("### Property & neighborhood details")
    st.caption("Defaults use dataset medians. Feature names sent to the model remain unchanged.")
    values = {}
    with st.form("calihome_prediction_form", clear_on_submit=False):
        cols = st.columns(2)
        for i, feature in enumerate(FEATURES):
            low = float(df[feature].quantile(.01))
            high = float(df[feature].quantile(.99))
            default = float(np.clip(defaults[feature], low, high))
            label, help_text = labels[feature]
            with cols[i % 2]:
                if feature == "HouseAge":
                    values[feature] = st.number_input(label, min_value=max(1, int(np.ceil(low))),
                        max_value=max(1, int(np.floor(high))), value=int(round(default)),
                        step=1, format="%d", help=help_text)
                elif feature == "Population":
                    values[feature] = st.number_input(label, min_value=max(1, int(np.ceil(low))),
                        max_value=max(1, int(np.floor(high))), value=max(1, int(round(default))),
                        step=1, format="%d", help=help_text)
                elif feature in ("Latitude", "Longitude"):
                    geo_min, geo_max = ((32.0, 42.5) if feature == "Latitude" else (-125.0, -114.0))
                    values[feature] = st.number_input(label, min_value=geo_min, max_value=geo_max,
                        value=float(np.clip(default, geo_min, geo_max)), step=0.001,
                        format="%.4f", help=help_text)
                else:
                    min_value = max(0.0001, low)
                    values[feature] = st.number_input(label, min_value=min_value, max_value=max(high, min_value),
                        value=float(np.clip(default, min_value, max(high, min_value))),
                        step=0.01 if feature in ("MedInc", "AveOccup") else 0.1,
                        format="%.3f", help=help_text)
        submitted = st.form_submit_button("✦  Generate property estimate", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    if submitted:
        errors = []
        for feature in ("MedInc", "AveRooms", "AveBedrms", "Population", "AveOccup", "HouseAge"):
            if not np.isfinite(float(values[feature])) or float(values[feature]) <= 0:
                errors.append(f"{labels[feature][0]} must be greater than zero.")
        if values["AveBedrms"] > values["AveRooms"]:
            errors.append("Average bedrooms cannot exceed average rooms per household.")
        if not 32.0 <= values["Latitude"] <= 42.5:
            errors.append("Latitude must be within the California coverage range (32–42.5° N).")
        if not -125.0 <= values["Longitude"] <= -114.0:
            errors.append("Longitude must be within the California coverage range (−125 to −114°).")
        if errors:
            for message in errors:
                st.error(message)
        else:
            # Preserve the exact training feature order and training-fitted IQR clipping.
            row = pd.DataFrame([[values[name] for name in FEATURES]], columns=FEATURES)
            if list(row.columns) != FEATURES:
                raise RuntimeError("Prediction feature order does not match the training schema.")
            for col, (low, high) in bundle["limits"].items():
                row[col] = row[col].clip(low, high)
            row = row[FEATURES]
            try:
                prediction = float(model.predict(row)[0])
                st.markdown('<div class="prediction-result">', unsafe_allow_html=True)
                st.markdown("#### Estimated median house value")
                st.markdown(f'<div style="font-size:2.55rem;font-weight:800;color:#8A05FF;line-height:1.2">{money_from_target(prediction)}</div>',
                            unsafe_allow_html=True)
                st.caption(f"Random Forest output: {prediction:.4f} × $100,000")
                st.info("This is a statistical estimate from historical California Housing data, not a formal appraisal or live listing price.")
                st.markdown('</div>', unsafe_allow_html=True)
                with st.expander("Review values sent to the model"):
                    st.dataframe(row, use_container_width=True, hide_index=True)
            except Exception as exc:
                st.error("The model could not generate an estimate for these inputs.")
                st.exception(exc)
    st.caption("Income is measured in $10,000 units. The model target is measured in $100,000 units and is converted to dollars for display.")'''
if _old_prediction_ui not in _source:
    raise RuntimeError("Original prediction form was not found; deployment halted safely.")
_source = _source.replace(_old_prediction_ui, _new_prediction_ui, 1)


_old_page = 'elif page == "Price Prediction":'
_new_page = '''elif page == "Market Map":
    from market_map import render_market_map
    render_market_map(df, TARGET, money_from_target, hero, section, metric)

elif page == "Price Prediction":'''
if _old_page not in _source:
    raise RuntimeError("CaliHome page insertion point was not found.")
_source = _source.replace(_old_page, _new_page, 1)

_css_anchor = '</style>\n""", unsafe_allow_html=True)\n\nFEATURES = ['
_theme_css = r'''/* CaliHome premium UI layer */
:root {
  --calihome-purple: #8A05FF;
  --calihome-purple-deep: #6500CC;
  --calihome-ink: #15141A;
  --calihome-muted: #777580;
  --calihome-border: #E9E7ED;
  --calihome-surface: #FFFFFF;
  --calihome-soft: #F8F8FA;
}
html, body, [class*="css"] {
  font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}
.stApp, [data-testid="stAppViewContainer"] {
  background: #FFFFFF;
  color: var(--calihome-ink);
}
.block-container {
  max-width: 1440px;
  padding-top: 2.2rem;
  padding-bottom: 3.5rem;
}
h1, h2, h3, h4 {
  color: var(--calihome-ink);
  letter-spacing: -0.035em;
}
h1 { font-weight: 750; line-height: 1.12; }
h2, h3 { font-weight: 680; line-height: 1.2; }
p, li, [data-testid="stCaptionContainer"] {
  line-height: 1.62;
}
[data-testid="stCaptionContainer"] { color: var(--calihome-muted); }
[data-testid="stSidebar"] {
  background: #FBFAFD;
  border-right: 1px solid var(--calihome-border);
}
[data-testid="stSidebar"] > div:first-child { padding-top: 1.35rem; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2 {
  letter-spacing: -0.045em;
  font-weight: 780;
}
[data-testid="stRadio"] label,
[data-testid="stCheckbox"] label,
[data-testid="stToggle"] label {
  font-size: .93rem;
}
.stButton > button, [data-testid="stFormSubmitButton"] > button,
[data-testid="stDownloadButton"] > button {
  min-height: 2.55rem;
  padding: .55rem 1rem;
  border-radius: 9px;
  font-weight: 650;
  border: 1px solid #DED9E6;
  transition: background-color .16s ease, border-color .16s ease, color .16s ease, box-shadow .16s ease;
}
.stButton > button[kind="primary"],
[data-testid="stFormSubmitButton"] > button[kind="primary"] {
  background: var(--calihome-purple);
  color: #FFFFFF;
  border-color: var(--calihome-purple);
}
.stButton > button:hover, [data-testid="stDownloadButton"] > button:hover {
  border-color: var(--calihome-purple);
  color: var(--calihome-purple-deep);
}
.stButton > button[kind="primary"]:hover,
[data-testid="stFormSubmitButton"] > button[kind="primary"]:hover {
  background: var(--calihome-purple-deep);
  color: #FFFFFF;
  border-color: var(--calihome-purple-deep);
  box-shadow: 0 3px 12px rgba(138,5,255,.16);
}
div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div,
div[data-baseweb="textarea"] > div,
[data-testid="stNumberInput"] input,
[data-testid="stTextInput"] input,
[data-testid="stDateInput"] input {
  min-height: 2.65rem;
  background: #FFFFFF;
  border: 1px solid #DDD9E3;
  border-radius: 8px;
  color: var(--calihome-ink);
  box-shadow: none;
  transition: border-color .15s ease, box-shadow .15s ease;
}
div[data-baseweb="input"] > div:focus-within,
div[data-baseweb="select"] > div:focus-within,
div[data-baseweb="textarea"] > div:focus-within,
[data-testid="stNumberInput"] input:focus,
[data-testid="stTextInput"] input:focus {
  border-color: var(--calihome-purple);
  box-shadow: 0 0 0 3px rgba(138,5,255,.10);
}
[data-testid="stMetric"] {
  background: #FFFFFF;
  border: 1px solid var(--calihome-border);
  border-radius: 12px;
  padding: 1rem 1.1rem;
}
[data-testid="stMetricLabel"] { color: var(--calihome-muted); font-weight: 550; }
[data-testid="stMetricValue"] { color: var(--calihome-ink); font-weight: 760; letter-spacing: -.035em; }
[data-testid="stDataFrame"], [data-testid="stTable"] {
  border: 1px solid var(--calihome-border);
  border-radius: 10px;
  overflow: hidden;
}
[data-testid="stExpander"] {
  border: 1px solid var(--calihome-border);
  border-radius: 10px;
  background: #FFFFFF;
}
[data-testid="stTabs"] [role="tablist"] {
  gap: .35rem;
  border-bottom: 1px solid var(--calihome-border);
}
[data-testid="stTabs"] button[role="tab"] {
  padding: .65rem .9rem;
  font-weight: 620;
}
[data-testid="stTabs"] button[aria-selected="true"] {
  color: var(--calihome-purple-deep);
  border-bottom-color: var(--calihome-purple);
}
[data-testid="stAlert"] { border-radius: 10px; }
div[data-testid="stPlotlyChart"] {
  border: 1px solid var(--calihome-border);
  border-radius: 11px;
  padding: .4rem;
  background: #FFFFFF;
}
hr { border-color: var(--calihome-border); }
@media (max-width: 900px) {
  .block-container { padding: 1.35rem 1rem 2.5rem; }
}
@media (max-width: 600px) {
  .block-container { padding: 1rem .75rem 2rem; }
  h1 { font-size: 1.8rem !important; }
  h2 { font-size: 1.35rem !important; }
  [data-testid="stMetric"] { padding: .8rem; }
  .stButton > button, [data-testid="stFormSubmitButton"] > button {
    width: 100%;
  }
}
</style>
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
/* Workspace navigation tiles: selecting an item navigates immediately. */
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] {gap:.35rem;}
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label {
  display:flex;align-items:center;width:100%;padding:.62rem .78rem;margin:.12rem 0;
  border:1px solid transparent;border-radius:11px;background:rgba(120,120,140,.07);
  transition:background .15s ease,border-color .15s ease;
}
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:hover {
  background:rgba(138,5,255,.16);border-color:rgba(138,5,255,.35);
}
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) {
  background:linear-gradient(100deg,rgba(138,5,255,.27),rgba(101,0,204,.13));
  border-color:#9B4DFF;font-weight:750;
}
/* Sidebar open/close controls stay visible in light and dark themes. */
[data-testid="stSidebarCollapseButton"] button,
[data-testid="stSidebarExpandButton"] button,
[data-testid="stHeader"] button {
  color:#A855F7 !important;background:rgba(138,5,255,.13) !important;
  border:1px solid rgba(168,85,247,.48) !important;border-radius:10px !important;
}
[data-testid="stSidebarCollapseButton"] button:hover,
[data-testid="stSidebarExpandButton"] button:hover,
[data-testid="stHeader"] button:hover {
  color:#FFFFFF !important;background:#7E22CE !important;border-color:#A855F7 !important;
}
/* Primary and form buttons use high-contrast purple in dark mode too. */
.stApp button[kind="primary"],.stApp [data-testid="stFormSubmitButton"] button {
  color:#FFFFFF !important;background:linear-gradient(100deg,#8A05FF,#6500CC) !important;
  border:1px solid #A855F7 !important;
}
.stApp button[kind="primary"]:hover,.stApp [data-testid="stFormSubmitButton"] button:hover {
  color:#FFFFFF !important;background:#7E22CE !important;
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
