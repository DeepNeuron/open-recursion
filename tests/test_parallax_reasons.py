import json
from pathlib import Path

from research.parallax.reasons import census as c


def test_registered_grids():
    frozen = json.loads(Path(c.__file__).with_name("counts.json").read_text())
    assert frozen == json.loads(json.dumps(c.census()))
    assert len(c.RULES) == 20 and len(c.WORLDS) == 3360
    assert len(set(c.WORLDS)) == 3360
    assert all(r["full"] == 1 for r in frozen["rules"].values())


def test_boundary_each_bit_is_necessary_and_jointly_sufficient():
    universe = set(c.WORLDS)
    for f in c.RULES:
        cert = c.point_rivals(f)
        goal = c.target(f)
        assert [w for w in universe if (w ^ goal) & cert == 0] == [goal]
        for bit in range(24):
            assert bool(cert & (1 << bit)) == ((goal ^ (1 << bit)) in universe)


def test_incentive_mimic_and_reference_twin():
    f = sum(1 << x for x in c.X if x.bit_count() >= 2)
    old = 0x88
    goal = c.target(f)
    assert c.novel(f) and not c.novel(old)
    for imposter in [f | old << 8 | f << 16, old | f << 8 | f << 16]:
        assert imposter in c.WORLDS
        assert (imposter ^ goal) & c.VISIBLE == 0
        assert (imposter ^ goal) & c.point_rivals(f)
    cert = c.point_rivals(f)
    assert cert.bit_count() == 12
    assert (cert & ~c.VISIBLE).bit_count() == 6


def test_partial_completion_and_conflict():
    panels = dict(c.panels())
    assert panels[0].bit_count() == 20
    assert panels[2 + 3**7] == 0
    for f in c.RULES:
        ref = c.point_rivals(f) & 255
        key = sum((1 + c.yes(f, x)) * 3**x for x in c.X if c.yes(ref, x))
        assert panels[key] == 1 << f
