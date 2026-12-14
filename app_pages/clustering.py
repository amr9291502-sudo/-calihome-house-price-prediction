"""Market Segments (Clustering Analysis) page for CaliHome."""

import streamlit as st

from calihome.cache import get_clustering_result, get_clustering_sweep
from calihome.charts import (
    cluster_comparison_chart,
    cluster_price_chart,
    elbow_chart,
    silhouette_chart,
)
from calihome.config import DEFAULT_K
from calihome.data import format_usd
from calihome.ui import (
    render_csv_download,
    render_insight_box,
    render_page_header,
    render_section_header,
)

sweep = get_clustering_sweep()
best_k_sil = int(
    sweep.silhouette_df.loc[sweep.silhouette_df["Silhouette Score"].idxmax(), "K"]
)
best_sil_score = float(
    sweep.silhouette_df.loc[sweep.silhouette_df["K"] == best_k_sil, "Silhouette Score"].iloc[0]
)

render_page_header(
    "Market Segments",
    "Discover natural California housing sub-markets using KMeans and Agglomerative Clustering.",
    badge=f"Optimal K = {best_k_sil}",
)

diag_c1, diag_c2 = st.columns(2)
with diag_c1:
    with st.container(border=True):
        st.plotly_chart(elbow_chart(sweep.elbow_df), width="stretch")

with diag_c2:
    with st.container(border=True):
        st.plotly_chart(silhouette_chart(sweep.silhouette_df), width="stretch")

render_insight_box(
    f"Optimal Cluster Count: K = {best_k_sil}",
    f"Silhouette analysis peaks at K = {best_k_sil} (score = {best_sil_score:.4f}), "
    "matching the primary two-regime split in the original analysis. Adjust the slider below to inspect K = 2 to 6.",
    tone="accent",
)

selected_k = st.slider(
    "Select Number of Clusters (K)",
    min_value=2,
    max_value=6,
    value=DEFAULT_K,
    step=1,
    key="cluster_k_slider",
)

result = get_clustering_result(selected_k)

render_section_header(
    f"Cluster Valuation & Algorithm Comparison (K = {selected_k})",
    "KMeans runs on all 16,512 scaled training records; Agglomerative (Ward linkage) runs on a 3,000-record sample.",
)

cmp_c1, cmp_c2 = st.columns([1.0, 1.1])
with cmp_c1:
    with st.container(border=True):
        st.plotly_chart(cluster_comparison_chart(result.comparison_df), width="stretch")
        st.dataframe(
            result.comparison_df.style.format({"Silhouette Score": "{:.4f}"}),
            hide_index=True,
            width="stretch",
        )

with cmp_c2:
    with st.container(border=True):
        st.plotly_chart(
            cluster_price_chart(
                result.kmeans_price_df,
                f"KMeans — Average House Value per Cluster (K = {selected_k})",
            ),
            width="stretch",
        )

tab_km, tab_agg = st.tabs(
    [
        ":material/scatter_plot: KMeans Cluster Profiles",
        ":material/account_tree: Agglomerative Cluster Profiles",
    ]
)

with tab_km:
    with st.container(border=True):
        km_display = result.kmeans_price_df.copy()
        for col in ["Average_House_Price", "Median_House_Price", "Min_House_Price", "Max_House_Price"]:
            km_display[f"{col} (USD)"] = km_display[col].apply(format_usd)
        st.dataframe(
            km_display[
                [
                    "Cluster",
                    "Number_of_Houses",
                    "Average_House_Price (USD)",
                    "Median_House_Price (USD)",
                    "Min_House_Price (USD)",
                    "Max_House_Price (USD)",
                ]
            ],
            hide_index=True,
            width="stretch",
        )
        render_csv_download(
            result.kmeans_price_df,
            filename=f"calihome_kmeans_k{selected_k}_summary.csv",
            label="Export KMeans Cluster Summary (CSV)",
            key="dl_km_summary",
        )

    st.markdown("**Discovered Group Explanations**")
    for cid, explanation in result.cluster_summaries.items():
        render_insight_box(f"Cluster {cid}", explanation, tone="brand")

    with st.container(border=True):
        st.markdown("**Mean Feature Profile by KMeans Cluster**")
        st.dataframe(result.kmeans_profile_df.round(3), hide_index=True, width="stretch")

with tab_agg:
    agg_c1, agg_c2 = st.columns(2)
    with agg_c1:
        with st.container(border=True):
            st.plotly_chart(
                cluster_price_chart(
                    result.agg_price_df,
                    f"Agglomerative — Average House Value (3,000-row sample, K = {selected_k})",
                ),
                width="stretch",
            )
    with agg_c2:
        with st.container(border=True):
            agg_display = result.agg_price_df.copy()
            for col in ["Average_House_Price", "Median_House_Price", "Min_House_Price", "Max_House_Price"]:
                agg_display[f"{col} (USD)"] = agg_display[col].apply(format_usd)
            st.dataframe(
                agg_display[
                    [
                        "Cluster",
                        "Number_of_Houses",
                        "Average_House_Price (USD)",
                        "Median_House_Price (USD)",
                    ]
                ],
                hide_index=True,
                width="stretch",
            )
            render_csv_download(
                result.agg_price_df,
                filename=f"calihome_agglomerative_k{selected_k}_summary.csv",
                label="Export Agglomerative Summary (CSV)",
                key="dl_agg_summary",
            )