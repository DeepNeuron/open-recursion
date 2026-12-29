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
