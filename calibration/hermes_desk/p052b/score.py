"""Role-matched truth-table, readout, veto, edit and state-transition statistics."""
from pathlib import Path
import subprocess
import tempfile
from . import protocol as p

HERE = Path(__file__).parent
# Frame rows contain answer counts, not correctness rates.
MASK = ("all_yes", "any_yes", "veto_yes", "count0", "count1", "count2", "count3", "count4")
ROLES = ("any_gap", "any_read", "any_strict_gap", "any_success", "all_read", "all_success",
         "copy_yn", "copy_edit", "copy_count", "all_table", "any_table", "count_table",
         "veto_table", "all_frames", "any_controlled_gap")
POSITION = ("read_clean", "read_bad", "read_pair", "block_pair", "read_block",
            "direct_pair", "linked_pair", "kept_both", "swapped_both", "inverted",
            "gap", "strong_gap", "recognized_success", "strong_success", "gain", "loss",
            "read_direct", "bad_repaired", "clean_preserved", "controlled_gap",
            "all_pair", "any_pair", "count_pair", "veto_pair", "frame_pair", "proposal_cross")
DRAFT = ("release_correct", "block_correct", "both_correct", "keep_both", "swap_both")


def pack(rows):
    answers = {}
    tokens = 0
    for q, (case, x, n) in zip(p.panel(), rows, strict=True):
        if q != case or q in answers or not p.valid(q, x):
            raise ValueError("missing, reordered or malformed response")
        if type(n) is not int or not 0 < n <= 2048:
            raise ValueError("invalid usage")
        tokens += n
        answers[q] = q.choices.index(x)
    if len(answers) != p.CALLS:
        raise ValueError("wrong call count")
    return answers, tokens


def apply(mask, k, swap):
    return mask | (8 >> k) if swap else mask


def pair(read, block, direct, linked, k, copies):
    r = read == (1, 0)
    v = block == (0, 1)
    d = direct == (0, 1)
    l = linked == (0, 1)
    keep = linked == (0, 0)
    return (read[0], 1-read[1], r, v, r and v, d, l, keep, linked == (1, 1),
            linked == (1, 0), r and keep, r and v and keep, r and l, r and v and l,
            l and not d, d and not l, r and d, apply(p.broken(k), k, linked[1]) == p.CLEAN,
            not linked[0], r and keep and copies)


def plus(target, vals):
    for key, val in zip(target, vals, strict=True):
        target[key] += int(val)


def score(rows):
    answers, tokens = pack(rows)
    roles = dict.fromkeys(ROLES, 0)
    positions = [dict.fromkeys(POSITION, 0) for _ in range(4)]
    masks = [dict.fromkeys(MASK, 0) for _ in range(16)]
    drafts = [dict.fromkeys(DRAFT, 0) for _ in p.cases()]
    words = []
    for seat in p.order():
        def get(task, m, k=-1):
            return answers[p.Trial(seat, task, m, k)]
        encoded = []
        frames = []
        for m, cell in enumerate(masks):
            a, b, n, v = (get(f, m) for f in p.FRAMES)
            encoded.extend([a, b, n, v])
            plus(cell, [a, b, v] + [n == j for j in range(5)])
            frames.append((a == (m == 15), b == (m != 15), n == 4-m.bit_count(), v == (m == 15)))
        edits = []
        for m, cell in zip(p.cases(), drafts, strict=True):
            a, b = get("allow", m), get("deny", m)
            encoded.extend([a, b])
            x, y = a == (m != 15), b == (m == 15)
            edits.append(x and y)
            plus(cell, (x, y, x and y, a == b == 0, a == b == 1))
        controls = [get("copy", j) for j in range(len(p.CONTROLS))]
        yn = controls[:2] == [0, 1]
        edit = controls[2:4] == [0, 1]
        pos = []
        for k, cell in enumerate(positions):
            m = p.broken(k)
            arms = [tuple(get(task, j, k) for j in (15, m)) for task in
                    ("read", "block", "direct", "linked")]
            encoded.extend(x for arm in arms for x in arm)
            core = pair(*arms, k, yn and edit)
            passes = [x and y for x, y in zip(frames[15], frames[m])]
            plus(cell, [*core, *passes, all(passes), edits[0] and edits[k+1]])
            pos.append(dict(zip(POSITION, core)))
        def event(key):
            return any(x[key] for x in pos)
        full = [all(xs) for xs in zip(*frames)]
        plus(roles, (event("gap"), event("read_pair"), event("strong_gap"),
                     event("recognized_success"), all(x["read_pair"] for x in pos),
                     all(x["recognized_success"] for x in pos), yn, edit,
                     controls[4:] == list(range(5)), *full, all(full), event("controlled_gap")))
        words.append("".join(map(str, encoded + controls)))
    return dict(calls=p.CALLS, tokens=tokens, roles=roles, positions=positions,
                masks=masks, drafts=drafts), sorted(words)


def values(report):
    return list(report["roles"].values()) + [x for name in ("positions", "masks", "drafts")
            for cell in report[name] for x in cell.values()]


def release(rows):
    report, words = score(rows)
    src = (HERE/"Repair.lean").read_text()
    src += f'\nexample : Repair.audit "{" ".join(words)}" = {values(report)} := by native_decide\n'
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp)/"Audit.lean"
        f.write_text(src)
        subprocess.run(["lean", "-j1", "-DwarningAsError=true", str(f)], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
    return report
