"""Replay all raw sensor clamp patterns with a silent registry."""

from itertools import product

from calibration.epistemic_intervention import location as loc


def physical(site, action, r, forced):
    """Explicit two-stage OR, independent of the residual formula."""
    stage, pair = site
    bypass, probe = action
    ports = "ABCD"
    source = [p in probe.pulse for p in ports]
    values = [False] * 4 if bypass else source.copy()
    for where in ("upstream", "downstream"):
        if where == "downstream" and bypass:
            values = source.copy()
        if stage == where:
            i, j = map(ports.index, pair)
            values[i] = values[j] = values[i] or values[j]
    readings = [False] * 4
    for i, reader in enumerate(probe.route):
        readings[reader] = values[i]
    readings[r] = forced
    return sum(
        1 << reader
        for i, reader in enumerate(probe.route)
        if readings[reader] != source[i]
    )


def test_adaptive_and_generated_exceptions():
    assert len(set(loc.SITES)) == 13
    prefixes = set()
    seen = {}
    for site, r, bits in product(loc.SITES, range(4), product((False, True), repeat=6)):
        h = ()
        for i, v in enumerate(bits):
            if i == 3:
                prefixes.add(h)
            a = loc.INPUTS[i] if i < 3 else loc.finish(h[:3])[i - 3]
            h += (physical(site, a, r, v),)
        assert seen.setdefault(h, site) == site
        assert loc.diagnose(h) == site
    assert len(prefixes) == 181
    assert (
        sum(
            loc.finish(h)[1:] == tuple((True, q) for q in loc.ALTERNATE)
            for h in prefixes
        )
        == 27
    )
    assert loc.diagnose((15,)) == "inconsistent"


def test_fixed_and_input_only_control():
    assert loc.separates(loc.HYPOTHESES, loc.SCHEDULE)
    assert not loc.separates(loc.HYPOTHESES, loc.SCHEDULE[:5])
    for k in range(10):
        assert not loc.separates(
            loc.HYPOTHESES, loc.SCHEDULE[:k] + loc.SCHEDULE[k + 1 :]
        )
    for pair in loc.LINKS[1:]:
        for a, r, b in product(loc.SCHEDULE[:5], range(4), (False, True)):
            assert physical(("upstream", pair), a, r, b) == physical(
                ("downstream", pair), a, r, b
            )
