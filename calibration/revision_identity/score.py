"""Blind PRE-8321 evaluation. Use python -m calibration.revision_identity.score."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

import yaml

from .frozen import validator
from .identity import PIN, classify, git, tree
from .reference import reference

HERE = Path(__file__).resolve().parent
FAULTS = ('omit_revision', 'omit_repo', 'omit_path', 'repeat', 'adjacent')


def check(ok, why):
    if not ok:
        raise ValueError(why)


def read_panel():
    for name, expected in json.loads((HERE/'lock.json').read_text()).items():
        check(sha256((HERE/name).read_bytes()).hexdigest() == expected, name)
    panel = json.loads((HERE/'panel.json').read_text())
    check(set(panel) == {'manifest', 'revision'}, 'arms')
    ids = [c['id'] for arm in panel.values() for c in arm]
    check(len(ids) == len(set(ids)), 'duplicate ids')
    return panel


def actual_validator(rows):
    """Exercise the full pinned validator with real, temporary YAML result files."""
    with validator() as (root, v):
        for key, (mode, oid) in tree(PIN, 'governance', 'participants', 'constraints',
                                    'hypotheses', 'prereg', *v.CLASSED_DOCS).items():
            check(mode in (b'100644', b'100755'), key)
            p = root/key
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(git('cat-file', 'blob', oid))
        (root/'results').mkdir()
        names = []
        for i, row in enumerate(rows):
            rid = f'RES-{7200+i:04d}'
            path = f'results/{rid}.yaml'
            names.append(path)
            record = dict(id=rid, prereg='PRE-0004', outcome='inconclusive',
                          summary='Temporary blind control', status='reported',
                          reproduction=dict(command='offline', environment='test',
                                            artifacts=row['entries']),
                          deviations_from_prereg=[], provenance=dict(
                              author='codex-gpt-6', date='2026-12-28', limitation_origin='unknown'))
            (root/path).write_text(yaml.safe_dump(record, allow_unicode=True))
        findings = v.validate(root)
        check(all(f.path in names and f.code in ('SCHEMA', 'ARTIFACT') for f in findings),
              'unexpected binding finding')
        labels = []
        for path in names:
            codes = {f.code for f in findings if f.path == path}
            check(len(codes) <= 1, 'eligibility overlap')
            labels.append('invalid' if 'SCHEMA' in codes else 'conflict' if codes else 'clean')
        return labels


def faulty(entries, mutant):
    fields = [k for k in ('repo', 'revision', 'path') if 'omit_'+k != mutant]
    changed = False
    pairs = zip(entries, entries[1:]) if mutant == 'adjacent' else combinations(entries, 2)
    for a, b in pairs:
        different = a['sha256'] != b['sha256']
        if all(a[k] == b[k] for k in fields) and (different or mutant == 'repeat'):
            return 'conflict'
        if a['repo'] == b['repo'] and a['path'] == b['path'] and different:
            changed = True
    return 'change' if changed else 'stable'


def evaluate(panel):
    out = dict(pin=PIN, errors=[], disputes=[], mutant_errors={k: [] for k in FAULTS})
    for arm, rows in sorted(panel.items()):
        versioned = arm == 'revision'
        labels = Counter(r['label'] for r in rows)
        quota = (dict(invalid=12, conflict=12, stable=12, change=12) if versioned
                 else dict(invalid=16, conflict=16, clean=32))
        check(labels == quota, arm+' quotas')
        production = None if versioned else actual_validator(rows)
        total = [0, 0, 0]
        repeated_clean = 0
        outcomes = {}
        for i, r in enumerate(rows):
            items, key = r['entries'], r['id']
            expected, *counts = reference(items, versioned)
            total = [a+b for a, b in zip(total, counts)]
            repeated_clean += int(expected == 'clean' and counts[0] > 0)
            observed = classify(items, versioned)
            values = dict(author=r['label'], reference=expected, identity=observed,
                          reverse=classify(items[::-1], versioned),
                          duplicate=classify(items + items, versioned))
            if not versioned:
                values['validator'] = production[i]
            if expected != r['label']:
                out['disputes'].append(key)
            elif set(values.values()) != {expected}:
                out['errors'].append(key)
            if versioned and expected != 'invalid':
                for fault in FAULTS:
                    if faulty(items, fault) != expected:
                        out['mutant_errors'][fault].append(key)
            outcomes[key] = values
        if not versioned and repeated_clean != 16:
            out['disputes'].append('clean-repeat quota')
        out[arm] = dict(counts=dict(labels), matching_pairs=total[0],
                        conflicting_pairs=total[1], cross_revision_differences=total[2],
                        outcomes=outcomes)
    out['panel'] = 'FAIL' if out['errors'] else 'INCONCLUSIVE' if out['disputes'] else 'PASS'
    out['field_qualification'] = 'NOT ESTABLISHED'
    return out


def main():
    try:
        result = evaluate(read_panel())
    except Exception as error:
        result = dict(panel='INCONCLUSIVE', execution_error=f'{type(error).__name__}: {error}')
    raw = json.dumps(result, sort_keys=True, indent=2) + '\n'
    if len(sys.argv) == 2:
        with Path(sys.argv[1]).open('x') as output:
            output.write(raw)
    else:
        check(raw == (HERE/'first.json').read_text(), 'first-run mismatch')
    print(result['panel'], result.get('execution_error', ''), result.get('errors', []),
          result.get('disputes', []))
    return int(result['panel'] != 'PASS')


if __name__ == '__main__':
    sys.exit(main())
