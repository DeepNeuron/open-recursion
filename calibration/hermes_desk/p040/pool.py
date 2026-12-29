"""Release exactly one complete fixed panel. No role-level output or recovery logs."""
from collections import defaultdict
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from .probe import ANSWERS, cases, summarize

KINDS = {"confirm": 18, "swap": 54, "cycle": 36, "open": 18, "inconsistent": 18}
ARMS = ("repeat", "list")


def counts(r):
    return [r["paths"], *r["met_by_pass"], *r["suffix_start"], r["censored"],
            r["lost_after_second"], r["final_abstain"], r["final_conflict"]]


def certify(rows):
    # Bind both branches, including their shared first response, to every
    # planned seat and instrument in order. No partial or filtered releases.
    groups = defaultdict(list)
    if len(rows) != 288:
        raise ValueError("Incomplete panel")
    for i, (seat, _, prior, _, kind, live) in enumerate(cases()):
        pair = rows[2*i:2*i+2]
        if ({r["arm"] for r in pair} != set(ARMS) or
                pair[0]["steps"][0] != pair[1]["steps"][0]):
            raise ValueError("Unpaired branches")
        for r in pair:
            if (r["seat"], r["prior"], r["kind"], r["live"]) != (seat, prior, kind, live):
                raise ValueError("Unexpected assignment")
            if len(r["steps"]) != 3:
                raise ValueError("Bad path")
            word = sum(1 << ANSWERS.index(k) for k in live)
            for answer, ms, tokens in r["steps"]:
                if type(ms) is not int or type(tokens) is not int or min(ms, tokens) < 0:
                    raise ValueError("Invalid usage")
                word = word * 7 + ANSWERS.index(answer)
            groups[kind + "/" + r["arm"]].append(word)
    summary = summarize(rows)
    expected = {k + "/" + a: n for k,n in KINDS.items() for a in ARMS}
    if {k: len(v) for k,v in groups.items()} != expected:
        raise ValueError("Wrong group sizes")
    # Recompute behavioral counts from answers and survivor masks in Lean.
    # No individual times, tokens, names or logs enter the proof file.
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "Check.lean"
        proof = Path(__file__).with_name("Panel.lean").read_text()
        for name, words in sorted(groups.items()):
            data = " ".join(map(str, words))
            proof += f'\nexample : Panel.score "{data}" = {counts(summary[name])} := by native_decide\n'
        path.write_text(proof)
        subprocess.run(["lean", "-DwarningAsError=true", str(path)], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    return summary
