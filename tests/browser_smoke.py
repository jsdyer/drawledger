"""Exercise filters and result pages at a project subpath at desktop and phone sizes."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import threading

from playwright.sync_api import sync_playwright


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    root = Path(__file__).resolve().parents[1]
    slug = json.loads((root / "tool.json").read_text())["id"]
    screenshots = root / "browser-checks"
    screenshots.mkdir(exist_ok=True)
    with TemporaryDirectory() as temp:
        shutil.copytree(root / "dist", Path(temp) / slug)
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=temp))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{server.server_port}/{slug}/"
        try:
            with sync_playwright() as tool:
                browser = tool.chromium.launch()
                page = browser.new_page()
                errors = []
                page.on("pageerror", lambda exc: errors.append(str(exc)))
                for name, width in [("desktop", 1200), ("mobile", 390)]:
                    page.set_viewport_size(dict(width=width, height=850))
                    page.goto(url)
                    exercise(page, url)
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                    page.screenshot(path=screenshots / f"{name}.png")
                assert not errors, errors
                browser.close()
        finally:
            server.shutdown()
    print(f"Desktop and phone checks passed for {slug}")


def exercise(page, url):
    assert page.get_by_role("heading", name="Express Entry draw history").is_visible()
    assert page.locator("#bars a").count() > 1
    assert page.locator(".starters a").count() == 3
    page.get_by_label("Round number").fill("91a")
    assert page.locator("#history tbody tr:visible").count() == 1
    assert page.locator("#bars a").count() == 1
    assert "#91a" in page.inner_text("#bars")
    page.get_by_role("link", name="#91a", exact=True).click()
    assert page.url.endswith("/rounds/91a/")
    page.get_by_role("link", name="Open this selection in Draw Ledger").click()
    assert page.locator("#number").input_value() == "91a"
    page.get_by_role("button", name="Clear filters").click()
    page.get_by_label("Round type").select_option(label="Canadian Experience Class")
    assert "Canadian Experience Class" in page.locator("#history tbody tr:visible").first.inner_text()


if __name__ == "__main__":
    main()
