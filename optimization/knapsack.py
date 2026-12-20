"""ナップサック問題（0-1）を動的計画法で解く。docs/knapsack.html と同じ荷物。

使い方:
    python optimization/knapsack.py        # 重さ 10
    python optimization/knapsack.py 13

T[i][w] = 上から i 個の荷物だけで、重さ w までで作れる値打ちの最大。
T[i][w] = max(T[i-1][w], T[i-1][w - 重さ_i] + 値打ち_i)
"""
from __future__ import annotations

import sys

ITEMS = [("テント", 6, 13), ("寝袋", 5, 10), ("食料", 5, 10), ("水筒", 4, 6), ("おにぎり", 2, 3), ("地図", 1, 1)]


def knapsack(items, cap):
    n = len(items)
    T = [[0] * (cap + 1)]
    for name, wi, vi in items:
        prev = T[-1]
        T.append([max(prev[w], prev[w - wi] + vi if wi <= w else -1) for w in range(cap + 1)])
    chosen, w = [], cap
    for i in range(n, 0, -1):            # 右下から逆にたどる
        if T[i][w] != T[i - 1][w]:
            chosen.append(i - 1)
            w -= items[i - 1][1]
    return T[n][cap], chosen[::-1], T


def greedy(items, cap):
    w = v = 0
    chosen = []
    for i in sorted(range(len(items)), key=lambda i: -items[i][2] / items[i][1]):
        if w + items[i][1] <= cap:
            w += items[i][1]; v += items[i][2]; chosen.append(i)
    return v, chosen


def main(argv):
    cap = int(argv[1]) if len(argv) > 1 else 10
    best, chosen, _ = knapsack(ITEMS, cap)
    g, gc = greedy(ITEMS, cap)
    print(f"重さ {cap}: 動的計画法 {best}（{'・'.join(ITEMS[i][0] for i in chosen)}）")
    print(f"         貪欲法     {g}（{'・'.join(ITEMS[i][0] for i in gc)}）")


if __name__ == "__main__":
    main(sys.argv)
