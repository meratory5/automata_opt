"""DFA（決定性有限オートマトン）の最小の実装。

使い方:
    python automata/dfa.py            # 例を全部動かして見せる
    python automata/dfa.py 1011       # 「1 が偶数個」の機械に 1011 を読ませる

Web 版（docs/dfa.html）と同じ例を入れてある。
"""
from __future__ import annotations

import sys
from dataclasses import dataclass, field
from itertools import product


@dataclass
class DFA:
    states: list[str]
    alphabet: list[str]
    start: str
    accept: set[str]
    delta: dict[str, dict[str, str]]          # delta[いまの状態][読んだ文字] = 次の状態
    name: str = ""
    labels: dict[str, str] = field(default_factory=dict)

    def trace(self, s: str) -> list[str]:
        """s を読ませて、通った状態の列を返す（最初の状態も含む）。"""
        q = self.start
        path = [q]
        for a in s:
            if a not in self.alphabet:
                raise ValueError(f"{a!r} はこの機械の文字ではない（使える文字: {self.alphabet}）")
            q = self.delta[q][a]
            path.append(q)
        return path

    def accepts(self, s: str) -> bool:
        return self.trace(s)[-1] in self.accept

    def language(self, max_len: int) -> list[str]:
        """長さ max_len までで、受理される文字列を短い順に全部。"""
        out = []
        for n in range(max_len + 1):
            for t in product(self.alphabet, repeat=n):
                s = "".join(t)
                if self.accepts(s):
                    out.append(s)
        return out

    def show(self, s: str) -> str:
        """「偶 -1→ 奇 -0→ 奇 …」のような道のりの文字列。"""
        path = self.trace(s)
        lab = lambda q: self.labels.get(q, q)
        text = lab(path[0])
        for a, q in zip(s, path[1:]):
            text += f" -{a}→ {lab(q)}"
        return text


# ---- 例（docs/dfa.html と同じ） ----

EVEN_ONES = DFA(
    name="1 が偶数個",
    states=["E", "O"], alphabet=["0", "1"], start="E", accept={"E"},
    delta={"E": {"0": "E", "1": "O"}, "O": {"0": "O", "1": "E"}},
    labels={"E": "偶", "O": "奇"},
)

CONTAINS_AB = DFA(
    name="「ab」を含む",
    states=["s0", "s1", "s2"], alphabet=["a", "b"], start="s0", accept={"s2"},
    delta={"s0": {"a": "s1", "b": "s0"}, "s1": {"a": "s1", "b": "s2"}, "s2": {"a": "s2", "b": "s2"}},
    labels={"s0": "まだ", "s1": "a", "s2": "見た"},
)

ENDS_01 = DFA(
    name="末尾が「01」",
    states=["s0", "s1", "s2"], alphabet=["0", "1"], start="s0", accept={"s2"},
    delta={"s0": {"0": "s1", "1": "s0"}, "s1": {"0": "s1", "1": "s2"}, "s2": {"0": "s1", "1": "s0"}},
    labels={"s0": "他", "s1": "…0", "s2": "…01"},
)

# 状態 = ここまで読んだ 2 進数を 3 で割った余り。桁 b を足すと (2r + b) mod 3
DIV3 = DFA(
    name="2 進数で 3 の倍数",
    states=["r0", "r1", "r2"], alphabet=["0", "1"], start="r0", accept={"r0"},
    delta={f"r{r}": {b: f"r{(2 * r + int(b)) % 3}" for b in "01"} for r in range(3)},
    labels={"r0": "余0", "r1": "余1", "r2": "余2"},
)

# 5 = 50 円玉、C = 100 円玉。ちょうど 150 円で受理
VENDING = DFA(
    name="150 円の自販機",
    states=["0", "50", "100", "150", "over"], alphabet=["5", "C"], start="0", accept={"150"},
    delta={
        "0": {"5": "50", "C": "100"}, "50": {"5": "100", "C": "150"},
        "100": {"5": "150", "C": "over"}, "150": {"5": "over", "C": "over"},
        "over": {"5": "over", "C": "over"},
    },
    labels={"0": "0円", "50": "50円", "100": "100円", "150": "150円", "over": "多すぎ"},
)

EXAMPLES = [EVEN_ONES, CONTAINS_AB, ENDS_01, DIV3, VENDING]


def main(argv: list[str]) -> None:
    if len(argv) > 1:
        s = argv[1]
        m = EVEN_ONES if set(s) <= {"0", "1"} else CONTAINS_AB
        print(f"[{m.name}] {m.show(s)}  → {'OK' if m.accepts(s) else 'はじく'}")
        return
    for m in EXAMPLES:
        print(f"== {m.name} ==")
        print("  受理される言葉（長さ 4 まで）:", ", ".join(x or "(空)" for x in m.language(4)[:12]), "…")
        sample = "".join(m.alphabet[i % len(m.alphabet)] for i in (1, 0, 1, 1))
        print(f"  {sample}: {m.show(sample)}  → {'OK' if m.accepts(sample) else 'はじく'}")


if __name__ == "__main__":
    main(sys.argv)
