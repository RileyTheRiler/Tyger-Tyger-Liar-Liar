import os
import sys
import time
from playwright.sync_api import sync_playwright

def verify_palette_fix():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        # Connect to running dev server
        url = "http://localhost:5173"
        print(f"Loading: {url}")

        try:
            page.goto(url, timeout=10000)
        except Exception as e:
            print(f"Error loading page: {e}")
            sys.exit(1)

        # Wait for Title Screen (look for START_INVESTIGATION button text)
        print("Waiting for Title Screen...")
        # Initially, the button text is [START_INVESTIGATION] (raw text)
        # After fix, we expect aria-label="Start Investigation"

        # Locate the button that contains "START_INVESTIGATION"
        # We use a broad locator first
        btn_locator = page.locator("button.start-btn")

        try:
            btn_locator.wait_for(state="visible", timeout=5000)
        except:
            print("Start button not found.")
            sys.exit(1)

        # check for accessible name
        accessible_name = btn_locator.get_attribute("aria-label")
        print(f"Button aria-label: {accessible_name}")

        # Check for visible text being hidden
        # We expect a span with aria-hidden="true" inside the button
        hidden_span = btn_locator.locator("span[aria-hidden='true']")
        is_hidden = hidden_span.count() > 0

        print(f"Has aria-hidden span: {is_hidden}")

        if accessible_name == "Start Investigation" and is_hidden:
            print("SUCCESS: Button is accessible.")
            browser.close()
            sys.exit(0)
        else:
            print("FAILURE: Button lacks proper accessibility attributes.")
            browser.close()
            sys.exit(1)

if __name__ == "__main__":
    verify_palette_fix()
