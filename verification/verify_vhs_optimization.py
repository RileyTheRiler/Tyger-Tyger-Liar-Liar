from playwright.sync_api import sync_playwright, expect
import time

def verify_vhs_optimization():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        # Route the /api/start to return a valid initial state
        def handle_start(route):
            route.fulfill(json={
                "output": "SYSTEM ONLINE",
                "state": {
                    "sanity": 50,
                    "reality": 50,
                    "mental_load": 80,
                    "attention_level": 50,
                    "psych_flags": {
                        "disorientation": False,
                        "instability": True
                    },
                    "location": "TEST LAB",
                    "time": "12:00",
                    "day": 1
                }
            })

        page.route("**/api/start", handle_start)

        try:
            print("Navigating to app...")
            page.goto("http://localhost:5173")

            # Wait for start button and click
            print("Waiting for start button...")
            start_button = page.get_by_text("[START_INVESTIGATION]")
            start_button.wait_for(timeout=10000)
            start_button.click()

            print("Waiting for VHSEffect...")
            vhs_container = page.locator(".vhs-container.active")
            vhs_container.wait_for()

            glitch_overlay = page.locator(".glitch-overlay")
            static_noise = page.locator(".static-noise")
            tracking_bar = page.locator(".tracking-bar")

            # Capture initial styles
            style_glitch_1 = glitch_overlay.get_attribute("style")

            # Wait a bit
            time.sleep(0.5)

            # Capture subsequent styles
            style_glitch_2 = glitch_overlay.get_attribute("style")

            if style_glitch_1 == style_glitch_2:
                print("FAILURE: Styles did not update.")
            else:
                print("SUCCESS: Styles updated.")

            # Take screenshot
            page.screenshot(path="verification/vhs_verification.png")
            print("Screenshot saved to verification/vhs_verification.png")

        except Exception as e:
            print(f"Verification failed: {e}")
        finally:
            browser.close()

if __name__ == "__main__":
    verify_vhs_optimization()
