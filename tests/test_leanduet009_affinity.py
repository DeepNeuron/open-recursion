"""A separate sequence-based cross-check of the matching census."""
from collections import Counter
from fractions import Fraction
from itertools import permutations, product
import json
from pathlib import Path
import runpy


FOLDER = Path(__file__).resolve().parents[1] / 'research/leanduet009/affinity'
trace = runpy.run_path(str(FOLDER / 'trace.py'))
compare = trace['compare']
recurrence = trace['recurrence']


def test_order_beyond_weighted_directed_edges():
    pair = compare('abacbc', 'acbabc')
    assert pair['transitions_equal'] and pair['common'] == []
    assert pair['left']['relations']['crossing'] == 2
    assert pair['right']['relations']['nested'] == 1


def test_every_renaming_and_no_unaligned_score():
    for p in permutations('wxyz'):
        x = 'abacdbad'
        y = x.translate(str.maketrans('abcd', ''.join(p)))
        assert compare(x, y)['identical']
    assert compare('ab', 'aba')['common'] is None
    assert compare('ab', 'cd')['union_size'] == 0
    assert trace['describe']('aaa')['relations']['touching'] == 1


def test_local_links_generate_whole_shape():
    by_links = {}
    for x in product(range(3), repeat=6):
        key = tuple(recurrence(x))
        full = tuple(a == b for a in x for b in x)
        assert by_links.setdefault(key, full) == full
    assert len(set(by_links.values())) == len(by_links)


def test_histogram_from_words_and_fixed_reference():
    # Fix one reference. Relabeling positions transports it to any other.
    counts = Counter()
    for x in permutations('aabbccdd'):
        counts[len(set(recurrence(x)) & set(recurrence('abcdabcd')))] += 1
    assert counts == Counter({0: 23040, 1: 12288, 2: 4608, 4: 384})
    assert Fraction(1, 2) + Fraction(counts[0], 2 * counts.total()) == Fraction(11, 14)


def test_every_law_and_replay():
    study = runpy.run_path(str(FOLDER / 'audit.py'))
    report = study['run']()
    assert report == json.loads((FOLDER / 'audit.json').read_text())
    assert report['ordered_pairs'] == 11025 and report['ratio_mismatches'] == 0
    for name, row in report['comparisons'].items():
        assert row['reference_only_vs_independent'] == row['report_only_vs_independent'] == '1/2'
        null = name in ('independent', 'assigned_shared')
        assert row['vs_copy'] == ('11/14' if null else '1/2')
        assert row['vs_independent'] == ('1/2' if null else '11/14')
    assert len(report['comparisons']) == 7


def test_voluntary_access_is_an_interval():
    # The scaled weights come from the paired case. Observing but declining is
    # independent in this model.
    def weights(seen, retained):
        return tuple(4 * (100 - seen) + 4 * (seen - retained) + 7 * k * retained
                     for k in (0, 1, 2, 4))

    assert weights(20, 20) == weights(100, 20)
    for r in range(101):
        assert {weights(a, r) for a in range(r, 101)} == {weights(r, r)}
    assert len({weights(100, r) for r in range(101)}) == 101
