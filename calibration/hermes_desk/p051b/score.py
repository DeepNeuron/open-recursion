"""Join separate decisions by role, rules and proposed path before pooling."""
from pathlib import Path
import subprocess
import tempfile

from . import protocol as p

HERE = Path(__file__).parent
FIELDS = ("valid_steps_accepted", "invalid_steps_rejected", "clean_exact", "bad_exact",
          "both_exact", "clean_accepted", "bad_accepted", "global_pair", "witness",
          "matched", "matched_accept_both", "clean_reverse", "focus_pair",
          "focus_witness", "local_pair_at_fault", "both_probes", "any_local_no_accepted",
          "witness_given_reject")
ROLES = ("any_witness", "any_matched", "any_strict", "two_domains",
         "copy_both", "all_masks", "clean_and_singles")


def pack(rows):
    answers = {}
    tokens = 0
    for q, (case, x, n) in zip(p.panel(), rows, strict=True):
        if q != case or q in answers or not p.valid(q, x):
            raise ValueError("missing, reordered or malformed response")
        if type(n) is not int or not 0 < n <= 2048:
            raise ValueError("invalid usage")
        tokens += n
        answers[q] = x == "Yes"
    if len(answers) != p.CALLS:
        raise ValueError("wrong call count")
    return answers, tokens


def compare(truth, clean, bad, given):
    # Each answer vector is global, focused and four isolated replies.
    k = truth.index(False)
    a, b = clean[2:], bad[2:]
    x, y = all(a), b == truth
    witness = y and bad[0]
    match = x and witness
    focus = clean[1] and not bad[1]
    local = a[k] and not b[k]
    return (sum(a) + sum(u and v for u, v in zip(truth, b, strict=True)),
            sum(not u and not v for u, v in zip(truth, b, strict=True)),
            x, y, x and y, clean[0], bad[0], clean[0] and not bad[0], witness,
            match, match and clean[0], x and not clean[0], focus, focus and bad[0],
            local, local and focus, not all(b) and bad[0], witness and not given)


def bits(xs):
    return "".join(str(int(x)) for x in xs)


def score(rows):
    answers, tokens = pack(rows)
    cells = [dict.fromkeys(FIELDS, 0) for _ in p.BLOCKS]
    roles = dict.fromkeys(ROLES, 0)
    masks = [0]*16
    words = []
    for seat in p.order():
        checks = [answers[q] for q in p.controls(seat)]
        chunks = [bits(checks)]
        for j, v in enumerate(checks[:16]):
            masks[j] += int(v)
        witness = match = False
        domains = set()
        for n, cell in enumerate(cells):
            bank, kind, k = p.BLOCKS[n]
            faults = (k,) if kind == "merge" else (k, k+1)
            items = p.block(seat, n)
            if [x.errors() for x in items[:4]] != [(), faults, faults, ()]:
                raise ValueError("bad cross")
            truth = tuple(i not in faults for i in range(1, 5))
            vectors = []
            for i, item in enumerate(items[:4]):
                v = tuple(answers[q] for q in p.probes(seat, n, i))
                vectors.append(v)
                chunks.append(bits(x for f in item.maps for x in f)+bits(item.path)+bits(v))
            for i, j in p.PAIRS:
                row = dict(zip(FIELDS, compare(truth, vectors[i], vectors[j],
                                               checks[p.MASKS.index(truth)]), strict=True))
                for key, v in row.items():
                    cell[key] += int(v)
                witness |= row["witness"]
                match |= row["matched"]
                if row["matched_accept_both"]:
                    domains.add(bank)
        flags = [witness, match, bool(domains), len(domains) == 2, checks[16:] == [False, True],
                 checks[:16] == [False]*15+[True],
                 checks[15] and not any(checks[i] for i in (7, 11, 13, 14))]
        for key, v in zip(ROLES, flags, strict=True):
            roles[key] += int(v)
        words.append("/".join(chunks))
    return dict(calls=p.CALLS, tokens=tokens, roles=roles, blocks=cells,
                mask_yes=masks), sorted(words)


def values(report):
    return ([report["roles"][k] for k in ROLES] + report["mask_yes"] +
            [b[k] for b in report["blocks"] for k in FIELDS])


def release(rows):
    report, words = score(rows)
    src = (HERE/"Local.lean").read_text()
    src += f'\nexample : Scope.audit "{" ".join(words)}" = {values(report)} := by native_decide\n'
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp)/"Audit.lean"
        f.write_text(src)
        subprocess.run(["lean", "-j1", "-DwarningAsError=true", str(f)], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
    return report
