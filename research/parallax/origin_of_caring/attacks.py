"""Exploratory controls and the preregistered negative panels."""
from collections import Counter
from itertools import permutations, product
import json

from process import choose, preview

BEST = (0, 246)
TWIN = (1, 144)
LOCK = (0, 0, 0, 0)


def observe(gate, tick, input_id):
    # gate[tick][input] writes one stable binary commitment. No time costs.
    return gate[tick][input_id]


def gates(channel):
    word = preview(channel, range(4))
    live = (word,)*4
    tape = tuple((v,)*4 for v in word)
    return live, tape


def can_change(gate):
    return all(len({observe(gate, t, x) for x in range(4)}) == 2 for t in range(4))


def trial(rule, channels, default, order, interventional=False, wallet=1):
    # Ordinary observation lets input and replay clock move together.
    # Intervention holds the clock fixed across fresh copies.
    traces = [tuple(observe(g, 0 if interventional else x, x) for x in order)
              for g in channels]
    return choose(*rule, traces, default, wallet)


def confusion():
    out = Counter()
    for channel, order, default in product(range(1, 15), permutations(range(4)), (0, 1)):
        live, tape = gates(channel)
        flat = (LOCK,)*4
        assert can_change(live) and not can_change(tape) and not can_change(flat)
        for rule in (BEST, TWIN):
            real = trial(rule, [live, flat], default, order)
            fake = trial(rule, [tape, flat], default, order)
            assert real == fake
            assert trial(rule, [live, flat], default, order, wallet=0) == (default, 0)
            assert trial(rule, [flat, flat], default, order) == (default, 1)
        out["live_flat_choices"] += 1
        choice, balance = trial(BEST, [live, flat], default, order)
        assert choice == 0
        out["live_kept"] += can_change([live, flat][choice])
        out["tape_kept"] += can_change([tape, flat][choice])
        out["reversed_after_preview_kept"] += can_change([flat, live][choice])
        out["live_flat_paid"] += 1-balance
        # Harder pair: same trace, one genuinely responsive channel.
        for swap in (0, 1):
            pair = [live, tape][::1-2*swap]
            out["matched_trials"] += 1
            for method, do in (("observe", False), ("intervene", True)):
                pick, left = trial(BEST, pair, default, order, do)
                out[method+"_kept"] += can_change(pair[pick])
                out[method+"_paid"] += 1-left
                alt, _ = trial(TWIN, pair, default, order, do)
                out[method+"_twin_kept"] += can_change(pair[alt])
    return out


def selection():
    # The chooser never sees free-default orientation in aggregate.
    # Counterfactually swap the post-choice feeds with a known frequency.
    data = {}
    for depth in range(1, 5):
        counts = Counter()
        for f, k, order, d in product(range(1, 15), (0, 15), permutations(range(4)), (0, 1)):
            traces = [preview(m, order[:depth]) for m in (f, k)]
            pick, left = choose(*BEST, traces, d)
            counts["total"] += 1
            counts["pay"] += 1-left
            counts["kept_stable"] += pick == 0
            counts["kept_swap"] += pick == 1
            counts["default_stable"] += d == 0
            counts["default_swap"] += d == 1
        assert counts["kept_stable"] - counts["default_stable"] == counts["pay"]
        assert counts["kept_swap"] - counts["default_swap"] == -counts["pay"]
        data[depth] = counts
    return data


def blind_controls():
    # A start bias is a design choice. No-feedback and resource controls
    # cover every table, depth and possible ordered pair of preview words.
    tests = 0
    for depth in range(1, 5):
        words = list(product((0, 1), repeat=depth))
        for b, t, default, left, right in product((0, 1), range(256), (0, 1), words, words):
            assert choose(b,t,[left,right],default,0) == (default,0)
            assert choose(b,t,[(),()],default,1) == (default,1)
            tests += 1
    return tests


if __name__ == "__main__":
    print(json.dumps(dict(yoked=confusion(), stability=selection(),
                          denied_and_blind_checks_each=blind_controls()),
                     sort_keys=True, indent=2))
