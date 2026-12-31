"""Disclosure, policy, symmetry and selection checks for the synthetic task."""
import importlib.util
import json
from itertools import combinations, permutations
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parents[1] / 'research/affinity002'
spec = importlib.util.spec_from_file_location('panel', HERE / 'machine.py')
panel = importlib.util.module_from_spec(spec)
spec.loader.exec_module(panel)
ring = json.loads((HERE / 'audit.json').read_text())['ring']


def test_replay():
    for script in ('audit', 'challenge'):
        output = subprocess.check_output([sys.executable, '-B', script + '.py'], cwd=HERE)
        assert output == (HERE / (script + '.json')).read_bytes()


def test_match_lean_histograms():
    src = (HERE / 'Lived.lean').read_text()
    out = json.loads((HERE / 'audit.json').read_text())
    for key in ('ring', 'line'):
        rows = src.split(f'def {key} : List Bin := [')[1].split(']')[0]
        cells = [(int(x), int(y)) for x, y in re.findall(r'\((\d+),(\d+)\)', rows)]
        assert cells == [(c['do'], c['watch']) for c in out[key]['cells']]
        assert tuple(map(sum, zip(*cells))) == (540, 1350)
        assert out[key]['baseline_trials'] == 19200 and out[key]['format_checks'] == 34560
        assert out[key]['format_mismatches'] == out[key]['baseline_mismatches'] == 0
        assert out[key]['matched_equal'] and out[key]['read_watch_equal']
    assert out['ordered_ring_to_line'] == '17/24'


def test_transfer_rule_and_case_weights():
    # Independent calculation from both histograms. Reversing class
    # weights or counting novel shapes as automatic misses changes the score.
    data = json.loads((HERE / 'audit.json').read_text())
    rule = {tuple(z['columns']): 5*z['do'] - 2*z['watch'] for z in ring['cells']}
    scores = []
    for key in ('ring', 'line'):
        correct = 0
        for cell in data[key]['cells']:
            v = rule.get(tuple(cell['columns']), 0)
            correct += 5*cell['do']*((v >= 0)+(v > 0)) + 2*cell['watch']*((v <= 0)+(v < 0))
        scores.append(correct)
    assert scores == [10800*37//50, 10800*17//24]


def test_scope_of_automatic_success():
    assert ring['arms']['do']['solved'] == 540
    assert ring['arms']['watch']['solved'] == ring['arms']['read']['solved'] == 1053
    assert ring['accuracy']['ordered']['watch'] == '37/50'
    assert ring['accuracy']['ordered']['matched_watch'] == '1/2'
    assert ring['accuracy']['unordered']['watch'] == '107/150'
    assert ring['accuracy']['sizes']['watch'] == '7/10'


def test_same_inputs_different_formats():
    normal = (0, 1, 0, 0, 1, 1)
    states = [panel.prepare(normal, (0, 5), (2, 3), m) for m in ('do', 'watch', 'read')]
    assert states[0] == states[1] == states[2] == {0: 0, 2: 0, 3: 0, 5: 1}
    assert (5, 0) in panel.intervals(True) and (5, 0) not in panel.intervals(False)


def test_idle_is_needed_and_unresolved_is_not_a_guess():
    known = {0: 1, 1: 0}
    trace, remaining = panel.diagnose((1, 0, 1, 1, 0, 1), 5, known, panel.intervals(True))
    assert trace == ((True, (0, 1)), (False, (2,)), (True, (2,)), (False, (3,)))
    assert remaining == (3, 4, 5) and known == {0: 1, 1: 0}


def test_different_people_identical_marginals():
    aux = json.loads((HERE / 'challenge.json').read_text())
    assert aux['ring']['different_shapes'] == 502
    assert aux['ring']['complementary_accuracy'] == '1/2'
    assert aux['ring']['three_way'] == '37/75'
    assert aux['ring_prefer_large']['scores']['ordered_sizes']['accuracy'] == '37/50'


def test_selection_changes_the_overlap_bound():
    subset = [c for c in ring['cells'] if max(c['columns']) >= 8]
    assert (sum(c['do'] for c in subset), sum(c['watch'] for c in subset)) == (180, 558)
    assert sum(max(31*c['do'], 10*c['watch']) for c in subset) == 9360
    assert 9360*31 == 26*(31*180 + 10*558)


def test_column_encoding_is_complete_up_to_renaming():
    # Independent canonicalization by all channel names on a smaller grid.
    classes = {}
    groups = [g for size in (1, 2) for g in combinations(range(4), size)]
    for first, second in permutations(groups, 2):
        cols = tuple(sorted(int(i in first)+2*int(i in second) for i in range(4)))
        full = min(tuple(tuple(sorted(p[i] for i in g)) for g in (first, second))
                   for p in permutations(range(4)))
        assert classes.setdefault(cols, full) == full
    assert len(set(classes.values())) == len(classes)


def test_adaptive_prior_and_precommitted_cover():
    pairs = list(map(set, panel.PAIRS))
    assert all(sum(not p & d for d in pairs) == 6 for p in pairs)
    assert all(any(not d & (p | q) for d in pairs) for p, q in combinations(pairs, 2))
    assert all(any(d & p for p in [{0, 1}, {2, 3}, {4, 5}]) for d in pairs)
    for d in pairs:
        second_choices = [q for q in pairs if not q & d]
        assert d not in second_choices
