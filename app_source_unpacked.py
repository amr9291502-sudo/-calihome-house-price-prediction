
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
import plotly.express as px
import plotly.graph_objects as go

from sklearn.datasets import fetch_california_housing
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.svm import SVR
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.metrics import (
    mean_absolute_error, mean_squared_error, r2_score,
    accuracy_score, precision_score, recall_score, f1_score,
    silhouette_score
)

# ------------------------------------------------------------
# Page setup
# ------------------------------------------------------------
st.set_page_config(
    page_title="CaliHome | Housing Intelligence",
    page_icon="⌂",
    layout="wide",
    initial_sidebar_state="auto",
)

# ------------------------------------------------------------
# Premium, restrained visual system
# ------------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@400;500;600;700;800&display=swap');
:root {
  --ink:#EAF3FB; --muted:#B0C4D6; --paper:#07182D; --card:#FFFFFF;
  --blue:#2864DC; --cyan:#27B6C5; --line:#29445E; --navy:#10243D;
}
html, body, [class*="css"] {font-family:'DM Sans','Manrope',sans-serif;}
.stApp {
  background-color:#06152B;
  background-image:
    linear-gradient(180deg,rgba(3,12,28,.52) 0%,rgba(4,16,34,.66) 50%,rgba(4,15,30,.82) 100%),
    url("https://raw.githubusercontent.com/amr9291502-sudo/-calihome-house-price-prediction/main/assets/calihome-coastal-night.webp");
  background-size:cover,cover;
  background-position:center top,center top;
  background-repeat:no-repeat,no-repeat;
  background-attachment:fixed,fixed;
  color:var(--ink);
}
[data-testid="stAppViewContainer"], [data-testid="stMain"] {background:transparent !important;}
[data-testid="stHeader"] {background:rgba(3,12,28,.44); backdrop-filter:blur(12px);}
.block-container {
  padding-top:1.5rem; padding-bottom:3rem; max-width:1500px;
  background:rgba(5,19,37,.22);
  border:1px solid rgba(119,203,224,.10);
  border-radius:24px;
  box-shadow:0 20px 60px rgba(0,0,0,.16);
}
.section-title {
  display:flex; align-items:center; gap:11px;
  font-family:'Manrope',sans-serif; font-weight:800; font-size:22px;
  color:#EFF8FF; margin:22px 0 5px;
}
.section-title:before {
  content:""; width:5px; height:23px; flex:0 0 5px; border-radius:9px;
  background:linear-gradient(180deg,#3B82F6,#36D4D5);
  box-shadow:0 3px 14px rgba(39,182,197,.35);
}
.section-sub {color:#B9CEDF; font-size:13px; line-height:1.6; margin-bottom:16px;}


/* Premium page hero: retain the coastal glow without reducing text contrast. */
.hero {
  position:relative; isolation:isolate; overflow:hidden;
  background:linear-gradient(115deg,rgba(9,29,53,.94) 0%,rgba(14,64,94,.91) 58%,rgba(13,116,132,.88) 100%);
  border:1px solid rgba(130,219,230,.23);
  border-radius:24px; padding:34px 36px; color:#F5FAFF;
  box-shadow:0 20px 48px rgba(0,8,22,.26),inset 0 1px 0 rgba(220,248,255,.08);
  margin-bottom:22px;
  backdrop-filter:blur(10px);
}
.hero:before {
  content:""; position:absolute; z-index:-1; width:520px; height:520px;
  right:-120px; top:-290px; border-radius:50%; pointer-events:none;
  background:radial-gradient(circle,rgba(68,211,220,.23) 0%,rgba(68,211,220,.08) 38%,transparent 70%);
  animation:calihome-glow 11s ease-in-out infinite alternate;
}
.hero:after {
  content:""; position:absolute; z-index:-1; width:300px; height:300px;
  border:1px solid rgba(255,255,255,.15); border-radius:50%;
  right:-52px; top:-150px; pointer-events:none;
  box-shadow:0 0 0 24px rgba(255,255,255,.035),0 0 0 52px rgba(255,255,255,.025),
             0 0 0 82px rgba(255,255,255,.018);
}
.hero-kicker {
  position:relative; z-index:1; display:inline-flex; align-items:center;
  gap:8px; padding:7px 12px; border-radius:999px;
  border:1px solid rgba(158,220,228,.28); background:rgba(8,28,49,.34);
  font-size:10px; letter-spacing:2px; text-transform:uppercase;
  color:#A8E8EC; font-weight:800;
}
.hero-kicker:before {content:"✦"; color:#6DE0E4; font-size:12px;}
.hero h1 {
  position:relative; z-index:1; font-family:'Manrope',sans-serif;
  font-size:clamp(28px,3vw,41px); line-height:1.14; letter-spacing:-.7px;
  margin:14px 0 11px; color:#fff; max-width:950px;
}
.hero p {
  position:relative; z-index:1; color:#D7E9F5; font-size:14px;
  line-height:1.75; margin:0; max-width:780px;
}
@keyframes calihome-glow {
  from {transform:translate3d(-12px,8px,0) scale(.92); opacity:.72;}
  to {transform:translate3d(12px,-4px,0) scale(1.08); opacity:1;}
}
@media (max-width:640px) {
  .hero {padding:25px 21px; border-radius:18px;}
  .hero h1 {font-size:clamp(25px,7vw,33px);}
}
@media (prefers-reduced-motion:reduce) {
  .hero:before {animation:none !important;}
}

/* One shared glass surface language for every CaliHome information card. */
.metric-card,.panel,.model-spotlight,
[data-testid="stVerticalBlockBorderWrapper"] {
  position:relative;
  background:linear-gradient(145deg,rgba(12,43,70,.86) 0%,rgba(6,27,49,.88) 100%) !important;
  border:1px solid rgba(105,205,224,.25) !important;
  border-radius:18px !important;
  box-shadow:0 12px 32px rgba(0,8,22,.22),inset 0 1px 0 rgba(210,243,255,.045) !important;
  backdrop-filter:blur(14px);
  -webkit-backdrop-filter:blur(14px);
  color:#EAF4FC !important;
}
.metric-card {
  isolation:isolate; overflow:hidden;
  padding:19px 20px; min-height:120px;
  transition:transform .24s ease,box-shadow .24s ease,border-color .24s ease;
}
.metric-card:before {
  content:""; position:absolute; top:0; left:18px; right:18px; height:3px;
  border-radius:0 0 6px 6px;
  background:linear-gradient(90deg,#3B82F6,#27B6C5,#7BE5DF);
  opacity:.95;
}
.metric-card:after {
  content:""; position:absolute; z-index:-1; width:140px; height:140px;
  right:-72px; bottom:-90px; border-radius:50%;
  background:radial-gradient(circle,rgba(39,182,197,.20),transparent 70%);
}
.metric-label {
  position:relative; z-index:1; color:#AFC8DA; font-size:10px;
  font-weight:800; text-transform:uppercase; letter-spacing:1.1px; line-height:1.45;
}
.metric-value {
  position:relative; z-index:1; font-family:'Manrope',sans-serif;
  color:#F5FAFF; font-weight:800; font-size:27px; line-height:1.2; margin-top:9px;
}
.metric-note {position:relative; z-index:1; font-size:11px; color:#B3C9DA; margin-top:5px;}
.panel {
  padding:18px 20px; margin-bottom:14px;
  transition:transform .22s ease,box-shadow .22s ease,border-color .22s ease;
}
.model-spotlight {
  display:flex; align-items:center; justify-content:space-between; gap:18px;
  padding:16px 19px; margin:2px 0 24px;
  background:linear-gradient(105deg,rgba(8,45,69,.92) 0%,rgba(8,52,69,.88) 58%,rgba(9,69,79,.82) 100%) !important;
  border-color:rgba(75,211,212,.38) !important;
}
.spotlight-main {display:flex; align-items:center; gap:14px; min-width:0;}
.spotlight-icon {
  display:grid; place-items:center; flex:0 0 44px; width:44px; height:44px;
  border-radius:14px; color:#fff; font-size:19px;
  background:linear-gradient(140deg,#2864DC,#27B6C5);
  box-shadow:0 7px 20px rgba(40,160,220,.24);
}
.spotlight-kicker {font-size:9px; font-weight:800; letter-spacing:1.6px; color:#68D9DE; text-transform:uppercase;}
.spotlight-title {font-family:'Manrope',sans-serif; font-size:15px; font-weight:800; color:#F2FAFF; margin:3px 0;}
.spotlight-meta {font-size:11px; color:#B7D0E0;}
.spotlight-badge {
  white-space:nowrap; border-radius:999px; padding:7px 11px;
  background:rgba(43,190,183,.16); border:1px solid rgba(83,223,209,.28);
  color:#8FE6DE; font-size:9px; font-weight:800; letter-spacing:.8px;
}

/* Streamlit's native bordered blocks, data tables, alerts and chart areas. */
[data-testid="stDataFrame"],[data-testid="stTable"],
[data-testid="stPlotlyChart"],[data-testid="stAlert"],
[data-testid="stExpander"],[data-testid="stTabs"] {
  background:rgba(7,29,51,.72) !important;
  border:1px solid rgba(105,205,224,.20) !important;
  border-radius:16px !important;
  color:#EAF4FC !important;
}
[data-testid="stDataFrame"] {overflow:hidden;}
[data-testid="stDataFrame"] * {border-color:rgba(105,205,224,.16) !important;}
[data-testid="stPlotlyChart"] {padding:6px;}
[data-testid="stAlert"] {border-radius:14px !important;}
[data-testid="stExpander"] summary,[data-testid="stTabs"] button {color:#DCECF8 !important;}

/* Dark, translucent controls to avoid bright white rectangles between sections. */
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input,
[data-testid="stSelectbox"] > div > div,
[data-testid="stMultiSelect"] > div > div,
[data-testid="stTextArea"] textarea {
  background:rgba(8,34,58,.88) !important;
  border-color:rgba(105,205,224,.30) !important;
  color:#F0F8FF !important;
}
[data-testid="stTextInput"] input::placeholder,
[data-testid="stNumberInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder {color:#98B3C8 !important;}
[data-baseweb="popover"],[data-baseweb="menu"],[role="listbox"] {
  background:#0B2A47 !important;
  border:1px solid rgba(105,205,224,.25) !important;
}
[data-baseweb="menu"] *,[role="option"] {color:#EAF4FC !important;}
[data-testid="stRadio"] label,[data-testid="stCheckbox"] label {color:#D9E9F5 !important;}

/* Consistent light text for content placed inside glass panels. */
.panel h1,.panel h2,.panel h3,.panel h4,.panel strong,.panel b {color:#EFF8FF !important;}
.panel p,.panel li,.panel span {color:#B9CEDF;}
.small-note {color:#AFC5D7 !important;}
div[data-testid="stDataFrame"] {border-radius:14px !important;}
.stButton>button {
  background:linear-gradient(100deg,#2864DC,#27B6C5); color:white; border:1px solid rgba(130,226,238,.24);
  border-radius:10px; padding:10px 20px; font-weight:700; transition:all .2s ease;
}
.stButton>button:hover {transform:translateY(-1px); box-shadow:0 7px 22px rgba(40,160,220,.28); color:white;}
hr {border-color:rgba(105,205,224,.20);}
footer {visibility:hidden;}
@media (hover:hover) and (pointer:fine) {
  .metric-card:hover,.panel:hover,.model-spotlight:hover,
  [data-testid="stVerticalBlockBorderWrapper"]:hover {
    transform:translateY(-3px);
    border-color:rgba(105,224,232,.48) !important;
    box-shadow:0 18px 38px rgba(0,8,22,.32),0 0 0 1px rgba(69,207,219,.10) !important;
  }
}
@media (max-width:640px) {
  .hero {padding:25px 21px; border-radius:18px;}
  .hero h1 {font-size:clamp(25px,7vw,33px);}
  .model-spotlight {align-items:flex-start; flex-direction:column; gap:12px; padding:15px;}
  .spotlight-title {font-size:14px;}
  .spotlight-badge {white-space:normal;}
}
@media (prefers-reduced-motion:reduce) {
  .hero:before {animation:none !important;}
  .metric-card,.panel,.model-spotlight {transition:none !important;}
}
div[data-testid="stDataFrame"] {border:1px solid #E5EBF3; border-radius:12px; overflow:hidden;}
.stButton>button {background:linear-gradient(100deg,#2864DC,#27A9B9); color:white; border:0; border-radius:10px;
  padding:10px 20px; font-weight:700; transition:all .2s ease;}
.stButton>button:hover {transform:translateY(-1px); box-shadow:0 7px 18px rgba(40,100,220,.22); color:white;}
div[data-testid="stAlert"] {border-radius:12px;}
.small-note {font-size:11px; color:#8492A6;}
hr {border-color:#E5EBF3;}
footer {visibility:hidden;}
</style>
""", unsafe_allow_html=True)

FEATURES = [
    "MedInc", "HouseAge", "AveRooms", "AveBedrms",
    "Population", "AveOccup", "Latitude", "Longitude"
]
TARGET = "MedHouseVal"
OUTLIER_COLS = ["AveRooms", "AveBedrms", "AveOccup"]
PALETTE = ["#2864DC", "#27B6C5", "#F2A65A", "#8A79D6", "#E4778A"]

# ------------------------------------------------------------
# Data + model pipeline (cached so reruns do not retrain)
# ------------------------------------------------------------
@st.cache_data(show_spinner="Loading California housing data...")
def load_data():
    frame = fetch_california_housing(as_frame=True).frame.copy()
    return frame

@st.cache_resource(show_spinner="Training the models for the first time...")
def train_all_models():
    df = load_data()
    X = df.drop(columns=[TARGET])
    y = df[TARGET]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    X_train = X_train.copy()
    X_test = X_test.copy()

    # Match the notebook: learn IQR limits from training data only.
    limits = {}
    for col in OUTLIER_COLS:
        q1, q3 = X_train[col].quantile([0.25, 0.75])
        iqr = q3 - q1
        low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        limits[col] = (float(low), float(high))
        X_train[col] = X_train[col].clip(low, high)
        X_test[col] = X_test[col].clip(low, high)

    regressors = {
        "Linear Regression": LinearRegression(),
        "Decision Tree": DecisionTreeRegressor(random_state=42),
        "Random Forest": RandomForestRegressor(
            n_estimators=100, random_state=42, n_jobs=-1
        ),
        "SVR": make_pipeline(StandardScaler(), SVR(kernel="rbf")),
    }
    reg_predictions, reg_models, reg_rows = {}, {}, []
    for name, model in regressors.items():
        model.fit(X_train, y_train)
        pred = model.predict(X_test)
        reg_models[name] = model
        reg_predictions[name] = pred
        mse = mean_squared_error(y_test, pred)
        reg_rows.append({
            "Model": name,
            "MAE": mean_absolute_error(y_test, pred),
            "MSE": mse,
            "RMSE": np.sqrt(mse),
            "R² Score": r2_score(y_test, pred),
        })
    reg_results = pd.DataFrame(reg_rows).sort_values("R² Score", ascending=False)

    # Classification target: low / medium / high using train-set quantiles.
    q1, q2 = y_train.quantile(0.33), y_train.quantile(0.66)
    labels = ["Low", "Medium", "High"]
    y_train_class = pd.cut(y_train, [-np.inf, q1, q2, np.inf], labels=labels)
    y_test_class = pd.cut(y_test, [-np.inf, q1, q2, np.inf], labels=labels)

    classifiers = {
        "Logistic Regression": make_pipeline(
            StandardScaler(), LogisticRegression(max_iter=1000)
        ),
        "KNN": make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=5)),
        "Random Forest": RandomForestClassifier(
            n_estimators=100, random_state=42, n_jobs=-1
        ),
    }
    class_models, class_rows, class_predictions = {}, [], {}
    for name, model in classifiers.items():
        model.fit(X_train, y_train_class)
        pred = model.predict(X_test)
        class_models[name] = model
        class_predictions[name] = pred
        class_rows.append({
            "Model": name,
            "Accuracy": accuracy_score(y_test_class, pred),
            "Precision": precision_score(y_test_class, pred, average="weighted", zero_division=0),
            "Recall": recall_score(y_test_class, pred, average="weighted", zero_division=0),
            "F1-Score": f1_score(y_test_class, pred, average="weighted", zero_division=0),
        })
    class_results = pd.DataFrame(class_rows).sort_values("Accuracy", ascending=False)

    # Clustering: StandardScaler + KMeans(k=2), as in the notebook.
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    kmeans = KMeans(n_clusters=2, random_state=42, n_init=10)
    kmeans_labels = kmeans.fit_predict(X_train_scaled)
    cluster_df = X_train.copy()
    cluster_df[TARGET] = y_train.values
    cluster_df["Cluster"] = kmeans_labels
    kmeans_analysis = cluster_df.groupby("Cluster").agg(
        Number_of_Houses=(TARGET, "count"),
        Average_House_Price=(TARGET, "mean"),
        Median_House_Price=(TARGET, "median"),
        Min_House_Price=(TARGET, "min"),
        Max_House_Price=(TARGET, "max"),
    ).reset_index()

    # Agglomerative clustering uses a deterministic 3,000-row sample.
    rng = np.random.RandomState(42)
    sample_size = min(3000, len(X_train_scaled))
    sample_indices = rng.choice(len(X_train_scaled), size=sample_size, replace=False)
    sample_scaled = X_train_scaled[sample_indices]
    agg = AgglomerativeClustering(n_clusters=2, linkage="ward")
    agg_labels = agg.fit_predict(sample_scaled)
    kmeans_sample = KMeans(n_clusters=2, random_state=42, n_init=10)
    kmeans_sample_labels = kmeans_sample.fit_predict(sample_scaled)
    cluster_results = pd.DataFrame({
        "Model": ["KMeans", "Agglomerative"],
        "Silhouette Score": [
            silhouette_score(sample_scaled, kmeans_sample_labels),
            silhouette_score(sample_scaled, agg_labels),
        ],
    }).sort_values("Silhouette Score", ascending=False)

    agg_df = X_train.iloc[sample_indices].copy()
    agg_df[TARGET] = y_train.iloc[sample_indices].values
    agg_df["Cluster"] = agg_labels
    agg_analysis = agg_df.groupby("Cluster").agg(
        Number_of_Houses=(TARGET, "count"),
        Average_House_Price=(TARGET, "mean"),
        Median_House_Price=(TARGET, "median"),
        Min_House_Price=(TARGET, "min"),
        Max_House_Price=(TARGET, "max"),
    ).reset_index()

    importance = pd.DataFrame({
        "Feature": FEATURES,
        "Importance": reg_models["Random Forest"].feature_importances_,
    }).sort_values("Importance", ascending=False)

    return {
        "df": df, "X_train": X_train, "X_test": X_test,
        "y_train": y_train, "y_test": y_test,
        "limits": limits, "reg_models": reg_models,
        "reg_predictions": reg_predictions, "reg_results": reg_results,
        "class_models": class_models, "class_predictions": class_predictions,
        "class_results": class_results, "y_test_class": y_test_class,
        "q1": float(q1), "q2": float(q2), "labels": labels,
        "scaler": scaler, "kmeans": kmeans, "kmeans_analysis": kmeans_analysis,
        "cluster_results": cluster_results, "agg_analysis": agg_analysis,
        "importance": importance, "sample_scaled": sample_scaled,
        "kmeans_labels": kmeans_labels,
    }

def hero(kicker, title, subtitle):
    st.markdown(
        f'<div class="hero"><div class="hero-kicker">{kicker}</div>'
        f'<h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True
    )

def section(title, subtitle=None):
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<div class="section-sub">{subtitle}</div>', unsafe_allow_html=True)

def metric(label, value, note=""):
    st.markdown(
        f'<div class="metric-card"><div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>',
        unsafe_allow_html=True
    )

def money_from_target(value):
    # California Housing target is measured in units of $100,000.
    return f"${value * 100000:,.0f}"


# ------------------------------------------------------------
# ------------------------------------------------------------
def _collapse_sidebar_after_navigation():
    """Close the sidebar after the user selects a different workspace page."""
    st.session_state["_calihome_close_sidebar_after_navigation"] = True


# Sidebar navigation
# ------------------------------------------------------------
with st.sidebar:
    st.markdown("## ⌂ CaliHome")
    st.caption("HOUSING INTELLIGENCE PLATFORM")
    st.markdown("---")
    page = st.radio(
        "WORKSPACE",
        ["Overview", "Explore Data", "Market Map", "Price Prediction", "Regression Lab",
         "Market Segments", "Model Insights", "About the Project"],
        label_visibility="visible",
        key="calihome_page_navigation",
        on_change=_collapse_sidebar_after_navigation,
    )
    if st.session_state.pop("_calihome_close_sidebar_after_navigation", False):
        components.html(
            """
            <script>
            (function () {
                let attempts = 0;
                const timer = setInterval(function () {
                    attempts += 1;
                    try {
                        const doc = window.parent.document;
                        const closeButton =
                            doc.querySelector('[data-testid="stSidebarCollapseButton"]') ||
                            doc.querySelector('button[aria-label="Close sidebar"]') ||
                            doc.querySelector('button[title="Close sidebar"]');
                        if (closeButton) {
                            closeButton.click();
                            clearInterval(timer);
                            return;
                        }
                    } catch (error) {
                        // The parent app may still be rendering; retry briefly.
                    }
                    if (attempts >= 40) clearInterval(timer);
                }, 100);
            })();
            </script>
            """,
            height=1,
            width=1,
        )
    st.markdown("---")
    st.markdown("**PROJECT STATUS**")
    st.markdown("🟢 Data pipeline ready")
    st.markdown("🟢 7 predictive models")
    st.markdown("🟢 2 clustering approaches")
    st.markdown("---")
    st.caption("California Housing · ML Analytics")
    st.caption("Built with Streamlit & scikit-learn")

try:
    bundle = train_all_models()
except Exception as exc:
    st.error("The dataset could not be loaded or the models could not be prepared.")
    st.exception(exc)
    st.info("The first run may need an internet connection to download the California Housing dataset.")
    st.stop()

df = bundle["df"]
reg_results = bundle["reg_results"]
class_results = bundle["class_results"]

# ------------------------------------------------------------
# Pages
# ------------------------------------------------------------
if page == "Overview":
    hero("CALIFORNIA HOUSING · ANALYTICS", "A clearer view of the housing market.",
         "An interactive machine-learning workspace for exploring California housing data, estimating property values, and comparing predictive models.")
    st.markdown("")
    best_reg = reg_results.iloc[0]
    best_cls = class_results.iloc[0]
    c1, c2, c3, c4 = st.columns(4)
    with c1: metric("Properties in dataset", f"{len(df):,}", "Observations available")
    with c2: metric("Input variables", f"{len(FEATURES)}", "Property & location signals")
    with c3: metric("Top regression model", best_reg["Model"], f"R² {best_reg['R² Score']:.3f}")
    with c4: metric("Top classification model", best_cls["Model"], f"Accuracy {best_cls['Accuracy']:.1%}")
    st.markdown(
        f"""<div class="model-spotlight">
          <div class="spotlight-main">
            <div class="spotlight-icon">✦</div>
            <div>
              <div class="spotlight-kicker">MODEL SPOTLIGHT · CURRENT TEST RESULTS</div>
              <div class="spotlight-title">{best_reg["Model"]} leads regression · {best_cls["Model"]} leads classification</div>
              <div class="spotlight-meta">Regression R²: {best_reg["R² Score"]:.3f} &nbsp;·&nbsp; Classification accuracy: {best_cls["Accuracy"]:.1%}</div>
            </div>
          </div>
          <div class="spotlight-badge">EVALUATION HIGHLIGHT</div>
        </div>""",
        unsafe_allow_html=True,
    )
    section("Market snapshot", "A quick look at the distribution and geography of the dataset.")
    left, right = st.columns([1, 1.35])
    with left:
        fig = px.histogram(df, x=TARGET, nbins=45, title="House value distribution",
                           color_discrete_sequence=[PALETTE[0]])
        fig.update_layout(template="plotly_dark", height=340, xaxis_title="Median value (× $100,000)",
                          yaxis_title="Number of records", margin=dict(l=10,r=10,t=55,b=10))
        fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#EAF4FC"))
        st.plotly_chart(fig, use_container_width=True)
    with right:
        sample = df.sample(min(5000, len(df)), random_state=42)
        fig = px.scatter(sample, x="Longitude", y="Latitude", color=TARGET,
                         color_continuous_scale="Viridis", opacity=.65,
                         title="Where the observations are located",
                         hover_data=["MedInc", "HouseAge"])
        fig.update_layout(template="plotly_dark", height=340, margin=dict(l=10,r=10,t=55,b=10))
        fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#EAF4FC"))
        st.plotly_chart(fig, use_container_width=True)
    section("What this workspace contains")
    cards = st.columns(3)
    items = [
        ("01", "Explore the data", "Understand distributions, missing values, correlations, and geographic patterns."),
        ("02", "Estimate a home value", "Use the trained Random Forest regression model to produce an instant estimate."),
        ("03", "Compare machine learning", "Review regression, classification, clustering, and feature importance results."),
    ]
    for col, (num, title, desc) in zip(cards, items):
        with col:
            st.markdown(f'<div class="panel"><div class="hero-kicker" style="color:#27A9B9">{num}</div>'
                        f'<h3 style="margin:8px 0;color:#EFF8FF">{title}</h3>'
                        f'<p style="font-size:13px;color:#718096">{desc}</p></div>', unsafe_allow_html=True)

elif page == "Explore Data":
    hero("DATA EXPLORER", "Know the data before the model.",
         "Explore the California Housing dataset used throughout the project.")
    c1,c2,c3,c4 = st.columns(4)
    with c1: metric("Rows", f"{df.shape[0]:,}")
    with c2: metric("Columns", str(df.shape[1]))
    with c3: metric("Missing values", f"{int(df.isna().sum().sum()):,}")
    with c4: metric("Duplicate rows", f"{int(df.duplicated().sum()):,}")
    section("Dataset preview")
    st.dataframe(df.head(15), use_container_width=True, hide_index=True)
    section("Feature distributions")
    chosen = st.selectbox("Choose a variable", FEATURES + [TARGET], index=0)
    fig = px.histogram(df, x=chosen, nbins=50, marginal="box",
                       color_discrete_sequence=[PALETTE[1]])
    fig.update_layout(template="plotly_dark", height=390, margin=dict(l=10,r=10,t=25,b=10))
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#EAF4FC"))
    st.plotly_chart(fig, use_container_width=True)
    section("Correlation map")
    corr = df.corr(numeric_only=True)
    fig = px.imshow(corr, text_auto=".2f", color_continuous_scale="RdBu_r",
                    zmin=-1, zmax=1, aspect="auto")
    fig.update_layout(height=550, template="plotly_dark")
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#EAF4FC"))
    st.plotly_chart(fig, use_container_width=True)
    section("Geographic value map")
    sample = df.sample(min(6000, len(df)), random_state=42)
    fig = px.scatter(sample, x="Longitude", y="Latitude", color=TARGET,
                     color_continuous_scale="Turbo", opacity=.65,
                     hover_data=["MedInc", "HouseAge", "AveRooms"])
    fig.update_layout(template="plotly_dark", height=520)
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#EAF4FC"))
    st.plotly_chart(fig, use_container_width=True)

elif page == "Market Map":
    hero("CALIFORNIA HOUSING · GEOGRAPHY", "Explore California's housing landscape.",
         "Browse the locations of the dataset observations and see how median house values vary across the state.")

    section("Map filters", "Narrow the observations by median house value and choose how many locations to display.")
    filter_col, sample_col = st.columns([1.35, 1])
    price_min = float(df[TARGET].min())
    price_max = float(df[TARGET].max())

    with filter_col:
        price_range = st.slider(
            "Median house value range (× $100,000)",
            min_value=price_min,
            max_value=price_max,
            value=(price_min, price_max),
            step=0.1,
            help="The dataset target is measured in units of $100,000."
        )

    with sample_col:
        point_limit = st.slider(
            "Maximum locations on the map",
            min_value=1000,
            max_value=8000,
            value=4000,
            step=500,
        )

    map_data = df.loc[df[TARGET].between(price_range[0], price_range[1])].copy()
    if map_data.empty:
        st.info("No observations fall within this value range. Widen the slider to show locations.")
    else:
        visible_points = map_data.sample(
            n=min(point_limit, len(map_data)),
            random_state=42
        ) if len(map_data) > point_limit else map_data

        k1, k2, k3 = st.columns(3)
        with k1:
            metric("Matching observations", f"{len(map_data):,}", "Records inside the selected range")
        with k2:
            metric("Locations displayed", f"{len(visible_points):,}", "Sample shown on the map")
        with k3:
            metric("Average house value", money_from_target(float(map_data[TARGET].mean())),
                   "Average of matching records")

        fig = px.scatter_map(
            visible_points,
            lat="Latitude",
            lon="Longitude",
            color=TARGET,
            color_continuous_scale=["#EAF3FF", "#B3D3FA", "#5A9AE8", "#245FA6", "#153657"],
            opacity=0.72,
            zoom=3.4,
            center={"lat": 37.2, "lon": -119.7},
            map_style="open-street-map",
            hover_data={
                "Latitude": ":.3f",
                "Longitude": ":.3f",
                TARGET: ":.2f",
                "MedInc": ":.2f",
                "HouseAge": True,
                "AveRooms": ":.1f",
            },
            labels={
                TARGET: "Median value (× $100,000)",
                "Latitude": "Latitude",
                "Longitude": "Longitude",
                "MedInc": "Median income",
                "HouseAge": "House age",
                "AveRooms": "Average rooms",
            },
            title="California housing observations",
            height=620,
        )
        fig.update_layout(
            template="plotly_dark",
            margin=dict(l=8, r=8, t=54, b=8),
            coloraxis_colorbar=dict(title="Value<br>(× $100k)"),
        )
        fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#EAF4FC"))
        st.plotly_chart(fig, use_container_width=True, config={"scrollZoom": True})

        st.caption(
            "Each marker represents a California census block group in the original dataset. "
            "The map displays a reproducible sample when the filtered dataset contains more "
            "locations than the selected limit. Values are historical dataset targets, not live listings."
        )

elif page == "Price Prediction":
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
    st.caption("Note: the dataset target is expressed in units of $100,000. The displayed dollar amount converts that unit.")

elif page == "Regression Lab":
    hero("MODEL BENCHMARK", "Which model predicts better?",
         "Compare four regression algorithms using the same held-out test set and evaluation metrics.")
    display = reg_results.copy()
    best = display.iloc[0]
    c1,c2,c3 = st.columns(3)
    with c1: metric("Best R²", f"{best['R² Score']:.4f}", best["Model"])
    with c2: metric("Lowest MAE", f"{display['MAE'].min():.4f}", "Lower is better")
    with c3: metric("Lowest RMSE", f"{display['RMSE'].min():.4f}", "Lower is better")
    section("Performance comparison")
    st.dataframe(display.style.format({"MAE":"{:.4f}","MSE":"{:.4f}","RMSE":"{:.4f}","R² Score":"{:.4f}"}),
                 use_container_width=True, hide_index=True)
    metric_name = st.selectbox("Metric to visualize", ["R² Score", "MAE", "RMSE", "MSE"])
    ascending = metric_name != "R² Score"
    chart_df = display.sort_values(metric_name, ascending=ascending)
    fig = px.bar(chart_df, x="Model", y=metric_name, color="Model",
                 color_discrete_sequence=PALETTE, text_auto=".3f")
    fig.update_layout(template="plotly_dark", showlegend=False, height=390,
                      margin=dict(l=10,r=10,t=25,b=10))
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#EAF4FC"))
    st.plotly_chart(fig, use_container_width=True)
    selected = st.selectbox("Inspect predictions from", list(bundle["reg_models"].keys()))
    preds = bundle["reg_predictions"][selected]
    comparison = pd.DataFrame({"Actual": bundle["y_test"].values[:250],
                               "Predicted": preds[:250]})
    fig = px.scatter(comparison, x="Actual", y="Predicted",
                     title=f"{selected}: actual vs predicted (first 250 test records)",
                     opacity=.6, color_discrete_sequence=[PALETTE[0]])
    minv = min(comparison.min())
    maxv = max(comparison.max())
    fig.add_trace(go.Scatter(x=[minv,maxv], y=[minv,maxv], mode="lines",
                             name="Ideal prediction", line=dict(dash="dash", color="#E4778A")))
    fig.update_layout(template="plotly_dark", height=430)
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#EAF4FC"))
    st.plotly_chart(fig, use_container_width=True)
    st.caption("R² closer to 1 is better. MAE, MSE, and RMSE are error measures; lower values are better.")

elif page == "Market Segments":
    hero("UNSUPERVISED LEARNING", "Discover groups in the housing data.",
         "Compare KMeans and Agglomerative clustering, then inspect how the resulting groups differ in house values.")
    results = bundle["cluster_results"]
    c1,c2 = st.columns(2)
    with c1: metric("KMeans silhouette", f"{results.loc[results['Model']=='KMeans','Silhouette Score'].iloc[0]:.4f}", "Higher generally indicates clearer separation")
    with c2: metric("Agglomerative silhouette", f"{results.loc[results['Model']=='Agglomerative','Silhouette Score'].iloc[0]:.4f}", "Computed on a fixed 3,000-row sample")
    section("Clustering quality")
    fig = px.bar(results, x="Model", y="Silhouette Score", color="Model",
                 color_discrete_sequence=PALETTE, text_auto=".4f")
    fig.update_layout(template="plotly_dark", showlegend=False, height=350)
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#EAF4FC"))
    st.plotly_chart(fig, use_container_width=True)
    method = st.radio("Cluster summary", ["KMeans", "Agglomerative"], horizontal=True)
    summary = bundle["kmeans_analysis"] if method == "KMeans" else bundle["agg_analysis"]
    st.dataframe(summary.style.format({
        "Average_House_Price":"{:.3f}", "Median_House_Price":"{:.3f}",
        "Min_House_Price":"{:.3f}", "Max_House_Price":"{:.3f}"
    }), use_container_width=True, hide_index=True)
    fig = px.bar(summary, x="Cluster", y="Average_House_Price",
                 color="Cluster", color_discrete_sequence=PALETTE,
                 title=f"{method}: average target value by cluster", text_auto=".3f")
    fig.update_layout(template="plotly_dark", showlegend=False, height=370)
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#EAF4FC"))
    st.plotly_chart(fig, use_container_width=True)
    st.caption("The clustering models use standardized input features. Agglomerative clustering is evaluated on the same reproducible sample used in the project.")

elif page == "Model Insights":
    hero("MODEL EXPLAINABILITY", "See what drives the estimate.",
         "Review the Random Forest feature-importance ranking and the classification model benchmark.")
    importance = bundle["importance"]
    section("What matters most to the regression model?")
    fig = px.bar(importance.sort_values("Importance"), x="Importance", y="Feature",
                 orientation="h", color="Importance", color_continuous_scale="Blues",
                 text_auto=".3f")
    fig.update_layout(template="plotly_dark", height=420, coloraxis_showscale=False,
                      margin=dict(l=10,r=10,t=20,b=10))
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#EAF4FC"))
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Feature importance describes how much a feature contributes to splits in this Random Forest model. It does not prove causation.")
    section("Classification benchmark", "The target is divided into Low, Medium, and High groups using the training-set 33rd and 66th percentiles.")
    st.dataframe(class_results.style.format({
        "Accuracy":"{:.4f}", "Precision":"{:.4f}", "Recall":"{:.4f}", "F1-Score":"{:.4f}"
    }), use_container_width=True, hide_index=True)
    metric_pick = st.selectbox("Classification metric", ["Accuracy","Precision","Recall","F1-Score"])
    fig = px.bar(class_results.sort_values(metric_pick, ascending=False),
                 x="Model", y=metric_pick, color="Model",
                 color_discrete_sequence=PALETTE, text_auto=".3f")
    fig.update_layout(template="plotly_dark", showlegend=False, height=350)
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#EAF4FC"))
    st.plotly_chart(fig, use_container_width=True)

else:
    hero("PROJECT NOTES", "From notebook to an interactive product.",
         "A production-style Streamlit interface built around the workflow in the supplied California Housing notebook.")
    section("Project workflow")
    workflow = [
        ("01 · Data understanding", "Load the California Housing dataset, inspect its structure, summary statistics, duplicates, and missing values."),
        ("02 · Preprocessing", "Split the data, then cap selected outliers with IQR limits calculated only from the training set."),
        ("03 · Regression", "Train Linear Regression, Decision Tree, Random Forest, and an SVR pipeline with feature scaling."),
        ("04 · Classification", "Create Low / Medium / High target groups and compare Logistic Regression, KNN, and Random Forest."),
        ("05 · Clustering", "Standardize the features and compare KMeans with Agglomerative clustering."),
        ("06 · Model interpretation", "Rank Random Forest feature importance and expose the results through interactive charts."),
    ]
    for title, desc in workflow:
        st.markdown(f'<div class="panel"><b style="color:#69DCE2">{title}</b><p style="margin:6px 0 0;color:#B9CEDF;font-size:13px">{desc}</p></div>',
                    unsafe_allow_html=True)
    section("Important interpretation notes")
    st.info("The target column MedHouseVal is measured in units of $100,000. The prediction screen converts the model output into a dollar-formatted estimate.")
    st.warning("This is an educational machine-learning project. Its estimates are based on an older public dataset and should not be used as current real-estate valuations.")
    st.markdown("**Data source:** California Housing dataset distributed through scikit-learn.  \n**Core stack:** Python · pandas · NumPy · scikit-learn · Plotly · Streamlit.")
    st.download_button("Download regression results (CSV)", reg_results.to_csv(index=False).encode("utf-8"),
                       file_name="regression_results.csv", mime="text/csv")
    st.download_button("Download classification results (CSV)", class_results.to_csv(index=False).encode("utf-8"),
                       file_name="classification_results.csv", mime="text/csv")

st.markdown("<hr>", unsafe_allow_html=True)
st.markdown('<div class="small-note">CaliHome Analytics · Educational machine-learning project · California Housing dataset</div>',
            unsafe_allow_html=True)
