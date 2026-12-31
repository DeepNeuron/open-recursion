"""Post-registration illustration. Count labelled five-state tables two ways."""
from itertools import product
from math import factorial


def survivors(k):
    # Direct simulation, with state zero fixed as the reset.
    counts = [0]*(k+1)
    for transitions in product(range(k), repeat=k):
        for bits in range(1 << k):
            state = 0
            counts[0] += 1
            for j in range(1, k+1):
                if not bits & (1 << state):
                    break
                counts[j] += 1
                state = transitions[state]
    # If the first zero is at step j+1, j+1 distinct states form the path.
    # Order the j fresh states. The remaining transitions and outputs are free.
    exact = [(2*k)**k]
    for j in range(k):
        paths = factorial(k-1)//factorial(k-1-j)
        exact.append(exact[-1] - paths * k**(k-j) * 2**(k-1-j))
    if counts != exact:
        raise ValueError("simulation and path count disagree")
    return counts


if __name__ == "__main__":
    print(survivors(5))
