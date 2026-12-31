"""No settings, arithmetic model, hidden position or forecast are inputs here."""


def warning(bits, k, finite_progress):
    """Return the first certificate time on an initial run of moves, or abstain."""
    if type(k) is not int or k <= 0 or type(finite_progress) is not bool:
        raise ValueError("invalid budget or contract")
    if not isinstance(bits, str) or set(bits) - set("01"):
        raise ValueError("invalid observation")
    return k if finite_progress and bits.startswith("1"*k) else None
