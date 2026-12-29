"""Generate Lean policy terms with no hidden key as a branch selector."""
from . import benchmark as b, protocol as p


def encode(nodes, history=()):
    if history not in nodes:
        return "Tree.empty"
    a = nodes[history]
    if a in p.KEYS:
        return "Tree.answer " + str([p.NEW.index(c) for c in a])
    left, right = (encode(nodes, history + ((a, bit),)) for bit in (0, 1))
    return f"Tree.probe {int(a)-1} ({left}) ({right})"


def emit():
    trees, _ = b.replay(p.HERE / "calls.jsonl")
    out = b.score()
    print("import Active\nopen Active\nset_option maxRecDepth 4096")
    for arm in p.ARMS:
        terms, expected = [], []
        for i, batch in enumerate(out["traces"][arm]):
            for s in p.SEATS:
                terms.append(encode(trees[s, i, arm]))
                row = b.totals(batch[s])
                expected.append([row[field] for field in
                                 ("unique", "exact", "contradicted", "full",
                                  "supported", "tests", "idle", "held")])
        print(f"def {arm} : List Tree := [" + ",\n".join(terms) + "]")
        print(f"def {arm}Rows : List (List Nat) := {expected}")
        print(f"theorem {arm}Verified : verify {arm} {arm}Rows = true ∧")
        count = out["stats"][arm]["unique"]
        print(f"    identified {arm}Rows = {count} := by native_decide")
    print("theorem fixedAnswers : invariantAnswers history ledger = true := by native_decide")
    controls = [encode(b.control(i)) for i in range(3)]
    print("theorem attainable : optimal [" + ",\n".join(controls) + "] = true := by native_decide")
    op = ">" if out["outcome"] == "supports" else "≤"
    print(f"theorem primary : identified ledgerRows {op} max (identified historyRows) (18*4) := by")
    print("  native_decide")


if __name__ == "__main__":
    emit()
