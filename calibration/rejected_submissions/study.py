"""PRE-8322. Evidence of a step failure, separate from claims of causation."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from hashlib import sha256
import json
import re

START = datetime(2026, 12, 30, tzinfo=timezone.utc)
END = datetime(2027, 1, 29, tzinfo=timezone.utc)
ANCHOR = 'd16334ac74d7564221a0396cf005fb877db47009'
SHA = r'[0-9a-f]{40}'
PATH = r'results/RES-[0-9]{4}\.yaml'


def moment(s):
    t = datetime.fromisoformat(s)
    if t.tzinfo is None:
        raise ValueError('timestamp needs a time zone')
    return t.astimezone(timezone.utc)


def fingerprint(row):
    return sha256(json.dumps(row, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def excerpt(raw, begin, end):
    """Only canonical public identifiers, counts and a log digest leave memory."""
    lines = raw.decode('utf8', 'replace').lstrip('\ufeff').splitlines()
    checkout, merges, codes, paths = [], [], Counter(), set()
    for line in lines:
        timestamp, _, text = line.partition(' ')
        try:
            t = moment(timestamp)
        except ValueError:
            continue
        if t < begin:
            if re.fullmatch(SHA, text):
                checkout.append(text)
            match = re.fullmatch(r'HEAD is now at [0-9a-f]+ Merge ('+SHA+') into ('+SHA+')', text)
            if match:
                merges.append(list(match.groups()))
        # Actions step metadata has second resolution.
        if begin <= t and int(t.timestamp()) <= int(end.timestamp()):
            match = re.match(r'^\[([A-Z]+)\] ', text)
            if match:
                codes[match[1]] += 1
            match = re.match(r'^\[ARTIFACT\] ('+PATH+'): ', text)
            if match:
                paths.add(match[1])
    return dict(log_sha256=sha256(raw).hexdigest(), codes=dict(codes),
                merge=checkout[0] if len(set(checkout)) == 1 else None,
                checkout=merges[0] if len(merges) == 1 else None, paths=sorted(paths))


def corroborate(row, evidence):
    """Only the tested revision can support a witness. Unknowns stay unknown."""
    log = row.get('log')
    if not log or not log.get('paths'):
        return dict(state='unresolved', reason='no corroborated finding')
    if (row.get('step') != 'failure' or row.get('attempt') != 1
            or row.get('target') != 'main' or not row.get('pr')
            or not re.fullmatch(SHA, row.get('base') or '')
            or not re.fullmatch(SHA, row.get('head') or '')
            or not re.fullmatch(SHA, log.get('merge') or '')
            or log['checkout'] != [row['head'], row['base']]
            or evidence.parents(log['merge']) != [row['base'], row['head']]):
        return dict(state='unresolved', reason='merge join')
    checks = []
    for path in log['paths']:
        if not re.fullmatch(PATH, path):
            raise ValueError('noncanonical finding path')
        head, merged, old = [evidence.blob(s, path)
                             for s in (row['head'], log['merge'], row['base'])]
        test = dict(path=path, head=head, base=old, merge=merged)
        checks.append(test)
        if head is None or head != merged:
            test['state'] = 'integration-or-unresolved'
            continue
        if head == old:
            test['state'] = 'unchanged'
            continue
        if old is not None:
            previous = evidence.classify(path, old)
            test['previous'] = previous
            if previous != 'clean':
                test['state'] = 'inherited-or-unresolved'
                continue
        current = evidence.classify(path, head)
        if current != 'conflict':
            test['state'] = current if current != 'clean' else 'log-disagreement'
            continue
        history = evidence.main_versions(path)
        test['other_main_versions'] = len(history - {head})
        test['state'] = 'visible' if head in history else 'candidate'
    states = {c['state'] for c in checks}
    return dict(state='candidate' if 'candidate' in states else
                'ruled-out' if states <= {'unchanged', 'visible'} else 'unresolved',
                checks=checks)


def bounds(f, k, u):
    if not (0 <= k <= f and 0 <= u <= f-k):
        raise ValueError('invalid denominator')
    return [k/f, (k+u)/f] if f else None


def summarize(rows, *, complete=False, reviews=None):
    """Attestations are sidecars, never inferred from a job or model verdict."""
    reviews = reviews or {}
    unique = {}
    for row in rows:
        run = row['run']
        if run in unique and unique[run] != row:
            raise ValueError('contradictory evidence for one run')
        unique[run] = row
    failures, successes = defaultdict(list), defaultdict(list)
    counts = Counter()
    for r in unique.values():
        if not START <= moment(r['created']) < END:
            counts['outside'] += 1
            continue
        if r.get('target') and r['target'] != 'main':
            counts['other_target'] += 1
            continue
        if (r.get('target') != 'main' or not r.get('pr') or r.get('attempt') != 1
                or not re.fullmatch(SHA, r.get('head') or '')
                or r.get('step') not in ('success', 'failure')):
            counts['unknown'] += 1
            continue
        if r['step'] == 'success':
            successes[r['pr']].append(r)
            counts['other_failure' if r.get('workflow') == 'failure' else 'passed_step'] += 1
        else:
            counts['failed_step'] += 1
            failures[r['pr'], r['head']].append(r)
    heads = []
    for (pr, head), group in sorted(failures.items()):
        labels = []
        for r in group:
            review = reviews.get(str(r['run']), {})
            label = review.get('label')
            if (review.get('digest') != fingerprint(r) or not review.get('reviewer')
                    or not review.get('evidence') or review.get('independent_human') is not True
                    or label not in ('positive', 'negative')
                    or not r.get('log') or r.get('error')
                    or label == 'positive' and r.get('audit', {}).get('state') != 'candidate'
                    or label == 'negative' and r.get('audit', {}).get('state') != 'ruled-out'
                       and not (review.get('verified_other_cause') is True
                                and not r['log'].get('paths')
                                and not r['log'].get('codes', {}).get('ARTIFACT'))):
                label = 'unknown'
            labels.append(label)
        label = ('positive' if 'positive' in labels else 'negative'
                 if all(x == 'negative' for x in labels) else 'unknown')
        start = min(moment(r['created']) for r in group)
        later = sorted({r['head'] for r in successes[pr]
                        if r['head'] != head and moment(r['created']) > start})
        heads.append(dict(pr=pr, head=head, label=label, later_step_pass_heads=later,
                          run_ids=sorted(r['run'] for r in group)))
    f = len(heads)
    k = sum(r['label']=='positive' for r in heads)
    u = sum(r['label']=='unknown' for r in heads)
    decision = ('SUPPORTS' if k else 'REFUTES' if complete and not counts['unknown']
                and f >= 30 and not u else 'INCONCLUSIVE')
    return dict(counts=dict(counts), failed_heads=f, reviewed_positive=k,
                unresolved=u, heads=heads, conditional_bounds=bounds(f,k,u),
                exposure='VACUOUS' if not f else 'OBSERVED', outcome=decision,
                causal_prevention='NOT IDENTIFIED')
