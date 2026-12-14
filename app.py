"""Streamlit entry point for CaliHome with optional feature modules and theme controls."""
import base64
import gzip
from pathlib import Path
import streamlit as st
import plotly.io as pio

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
_theme_css = r''' 
@import url('https://api.fontshare.com/v2/css?f[]=cabinet-grotesk@400,500,700,800&f[]=satoshi@400,500,700&display=swap');
:root {
  --ch-bg:#FFFFFF; --ch-surface:#FFFFFF; --ch-surface-soft:#F5F7F6;
  --ch-input:#F7F8F7; --ch-text:#171E19; --ch-muted:#59645F;
  --ch-border:#DDE4E1; --ch-border-strong:#B7C6C2;
  --ch-yellow:#FFE17C; --ch-charcoal:#171E19; --ch-sage:#B7C6C2;
  --ch-gray:#272727; --ch-purple:#8A05FF; --ch-purple-deep:#6500CC;
  --ch-purple-soft:#F3E9FF; --ch-success:#159B76; --ch-error:#D94B58;
  --ch-radius-sm:8px; --ch-radius-input:10px; --ch-radius-button:11px;
  --ch-radius-card:15px; --ch-radius-panel:19px;
  --ch-control-height:44px; --ch-space-1:4px; --ch-space-2:8px;
  --ch-space-3:16px; --ch-space-4:24px; --ch-space-5:32px;
  --ch-shadow-small:4px 4px 0 #171E19;
  --ch-shadow-medium:8px 8px 0 #171E19;
  --ch-shadow-soft:0 3px 12px rgba(23,30,25,.06);
  --ch-shadow-focus:0 0 0 3px rgba(138,5,255,.16);
  color-scheme:light;
}
:root:has(.calihome-theme-marker[data-theme="dark"]) {
  --ch-bg:#111827; --ch-surface:#182234; --ch-surface-soft:#1C293D;
  --ch-input:#202C40; --ch-text:#F5F5F7; --ch-muted:#A5ADBB;
  --ch-border:#303C50; --ch-border-strong:#40516A;
  --ch-purple:#A64DFF; --ch-purple-deep:#8B35D8; --ch-purple-soft:#352347;
  --ch-success:#35B98F; --ch-error:#F07883;
  --ch-shadow-small:4px 4px 0 rgba(0,0,0,.42);
  --ch-shadow-medium:8px 8px 0 rgba(0,0,0,.36);
  --ch-shadow-soft:0 5px 18px rgba(0,0,0,.16);
  --ch-shadow-focus:0 0 0 3px rgba(166,77,255,.22);
  color-scheme:dark;
}
html,body,[class*="css"] {font-family:"Satoshi",Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;}
h1,h2,h3,h4,h5,[data-testid="stMarkdownContainer"] h1,[data-testid="stMarkdownContainer"] h2 {
  font-family:"Cabinet Grotesk","Satoshi",sans-serif;color:var(--ch-text);
  letter-spacing:-.045em;font-weight:800;
}
.stApp,[data-testid="stAppViewContainer"] {background:var(--ch-bg);color:var(--ch-text);transition:background .18s ease,color .18s ease;}
[data-testid="stHeader"] {background:transparent;}
.block-container {max-width:1440px;padding:2rem 2rem 3.25rem;}
p,li,label,[data-testid="stCaptionContainer"] {font-family:"Satoshi",sans-serif;line-height:1.62;}
p,li {color:var(--ch-text);}
[data-testid="stCaptionContainer"],.section-sub,.small-note {color:var(--ch-muted)!important;}
h1 {font-size:clamp(2rem,4vw,3.25rem);line-height:1.02;}
h2 {font-size:clamp(1.5rem,2.5vw,2.15rem);line-height:1.08;}
h3 {font-size:1.35rem;line-height:1.18;}
/* Brand hero: yellow, charcoal and deliberate hard-edge geometry. */
.hero,.hero-card,.hero-section,.ch-hero {
  background:var(--ch-yellow)!important;color:var(--ch-charcoal)!important;
  border:2px solid var(--ch-charcoal)!important;border-radius:var(--ch-radius-panel)!important;
  padding:clamp(1.35rem,3vw,2.25rem)!important;
  box-shadow:var(--ch-shadow-medium)!important;margin:0 0 1.8rem!important;
}
.hero h1,.hero h2,.hero h3,.hero p,.hero-card h1,.hero-card h2,.hero-card p,
.hero-section h1,.hero-section h2,.hero-section p,.ch-hero h1,.ch-hero p {color:var(--ch-charcoal)!important;}
.ch-brand {display:flex;align-items:center;gap:11px;padding:5px 2px 16px;}
.ch-brand-mark {display:grid;place-items:center;width:42px;height:42px;background:var(--ch-yellow);
  color:#171E19;border:2px solid #171E19;border-radius:10px;font:800 16px "Cabinet Grotesk";box-shadow:3px 3px 0 #171E19;}
.ch-brand-copy {display:flex;flex-direction:column;line-height:1.05;}
.ch-brand-copy strong {font:800 22px "Cabinet Grotesk";letter-spacing:-.05em;color:var(--ch-text);}
.ch-brand-copy small {font:700 9px "Satoshi";letter-spacing:.12em;color:var(--ch-muted);margin-top:5px;}
/* Unified controls. Native Streamlit behavior is retained. */
[data-testid="stTextInput"] [data-baseweb="input"],
[data-testid="stTextArea"] [data-baseweb="textarea"],
[data-testid="stDateInput"] [data-baseweb="input"],
[data-testid="stNumberInput"] [data-baseweb="input"],
[data-testid="stSelectbox"] [data-baseweb="select"]>div,
[data-testid="stMultiSelect"] [data-baseweb="select"]>div {
  min-height:var(--ch-control-height);box-sizing:border-box;background:var(--ch-input);
  border:1px solid var(--ch-border-strong);border-radius:var(--ch-radius-input);
  box-shadow:none;transition:border-color .16s ease,box-shadow .16s ease,background .16s ease;
}
[data-testid="stTextInput"] [data-baseweb="input"]:hover,
[data-testid="stTextArea"] [data-baseweb="textarea"]:hover,
[data-testid="stDateInput"] [data-baseweb="input"]:hover,
[data-testid="stNumberInput"] [data-baseweb="input"]:hover,
[data-testid="stSelectbox"] [data-baseweb="select"]>div:hover,
[data-testid="stMultiSelect"] [data-baseweb="select"]>div:hover {border-color:var(--ch-purple);}
[data-testid="stTextInput"] [data-baseweb="input"]:focus-within,
[data-testid="stTextArea"] [data-baseweb="textarea"]:focus-within,
[data-testid="stDateInput"] [data-baseweb="input"]:focus-within,
[data-testid="stNumberInput"] [data-baseweb="input"]:focus-within,
[data-testid="stSelectbox"] [data-baseweb="select"]>div:focus-within,
[data-testid="stMultiSelect"] [data-baseweb="select"]>div:focus-within {
  border-color:var(--ch-purple);box-shadow:var(--ch-shadow-focus);background:var(--ch-surface);
}
[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input,[data-testid="stTextArea"] textarea {
  min-height:40px;color:var(--ch-text)!important;background:transparent!important;
  border:0!important;box-shadow:none!important;font:500 15px "Satoshi",sans-serif;
}
[data-testid="stNumberInput"] [data-baseweb="input"] {display:flex;align-items:center;overflow:hidden;padding:0 3px 0 0;}
[data-testid="stNumberInput"] input {min-width:0;flex:1 1 auto;height:42px;padding:0 10px 0 13px;text-align:left;font-variant-numeric:tabular-nums;}
[data-testid="stNumberInput"] button {
  flex:0 0 34px;width:34px;height:32px;min-height:32px;margin:0 2px;padding:0;
  border:0!important;border-radius:7px;background:transparent!important;color:var(--ch-muted)!important;
  box-shadow:none!important;transition:background .15s ease,color .15s ease,transform .15s ease;
}
[data-testid="stNumberInput"] button:hover {background:var(--ch-purple-soft)!important;color:var(--ch-purple)!important;transform:scale(1.04);}
[data-testid="stNumberInput"] button:focus-visible {outline:2px solid var(--ch-purple);outline-offset:-2px;}
[data-testid="stNumberInput"] button:disabled {opacity:.35;cursor:not-allowed;}
[data-baseweb="popover"] [role="listbox"],[data-baseweb="menu"] {
  background:var(--ch-surface)!important;border:1px solid var(--ch-border)!important;
  border-radius:var(--ch-radius-input)!important;box-shadow:0 14px 36px rgba(0,0,0,.16)!important;overflow:hidden;
}
[data-baseweb="option"],[data-baseweb="menu"] li {color:var(--ch-text)!important;}
[data-baseweb="option"]:hover,[data-baseweb="menu"] li:hover {background:var(--ch-purple-soft)!important;}
[data-testid="stTextInput"] input:disabled,[data-testid="stNumberInput"] input:disabled,
[data-testid="stDateInput"] input:disabled,[data-testid="stTextArea"] textarea:disabled {
  background:var(--ch-surface-soft)!important;color:var(--ch-muted)!important;cursor:not-allowed;
}
[data-testid="stTextInput"] input[aria-invalid="true"],[data-testid="stNumberInput"] input[aria-invalid="true"],
[data-testid="stTextArea"] textarea[aria-invalid="true"] {border-color:var(--ch-error)!important;box-shadow:0 0 0 3px rgba(217,75,88,.12)!important;}
/* Buttons: purple action gradient, neutral secondary, clear focus and disabled states. */
.stButton>button,[data-testid="stFormSubmitButton"]>button,[data-testid="stDownloadButton"]>button,
[data-testid="stLinkButton"]>a {
  min-height:44px;padding:0 20px;border-radius:var(--ch-radius-button);font:700 14px "Satoshi",sans-serif;
  border:1px solid var(--ch-border-strong);box-shadow:none;
  transition:background .17s ease,border-color .17s ease,color .17s ease,box-shadow .17s ease,transform .17s ease;
}
.stButton>button:focus-visible,[data-testid="stFormSubmitButton"]>button:focus-visible,
[data-testid="stDownloadButton"]>button:focus-visible {outline:0;box-shadow:var(--ch-shadow-focus);}
.stButton>button[kind="primary"],[data-testid="stFormSubmitButton"]>button[kind="primary"] {
  background:linear-gradient(110deg,#8A05FF,#6500CC)!important;color:#fff!important;border-color:#A855F7!important;
}
.stButton>button[kind="primary"]:hover,[data-testid="stFormSubmitButton"]>button[kind="primary"]:hover {
  transform:translateY(-2px);box-shadow:4px 4px 0 rgba(23,30,25,.28)!important;filter:brightness(1.06);
}
.stButton>button:not([kind="primary"]),[data-testid="stDownloadButton"]>button {
  background:var(--ch-surface)!important;color:var(--ch-text)!important;border-color:var(--ch-border-strong)!important;
}
.stButton>button:not([kind="primary"]):hover,[data-testid="stDownloadButton"]>button:hover {
  background:var(--ch-yellow)!important;color:var(--ch-charcoal)!important;border-color:var(--ch-charcoal)!important;
  transform:translateY(-1px);
}
.stButton>button:disabled,[data-testid="stFormSubmitButton"]>button:disabled {opacity:.42;cursor:not-allowed;transform:none;box-shadow:none;}
/* Selected surfaces use restrained NeoStrat hard shadows; not every container. */
.panel,.prediction-panel,.prediction-result,[data-testid="stForm"] {
  background:var(--ch-surface)!important;border:1.5px solid var(--ch-text)!important;
  border-radius:var(--ch-radius-panel)!important;box-shadow:var(--ch-shadow-small)!important;
  color:var(--ch-text);padding:20px;
}
.metric-card,[data-testid="stMetric"] {
  background:var(--ch-surface)!important;border:1.5px solid var(--ch-text)!important;
  border-radius:var(--ch-radius-card)!important;padding:16px 18px!important;
  box-shadow:var(--ch-shadow-small)!important;transition:transform .17s ease,box-shadow .17s ease;
}
.metric-card:hover,[data-testid="stMetric"]:hover {transform:translate(-1px,-1px);box-shadow:2px 2px 0 var(--ch-text)!important;}
[data-testid="stMetricLabel"],.metric-label {color:var(--ch-muted)!important;font:700 12px "Satoshi",sans-serif;letter-spacing:.04em;text-transform:uppercase;}
[data-testid="stMetricValue"],.metric-value {color:var(--ch-text)!important;font:800 clamp(1.55rem,3vw,2.25rem) "Cabinet Grotesk",sans-serif;letter-spacing:-.04em;font-variant-numeric:tabular-nums;}
[data-testid="stDataFrame"],[data-testid="stTable"],div[data-testid="stPlotlyChart"] {
  border:1px solid var(--ch-border)!important;border-radius:var(--ch-radius-card)!important;
  background:var(--ch-surface)!important;overflow:hidden;box-shadow:var(--ch-shadow-soft);
}
div[data-testid="stPlotlyChart"] {padding:5px;}
[data-testid="stExpander"] {border:1px solid var(--ch-border)!important;border-radius:var(--ch-radius-card)!important;overflow:hidden;}
[data-testid="stExpander"] summary {padding:12px 15px;color:var(--ch-text);}
[data-testid="stAlert"] {border-radius:var(--ch-radius-input);border-width:1px;padding:12px 14px;}
[data-testid="stTabs"] [role="tablist"] {gap:5px;border-bottom:1px solid var(--ch-border);}
[data-testid="stTabs"] button[role="tab"] {min-height:42px;padding:8px 15px;border-radius:8px 8px 0 0;font:600 14px "Satoshi",sans-serif;color:var(--ch-muted);}
[data-testid="stTabs"] button[aria-selected="true"] {color:var(--ch-purple)!important;border-bottom:3px solid var(--ch-purple)!important;}
/* Sidebar navigation and theme switch. */
[data-testid="stSidebar"] {background:var(--ch-surface-soft)!important;border-right:1px solid var(--ch-border);}
[data-testid="stSidebar"]>div:first-child {padding-top:1.15rem;}
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] {gap:5px;}
[data-testid="stSidebar"] [data-testid="stRadio"] label {
  width:100%;padding:10px 12px;margin:1px 0;border:1px solid transparent;border-radius:9px;
  background:transparent;transition:background .15s ease,border-color .15s ease,transform .15s ease;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {background:var(--ch-yellow);border-color:var(--ch-charcoal);transform:translateX(2px);}
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
  background:var(--ch-yellow);border:1.5px solid var(--ch-charcoal);color:var(--ch-charcoal);font-weight:800;
  box-shadow:3px 3px 0 var(--ch-charcoal);
}
[data-testid="stSidebar"] [data-testid="stToggle"] {padding:10px 12px;border:1px solid var(--ch-border);border-radius:10px;background:var(--ch-surface);}
[data-testid="stForm"] {padding:18px;}
[role="dialog"],[data-testid="stDialog"]>div {border:1px solid var(--ch-border);border-radius:var(--ch-radius-panel);box-shadow:0 18px 48px rgba(0,0,0,.2);overflow:hidden;}
[data-testid="stTooltipContent"] {border:1px solid var(--ch-border);border-radius:8px;box-shadow:0 8px 24px rgba(0,0,0,.16);font-size:13px;}
hr {border-color:var(--ch-border)!important;}
.stSpinner>div {border-top-color:var(--ch-purple)!important;}
[data-testid="stProgress"]>div>div {background:var(--ch-purple)!important;}
@media(max-width:1199px){
  .block-container{padding:1.6rem 1.4rem 2.5rem;}
  [data-testid="stHorizontalBlock"]{flex-wrap:wrap!important;gap:1rem!important;}
  [data-testid="stHorizontalBlock"]>[data-testid="column"]{flex:1 1 calc(50% - .5rem)!important;min-width:calc(50% - .5rem)!important;}
}
@media(max-width:767px){
  .block-container{padding:1rem .8rem 2rem;}
  h1{font-size:1.9rem!important;}h2{font-size:1.45rem!important;}
  .hero,.hero-card,.hero-section,.ch-hero{padding:1.2rem!important;box-shadow:4px 4px 0 var(--ch-charcoal)!important;}
  .panel,.prediction-panel,.prediction-result{padding:15px!important;}
  .metric-card,[data-testid="stMetric"]{padding:12px!important;}
  [data-testid="stHorizontalBlock"]{flex-direction:column!important;gap:.8rem!important;}
  [data-testid="stHorizontalBlock"]>[data-testid="column"]{flex:1 1 100%!important;width:100%!important;min-width:100%!important;}
  .stButton>button,[data-testid="stFormSubmitButton"]>button,[data-testid="stDownloadButton"]>button{width:100%;min-height:46px;}
  [data-testid="stPlotlyChart"]{max-width:100%;overflow:hidden;}
}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{transition:none!important;animation:none!important;scroll-behavior:auto!important;}}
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
if "calihome_dark_mode" not in st.session_state:
    st.session_state["calihome_dark_mode"] = False
st.sidebar.toggle(
    "Appearance · Dark mode",
    key="calihome_dark_mode",
    help="Switch the complete CaliHome interface between light and dark themes."
)
st.markdown(
    '<div class="calihome-theme-marker" data-theme="' +
    ("dark" if st.session_state.get("calihome_dark_mode", False) else "light") +
    '"></div>',
    unsafe_allow_html=True
)

with st.sidebar:
    st.markdown('<div class="ch-brand"><span class="ch-brand-mark">CH</span><span class="ch-brand-copy"><strong>CaliHome</strong><small>HOUSING INTELLIGENCE</small></span></div>', unsafe_allow_html=True)'''
if _sidebar_anchor not in _source:
    raise RuntimeError("CaliHome sidebar insertion point was not found.")
_source = _source.replace(_sidebar_anchor, _sidebar_replacement, 1)
_source = _source.replace('template="plotly_white"', 'template=("plotly_dark" if st.session_state.get("calihome_dark_mode", False) else "plotly_white")')
_source = _source.replace("template='plotly_white'", 'template=("plotly_dark" if st.session_state.get("calihome_dark_mode", False) else "plotly_white")')



pio.templates.default = "plotly_dark" if st.session_state.get("calihome_dark_mode", False) else "plotly_white"

exec(compile(_source, "app.py", "exec"), globals())
