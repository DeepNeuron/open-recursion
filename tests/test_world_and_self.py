from itertools import product

from research.parallax.world_and_self import world as w


def test_complete_world_and_hidden_location():
    assert (len(w.LAWS), len(w.WORLDS)) == (18, 648)
    cells = w.observations(w.PROBES, False)
    assert w.statistics(cells) == dict(classes=324, world=648, self_map=342,
                                       common_cells=102, best_action=426)
    for (a, b, mark), cell in cells.items():
        assert mark is None
        assert len(cell) == 2
        assert len({(x, y)[i] for x, y, i in cell}) == 1+(a != b)
    marked = w.observations(w.PROBES, True)
    assert all(len(cell) == 1 for cell in marked.values())


def test_fixed_panel_needs_every_intervention():
    results = list(w.panels())
    assert len(results) == 128
    for row in results:
        assert (row["world"] == 648) == (row["mask"] == 63)
        for key in ("self_map", "best_action"):
            assert (row[key] == 648) == (row["located"] and row["mask"] == 63)
    for r in w.PROBES:
        # These laws disagree only on the omitted intervention.
        f = sum(1 << s for s in w.BUNDLES if s & r == r)
        g = f - (1 << r)
        assert f in w.LAWS and g in w.LAWS
        assert not w.common((f, g))


def test_tree_certificates_cover_all_laws():
    for task, depth in [("map", 6), ("act", 4)]:
        bound, tree = w.solve(w.LAWS, task)
        assert bound == depth
        observed = []
        for law in w.LAWS:
            node, used = tree, set()
            while "probe" in node:
                r = node["probe"]
                assert r in w.PROBES and r not in used
                used.add(r)
                node = node["on" if w.on(law, r) else "off"]
            observed.append(len(used))
            if task == "map":
                assert node == {"law": law}
            else:
                assert node["bundle"] in w.cheapest(law)
        assert max(observed) == depth


def test_safety_cost_and_action_ambiguity():
    report = w.full_panel()
    assert report["unequal_shared"] == 84
    assert report["extra_units"] == {0: 372, 1: 250, 2: 26}
    for a, b in product(w.LAWS, repeat=2):
        assert a & b in w.LAWS
        assert all(w.on(a, r) and w.on(b, r) for r in w.cheapest(a & b))
    assert w.common((170, 234)) == {1}
    assert not w.common((170, 204))
