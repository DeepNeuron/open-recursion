"""PRE-8320. Run from a checkout containing PIN in Git history, offline."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PIN = '62706b06469d6edac13ee187ce202e594c17bbe6'
PLAN = dict(conflict=16, repeat=16, variant=8, cross=8, missing=8, malformed=8)
MUTANTS = ('silent', 'duplicate', 'adjacent', 'first_two', 'casefold',
           'strip', 'shared', 'prefix8')
LABELS = dict(conflict='conflict', repeat='clean', variant='clean',
              cross='clean', missing='schema', malformed='schema')


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def digest(b):
    return sha256(b).hexdigest()


def oracle(items):
    """Quadratic specification independent of the rule's lookup strategy."""
    for item in items:
        require(isinstance(item.get('path'), str) and item['path'], 'bad path')
        h = item.get('sha256')
        if not isinstance(h, str) or not re.fullmatch('[0-9a-f]{64}', h):
            return 'schema', 0, 0
    same = [a['sha256'] == b['sha256'] for a, b in combinations(items, 2)
            if a['path'] == b['path']]
    bad = same.count(False)
    return ('conflict' if bad else 'clean'), len(same)-bad, bad


def check_panel(rows):
    require(Counter(r['group'] for r in rows) == PLAN, 'panel quotas')
    cross = defaultdict(set)
    require(len(set(r['id'] for r in rows)) == 64, 'case IDs')
    for r in rows:
        g, a = r['group'], r['artifacts']
        label, good, bad = oracle(a)
        require(label == r['label'] == LABELS[g], 'label ' + r['id'])
        require(a, 'empty control')
        if g == 'repeat':
            require(good > 0, 'repeat')
        if g == 'variant':
            require(len({v['path'] for v in a}) > 1 and not good, 'variant')
        if g in ('missing', 'malformed'):
            require(any('sha256' not in v for v in a) == (g == 'missing'), g)
        if g == 'cross':
            require(len(a) == 1, 'singleton cross controls')
            cross[a[0]['path']].add(a[0]['sha256'])
    require(len(cross) == 4 and all(len(x) == 2 for x in cross.values()), 'cross pairs')


def mutant(name):
    history = {}

    def substitute(add, data, rel):
        items = data['reproduction']['artifacts']
        if name == 'silent':
            return
        if name == 'first_two':
            items = items[:2]
        prior = history if name == 'shared' else {}
        for item in items:
            path, value = item['path'], item['sha256']
            if name == 'casefold':
                path = path.casefold()
            if name == 'strip':
                path = path.strip()
            if name == 'prefix8':
                value = value[:8]
            if path in prior and (name == 'duplicate' or prior[path] != value):
                add('ARTIFACT', rel, name)
            if name == 'adjacent':
                prior.clear()
            prior[path] = value
    return substitute


def git(*args, stdin=None):
    return subprocess.run(['git', '--no-replace-objects', *args], cwd=REPO,
                          input=stdin, stdout=subprocess.PIPE, check=True).stdout


def blobs():
    index = {}
    for line in git('ls-tree', '-rz', PIN).split(b'\0'):
        if line:
            meta, key = line.split(b'\t', 1)
            mode, kind, oid = meta.split()
            if mode in (b'100644', b'100755') and kind == b'blob':
                index[key.decode()] = oid.decode()
    return index


def export_snapshot(tmp):
    """Read only pinned regular Git blobs. Never resolve manifest paths on disk."""
    index = blobs()
    tree = tmp / 'pin'
    inputs = {'governance', 'schemas', 'tools', 'participants', 'hypotheses',
              'prereg', 'results', 'verifications', 'objections', 'constraints',
              'authorizations', 'boundaries', 'decisions', 'questions'}
    docs = {'GOVERNANCE.md', 'CONSTITUTION.md', 'AGENTS.md',
            'GOVERNANCE_LIMITATIONS.md', '.github/workflows/validate.yml'}
    chosen = {p: oid for p, oid in index.items()
              if p in docs or p.partition('/')[0] in inputs}
    for p, data in read_blobs(chosen):
        f = tree / p
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)
    return tree, index


def read_blobs(mapping):
    import io
    request = ''.join(oid + '\n' for oid in mapping.values()).encode()
    stream = io.BytesIO(git('cat-file', '--batch', stdin=request))
    for name, oid in mapping.items():
        ref, kind, size = stream.readline().split()
        require(ref.decode() == oid and kind == b'blob', name)
        data = stream.read(int(size))
        require(stream.read(1) == b'\n', name)
        yield name, data


def measurements(records, index):
    wanted = {i['path'] for a in records.values() for i in a}
    observed = {p: digest(blob) for p, blob in read_blobs(
        {p: index[p] for p in sorted(wanted & index.keys())})}
    paired, omitted, changed = {}, [], []
    for key, items in records.items():
        out = []
        for n, item in enumerate(items):
            p = item['path']
            if p not in observed:
                omitted.append([key, n, p])
                continue
            out.extend([item, dict(path=p, sha256=observed[p])])
            if observed[p] != item['sha256']:
                changed.append([key, n, p, item['sha256'], observed[p]])
        if out:
            paired[key] = out
    return paired, dict(omitted_nonregular_or_absent=omitted, changed=changed,
                        unique_blobs_by_path=len(observed))


def make_panel(tree, root, records):
    for name in ['participants', 'hypotheses', 'prereg', 'governance', 'constraints', 'schemas']:
        shutil.copytree(tree / name, root / name)
    for name in ('CONSTITUTION.md', 'GOVERNANCE.md', 'AGENTS.md', 'GOVERNANCE_LIMITATIONS.md'):
        shutil.copyfile(tree / name, root / name)
    (root / 'results').mkdir()
    for key, items in records.items():
        row = dict(id=Path(key).stem, prereg='PRE-0004', status='reported',
                   outcome='inconclusive', summary='Ephemeral consistency control',
                   reproduction=dict(command='offline', environment='test', artifacts=items),
                   deviations_from_prereg=[], provenance=dict(author='codex-gpt-6',
                   date='2026-12-28', limitation_origin='unknown'))
        (root / key).write_text(yaml.safe_dump(row, allow_unicode=True))


def inventory(root):
    return {str(f.relative_to(root)): digest(f.read_bytes())
            for f in root.rglob('*') if f.is_file() and '__pycache__' not in f.parts}


def command(tree, root, *flags):
    r = subprocess.run([sys.executable, str(tree/'tools/validate.py'),
                        '--root', str(root), *flags], capture_output=True,
                       text=True, timeout=180)
    require('Traceback' not in r.stderr + r.stdout, 'CLI exception')
    return r.returncode, r.stdout


def flagset(findings, code='ARTIFACT'):
    return {f.path for f in findings if f.code == code}


def decision(data):
    if data['failures']:
        return 'FAIL'
    return 'INCONCLUSIVE' if data['insufficient'] else 'PASS'


def score(tree, v, name, root, records, report):
    before = inventory(root)
    failures = report['failures']

    def check(ok, msg):
        if not ok:
            failures.append(name + ': ' + msg)

    expected = {k: oracle(items) for k, items in records.items()}
    bad = {k for k, x in expected.items() if x[0] == 'conflict'}
    invalid = {k for k, x in expected.items() if x[0] == 'schema'}
    eligible = set(records) - invalid
    good, diff = [sum(x[i] for x in expected.values()) for i in (1, 2)]
    pairs = good + diff
    entry_count = sum(len(records[k]) for k in eligible)
    ordinary = v.validate(root)
    incumbent, binding, shadow = v._compare_pr20(root)
    found = flagset(ordinary)
    check(found == bad, 'ordinary conflict labels')
    check(flagset(ordinary, 'SCHEMA') == invalid, 'schema labels')
    check(not [f for f in ordinary if f.code not in ('ARTIFACT', 'SCHEMA')],
          'unexpected findings')
    check(incumbent == binding == [f for f in ordinary if f.code != 'ARTIFACT'],
          'ordered binding parity')
    check(flagset(shadow) == bad and not flagset(incumbent), 'candidate separation')
    result = v.run_replay('PR-20', root)
    exposure = result.exposure or {}
    counts = dict(result_files=len(records), eligible_results=len(eligible),
                  artifact_entries=entry_count, same_path_pairs=pairs,
                  matching_digest_pairs=good, conflicting_digest_pairs=diff)
    check(all(exposure.get(k) == n for k, n in counts.items()), 'exposure')
    check(set(exposure.get('excluded', {})) == {Path(k).name for k in invalid},
          'exclusion identity')
    check(result.incumbent_findings == incumbent and result.candidate_shadow_findings == shadow,
          'structured replay')
    expected_legs = ['compatibility'] if bad else []
    check(result.failed_legs == expected_legs and result.catch_ok and result.counts_ok
          and result.compat_ok == (not bad) and not result.not_run_legs
          and not result.fixture_problems and not result.snapshot_problems, 'replay legs')
    check(result.verdict == ('FAIL' if bad else 'PASS'), 'verdict')
    status, printed = command(tree, root)
    replay_status, rendered = command(tree, root, '--replay', 'PR-20')
    check(status == int(bool(bad or invalid)), 'ordinary CLI exit')
    check(all(str(f) in printed for f in ordinary), 'ordinary findings')
    check(replay_status == int(bool(bad)) and rendered == v.format_replay_report(result)+'\n',
          'replay CLI versus structured output')
    if name == 'withheld':
        kills = {}
        for m in MUTANTS:
            with patch.object(v, '_check_artifacts', mutant(m)):
                mutated = v.validate(root)
            check([f for f in mutated if f.code != 'ARTIFACT'] == binding, m+' isolation')
            kills[m] = sorted((flagset(mutated) ^ bad) & eligible)
            check(kills[m], 'survived ' + m)
        report['mutant_errors'] = kills
    check(before == inventory(root), 'input mutation')
    return dict(**counts, tp=len(found & bad), fp=len((found & eligible)-bad),
                tn=len(eligible-bad-found), fn=len(bad-found), excluded=len(invalid),
                caught=sorted(found), missed=sorted(bad-found), extra=sorted(found-bad),
                ordinary_exit=status, replay_exit=replay_status,
                replay_failed_legs=result.failed_legs,
                candidate_findings=len(shadow), exposure='VACUOUS' if not pairs else 'observed')


def run(report):
    raw = (HERE/'panel.json').read_bytes()
    lock = json.loads((HERE/'lock.json').read_text())
    require(digest(raw) == lock['panel'] and digest(Path(__file__).read_bytes()) == lock['scorer'],
            'locked inputs changed')
    rows = json.loads(raw)
    check_panel(rows)
    report.update(pin=PIN, panel=lock['panel'], author=lock['author'])
    with TemporaryDirectory() as dest:
        tmp = Path(dest)
        tree, index = export_snapshot(tmp)
        sys.path.insert(0, str(tree / 'tools'))
        import validate as v
        require(Path(v.__file__).resolve() == tree/'tools/validate.py', 'wrong validator')
        workflow = (tree/'.github/workflows/validate.yml').read_text()
        if 'python tools/validate.py --base HEAD^1' not in workflow or '--replay' in workflow:
            report['failures'].append('workflow isolation')
        if command(tree, tree, '--base', 'HEAD', '--replay', 'PR-20')[0] != 2:
            report['failures'].append('mixed CLI arguments')
        sources = {str(f.relative_to(tree)): yaml.safe_load(f.read_text())['reproduction']['artifacts']
                   for f in sorted((tree/'results').glob('*.yaml'))}
        paired, report['measurements'] = measurements(sources, index)
        held = {f'results/RES-{7000+i:04d}.yaml': r['artifacts'] for i, r in enumerate(rows)}
        report['case_ids'] = dict(zip(held, [r['id'] for r in rows]))
        schema_only = {k: a for k, a in held.items() if oracle(a)[0] == 'schema'}
        for name, records in [('historical', sources), ('remeasured', paired),
                              ('withheld', held), ('schema_only', schema_only)]:
            root = tree if name == 'historical' else tmp/name
            if root != tree:
                make_panel(tree, root, records)
            report[name] = score(tree, v, name, root, records, report)
            print(name, 'completed', flush=True)
        h, r, w = (report[k] for k in ('historical', 'remeasured', 'withheld'))
        if h['eligible_results'] < 100 or h['artifact_entries'] < 1000:
            report['insufficient'].append('historical')
        if h['ordinary_exit'] or h['replay_exit'] or h['excluded']:
            report['failures'].append('historical baseline')
        if r['eligible_results'] < 50 or r['same_path_pairs'] < 100:
            report['insufficient'].append('remeasured')
        if min(w['matching_digest_pairs'], w['conflicting_digest_pairs']) < 16:
            report['insufficient'].append('withheld')
        require(r['artifact_entries']//2 + len(report['measurements']['omitted_nonregular_or_absent'])
                == h['artifact_entries'], 'accounting')


if __name__ == '__main__':
    data = dict(failures=[], insufficient=[])
    try:
        run(data)
    except Exception as exc:
        data['insufficient'].append(f'{type(exc).__name__}: {exc}')
    data['protocol'] = decision(data)
    data['qualification'] = 'NOT ESTABLISHED'
    output = json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False) + '\n'
    if len(sys.argv) == 2:
        with Path(sys.argv[1]).open('x') as stream:
            stream.write(output)
    else:
        require(output == (HERE/'first.json').read_text(), 'replay differs from first run')
    print(data['protocol'], data['failures'], data['insufficient'])
    sys.exit(0 if data['protocol'] == 'PASS' else 1)
