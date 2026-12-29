"""Optional end-to-end check. Run as a module with Playwright and Chromium installed."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

from ..replay import examples, render


def check(page, url):
    errors, requests = [], []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.on("request", lambda req: requests.append(req.url) if req.url != url else None)
    page.set_default_timeout(4000)
    page.goto(url)
    get = page.locator
    expect(get("#grid button")).to_have_count(67)
    expect(get("#count")).to_have_text("0 / 67")
    expect(get("#map")).to_be_visible()
    get("#unlocks button").first.click()
    expect(get("#count")).to_have_text("1 / 67")
    expect(get("#step")).to_have_text("Step 13 / 32")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    get("#view").click()
    expect(get("#glyphs")).to_contain_text("Wood:1")
    get("#view").click()
    get("#back").click()
    expect(get("#count")).to_have_text("0 / 67")
    get("#next").click()
    get("#reset").click()
    get("#episode").select_option(index=1)
    expect(get("#episode option:checked")).to_contain_text("synthetic")
    get("#grid button").nth(4).click()
    expect(get("#step")).to_have_text("Step 12 / 32")
    get("#seek").evaluate("e => {e.value='30';e.dispatchEvent(new Event('input'))}")
    get("#speed").select_option("4×")
    get("#play").click()
    expect(get("#step")).to_have_text("Step 32 / 32")
    expect(get("#calls")).to_have_text("8")
    expect(get("#play")).to_have_text("Play")
    assert not errors and not requests, (errors, requests)


def main():
    with TemporaryDirectory() as folder, sync_playwright() as playwright:
        path = Path(folder) / "index.html"
        path.write_text(render(examples()), encoding="utf-8")
        browser = playwright.chromium.launch(executable_path=sys.argv[1] if len(sys.argv) > 1 else None)
        for width in (320, 390, 870, 900, 1400):
            page = browser.new_page(viewport={"width": width, "height": 900}, offline=True)
            check(page, path.as_uri())
            page.close()
            print(width, "passed")
        page = browser.new_page(viewport={"width": 390, "height": 844},
                                java_script_enabled=False, offline=True)
        page.goto(path.as_uri())
        expect(page.locator("#preview")).to_be_visible()
        expect(page.locator("#interactive")).to_be_hidden()
        expect(page.locator(".board:visible")).to_have_count(2)
        first = page.locator(".snapshots section").first
        expect(first.locator(".snapshot:visible")).to_contain_text("Collect Wood")
        first.locator(".snapshot:visible label").first.click()
        expect(first.locator(".snapshot:visible")).to_contain_text("Step 12 / 32")
        first.locator(".snapshot:visible label").last.click()
        expect(first.locator(".snapshot:visible")).to_contain_text("Collect Wood")
        print("Script-free preview passed")
        browser.close()


if __name__ == "__main__":
    main()
