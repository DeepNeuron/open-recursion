"""BM25 on descriptions. No embeddings, external services or mutable index."""
from collections import Counter
from math import log1p
import re


def terms(s):
    return Counter(re.findall(r"[a-z0-9]+", s.lower()))


def retrieve(query, entries, k=5):
    docs = [(item, terms(item["description"])) for item in entries]
    if not docs:
        return []
    n = len(docs)
    average = sum(d.total() for _, d in docs) / n or 1
    weights = {}
    for term in sorted(terms(query)):
        df = sum(term in d for _, d in docs)
        weights[term] = log1p((n - df + 0.5) / (df + 0.5))

    def rank(pair):
        item, d = pair
        denom = 1.2 * (0.25 + 0.75 * d.total() / average)
        value = sum(w * 2.2 * d[t] / (d[t] + denom) for t, w in weights.items())
        return -value, item["id"]

    return [item for item, d in sorted(docs, key=rank) if weights.keys() & d.keys()][:k]
