"""Post-panel audit of empty supports. Does not change a frozen verdict."""
import json

if __package__:
    from . import verify
else:
    import verify


def check():
    packet = verify.frozen()
    empty_actual = early_strong = full_strong = qualified = 0
    for (archive, _), key in zip(verify.panel(), packet["keys"], strict=True):
        tree = verify.parse(packet["policies"][key]["tree"])
        explain = {w: any(verify.fit(f, archive) for f in verify.language(w))
                   for w in verify.WORLDS}
        for w in verify.WORLDS:
            verdict, log = verify.play(tree, w)
            if not verdict:
                continue
            live = [x for x in verify.WORLDS if all(x[q] == b for q, b in log.items())]
            if not explain[w]:
                empty_actual += 1
            elif not all(explain[x] for x in live):
                qualified += 1
            elif len(live) > 1:
                early_strong += 1
            else:
                full_strong += 1
    return dict(actual_empty=empty_actual, some_other_live_empty=qualified,
                all_live_nonempty_early=early_strong, all_live_nonempty_full=full_strong)


if __name__ == "__main__":
    print(json.dumps(check(), indent=2, sort_keys=True))
