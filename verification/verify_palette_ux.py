import sys
import time
from playwright.sync_api import sync_playwright

def verify_ux():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        url = "http://localhost:5173"
        print(f"Loading: {url}")

        try:
            page.goto(url)
            page.wait_for_selector(".title-screen", timeout=10000)

            # Allow animations to settle
            page.wait_for_timeout(3000)

            print("Verifying Start Button Accessibility...")
            start_btn = page.locator(".start-btn")

            # Check ARIA Label
            aria_label = start_btn.get_attribute("aria-label")
            print(f"Start Button aria-label: {aria_label}")

            if aria_label != "Start Investigation":
                print("FAILURE: Start button missing correct aria-label")
                return False

            # Check for hidden decorative text
            hidden_content = start_btn.locator("span[aria-hidden='true']")
            if hidden_content.count() == 0:
                print("FAILURE: Start button visible text not wrapped in aria-hidden span")
                return False

            print("Verifying Focus Styles (Keyboard Navigation)...")
            # Reload to ensure clean state
            page.reload()
            page.wait_for_selector(".start-btn", timeout=5000)
            page.wait_for_timeout(2000)

            # Use Tab to navigate to the start button
            max_tabs = 5
            found_focus = False
            for i in range(max_tabs):
                page.keyboard.press("Tab")
                page.wait_for_timeout(200) # Wait for focus transition

                is_focused = start_btn.evaluate("el => document.activeElement === el")
                if is_focused:
                    found_focus = True
                    print(f"Start button focused after {i+1} tabs")
                    break

            if not found_focus:
                print("FAILURE: Could not focus start button via keyboard")
                return False

            # Take screenshot of focus state
            page.screenshot(path="verification/focus_state.png")
            print("Screenshot saved to verification/focus_state.png")

            # Get computed styles
            box_shadow = start_btn.evaluate("el => getComputedStyle(el).boxShadow")

            print(f"Focus Box Shadow: {box_shadow}")

            if "rgb(0, 255, 136)" in box_shadow or "rgba(0, 255, 136" in box_shadow:
                print("SUCCESS: Focus box-shadow present.")
            else:
                 print("FAILURE: Start button does not show correct focus box-shadow")
                 return False

            print("SUCCESS: All UX checks passed.")
            return True

        except Exception as e:
            print(f"ERROR: {e}")
            return False
        finally:
            browser.close()

if __name__ == "__main__":
    success = verify_ux()
    if not success:
        sys.exit(1)
