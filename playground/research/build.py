"""Package the public, static research playground from a local checkout."""
import argparse
from pathlib import Path
import runpy
from shutil import copyfile

from calibration.hermes_desk.p014.view import HERE, build as replay

ROOT = Path(__file__).resolve().parents[2]


def build(out):
    out.mkdir(parents=True, exist_ok=False)
    for name in ("index.html", "lab.js", "lab.css", "song-yue.html"):
        copyfile(ROOT / "playground/research" / name, out / name)
    copyfile(ROOT / "LICENSE", out / "LICENSE")
    # Reuse the release allowlist. Live council clients and servers stay out.
    assets = runpy.run_path(str(ROOT / "deploy/claim-audit/build.py"))["ASSETS"]
    for name in assets:
        dest = out / "benchmark" / name
        dest.parent.mkdir(exist_ok=True, parents=True)
        copyfile(ROOT / "playground" / name, dest)
    (out / "feeds.html").write_text(replay(HERE / "votes.jsonl"), encoding="utf-8")
    # Link back only in the static bundle. Leave every source viewer untouched.
    for page in out.rglob("*.html"):
        if page == out / "index.html":
            continue
        rel = "../" * (len(page.relative_to(out).parts) - 1)
        anchor = (f'<a href="{rel}index.html#library" style="display:block;padding:9px 5%;'
                  'background:#05080b;color:#76f1cb;font:15px system-ui;position:relative;'
                  'z-index:2">Open Recursion · All labs</a>')
        html = page.read_text(encoding="utf-8")
        if "<body>" in html:
            html = html.replace("<body>", "<body>" + anchor, 1)
        else:
            html = html.replace("<main>", anchor + "<main>", 1)
        page.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output)
