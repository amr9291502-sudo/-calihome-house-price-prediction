"""About Project page for CaliHome."""

import streamlit as st

from calihome.cache import get_classification_suite, get_prepared_dataset, get_regression_suite
from calihome.data import format_usd
from calihome.ui import render_insight_box, render_kpi_grid, render_page_header, render_section_header

dataset = get_prepared_dataset()
reg_suite = get_regression_suite()
cls_suite = get_classification_suite()
t_low, t_high = dataset.class_thresholds

render_page_header(
    "About CaliHome",
    "Product architecture, machine learning workflow, model portfolio, and analytical limitations.",
    badge="Project Documentation",
)

render_kpi_grid(
    [
        {"label": "Dataset Size", "value": "20,640", "sub": "California census block groups", "icon": "building"},
        {"label": "ML Models", "value": "9", "sub": "4 regression, 3 classification, 2 clustering", "icon": "layers"},
        {"label": "Best Regression R²", "value": f"{reg_suite.best_r2:.4f}", "sub": reg_suite.best_model_name, "icon": "award"},
        {"label": "Best Classifier Acc", "value": f"{cls_suite.best_accuracy:.2%}", "sub": cls_suite.best_model_name, "icon": "trending_up"},
    ]
)

col1, col2 = st.columns(2)

with col1:
    with st.container(border=True):
        render_section_header("Project Overview", "From exploratory notebook to commercial PropTech platform.")
        st.markdown(
            """
            **CaliHome** transforms the California Housing Price Prediction machine learning pipeline into a
            responsive, production-grade analytics application. It unifies exploratory data auditing,
            supervised price valuation, price-tier classification, unsupervised market segmentation, and
            model interpretability inside one coherent interface.
            """
        )

    with st.container(border=True):
        render_section_header("Machine Learning Workflow", "Leakage-free preprocessing and reproducible evaluation.")
        st.markdown(
            f"""
            1. **Data Ingestion:** Loads the scikit-learn California Housing dataset (`20,640` rows, `8` features, `0` missing values).
            2. **Train/Test Split:** Stratified-free `80/20` split (`16,512` train / `4,128` test) with `random_state=42`.
            3. **Outlier Capping:** Training-fitted IQR winsorization (`Q1 - 1.5·IQR` to `Q3 + 1.5·IQR`) on `AveRooms`, `AveBedrms`, and `AveOccup`.
            4. **Classification Binning:** `Low` (`<= {format_usd(t_low)}`), `Medium` (`{format_usd(t_low)} – {format_usd(t_high)}`), and `High` (`> {format_usd(t_high)}`) derived from 33rd/66th training percentiles.
            5. **Caching & Artifacts:** Pre-trained `.joblib` artifacts paired with `@st.cache_resource` eliminate redundant retraining.
            """
        )

with col2:
    with st.container(border=True):
        render_section_header("Models & Algorithms", "Preserved model definitions across all three learning paradigms.")
        st.markdown(
            """
            - **Regression:** Linear Regression, Decision Tree Regressor (`random_state=42`), Random Forest Regressor (`100` trees), and RBF-kernel SVR (`StandardScaler` pipeline).
            - **Classification:** Logistic Regression (`StandardScaler`, `max_iter=1000`), K-Nearest Neighbors (`k=5`, `StandardScaler`), and Random Forest Classifier (`100` trees).
            - **Clustering:** KMeans (`n_init=10`, Elbow & Silhouette sweep `K=1..10`) and Agglomerative Clustering (`linkage='ward'` on a `3,000`-row sample).
            """
        )

    with st.container(border=True):
        render_section_header("Technology Stack", "Modern Python data science and UI engineering.")
        st.markdown(
            """
            - **Frontend & App Framework:** Streamlit (`st.navigation`, `st.Page`, responsive CSS Grid & media queries)
            - **Data & Numerics:** Pandas, NumPy
            - **Machine Learning:** Scikit-learn, Joblib
            - **Visualizations:** Plotly (MapLibre geographic scatter, interactive diagnostics)
            - **Verification:** Pytest + `st.testing.v1.AppTest` + multi-viewport headless browser checks
            """
        )

render_insight_box(
    "Important Analytical Limitations",
    "The underlying California Housing dataset is based on the 1990 U.S. Census, where median block-group "
    "home values are right-censored at $500,000 (5.00001 in $100k units). Feature importance reflects "
    "predictive contribution within this historical sample rather than causal real-estate appreciation.",
    tone="warning",
)