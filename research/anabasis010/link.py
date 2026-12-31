"""Generate Lean declarations about exactly the archived tables and schedules."""
if __package__:
    from .transfer import frozen
else:
    from transfer import frozen

OPS = {"idle": "idle", "swap": "swap", "x+": "incX", "y+": "incY", "x-": "decX", "y-": "decY"}


def flag(bit):
    if bit not in (0, 1):
        raise ValueError("invalid bit")
    return "true" if bit else "false"


def reader(instr):
    if instr is None:
        return "none"
    b, op = instr
    return f"some ({flag(b)}, {OPS[op]})"


def declarations(policies):
    yield "import Boundary\nopen TraceMemory TraceMemory.Move"
    for i, ((x, y), (a, b), legs) in enumerate(policies):
        route = ", ".join(f"({flag(side)}, {flag(gate)})" for side, gate in legs)
        yield f"def policy{i} : Rule := ⟨({OPS[x]}, {OPS[y]}), ({reader(a)}, {reader(b)}), [{route}]⟩"
        e, d = flag(x == "y+"), flag(a[0])
        yield f"theorem policy{i}_exact : Reusable policy{i} := repeated {e} {d}"
        yield f"#print axioms policy{i}_exact"
    for name in ("localInverse", "unwind", "twice", "forward", "repeated", "necessary",
                 "noOwner", "orderWithoutOwner", "faithful", "quiet", "oneWay", "bridge"):
        yield "#print axioms TraceMemory." + name


if __name__ == "__main__":
    print(*declarations(frozen()), sep="\n")
