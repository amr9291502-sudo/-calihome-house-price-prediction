"""Streamlit entry point for the uploaded, self-contained CaliHome app."""
import base64
import gzip
from pathlib import Path

import streamlit as st

_payload = Path(__file__).with_name("app_source.py.gz.b64").read_text(encoding="utf-8").strip()
_source = gzip.decompress(base64.b64decode(_payload)).decode("utf-8")
exec(compile(_source, "app.py", "exec"), globals())

# Smooth active-state banner for the sidebar navigation radio items.
st.markdown(
    """
    <style>
    [data-testid="stSidebar"] [role="radiogroup"] > label {
        position: relative !important;
        display: flex !important;
        align-items: center !important;
        width: 100% !important;
        box-sizing: border-box !important;
        border: 1px solid transparent !important;
        border-radius: 11px !important;
        padding: 10px 12px !important;
        margin: 4px 0 !important;
        transition:
            background 260ms ease,
            border-color 260ms ease,
            box-shadow 260ms ease,
            transform 260ms ease !important;
    }

    [data-testid="stSidebar"] [role="radiogroup"] > label:hover {
        background: rgba(59, 130, 246, 0.10) !important;
        border-color: rgba(96, 165, 250, 0.16) !important;
    }

    [data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked),
    [data-testid="stSidebar"] [role="radiogroup"] > label:has([aria-checked="true"]) {
        background: linear-gradient(
            100deg,
            rgba(37, 99, 235, 0.42),
            rgba(37, 99, 235, 0.17)
        ) !important;
        border-color: rgba(96, 165, 250, 0.42) !important;
        box-shadow:
            inset 5px 0 0 #3B82F6,
            0 5px 16px rgba(15, 23, 42, 0.12) !important;
        transform: translateX(3px);
        animation: calihome-active-banner 280ms ease both;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) [role="radio"],
    [data-testid="stSidebar"] [role="radiogroup"] label:has([aria-checked="true"]) [role="radio"] {
        accent-color: #60A5FA !important;
    }

    @keyframes calihome-active-banner {
        from { background-position: 100% 0; opacity: 0.78; }
        to   { background-position: 0 0; opacity: 1; }
    }

    @media (prefers-reduced-motion: reduce) {
        [data-testid="stSidebar"] [role="radiogroup"] > label {
            transition: none !important;
            animation: none !important;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)
