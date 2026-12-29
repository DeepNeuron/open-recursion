"""Controls for the offline qualification harness, separate from production."""
from copy import deepcopy
import json
from hashlib import sha256

import pytest

from calibration.shadowrule import score


def panel():
    return json.loads((score.HERE / 'panel.json').read_text())


def test_panel_integrity_and_labels():
    lock = json.loads((score.HERE / 'lock.json').read_text())
    for key, filename in [('panel', 'panel.json'), ('scorer', 'score.py')]:
        assert sha256((score.HERE / filename).read_bytes()).hexdigest() == lock[key]
    score.check_panel(panel())


def test_cannot_drop_or_relabel_a_case():
    cases = panel()
    with pytest.raises(ValueError, match='quotas'):
        score.check_panel(cases[:-1])
    altered = deepcopy(cases)
    altered[0]['label'] = 'wrong'
    with pytest.raises(ValueError, match='label'):
        score.check_panel(altered)


def test_cannot_pass_on_missing_evidence_or_failure():
    result = dict(failures=[], insufficient=['missing data'], protocol='PASS')
    assert score.decision(result) == 'INCONCLUSIVE'
    result['failures'].append('wrong label')
    assert score.decision(result) == 'FAIL'


def test_denominator_is_pairs_not_findings():
    a = dict(path='calibration sanity', sha256='e'*64)
    b = dict(a, sha256='9'*64)
    assert score.oracle([a, b, b, a]) == ('conflict', 2, 4)
    assert score.oracle([a, b, dict(path='invalid')]) == ('schema', 0, 0)


def test_locked_draw_is_reproducible():
    from calibration.shadowrule import generate
    lock = json.loads((score.HERE / 'lock.json').read_text())
    assert sha256((score.HERE / 'generate.py').read_bytes()).hexdigest() == lock['generator']
    draw = generate.generate(lock['seed'])
    encoded = json.dumps(draw, sort_keys=True, separators=(',', ':')) + '\n'
    assert encoded.encode() == (score.HERE / 'panel.json').read_bytes()


def audit_held(rows, report):
    """Recount with path multiplicities, without the runner's pair enumerator."""
    from collections import Counter
    from math import comb

    assert report['protocol'] == score.decision(report)
    assert report['qualification'] == 'NOT ESTABLISHED'
    labels = Counter(r['label'] for r in rows)
    assert labels == {'clean': 32, 'conflict': 16, 'schema': 16}
    arm = report['withheld']
    pairs = matched = 0
    expected = set()
    for i, row in enumerate(rows):
        key = f'results/RES-{7000+i:04d}.yaml'
        assert report['case_ids'][key] == row['id']
        if row['label'] == 'schema':
            continue
        items = row['artifacts']
        paths = Counter(a['path'] for a in items)
        full = Counter((a['path'], a['sha256']) for a in items)
        pairs += sum(comb(n, 2) for n in paths.values())
        matched += sum(comb(n, 2) for n in full.values())
        if len(full) > len(paths):
            expected.add(key)
    assert arm['same_path_pairs'] == pairs
    assert arm['matching_digest_pairs'] == matched
    assert arm['conflicting_digest_pairs'] == pairs - matched
    actual = set(arm['caught'])
    assert arm['tp'] == len(actual & expected)
    assert arm['fn'] == len(expected - actual)
    if report['protocol'] == 'PASS':
        assert actual == expected
        assert arm['fp'] == arm['fn'] == 0
        assert arm['tn'] == 32 and arm['excluded'] == 16
        assert set(report['mutant_errors']) == set(score.MUTANTS)
        assert all(report['mutant_errors'].values())
        assert report['historical']['ordinary_exit'] == 0
        assert report['schema_only']['ordinary_exit'] == 1
        assert report['schema_only']['replay_exit'] == 0
        assert arm['replay_failed_legs'] == ['compatibility']


def test_archived_counts_and_verdict_detect_corruption():
    first = json.loads((score.HERE / 'first.json').read_text())
    audit_held(panel(), first)
    for key in ('protocol', 'qualification', 'conflicting_digest_pairs'):
        changed = deepcopy(first)
        if key == 'conflicting_digest_pairs':
            changed['withheld'][key] += 1
        else:
            changed[key] = 'WRONG'
        with pytest.raises(AssertionError):
            audit_held(panel(), changed)
