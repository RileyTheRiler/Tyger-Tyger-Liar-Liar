from playwright.sync_api import sync_playwright, expect
import time
import os
import sys

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={'width': 1280, 'height': 720})
        page = context.new_page()

        # Mock Board Data
        board_data = {
            "nodes": [
                {"id": "node1", "type": "theory", "label": "Theory 1", "health": 100, "status": "active"},
                {"id": "node2", "type": "evidence", "label": "Evidence 1"}
            ],
            "links": [
                {"source": "node1", "target": "node2", "has_friction": False}
            ]
        }

        # Mock the API calls so we don't need the backend
        # Note: We need to properly json stringify the board_data or just inline it carefully
        import json
        state_data = {
            "sanity": 80,
            "reality": 60,
            "location": "HQ",
            "time": "08:00",
            "day": "14",
            "choices": [],
            "archetype": "neutral",
            "board_data": board_data
        }

        response_body = json.dumps({"output": "SYSTEM ONLINE.", "state": state_data})

        page.route("**/api/start", lambda route: route.fulfill(
            status=200,
            content_type="application/json",
            body=response_body
        ))

        page.route("**/api/shutdown", lambda route: route.fulfill(
            status=200,
            content_type="application/json",
            body='{"output": "SYSTEM OFFLINE."}'
        ))

        try:
            # Assumes dev server is running on 5173
            print("Navigating to http://localhost:5173")
            page.goto("http://localhost:5173", timeout=10000)
        except Exception as e:
            print(f"Navigation failed: {e}")
            sys.exit(1)

        print("Page loaded")

        failures = []

        # Check Title Screen Buttons
        print("Checking Title Screen Buttons...")

        try:
            start_btn = page.locator(".start-btn")
            exit_btn = page.locator(".exit-btn")
            start_btn.wait_for(timeout=5000)

            # Checking if aria-label is present and correct
            aria_label_start = start_btn.get_attribute("aria-label")
            aria_label_exit = exit_btn.get_attribute("aria-label")

            print(f"Start Button aria-label: {aria_label_start}")
            print(f"Exit Button aria-label: {aria_label_exit}")

            if aria_label_start != "Start Investigation":
                failures.append(f"Start button missing correct aria-label. Found: {aria_label_start}")
            else:
                # Check for aria-hidden on inner content
                start_span = start_btn.locator("span")
                if start_span.count() == 0:
                    failures.append("Start button text not wrapped in span")
                else:
                    if start_span.get_attribute("aria-hidden") != "true":
                         failures.append("Start button span missing aria-hidden='true'")

            if aria_label_exit != "Exit System":
                failures.append(f"Exit button missing correct aria-label. Found: {aria_label_exit}")
            else:
                 # Check for aria-hidden on inner content
                exit_span = exit_btn.locator("span")
                if exit_span.count() == 0:
                    failures.append("Exit button text not wrapped in span")
                else:
                    if exit_span.get_attribute("aria-hidden") != "true":
                         failures.append("Exit button span missing aria-hidden='true'")
        except Exception as e:
            failures.append(f"Title screen verification error: {e}")


        # Now lets check App.jsx buttons (need to start game)
        print("Starting game to check internal buttons...")
        try:
            # Re-locate to be safe
            page.locator(".start-btn").click()

            # Wait for Internal buttons
            # <button className="ctrl-btn" onClick={() => setShowBoard(true)}>[VIEW_MINDMAP]</button>
            # <button className="ctrl-btn" onClick={handleShutdown}>[EXIT_SYSTEM]</button>

            # Wait for something unique to the App component to load
            page.locator(".system-status").wait_for(timeout=5000)

            buttons = page.locator(".ctrl-btn").all()
            print(f"Found {len(buttons)} control buttons")

            mindmap_checked = False
            exit_checked = False

            for btn in buttons:
                txt = btn.inner_text()
                lbl = btn.get_attribute("aria-label")
                print(f"Internal Button text='{txt}', aria-label='{lbl}'")

                if "VIEW_MINDMAP" in txt:
                    mindmap_checked = True
                    if lbl != "View Mindmap":
                        failures.append(f"View Mindmap button missing correct aria-label. Found: {lbl}")
                    # Check span wrapper if we fixed it
                    span = btn.locator("span")
                    if span.count() > 0:
                         if span.get_attribute("aria-hidden") != "true":
                              failures.append("View Mindmap button span missing aria-hidden='true'")
                    else:
                        pass # Not fixed yet

                if "EXIT_SYSTEM" in txt:
                    exit_checked = True
                    if lbl != "Exit System":
                        failures.append(f"Internal Exit System button missing correct aria-label. Found: {lbl}")
                    # Check span wrapper if we fixed it
                    span = btn.locator("span")
                    if span.count() > 0:
                         if span.get_attribute("aria-hidden") != "true":
                              failures.append("Internal Exit button span missing aria-hidden='true'")
                    else:
                        pass # Not fixed yet

            if not mindmap_checked:
                failures.append("Could not find Mindmap button")
            if not exit_checked:
                failures.append("Could not find Exit System button")

            # Check Mindmap Close button
            if mindmap_checked:
                # Open Mindmap
                print("Opening Mindmap...")

                # We need to click the specific button.
                # Since we might have multiple .ctrl-btn, we filter.
                mindmap_btn = page.locator(".ctrl-btn").filter(has_text="VIEW_MINDMAP")
                mindmap_btn.click()

                # Wait for Mindmap container (requires board data)
                try:
                    page.locator(".mindmap-container").wait_for(timeout=5000)

                    # Check Close button
                    close_btn = page.locator(".close-btn") # className="close-btn"
                    close_lbl = close_btn.get_attribute("aria-label")
                    print(f"Mindmap Close Button aria-label: {close_lbl}")

                    if close_lbl != "Close Mindmap":
                        failures.append(f"Mindmap Close button missing correct aria-label. Found: {close_lbl}")

                    # Check span wrapper
                    span = close_btn.locator("span")
                    if span.count() > 0:
                         if span.get_attribute("aria-hidden") != "true":
                              failures.append("Mindmap Close button span missing aria-hidden='true'")
                    else:
                        if close_lbl == "Close Mindmap": # If we fixed the label but missed the span
                            failures.append("Mindmap Close button text not wrapped in span")

                except Exception as e:
                    failures.append(f"Mindmap container did not appear: {e}")

        except Exception as e:
            failures.append(f"Internal app verification error: {e}")

        if failures:
            print("\nFAILURES FOUND:")
            for f in failures:
                print(f"- {f}")
            sys.exit(1)
        else:
            print("\nALL CHECKS PASSED")
            os.makedirs("verification", exist_ok=True)
            page.screenshot(path="verification/accessibility_verified.png")
            sys.exit(0)

if __name__ == "__main__":
    run()
