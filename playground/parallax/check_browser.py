"""Optional browser regression check for the static atlas. No data downloads."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright


def check(browser, width):
    page = browser.new_page(viewport={"width": width, "height": 860})
    errors, requests = [], []
    page.on("pageerror", lambda error: errors.append(error))
    page.on("request", lambda request: requests.append(request.url))
    page.goto(Path(__file__).with_name("index.html").resolve().as_uri())
    page.locator("#mode-atlas").click()
    page.set_default_timeout(5000)
    for case in page.locator("#cases button").all():
        case.click()
        nodes = page.locator(".node")
        count = nodes.count()
        assert count > 1 and page.locator("[data-relation]").count() > 0
        for node in nodes.all():
            title = node.locator("b").inner_text()
            node.press("Enter")
            assert page.locator("#title").inner_text() == title
            assert page.locator("#source").get_attribute("href").startswith("https://")
        page.locator("#list").click()
        assert nodes.count() == count
        page.locator("#graph").click()
        assert page.evaluate("document.body.scrollWidth <= innerWidth")
        with page.expect_download() as download:
            page.locator("#save").click()
        payload = json.loads(download.value.path().read_text(encoding="utf-8"))
        assert len(payload["trail"]["nodes"]) == count
    page.locator("#cases button").first.click()
    page.locator("#node-elizondo").click()
    page.locator("#trace").check()
    assert page.locator("#node-basis").count() == 1
    assert page.locator("#node-grothman").count() == 0
    page.reload()
    assert page.locator("#title").inner_text() == "Luis Elizondo"
    assert not errors, errors
    assert all(url.startswith(("file:", "blob:")) for url in requests)
    page.close()


def check_lab(browser, width, uri):
    page = browser.new_page(viewport={"width": width, "height": 860}, reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda error: errors.append(error))
    page.set_default_timeout(4000)
    page.goto(uri)
    page.locator("#mode-predict").click()
    assert page.locator("#motion").inner_text() == "Move stars"
    page.locator("#motion").click()
    page.wait_for_timeout(120)
    page.locator("#motion").click()
    for i, case in enumerate(page.locator("#rounds button").all()):
        case.click()
        page.wait_for_function(f"document.querySelectorAll('#rounds button')[{i}].ariaPressed === 'true'")
        page.locator("#link-0").press("End")
        page.locator("#link-1").press("Home")
        assert page.locator("#ranking .recorded").count() == 0
        page.locator("#reveal").click()
        assert page.locator("#after").is_visible()
        assert page.locator("#ranking .recorded").count() > 0
        assert page.locator("#link-0").is_disabled()
        if i == 0:
            assert "0.000" in page.locator("#score").inner_text()
        assert page.evaluate("document.body.scrollWidth <= innerWidth")
        page.locator("#retry").click()
        assert page.locator("#link-0").input_value() == "50"
    page.locator(".future summary").click()
    page.locator("#futureP").press("End")
    with page.expect_download() as download:
        page.locator("#download").click()
    forecast = json.loads(download.value.path().read_text(encoding="utf-8"))
    assert forecast["case"] == "metal" and forecast["probability"] == 1
    assert forecast["status"] == "unresolved" and forecast["citation"] is None
    page.locator("#mode-physics").click()
    page.locator("#height").wait_for()
    page.locator("#height").press("Home")
    assert page.locator("#distance").inner_text() == "1 mm"
    page.locator("#angle").press("End")
    assert page.locator("#apparent").inner_text() == "0.99 c"
    assert page.evaluate("document.body.scrollWidth <= innerWidth")
    page.locator("#mode-ai").click()
    page.locator("#share").wait_for()
    for key, result in [("Home", "45.00%"), ("End", "8.33%")]:
        page.locator("#share").press(key)
        assert page.locator("#posterior").inner_text() == result
    assert page.evaluate("document.body.scrollWidth <= innerWidth")
    page.locator("#mode-atlas").click()
    page.locator("#node-burchett").click()
    assert page.locator("#title").inner_text() == "Tim Burchett"
    assert not errors, errors
    page.close()


def check_field(browser, width, uri):
    page = browser.new_page(viewport={"width": width, "height": 860}, reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda error: errors.append(error))
    page.set_default_timeout(4000)
    page.goto(uri)
    get = page.locator
    get("#mode-field").click()
    assert get("#survive").inner_text().startswith("4 / 6")
    assert get(".lane .stage").count() == 10
    get('[data-sample="silence"]').click()
    assert get("#survive").inner_text().startswith("6 / 6")
    get("#accessA").select_option("raw")
    assert get("#survive").inner_text().startswith("0 / 6")
    assert get("#lock").is_disabled()
    get('[data-sample="copy"]').click()
    assert "one acquisition" in get("#inference").inner_text()
    get('[data-sample="audit"]').click()
    assert get("#survive").inner_text().startswith("3 / 6")
    get("#prior summary").click()
    get("#priorValue").select_option("10")
    assert get("#survive").inner_text().startswith("2 / 6")
    get("#lens").select_option("nhi")
    get("#isolate").select_option("active")
    assert "directive" in get("#modelNote").inner_text()
    get("#lock").click()
    assert get("#priorValue").is_disabled() and get("#lens").is_disabled()
    get("#outcome").select_option("reduction")
    assert get("#outcomeNote").inner_text() == "Still compatible · Active signature reduction"
    with page.expect_download() as download:
        get("#exportField").click()
    data = json.loads(download.value.path().read_text(encoding="utf-8"))
    assert data["check"] == "auditA" and data["lens"] == "nhi"
    assert data["assumptions"]["prior"] == {"key": "rawB", "outcome": "10"}
    assert [r["id"] for r in data["paths"]] == ["pause", "active"]
    assert "outcome" not in data
    get("#outcome").select_option("any")
    assert "Routine pause" in get("#outcomeNote").inner_text()
    get("#outcome").select_option("none")
    assert "Outside all" in get("#outcomeNote").inner_text()
    get("#unlock").click()
    get("#sourceLog").select_option("opaque")
    assert "No single check" in get("#suggest").inner_text()
    assert "Log unavailable" in get("#forecast").inner_text()
    get("#order details summary").click()
    assert "0.949219" in get("#quantum").inner_text()
    assert "0.000000" in get("#quantum").inner_text()
    get("#word").fill("AB")
    assert "0.750000" in get("#quantum").inner_text()
    assert page.evaluate("document.body.scrollWidth <= innerWidth")
    get("#fieldReset").click()
    assert get("#survive").inner_text().startswith("4 / 6")
    assert not errors, errors
    page.close()


def check_observers(browser, width, uri):
    page = browser.new_page(viewport={"width": width, "height": 860}, reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda error: errors.append(error))
    page.set_default_timeout(4000)
    page.goto(uri)
    get = page.locator
    get("#mode-observers").click()
    assert get("#tiles button").count() == 15
    assert "11 gained" in get("#pairCounts").inner_text()
    get("#inspectStage").select_option("2")
    assert "6 gained" in get("#pairCounts").inner_text()
    get("#tiles button").first.click()
    assert "Steady emission" in get("#pairReadout").inner_text()
    get("#mode-field").click()
    get('[data-sample="audit"]').click()
    get("#mode-observers").click()
    get("#perspective").select_option("A")
    get("#axis").select_option("sourceLog")
    get("#inspectStage").select_option("1")
    assert get("#tiles .loss").count() > 0
    get("#goHistory").click()
    assert "5 / 6" in get("#metrics").inner_text()
    get("#cutoff").fill("2026-01-10")
    get("#cutoff").press("Tab")
    assert "0 / 1" in get("#metrics").inner_text()
    assert "Synthetic answer key" not in get("#entries").text_content()
    get("#dataset").select_option("own")
    for name, answer in {"observer": "Test", "domain": "Optics", "date": "2026-02-02",
                         "question": "Trial 1 above limit?", "evidence": "Record A",
                         "p": "75", "alt": "40", "change": "Use B", "risk": "B is a copy",
                         "benefit": "Recover timing"}.items():
        get(f'#newPrediction [name="{name}"]').fill(answer)
    get('#newPrediction [name="pattern"]').fill("Bright spot")
    get("#forecastAccess").select_option("raw")
    get('#newPrediction [name="origin"]').fill("Optical-1")
    get("#newPrediction button").click()
    assert "0 / 1" in get("#metrics").inner_text()
    get('#recordOutcome [name="date"]').fill("2026-02-03")
    get('#recordOutcome [name="outcome"]').select_option("1")
    get('#recordOutcome [name="source"]').fill("Independent station")
    get("#verifyCheck").select_option("independent")
    get("#recordOutcome button").click()
    assert "100%" in get("#metrics").inner_text()
    assert "worse on 1" in get("#comparisonScore").inner_text()
    assert page.evaluate("document.body.scrollWidth <= innerWidth")
    with page.expect_download() as download:
        get("#saveLedger").click()
    path = download.value.path()
    ledger = json.loads(path.read_text(encoding="utf-8"))
    assert len(ledger["rows"]) == 1
    assert ledger["rows"][0]["alternative"]["risk"] == "B is a copy"
    page.reload()
    get("#dataset").select_option("own")
    get("#ledgerFile").set_input_files(path)
    get("#entries summary").click()
    assert "Independent station" in get("#entries").inner_text()
    assert "Recover timing" in get("#entries").inner_text()
    assert "Independent check" in get("#entries").inner_text()
    assert "Bright spot" in get("#entries").inner_text()
    get("#compareOwn").click()
    assert get("#tlWho").input_value() == "Test"
    assert get("#tlExport").is_disabled()
    get("#mode-observers").click()
    get("#assessOwn").click()
    assert "Optical-1" in get("#stEvidence").inner_text()
    assert get("#stLink").input_value() == "unknown"
    assert "Insufficient" in get("#stExplain").inner_text()
    assert page.evaluate("document.body.scrollWidth <= innerWidth")
    assert not errors, errors
    page.close()


def check_standing(browser, width, uri):
    page = browser.new_page(viewport={"width": width, "height": 860}, reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda error: errors.append(error))
    page.set_default_timeout(4000)
    page.goto(uri)
    get = page.locator
    get("#mode-standing").click()
    assert get("#stBars .revised strong").inner_text() == "55.6%"
    assert get("#stPlot .selected").count() == 1
    assert get("#stRecords li").count() == 50
    get("#stIds").fill("other, r-17")
    assert "already counted" in get("#stExplain").inner_text()
    assert not get("#stBars .revised").count()
    get("#stCase").select_option("1")
    assert "already counted" in get("#stExplain").inner_text()
    get("#stIds").fill("")
    assert get("#stBars .revised strong").inner_text() == "20.0%"
    get("#stCase").select_option("2")
    assert "Insufficient" in get("#stExplain").inner_text()
    get("#stCase").select_option("3")
    assert "closed" in get("#stExplain").inner_text()
    get("#stSource").select_option("own")
    assert get("#stHistory").is_hidden()
    get("#stGo").click()
    get("#newPrediction").wait_for()
    get("#mode-standing").click()
    get("#stSource").select_option("demo")
    get("#stLink").select_option("unknown")
    assert not get("#stBars .revised").count()
    with page.expect_download() as download:
        get("#stExport").click()
    packet = json.loads(download.value.path().read_text(encoding="utf-8"))
    assert packet["synthetic"] is True
    assert packet["analysis"]["blocked"] == ["unknown"]
    assert packet["analysis"]["updated"] is None
    assert len(packet["analysis"]["support"]) == 50
    get("#stPrior").fill("")
    assert get("#stHistory").is_hidden()
    assert page.evaluate("document.body.scrollWidth <= innerWidth")
    assert not errors, errors
    page.close()


def check_timeline(browser, width, uri):
    page = browser.new_page(viewport={"width": width, "height": 860}, reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda error: errors.append(error))
    page.set_default_timeout(4000)
    page.goto(uri)
    get = page.locator
    get("#mode-timeline").click()
    assert get("#tlMonths .tl-bar").count() == 6
    assert get("#tlMonths .tl-month-gap").count() == 6
    assert "increased loss" in get("#tlVerdict").inner_text()
    assert page.evaluate("document.body.scrollWidth <= innerWidth")
    get("#tlData").select_option("mix")
    assert "No net change" in get("#tlDrift").inner_text()
    assert "+13.3 pp" in get("#tlCards").inner_text()
    with page.expect_download() as download:
        get("#tlExport").click()
    packet = json.loads(download.value.path().read_text(encoding="utf-8"))
    assert packet["synthetic"] is True
    assert packet["analysis"]["base"]["deadline"] == "2026-03-31"
    assert len(packet["analysis"]["months"]) == 6
    get("#tlData").select_option("stable")
    assert "reduced loss" in get("#tlVerdict").inner_text()
    get("#tlDomain").select_option("Infrared")
    assert get("#tlTarget").input_value() == "Radio"
    assert "Too few" in get("#tlVerdict").inner_text()
    get("#tlSplit").fill("2026-01-01")
    get("#tlSplit").press("Tab")
    assert get("#tlExport").is_disabled()
    assert get("#tlResults").is_hidden()
    get("#tlData").select_option("own")
    assert "import" in get("#tlStatus").inner_text()
    get("#tlGo").click()
    get("#newPrediction").wait_for()
    assert not errors, errors
    page.close()


def check_exchange(browser, width, uri):
    page = browser.new_page(viewport={"width": width, "height": 860}, reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda error: errors.append(error))
    page.set_default_timeout(4000)
    page.goto(uri)
    get = page.locator
    get("#mode-exchange").click()
    assert get("#exMatrix strong").all_inner_texts() == ["80.0%", "40.0%", "70.0%", "30.0%"]
    assert "reverses" in get("#exFinding").inner_text()
    assert "same acquisition" in get("#exLinked").inner_text()
    get('[data-ex="a"]').click()
    assert "+10.0 pp" in get("#exFinding").inner_text()
    get('[data-ex="b"]').click()
    assert "+10.0 pp" in get("#exFinding").inner_text()
    get('[data-ex="swap"]').click()
    get("#exObservedA").fill("42")
    assert "2.0 pp absolute error" in get("#exErrors").inner_text()
    with page.expect_download() as download:
        get("#exExport").click()
    data = json.loads(download.value.path().read_text(encoding="utf-8"))
    assert data["format"] == "PARALLAX-007/v1" and data["synthetic"] is True
    assert abs(data["analysis"]["after"] + 0.3) < 1e-10
    assert "observed" not in json.dumps(data)
    assert page.evaluate("document.body.scrollWidth <= innerWidth")
    get("#exData").select_option("persist")
    assert "reverses" not in get("#exFinding").inner_text()
    assert not get("#exObservedA").input_value()
    get("#exData").select_option("same")
    assert get("#exPlot strong").all_inner_texts() == ["80.0%", "80.0%", "70.0%", "70.0%"]
    get("#exData").select_option("thin")
    assert get("#exObservedB").is_disabled()
    assert "Withheld" in get("#exMatrix").inner_text()
    get("#exData").select_option("own")
    assert get("#exExport").is_disabled()
    get("#exGo").click()
    get("#newPrediction").wait_for()
    cases = []
    for observer, access in [("One", "raw"), ("Two", "brief")]:
        for i in range(11):
            current = i == 10
            mode = access if current else ("raw" if i < 5 else "brief")
            cases.append(dict(observer=observer, access=mode, domain="D", pattern=mode,
                              date="2026-06-01" if current else "2026-05-01",
                              question="target" if current else observer+str(i), evidence="visible",
                              origin=str(i), p=0.2 if mode=="brief" else 0.75,
                              result=None, alternative=None))
    get("#ledgerFile").set_input_files({"name": "sample.json", "mimeType": "application/json",
        "buffer": json.dumps({"format": "PARALLAX-004/v1", "rows": cases}).encode()})
    get("#swapOwn").click()
    assert get("#exMatrix strong").all_inner_texts() == ["75.0%", "20.0%", "75.0%", "20.0%"]
    get("#exA").select_option(label="Two")
    assert get("#exB option:checked").inner_text() == "One"
    assert "Local ledger" in get("#exNote").inner_text()
    assert page.evaluate("document.body.scrollWidth <= innerWidth")
    assert not errors, errors
    page.close()


def check_council(browser, width, uri):
    page = browser.new_page(viewport={"width": width, "height": 860}, reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda error: errors.append(error))
    page.set_default_timeout(4000)
    page.goto(uri)
    get = page.locator
    assert "Test once" in get("#coAction").inner_text()
    assert "1.72" in get("#coScores").inner_text()
    get("#coDelay").fill("2")
    assert "Act now" in get("#coAction").inner_text()
    get("#coDelay").fill("1")
    get("#coProtect").fill("100")
    assert "Act now" in get("#coAction").inner_text()
    get("#coProtect").fill("0")
    get("#coTests button").last.click()
    assert "64.1%" in get("#coModels").inner_text()
    get("#coPass input").last.check()
    get("#coProbe").click()
    get("#coIssue").fill("<p>visibility</p>")
    get("#coUpdate").fill("repeat on a fresh batch")
    get("#coDissent button").click()
    get("#coLog button").first.click()
    assert "33.3%" in get("#coModels").inner_text()
    assert "<p>visibility</p>" in get("#coNotes").inner_text()
    get("#council summary").click()
    assert page.evaluate("document.body.scrollWidth <= innerWidth")
    get("#mode-planner").click()
    get("#rsNo").click()
    get("#rsCouncil").click()
    get("#coClock").wait_for()
    assert "Fixed 5 ms" in get("#coModels").inner_text()
    with page.expect_download() as download:
        get("#coExport").click()
    packet = json.loads(download.value.path().read_text(encoding="utf-8"))
    assert packet["snapshot"]["outcome"]["after"]["status"] == "obstructed"
    assert packet["events"] == []
    get("#coFriend").click()
    with page.expect_download() as download:
        get("#coExport").click()
    packet = json.loads(download.value.path().read_text(encoding="utf-8"))
    assert packet["result"]["withdrawn"] == [0]
    assert packet["notes"][0]["after"] == 2
    assert packet["result"]["skills"][0][2]["n"] == 9
    assert not errors, errors
    page.close()


def check_resolution(browser, width, uri):
    page = browser.new_page(viewport={"width": width, "height": 860}, reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda error: errors.append(error))
    page.set_default_timeout(4000)
    page.goto(uri)
    get = page.locator
    get("#mode-planner").click()
    assert "cost · 1" in get("#rsMinimum").inner_text()
    get("#rsNo").click()
    assert "missed" in get("#rsResult").inner_text()
    get("#rsYes").click()
    assert "4, 3, 7" in get("#rsResult").inner_text()
    with page.expect_download() as download:
        get("#rsExport").click()
    packet = json.loads(download.value.path().read_text(encoding="utf-8"))
    assert packet["report"]["before"]["status"] == "obstructed"
    assert packet["outcome"]["after"]["status"] == "glues"
    get("#rsPrices input").nth(3).fill("9")
    assert "cost · 3" in get("#rsMinimum").inner_text()
    get("#rsPrices input").nth(5).fill("2")
    assert get("#rsYes").is_hidden()
    assert page.evaluate("document.body.scrollWidth <= innerWidth")
    get("#mode-converge").click()
    get("#cvStages button").first.click()
    get("#cvPlan").click()
    get("#rsDemand").wait_for()
    assert "missing" in get("#rsDemand").inner_text()
    assert not errors, errors
    page.close()


def check_convergence(browser, width, uri):
    page = browser.new_page(viewport={"width": width, "height": 860}, reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda error: errors.append(error))
    page.set_default_timeout(4000)
    page.goto(uri)
    get = page.locator
    get("#mode-converge").click()
    assert get("#cvStages button").count() == 7
    assert "Nonzero" in get("#cvVerdict").inner_text()
    assert "1 ms" in get("#cvWitness").inner_text()
    assert get("#cvMap button").count() == 6
    get("#cvStages button").first.click()
    assert "No shared" in get("#cvVerdict").inner_text()
    get("#cvMap button").first.click()
    assert "R-17" in get("#cvPatch").inner_text()
    get("#cvStages button").last.click()
    assert "Nonzero" in get("#cvVerdict").inner_text()
    assert "0.0 pp" in get("#cvStages button").last.inner_text()
    get('[data-cv="repair"]').click()
    assert "Origins align" in get("#cvVerdict").inner_text()
    get('[data-cv="same"]').click()
    assert "Nonzero" in get("#cvVerdict").inner_text()
    assert get("#cvTotals strong").nth(1).inner_text() == "0.0 pp"
    get('[data-cv="local"]').click()
    assert "individual observer" in get("#cvWitness").inner_text()
    get("#converge summary").first.click()
    get("#cv0face").check()
    get("#cvApply").click()
    assert "Face fails" in get("#cvVerdict").inner_text()
    get('[data-cv="loop"]').click()
    get("#cvOrder").select_option("210")
    get("#converge summary").last.click()
    get("#cvReplay input").first.fill("80")
    assert "Unknown" in get("#cvMeasured").inner_text()
    get("#cvReplay input").nth(1).fill("25")
    assert "55.0 pp" in get("#cvMeasured").inner_text()
    with page.expect_download() as download:
        get("#cvExport").click()
    packet = json.loads(download.value.path().read_text(encoding="utf-8"))
    assert packet["config"]["order"] == "210"
    assert packet["manualReadings"][1]["gap"] is None
    assert packet["analysis"]["stages"][3]["atlas"]["status"] == "obstructed"
    assert packet["analysis"]["modelResidual"] == 0
    assert page.evaluate("document.body.scrollWidth <= innerWidth")
    assert not errors, errors
    page.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chromium", help="optional path to an existing Chromium executable")
    args = parser.parse_args()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chromium)
        for width in (375, 1360):
            check_council(browser, width, Path(__file__).with_name("index.html").resolve().as_uri())
            check_resolution(browser, width, Path(__file__).with_name("index.html").resolve().as_uri())
            check_convergence(browser, width, Path(__file__).with_name("index.html").resolve().as_uri())
            check_exchange(browser, width, Path(__file__).with_name("index.html").resolve().as_uri())
            check_timeline(browser, width, Path(__file__).with_name("index.html").resolve().as_uri())
            check_standing(browser, width, Path(__file__).with_name("index.html").resolve().as_uri())
            check_observers(browser, width, Path(__file__).with_name("index.html").resolve().as_uri())
            check_field(browser, width, Path(__file__).with_name("index.html").resolve().as_uri())
            check_lab(browser, width, Path(__file__).with_name("index.html").resolve().as_uri())
            check(browser, width)
            print(f"Browser checks passed at {width}px")
        browser.close()
