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


import simplex  # noqa: E402


def test_simplex_examples():
    s, v, x, path = simplex.simplex(*simplex.EXAMPLES["パン屋"])
    assert (s, v, x) == ("optimal", 36, [2, 6]) and path == [[0, 0], [0, 7], [2, 6]]
    s, v, x, _ = simplex.simplex(*simplex.EXAMPLES["変数 3 つ"])
    assert (s, v, x) == ("optimal", 13, [2, 0, 1])
    s, v, x, _ = simplex.simplex(*simplex.EXAMPLES["作業時間に余裕（答えが分数）"])
    assert (s, v, x) == ("optimal", F(186, 5), [F(22, 5), F(24, 5)])
    assert simplex.simplex(*simplex.EXAMPLES["上限なし"])[0] == "unbounded"


def test_simplex_matches_vertex_enumeration():
    # 2 変数の問題をいくつか作って、角を全部調べる lp2d と同じ最大値になるか
    import random
    rnd = random.Random(1)
    for _ in range(200):
        c = [rnd.randint(0, 9), rnd.randint(0, 9)]
        A = [[rnd.randint(1, 6), rnd.randint(1, 6)] for _ in range(rnd.randint(1, 4))]
        b = [rnd.randint(0, 30) for _ in A]
        s, v, _, _ = simplex.simplex(c, A, b)
        cons = [(a[0], a[1], r) for a, r in zip(A, b)] + [(-1, 0, 0), (0, -1, 0)]
        _, v2, _ = lp2d.solve({"c": tuple(c), "cons": cons})
        assert s == "optimal" and v == v2


import dijkstra  # noqa: E402


def test_dijkstra_home_to_mountain():
    dist, prev = dijkstra.dijkstra(len(dijkstra.TOWNS), dijkstra.ROADS, 0)
    assert dist[8] == 17 and dijkstra.route(prev, 8) == [0, 2, 5, 7, 8]


def test_dijkstra_matches_floyd_warshall():
    import random
    rnd = random.Random(2)
    n = len(dijkstra.TOWNS)
    for _ in range(100):
        roads = [(a, b, rnd.randint(0, 9)) for a, b, _ in dijkstra.ROADS]
        D = [[0 if i == j else float("inf") for j in range(n)] for i in range(n)]
        for a, b, w in roads:
            D[a][b] = min(D[a][b], w); D[b][a] = min(D[b][a], w)
        for m in range(n):
            for i in range(n):
                for j in range(n):
                    D[i][j] = min(D[i][j], D[i][m] + D[m][j])
        for s in range(n):
            assert dijkstra.dijkstra(n, roads, s)[0] == D[s]


import knapsack  # noqa: E402


def test_knapsack_matches_brute_force():
    from itertools import combinations
    import random
    rnd = random.Random(3)
    cases = [(knapsack.ITEMS, c) for c in range(0, 16)]
    for _ in range(100):
        items = [(str(i), rnd.randint(1, 8), rnd.randint(0, 15)) for i in range(rnd.randint(1, 7))]
        cases.append((items, rnd.randint(0, 20)))
    for items, cap in cases:
        brute = max(sum(v for _, _, v in c) for r in range(len(items) + 1)
                    for c in combinations(items, r) if sum(w for _, w, _ in c) <= cap)
        best, chosen, _ = knapsack.knapsack(items, cap)
        assert best == brute
        assert sum(items[i][1] for i in chosen) <= cap and sum(items[i][2] for i in chosen) == best


def test_knapsack_greedy_loses_at_10():
    assert knapsack.knapsack(knapsack.ITEMS, 10)[0] == 20
    assert knapsack.greedy(knapsack.ITEMS, 10)[0] == 19


# ---- NFA・正規表現（automata/nfa.py） ----
import itertools as _it  # noqa: E402
import random as _rnd  # noqa: E402
import re as _re  # noqa: E402

import nfa  # noqa: E402
import maxflow  # noqa: E402

REGEXES = ["(a|b)*abb", "a*b*", "(ab|a)(bc|c)", "a?", "(a|)b", "(a*)*", "(a|b)*a(a|b)(a|b)", "a+b+", "(ab)*|c", "((a|b)(a|b))*", "a(b|c)*a", "(0|1(01*0)*1)*"]


def test_glushkov_matches_python_re():
    for r in REGEXES:
        n = nfa.glushkov(r)
        alpha = sorted(set(c for c in r if c.isalnum()))
        states, delta, acc = nfa.subset_construction(n)
        for s in strings(alpha, 7):
            want = _re.fullmatch(r, s) is not None
            assert n.accepts(s) == want, (r, s)
            S = frozenset(n.start)
            for a in s:
                S = delta[(S, a)]
            assert (S in acc) == want, (r, s)


def test_third_from_end_blowup():
    states, _, _ = nfa.subset_construction(nfa.THIRD_FROM_END)
    assert len(states) == 8
    for s in strings("01", 9):
        assert nfa.THIRD_FROM_END.accepts(s) == (len(s) >= 3 and s[-3] == "1")


# ---- 最大流・マッチング（optimization/maxflow.py） ----

def _min_cut_brute(edges, s, t):
    inner = sorted({x for a, b, _ in edges for x in (a, b)} - {s, t})
    best = None
    for k in range(len(inner) + 1):
        for sub in _it.combinations(inner, k):
            c = maxflow.cut_capacity(edges, {s, *sub})
            best = c if best is None else min(best, c)
    return best


def test_maxflow_examples():
    assert maxflow.max_flow(maxflow.BASIC, "s", "t")[0] == 19
    total, _, _, paths = maxflow.max_flow(maxflow.WITH_BACK, "s", "t")
    assert total == 12 and any(back for _, _, back in paths)


def test_maxflow_random_equals_min_cut():
    rnd = _rnd.Random(1)
    shape = [(a, b) for a, b, _ in maxflow.WITH_BACK]
    for _ in range(300):
        E = [(a, b, rnd.randint(0, 12)) for a, b in shape]
        total, f, side, _ = maxflow.max_flow(E, "s", "t")
        assert all(0 <= x <= c for x, (_, _, c) in zip(f, E))
        for v in "abcd":
            assert sum(x for x, (a, b, _) in zip(f, E) if b == v) == sum(x for x, (a, b, _) in zip(f, E) if a == v)
        assert total == maxflow.cut_capacity(E, side) == _min_cut_brute(E, "s", "t")


def test_matching_random_equals_brute():
    rnd = _rnd.Random(2)
    P, J = list("ABCDEF"), list("uvwxyz")
    for _ in range(200):
        pairs = [(p, j) for p in P for j in J if rnd.random() < 0.3]
        m = maxflow.bipartite_matching(P, J, pairs)
        assert len(set(m.values())) == len(m) and all((p, j) in pairs for p, j in m.items())
        best = 0
        for perm in _it.permutations(J):
            best = max(best, sum((p, j) in pairs for p, j in zip(P, perm)))
        assert len(m) == best
    assert len(maxflow.bipartite_matching(maxflow.PEOPLE, maxflow.JOBS, maxflow.CHAIN)) == 6
