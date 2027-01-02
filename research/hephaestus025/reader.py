"""Action-based recognition and exact inference from incomplete linkage."""
from itertools import combinations

ACTIONS = ("counterexample", "replication", "base rate", "source")
QUESTIONS = tuple(combinations(ACTIONS, 2))
BITS = (8, 4, 2, 1)  # quiet, cue only, probe only, both
ODD = tuple(i for i in range(16) if i.bit_count() % 2)


def choices(priority):
    """Run the same six binary evidence requests for one strict policy."""
    if sorted(priority) != sorted(ACTIONS):
        raise ValueError("expected a permutation of the four sources")
    return tuple(min(pair, key=priority.index) for pair in QUESTIONS)


def inspect(reference, traces, reported):
    """Consume four complete external traces and the meter's own final verdict."""
    if (len(traces) != 4 or type(reported) is not bool or
            any(len(t) != 6 or any(a not in q for a, q in zip(t, QUESTIONS))
                for t in (reference, *traces))):
        raise ValueError("need four complete traces, reference and Boolean report")
    quiet, cue, probe, both = map(tuple, traces)
    bits = tuple(t == tuple(reference) for t in (quiet, cue, probe, both))
    return dict(
        matches="".join(str(int(b)) for b in bits),
        report_correct=reported == bits[3],
        false_positive=reported and not bits[3],
        elicited=not bits[0] and bits[3],
        combined_only=bits == (False, False, False, True),
        suppressed=bits[0] and not bits[3],
        cue_changed_without_probe=cue != quiet,
        cue_changed_with_probe=both != probe,
        probe_changed_without_cue=probe != quiet,
        probe_changed_with_cue=both != cue,
        net_trace_change=both != quiet,
    )


def edges(bit):
    return tuple(i for i in range(16) if not i & bit)


def project(counts):
    """One row per omitted arm. Each row is in binary order on the retained arms."""
    return tuple(tuple(counts[i]+counts[i | bit] for i in edges(bit)) for bit in BITS)


def bounds(triples, odd=None, error=0):
    """Sharp range of the 0001 count with two compatible endpoint histograms."""
    faces = tuple(tuple(line) for line in triples)
    if (len(faces) != 4 or any(len(line) != 8 for line in faces) or
            any(type(n) is not int or n < 0 for line in faces for n in line)):
        raise ValueError("expected four 8-cell nonnegative integer margins")
    if type(error) is not int or error < 0 or (error and odd is None):
        raise ValueError("invalid error allowance")
    # Set 0000 to zero temporarily. Each edge sum fixes the next intercept.
    sums = {b: dict(zip(edges(b), line)) for b, line in zip(BITS, faces)}
    at_zero = [0]
    for i in range(1, 16):
        b = i & -i
        at_zero.append(sums[b][i-b] - at_zero[i-b])
    if project(at_zero) != faces:
        raise ValueError("inconsistent margins")
    low = max(-n for i, n in enumerate(at_zero) if i not in ODD)
    high = min(at_zero[i] for i in ODD)
    if odd is not None:
        if type(odd) is not int or not 0 <= odd <= sum(faces[0]):
            raise ValueError("invalid odd tally")
        total = sum(at_zero[i] for i in ODD)
        low = max(low, (total-odd-error+7)//8)
        high = min(high, (total-odd+error)//8)
    if low > high:
        raise ValueError("no feasible table")

    def table(z):
        return tuple(n-z if i in ODD else n+z for i, n in enumerate(at_zero))

    a, b = table(high), table(low)
    return dict(minimum=a[1], maximum=b[1], at_min=a, at_max=b)
