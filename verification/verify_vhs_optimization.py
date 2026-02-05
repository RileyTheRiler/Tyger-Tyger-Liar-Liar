import os
import sys
import time
import subprocess
from playwright.sync_api import sync_playwright

def verify_vhs_optimization():
    print("Starting verification of VHSEffect optimization...")

    # Start the frontend dev server
    frontend_dir = os.path.join(os.getcwd(), "frontend")
    print("Starting frontend server...")

    # We use a specific port to avoid conflicts
    env = os.environ.copy()
    env["PORT"] = "5174" # Use a different port if needed, but Vite usually finds one.
    # Let's rely on Vite's output or just use the default 5173 if available.

    # Check if something is already running on 5173
    # If not, start it.

    process = subprocess.Popen(
        ["pnpm", "dev"],
        cwd=frontend_dir,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        preexec_fn=os.setsid # To kill the process group later
    )

    try:
        # Wait for server to start
        print("Waiting for server to be ready...")
        base_url = "http://localhost:5173"
        server_ready = False
        for _ in range(30):
            try:
                # We can't curl localhost:5173 easily because Vite might be in strict mode or index.html
                # Just check if we can connect
                import socket
                with socket.create_connection(("localhost", 5173), timeout=1):
                    server_ready = True
                    break
            except (ConnectionRefusedError, OSError):
                time.sleep(1)

        if not server_ready:
            print("Frontend server failed to start.")
            # Print stdout/stderr
            stdout, stderr = process.communicate(timeout=1)
            print("STDOUT:", stdout)
            print("STDERR:", stderr)
            sys.exit(1)

        print(f"Server ready at {base_url}")

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()

            # Mock API
            page.route("**/api/start", lambda route: route.fulfill(
                status=200,
                content_type="application/json",
                body='{"output": "SYSTEM ONLINE", "state": {"mental_load": 50, "fear_level": 10, "attention_level": 80, "psych_flags": {"disorientation": false, "instability": true}}}'
            ))

            print("Navigating to app...")
            page.goto(base_url)

            # Click start (TitleScreen)
            # Wait for title screen
            page.wait_for_selector(".title-screen")
            print("Title screen loaded. Clicking start...")

            # The start button might be "[INITIALIZE]" or similar.
            # Let's find a button in the menu.
            page.click("button:has-text('START_INVESTIGATION')")

            print("Waiting for boot sequence...")
            # Wait for boot sequence to finish (it takes ~4.5s)
            # We can check for the absence of boot-container or presence of layout
            page.wait_for_selector(".app-theme-wrapper", timeout=10000)

            print("Game loaded. Checking VHSEffect...")

            # Check VHSEffect container
            vhs = page.locator(".vhs-container")
            if not vhs.is_visible():
                print("FAILURE: VHSEffect container not visible.")
                sys.exit(1)

            # Get initial state of glitch overlay
            glitch = page.locator(".glitch-overlay")
            static_noise = page.locator(".static-noise")
            tape_counter = page.locator(".tape-counter")

            initial_transform = glitch.evaluate("el => el.style.transform")
            initial_opacity = static_noise.evaluate("el => el.style.opacity")
            initial_text = tape_counter.evaluate("el => el.textContent")

            print(f"Initial transform: {initial_transform}")
            print(f"Initial opacity: {initial_opacity}")
            print(f"Initial text: {initial_text}")

            # Wait a bit
            time.sleep(0.5)

            # Check for updates
            new_transform = glitch.evaluate("el => el.style.transform")
            new_opacity = static_noise.evaluate("el => el.style.opacity")
            new_text = tape_counter.evaluate("el => el.textContent")

            print(f"New transform: {new_transform}")
            print(f"New opacity: {new_opacity}")
            print(f"New text: {new_text}")

            updates = 0
            if initial_transform != new_transform: updates += 1
            if initial_opacity != new_opacity: updates += 1
            if initial_text != new_text: updates += 1

            if updates > 0:
                print(f"SUCCESS: Detected {updates} style/content updates. Animation loop is running.")
                # Take screenshot
                screenshot_path = os.path.join(os.getcwd(), "verification", "vhs_effect.png")
                page.screenshot(path=screenshot_path)
                print(f"Screenshot saved to {screenshot_path}")
            else:
                print("FAILURE: No updates detected. Animation loop might be broken.")
                sys.exit(1)

            browser.close()

    finally:
        print("Stopping server...")
        os.killpg(os.getpgid(process.pid), 15)

if __name__ == "__main__":
    verify_vhs_optimization()
