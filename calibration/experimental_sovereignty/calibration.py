"""Find a nominal command and leave the actual latch at the target."""

from collections.abc import Callable, Sequence

from .controller import Read, _check, _sample


def discover(
    menu: Sequence[str], issue: Callable[[str], object], read: Read, d: int, r: int
) -> str | None:
    """Assume a complete menu, a fixed nominal map and target-separating reads.

    None certifies absence of a nominal command within this menu.
    """
    _check(d, r)
    commands = tuple(menu)
    if any(type(c) is not str for c in commands):
        raise TypeError("command labels must be strings")
    for command in commands:
        hits = misses = 0
        while hits <= d and misses <= d:
            issue(command)
            yes = no = 0
            while yes <= r and no <= r:
                if _sample(read):
                    yes += 1
                else:
                    no += 1
            if yes > r:
                hits += 1
            else:
                misses += 1
        if hits > d:
            return command
    return None
