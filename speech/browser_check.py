"""Run against the local UI and service. Playwright is an optional QA dependency."""

import argparse
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright, expect

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("wav", type=Path)
    parser.add_argument("screens", type=Path)
    args = parser.parse_args()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            args=[
                "--use-fake-ui-for-media-stream",
                "--use-fake-device-for-media-stream",
                "--use-file-for-fake-audio-capture=" + str(args.wav.resolve()),
            ]
        )
        page = browser.new_page(permissions=["microphone"])
        outside = []
        page.on(
            "request",
            lambda req: outside.append(req.url)
            if urlparse(req.url).hostname not in ("127.0.0.1", None)
            else None,
        )
        page.goto("http://127.0.0.1:5173")
        page.get_by_label("Your message").fill("weather in Mumbai tomorrow")
        page.get_by_text("Send message", exact=True).click()
        expect(
            page.get_by_text("Weather fixture · Mumbai · tomorrow · 26 °C")
        ).to_be_visible()
        page.screenshot(path=args.screens / "assistant.png")
        assert not outside, outside
        page.get_by_label("Execution mode").select_option("Local Whisper")
        page.get_by_label("Open audio file").set_input_files(args.wav)
        expect(page.get_by_role("status")).to_contain_text(
            "Transcript ready", timeout=90000
        )
        print(page.get_by_role("status").inner_text(), flush=True)
        page.get_by_text("Record audio", exact=True).click()
        expect(page.get_by_role("status")).to_contain_text("Listening")
        page.wait_for_timeout(4500)
        page.get_by_text("Stop recording").click()
        expect(page.get_by_role("status")).to_contain_text(
            "Transcript ready", timeout=90000
        )
        print(page.get_by_role("status").inner_text(), flush=True)
        page.screenshot(path=args.screens / "transcript.png")
        page.get_by_text("Record audio", exact=True).click()
        expect(page.get_by_role("status")).to_contain_text("Listening")
        page.get_by_text("Cancel", exact=True).click()
        expect(page.get_by_role("status")).to_contain_text("Cancelled")
        page.route(
            "**/transcribe",
            lambda route: route.fulfill(
                status=503,
                content_type="application/json",
                body='{"error":"Provider unavailable"}',
                headers={"Access-Control-Allow-Origin": "http://127.0.0.1:5173"},
            ),
        )
        page.get_by_label("Open audio file").set_input_files(args.wav)
        expect(page.get_by_role("status")).to_contain_text("Error")
        page.get_by_label("Your message").fill("cab from Mumbai to Pune")
        page.get_by_text("Send message", exact=True).click()
        expect(page.get_by_role("status")).to_contain_text("Awaiting approval")
        page.get_by_label("Your message").fill("reject")
        page.get_by_text("Send message", exact=True).click()
        expect(page.get_by_text("Cancelled. No booking was made.")).to_be_visible()
        page.set_viewport_size({"width": 390, "height": 844})
        page.get_by_role("button", name="Evaluation").click()
        expect(page.get_by_role("heading", name="Speech evaluation")).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.screenshot(path=args.screens / "evaluation-mobile.png")
        assert not outside, outside
        browser.close()
