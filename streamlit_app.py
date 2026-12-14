"""Compatibility wrapper forwarding to app.py."""

from pathlib import Path

exec(Path(__file__).with_name("app.py").read_text(encoding="utf-8"))