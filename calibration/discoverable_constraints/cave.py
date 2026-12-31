"""A synthetic cave with calibrated operations and competing explanations."""

from collections import deque
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product

Word = tuple[int, ...]
Reading = tuple[int, bool]
Signature = tuple[Reading, ...]


@dataclass(frozen=True)
class Scene:
    name: str
    path: int
    index_ratio: F
    side_path: bool = False

    def image(self, aperture: F, *, block_side=False):
        """First-order model. Both boundaries of one silhouette interval."""
        if block_side and self.side_path:
            return None
        scale = F(6, self.path) / self.index_ratio
        return tuple(aperture + scale * (aperture - x) for x in (3, -1))

    def squared_inverse_slope(self, offset: int):
        """Off-axis point fiducial, Snell law, no small-angle approximation.

        Screen shift from the aperture is 6*tan(theta_out). We retain
        (6*offset/shift)^2 so the observable can be represented exactly.
        """
        if type(offset) is not int or not offset:
            raise ValueError("nonzero integer offset required")
        r2 = self.index_ratio**2
        value = r2 * self.path**2 + (r2 - 1) * offset**2
        if value <= 0:
            raise ValueError("no transmitted ray reaching the screen")
        return value

    def pulse(self, period: int | None = None) -> int:
        """Unit speed, on-axis reflector, periodic steady state or a timed pulse."""
        if period is None:
            return 2 * self.path
        if type(period) is not int or period < 1:
            raise ValueError("positive integer period required")
        return (2 * self.path) % period


SCENES = (
    Scene("direct", 12, F(1)),
    Scene("refracted", 8, F(3, 2)),
    Scene("folded", 12, F(1), True),
    Scene("longer", 32, F(3, 8)),
)


def reconstruct(a, left, b, right):
    """Apparent depth, center and width under the direct pinhole law."""
    if a == b or left is None or right is None:
        raise ValueError("two distinct, unobstructed apertures required")
    if left[0] >= left[1] or right[0] >= right[1]:
        raise ValueError("ordered image endpoints required")
    slope = F(right[0] - left[0], b - a)
    if F(right[1] - left[1], b - a) != slope or slope <= 1:
        raise ValueError("incompatible with the positive-depth model")
    gain = slope - 1
    return 6 / gain, a + (a - F(sum(left), 2)) / gain, (left[1] - left[0]) / gain


def fit_interface(samples):
    """Return (squared index ratio, squared unfolded range), or reject."""
    pairs = tuple(samples)
    if len(pairs) < 2:
        raise ValueError("two distinct squared offsets required")
    if any(
        type(x) is not int or x == 0 or type(y) not in (int, F) or y <= 0
        for x, y in pairs
    ):
        raise ValueError("invalid offset or squared inverse slope")
    a, u = pairs[0]
    for b, v in pairs[1:]:
        if a * a != b * b:
            break
    else:
        raise ValueError("mirrored offsets alone are redundant")
    slope = F(v - u, b * b - a * a)
    intercept = u - slope * a * a
    if (
        slope <= -1
        or intercept <= 0
        or any(intercept + slope * x * x != y for x, y in pairs)
    ):
        raise ValueError("incompatible with a single flat interface")
    return 1 + slope, intercept / (1 + slope)


def words(actions, depth):
    for n in range(depth + 1):
        yield from product(actions, repeat=n)


def rotor(word: Word, sound=True) -> Reading:
    """Two identical visual motifs on a wheel. A click occurs once per turn."""
    phase = sum(word) % 8
    return phase % 4, sound and phase == 0


def panel(observe: Callable[[Word], Reading], actions, depth):
    """A feature is a vector of answers to reset-and-replay experiments."""
    if type(depth) is not int or depth < 0:
        raise ValueError("nonnegative integer depth required")
    probes = tuple(words(actions, depth))
    return lambda w: tuple(observe(w + z) for z in probes)


@dataclass
class Map:
    representatives: dict[Signature, Word]
    transitions: dict[tuple[Signature, int], Signature]
    complete: bool


def explore(read, actions, limit=100):
    """Expand one history per reading. Completeness is conditional on predictivity."""
    if (
        not actions
        or len(set(actions)) != len(actions)
        or type(limit) is not int
        or limit < 1
    ):
        raise ValueError("need distinct actions and a positive work limit")
    seed = read(())
    reps = {seed: ()}
    queue = deque([seed])
    rows = {}
    while queue:
        state = queue.popleft()
        for action in actions:
            w = reps[state] + (action,)
            answer = read(w)
            if answer not in reps:
                if len(reps) >= limit:
                    return Map(reps, rows, False)
                reps[answer] = w
                queue.append(answer)
            rows[state, action] = answer
    return Map(reps, rows, True)


def challenge(read, actions, histories):
    """An observed conflict refutes predictivity. Silence only covers this panel."""
    seen = {}
    for w in histories:
        key = read(w)
        for a in actions:
            y = read(w + (a,))
            prior = seen.setdefault((key, a), (w, y))
            if prior[1] != y:
                return prior[0], w, a
    return None


def verify(rows, check, f):
    """One query checks one proposed row. A single global budget of f false replies."""
    if type(f) is not int or f < 0 or not rows or len(set(rows)) != len(rows):
        raise ValueError("need a nonempty distinct menu and nonnegative integer budget")
    calls = 0
    for row in rows:
        yes = no = 0
        while max(yes, no) <= f:
            answer = check(row)
            if type(answer) is not bool:
                raise TypeError("unknown response")
            calls += 1
            if answer:
                yes += 1
            else:
                no += 1
        if no > f:
            return False, calls
    return True, calls


def witnessed(observe, actions, h):
    """Maximum distinguishable prefix panel using words of length <= h
    both before and after resettable interventions. Exponential reference code.
    """
    if not actions or type(h) is not int or h < 0:
        raise ValueError("nonempty finite menu and nonnegative horizon required")
    read = panel(observe, actions, h)
    reps = {}
    for w in words(actions, h):
        reps.setdefault(read(w), w)
    return reps


if __name__ == "__main__":
    for scene in SCENES:
        print(
            scene.name,
            scene.image(-1),
            scene.image(1),
            scene.pulse(8),
            scene.pulse(5),
            scene.pulse(),
        )
    for menu in ((1,), (1, -1)):
        for depth in range(4):
            read = panel(rotor, menu, depth)
            model = explore(read, menu)
            witness = challenge(read, menu, [(1,) * i for i in range(8)])
            print(
                menu,
                depth,
                len(model.representatives),
                "conflict" if witness else "no conflict in panel",
            )
