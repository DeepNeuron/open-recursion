"""Supplemental batch control and comparison via the maintainer's slice builder."""
import json
import sys
from itertools import product
from pathlib import Path

from ..comparison import compare as C
from . import extract
from .replay import HERE, capture, digest, graph, require

MIXED = (('ash', 'fir', 'oak', 'pine'), ('cedar', 'lime', 'yew', 'elm'))


def check(folder, packet):
    expected = json.loads((HERE / 'observations.json').read_bytes())['cases']
    mixed = capture(folder, MIXED)
    require(mixed['cases'] == expected, 'batch effect')
    script = packet / 'tools' / 'compare_pilot.py'
    require(digest(script) == 'ad8dc08b6acdb5934309407bce8d9c0244cb8a4078e44d9c07f0c3a4fd4b83b6',
            'wrong Orbit 129 release adapter')
    sys.path.insert(0, str(script.parent))
    import compare_pilot as pilot
    # These globals are normally bound under the packet's __main__ guard.
    pilot.Graph, pilot.Node = C.Graph, C.Node
    direct = {}
    for i in range(len(MIXED)):
        raw = json.loads((folder / f'raw{i}.json').read_bytes())
        ports = json.loads((folder / f'ports{i}.json').read_bytes())
        for case in raw['cases']:
            name = case['label']
            g = ports[name]
            direct[name] = pilot.slices(case['context'], g)[g['root']]
    compact = {n: graph(c['inputs']) for n, c in expected.items()}
    for a, b in product(expected, repeat=2):
        require((C.alignment(direct[a], direct[b]) is None) ==
                (C.alignment(compact[a], compact[b]) is None), 'adapter disagreement')
    print('Mixed batches agree on 8 cases. Both adapters agree on all 64 pairs.')


if __name__ == '__main__':
    ld, packet, dest = (Path(arg).resolve() for arg in sys.argv[1:])
    extract.collect(ld, dest, MIXED)
    check(dest, packet)
