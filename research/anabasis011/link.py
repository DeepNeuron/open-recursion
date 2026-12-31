"""Lean proofs for the actual frozen decision trees and fixed schedules."""
if __package__:
    from .transfer import frozen
else:
    from transfer import frozen


def node(tree):
    if type(tree) is int and 0 <= tree < 4:
        return f"(leaf {tree})"
    q, left, right = tree
    if type(q) is not int or q not in range(3):
        raise ValueError("invalid load")
    return f"(probe {q} {node(left)} {node(right)})"


def generate():
    yield "import History\nimport Fixed\nopen Becoming Becoming.Tree"
    for key, row in frozen().items():
        if any(type(q) is not int or q not in range(3) for q in row["fixed"]):
            raise ValueError("invalid fixed load")
        yield f'def tree{key} : Tree := {node(row["tree"])}'
        yield f'def fixed{key} : List Load := {row["fixed"]}'
        yield (f'theorem win{key} : depth tree{key} = {row["depth"]} ∧ wins tree{key} {key} := by '
               'unfold wins; decide')
        yield (f'theorem separate{key} : fixed{key}.length = {len(row["fixed"])} ∧ '
               f'separates fixed{key} {key} := by unfold separates; decide')
        for name in ("win", "separate"):
            yield f"#print axioms {name}{key}"
    for name in ("capacity", "adaptiveLower", "cleanLower", "overlap", "uniqueSource",
                 "accounting", "fixedLower", "passive", "linkedTie", "roles", "identifyRole",
                 "linkedProfile", "distinct", "matchSlot", "continuous", "reassigned",
                 "noReader", "twins"):
        yield "#print axioms Becoming." + name


if __name__ == "__main__":
    print(*generate(), sep="\n")
