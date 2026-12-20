"""最大流（エドモンズ–カープ法）と最小カット、二部マッチング。

使い方:
    python optimization/maxflow.py       # Web 版（docs/maxflow.html, matching.html）と同じ例を解く

Web 版と同じ手順: 残りの余裕で s から t へ行ける道を、辺の数が最少のもの（幅優先探索）から探し、
いちばん余裕の少ない所の分だけ流し足す。流している管は逆向きにたどってよい（流した分の取り消し）。
"""
from __future__ import annotations

from collections import deque

Edge = tuple[str, str, int]   # (から, へ, 容量)


def max_flow(edges: list[Edge], s: str, t: str):
    """(流量の合計, 各辺の流量のリスト, 最小カットの s 側の点の集合, 見つけた道のリスト) を返す。"""
    f = [0] * len(edges)
    paths = []
    while True:
        prev = {s: None}
        q = deque([s])
        while q and t not in prev:
            u = q.popleft()
            for i, (a, b, c) in enumerate(edges):
                if a == u and b not in prev and c - f[i] > 0:
                    prev[b] = (u, i, +1); q.append(b)
                if b == u and a not in prev and f[i] > 0:
                    prev[a] = (u, i, -1); q.append(a)
        if t not in prev:
            break
        path, v = [], t
        while v != s:
            u, i, d = prev[v]
            path.append((i, d)); v = u
        path.reverse()
        room = min(edges[i][2] - f[i] if d > 0 else f[i] for i, d in path)
        for i, d in path:
            f[i] += d * room
        nodes = [s] + [edges[i][1] if d > 0 else edges[i][0] for i, d in path]
        paths.append((nodes, room, any(d < 0 for _, d in path)))
    side = set(prev)          # 最後の探索で s から届いた点
    total = sum(f[i] for i, (a, b, c) in enumerate(edges) if a == s) - sum(f[i] for i, (a, b, c) in enumerate(edges) if b == s)
    return total, f, side, paths


def cut_capacity(edges: list[Edge], side: set[str]) -> int:
    return sum(c for a, b, c in edges if a in side and b not in side)


def bipartite_matching(people: list[str], jobs: list[str], pairs: list[tuple[str, str]]) -> dict[str, str]:
    """最大流で解く: s → 人 → 係 → t、容量は全部 1。"""
    edges = [("s", "P:" + p, 1) for p in people] + [("P:" + p, "J:" + j, 1) for p, j in pairs] + [("J:" + j, "t", 1) for j in jobs]
    _, f, _, _ = max_flow(edges, "s", "t")
    return {a[2:]: b[2:] for (a, b, c), x in zip(edges, f) if x and a.startswith("P:")}


# Web 版の例（s, a, c, b, d, t）
BASIC = [("s", "a", 10), ("s", "c", 10), ("a", "b", 4), ("a", "c", 2), ("a", "d", 8), ("c", "d", 9), ("d", "b", 6), ("b", "t", 10), ("d", "t", 10)]
WITH_BACK = [("s", "a", 9), ("s", "c", 7), ("a", "b", 8), ("a", "c", 3), ("a", "d", 6), ("c", "d", 2), ("d", "b", 8), ("b", "t", 8), ("d", "t", 4), ("c", "b", 7)]

PEOPLE = ["あおい", "けん", "さくら", "たく", "なな", "ひろ"]
JOBS = ["受付", "会計", "看板", "音響", "調理", "片づけ"]
CHAIN = [(PEOPLE[p], JOBS[j]) for p, j in [(0, 0), (0, 1), (1, 1), (1, 2), (2, 2), (2, 3), (3, 3), (3, 4), (4, 4), (4, 5), (5, 0)]]


def main():
    for name, E in [("基本の網", BASIC), ("逆向きに戻す場面がある網", WITH_BACK)]:
        total, f, side, paths = max_flow(E, "s", "t")
        print(f"== {name}: 最大流 {total}、最小カット {cut_capacity(E, side)}（s 側: {sorted(side)}）")
        for nodes, room, back in paths:
            print("   " + " → ".join(nodes) + f"  +{room}" + ("（逆向きを使う）" if back else ""))
    m = bipartite_matching(PEOPLE, JOBS, CHAIN)
    print(f"== 係の割り当て: {len(m)} 組")
    for p in PEOPLE:
        print(f"   {p}: {m.get(p, '（なし）')}")


if __name__ == "__main__":
    main()
