"""Browser smoke tests for the CaliHome Streamlit experience."""
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
LOG = ROOT / "streamlit-smoke.log"
URL = "http://127.0.0.1:8501"


def wait_for_server(page):
    deadline = time.time() + 150
    last_error = None
    while time.time() < deadline:
        try:
            response = page.request.get(URL + "/_stcore/health", timeout=3000)
            if response.ok:
                return
        except Exception as exc:  # server is still booting
            last_error = exc
        time.sleep(2)
    raise RuntimeError(f"Streamlit server did not become healthy: {last_error}")


def fail_if_app_error(page, page_name):
    body = page.locator("body").inner_text()
    bad_markers = ["StreamlitAPIException", "Traceback (most recent call last)", "ModuleNotFoundError"]
    found = [marker for marker in bad_markers if marker in body]
    if found:
        raise AssertionError(f"{page_name} rendered an application error: {found}")


def main():
    env = os.environ.copy()
    env["STREAMLIT_SERVER_HEADLESS"] = "true"
    env["STREAMLIT_BROWSER_GATHER_USAGE_STATS"] = "false"
    with LOG.open("w", encoding="utf-8") as log:
        server = subprocess.Popen(
            [sys.executable, "-m", "streamlit", "run", "app.py",
             "--server.port", "8501", "--server.address", "127.0.0.1"],
            cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT,
        )
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            page = browser.new_page(viewport={"width": 1440, "height": 1000})
            wait_for_server(page)
            page.goto(URL, wait_until="domcontentloaded", timeout=60000)
            page.locator('[data-testid="stAppViewContainer"]').wait_for(timeout=60000)
            page.get_by_text("CaliHome", exact=False).first.wait_for(timeout=60000)
            page.wait_for_timeout(2500)
            fail_if_app_error(page, "Overview")

            # Exercise every main route plus the existing Market Map module.
            routes = [
                "Overview", "Explore Data", "Market Map", "Price Prediction",
                "Regression Lab", "Market Segments", "Model Insights", "About the Project"
            ]
            sidebar = page.locator('[data-testid="stSidebar"]')
            for route in routes:
                label = sidebar.get_by_text(route, exact=True).first
                label.click(timeout=20000)
                page.wait_for_timeout(1300)
                fail_if_app_error(page, route)
                selected = sidebar.locator("label").filter(has_text=route).locator("input").first
                if selected.count() and not selected.is_checked():
                    raise AssertionError(f"Navigation did not select {route}")

            # Price prediction: eight native number inputs, integrated controls,
            # and a real Random Forest prediction using the existing model.
            sidebar.get_by_text("Price Prediction", exact=True).first.click()
            page.locator('[data-testid="stNumberInput"]').nth(7).wait_for(timeout=30000)
            number_inputs = page.locator('[data-testid="stNumberInput"]')
            assert number_inputs.count() == 8, f"Expected 8 prediction inputs, got {number_inputs.count()}"
            assert number_inputs.locator("button").count() >= 16, "Native +/- number controls are missing"
            page.get_by_role("button", name=re.compile("Generate property estimate", re.I)).click(timeout=20000)
            page.get_by_text("Estimated median house value", exact=False).wait_for(timeout=45000)
            fail_if_app_error(page, "Price Prediction")

            # Theme persistence and CSS variables.
            theme_label = sidebar.get_by_text("Appearance · Dark mode", exact=True)
            theme_label.click(timeout=15000)
            page.wait_for_timeout(700)
            dark_theme = page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--ch-bg').trim()")
            marker = page.locator(".calihome-theme-marker").get_attribute("data-theme")
            assert marker == "dark", f"Theme marker did not switch to dark: {marker}"
            assert dark_theme.lower() == "#111827", f"Dark palette not applied: {dark_theme}"
            theme_label.click(timeout=15000)
            page.wait_for_timeout(700)
            light_theme = page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--ch-bg').trim()")
            assert light_theme.lower() == "#ffffff", f"Light palette not restored: {light_theme}"

            # Mobile layout: no horizontal page overflow.
            page.set_viewport_size({"width": 390, "height": 844})
            page.wait_for_timeout(800)
            overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
            assert not overflow, "Mobile layout has horizontal overflow"

            browser.close()
        print("PASS: all eight routes, eight prediction inputs, native +/- controls,")
        print("      Random Forest estimate, light/dark switching, and mobile overflow.")
    finally:
        server.terminate()
        try:
            server.wait(timeout=10)
        except subprocess.TimeoutExpired:
            server.kill()
        if server.returncode not in (0, -15, 1):
            print(LOG.read_text(encoding="utf-8", errors="replace")[-8000:])
            raise RuntimeError(f"Streamlit process exited unexpectedly: {server.returncode}")


if __name__ == "__main__":
    main()
