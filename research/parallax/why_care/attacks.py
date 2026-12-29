"""Independent path expansion and exploratory changes to information flow."""
from fractions import Fraction
from math import factorial, comb
import json

if __package__:
    from .census import graphs, reversal
else:
    from census import graphs, reversal


def lengths(graph):
    # A chain of l distinct vertices is traversed if all l-1 draws
    # match the path and the l ranks are strictly decreasing.
    tail = [Fraction(0)]*8

    def visit(path, mass):
        tail[len(path)] += mass / factorial(len(path))
        peers = graph[path[-1]]
        for j in peers:
            if j not in path:
                visit(path+(j,), mass/len(peers))

    for i in range(6):
        visit((i,), Fraction(1, 6))
    return [tail[n]-tail[n+1] for n in range(1, 7)]


def attacks():
    result = {}
    for name, graph in graphs().items():
        law = lengths(graph)
        # Under E-only contact all ancestors including self must start P.
        low = sum(p*Fraction(comb(3, n), comb(6, n)) for n, p in enumerate(law, 1))
        result[name] = dict(path_length=list(map(str, law)), P_only=str(1-low),
                            E_only=str(low), missing_peer=reversal(graph, received=False),
                            delayed_feedback=reversal(graph, delay=2))
    return result


if __name__ == "__main__":
    print(json.dumps(attacks(), indent=2))
