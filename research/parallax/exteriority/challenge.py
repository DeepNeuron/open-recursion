"""Direct finite oracle. No graph construction, coloring or solver helpers."""

from itertools import combinations, combinations_with_replacement, product

from .checker import discover


def words(alphabet, width):
    return tuple("".join(t) for t in product(alphabet, repeat=width))


def audit():
    # For each row enumerate every compatible full truth table as a bit mask.
    width = 3
    tables = words("01", width)
    rows = words("01?", width)
    allowed = {
        r: sum(1 << j for j, t in enumerate(tables)
               if all(x in ("?", y) for x, y in zip(r, t, strict=True)))
        for r in rows
    }
    cases = 0
    for old in (("000",), ("000", "111"), ("001", "110"), ("001", "010")):
        old_mask = sum(1 << tables.index(t) for t in old)
        # Enumerate extensions in increasing size with no inferred row grouping.
        candidates = [j for j, t in enumerate(tables) if t not in old]
        menus = [(k, old_mask | sum(1 << j for j in js))
                 for k in range(len(candidates) + 1) for js in combinations(candidates, k)]

        # Enumerate all probe labels and all truth tables constant on equal inputs.
        def expressible(labels):
            inputs = [tuple(t[i] for t in old) + (labels[i],) for i in range(width)]
            return sum(1 << j for j, t in enumerate(tables)
                       if len(set(zip(inputs, t, strict=True))) == len(set(inputs)))

        decoders = {labels: expressible(labels)
                    for labels in product(range(width), repeat=width)}
        possibilities = sorted((len(set(key)), mask) for key, mask in decoders.items())
        for data in combinations_with_replacement(rows, 3):
            result = discover(old, data)
            masks = [allowed[r] for r in data]

            def ok(mask):
                return all(mask & r for r in masks)

            minimum = next(n for n, m in menus if ok(m))
            need = next(n for n, m in possibilities if ok(m))
            # Remove each table from the entire universe, one at a time.
            forced = tuple(t for j, t in enumerate(tables)
                           if t not in old and not ok(~(1 << j)))
            proposed = old_mask | sum(1 << tables.index(t) for t in set(result.extra))
            if not (minimum == len(result.extra) and ok(proposed)
                    and forced == result.forced and need == len(set(result.labels))
                    and ok(decoders[result.labels])):
                raise AssertionError((old, data, result, minimum, forced, need))
            cases += 1
    return cases


if __name__ == "__main__":
    print(f"{audit()} records checked by direct enumeration")
