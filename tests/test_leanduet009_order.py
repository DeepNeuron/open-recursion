"""Extra comparisons using the registered weights, outside the primary analysis."""
from itertools import permutations
from pathlib import Path
import runpy

order = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                           'research/leanduet009/affinity/order.py'))


def test_graph_keeps_endpoints_but_forgets_order_and_names():
    word = (0, 1, 0, 2, 1, 2, 3, 3)
    other = (0, 2, 1, 0, 1, 2, 3, 3)
    graph = order['graph']
    assert graph(word) == graph(other)
    assert order['pairs'](word) != order['pairs'](other)
    for p in permutations(range(4)):
        assert graph(tuple(p[i] for i in word)) == graph(word)


def test_representation_cost():
    assert order['compare']() == {
        'inventory': {'classes': 1, 'accuracy': '1/2'},
        'motif_counts': {'classes': 28, 'accuracy': '13163/22050'},
        'final_graph': {'classes': 61, 'accuracy': '29147/44100'},
        'ordered': {'classes': 105, 'accuracy': '11/14'},
    }
