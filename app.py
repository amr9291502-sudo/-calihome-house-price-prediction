"""Streamlit entry point for the uploaded, self-contained CaliHome app."""
import base64
import gzip
from pathlib import Path

import streamlit as st

# Inject the sidebar navigation styling BEFORE the app builds its widgets.
# This makes the CSS available even when the app later calls st.stop() or reruns.
st.markdown(
    """
    <style>
    /* Sidebar navigation items */
    [data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label,
    [data-testid="stSidebar"] [role="radiogroup"] > label {
        position: relative !important;
        display: flex !important;
        align-items: center !important;
        width: 100% !important;
        box-sizing: border-box !important;
        border: 1px solid transparent !important;
        border-radius: 10px !important;
        padding: 10px 12px !important;
        margin: 4px 0 !important;
        overflow: hidden !important;
        transition:
            background-color 220ms ease,
            border-color 220ms ease,
            box-shadow 220ms ease,
            transform 220ms ease !important;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:hover,
    [data-testid="stSidebar"] [role="radiogroup"] > label:hover {
        background: rgba(59, 130, 246, 0.12) !important;
        border-color: rgba(96, 165, 250, 0.24) !important;
    }

    /* Active blue banner follows the currently selected page */
    [data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:has(input:checked),
    [data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:has([aria-checked="true"]),
    [data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked),
    [data-testid="stSidebar"] [role="radiogroup"] > label:has([aria-checked="true"]) {
        background: linear-gradient(
            100deg,
            rgba(37, 99, 235, 0.48) 0%,
            rgba(37, 99, 235, 0.25) 100%
        ) !important;
        border-color: rgba(96, 165, 250, 0.52) !important;
        box-shadow:
            inset 5px 0 0 #3B82F6,
            0 4px 14px rgba(15, 23, 42, 0.16) !important;
        transform: translateX(3px) !important;
        animation: calihome-banner-arrive 300ms cubic-bezier(.2,.8,.2,1) both;
    }

    @keyframes calihome-banner-arrive {
        from {
            opacity: .55;
            transform: translateX(-8px);
            filter: brightness(.85);
        }
        to {
            opacity: 1;
            transform: translateX(3px);
            filter: brightness(1);
        }
    }

    @media (prefers-reduced-motion: reduce) {
        [data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label,
        [data-testid="stSidebar"] [role="radiogroup"] > label {
            transition: none !important;
            animation: none !important;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

_payload = Path(__file__).with_name("app_source.py.gz.b64").read_text(encoding="utf-8").strip()
_source = gzip.decompress(base64.b64decode(_payload)).decode("utf-8")
exec(compile(_source, "app.py", "exec"), globals())
