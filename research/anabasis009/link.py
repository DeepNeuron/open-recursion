"""Emit Lean goals tied to the actual frozen edge tables."""
if __package__:
    from .transfer import frozen
else:
    from transfer import frozen

OPS = {"L": "L", "R": "R", "P": "pulse", "l": "left", "r": "right"}


def linked():
    graphs = frozen()["solutions"]["grid"]["graphs"]
    proofs = ["afterLaw", "beforeLaw", "mirror afterLaw", "mirror beforeLaw",
              "mirror testLaw", "testLaw"]
    yield "import Cost\nopen Necessity Necessity.Op"
    for i, (g, pf) in enumerate(zip(graphs, proofs, strict=True)):
        rows = ["stop"]
        for op, *edges in g:
            rows.append(" ".join([OPS[op], *map(str, edges)]))
        yield f"theorem frozen{i} : ProductLaw [{', '.join(rows)}] := {pf}"
        yield f"#print axioms frozen{i}"
    for thm in ["unique", "linear", "impossible", "mirror", "rivalAgrees", "rivalSeparates",
                "timed", "timedMirror", "slower"]:
        yield "#print axioms Necessity." + thm


if __name__ == "__main__":
    print(*linked(), sep="\n")
