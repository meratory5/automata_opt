"""ダイクストラ法（最短路）。docs/dijkstra.html と同じ地図。

使い方:
    python optimization/dijkstra.py            # 家 → 山
    python optimization/dijkstra.py 駅 病院

道の時間はどれも 0 以上であること（負があると正しくない）。
"""
from __future__ import annotations

import heapq
import sys

TOWNS = ["家", "駅", "公園", "学校", "図書館", "病院", "店", "川", "山"]
ROADS = [(0, 1, 7), (0, 2, 4), (1, 2, 6), (1, 3, 5), (1, 4, 6), (2, 3, 8), (2, 5, 6),
         (3, 4, 3), (3, 6, 4), (3, 7, 5), (4, 6, 9), (5, 7, 3), (6, 8, 6), (7, 8, 4), (6, 7, 3), (3, 5, 7)]


def dijkstra(n, roads, start):
    """start から各点への最短時間 dist と、ひとつ前の点 prev を返す（道は両方向）。"""
    adj = [[] for _ in range(n)]
    for a, b, w in roads:
        adj[a].append((b, w))
        adj[b].append((a, w))
    dist = [float("inf")] * n
    prev = [-1] * n
    dist[start] = 0
    heap = [(0, start)]           # (見積もり, 点)。いちばん小さいものから取り出せる
    done = [False] * n
    while heap:
        d, u = heapq.heappop(heap)
        if done[u]:
            continue              # 古い見積もりの残り
        done[u] = True            # いちばん小さい見積もり → 確定
        for v, w in adj[u]:
            if d + w < dist[v]:
                dist[v] = d + w
                prev[v] = u
                heapq.heappush(heap, (dist[v], v))
    return dist, prev


def route(prev, goal):
    r = []
    while goal >= 0:
        r.append(goal)
        goal = prev[goal]
    return r[::-1]


def main(argv):
    s = TOWNS.index(argv[1]) if len(argv) > 2 else 0
    g = TOWNS.index(argv[2]) if len(argv) > 2 else 8
    dist, prev = dijkstra(len(TOWNS), ROADS, s)
    print(f"{TOWNS[s]} → {TOWNS[g]}: {dist[g]} 分　" + " → ".join(TOWNS[i] for i in route(prev, g)))


if __name__ == "__main__":
    main(sys.argv)
