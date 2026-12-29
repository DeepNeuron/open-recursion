"""Nonblind regression and collector checks for PRE-8321."""
from datetime import timedelta
from hashlib import sha256
import json

import pytest
import yaml

from calibration.revision_identity import identity as ident, observe, score
from calibration.revision_identity.frozen import validator
from calibration.revision_identity.reference import reference


def test_locks_and_denominators():
    cases = score.read_panel()
    result = json.loads((score.HERE / 'first.json').read_text())
    assert result['panel'] == 'PASS'
    assert result['field_qualification'] == 'NOT ESTABLISHED'
    assert result['errors'] == result['disputes'] == []
    assert set(result['mutant_errors']) == set(score.FAULTS)
    assert all(result['mutant_errors'].values())
    for arm, size in [('manifest', 64), ('revision', 48)]:
        outcomes = result[arm]['outcomes']
        assert len(outcomes) == len(cases[arm]) == size
        for row in cases[arm]:
            assert set(outcomes[row['id']].values()) == {row['label']}
            assert ident.classify(row['entries'], arm == 'revision') == row['label']


def entry(**kwargs):
    return dict(dict(repo=ident.REPO, revision=ident.PIN,
                     path='abc', sha256='0'*64), **kwargs)


@pytest.mark.parametrize('override', [
    {'repo': 'Upper/owner'}, {'repo': 'a/b/c'}, {'path': ''},
    {'revision': 'a'*39}, {'revision': 'a'*39+'\n'}, {'sha256': 'c'*63+'\n'},
    {'revision': None}, {'sha256': 0}, {'path': ['x']}, {'extra': 1}
])
def test_invalid_takes_priority_over_conflicts(override):
    rows = [entry(), entry(sha256='f'*64), entry(**override)]
    assert ident.classify(rows) == reference(rows, True)[0] == 'invalid'


def test_identity_is_literal_and_conflict_has_priority():
    a = entry(path='café')
    b = dict(a, sha256='a'*64)
    for other in ('cafe\u0301', 'Café', 'café ', './café', 'café\x00'):
        assert ident.classify([a, dict(b, path=other)]) == 'stable'
    assert ident.classify([a, dict(b, repo='other/team')]) == 'stable'
    change = dict(b, revision='d'*40)
    assert ident.classify([a, change]) == 'change'
    assert ident.classify([a, change, b]) == 'conflict'


def test_content_truth_is_separate():
    path = 'GOVERNANCE.md'
    h = sha256(ident.git('show', ident.PIN+':'+path)).hexdigest()
    assert ident.verify_blob(entry(path=path, sha256=h)) == 'match'
    assert ident.verify_blob(entry(path=path)) == 'mismatch'
    assert ident.verify_blob(entry(path='./'+path)) == 'absent'
    assert ident.verify_blob(entry(revision='1'*40)) == 'unresolved-commit'
    assert ident.verify_blob(entry(repo='other/project')) == 'unknown-repository'
    assert ident.verify_blob(entry(revision='HEAD')) == 'invalid'
    assert ident.classify([entry(path=path)]) == 'stable'


def test_closed_interval_and_first_appearance():
    start, end = int(observe.START.timestamp()), int(observe.END.timestamp())
    chain = [('old', 1), (ident.PIN, start-2), ('before', start-1), ('open', start),
             ('later', end-1), ('close', end)]
    snapshots = {'old': 'x', ident.PIN: '', 'before': 'a', 'open': 'axb',
                 'later': 'abc', 'close': 'abcd'}
    got = observe.select(chain, lambda s: {n: (b'100644', 'blob') for n in snapshots[s]})
    assert [(rev, name) for rev, _, name, _, _ in got] == [('open', 'b'), ('later', 'c')]
    with pytest.raises(ValueError, match='nonmonotone'):
        observe.select(chain+[('back', end-1)], lambda _: {})
    with pytest.raises(ValueError, match='anchor'):
        observe.select([('other', start)], lambda _: {})


def test_no_early_evaluation():
    assert observe.phase(observe.START-timedelta(seconds=1)) == 'PENDING'
    assert observe.phase(observe.START) == 'OPEN'
    assert observe.phase(observe.END) == 'CLOSED'
    with pytest.raises(ValueError, match='not closed'):
        observe.collect(ident.PIN, observe.END-timedelta(seconds=1))


def test_population_gates():
    assert observe.summarize([])['coverage']['repeat_clean'] == 'VACUOUS'
    for n, status in [(29, 'INCONCLUSIVE'), (30, 'AWAITING HUMAN ADJUDICATION')]:
        rows = [dict(group=g) for g in ('repeat_clean', 'conflict') for _ in range(n)]
        rows += [dict(group='no_repeat')]*50 + [dict(excluded='schema')]
        report = observe.summarize(rows)
        assert report['assessment'] == status and not report['qualified']
        assert report['counts']['excluded'] == 1
    assert observe.summarize([dict(group='clean', disagrees=True)])['assessment'] == 'FAIL'


def test_reader_on_synthetic_observations():
    name = 'results/RES-3103.yaml'
    row = yaml.safe_load(ident.git('show', ident.PIN+':'+name))
    with validator() as (root, v):
        schemas = v.load_schemas(root)

        def run(raw):
            return observe.assess(v, schemas, root/'record.yaml', name, raw)

        def measure():
            return run(yaml.safe_dump(row).encode())

        assert measure()['group'] == 'no_repeat'
        items = row['reproduction']['artifacts']
        items.append(dict(items[0]))
        assert measure()['group'] == 'repeat_clean'
        items[1]['sha256'] = '0'*64
        got = measure()
        assert got['conflicting_pairs'] == 1
        assert got['candidate'] == got['reference'] == 'conflict'
        row['id'] = 'RES-0000'
        assert measure()['excluded'] == 'ID and filename disagree'
        items[1].pop('sha256')
        assert measure()['excluded'] == 'result schema'
        assert 'excluded' in run(b'id: 1\nid: 2')
        assert 'excluded' in run(b'\xff')


def test_archival_control_at_pin():
    # Synthetic time on a frozen pre-window history, never field evidence.
    report = observe.collect(ident.PIN, observe.END)
    assert report['population'] == 0
    assert not report['qualified']
    assert report['assessment'] == 'INCONCLUSIVE'
