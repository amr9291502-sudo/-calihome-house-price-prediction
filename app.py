"""Streamlit entry point for the uploaded, self-contained CaliHome app."""
import base64
import gzip
from pathlib import Path

_payload = Path(__file__).with_name("app_source.py.gz.b64").read_text(encoding="utf-8").strip()
_source = gzip.decompress(base64.b64decode(_payload)).decode("utf-8")
exec(compile(_source, "app.py", "exec"), globals())
