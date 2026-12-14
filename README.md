# CaliHome — Housing Intelligence Platform

CaliHome is a Streamlit application for exploring the California Housing dataset, comparing regression models, estimating house values, and inspecting market segments and feature importance.

## Included in this deployment

This repository is being populated from the uploaded `CaliHome_Streamlit_Project.zip`. That archive contains a **single-file Streamlit application** (`app.py`), `requirements.txt`, and this README. It does not contain the separate `app_pages/`, `calihome/`, `artifacts/`, or `tests/` folders mentioned in earlier repository documentation.

The app includes these views:
- Overview
- Explore Data
- Market Map — filter California block-group observations by median house value and income, compare value/income/age signals, explore point and density layers, inspect summary statistics, and export filtered observations.
- Price Prediction
- Regression Lab
- Market Segments
- Model Insights
- About Project

## Run locally

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

## Data and model workflow

- Loads the California Housing dataset with scikit-learn's `fetch_california_housing(as_frame=True)`.
- Uses an 80/20 train/test split with `random_state=42`.
- Fits IQR outlier bounds on training data only for `AveRooms`, `AveBedrms`, and `AveOccup`.
- Trains Linear Regression, Decision Tree, Random Forest, and scaled RBF-SVR regression models.
- Trains Logistic Regression, KNN, and Random Forest classifiers for Low/Medium/High price tiers.
- Compares KMeans and Agglomerative clustering and reports Random Forest feature importance.
- Caches the dataset and trained models within Streamlit.

The first run requires internet access to download the public California Housing dataset if it is not already cached. Model training can take a few minutes on the first launch. The Market Map uses the same historical dataset coordinates and OpenStreetMap basemap tiles; it is not a live listings map or a current property valuation service.

## Deploy on Streamlit Community Cloud

1. Sign in at [Streamlit Community Cloud](https://share.streamlit.io/).
2. Create an app from this public GitHub repository.
3. Choose the default branch and set the main file path to `app.py`.
4. Deploy and wait for the first data download and model training to finish.

## Limitations and privacy

This is an educational model trained on historical census-derived data, not a current property appraisal. Do not commit secrets, credentials, or private datasets to this public repository.

## NeoStrat interface

The current redesign uses a NeoStrat Brutalist + modern SaaS visual system:
- Light identity: warm yellow, charcoal, sage, white, and restrained purple actions.
- Dark identity: deep navy surfaces with high-contrast text and purple interaction accents.
- Cabinet Grotesk headings and Satoshi body typography (with local system fallbacks).
- Shared controls, integrated Streamlit number-input controls, responsive layouts, and reduced-motion support.
- A persistent sidebar appearance switch; Plotly charts and Market Map tiles follow the selected theme.
- Existing Random Forest prediction inputs, feature order, preprocessing limits, and model pipeline remain intact.

The application currently exposes the seven core sections plus the existing Market Map view.

## Validation

Run static checks:

```bash
python -m py_compile app.py market_map.py streamlit_app.py
```

Run the browser smoke test (requires internet on first launch to download the California Housing dataset):

```bash
pip install -r requirements.txt
pip install playwright
playwright install chromium
python tests/streamlit_smoke.py
```

The browser smoke test navigates all eight views, submits a real Random Forest prediction, checks the eight native number inputs and their +/- controls, switches themes, and checks mobile horizontal overflow. GitHub Actions runs these checks on pushes to the redesign branch.
