"""Generate reproducible model performance CSV and Markdown reports for CaliHome."""

from pathlib import Path

import joblib

from calihome.config import DEFAULT_K
from calihome.data import format_usd, prepare_dataset
from calihome.models import (
    compute_clustering_sweep,
    run_clustering_for_k,
    train_classification_suite,
    train_regression_suite,
)


def _df_to_md(df) -> str:
    """Format a DataFrame as a GitHub-flavored Markdown table without external deps."""
    cols = [str(c) for c in df.columns]
    header = "| " + " | ".join(cols) + " |"
    sep = "| " + " | ".join(["---"] * len(cols)) + " |"
    rows = []
    for _, row in df.iterrows():
        vals = [
            f"{v:.4f}" if isinstance(v, float) else str(v)
            for v in row.values
        ]
        rows.append("| " + " | ".join(vals) + " |")
    return "\n".join([header, sep, *rows])


def main() -> None:
    """Run the full ML pipeline and export performance reports to reports/."""
    out_dir = Path("reports")
    out_dir.mkdir(parents=True, exist_ok=True)
    artifacts_dir = Path("artifacts")
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    dataset = prepare_dataset()
    reg_suite = train_regression_suite(dataset)
    cls_suite = train_classification_suite(dataset)
    sweep = compute_clustering_sweep(dataset)
    cluster_res = run_clustering_for_k(dataset, sweep, k=DEFAULT_K)

    joblib.dump(reg_suite, artifacts_dir / "regression_suite.joblib", compress=3)
    joblib.dump(cls_suite, artifacts_dir / "classification_suite.joblib", compress=3)
    joblib.dump(sweep, artifacts_dir / "clustering_sweep.joblib", compress=3)
    joblib.dump(cluster_res, artifacts_dir / f"clustering_k{DEFAULT_K}.joblib", compress=3)

    reg_suite.results_df.to_csv(out_dir / "regression_results.csv", index=False)
    cls_suite.results_df.to_csv(out_dir / "classification_results.csv", index=False)
    cluster_res.comparison_df.to_csv(out_dir / "clustering_results.csv", index=False)
    reg_suite.feature_importance_df.to_csv(out_dir / "feature_importance.csv", index=False)

    best_reg = reg_suite.results_df.iloc[0]
    best_cls = cls_suite.results_df.iloc[0]
    t_low, t_high = dataset.class_thresholds

    summary_md = f"""# CaliHome — Model Performance Report

## Dataset & Preprocessing Summary
- **Dataset:** California Housing (`sklearn.datasets.fetch_california_housing`)
- **Total Records:** {len(dataset.raw_df):,} block groups (8 features + 1 target)
- **Train / Test Split:** {len(dataset.X_train):,} train / {len(dataset.X_test):,} test (`test_size=0.2`, `random_state=42`)
- **Outlier Treatment:** Training-fitted IQR capping on `AveRooms`, `AveBedrms`, and `AveOccup`
- **Price Tiers (Classification):**
  - Low: `<= {format_usd(t_low)}`
  - Medium: `{format_usd(t_low)} – {format_usd(t_high)}`
  - High: `> {format_usd(t_high)}`

## Regression Benchmark
Best Model: **{best_reg['Model']}** (R² = `{best_reg['R2 Score']:.4f}`, RMSE = `{best_reg['RMSE']:.4f}`, MAE = `{best_reg['MAE']:.4f}`, 5-Fold CV Mean R² = `{best_reg['CV Mean R2']:.4f}`)

{_df_to_md(reg_suite.results_df)}

## Classification Benchmark
Best Model: **{best_cls['Model']}** (Accuracy = `{best_cls['Accuracy']:.4f}`, Weighted F1 = `{best_cls['F1-Score']:.4f}`)

{_df_to_md(cls_suite.results_df)}

## Clustering Benchmark (K = {DEFAULT_K})
{_df_to_md(cluster_res.comparison_df)}

## Top Feature Importance (Random Forest Regressor)
{_df_to_md(reg_suite.feature_importance_df[['Rank', 'Feature', 'Label', 'Importance', 'Share (%)']])}
"""
    (out_dir / "model_performance_report.md").write_text(summary_md, encoding="utf-8")
    print("Generated all reports in", out_dir.resolve())


if __name__ == "__main__":
    main()