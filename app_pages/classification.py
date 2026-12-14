"""Classification Lab page for CaliHome."""

import streamlit as st

from calihome.cache import get_classification_suite, get_prepared_dataset
from calihome.charts import (
    classification_metrics_chart,
    confusion_matrix_chart,
    price_tier_distribution_chart,
)
from calihome.config import PRICE_TIER_LABELS
from calihome.data import format_usd
from calihome.ui import (
    render_csv_download,
    render_insight_box,
    render_kpi_grid,
    render_page_header,
    render_section_header,
)

dataset = get_prepared_dataset()
cls_suite = get_classification_suite()
results_df = cls_suite.results_df
best_row = results_df.iloc[0]
t_low, t_high = dataset.class_thresholds

render_page_header(
    "Classification Lab",
    "Predict Low, Medium, and High California price tiers using Logistic Regression, KNN, and Random Forest.",
    badge=f"Leader: {cls_suite.best_model_name}",
)

render_kpi_grid(
    [
        {"label": "Best Classifier", "value": cls_suite.best_model_name, "sub": "Highest test accuracy", "icon": "award"},
        {"label": "Best Accuracy", "value": f"{best_row['Accuracy']:.2%}", "sub": f"Weighted F1: {best_row['F1-Score']:.4f}", "icon": "trending_up"},
        {"label": "Low / Medium Cutoff", "value": format_usd(t_low), "sub": "33rd training percentile", "icon": "layers"},
        {"label": "Medium / High Cutoff", "value": format_usd(t_high), "sub": "66th training percentile", "icon": "building"},
    ]
)

top_c1, top_c2 = st.columns([1.25, 1.0])

with top_c1:
    with st.container(border=True):
        st.plotly_chart(classification_metrics_chart(results_df), width="stretch")
        st.dataframe(
            results_df.style.format(
                {
                    "Accuracy": "{:.4f}",
                    "Precision": "{:.4f}",
                    "Recall": "{:.4f}",
                    "F1-Score": "{:.4f}",
                }
            ),
            hide_index=True,
            width="stretch",
        )
        render_csv_download(
            results_df,
            filename="calihome_classification_results.csv",
            label="Export Classification Metrics (CSV)",
            key="dl_cls_results",
        )

with top_c2:
    with st.container(border=True):
        split_choice = st.segmented_control(
            "Dataset Split",
            options=["Test Set (4,128)", "Training Set (16,512)"],
            default="Test Set (4,128)",
            key="cls_split_dist",
        )
        y_series = (
            dataset.y_test_class
            if split_choice != "Training Set (16,512)"
            else dataset.y_train_class
        )
        st.plotly_chart(
            price_tier_distribution_chart(
                y_series, f"Price-Tier Distribution — {split_choice}"
            ),
            width="stretch",
        )
        render_insight_box(
            "Balanced Segment Design",
            "Using 33rd and 66th percentiles of the training target creates balanced Low, Medium, and High "
            "tiers (~33% each), avoiding class-imbalance bias during evaluation.",
            tone="success",
        )

render_section_header(
    "Confusion Matrix & Per-Class Report",
    "Inspect precision, recall, and misclassification patterns across Low, Medium, and High price tiers.",
)

selected_cls = st.selectbox(
    "Select Classification Model",
    options=list(results_df["Model"]),
    index=0,
    key="cls_model_select",
)

cm_col, rep_col = st.columns(2)
with cm_col:
    with st.container(border=True):
        st.plotly_chart(
            confusion_matrix_chart(
                cls_suite.confusion_matrices[selected_cls],
                PRICE_TIER_LABELS,
                selected_cls,
            ),
            width="stretch",
        )

with rep_col:
    with st.container(border=True):
        st.markdown(f"**Classification Report — {selected_cls}**")
        report_df = cls_suite.reports[selected_cls]
        st.dataframe(
            report_df.style.format(
                {
                    "precision": "{:.4f}",
                    "recall": "{:.4f}",
                    "f1-score": "{:.4f}",
                    "support": "{:,.0f}",
                }
            ),
            hide_index=True,
            width="stretch",
        )
        render_csv_download(
            report_df,
            filename=f"calihome_{selected_cls.lower().replace(' ', '_')}_report.csv",
            label=f"Export {selected_cls} Report (CSV)",
            key="dl_cls_report",
        )