"""Host for terminal rewards. Input identities are private to the host."""


def execute(graph, left, right):
    """Advance in the two original streams. The controller sees only end flags."""
    marks = []
    i = j = 0
    pc = 1
    visited = set()
    while pc:
        state = (pc, i, j)
        if state in visited:
            return None  # Output is write-only, so no later halt is possible.
        visited.add(state)
        row = graph[pc-1]
        op, pc = row[:2]
        if op == "L":
            if i == len(left):
                pc = row[2]
            else:
                i += 1
        elif op == "R":
            if j == len(right):
                pc = row[2]
            else:
                j += 1
        elif op == "P":
            marks.append(object())
        elif op == "l":
            i = 0
        elif op == "r":
            j = 0
        else:
            raise ValueError(op)
    return marks


def accept(graph, world):
    for x in range(5):
        for y in range(5):
            a = [object() for _ in range(x)]
            b = [object() for _ in range(y)]
            marks = execute(graph, a, b)
            if marks is None:
                return False
            if world in ("grid", "twin"):
                work = [(u, v) for u in a for v in b]
                if world == "twin" and x > 4 and y > 4:
                    work.append(object())
            elif world == "chain":
                work = a + b
            elif world == "zip":
                work = list(zip(a, b))
            else:
                raise ValueError(world)
            if len(marks) != len(work):
                return False
    return True
