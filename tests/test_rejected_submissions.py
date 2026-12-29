"""Independent implementations and synthetic controls, no live API requests."""
from datetime import timedelta
import json
import subprocess

import pytest

from calibration.rejected_submissions import collect as c, study as s
from calibration.rejected_submissions.challenge import (
    BASE, HEAD, MERGE, PATH, World, synthetic_row,
)
from calibration.rejected_submissions.evidence import RetainedObjects
from calibration.rejected_submissions.pilot import HERE

WORLD = World(False, False, False, True, True)


def attestation(row, label='positive'):
    return dict(label=label, digest=s.fingerprint(row), reviewer='synthetic',
                independent_human=True, evidence='fixture', verified_other_cause=True)


def test_unknown_is_not_zero():
    r = synthetic_row()
    rows = [r, dict(r, run=2, step='cancelled'), dict(r, run=3, attempt=2)]
    outcome = s.summarize(rows)
    assert outcome['counts'] == {'failed_step': 1, 'unknown': 2}
    assert outcome['conditional_bounds'] == [0, 1]
    assert outcome['outcome'] == 'INCONCLUSIVE'
    assert s.summarize([])['conditional_bounds'] is None
    assert s.summarize([])['exposure'] == 'VACUOUS'


def test_red_workflow_and_later_repair():
    r = synthetic_row()
    fix = dict(r, run=2, head='d'*40, created=(s.START+timedelta(hours=1)).isoformat(),
               step='success', workflow='failure')
    out = s.summarize([fix, r, r, dict(r, run=3), dict(fix, run=4, pr=2, head='e'*40)])
    assert out['counts']['other_failure'] == 2
    assert out['failed_heads'] == 1
    assert out['heads'][0]['later_step_pass_heads'] == ['d'*40]
    with pytest.raises(ValueError, match='contradictory'):
        s.summarize([r, dict(r, step='success')])


def test_dedup_is_by_pr_and_head_and_half_open_time():
    r = synthetic_row()
    out = s.summarize([r, dict(r, run=2, pr=2), dict(r, run=3, created=s.END.isoformat()),
                       dict(r, run=4, target='other'), dict(r, run=5, pr=None)])
    assert out['failed_heads'] == 2
    assert out['counts'] == dict(failed_step=2, outside=1, other_target=1, unknown=1)


def test_positive_requires_review_of_same_evidence():
    row = synthetic_row()
    row['audit'] = s.corroborate(row, WORLD)
    assert row['audit']['state'] == 'candidate'
    assert s.summarize([row])['reviewed_positive'] == 0
    reviews = {'1': attestation(row)}
    assert s.summarize([row], reviews=reviews)['outcome'] == 'SUPPORTS'
    assert s.summarize([dict(row, pr=8)], reviews=reviews)['unresolved'] == 1
    reviews['1']['independent_human'] = False
    assert s.summarize([row], reviews=reviews)['outcome'] == 'INCONCLUSIVE'


def test_refutation_threshold_and_unresolved_job():
    rows = [dict(synthetic_row(), run=i, pr=i, log={'paths': [], 'codes': {'REF': 1}})
            for i in range(1, 31)]
    reviews = {str(r['run']): attestation(r, 'negative') for r in rows}
    assert s.summarize(rows, reviews=reviews)['outcome'] == 'INCONCLUSIVE'
    assert s.summarize(rows[:-1], complete=True, reviews=reviews)['outcome'] == 'INCONCLUSIVE'
    assert s.summarize(rows, complete=True, reviews=reviews)['outcome'] == 'REFUTES'
    rows.append(dict(rows[0], run=99, step='skipped'))
    assert s.summarize(rows, complete=True, reviews=reviews)['outcome'] == 'INCONCLUSIVE'


@pytest.mark.parametrize('fact', ['inherited', 'integration', 'visible', 'excluded', 'parent'])
def test_rule_out_or_withhold(fact):
    w = World(fact == 'inherited', fact == 'integration', fact == 'visible',
              fact != 'excluded', fact != 'parent')
    result = s.corroborate(synthetic_row(), w)
    assert result['state'] == ('ruled-out' if fact == 'visible' else 'unresolved')


def fake_run():
    return dict(id=100, created_at=s.START.isoformat(), event='pull_request', run_attempt=1,
                workflow_id=447210134, path='.github/workflows/validate.yml',
                conclusion='failure', head_sha=HEAD, pull_requests=[dict(
                    number=4, head=dict(sha=HEAD), base=dict(sha=BASE, ref='main'))])


def fake_api(url, raw=False):
    if url.endswith('/attempts/1'):
        return fake_run()
    if url.endswith('/jobs?per_page=100'):
        step = dict(name='Validate records', started_at=(s.START+timedelta(seconds=5)).isoformat(),
                    completed_at=(s.START+timedelta(seconds=10)).isoformat(), conclusion='failure')
        return dict(total_count=1, jobs=[dict(id=8, name='validate', run_id=100,
                    run_attempt=1, head_sha=HEAD, steps=[step])])
    assert raw and url == 'jobs/8/logs'
    return (f'2026-12-30T00:00:01Z HEAD is now at 3333333 Merge {HEAD} into {BASE}\n'
            f'2026-12-30T00:00:02Z {MERGE}\n'
            f'2026-12-30T00:00:07Z [ARTIFACT] {PATH}: test\n'
            '2026-12-30T00:00:08Z [REF] results/RES-0001.yaml: other\n'
            '2026-12-30T00:00:12Z [ARTIFACT] results/RES-3333.yaml: later\n').encode()


def test_attempt_one_not_latest_and_concurrent_findings():
    out = c.inspect(dict(fake_run(), run_attempt=2, conclusion='success'), WORLD, fake_api)
    assert out['audit']['state'] == 'candidate'
    assert out['log']['paths'] == [PATH]
    assert out['log']['codes'] == {'ARTIFACT': 1, 'REF': 1}
    assert out['step'] == 'failure' and out['attempt'] == 1
    assert 'later' not in json.dumps(out)
    assert s.corroborate(dict(out, head='0'*40), WORLD)['state'] == 'unresolved'


def test_missing_logs_and_broken_links_keep_unknowns():
    def no_log(url, raw=False):
        if raw:
            raise OSError()
        return fake_api(url)
    row = c.inspect(fake_run(), WORLD, no_log)
    assert row['error'] == 'OSError'
    assert s.summarize([row])['unresolved'] == 1
    unlinked = c.inspect(dict(fake_run(), pull_requests=[]), WORLD, fake_api)
    assert s.summarize([unlinked])['counts']['unknown'] == 1


def test_inventory_detects_gaps_and_splits_saturated_search():
    def missing(_):
        return dict(total_count=2, workflow_runs=[fake_run()])
    with pytest.raises(ValueError, match='gap'):
        c.inventory(s.START, s.END, missing)
    replies = iter([dict(total_count=1000), dict(total_count=1, workflow_runs=[fake_run()]),
                    dict(total_count=0, workflow_runs=[])])
    assert c.inventory(s.START, s.END, lambda url: next(replies)) == [fake_run()]
    with pytest.raises(ValueError, match='saturated'):
        c.inventory(s.START, s.START+timedelta(seconds=1), lambda _: dict(total_count=1000))


def test_collector_early_guard_and_exclusive_creation(tmp_path):
    target = tmp_path/'record.json'
    with pytest.raises(ValueError, match='premature'):
        c.collect(s.END-timedelta(seconds=1), target)
    assert not target.exists()
    target.write_bytes(b'first')
    with pytest.raises(FileExistsError):
        c.collect(s.END, target)
    assert target.read_bytes() == b'first'


def test_retained_objects_refuse_substitutions():
    class Missing:
        def parents(self, _):
            raise subprocess.CalledProcessError(1, 'git')
    for obj in [dict(sha=BASE), dict(sha=MERGE, truncated=True)]:
        with pytest.raises(ValueError):
            RetainedObjects(Missing(), lambda _: obj).parents(MERGE)


def test_frozen_history_has_no_observed_step_rejections():
    pilot = json.loads((HERE/'pilot_result.json').read_text())
    assert pilot['pilot_exposure'] == 'VACUOUS'
    assert pilot['visible_record_steps'] == {'success': 34}
    assert pilot['candidate_shas'] == 72
    assert pilot['failed_other_workflows'] == [52434882573]


def test_end_to_end_archive_preserves_missing_attempt(tmp_path, monkeypatch):
    import calibration.rejected_submissions.study as study
    monkeypatch.setattr(c, 'git', lambda *args: (study.ANCHOR+'\n').encode())
    pages = []
    def inventory_api(url, raw=False):
        if url.startswith('workflows/'):
            pages.append(url)
            if len(pages) == 1:
                return dict(total_count=1, workflow_runs=[fake_run()])
            return dict(total_count=0, workflow_runs=[])
        raise OSError('missing job')
    out = tmp_path/'synthetic.json'
    report = c.collect(s.END, out, inventory_api, lambda _: {'object': {'sha': study.ANCHOR}})
    assert len(pages) == 30
    assert report['gaps'] == []
    assert report['summary']['counts'] == {'unknown': 1}
    assert report['summary']['outcome'] == 'INCONCLUSIVE'
    assert json.loads(out.read_text()) == report


def test_ephemeral_merge_lookup_by_exact_id():
    class Missing:
        def blob(self, *_):
            raise subprocess.CalledProcessError(1, 'git')
    oid = 'a'*40
    responses = {'git/commits/'+MERGE: dict(sha=MERGE, tree=dict(sha=BASE)),
                 'git/trees/'+BASE: dict(sha=BASE, tree=[dict(path='results', type='tree', sha=HEAD)]),
                 'git/trees/'+HEAD: dict(sha=HEAD, tree=[dict(path='RES-7220.yaml', mode='100644',
                                                            type='blob', sha=oid)])}
    reader = RetainedObjects(Missing(), responses.__getitem__)
    assert reader.blob(MERGE, PATH) == oid
    assert reader.blob(MERGE, 'results/RES-7221.yaml') is None
