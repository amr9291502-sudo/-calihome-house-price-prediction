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
_theme_css = r'''<style>
:root {
  --ch-bg: #FFFFFF;
  --ch-surface: #FFFFFF;
  --ch-surface-soft: #F8F8FA;
  --ch-input: #F7F6FA;
  --ch-text: #17151C;
  --ch-muted: #777580;
  --ch-border: #E8E5ED;
  --ch-border-strong: #D8D3E0;
  --ch-primary: #8A05FF;
  --ch-primary-hover: #6500CC;
  --ch-primary-soft: #F1E9FF;
  --ch-success: #159B76;
  --ch-error: #D94B58;
  --ch-radius-sm: 8px;
  --ch-radius-control: 10px;
  --ch-radius-card: 14px;
  --ch-radius-panel: 16px;
  --ch-control-height: 42px;
  --ch-control-pad-x: 12px;
  --ch-card-pad: 18px;
  --ch-shadow-card: 0 2px 10px rgba(24, 18, 36, .035);
  --ch-shadow-focus: 0 0 0 3px rgba(138, 5, 255, .12);
  --ch-space-1: 4px;
  --ch-space-2: 8px;
  --ch-space-3: 12px;
  --ch-space-4: 16px;
  --ch-space-5: 20px;
  --ch-space-6: 24px;
}
html, body, [class*="css"] {
  font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}
.stApp, [data-testid="stAppViewContainer"] {
  background: var(--ch-bg);
  color: var(--ch-text);
}
.block-container {
  max-width: 1440px;
  padding-top: 2rem;
  padding-bottom: 3rem;
}
h1, h2, h3, h4 {
  color: var(--ch-text);
  letter-spacing: -.03em;
}
h1 { font-weight: 750; line-height: 1.12; }
h2, h3 { font-weight: 680; line-height: 1.22; }
p, li { line-height: 1.62; }
[data-testid="stCaptionContainer"], .section-sub, .small-note {
  color: var(--ch-muted);
}

/* One control geometry for text, number, select, date and search inputs. */
[data-testid="stTextInput"] [data-baseweb="input"],
[data-testid="stTextArea"] [data-baseweb="textarea"],
[data-testid="stDateInput"] [data-baseweb="input"],
[data-testid="stNumberInput"] [data-baseweb="input"],
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div {
  min-height: var(--ch-control-height);
  box-sizing: border-box;
  background: var(--ch-input);
  border: 1px solid var(--ch-border-strong);
  border-radius: var(--ch-radius-control);
  box-shadow: none;
  transition: border-color .16s ease, box-shadow .16s ease, background .16s ease;
}
[data-testid="stTextInput"] [data-baseweb="input"]:hover,
[data-testid="stTextArea"] [data-baseweb="textarea"]:hover,
[data-testid="stDateInput"] [data-baseweb="input"]:hover,
[data-testid="stNumberInput"] [data-baseweb="input"]:hover,
[data-testid="stSelectbox"] [data-baseweb="select"] > div:hover,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div:hover {
  border-color: #BBA8D2;
}
[data-testid="stTextInput"] [data-baseweb="input"]:focus-within,
[data-testid="stTextArea"] [data-baseweb="textarea"]:focus-within,
[data-testid="stDateInput"] [data-baseweb="input"]:focus-within,
[data-testid="stNumberInput"] [data-baseweb="input"]:focus-within,
[data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div:focus-within {
  border-color: var(--ch-primary);
  box-shadow: var(--ch-shadow-focus);
  background: var(--ch-surface);
}
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input,
[data-testid="stTextArea"] textarea {
  min-height: 38px;
  color: var(--ch-text);
  background: transparent !important;
  border: 0 !important;
  box-shadow: none !important;
  font-size: .94rem;
  line-height: 1.4;
}
[data-testid="stNumberInput"] [data-baseweb="input"] {
  display: flex;
  align-items: center;
  overflow: hidden;
  padding: 0 3px 0 0;
}
[data-testid="stNumberInput"] input {
  min-width: 0;
  flex: 1 1 auto;
  height: 40px;
  padding: 0 10px 0 12px;
  text-align: left;
  font-variant-numeric: tabular-nums;
}
[data-testid="stNumberInput"] button {
  flex: 0 0 32px;
  width: 32px;
  height: 30px;
  min-height: 30px;
  margin: 0 2px;
  padding: 0;
  border: 0 !important;
  border-radius: 6px;
  background: transparent !important;
  color: var(--ch-muted) !important;
  box-shadow: none !important;
  transition: background .14s ease, color .14s ease;
}
[data-testid="stNumberInput"] button:hover {
  background: var(--ch-primary-soft) !important;
  color: var(--ch-primary-hover) !important;
}
[data-testid="stNumberInput"] button:focus-visible {
  outline: 2px solid var(--ch-primary);
  outline-offset: -2px;
}
[data-testid="stNumberInput"] button:disabled {
  opacity: .38;
  cursor: not-allowed;
}
[data-baseweb="popover"] [role="listbox"],
[data-baseweb="menu"],
[data-testid="stSelectbox"] [data-baseweb="popover"] {
  border: 1px solid var(--ch-border);
  border-radius: var(--ch-radius-control);
  box-shadow: 0 12px 32px rgba(24, 18, 36, .12);
  overflow: hidden;
}
[data-baseweb="menu"] li:hover,
[data-baseweb="option"]:hover {
  background: var(--ch-primary-soft);
}

/* Explicit disabled and validation states, including native Streamlit forms. */
[data-testid="stTextInput"] input:disabled,
[data-testid="stNumberInput"] input:disabled,
[data-testid="stDateInput"] input:disabled,
[data-testid="stTextArea"] textarea:disabled,
[data-testid="stSelectbox"] [aria-disabled="true"],
[data-testid="stMultiSelect"] [aria-disabled="true"] {
  background: #F0EEF3 !important;
  color: #92909A !important;
  border-color: #E3E0E7 !important;
  cursor: not-allowed;
}
[data-testid="stTextInput"] input[aria-invalid="true"],
[data-testid="stNumberInput"] input[aria-invalid="true"],
[data-testid="stTextArea"] textarea[aria-invalid="true"],
[data-testid="stSelectbox"] [aria-invalid="true"] {
  border-color: var(--ch-error) !important;
  box-shadow: 0 0 0 3px rgba(217,75,88,.10) !important;
}
[data-testid="stForm"] {
  border: 1px solid var(--ch-border);
  border-radius: var(--ch-radius-panel);
  padding: 16px;
  background: var(--ch-surface);
}
[role="dialog"], [data-testid="stDialog"] > div {
  border: 1px solid var(--ch-border);
  border-radius: var(--ch-radius-panel);
  box-shadow: 0 18px 48px rgba(24,18,36,.18);
  overflow: hidden;
}
[data-testid="stTooltipContent"] {
  border: 1px solid var(--ch-border);
  border-radius: 8px;
  box-shadow: 0 8px 24px rgba(24,18,36,.14);
  font-size: .82rem;
}
/* Buttons share height, radius, type scale and focus treatment. */
.stButton > button,
[data-testid="stFormSubmitButton"] > button,
[data-testid="stDownloadButton"] > button,
[data-testid="stLinkButton"] > a {
  min-height: var(--ch-control-height);
  padding: 0 16px;
  border-radius: var(--ch-radius-control);
  font-size: .91rem;
  font-weight: 650;
  letter-spacing: -.01em;
  border: 1px solid var(--ch-border-strong);
  box-shadow: none;
  transition: background .16s ease, border-color .16s ease, color .16s ease, box-shadow .16s ease, transform .16s ease;
}
.stButton > button:focus-visible,
[data-testid="stFormSubmitButton"] > button:focus-visible,
[data-testid="stDownloadButton"] > button:focus-visible {
  outline: 0;
  box-shadow: var(--ch-shadow-focus);
}
.stButton > button[kind="primary"],
[data-testid="stFormSubmitButton"] > button[kind="primary"] {
  background: var(--ch-primary);
  color: #FFFFFF;
  border-color: var(--ch-primary);
}
.stButton > button[kind="primary"]:hover,
[data-testid="stFormSubmitButton"] > button[kind="primary"]:hover {
  background: var(--ch-primary-hover);
  color: #FFFFFF;
  border-color: var(--ch-primary-hover);
  box-shadow: 0 4px 12px rgba(101, 0, 204, .16);
  transform: translateY(-1px);
}
.stButton > button:not([kind="primary"]),
[data-testid="stDownloadButton"] > button {
  background: var(--ch-surface);
  color: var(--ch-text);
}
.stButton > button:not([kind="primary"]):hover,
[data-testid="stDownloadButton"] > button:hover {
  border-color: #BDA8D5;
  background: var(--ch-surface-soft);
  color: var(--ch-primary-hover);
}

/* Cards, KPI blocks and content panels use a shared surface recipe. */
.panel, .metric-card, .prediction-panel, .prediction-result,
[data-testid="stMetric"], [data-testid="stExpander"],
[data-testid="stDataFrame"], [data-testid="stTable"],
div[data-testid="stPlotlyChart"] {
  border: 1px solid var(--ch-border);
  border-radius: var(--ch-radius-card);
  background: var(--ch-surface);
  box-shadow: var(--ch-shadow-card);
}
.panel, .prediction-panel, .prediction-result { padding: var(--ch-card-pad); }
.metric-card, [data-testid="stMetric"] { padding: 16px 18px; }
[data-testid="stMetricLabel"], .metric-label { color: var(--ch-muted); font-weight: 550; }
[data-testid="stMetricValue"], .metric-value {
  color: var(--ch-text);
  font-weight: 760;
  letter-spacing: -.035em;
  font-variant-numeric: tabular-nums;
}
[data-testid="stDataFrame"], [data-testid="stTable"] { overflow: hidden; }
div[data-testid="stPlotlyChart"] { padding: 6px; }
[data-testid="stExpander"] { overflow: hidden; box-shadow: none; }
[data-testid="stExpander"] summary { padding: 10px 14px; }
[data-testid="stAlert"] {
  border-radius: var(--ch-radius-control);
  border-width: 1px;
  padding: 12px 14px;
}
[data-testid="stTabs"] [role="tablist"] {
  gap: 4px;
  border-bottom: 1px solid var(--ch-border);
}
[data-testid="stTabs"] button[role="tab"] {
  min-height: 40px;
  padding: 8px 14px;
  border-radius: 8px 8px 0 0;
  font-size: .91rem;
  font-weight: 620;
}
[data-testid="stTabs"] button[aria-selected="true"] {
  color: var(--ch-primary-hover);
  border-bottom: 2px solid var(--ch-primary);
}
[data-testid="stSidebar"] {
  background: #FBFAFD;
  border-right: 1px solid var(--ch-border);
}
[data-testid="stSidebar"] > div:first-child { padding-top: 1.25rem; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2 {
  letter-spacing: -.045em;
  font-weight: 780;
}
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] { gap: 4px; }
[data-testid="stSidebar"] [data-testid="stRadio"] label {
  width: 100%;
  padding: 9px 11px;
  margin: 1px 0;
  border: 1px solid transparent;
  border-radius: 9px;
  transition: background .14s ease, border-color .14s ease;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
  background: var(--ch-primary-soft);
  border-color: #E0D0F5;
}
hr { border-color: var(--ch-border); }
@media (max-width: 900px) {
  .block-container { padding: 1.35rem 1rem 2.5rem; }
}
@media (max-width: 600px) {
  .block-container { padding: 1rem .75rem 2rem; }
  h1 { font-size: 1.8rem !important; }
  h2 { font-size: 1.35rem !important; }
  [data-testid="stMetric"] { padding: 13px; }
  .stButton > button, [data-testid="stFormSubmitButton"] > button,
  [data-testid="stDownloadButton"] > button { width: 100%; }
}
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


_source += r'''
if st.session_state.get("calihome_dark_mode", False):
    st.markdown("""
    <style>
    :root {
      --ch-bg:#111827;
      --ch-surface:#182234;
      --ch-surface-soft:#1C293D;
      --ch-input:#202C40;
      --ch-text:#F5F5F7;
      --ch-muted:#A5ADBB;
      --ch-border:#303C50;
      --ch-border-strong:#3A4960;
      --ch-primary:#A64DFF;
      --ch-primary-hover:#B76BFF;
      --ch-primary-soft:#352347;
      --ch-success:#35B98F;
      --ch-error:#F07883;
      --ch-shadow-card:0 4px 16px rgba(0,0,0,.12);
      --ch-shadow-focus:0 0 0 3px rgba(166,77,255,.20);
    }
    .stApp, [data-testid="stAppViewContainer"] {background:var(--ch-bg)!important;color:var(--ch-text)!important;}
    [data-testid="stHeader"] {background:rgba(17,24,39,.94)!important;}
    [data-testid="stSidebar"] {background:#121C2C!important;border-color:var(--ch-border)!important;}
    [data-testid="stSidebar"] * {color:var(--ch-text);}
    h1,h2,h3,h4,p,label,.stMarkdown,[data-testid="stCaptionContainer"] {color:var(--ch-text);}
    [data-testid="stCaptionContainer"],.section-sub,.small-note,.metric-label,.metric-note {color:var(--ch-muted)!important;}
    .panel,.metric-card,.prediction-panel,.prediction-result,[data-testid="stMetric"],
    [data-testid="stExpander"],[data-testid="stDataFrame"],[data-testid="stTable"],
    div[data-testid="stPlotlyChart"] {background:var(--ch-surface)!important;border-color:var(--ch-border)!important;color:var(--ch-text)!important;box-shadow:var(--ch-shadow-card)!important;}
    [data-testid="stMetricValue"],.metric-value {color:var(--ch-text)!important;}
    [data-testid="stTextInput"] [data-baseweb="input"],
    [data-testid="stTextArea"] [data-baseweb="textarea"],
    [data-testid="stDateInput"] [data-baseweb="input"],
    [data-testid="stNumberInput"] [data-baseweb="input"],
    [data-testid="stSelectbox"] [data-baseweb="select"] > div,
    [data-testid="stMultiSelect"] [data-baseweb="select"] > div {
      background:var(--ch-input)!important;border-color:var(--ch-border-strong)!important;color:var(--ch-text)!important;
    }
    [data-testid="stTextInput"] input,[data-testid="stNumberInput"] input,
    [data-testid="stDateInput"] input,[data-testid="stTextArea"] textarea {color:var(--ch-text)!important;background:transparent!important;}
    [data-testid="stNumberInput"] button {background:transparent!important;color:var(--ch-muted)!important;}
    [data-testid="stNumberInput"] button:hover {background:var(--ch-primary-soft)!important;color:var(--ch-primary)!important;}
    [data-baseweb="popover"] [role="listbox"],[data-baseweb="menu"] {background:var(--ch-surface)!important;border-color:var(--ch-border)!important;}
    [data-baseweb="option"],[data-baseweb="menu"] li {color:var(--ch-text)!important;}
    [data-baseweb="option"]:hover,[data-baseweb="menu"] li:hover {background:var(--ch-primary-soft)!important;}
    .stButton > button:not([kind="primary"]),[data-testid="stDownloadButton"] > button {
      background:var(--ch-surface-soft)!important;color:var(--ch-text)!important;border-color:var(--ch-border-strong)!important;
    }
    .stButton > button[kind="primary"],[data-testid="stFormSubmitButton"] > button {
      background:var(--ch-primary)!important;color:#FFFFFF!important;border-color:var(--ch-primary)!important;
    }
    .stButton > button[kind="primary"]:hover,[data-testid="stFormSubmitButton"] > button:hover {
      background:#8D35E8!important;color:#FFFFFF!important;
    }
    [data-testid="stTabs"] button[role="tab"] {color:var(--ch-muted)!important;}
    [data-testid="stTabs"] button[aria-selected="true"] {color:var(--ch-primary)!important;border-bottom-color:var(--ch-primary)!important;}
    [data-testid="stExpander"] summary {color:var(--ch-text)!important;}
    [data-testid="stAlert"] {background:#1B2940!important;color:var(--ch-text)!important;border-color:var(--ch-border)!important;}
    hr {border-color:var(--ch-border)!important;}
    </style>
    """, unsafe_allow_html=True)
'''

exec(compile(_source, "app.py", "exec"), globals())
