"""Replay the locked metadata sample. This module has no network access."""
from collections import Counter
import json
from pathlib import Path

from calibration.revision_identity.identity import git, tree
from calibration.revision_identity.frozen import validator
from calibration.revision_identity.observe import assess

HERE = Path(__file__).resolve().parent


def segment(pr):
    head = pr['head']
    parents = git('show', '-s', '--format=%P', pr['merge']).decode().split() if pr['merged'] else []
    target = parents[0] if len(parents) == 2 and parents[1] == head else pr['base']
    base = git('merge-base', target, head).decode().strip()
    revisions = git('rev-list', '--first-parent', '--reverse', base+'..'+head).decode().split()
    return base, revisions or [head]


def replay(source):
    prs = source['prs']
    if [p['pr'] for p in prs] != list(range(348, 378)):
        raise ValueError('pilot frame changed')
    queries = {r['head']: r for r in source['queries']}
    jobs = {r['id']: r['jobs'] for r in source['jobs']}
    if len(queries) != len(source['queries']) or len(jobs) != len(source['jobs']):
        raise ValueError('duplicate lookup')
    seen, runs, assignments, changed = set(), {}, {}, {}
    totals = Counter()
    with validator() as (root, v):
        schemas = v.load_schemas(root)
        for p in prs:
            base, revisions = segment(p)
            baseline = tree(base, 'results')
            for rev in revisions:
                seen.add(rev)
                q = queries[rev]
                if q['total'] >= 100 or q['total'] != len(q['runs']):
                    raise ValueError('truncated query')
                for r in q['runs']:
                    if r['id'] in runs and (assignments[r['id']] != rev or runs[r['id']] != r):
                        raise ValueError('ambiguous association')
                    runs[r['id']] = r
                    assignments[r['id']] = rev
                for path, item in tree(rev, 'results').items():
                    if path.count('/') != 1 or not path.endswith('.yaml') or baseline.get(path) == item:
                        continue
                    mode, oid = item
                    key = (p['pr'], path, oid)
                    if key in changed:
                        continue
                    row = dict(pr=p['pr'], path=path, blob=oid, first_seen=rev)
                    if mode in (b'100644', b'100755'):
                        row.update(assess(v, schemas, root/'one.yaml', path, git('cat-file', 'blob', oid)))
                    else:
                        row.update(excluded='nonregular')
                    changed[key] = row
    if seen != set(queries):
        raise ValueError('unexpected revision set')
    validate = {k for k, r in runs.items() if r['name'] == 'validate'}
    if validate != set(jobs):
        raise ValueError('job inventory mismatch')
    failures = []
    states = Counter()
    for run in sorted(validate):
        checks = [s[1] for job in (jobs[run] or []) if job['name'] == 'validate'
                  for s in job['steps'] if s[0] == 'Validate records']
        state = checks[0] if len(checks) == 1 else 'unknown'
        states[state] += 1
        if state == 'failure':
            failures.append(run)
    for row in changed.values():
        totals[row.get('group', 'excluded')] += 1
    covered = {assignments[k] for k in validate}
    return dict(pr_count=len(prs), merged=sum(p['merged'] for p in prs),
                candidate_shas=len(seen), visible_validation_shas=len(covered),
                visible_latest_heads=sum(p['head'] in covered for p in prs),
                no_visible_validation=len(seen-covered), workflow_runs=len(runs),
                visible_record_steps=dict(states), failed_record_runs=failures,
                failed_other_workflows=[r['id'] for r in runs.values()
                                        if r['id'] not in validate and r['conclusion']=='failure'],
                pilot_exposure='OBSERVED' if failures else 'VACUOUS',
                blob_counts=dict(totals), changed_versions=list(changed.values()),
                classification_disagreements=sum(x.get('disagrees', False) for x in changed.values()),
                same_path_pairs=sum(x.get('matching_pairs', 0)+x.get('conflicting_pairs', 0)
                                    for x in changed.values()))


if __name__ == '__main__':
    import sys
    result = replay(json.loads((HERE/'pilot_inputs.json').read_text()))
    output = json.dumps(result, indent=2, sort_keys=True) + '\n'
    if len(sys.argv) == 2:
        with Path(sys.argv[1]).open('x') as f:
            f.write(output)
    elif output != (HERE/'pilot_result.json').read_text():
        raise ValueError('pilot replay differs')
    print({k: v for k, v in result.items() if k != 'changed_versions'})
