"""Post hoc provenance check on the nine differences. Requires full Git history."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess

import yaml

HERE = Path(__file__).resolve().parent
FIRST = json.loads((HERE / 'first.json').read_text())
MATH = 'a913fab71a904ab954274db8ef136160dd0ea2db'
REPLAY = '6e94c288e8a9b34ade66c142d3c088d46862e944'
CORRECTION = 'c02d7e33f1b3e16e3b2fabe1c617dce2cabc87b7'
# RES-6812 explicitly names the earlier execution, recorded after correction.
REVISIONS = {'RES-3103': (MATH, MATH), 'RES-6811': (REPLAY, REPLAY),
             'RES-6812': (CORRECTION, REPLAY)}


def git(*args):
    return subprocess.check_output(['git', '--no-replace-objects', *args])


def trace():
    paths = set()
    for record, slot, path, stated, measured in FIRST['measurements']['changed']:
        rid = Path(record).stem
        added, execution = REVISIONS[rid]
        entry = f'{record} [{slot}] {path}'
        first = git('log', '--diff-filter=A', '--format=%H', FIRST['pin'], '--', record)
        if first.decode().splitlines() != [added]:
            raise ValueError('check introduction in a full clone: ' + entry)
        row = yaml.safe_load(git('show', f'{added}:{record}'))
        if row['reproduction']['artifacts'][slot] != {'path': path, 'sha256': stated}:
            raise ValueError('manifest changed: ' + entry)
        if rid == 'RES-6812' and execution not in row['reproduction']['command']:
            raise ValueError('missing execution reference')
        git('merge-base', '--is-ancestor', execution, FIRST['pin'])
        for rev, expected in [(execution, stated), (FIRST['pin'], measured)]:
            if sha256(git('show', f'{rev}:{path}')).hexdigest() != expected:
                raise ValueError(entry)
        if stated == measured:
            raise ValueError('no difference: ' + entry)
        paths.add(path)
        print(rid, execution[:8], path)
    print(len(FIRST['measurements']['changed']), 'entries across', len(paths), 'paths verified')


if __name__ == '__main__':
    trace()
