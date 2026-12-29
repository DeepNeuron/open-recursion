"""Classify statements separately from evidence for their contents."""
from hashlib import sha256
from pathlib import Path
import re
import subprocess

PIN = '62706b06469d6edac13ee187ce202e594c17bbe6'
# Explicit local alias for DeepNeuron/open-recursion. Never strip punctuation.
REPO = 'deepneuron/openrecursion'
ROOT = Path(__file__).resolve().parents[2]


def valid(entry, versioned):
    fields = {'path', 'sha256'}
    if versioned:
        fields.update(('repo', 'revision'))
    if not isinstance(entry, dict) or set(entry) != fields:
        return False
    if not all(isinstance(v, str) and v for v in entry.values()):
        return False
    if not re.fullmatch('[0-9a-f]{64}', entry['sha256']):
        return False
    return not versioned or bool(
        re.fullmatch('[a-z0-9]+/[a-z0-9]+', entry['repo'])
        and re.fullmatch('[0-9a-f]{40}', entry['revision']))


def classify(entries, versioned=True):
    """A revision is an identifier, not a timestamp or proof of ancestry."""
    if not isinstance(entries, list) or not all(valid(x, versioned) for x in entries):
        return 'invalid'
    identities, paths = {}, {}
    changed = False
    for entry in entries:
        key = (entry.get('repo'), entry['path'])
        identity = (*key, entry.get('revision'))
        h = entry['sha256']
        if identities.setdefault(identity, h) != h:
            return 'conflict'
        if paths.setdefault(key, h) != h:
            changed = True
    if not versioned:
        return 'clean'
    return 'change' if changed else 'stable'


def git(*args):
    return subprocess.check_output(['git', '--no-replace-objects', *args], cwd=ROOT)


def tree(revision, *prefixes):
    result = {}
    for row in git('ls-tree', '-rz', revision, '--', *prefixes).split(b'\0'):
        if row:
            meta, path = row.split(b'\t', 1)
            mode, _, oid = meta.split()
            result[path.decode('utf-8', 'surrogateescape')] = (mode, oid.decode())
    return result


def verify_blob(entry):
    """Only the declared local repository, exact commit and regular Git blobs."""
    if not valid(entry, True):
        return 'invalid'
    if entry['repo'] != REPO:
        return 'unknown-repository'
    rev = entry['revision']
    kind = subprocess.run(['git', '--no-replace-objects', 'cat-file', '-t', rev],
                          cwd=ROOT, capture_output=True, check=False)
    if kind.returncode or kind.stdout.strip() != b'commit':
        return 'unresolved-commit'
    item = tree(rev).get(entry['path'])
    if item is None:
        return 'absent'
    mode, oid = item
    if mode not in (b'100644', b'100755'):
        return 'nonregular'
    observed = sha256(git('cat-file', 'blob', oid)).hexdigest()
    return 'match' if entry['sha256'] == observed else 'mismatch'
