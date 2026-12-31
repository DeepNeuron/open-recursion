"""A five-port optical switch, represented by two wiring diagrams."""

# Slots are private. a sends each beam to its neighbour.
# b exchanges the two pairs of arms across the home axis.
WIRING = {"a": (1, 2, 3, 4, 0), "b": (0, 4, 3, 2, 1)}


def flash(word):
    slot = 0
    for key in word:
        slot = WIRING[key][slot]
    return slot == 0
