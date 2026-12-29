"""Supplementary synthetic controls. No field observations."""
from collections import Counter
from itertools import product
from pathlib import Path
import json
import sys
import yaml

from calibration.revision_identity.frozen import validator
from calibration.revision_identity.identity import git, tree, PIN
from .study import bounds, corroborate, START

BASE, HEAD, MERGE = ('1'*40, '2'*40, '3'*40)
PATH = 'results/RES-7220.yaml'


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def intervention():
    """Only toggle the ARTIFACT comparison. Use lists of actual findings."""
    with validator() as (root, v):
        for key, (mode, oid) in tree(PIN, 'governance', 'participants', 'constraints',
                                    'hypotheses', 'prereg', *v.CLASSED_DOCS).items():
            require(mode in (b'100644', b'100755'), key)
            p = root/key
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(git('cat-file', 'blob', oid))
        (root/'results').mkdir()
        record = dict(id='RES-7220', prereg='PRE-0004', status='reported',
                      outcome='inconclusive', summary='Synthetic validation control',
                      deviations_from_prereg=[], reproduction=dict(
                          command='offline', environment='test', artifacts=[]),
                      provenance=dict(author='codex-gpt-6', date='2026-12-28',
                                      limitation_origin='unknown'))
        rows = []
        for pattern, unrelated in product(('same', 'different', 'invalid'), (False, True)):
            h = dict(same='a'*64, different='b'*64, invalid='?')[pattern]
            record['reproduction']['artifacts'] = [
                dict(path='table', sha256='a'*64), dict(path='table', sha256=h)]
            record['prereg'] = 'PRE-9998' if unrelated else 'PRE-0004'
            (root/PATH).write_text(yaml.safe_dump(record))
            off = v._validate(root, None, before_pr20=True)
            on = v.validate(root)
            require(off == [f for f in on if f.code != 'ARTIFACT'], 'other findings changed')
            require(bool(off) == (unrelated or pattern == 'invalid'), 'incumbent')
            require(bool(on) == (unrelated or pattern != 'same'), 'binding')
            require(any(f.code == 'ARTIFACT' for f in on) == (pattern == 'different'),
                    'schema or conflict')
            rows.append(dict(pair=pattern, other_error=unrelated, off=[f.code for f in off],
                             on=[f.code for f in on], flips=bool(off) != bool(on)))
        return rows


def synthetic_row():
    return dict(run=1, pr=1, created=START.isoformat(), target='main', head=HEAD,
                base=BASE, attempt=1, step='failure', workflow='failure',
                log=dict(paths=[PATH], checkout=[HEAD, BASE], merge=MERGE,
                         codes={'ARTIFACT': 1}))


class World:
    def __init__(self, inherited, integration, visible, eligible, matching):
        self.inherited = inherited
        self.integration = integration
        self.visible = visible
        self.eligible = eligible
        self.matching = matching

    def parents(self, _):
        return [BASE, HEAD] if self.matching else [HEAD, BASE]

    def blob(self, sha, path):
        return {BASE: 'original' if self.inherited else None, HEAD: 'submitted',
                MERGE: 'other' if self.integration else 'submitted'}[sha]

    def classify(self, path, oid):
        return 'conflict' if self.eligible else 'excluded'

    def main_versions(self, path):
        return {'submitted'} if self.visible else {'later fix'}


def attack():
    states, errors = Counter(), []
    for bits in product((False, True), repeat=8):
        inherited, integration, visible, eligible, matching, passed, retry, omitted = bits
        row = synthetic_row()
        if passed:
            row['step'] = 'success'
        if retry:
            row['attempt'] = 2
        if omitted:
            row.pop('log')
        result = corroborate(row, World(*bits[:5]))
        states[result['state']] += 1
        expected = bits == (False, False, False, True, True, False, False, False)
        if (result['state'] == 'candidate') != expected:
            errors.append(bits)
    require(not errors, errors)
    # Explicitly construct every completion rather than reusing the bound formula.
    checked, assignments = 0, 0
    for n in range(1, 11):
        for k in range(n+1):
            for u in range(n-k+1):
                rates = [(k+sum(word))/n for word in product((0, 1), repeat=u)]
                require(bounds(n,k,u) == [min(rates), max(rates)], 'bound mismatch')
                checked += 1
                assignments += len(rates)
    require(bounds(0,0,0) is None, 'vacuous rate')
    worlds = []
    for would_merge in (False, True):
        # Both worlds have an enforced veto and the same submitted conflict.
        # Only willingness to merge in the absence of the rule differs.
        observed = dict(record_failure=True, identical_on_main=False)
        worlds.append(dict(observed=observed, merge_without_rule=would_merge,
                           prevented=int(would_merge)))
    require(worlds[0]['observed'] == worlds[1]['observed'] and
            worlds[0]['prevented'] != worlds[1]['prevented'], 'causal witness')
    return dict(attribution=dict(states), bounds_checked=checked,
                completions=assignments, counterfactuals=worlds, intervention=intervention())


if __name__ == '__main__':
    data = attack()
    raw = json.dumps(data, indent=2, sort_keys=True)+'\n'
    if len(sys.argv) == 2:
        with Path(sys.argv[1]).open('x') as out:
            out.write(raw)
    else:
        require(raw == Path(__file__).with_name('controls.json').read_text(), 'changed controls')
    print(raw)
