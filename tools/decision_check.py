"""Check a monthly settlement schedule separately. Use whole minor currency units."""


def monthly(opening, reserve, rows, expected):
    """Rows are (collected, paid, net financing, closing unrestricted cash)."""
    if type(expected) is not int or expected < 1 or len(rows) != expected:
        raise ValueError("Incomplete forecast")
    if type(opening) is not int or type(reserve) is not int or reserve < 0:
        raise ValueError("Opening and reserve required")
    low = opening - reserve
    first = 0 if low < 0 else None
    cash = opening
    net = 0
    for index, (received, paid, financing, closing) in enumerate(rows, 1):
        if any(type(n) is not int for n in (received, paid, financing, closing)) or min(received, paid) < 0:
            raise ValueError("Invalid or missing monthly input")
        net += received - paid + financing
        cash += received - paid + financing
        if cash != closing:
            raise ValueError(f"Month {index} closing variance {closing - cash}")
        if cash < reserve and first is None:
            first = index
        low = min(low, cash - reserve)
    return net, cash, low, first
