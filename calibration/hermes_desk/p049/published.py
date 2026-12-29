"""Public replay from aggregate counts. No source rows required."""
import json

from . import protocol as p, score


def fields(data, keys):
    if type(data) is not dict or set(data) != set(keys):
        raise ValueError("unexpected fields")


def checked(report):
    fields(report, ("calls", "tokens", "tasks"))
    if (type(report["calls"]) is not int or report["calls"] != p.CALLS or
            type(report["tokens"]) is not int or not p.CALLS <= report["tokens"] <= p.CALLS*2048):
        raise ValueError("unexpected usage")
    fields(report["tasks"], p.TASKS)
    shape = score.empty()
    for name, n in zip(p.TASKS, (12, 12, 24), strict=True):
        d = report["tasks"][name]
        fields(d, shape)
        for key in shape:
            fields(d[key], shape[key])
            if any(type(x) is not int or not 0 <= x <= 2*n for x in d[key].values()):
                raise ValueError("out of range")
        h = d["patterns"]
        if sum(h.values()) != n:
            raise ValueError("incomplete histogram")
        yield name, n, d


def decision(report):
    native = []
    wins = 0
    for _, _, cell in checked(report):
        h = cell["patterns"]
        native.append(sum(v for k, v in h.items() if k.startswith("11")))
        wins += h["1111"]
    n = sum(native)
    verdict = ("inconclusive" if min(native) < 2 else
               "supports" if 2*wins > n else "refutes")
    return n, wins, verdict


def replay(report):
    n, w, verdict = decision(report)
    yield "namespace Release"
    for task, size, cell in checked(report):
        arrays = [[cell[k][x] for x in score.empty()[k]]
                  for k in ("patterns", "hits", "controls", "overlap")]
        body = ", ".join(map(str, arrays + [cell["checks"][k] for k in score.EXTRA]))
        yield f"def {task}Scores : Summary := ⟨{body}⟩"
        yield f"example : fits {task}Scores {size} {str(task == 'identify').lower()} = true := by native_decide"
    yield "def a := qualified identifyScores.patterns"
    yield "def b := qualified predictScores.patterns"
    yield "def c := qualified refuteScores.patterns"
    yield "def wins := both identifyScores.patterns + both predictScores.patterns + both refuteScores.patterns"
    yield f"example : a+b+c = {n} ∧ wins = {w} := by native_decide"
    yield f"theorem observed : outcome (min a (min b c)) (a+b+c) wins = .{verdict} := by native_decide"
    for task, size, cell in checked(report):
        for i, bank in enumerate(p.BANKS):
            pairs = sum(v for k, v in cell["patterns"].items() if k[i] == "1")
            changes = size + 2*pairs - cell["hits"][bank]
            if not 0 <= changes <= size:
                raise ValueError("impossible paired change count")
            yield (f"example : {task}Scores.hits[{i}]! + {changes} = "
                   f"{size} + 2 * count {task}Scores.patterns {8 >> i} := by native_decide")
    yield "end Release"


if __name__ == "__main__":
    print("\n".join(replay(json.loads((score.HERE/"pooled.json").read_text()))))
