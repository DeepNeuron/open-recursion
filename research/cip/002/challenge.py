"""Offline known-bad model challenges; no repository or network mutation.
Provenance: chatgpt, requested by deep-prasad, gpt-6.2, 2026-12-26.
limitation_origin: unknown. These are author-authored controls, not independent evidence.
"""
from pathlib import Path
import os
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
LEAN = os.environ.get("LEAN", "lean")
SOURCE = (ROOT / "Temporal.lean").read_text()
CASES = (ROOT / "Conformance.lean").read_text()
DEFINITIONS = SOURCE.split("theorem admit_prefix", 1)[0] + "\nend CIP002\n"

MUTATIONS = {
    "ignore-observation-cut": ("decide (e.observedAt ≤ k) && ", ""),
    "ignore-effective-start": (" && decide (e.start ≤ t)", ""),
    "ignore-scope": ("e.key.scope = scope ∧ ", ""),
    "contested-becomes-verified": ("| .declared | .contested => .uncertain", "| .declared => .uncertain\n    | .contested => .control e.strength"),
    "amplify-path": ("min e.strength n", "max e.strength n"),
    "allow-edge-rebinding": ("p.key = e.key ∧ ", ""),
    "allow-cycle": (" ∧ e.key.target ∉ seen", ""),
    "ignore-history-validation": ("(replay h).map (fun l => rawView l id t k)", "some (rawView h id t k)"),
}

def run(name, text):
    with tempfile.TemporaryDirectory(prefix="cip002-") as tmp:
        path = Path(tmp)
        (path / "Temporal.lean").write_text(text)
        (path / "Conformance.lean").write_text(CASES)
        env = {**os.environ, "LEAN_PATH": str(path)}
        build = subprocess.run([LEAN, "-o", "Temporal.olean", "Temporal.lean"],
                               cwd=path, env=env, capture_output=True, text=True)
        if build.returncode:
            raise RuntimeError(f"{name} could not compile definitions:\n{build.stdout}{build.stderr}")
        result = subprocess.run([LEAN, "Conformance.lean"], cwd=path, env=env,
                                capture_output=True, text=True)
        output = result.stdout + result.stderr
        if name == "baseline":
            assert result.returncode == 0, output
            print("baseline: passed")
        else:
            # Require a failed decidable expectation, not a malformed program.
            failed = output.count("tactic 'decide' proved that the proposition")
            assert result.returncode != 0 and failed > 0, (name, output)
            print(f"{name}: rejected ({failed} failed expectations)")

def main():
    run("baseline", DEFINITIONS)
    for name, (before, after) in MUTATIONS.items():
        assert DEFINITIONS.count(before) == 1, name
        run(name, DEFINITIONS.replace(before, after, 1))

if __name__ == "__main__":
    main()
