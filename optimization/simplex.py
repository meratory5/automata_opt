"""シンプレックス法（表を使う形）。docs/simplex.html と同じ手順・同じ例。

    最大化 c・x   条件 A x <= b,  x >= 0   （b >= 0 なので原点から始められる）

使い方:
    python optimization/simplex.py

入る列は z の行でいちばん負（同点なら左）、出る行は比が最小（同点なら上）。分数で正確に計算する。
"""
from __future__ import annotations

from fractions import Fraction as F


def simplex(c, A, b, verbose=False):
    """戻り値: ("optimal", 最大値, x のリスト, 通った角のリスト) か ("unbounded", None, None, 通った角)。"""
    m, n = len(A), len(c)
    # 表: 各行 = 変数 n 個 + スラック m 個 + 右辺
    rows = [[F(a) for a in A[i]] + [F(int(i == j)) for j in range(m)] + [F(b[i])] for i in range(m)]
    z = [F(-ci) for ci in c] + [F(0)] * m + [F(0)]
    basis = [n + i for i in range(m)]
    path = []

    def point():
        x = [F(0)] * (n + m)
        for i, bi in enumerate(basis):
            x[bi] = rows[i][-1]
        return x[:n]

    while True:
        path.append(point())
        col = min(range(n + m), key=lambda j: (z[j], j))
        if z[col] >= 0:
            return "optimal", z[-1], point(), path
        cand = [(rows[i][-1] / rows[i][col], i) for i in range(m) if rows[i][col] > 0]
        if not cand:
            return "unbounded", None, None, path
        _, row = min(cand)
        if verbose:
            print(f"  入る列 {col}、出る行 {row}（比 {min(cand)[0]}）")
        p = rows[row][col]
        rows[row] = [v / p for v in rows[row]]
        for i in range(m):
            if i != row and rows[i][col] != 0:
                f = rows[i][col]
                rows[i] = [v - f * w for v, w in zip(rows[i], rows[row])]
        f = z[col]
        z = [v - f * w for v, w in zip(z, rows[row])]
        basis[row] = col


EXAMPLES = {
    "パン屋": ([3, 5], [[1, 2], [3, 1], [1, 1]], [14, 18, 8]),
    "変数 3 つ": ([5, 4, 3], [[2, 3, 1], [4, 1, 2], [3, 4, 2]], [5, 11, 8]),
    "作業時間に余裕（答えが分数）": ([3, 5], [[1, 2], [3, 1], [1, 1]], [14, 18, 14]),
    "上限なし": ([1, 1], [[1, -1], [-1, 1]], [2, 3]),
}


def main():
    for name, (c, A, b) in EXAMPLES.items():
        print(f"== {name} ==")
        status, val, x, path = simplex(c, A, b, verbose=True)
        print("  通った角:", " → ".join("(" + ", ".join(str(v) for v in p) + ")" for p in path))
        print("  結果:", status, "" if val is None else f"最大値 {val}  x = {[str(v) for v in x]}")


if __name__ == "__main__":
    main()
