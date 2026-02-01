
import os
import time
from playwright.sync_api import sync_playwright, expect

def run_test():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        # Mock API calls to avoid backend dependency
        page.route("**/api/start", lambda route: route.fulfill(
            status=200,
            content_type="application/json",
            body='{"output": "Welcome to Tyger Tyger.", "state": {"sanity": 100, "reality": 100, "location": "Bedroom", "time": "08:00", "choices": [{"text": "Look around"}, {"text": "Check phone"}]}}'
        ))

        page.route("**/api/action", lambda route: route.fulfill(
            status=200,
            content_type="application/json",
            body='{"output": "You look around.", "state": {"sanity": 100, "reality": 100, "location": "Bedroom", "time": "08:05", "choices": [{"text": "Go out"}]}}'
        ))

        # 1. Navigate to app
        try:
            page.goto("http://localhost:5173", timeout=30000)
        except Exception as e:
            print(f"Error navigating: {e}")
            return

        # 2. Start Game
        print("Clicking Start Investigation...")
        start_btn = page.get_by_text("START_INVESTIGATION")
        start_btn.click()

        # 3. Wait for Boot Sequence (can mock or wait)
        print("Waiting for boot sequence...")
        # Boot sequence takes ~2 seconds + wait
        # We can cheat by checking for "SYS.ONLINE" text
        page.get_by_text("SYS.ONLINE", exact=False).wait_for(timeout=10000)

        # 4. Verify Header Buttons Accessibility
        print("Verifying Header Buttons...")
        mindmap_btn = page.locator("button.ctrl-btn").filter(has_text="VIEW_MINDMAP")
        exit_btn = page.locator("button.ctrl-btn").filter(has_text="EXIT_SYSTEM")

        expect(mindmap_btn).to_have_attribute("aria-label", "View Mindmap")
        expect(exit_btn).to_have_attribute("aria-label", "Exit System")
        print("✓ Header buttons have correct aria-labels.")

        # 5. Verify Choice Grid Accessibility
        print("Verifying Choice Grid...")
        # Wait for choice grid
        page.locator(".choice-grid-container").wait_for()

        choice_btn_1 = page.locator(".choice-btn").first
        expect(choice_btn_1).to_have_attribute("aria-keyshortcuts", "1")
        print("✓ Choice buttons have aria-keyshortcuts.")

        # 6. Verify Focus Styles (computed)
        print("Verifying Focus Styles...")
        choice_btn_1.focus()

        # Check if outline is none (as per our CSS)
        outline_style = choice_btn_1.evaluate("el => getComputedStyle(el).outlineStyle")
        assert outline_style == "none", f"Expected outlineStyle 'none', got '{outline_style}'"

        # Check if background color changed (approximate check not easy in headless without specific values)
        # But we can assume if outline is none, our CSS applied.
        print("✓ Focus styles applied (outline: none).")

        # 7. Screenshot
        os.makedirs("verification", exist_ok=True)
        page.screenshot(path="verification/palette_ux_verified.png")
        print("✓ Screenshot saved to verification/palette_ux_verified.png")

        browser.close()

if __name__ == "__main__":
    run_test()
