"""Manual, after-close collection with GitHub CLI GETs. No production hook."""
import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
from urllib.parse import urlencode

from calibration.revision_identity.frozen import validator
from calibration.revision_identity.identity import git
from .evidence import Evidence, RetainedObjects
from .study import START, END, moment, excerpt, corroborate, summarize

REPOSITORY = 'repos/DeepNeuron/open-recursion/'
ERRORS = (ValueError, OSError, KeyError, TypeError, IndexError, subprocess.SubprocessError)


def repo_get(suffix, raw=False):
    data = subprocess.check_output(['gh', 'api', '--method', 'GET', '--hostname',
                                    'github.com', REPOSITORY+suffix], timeout=90)
    return data if raw else json.loads(data)


def get(suffix, raw=False):
    return repo_get('actions/'+suffix, raw)


def inventory(start, stop, read=get):
    """Split before hitting the 1000-result filtered-query ceiling."""
    def stamp(t):
        return t.strftime('%Y-%m-%dT%H:%M:%SZ')
    query = urlencode(dict(event='pull_request', per_page=100,
                           created=stamp(start)+'..'+stamp(stop-timedelta(seconds=1))))
    endpoint = 'workflows/validate.yml/runs?'+query+'&page='
    first = read(endpoint+'1')
    n = first['total_count']
    if n >= 1000:
        width = int((stop-start).total_seconds())
        if width < 2:
            raise ValueError('saturated second')
        mid = start+timedelta(seconds=width//2)
        return inventory(start, mid, read)+inventory(mid, stop, read)
    rows = list(first['workflow_runs'])
    for page in range(2, (n+99)//100+1):
        next_page = read(endpoint+str(page))
        if next_page['total_count'] != n:
            raise ValueError('unstable pagination')
        rows.extend(next_page['workflow_runs'])
    if len(rows) != n or len({r['id'] for r in rows}) != n:
        raise ValueError('inventory gap or overlap')
    if any(r['event'] != 'pull_request' or not start <= moment(r['created_at']) < stop
           or r['path'] != '.github/workflows/validate.yml' for r in rows):
        raise ValueError('wrong inventory scope')
    return rows


def inspect(item, evidence, read=get):
    rid = int(item['id'])
    row = dict(run=rid, created=item['created_at'], head=item['head_sha'],
               latest_attempt=item['run_attempt'])
    try:
        endpoint = f'runs/{rid}/attempts/1'
        run = item if item['run_attempt'] == 1 else read(endpoint)
        if (run['id'] != rid or run['run_attempt'] != 1 or run['head_sha'] != row['head']
                or run['event'] != 'pull_request' or run['workflow_id'] != item['workflow_id']):
            raise ValueError('attempt join')
        row.update(attempt=1, workflow=run['conclusion'])
        links = run.get('pull_requests') or []
        if len(links) != 1 or links[0]['head']['sha'] != row['head']:
            row['link_unknown'] = True
        else:
            pr = links[0]
            row.update(pr=pr['number'], base=pr['base']['sha'], target=pr['base']['ref'])
        jobs = read(endpoint+'/jobs?per_page=100')
        if len(jobs['jobs']) != jobs['total_count']:
            raise ValueError('incomplete job list')
        job, = [j for j in jobs['jobs'] if j['name'] == 'validate']
        if job['run_id'] != rid or job.get('run_attempt', 1) != 1 or job['head_sha'] != row['head']:
            raise ValueError('job join')
        step, = [s for s in job['steps'] if s['name'] == 'Validate records']
        row.update(job=job['id'], step=step['conclusion'])
        if job.get('conclusion') == 'timed_out' and row['step'] != 'success':
            row['step'] = 'timed_out'
        if row['step'] == 'failure':
            begin, end = moment(step['started_at']), moment(step['completed_at'])
            if end < begin:
                raise ValueError('invalid step interval')
            row.update(begin=begin.isoformat(), end=end.isoformat())
            row['log'] = excerpt(read(f"jobs/{int(job['id'])}/logs", raw=True), begin, end)
            if row.get('target') == 'main' and evidence is not None:
                row['audit'] = corroborate(row, evidence)
    except ERRORS as exc:
        row['error'] = type(exc).__name__
    return row


def collect(now, out, read=get, objects=repo_get):
    if now < END:
        raise ValueError('no premature collection')
    with out.open('x') as fp:
        archive = dict(collected_at=now.isoformat(), start=START.isoformat(),
                       end=END.isoformat(), rows=[], gaps=[], complete=False)
        try:
            tip = git('rev-parse', '--verify', 'refs/remotes/origin/main^{commit}').decode().strip()
            archive['main'] = tip
            try:
                advertised = objects('git/ref/heads/main')['object']['sha']
                archive['advertised_main'] = advertised
                if advertised != tip:
                    raise ValueError('stale main')
            except ERRORS as exc:
                archive['gaps'].append(['main freshness', type(exc).__name__])
            day, runs = START, {}
            while day < END:
                try:
                    for item in inventory(day, day+timedelta(days=1), read):
                        if item['id'] in runs:
                            raise ValueError('overlapping daily pages')
                        runs[item['id']] = item
                except ERRORS as exc:
                    archive['gaps'].append([day.date().isoformat(), type(exc).__name__])
                day += timedelta(days=1)
            archive['run_ids'] = sorted(runs)
            with validator() as (root, v):
                try:
                    if any(g[0] == 'main freshness' for g in archive['gaps']):
                        raise ValueError('freshness unresolved')
                    evidence = RetainedObjects(Evidence(tip, now, root, v), objects)
                except ERRORS as exc:
                    archive['gaps'].append(['history', type(exc).__name__])
                    evidence = None
                for rid in sorted(runs):
                    archive['rows'].append(inspect(runs[rid], evidence, read))
            # API inventory alone cannot prove absence of expired/deleted runs.
            archive['summary'] = summarize(archive['rows'])
        except ERRORS as exc:
            archive['gaps'].append(['collection', type(exc).__name__])
        finally:
            json.dump(archive, fp, sort_keys=True, indent=2)
            fp.write('\n')
    return archive


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--archive', type=Path)
    args = parser.parse_args()
    now = datetime.now(timezone.utc)
    if not args.archive:
        print('PENDING' if now < START else 'OPEN' if now < END else 'CLOSED')
    elif now < END:
        parser.error('no interim archive')
    else:
        result = collect(now, args.archive)
        print(result.get('summary', {}).get('outcome', 'INCONCLUSIVE'))
        if result['gaps'] or any('error' in r for r in result['rows']):
            raise SystemExit(1)
