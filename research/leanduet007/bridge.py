"""Finite BRIDGE / CYBERAN research example. No storage or decision authority."""
from dataclasses import asdict, dataclass
from itertools import permutations, product
from pathlib import Path
import json

M = json.loads((Path(__file__).resolve().parents[1] / "leanduet006/machines.json").read_text())


def prepare():
    words = {(4, 4): ""}
    todo = list(words)
    for x, y in todo:
        for k, pair in (("A", (M["orbit"][x], M["echo"][y])),
                        ("B", (M["B"][x], M["B"][y]))):
            if pair not in words:
                words[pair] = words[x, y] + k
                todo.append(pair)
    return words


WORDS = prepare()


def bits(x, y):
    return (1 ^ (x >> 2) ^ (x & 1), 1 ^ (y >> 2) ^ ((y >> 1) & 1))


@dataclass(frozen=True)
class Glyph:
    glyph_id: str
    source: str
    mask: int  # one truth value per native source state
    provenance: str


def receive(glyph, target, context=None, retained=None, response=None):
    """Recompute possible source states independently of any submitted shortlist.

    Context is the source's directional tag, when independently supplied.
    The caller is responsible for authenticity. A representative word is a
    synthetic counterexample, never a claim about the actual past.
    """
    if (glyph.source not in ("Orbit", "Echo") or not glyph.glyph_id or not glyph.provenance
            or type(glyph.mask) is not int or not 0 <= glyph.mask <= 255
            or type(target) is not int or not 0 <= target <= 7
            or (context is not None and (type(context) is not int or context not in (0, 1)))
            or (response is not None and type(response) is not bool)):
        raise ValueError("invalid finite case")
    source = int(glyph.source == "Echo")
    candidates = {}
    for pair, word in WORDS.items():
        if pair[1-source] == target and (context is None or bits(*pair)[source] == context):
            s = pair[source]
            candidates[s] = (bool(glyph.mask & (1 << s)), word)
    recorded = set(candidates) if retained is None else set(retained)
    if any(type(i) is not int or i not in candidates for i in recorded):
        raise ValueError("unsupported source state")
    answers = {b for b, _ in candidates.values()}
    missing = sorted(set(candidates) - recorded)
    status = ("incomplete" if missing or not answers else
              "unresolved" if len(answers) > 1 else "true" if True in answers else "false")
    dissent = [i for i, (b, _) in candidates.items() if response is not None and b != response]
    return dict(glyph=asdict(glyph), target=target, context=context,
                possible=sorted(answers), examples=candidates, missing=missing,
                response=response, counterexamples=sorted(dissent), status=status,
                review=bool(dissent) or status in {"incomplete", "unresolved"})


def check_cases():
    # A and BAA share Echo state 0, but disagree on Orbit's private bit.
    g = Glyph("P", "Orbit", 165, "VI/Orbit:p")  # truth table generated below
    assert g.mask == sum(bits(i, 0)[0] << i for i in range(8))
    cases = [receive(g, 0, response=False),
             receive(g, 0, retained=[3], response=False),
             receive(g, 0, context=1, response=False),
             receive(g, 0, context=0, response=False)]
    assert [r["status"] for r in cases] == ["unresolved", "incomplete", "true", "false"]
    assert [r["review"] for r in cases] == [True, True, True, False]
    assert cases[1]["missing"] == cases[1]["counterexamples"] == [0]
    for source, name in enumerate(("Orbit", "Echo")):
        for mask in range(256):
            glyph = Glyph("test", name, mask, "finite")
            for target in range(8):
                record = receive(glyph, target)
                assert len(record["examples"]) == 2
                assert receive(glyph, target, retained=[])["status"] == "incomplete"
                for bit in range(2):
                    fixed = receive(glyph, target, context=bit)
                    assert len(fixed["examples"]) == len(fixed["possible"]) == 1
                    assert set(fixed["possible"]) <= set(record["possible"])
                    assert not fixed["review"]
    return cases


def check_uniqueness():
    # Supplement: six reset-fixed renamings of the explicit product tracker.
    # Together with audit.json's complete count these exhaust the solutions.
    tables = set()
    for perm in permutations((1, 2, 3)):
        f = (0,) + perm
        table = tuple(f[(2 * (1 - i//2) + 1) if key == 0 else (i ^ 1)]
                      for key in range(2) for t in range(4) for i in [f.index(t)])
        tables.add(table)
        for (x, y) in WORDS:
            i, j = bits(x, y)
            t = f[2*i+j]
            for k, (u, v) in enumerate(((M["orbit"][x], M["echo"][y]),
                                         (M["B"][x], M["B"][y]))):
                a, b = bits(u, v)
                assert table[t+4*k] == f[2*a+b]
    data = json.loads(Path(__file__).with_name("audit.json").read_text())
    assert len(tables) == 6 == data["trackers"][-1]["both"]


if __name__ == "__main__":
    check_uniqueness()
    print(json.dumps(check_cases(), indent=2))
