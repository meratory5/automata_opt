"""NFA（非決定性有限オートマトン）、部分集合構成、正規表現 → NFA（グルシコフ構成）。

使い方:
    python automata/nfa.py                  # 例を動かして見せる
    python automata/nfa.py "(a|b)*abb"      # 正規表現から NFA と DFA を作って状態数を出す

Web 版（docs/nfa.html, regex.html）と同じ考え方。正規表現で使えるのは 英数字・| * + ? ( ) と空（"(a|)" など）。
"""
from __future__ import annotations

import sys
from dataclasses import dataclass


@dataclass
class NFA:
    states: list
    alphabet: list[str]
    start: set
    accept: set
    delta: dict          # delta[(状態, 文字)] = 行き先の集合

    def step(self, cur: set, a: str) -> frozenset:
        return frozenset(q2 for q in cur for q2 in self.delta.get((q, a), ()))

    def accepts(self, s: str) -> bool:
        cur = frozenset(self.start)
        for a in s:
            cur = self.step(cur, a)
        return bool(cur & self.accept)


def subset_construction(n: NFA):
    """「いま居る状態の組」を 1 つの状態とみなして DFA を作る。(状態のリスト, 遷移, 受理の集合) を返す。
    状態は frozenset。たどり着ける組だけ作る。"""
    start = frozenset(n.start)
    states, todo, delta = [start], [start], {}
    while todo:
        S = todo.pop(0)
        for a in n.alphabet:
            T = n.step(S, a)
            delta[(S, a)] = T
            if T not in delta and T not in states:
                states.append(T); todo.append(T)
    accept = {S for S in states if S & n.accept}
    return states, delta, accept


# ---- 正規表現 → NFA（グルシコフ構成: 文字の出現 1 つが状態 1 つ、ε なし） ----

def parse(src: str):
    """構文木を返す。('chr', 文字, 番号) ('eps',) ('alt', x, y) ('cat', x, y) ('star', x) ('plus', x) ('opt', x)"""
    pos, count = 0, [0]

    def peek():
        return src[pos] if pos < len(src) else None

    def alt():
        nonlocal pos
        x = cat()
        while peek() == "|":
            pos += 1
            x = ("alt", x, cat())
        return x

    def cat():
        x = None
        while peek() is not None and peek() not in "|)":
            y = post()
            x = y if x is None else ("cat", x, y)
        return x if x is not None else ("eps",)

    def post():
        nonlocal pos
        x = atom()
        while peek() is not None and peek() in "*+?":
            op = {"*": "star", "+": "plus", "?": "opt"}[src[pos]]
            pos += 1
            x = (op, x)
        return x

    def atom():
        nonlocal pos
        c = peek()
        if c == "(":
            pos += 1
            x = alt()
            if peek() != ")":
                raise ValueError(f"{pos} 文字目: ) が足りない")
            pos += 1
            return x
        if c is not None and c.isalnum():
            pos += 1
            count[0] += 1
            return ("chr", c, count[0])
        raise ValueError(f"{pos} 文字目: ここに {c!r} は書けない")

    tree = alt()
    if pos != len(src):
        raise ValueError(f"{pos} 文字目: ( が足りない")
    return tree


def glushkov(src: str) -> NFA:
    tree = parse(src)
    letter, follow = {}, {}

    def go(t):
        """(空を受け付けるか, 最初に来うる出現, 最後に来うる出現)"""
        k = t[0]
        if k == "eps":
            return True, set(), set()
        if k == "chr":
            letter[t[2]] = t[1]; follow.setdefault(t[2], set())
            return False, {t[2]}, {t[2]}
        if k == "alt":
            n1, f1, l1 = go(t[1]); n2, f2, l2 = go(t[2])
            return n1 or n2, f1 | f2, l1 | l2
        if k == "cat":
            n1, f1, l1 = go(t[1]); n2, f2, l2 = go(t[2])
            for p in l1:
                follow[p] |= f2
            return n1 and n2, f1 | (f2 if n1 else set()), l2 | (l1 if n2 else set())
        n1, f1, l1 = go(t[1])
        if k in ("star", "plus"):
            for p in l1:
                follow[p] |= f1
        return (True if k in ("star", "opt") else n1), f1, l1

    nullable, first, last = go(tree)
    states = [0] + sorted(letter)
    delta = {}
    for p in first:
        delta.setdefault((0, letter[p]), set()).add(p)
    for p, fs in follow.items():
        for q in fs:
            delta.setdefault((p, letter[q]), set()).add(q)
    accept = set(last) | ({0} if nullable else set())
    alphabet = sorted(set(letter.values()))
    return NFA(states, alphabet, {0}, accept, delta)


# 「後ろから 3 文字目が 1」: 状態 4 つの NFA。DFA にすると 8 状態になる
THIRD_FROM_END = NFA(
    states=["q0", "q1", "q2", "q3"], alphabet=["0", "1"], start={"q0"}, accept={"q3"},
    delta={("q0", "0"): {"q0"}, ("q0", "1"): {"q0", "q1"}, ("q1", "0"): {"q2"}, ("q1", "1"): {"q2"}, ("q2", "0"): {"q3"}, ("q2", "1"): {"q3"}},
)


def main():
    args = sys.argv[1:]
    regexes = args or ["(a|b)*abb", "(a|b)*a(a|b)(a|b)", "(ab|a)(bc|c)", "a*b*", "(0|1(01*0)*1)*"]
    if not args:
        states, _, _ = subset_construction(THIRD_FROM_END)
        print(f"後ろから 3 文字目が 1: NFA 4 状態 → DFA {len(states)} 状態")
    for r in regexes:
        n = glushkov(r)
        states, _, acc = subset_construction(n)
        print(f"{r}: NFA {len(n.states)} 状態 → DFA {len(states)} 状態（受理 {len(acc)}）")


if __name__ == "__main__":
    main()
