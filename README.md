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
