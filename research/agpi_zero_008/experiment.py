"""Exhaustive ceiling, capacity frontier and staged replay."""
import json
from collections import Counter
from functools import lru_cache

from consolidate import ALL, ALIGN, WORDS, capture, consolidate, groups, programs


def search():
    hist = Counter()
    alignment_hist = Counter()
    options = [[] for _ in WORDS]
    for cell in range(1, ALL+1):
        table = programs(cell)
        size = cell.bit_count()
        if len(table) == (1 << size):
            hist[size] += 1
        if all((g & cell) in table for g in ALIGN):
            alignment_hist[size] += 1
            first = (cell & -cell).bit_length()-1
            options[first].append((cell, len(table)))
    largest = max(alignment_hist)

    @lru_cache(None)
    def best(rest, count):
        if not count:
            return (0, ()) if rest else (1, ())
        if not count <= rest.bit_count() <= largest*count:
            return 0, ()
        first = (rest & -rest).bit_length()-1
        top, witness = 0, ()
        for cell, value in options[first]:
            if cell & rest != cell:
                continue
            other, parts = best(rest ^ cell, count-1)
            if value*other > top:
                top, witness = value*other, (cell,)+parts
        return top, witness

    return dict(universal=hist, alignment=alignment_hist,
                frontier={k: best(ALL,k) for k in (4,5,6)})


def replay(cells):
    # Compiled bit vectors for the actual unary programs selected per cell.
    tables = [programs(cell) for cell in cells]
    covered = flipped_errors = 0
    for goal in range(ALL+1):
        choices = [table.get(cell & goal) for table,cell in zip(tables,cells)]
        if None in choices:
            continue
        covered += 1
        for cell, (query, invert) in zip(cells,choices):
            for i,w in enumerate(WORDS):
                if cell >> i & 1:
                    y = (w[query-1] if query else 0) ^ invert
                    if y != goal >> i & 1:
                        raise ValueError("wrong output")
                    # Reversing a read flips exactly the nonconstant programs.
                    flipped_errors += int(query != 0)
    return dict(cells=cells, covered=covered, reversed_errors=flipped_errors,
                tested=covered*16, alignments=sum(
                    all(g & c in t for c,t in zip(cells,tables)) for g in ALIGN))


def measure():
    old = groups(lambda w: consolidate(capture(w),False))
    full = groups(lambda w: consolidate(capture(w),True))
    live = groups(capture)
    result = search()
    result["old"] = replay(old)
    result["broad"] = replay(full)
    result["temporary"] = replay(live)
    result["surprise"] = [i for i in range(16) if all(
        (1 << i) & cell in programs(cell) for cell in old)]
    # Can the stipulated broad label be recovered once the trace is gone?
    result["late_options"] = {i:sorted({consolidate(capture(w),True)
        for w in WORDS if capture(w)[0]==i}) for i in range(4)}
    # A read selected before the goal must separate all rows within each label.
    result["early"] = replay(groups(lambda w: w[:3]))
    return result


if __name__ == "__main__":
    print(json.dumps(measure(), sort_keys=True, indent=2))
