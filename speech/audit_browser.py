"""Browser denial, cancellation and explicit confirmation using controlled fixtures."""

import argparse
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("wav", type=Path)
    p.add_argument("screenshot", type=Path)
    args = p.parse_args()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 390, "height": 844})
        page.add_init_script("""
          navigator.mediaDevices.getUserMedia = async () => {
            throw new DOMException("Permission denied by audit fixture", "NotAllowedError");
          };
        """)
        page.goto("http://127.0.0.1:5173")
        page.get_by_label("Execution mode").select_option("Local Whisper")
        page.get_by_role("button", name="Record audio").click()
        expect(page.get_by_role("status")).to_contain_text("Permission denied")
        pending = []

        def intercept(route):
            pending.append(route)

        page.route("**/transcribe", intercept)
        page.get_by_label("Open audio file").set_input_files(args.wav)
        expect(page.get_by_role("status")).to_contain_text("Processing")
        page.get_by_role("button", name="History").click()
        page.get_by_role("button", name="Assistant", exact=True).click()
        expect(page.get_by_role("status")).to_contain_text("Cancelled")
        if pending:
            pending[0].fulfill(status=200, json={"text": "unexpected stale transcript"})
        expect(page.get_by_label("Your message")).to_have_value("")
        textbox = page.get_by_label("Your message")
        textbox.fill("cab from Mumbai to Pune")
        textbox.press("Tab")
        page.get_by_role("button", name="Send message").press("Enter")
        expect(page.get_by_role("status")).to_contain_text("Awaiting approval")
        textbox.fill("approve")
        page.get_by_role("button", name="Send message").click()
        expect(page.get_by_role("status")).to_contain_text("use Confirm simulation")
        page.get_by_role("button", name="Confirm simulation").click()
        expect(page.get_by_text("No real cab was booked.", exact=False)).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.screenshot(path=args.screenshot, full_page=True)
        browser.close()
