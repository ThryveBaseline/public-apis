"""The toy P0 for testing pool.py. Not part of the benchmark."""
import itertools
import os

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = "P0 FARE (toy)"
SOURCE = os.path.join(HERE, "p0_ref.py")
FUNC = "fare"


def domain():
    return list(itertools.product(range(1, 7), range(1, 7), range(100), (0, 1)))


def truth():
    """A toy takes its table from its own reference. A benchmark program never does."""
    space = {}
    exec(compile(open(SOURCE, encoding="utf-8").read(), SOURCE, "exec"), space)
    return [space[FUNC](*x) for x in domain()]
