// 上のメニュー。ページを足したら PAGES に 1 行足すだけでよい。
// 使い方: <header class="top" data-here="dfa"></header><script src="assets/nav.js"></script>
(function () {
  const PAGES = [
    ["dfa", "dfa.html", "DFA"],
    ["puzzle", "puzzle.html", "パズル"],
    ["nfa", "nfa.html", "NFA"],
    ["regex", "regex.html", "正規表現"],
    ["minimize", "minimize.html", "最小化"],
    ["pda", "pda.html", "スタック"],
    ["turing", "turing.html", "チューリング機械"],
    ["cellular", "cellular.html", "セル・オートマトン"],
    ["lp", "lp.html", "線形計画"],
    ["simplex", "simplex.html", "シンプレックス表"],
    ["dijkstra", "dijkstra.html", "最短路"],
    ["knapsack", "knapsack.html", "ナップサック"],
    ["tsp", "tsp.html", "巡回セールスマン"],
    ["maxflow", "maxflow.html", "最大流"],
    ["matching", "matching.html", "マッチング"],
    ["gradient", "gradient.html", "勾配降下法"],
  ];
  const h = document.querySelector("header.top");
  if (!h) return;
  const here = h.dataset.here || "";
  h.innerHTML = '<a class="brand" href="index.html">automata_opt</a><nav>' +
    PAGES.map(([id, href, name]) => `<a href="${href}"${id === here ? ' class="here"' : ""}>${name}</a>`).join("") + "</nav>";
})();
