"""変数 2 つの線形計画を、頂点を全部調べて解く（docs/lp.html と同じパン屋の例）。

    最大化  3x + 5y
    条件    x + 2y <= 14   （小麦粉）
            3x +  y <= 18   （バター）
            x +  y <=  8   （作業時間）
            x, y >= 0

使い方:
    python optimization/lp2d.py

考え方: 答えは必ず「作れる範囲」（多角形）の角にある。角は、制約の直線 2 本の交点のうち、
全部の制約を満たすもの。だから交点を全部作って、満たすものの中で利益が最大の点を選べばよい。
（変数が増えると角の数が爆発するので、実際にはシンプレックス法などで角を賢くたどる。）
"""
from __future__ import annotations

from fractions import Fraction as F
from itertools import combinations

# 制約は a*x + b*y <= r の形で (a, b, r)。x >= 0, y >= 0 も同じ形 (-1, 0, 0), (0, -1, 0) で入れる
BAKERY = {
    "c": (3, 5),
    "cons": [(1, 2, 14), (3, 1, 18), (1, 1, 8), (-1, 0, 0), (0, -1, 0)],
}


def vertices(cons):
    """制約の直線 2 本ずつの交点のうち、全制約を満たすもの（重複なし、分数で正確に）。"""
    pts = set()
    for (a1, b1, r1), (a2, b2, r2) in combinations(cons, 2):
        det = a1 * b2 - a2 * b1
        if det == 0:
            continue  # 平行
        x = F(r1 * b2 - r2 * b1, det)
        y = F(a1 * r2 - a2 * r1, det)
        if all(a * x + b * y <= r for a, b, r in cons):
            pts.add((x, y))
    return sorted(pts)


def solve(problem):
    cx, cy = problem["c"]
    vs = vertices(problem["cons"])
    best = max(vs, key=lambda p: cx * p[0] + cy * p[1])
    return best, cx * best[0] + cy * best[1], vs


def solve_integer(problem, box=20):
    """整数の点を全部試す（小さい問題だけ）。"""
    cx, cy = problem["c"]
    best, val = None, None
    for x in range(box + 1):
        for y in range(box + 1):
            if all(a * x + b * y <= r for a, b, r in problem["cons"]):
                v = cx * x + cy * y
                if val is None or v > val:
                    best, val = (x, y), v
    return best, val


def fmt(v):
    return str(v.numerator) if v.denominator == 1 else f"{float(v):.2f}"


def main():
    for title, prob in [("パン屋（最初の設定）", BAKERY),
                        ("作業時間を 14 にした場合", {"c": BAKERY["c"], "cons": [(1, 2, 14), (3, 1, 18), (1, 1, 14), (-1, 0, 0), (0, -1, 0)]})]:
        best, val, vs = solve(prob)
        ib, iv = solve_integer(prob)
        print(f"== {title} ==")
        cx, cy = prob["c"]
        for p in vs:
            print(f"  角 ({fmt(p[0])}, {fmt(p[1])})  利益 {fmt(cx * p[0] + cy * p[1])}")
        print(f"  → LP の答え ({fmt(best[0])}, {fmt(best[1])})  利益 {fmt(val)}")
        print(f"  → 整数だけ  {ib}  利益 {iv}")


if __name__ == "__main__":
    main()
