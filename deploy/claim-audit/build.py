"""Build two separate upload folders from a reviewed Git revision, without network access."""
import argparse
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
DEPLOY = "deploy/claim-audit"
ASSETS = """index.html app.js style.css score.js evidence.html evidence.js evidence.css
parallax/index.html parallax/style.css parallax/app.js parallax/records.js parallax/stars.js
parallax/prediction.js parallax/field.js parallax/lab.js parallax/field-ui.js
parallax/observer.js parallax/standing.js parallax/standing-ui.js parallax/longitudinal.js
parallax/longitudinal-ui.js parallax/exchange.js parallax/exchange-ui.js parallax/convergence.js
parallax/convergence-ui.js parallax/resolution.js parallax/resolution-ui.js parallax/council.js
parallax/council-ui.js parallax/observer-ui.js""".split()


def build(out):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT)

    revision = git("rev-parse", "HEAD").decode().strip()

    def extract(source, dest):
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(git("show", f"{revision}:{source}"))

    out.mkdir(parents=True, exist_ok=False)
    space, cloud = out / "space", out / "cloud-run"
    for folder in space, cloud:
        extract("LICENSE", folder / "LICENSE")
    for asset in ASSETS:
        extract("playground/" + asset, space / asset)
    card = git("show", f"{revision}:{DEPLOY}/space.md").decode("utf-8")
    (space / "README.md").write_text(card.replace("REVISION", revision), encoding="utf-8")
    extract("skills/claim-audit/scripts/check_rates.py", cloud / "check_rates.py")
    extract("skills/claim-audit/examples/rates.json", out / "rates.json")
    for name in ("service.py", "Dockerfile"):
        extract(f"{DEPLOY}/{name}", cloud / name)
    for name in ("README.md", "bigquery.sql", "smoke.py"):
        extract(f"{DEPLOY}/{name}", out / name)
    (out / "SOURCE.txt").write_text("Open Recursion release from " + revision + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory outside the checkout")
    build(parser.parse_args().output)
