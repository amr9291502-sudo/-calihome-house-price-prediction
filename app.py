"""Streamlit entry point for the CaliHome app and optional feature modules."""
import base64
import gzip
from pathlib import Path

_payload = Path(__file__).with_name("app_source.py.gz.b64").read_text(encoding="utf-8").strip()
_source = gzip.decompress(base64.b64decode(_payload)).decode("utf-8")

_old_nav = '["Overview", "Explore Data", "Price Prediction", "Regression Lab",\n         "Market Segments", "Model Insights", "About the Project"]'
_new_nav = '["Overview", "Explore Data", "Market Map", "Price Prediction", "Regression Lab",\n         "Market Segments", "Model Insights", "About the Project"]'
if _old_nav not in _source:
    raise RuntimeError("CaliHome navigation hook was not found; refusing to start with a partial feature update.")
_source = _source.replace(_old_nav, _new_nav, 1)

_old_page = 'elif page == "Price Prediction":'
_new_page = '''elif page == "Market Map":
    from market_map import render_market_map
    render_market_map(df, TARGET, money_from_target, hero, section, metric)

elif page == "Price Prediction":'''
if _old_page not in _source:
    raise RuntimeError("CaliHome page insertion point was not found; refusing to start with a partial feature update.")
_source = _source.replace(_old_page, _new_page, 1)

exec(compile(_source, "app.py", "exec"), globals())
