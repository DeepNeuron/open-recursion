"""Controls for interpretation and an independent numerical contour check."""
from cmath import exp, pi
from math import log
import json

if __package__:
    from .experiment import WORLDS, jump, recover, series
else:
    from experiment import WORLDS, jump, recover, series


def contour(a, weight, j, count=128):
    # Clockwise normalized integral around t=1/a. Common factor 60
    # and 2*pi*i removed. Evaluate the rational function on the circle.
    total = 0j
    for k in range(count):
        delta = exp(-2j*pi*k/count)/(64*a)
        t = 1/a + delta
        total -= delta * exp(-60*j*log(2)*t) * weight*t**3 / (1-a*t)
    return total/count


def details():
    result = dict(physical=0, ignore_history=0, reliable_record=0,
                  inverted_record=0, added_background=0)
    for world in WORLDS:
        m = tuple(series(world))
        a, b, _, _ = recover(m[3:7])
        quiet = a < b
        result['physical'] += quiet == (world[0] < world[1])
        result['added_background'] += tuple(series(world, offset=-37)) == m
        for wants_quiet in (False, True):
            # Archival witness of the actual assembly selected by the maker.
            # Assumes a faithful choice between these two strict alternatives.
            chosen_straight = (world[0] < world[1]) == wants_quiet
            result['ignore_history'] += quiet == chosen_straight
            result['reliable_record'] += (chosen_straight == quiet) == wants_quiet
            result['inverted_record'] += (chosen_straight != quiet) == wants_quiet
    checked = 0
    for rate in range(1, 7):
        for amp in range(1, 7):
            for j in range(1, 4):
                expected = float(jump(rate, amp, j))
                if abs(contour(rate, amp, j)/expected - 1) >= 1e-10:
                    raise ArithmeticError((rate, amp, j))
                checked += 1
    result['contour_checks'] = checked
    return result


if __name__ == '__main__':
    print(json.dumps(details(), indent=2, sort_keys=True))
