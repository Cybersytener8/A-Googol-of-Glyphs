"""Penultimate subdivision for the general Gray layout, at area 10,000."""
from old import Level


def compact_run(pool):
    """Take eight increasing copies with every successive gap at most 26."""
    run = []
    for i in pool:
        if run and i - run[-1] > 26:
            run.clear()
        run.append(i)
        if len(run) == 8:
            return run
    raise AssertionError("copy pool violates the penultimate-level bounds")


class Compact(Level):
    def __init__(self, n, w, starts, lines):
        if w != 10000:
            raise ValueError("compact rule requires a 100 by 100 square")
        super().__init__(n, w, starts, lines)

    def choose_side(self, color, pool):
        # Rounds 9 through 12 are reservations. They are unnecessary here.
        if 9 <= color < 13:
            return []
        return compact_run(pool)

    def choose_exterior(self, pool):
        return compact_run(pool)
