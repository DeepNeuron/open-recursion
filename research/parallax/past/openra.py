"""Compare two successful OpenRA #22816 v1 report endpoints, never replay bytes."""
import argparse
from pathlib import Path
import re
import sys


def read(text):
    # Writer subset only. Preserve literal scalar text, including colons and '#'.
    fields, parents = {}, []
    for raw in text.lstrip('\ufeff').splitlines():
        if not raw.strip():
            continue
        match = re.fullmatch(r'(\t*)([A-Za-z0-9_]+): *(.*)', raw)
        if not match:
            raise ValueError(f'unsupported MiniYaml line {raw!r}')
        tabs, key, val = match.groups()
        if len(tabs) > len(parents):
            raise ValueError('indentation jump')
        parents = parents[:len(tabs)]
        path = '.'.join([*parents, key])
        if path in fields:
            raise ValueError(f'duplicate {path}')
        fields[path] = val
        if not val:
            parents.append(key)
    return fields


def endpoint(fields, replay):
    if fields.get('ReportVersion') != '1' or fields.get('Status') != 'Success':
        raise ValueError('require a successful v1 report')
    for key in ('MapUid', 'EngineVersion', 'ModVersion', 'EndReason', 'Language'):
        if not fields.get(key):
            raise ValueError(f'missing {key}')
    if 'Difficulty' not in fields or fields.get('IsGameOver') not in ('True', 'False'):
        raise ValueError('missing difficulty or game-over flag')
    for key in ('Seed', 'WorldTick', 'NetFrame', 'FinalSyncHash', 'LastVerifiedSyncFrame'):
        if not re.fullmatch(r'-?[0-9]+', fields.get(key, '')):
            raise ValueError(f'invalid {key}')
    if int(fields['FinalSyncHash']) == 0:
        raise ValueError('zero can indicate an unavailable hash')
    if min(int(fields[k]) for k in ('WorldTick', 'NetFrame')) <= 0:
        raise ValueError('no progress')
    if replay and (fields['EndReason'] != 'ReplayFinished' or
                   int(fields['LastVerifiedSyncFrame']) <= 0):
        raise ValueError('need finished playback with positive sync evidence')
    players = [k for k in fields if re.fullmatch(r'Players\.\d+', k)]
    if not players:
        raise ValueError('no players')
    for k in players:
        if not fields.get(k+'.InternalName') or not fields.get(k+'.WinState'):
            raise ValueError('incomplete player')
    for key in fields:
        if re.fullmatch(r'Players\.\d+\.Objectives\.\d+', key):
            if any(not fields.get(key+'.'+k) for k in ('Type', 'Required', 'State')):
                raise ValueError('incomplete objective')
    skip = {'LoadSeconds', 'SimSeconds', 'TPS', 'ReplayPath', 'LastVerifiedSyncFrame'}
    return {k: v for k, v in fields.items() if k not in skip}


def compare(left, right, playback=False):
    a, b = endpoint(read(left), False), endpoint(read(right), playback)
    if playback:
        # Only this specific asymmetric stop policy is allowed.
        if a['EndReason'] != 'MaxTicks':
            raise ValueError('expected MaxTicks reference')
        a.pop('EndReason')
        b.pop('EndReason')
    return sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('left', type=Path)
    parser.add_argument('right', type=Path)
    parser.add_argument('--playback', action='store_true',
                        help='MaxTicks reference vs ReplayFinished at the same cut')
    args = parser.parse_args()
    try:
        diff = compare(args.left.read_text('utf8'), args.right.read_text('utf8'), args.playback)
    except (OSError, ValueError) as err:
        print('inconclusive:', err, file=sys.stderr)
        return 2
    print('different: ' + ', '.join(diff) if diff else 'matching report endpoints')
    return int(bool(diff))


if __name__ == '__main__':
    sys.exit(main())
