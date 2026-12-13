"""The parts of the instruments that depend on the contract, for the toy P0. Not part of the benchmark.

Written from toy/contract.md, and hashed before any unit of the toy pool was run against them. One caveat that
the benchmark programs must not share: the author of this file had read the toy's reference program. On a
benchmark program these parts are to be written by someone who has seen the contract and nothing else.

EXAMPLES     D2: inputs with the output the contract requires, worked by hand, in a fixed order.
candidates() D1p: inputs at the edges and inside every class the contract names.
PAIRS        D3: relations between the outputs of two inputs that the contract implies. Each is
             (name, instances(), holds(y1, y2)).
single(x, y) D3: what the contract implies about one output by itself. Costs no execution of its own.
"""
import itertools

EXAMPLES = [
    ((1, 1, 30, 0), "2"),    # distance 0
    ((1, 2, 30, 0), "2"),    # distance 1
    ((1, 3, 30, 0), "3"),    # distance 2
    ((2, 6, 30, 0), "5"),    # distance 4
    ((1, 6, 30, 0), "6"),    # distance 5
    ((6, 1, 30, 0), "6"),    # the zones the other way round
    ((1, 3, 30, 1), "4"),    # peak adds 1 from distance 2
    ((1, 2, 30, 1), "2"),    # and not at distance 1
    ((1, 6, 30, 1), "6"),    # 7 becomes 6
    ((1, 5, 30, 1), "6"),    # 6 stays 6
    ((1, 6, 4, 1), "0"),     # under 5
    ((1, 6, 5, 0), "3"),     # 5 pays half
    ((1, 4, 5, 0), "2"),
    ((1, 3, 15, 0), "2"),    # half of 3, rounded up
    ((1, 3, 16, 0), "3"),    # 16 pays in full
    ((1, 6, 15, 1), "4"),    # half of 7, rounded up, before the limit of 6
    ((1, 6, 65, 0), "3"),    # 65 pays half off peak
    ((1, 3, 65, 0), "1"),    # half of 3, rounded down
    ((1, 3, 64, 0), "3"),    # 64 pays in full
    ((1, 3, 65, 1), "4"),    # no half at peak
    ((1, 6, 99, 1), "6"),
    ((3, 3, 0, 0), "0"),
    ((2, 2, 70, 0), "1"),
    ((4, 2, 10, 1), "2"),    # peak, then half of 4
]

AGES = (0, 4, 5, 15, 16, 64, 65, 99)


def candidates():
    zones = []
    for d in range(6):
        for ab in ((1, 1 + d), (1 + d, 1), (6 - d, 6), (6, 6 - d)):
            if ab not in zones:
                zones.append(ab)
    return [(a, b, age, peak) for (a, b) in zones for age in AGES for peak in (0, 1)]


def _band(age):
    return 0 if age < 5 else 1 if age <= 15 else 2 if age < 65 else 3


def _swap():
    return [((a, b, g, p), (b, a, g, p)) for a in range(1, 7) for b in range(a + 1, 7) for g in range(100) for p in (0, 1)]


def _shift():
    return [((a, b, g, p), (a + 1, b + 1, g, p)) for a in range(1, 6) for b in range(1, 6) for g in range(100) for p in (0, 1)]


def _same_band():
    return [((a, b, g, p), (a, b, g + 1, p)) for a in range(1, 7) for b in range(1, 7) for g in range(99)
            if _band(g) == _band(g + 1) for p in (0, 1)]


def _further():
    return [((a, b, g, p), (a, b + 1, g, p)) for a in range(1, 6) for b in range(a, 6) for g in range(100) for p in (0, 1)]


def _peak():
    return [((a, b, g, 0), (a, b, g, 1)) for a, b, g in itertools.product(range(1, 7), range(1, 7), range(100))]


def _same(y1, y2):
    return y1 == y2


def _no_more(y1, y2):
    return y1.isdigit() and y2.isdigit() and int(y1) <= int(y2)


PAIRS = [
    ("the two zones may be given in either order", _swap, _same),
    ("moving both zones by one changes nothing", _shift, _same),
    ("two ages in the same band pay the same", _same_band, _same),
    ("a longer journey never costs less", _further, _no_more),
    ("off peak never costs more than peak", _peak, _no_more),
]


def single(x, y):
    """True if the output could be right as far as the contract says of one output alone."""
    if y not in ("0", "1", "2", "3", "4", "5", "6"):
        return False
    return (y == "0") == (x[2] < 5)
