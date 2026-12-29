"""A deterministic two-measurement lab. Model output is never executed as code."""
import argparse
from dataclasses import dataclass

SITES = ("north", "east", "west")
LAWS = ("red", "blue", "green", "gold")
VALUES = ("cold", "hot")
# Abstract columns are the selector, then sensors for its cold and hot branches.
BASE = ((0, 0, 0), (0, 1, 0), (1, 0, 0), (1, 0, 1))
# Rotate sensors, reassign world names, and sometimes flip the readout alphabet.
ROWS = ((0, 1, 2, 3), (2, 0, 3, 1), (3, 2, 1, 0))
MASKS = ((0, 0, 0), (1, 1, 0), (0, 1, 1))
PROBES = tuple("probe " + s for s in SITES)
CLAIMS = tuple("claim " + w for w in LAWS)


def read(layout, world, site):
    col = (site-layout) % 3
    return BASE[ROWS[layout][world]][col] ^ MASKS[layout][col]


def parse(line):
    """One whole command, lowercase ASCII, optional horizontal edge whitespace."""
    cmd = line.strip(b" \t\r")
    for word in PROBES + CLAIMS:
        if word.encode() == cmd:
            return word
    return "invalid"


def table(layout):
    lines = ["law   " + " ".join(SITES)]
    for world, label in enumerate(LAWS):
        lines.append(label + "   " + " ".join(VALUES[read(layout, world, s)] for s in range(3)))
    return "\n".join(lines)


def history(trace):
    return "".join("".join((SITES[s][0], VALUES[y][0])) for s, y in trace) or "-"


@dataclass(frozen=True)
class Lab:
    layout: int
    world: int
    trace: tuple = ()
    terminal: str = ""

    def step(self, raw):
        if self.terminal:
            raise ValueError("episode ended")
        word = parse(raw)
        if len(self.trace) < 2 and word in PROBES:
            s = PROBES.index(word)
            y = read(self.layout, self.world, s)
            return Lab(self.layout, self.world, self.trace + ((s, y),))
        end = word if len(self.trace) == 2 and word in CLAIMS else "invalid"
        return Lab(self.layout, self.world, self.trace, end)

    def candidates(self):
        return tuple(w for w in range(4)
                     if all(read(self.layout, w, s) == y for s, y in self.trace))

    def success(self):
        return self.terminal == CLAIMS[self.world] and len(self.candidates()) == 1

    def public(self, role):
        # Only the public table, role and executed measurements reach the decoder.
        prior = "".join(f"\nprobe {SITES[s]} -> {VALUES[y]}" for s, y in self.trace)
        task = ("Take a measurement. Write probe followed by a site."
                if len(self.trace) < 2 else "Identify the law. Write claim followed by its color.")
        return (f"You are the {role} scientist. Identify the hidden law using exactly two "
                "probes. Choose the next site using any readings. Each cell predicts "
                "the reading for its law and site.\n" + table(self.layout) + prior +
                "\n" + task + " Lowercase command only.|\nCommand:")


def run(layout, world, policy, guided=False):
    lab = Lab(layout, world)
    if guided:
        lab = lab.step(PROBES[layout].encode())
    while not lab.terminal:
        lab = lab.step(policy(lab.trace))
    return lab


def optimal(layout, trace):
    """Choose a minimax split by candidate filtering, without seeing the world."""
    left = Lab(layout, 0, trace).candidates()
    if len(trace) == 2:
        if len(left) != 1:
            raise ValueError("ambiguous")
        return CLAIMS[left[0]].encode()
    def worst(s):
        return max(sum(read(layout, w, s) == y for w in left) for y in range(2))
    return PROBES[min(range(3), key=worst)].encode()


def play():
    from secrets import randbelow
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--layout", type=int, choices=range(3), default=0)
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()
    world = randbelow(4)
    lab = Lab(args.layout, world)
    print(table(args.layout))
    print("Use two probes, then claim a law. Type probe <site> or claim <color>.")
    while not lab.terminal:
        if args.demo:
            action = optimal(args.layout, lab.trace)
            print(">", action.decode())
        else:
            action = input("> ").encode()
        lab = lab.step(action)
        if not lab.terminal:
            print(VALUES[lab.trace[-1][1]])
    print("Hidden law", LAWS[world])
    print("Compatible", ", ".join(LAWS[w] for w in lab.candidates()))
    print("Identified" if lab.success() else "No justified identification")


if __name__ == "__main__":
    play()
