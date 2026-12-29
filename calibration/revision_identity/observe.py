"""Read-only PRE-8321 collector. Does not schedule, fetch or adjudicate."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess

import yaml

from .frozen import validator
from .identity import PIN, git, tree
from .reference import reference

START = datetime(2026, 12, 30, tzinfo=timezone.utc)
END = datetime(2027, 1, 29, tzinfo=timezone.utc)


def phase(now):
    return 'PENDING' if now < START else 'OPEN' if now < END else 'CLOSED'


def history(tip):
    if git('rev-parse', '--is-shallow-repository').strip() != b'false':
        raise ValueError('full history required')
    lines = git('log', '--first-parent', '--reverse', '--format=%H %ct', tip)
    chain = [(s, int(t)) for s, t in (line.split() for line in lines.decode().splitlines())]
    if not any(s == PIN for s, _ in chain):
        raise ValueError('registered anchor missing from first-parent history')
    return chain


def paths(rev):
    return {name: info for name, info in tree(rev, 'results').items()
            if name.count('/') == 1 and name.endswith('.yaml')}


def select(chain, listing=paths):
    """Keep all prior names, including deleted paths, to enforce first appearance."""
    seen, previous, observations = set(), None, []
    for rev, time in chain:
        if previous is not None and time < previous:
            raise ValueError('nonmonotone committer times')
        if rev == PIN or previous is not None:
            previous = time
        if rev == PIN and time >= START.timestamp():
            raise ValueError('anchor must precede observation')
        if previous is not None and time >= END.timestamp():
            continue
        files = listing(rev)
        if previous is not None and time >= START.timestamp():
            for name in sorted(files.keys() - seen):
                observations.append((rev, time, name, *files[name]))
        seen.update(files)
    if previous is None:
        raise ValueError('missing anchor')
    return observations


def assess(v, schemas, dest, name, raw):
    dest.write_bytes(raw)
    try:
        record = v.load_yaml(dest)
    except (UnicodeDecodeError, yaml.YAMLError) as error:
        return dict(excluded=type(error).__name__)
    issue = schemas.first_error('result', record)
    if issue is not None:
        return dict(excluded='result schema', rule=issue.validator,
                    location=list(issue.absolute_path))
    if record['id'] != Path(name).stem:
        return dict(excluded='ID and filename disagree')
    entries = record['reproduction']['artifacts']
    verdict, matching, conflicting, _ = reference(entries, False)
    if verdict == 'invalid':
        raise ValueError('reference and frozen schema disagree')
    findings = []
    v._check_artifacts(lambda code, path, msg: findings.append(code), record, name)
    candidate = 'conflict' if 'ARTIFACT' in findings else 'clean'
    group = 'conflict' if conflicting else 'repeat_clean' if matching else 'no_repeat'
    return dict(group=group, matching_pairs=matching, conflicting_pairs=conflicting,
                entries=len(entries), reference=verdict, candidate=candidate,
                disagrees=candidate != verdict, findings=len(findings))


def summarize(rows):
    counts = Counter(r.get('group', 'excluded') for r in rows)
    coverage = {}
    for key in ('conflict', 'repeat_clean'):
        n = counts[key]
        coverage[key] = 'VACUOUS' if not n else 'INCONCLUSIVE' if n < 30 else 'MET'
    mistakes = sum(r.get('disagrees', False) for r in rows)
    status = ('FAIL' if mistakes else 'INCONCLUSIVE' if set(coverage.values()) != {'MET'}
              else 'AWAITING HUMAN ADJUDICATION')
    return dict(population=len(rows), counts=dict(counts), coverage=coverage,
                disagreements=mistakes, assessment=status, qualified=False)


def collect(tip, now):
    if phase(now) != 'CLOSED':
        raise ValueError('observation window has not closed')
    chain = history(tip)
    if chain[-1][1] > now.timestamp():
        raise ValueError('tip is future-dated')
    selected = select(chain)
    rows = []
    with validator() as (root, v):
        schemas = v.load_schemas(root)
        for rev, time, name, mode, oid in selected:
            row = dict(introduced=rev, committer_epoch=time, path=name, oid=oid)
            if mode in (b'100644', b'100755'):
                raw = git('cat-file', 'blob', oid)
                row.update(raw_sha256=sha256(raw).hexdigest())
                row.update(assess(v, schemas, root/'one.yaml', name, raw))
            else:
                row.update(excluded='nonregular entry', mode=mode.decode())
                if mode == b'120000':
                    row.update(raw_sha256=sha256(git('cat-file', 'blob', oid)).hexdigest())
            rows.append(row)
    changes = git('log', '--first-parent', '--diff-merges=first-parent', '--format=%H',
                  PIN+'..'+tip, '--', 'tools/validate.py', 'schemas').decode().splitlines()
    return dict(tip=tip, collected_at=now.isoformat(), pin=PIN, entries=rows,
                reader_or_schema_commits_since_pin=changes, **summarize(rows))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--archive', type=Path, help='new file, after close only')
    args = parser.parse_args()
    now = datetime.now(timezone.utc)
    state = phase(now)
    info = dict(window=state, start=START.isoformat(), end=END.isoformat(), qualified=False)
    if not args.archive:
        print(json.dumps(info, indent=2))
        return
    if state != 'CLOSED':
        parser.error('no interim scoring or archive')
    try:
        tip = git('rev-parse', '--verify', 'refs/remotes/origin/main^{commit}').decode().strip()
        info.update(collect(tip, now))
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        info.update(assessment='INCONCLUSIVE', error=str(error))
    with args.archive.open('x') as output:
        json.dump(info, output, indent=2, sort_keys=True)
        output.write('\n')
    print(info['assessment'])
    if info.get('error') or info['assessment'] == 'FAIL':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
