"""python -m pytest tests  で動かす。"""
import sys
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "automata"), str(ROOT / "optimization")]

import dfa  # noqa: E402
import lp2d  # noqa: E402
from itertools import product  # noqa: E402


def strings(alpha, n):
    for k in range(n + 1):
        for t in product(alpha, repeat=k):
            yield "".join(t)


def test_even_ones():
    for s in strings("01", 8):
        assert dfa.EVEN_ONES.accepts(s) == (s.count("1") % 2 == 0)


def test_contains_ab():
    for s in strings("ab", 8):
        assert dfa.CONTAINS_AB.accepts(s) == ("ab" in s)


def test_ends_01():
    for s in strings("01", 8):
        assert dfa.ENDS_01.accepts(s) == s.endswith("01")


def test_div3():
    for s in strings("01", 10):
        assert dfa.DIV3.accepts(s) == (s == "" or int(s, 2) % 3 == 0)


def test_vending():
    for s in strings("5C", 6):
        total = sum(50 if a == "5" else 100 for a in s)
        # 途中で 150 を超えたら戻れない。合計がちょうど 150 なら途中で超えることはない
        assert dfa.VENDING.accepts(s) == (total == 150)


def test_bakery_lp():
    best, val, _ = lp2d.solve(lp2d.BAKERY)
    assert best == (2, 6) and val == 36
    assert lp2d.solve_integer(lp2d.BAKERY) == ((2, 6), 36)


def test_bakery_fractional():
    prob = {"c": (3, 5), "cons": [(1, 2, 14), (3, 1, 18), (1, 1, 14), (-1, 0, 0), (0, -1, 0)]}
    best, val, _ = lp2d.solve(prob)
    assert best == (F(22, 5), F(24, 5)) and val == F(186, 5)   # (4.4, 4.8) → 37.2
    assert lp2d.solve_integer(prob) == ((4, 5), 37)
