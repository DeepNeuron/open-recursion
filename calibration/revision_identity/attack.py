"""Supplementary tests, never included in the blind denominators."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

import yaml

from .identity import PIN, REPO, classify, git, verify_blob
from .reference import reference

HERE = Path(__file__).resolve().parent
EXECUTIONS = {
    'RES-3103': 'a913fab71a904ab954274db8ef136160dd0ea2db',
    'RES-6811': '6e94c288e8a9b34ade66c142d3c088d46862e944',
    'RES-6812': '6e94c288e8a9b34ade66c142d3c088d46862e944',
}


def enumerate_cases():
    alphabet = [dict(repo=repo, revision=rev*40, path=path, sha256=h*64)
                for repo, rev, path, h in product(('a/b', 'a/c'), 'ab', ('A', 'a'), '01')]
    counts = Counter()
    for length in range(5):
        for word in product(alphabet, repeat=length):
            case = list(word)
            expected = reference(case, True)[0]
            if classify(case) != expected:
                raise ValueError(case)
            counts[expected] += 1
    return dict(counts)


def trace():
    rows = []
    for rid, rev in EXECUTIONS.items():
        record = yaml.safe_load(git('show', f'{PIN}:results/{rid}.yaml'))
        for item in record['reproduction']['artifacts']:
            path = item['path']
            old = dict(item, repo=REPO, revision=rev)
            new = dict(old, revision=PIN, sha256=sha256(git('show', PIN+':'+path)).hexdigest())
            if verify_blob(old) != 'match' or verify_blob(new) != 'match':
                raise ValueError((rid, path))
            same_bytes = old['sha256'] == new['sha256']
            verdict = classify([old, new])
            if verdict != ('stable' if same_bytes else 'change'):
                raise ValueError((rid, path, verdict))
            if not same_bytes:
                # Falsely attributing the later digest to the earlier revision
                # should contradict the original and fail the blob comparison.
                false_claim = dict(new, revision=rev)
                if (classify([old, false_claim]) != 'conflict'
                        or verify_blob(false_claim) != 'mismatch'):
                    raise ValueError('relabelled claim was accepted')
            rows.append(dict(result=rid, earlier=rev, later=PIN, path=path,
                             stated=old['sha256'], measured=new['sha256'], verdict=verdict))
    return rows


if __name__ == '__main__':
    report = dict(exhaustive=enumerate_cases(), historical=trace())
    output = json.dumps(report, indent=2, sort_keys=True) + '\n'
    if len(sys.argv) == 2:
        with Path(sys.argv[1]).open('x') as f:
            f.write(output)
    elif output != (HERE/'supplement.json').read_text():
        raise ValueError('supplementary replay differs')
    print(report['exhaustive'], Counter(r['verdict'] for r in report['historical']))
