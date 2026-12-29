"""Read data by object ID. No checkout, imports or evaluation of PR contents."""
from collections import defaultdict
from functools import lru_cache
import re

from calibration.revision_identity.identity import git, tree
from calibration.revision_identity.observe import assess
from .study import ANCHOR, END, SHA


def commit(sha):
    if not re.fullmatch(SHA, sha):
        raise ValueError('expected full Git ID')
    if git('cat-file', '-t', sha).strip() != b'commit':
        raise ValueError('expected commit')
    return sha


class Evidence:
    def __init__(self, tip, now, root, validator):
        self.root = root
        self.v = validator
        self.schemas = validator.load_schemas(root)
        if git('rev-parse', '--is-shallow-repository').strip() != b'false':
            raise ValueError('shallow history')
        versions = defaultdict(set)
        chain = git('log', '--first-parent', '--reverse', '--format=%H %ct', commit(tip))
        previous = None
        for line in chain.decode().splitlines():
            sha, epoch = line.split()
            t = int(epoch)
            if previous is not None and t < previous or t > now.timestamp():
                raise ValueError('inconsistent time ordering')
            if sha == ANCHOR or previous is not None:
                previous = t
            if t < END.timestamp():
                for path, (mode, oid) in tree(sha, 'results').items():
                    if path.count('/') == 1 and path.endswith('.yaml'):
                        versions[path].add(oid)
        if previous is None:
            raise ValueError('anchor not on main')
        self.versions = versions

    def main_versions(self, path):
        return self.versions.get(path, set())

    def parents(self, sha):
        return git('show', '-s', '--format=%P', commit(sha)).decode().split()

    def blob(self, sha, path):
        info = tree(commit(sha), 'results').get(path)
        if info is None:
            return None
        if info[0] not in (b'100644', b'100755'):
            raise ValueError('nonregular result')
        return info[1]

    @lru_cache(maxsize=512)
    def classify(self, path, oid):
        a = assess(self.v, self.schemas, self.root/'one.yaml', path, git('cat-file', 'blob', oid))
        if 'excluded' in a:
            return 'excluded'
        return 'dispute' if a['disagrees'] else a['candidate']


class RetainedObjects:
    """Look up missing immutable Git objects by ID only, never by branch or PR tip."""
    def __init__(self, local, get):
        self.local = local
        self.get = get
        self.cache = {}

    def object(self, kind, oid):
        if not re.fullmatch(SHA, oid):
            raise ValueError('object ID')
        pair = kind, oid
        if pair not in self.cache:
            obj = self.get(f'git/{kind}/{oid}')
            if obj['sha'] != oid or obj.get('truncated'):
                raise ValueError('incomplete or substituted Git object')
            self.cache[pair] = obj
        return self.cache[pair]

    def parents(self, sha):
        import subprocess
        try:
            return self.local.parents(sha)
        except subprocess.CalledProcessError:
            return [x['sha'] for x in self.object('commits', sha)['parents']]

    def blob(self, sha, path):
        import subprocess
        try:
            return self.local.blob(sha, path)
        except subprocess.CalledProcessError:
            oid = self.object('commits', sha)['tree']['sha']
            parts = path.split('/')
            for i, part in enumerate(parts):
                nodes = [n for n in self.object('trees', oid)['tree'] if n['path'] == part]
                if not nodes:
                    return None
                node, = nodes
                if i+1 == len(parts):
                    if node['mode'] not in ('100644', '100755') or node['type'] != 'blob':
                        raise ValueError('nonregular evidence')
                elif node['type'] != 'tree':
                    raise ValueError('non-tree ancestor')
                oid = node['sha']
                if not re.fullmatch(SHA, oid):
                    raise ValueError('invalid child ID')
            return oid

    def classify(self, path, oid):
        import base64
        from hashlib import sha1
        import subprocess
        try:
            return self.local.classify(path, oid)
        except subprocess.CalledProcessError:
            obj = self.object('blobs', oid)
            if obj['encoding'] != 'base64':
                raise ValueError('unknown blob encoding')
            raw = base64.b64decode(''.join(obj['content'].split()), validate=True)
            if sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest() != oid:
                raise ValueError('Git blob identity mismatch')
            a = assess(self.local.v, self.local.schemas, self.local.root/'one.yaml', path, raw)
            if 'excluded' in a:
                return 'excluded'
            return 'dispute' if a['disagrees'] else a['candidate']

    def main_versions(self, path):
        return self.local.main_versions(path)
