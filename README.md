# CaliHome — Housing Intelligence Platform

CaliHome is a Streamlit-based PropTech analytics workspace for exploring California housing data, comparing machine-learning models, understanding market segments, and estimating block-group median home values.

## Product experience

The interface uses an original premium SaaS design system inspired by modern developer platforms:
- Bright white canvas, soft lavender surfaces, and a restrained purple accent palette.
- Custom CaliHome brand treatment and sidebar navigation.
- Responsive KPI cards, clean analytical panels, and subtle hover/fade interactions.
- Consistent Plotly chart styling and mobile-friendly layouts.
- User-selectable **Light** and **Dark** appearance modes.

## Application pages

1. **Overview** — Dataset snapshot, average house value, model leader, price distribution, California map, regression benchmark, and model insights.
2. **Explore Data** — Interactive filters, dataset preview and export, schema/missing-value audit, descriptive statistics, distributions, correlation heatmap, and geographic analysis.
3. **Price Prediction** — Validated eight-feature input form, neighborhood presets, Random Forest estimate, uncertainty band, valuation drivers, and session prediction history.
4. **Regression Lab** — Linear Regression, Decision Tree, Random Forest, and SVR comparison using R², MAE, MSE, RMSE, cross-validation, actual-vs-predicted, and residual diagnostics.
5. **Classification Lab** — Low/Medium/High price-tier classification with Logistic Regression, KNN, and Random Forest, plus confusion matrices and reports.
6. **Market Segments** — KMeans and Agglomerative clustering, Elbow and Silhouette analysis, cluster profiles, and valuation summaries.
7. **Model Insights** — Random Forest feature importance and explanatory context.
8. **About Project** — Workflow, model portfolio, technology stack, and limitations.

## Machine-learning methodology

- California Housing dataset: 20,640 records and 8 input features.
- 80/20 train-test split with random_state=42.
- IQR capping bounds are fitted on the training set only and then applied to train/test and inference data.
- Regression models: Linear Regression, Decision Tree Regressor, Random Forest Regressor, and RBF-SVR with StandardScaler in a pipeline.
- Classification target: three price tiers based on training-set quantiles.
- Clustering: KMeans and Ward-linkage Agglomerative Clustering with standardized features.
- Prediction results are statistical estimates based on the historical dataset, not certified property appraisals.
- Scikit-learn is pinned to `1.10.0` for consistent model behavior. If pre-trained artifacts are not present, the application trains and caches the models on first use.

The redesign preserves the existing preprocessing, trained model workflow, prediction function, evaluation metrics, and clustering implementation.

## Project structure

```text
House/
├── .streamlit/config.toml
├── app.py
├── streamlit_app.py
├── app_pages/
├── calihome/
├── artifacts/
├── reports/
├── tests/
├── generate_reports.py
├── requirements.txt
└── README.md
```

## Setup on Windows

Open PowerShell in the project directory:

```powershell
cd D:\\califor_pred\\House\\House
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

If the virtual environment already exists, activate it and run the app:

```powershell
.\\.venv\\Scripts\\Activate.ps1
streamlit run app.py
```

## Tests

Run the automated test suite from the project root:

```powershell
python -m pytest -v
```

## Notes

- The first run may need internet access so scikit-learn can retrieve the California Housing dataset if it is not cached locally.
- Plotly's geographic map uses an online basemap style.
- Prediction history is stored in the current Streamlit session and can be exported as CSV.
- This GitHub repository is public. Do not commit API keys, credentials, private datasets, or other secrets.

## Deploy on Streamlit Community Cloud

1. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/).
2. Connect this public GitHub repository.
3. Select the default branch and set the app entry point to `app.py`.
4. Deploy. The first app start downloads the California Housing dataset and trains/caches the model suites when needed.
