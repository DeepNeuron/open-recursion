"""Optional integration check with two browser contexts and the real MCP SDK."""
import argparse
import asyncio
import json
import sys
import tempfile
import threading
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from playwright.async_api import async_playwright, expect

from .__main__ import server
from .ledger import provision


async def connect(browser, url, token, width):
    page = await browser.new_page(viewport={"width": width, "height": 900})
    page.set_default_timeout(7000)
    await page.goto(url)
    await page.fill("#token", token)
    await page.click("#join button")
    await page.wait_for_selector("#room")
    return page


async def submit(page, kind, message, version, **extra):
    await page.select_option("#action", kind)
    if "roots" in extra:
        await page.click("#lineage summary")
    for field, value in extra.items():
        await page.fill("#"+field, value)
    await page.fill("#message", message)
    await page.click("#submit")
    await expect(page.locator("#version")).to_have_text(f"v{version}")


async def exercise(browser, port, keys):
    url = f"http://127.0.0.1:{port}"
    reviewer = await connect(browser, url, keys[0], 1360)
    author = await connect(browser, url, keys[1], 375)
    await submit(reviewer, "challenge", "Do two accounts cite distinct reports? Pass if both roots traced.", 1)
    await expect(author.locator("#version")).to_have_text("v1")
    await submit(author, "evidence", "Two outlets independently reported it.", 2, source="Fixture A and B",
                 roots="release-x")
    bridge = Path(__file__).with_name("bridge.py")
    params = StdioServerParameters(command=sys.executable, args=[str(bridge)],
                                   env={"PARALLAX_MEMBER_KEY": keys[2], "PARALLAX_PORT": str(port)})
    async with stdio_client(params) as (read, write), ClientSession(read, write) as agent:
        await agent.initialize()

        async def call(tool, **kwargs):
            reply = await agent.call_tool(tool, kwargs)
            assert not reply.isError, reply
            return json.loads(reply.content[0].text)

        room = await call("council_read")
        assert room["version"] == 2 and room["me"] == "critic"
        await call("council_contribute", request_id="trace", seen=2, action="evidence", target=1,
                   text="Both trace to the same release.", source="Fixture A → X, B → X",
                   lineage={"roots": ["release-x"]})
        audit = await call("council_independence", challenge=1)
        assert audit["effective_observers"] == 1 and audit["root_counts"] == {"release-x": 2}
        await expect(author.locator("#overlap")).to_contain_text("Effective observers · 1.00")
        await author.click("#overlap summary")
        await expect(author.locator("#overlap")).to_contain_text("Shared roots · release-x")
        await call("council_contribute", request_id="challenge", seen=3, action="dissent", target=2,
                   text="Two outlets may share one root.", revisit="Show a second original report.",
                   severity="high", evidence=3, correction="Count the underlying reports.")
        await expect(reviewer.locator("#minority")).to_contain_text("one root")
        await reviewer.select_option("#action", "probe")
        await reviewer.locator("#outcomes select").nth(0).select_option("fail")
        await reviewer.locator("#outcomes select").nth(1).select_option("pass")
        await reviewer.fill("#message", "Root traces checked against the fixture.")
        await reviewer.click("#submit")
        await expect(author.locator("#profiles")).to_contain_text("1/1")
        await submit(reviewer, "decision", "Count one source until further evidence.", 6)
        await expect(author.locator("#version")).to_have_text("v6")
        await submit(author, "revision", "Only one original record.", 7, source="Fixture X")
        room = await call("council_read")
        assert room["evidence"] == [3, 7] and room["dissent"] == [4]
        assert room["profiles"][0]["member"] == "critic"
        await expect(reviewer.locator("#version")).to_have_text("v7")
        await expect(author.locator("#minority")).to_contain_text("Count the underlying reports")
        await expect(author.get_by_role("button", name="Resolve with evidence")).to_have_count(0)
        await reviewer.get_by_role("button", name="Resolve with evidence").click()
        await reviewer.select_option("#citation", "7")
        await reviewer.fill("#message", "Checked the corrected provenance.")
        await reviewer.click("#submit")
        await expect(reviewer.locator("#version")).to_have_text("v8")
        assert (await call("council_review"))["outstanding"] == []
        await expect(author.locator("#version")).to_have_text("v8")
        await author.click("#archive")
        await author.locator("#minority summary").click()
        await expect(author.locator("#minority")).to_contain_text("Checked the corrected provenance.")
        await submit(author, "revision", "The source is uncertain.", 9, source="Fixture Y")
        await expect(author.locator("#overlap")).to_contain_text("Estimate withheld")
        await reviewer.click("#active")
        await expect(reviewer.locator("#minority")).to_contain_text("superseded #7")
        await reviewer.get_by_role("button", name="Accept risk").click()
        await reviewer.fill("#message", "A limited replay is reversible.")
        await reviewer.fill("#scope", "Sandbox replay only")
        await reviewer.click("#submit")
        await expect(reviewer.locator("#version")).to_have_text("v10")
        queue = await call("council_review")
        assert queue["outstanding"][0]["status"] == "risk_accepted"
        await call("council_contribute", request_id="return", seen=10, action="reopen", target=4,
                   text="The proposed scope now includes production.")
        await expect(reviewer.locator("#version")).to_have_text("v11")
        await expect(reviewer.locator("#minority")).to_contain_text("Reopened by critic")
        room = await call("council_read")
        assert room["objections"][0]["timeline"] == [4, 8, 9, 10, 11]
        async with reviewer.expect_download() as download:
            await reviewer.click("#download")
        packet = (await (await download.value).path()).read_text()
        assert json.loads(packet)["events"] == room["events"]
        assert all(key not in packet for key in keys)
        for page in (reviewer, author):
            assert await page.evaluate("document.body.scrollWidth <= innerWidth")
        print("Two browser contexts, MCP, eleven events, matched assessment and retained dissent passed.")


async def run(chromium):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "demo.sqlite3"
        keys = [provision(path, n, k) for n, k in
                [("reviewer", "human"), ("researcher", "human"), ("critic", "ai")]]
        with server(path) as httpd:
            thread = threading.Thread(target=httpd.serve_forever, daemon=True)
            thread.start()
            try:
                async with async_playwright() as pw:
                    browser = await pw.chromium.launch(executable_path=chromium)
                    await exercise(browser, httpd.server_port, keys)
                    await browser.close()
            finally:
                httpd.shutdown()
                thread.join()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chromium")
    asyncio.run(run(parser.parse_args().chromium))
