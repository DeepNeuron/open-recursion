"""Exercise the generated file in Chrome. No model, server or network needed."""
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

CHECK = """
function expect(value) { if(!value) throw Error("Unexpected replay state"); }
expect(el("result").textContent.includes("Identified FDE"));
el("steps").children[2].click();
expect(el("keys").querySelectorAll("code:not(.out)").length===2);
el("board").children[7].click();
expect(el("result").textContent.includes("Still ambiguous"));
el("back").click();
el("board").children[4].click();
expect(el("result").textContent.includes("Identified FDE"));
el("reset").click();
expect(el("keys").querySelectorAll("code:not(.out)").length===6);
for (let i=0;i<3;i++) {
  el("device").value=i;
  for (let j=0;j<6;j++) {
    el("world").value=j;
    el("balanced").click();
    expect(record().exact && live(record().history).length===1);
    for (const arm of ["ledger","history"]) {
      el("arm").value=arm;
      for(let s=0;s<6;s++){
        el("role").value=s;
        el("role").onchange();
        const r=record();
        expect(el("result").textContent.includes("Actual wiring "+r.key));
        expect(live(r.history).includes(r.key));
        expect((live(r.history).length===1)===r.unique);
        expect(document.documentElement.scrollWidth<=innerWidth);
      }
    }
  }
}
document.title="Verified active replay";
"""


def main(path):
    browser = shutil.which("google-chrome") or shutil.which("chromium")
    if not browser:
        raise RuntimeError("Chrome is required for the viewer check")
    with TemporaryDirectory() as tmp:
        probe = Path(tmp) / "check.html"
        probe.write_text(path.read_text().replace("</script>", CHECK + "</script>"))
        for width in (360, 1280):
            dom = subprocess.check_output([
                browser, "--headless", "--disable-gpu", "--disable-background-networking",
                "--user-data-dir=" + tmp + "/profile", f"--window-size={width},960",
                "--dump-dom", probe.as_uri()], timeout=60, text=True)
            if "<title>Verified active replay</title>" not in dom:
                raise ValueError(f"Replay check failed at width {width}")
            print("Verified 216 case paths and 18 controls at requested width", width)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
