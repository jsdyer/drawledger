"""Exercise filters and result pages at a project subpath at desktop and phone sizes."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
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
                browser = tool.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH") or None)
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
    page.wait_for_selector("#annual:not([hidden])")
    assert page.locator("#bars a").count() > 1
    assert page.locator(".starters a").count() == 3
    page.locator("#replay summary").click()
    assert page.locator("#replay-list li").count() == 4
    assert page.locator("#replay-list li.above").count() == 2
    page.locator("#replay-score").fill("407")
    assert "July 13, 2026 at 19:22:00 UTC" in page.inner_text("#replay-list .tied")
    assert "407" not in page.url
    page.locator("#replay-plus").click()
    assert page.input_value("#replay-score") == "412"
    page.locator("#replay-minus").click()
    assert page.input_value("#replay-score") == "407"
    page.locator("#replay-score").fill("-3")
    assert page.locator("#replay-results").is_hidden()
    page.locator("#replay-example").click()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.locator("#replay-group").select_option(label="Canadian Experience Class")
    page.locator("#replay-period").select_option("8")
    assert page.locator("#replay-list li").count() == 8
    assert not page.input_value("#group")
    page.locator("#replay summary").click()
    assert page.locator("#year-bars button").count() == page.locator("#year option").count()-1
    year = page.locator("#year-bars button").filter(has_text="2018")
    year.click()
    assert page.input_value('#year') == "2018"
    assert "year=2018" in page.url
    assert year.get_attribute('aria-pressed') == 'true'
    total=page.locator('#history tr[data-year="2018"]').evaluate_all('rs=>rs.reduce((s,r)=>s+Number(r.dataset.invited),0)')
    assert f'{total:,}' in page.inner_text('#year-readout')
    year.press("Enter")
    assert page.input_value('#year') == '' and 'year=' not in page.url
    page.get_by_label("Round number").fill("91a")
    assert page.locator("#annual").is_hidden()
    assert page.locator("#history tbody tr:visible").count() == 1
    assert page.locator("#bars a").count() == 1
    assert "#91a" in page.inner_text("#bars")
    page.get_by_role("link", name="#91a", exact=True).click()
    assert page.url.endswith("/rounds/91a/")
    page.get_by_role("link", name="Open this selection in Draw Ledger").click()
    page.wait_for_selector("#filters:not([hidden])")
    assert page.locator("#number").input_value() == "91a"
    page.get_by_role("button", name="Clear filters").click()
    page.get_by_label("Round type").select_option(label="Canadian Experience Class")
    assert page.inner_text('#chart-scope') == "Canadian Experience Class"
    assert page.locator("#annual").is_visible()
    assert "Canadian Experience Class" in page.locator("#history tbody tr:visible").first.inner_text()
    page.goto(url)
    page.goto(url+"?group=canadian-experience-class#replay")
    page.wait_for_selector("#replay[open]")
    assert page.input_value("#replay-group") == "canadian-experience-class"
    page.locator("#replay-example").click()
    page.locator("#replay-score").fill("407")
    page.locator("#replay").evaluate("node => node.scrollIntoView()")
    assert "407" not in page.url


if __name__ == "__main__":
    main()
