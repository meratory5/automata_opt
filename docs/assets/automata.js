// automata.js — DFA の計算と状態図（SVG）の描画。どのページからも使う共通部品。
// 依存なし。<script src="assets/automata.js"></script> で読むと window.Automata が使える。
(function () {
  "use strict";

  // DFA の形:
  // { states: ["q0","q1"], alphabet: ["0","1"], start: "q0", accept: ["q1"],
  //   delta: { q0: {"0":"q0","1":"q1"}, q1: {...} },
  //   pos: { q0:[x,y], ... } (省略可), labels: { q0:"表示名" } (省略可) }

  // 文字列を読ませて、通った状態の列を返す。
  // 遷移が無い（表に穴がある）ときは stuckAt にその位置を入れて止まる。
  function run(dfa, input) {
    const syms = Array.from(input);
    const path = [dfa.start];
    let q = dfa.start;
    for (let i = 0; i < syms.length; i++) {
      const a = syms[i];
      if (!dfa.alphabet.includes(a)) {
        return { path, accepted: false, stuckAt: i, reason: "alphabet" };
      }
      const next = dfa.delta[q] && dfa.delta[q][a];
      if (next === undefined || next === null || next === "") {
        return { path, accepted: false, stuckAt: i, reason: "missing" };
      }
      q = next;
      path.push(q);
    }
    return { path, accepted: dfa.accept.includes(q), stuckAt: -1, reason: null };
  }

  function accepts(dfa, input) {
    return run(dfa, input).accepted;
  }

  // アルファベットの文字で作れる、長さ 0..maxLen の文字列をすべて並べる（短い順）。
  function allStrings(alphabet, maxLen) {
    const out = [""];
    let layer = [""];
    for (let n = 1; n <= maxLen; n++) {
      const next = [];
      for (const s of layer) for (const a of alphabet) next.push(s + a);
      out.push(...next);
      layer = next;
    }
    return out;
  }

  // ---- 描画 ----
  const NS = "http://www.w3.org/2000/svg";
  const R = 26;

  function el(name, attrs, parent) {
    const e = document.createElementNS(NS, name);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }

  function defaultPositions(states, w, h) {
    const pos = {};
    const n = states.length;
    if (n === 1) { pos[states[0]] = [w / 2, h / 2]; return pos; }
    if (n <= 4) {
      // 横一列
      // 左は「開始」の矢印の分だけ空ける
      // 間を空けすぎると、viewBox を詰めたときに丸が小さく見えるので上限をつける
      const gap = Math.min(170, (w - 170) / (n - 1));
      states.forEach((s, i) => { pos[s] = [115 + gap * i, h / 2 + 10]; });
      return pos;
    }
    const rx = Math.min(w / 2 - 110, 60 * n), ry = Math.min(h / 2 - 60, 40 * n);
    const cx = 130 + rx, cy = h / 2 + 10;
    states.forEach((s, i) => {
      const t = Math.PI + (2 * Math.PI * i) / n;
      pos[s] = [cx + rx * Math.cos(t), cy + ry * Math.sin(t)];
    });
    return pos;
  }

  function unit(dx, dy) {
    const L = Math.hypot(dx, dy) || 1;
    return [dx / L, dy / L];
  }

  // svg: <svg> 要素。opts: { active: 状態名, edge: [from, sym], visited: Set, width, height }
  // ラベルを書く。dfa.labelLines が true なら、記号ごとに 1 行ずつ（up=true なら上へ積む）
  function label(parent, x, y, syms, cls, lines, up) {
    if (!lines || syms.length === 1) {
      const t = el("text", { x, y, class: cls }, parent); t.textContent = syms.join(","); return;
    }
    const lh = 15, y0 = up ? y - (syms.length - 1) * lh : y - (syms.length - 1) * lh / 2;
    syms.forEach((s, k) => { const t = el("text", { x, y: y0 + k * lh, class: cls }, parent); t.textContent = s; });
  }

  function render(svg, dfa, opts) {
    opts = opts || {};
    // 最初の viewBox を「配置に使う大きさ」として覚えておく（描いた後で viewBox を中身に合わせて詰めるため）
    if (!svg.dataset.baseW) {
      const vb0 = svg.viewBox && svg.viewBox.baseVal && svg.viewBox.baseVal.width
        ? svg.viewBox.baseVal : { width: opts.width || 640, height: opts.height || 320 };
      svg.dataset.baseW = vb0.width; svg.dataset.baseH = vb0.height;
    }
    const W = +svg.dataset.baseW, H = +svg.dataset.baseH;
    while (svg.firstChild) svg.removeChild(svg.firstChild);

    const defs = el("defs", {}, svg);
    for (const [id, cls] of [["arr", "edge"], ["arr-on", "edge on"]]) {
      const m = el("marker", { id: id + "-" + (svg.id || "s"), viewBox: "0 0 10 10", refX: 9, refY: 5,
        markerWidth: 7, markerHeight: 7, orient: "auto-start-reverse" }, defs);
      el("path", { d: "M0,0 L10,5 L0,10 z", class: "arrowhead " + cls }, m);
    }
    const mid = (on) => `url(#${on ? "arr-on" : "arr"}-${svg.id || "s"})`;

    const pos = Object.assign({}, defaultPositions(dfa.states, W, H), dfa.pos || {});
    const loopDir = dfa.loopDir || {};

    // 同じ (from,to) の記号をまとめる
    const groups = new Map();
    for (const q of dfa.states) {
      const row = dfa.delta[q] || {};
      for (const a of dfa.alphabet) {
        // NFA のときは行き先が配列（複数）になる
        const ts = Array.isArray(row[a]) ? row[a] : [row[a]];
        for (const t of ts) {
          if (!t || !pos[t]) continue;
          const key = q + "\u0000" + t;
          if (!groups.has(key)) groups.set(key, { from: q, to: t, syms: [] });
          groups.get(key).syms.push(a);
        }
      }
    }

    const gEdges = el("g", {}, svg);
    const gNodes = el("g", {}, svg);

    for (const g of groups.values()) {
      const on = (opts.edge && opts.edge[0] === g.from && g.syms.includes(opts.edge[1]) &&
        dfa.delta[g.from][opts.edge[1]] === g.to) ||
        (opts.edges && opts.edges.some(e => e[0] === g.from && e[2] === g.to && g.syms.includes(e[1])));
      const cls = "edge" + (on ? " on" : "");
      const [x1, y1] = pos[g.from];
      if (g.from === g.to) {
        const d = loopDir[g.from] || "up";
        const s = d === "down" ? 1 : -1;
        const a1 = (s < 0 ? -115 : 115) * Math.PI / 180, a2 = (s < 0 ? -65 : 65) * Math.PI / 180;
        const sx = x1 + R * Math.cos(a1), sy = y1 + R * Math.sin(a1);
        const ex = x1 + R * Math.cos(a2), ey = y1 + R * Math.sin(a2);
        el("path", { d: `M${sx},${sy} C${x1 - 38},${y1 + s * 78} ${x1 + 38},${y1 + s * 78} ${ex},${ey}`,
          class: cls, "marker-end": mid(on) }, gEdges);
        label(gEdges, x1, y1 + s * 68 + (s > 0 ? 10 : 0), g.syms, "elabel" + (on ? " on" : ""), dfa.labelLines, s < 0);
        continue;
      }
      const [x2, y2] = pos[g.to];
      const reverse = groups.has(g.to + "\u0000" + g.from);
      const [ux, uy] = unit(x2 - x1, y2 - y1);
      // 真っすぐ引くと途中の丸にぶつかるときは、大きく弧を描いて迂回する
      const len = Math.hypot(x2 - x1, y2 - y1);
      const blocked = dfa.states.some(o => {
        if (o === g.from || o === g.to || !pos[o]) return false;
        const [ox, oy] = pos[o];
        const t = ((ox - x1) * ux + (oy - y1) * uy);
        if (t <= 0 || t >= len) return false;
        return Math.abs((ox - x1) * uy - (oy - y1) * ux) < R + 8;
      });
      const bend = blocked ? Math.max(60, len * 0.32) : (reverse ? 32 : 0);
      const cx = (x1 + x2) / 2 - uy * bend, cy = (y1 + y2) / 2 + ux * bend;
      const [su, sv] = unit(cx - x1, cy - y1);
      const [eu, ev] = unit(cx - x2, cy - y2);
      const sx = x1 + su * R, sy = y1 + sv * R;
      const ex = x2 + eu * (R + 2), ey = y2 + ev * (R + 2);
      el("path", { d: `M${sx},${sy} Q${cx},${cy} ${ex},${ey}`, class: cls, "marker-end": mid(on) }, gEdges);
      // ラベルは曲線の真ん中から、外側へ少しずらす
      const mx = 0.25 * x1 + 0.5 * cx + 0.25 * x2, my = 0.25 * y1 + 0.5 * cy + 0.25 * y2;
      const off = reverse ? 12 : 12;
      label(gEdges, mx - uy * off, my + ux * off + 4, g.syms, "elabel" + (on ? " on" : ""), dfa.labelLines, false);
    }

    // 開始の矢印
    if (pos[dfa.start]) {
      const [x, y] = pos[dfa.start];
      el("path", { d: `M${x - R - 38},${y} L${x - R - 2},${y}`, class: "edge start", "marker-end": mid(false) }, gEdges);
      const t = el("text", { x: x - R - 46, y: y + 4, class: "elabel", "text-anchor": "end" }, gEdges);
      t.textContent = "開始";
    }

    for (const q of dfa.states) {
      const [x, y] = pos[q];
      const isAcc = dfa.accept.includes(q);
      const active = opts.active === q || (opts.activeSet && opts.activeSet.has(q));
      const visited = opts.visited && opts.visited.has(q);
      const g = el("g", { class: "node" + (active ? " active" : "") + (visited ? " visited" : "") + (isAcc ? " accept" : ""),
        "data-state": q }, gNodes);
      el("circle", { cx: x, cy: y, r: R, class: "ring" }, g);
      if (isAcc) el("circle", { cx: x, cy: y, r: R - 5, class: "ring inner" }, g);
      const name = (dfa.labels && dfa.labels[q]) || q;
      const t = el("text", { x, y: y + 5, class: "nlabel" + (name.length > 3 ? " small" : "") + (name.length > 5 ? " tiny" : "") }, g);
      t.textContent = name;
    }

    // 中身に合わせて viewBox を詰める（図が小さく見えないように）。高さは幅の 0.38 以上にする
    try {
      const b = svg.getBBox();
      if (b.width > 0) {
        const pad = 18;
        let x = b.x - pad, y = b.y - pad, w = b.width + 2 * pad, h = b.height + 2 * pad;
        // 状態が少ないと拡大されすぎるので、幅に下限をつける
        if (w < 460) { x -= (460 - w) / 2; w = 460; }
        const minH = w * 0.38;
        if (h < minH) { y -= (minH - h) / 2; h = minH; }
        svg.setAttribute("viewBox", `${x} ${y} ${w} ${h}`);
      }
    } catch (e) { /* 非表示のときは getBBox が使えない。そのままにする */ }
    return pos;
  }

  // ---- NFA ----
  // NFA は delta[q][a] が状態の配列（空配列なら行き先なし）。ε 遷移は扱わない。
  // 状態の集合を 1 文字ぶん進める
  function nfaStep(nfa, set, a) {
    const next = new Set();
    for (const q of set) for (const t of ((nfa.delta[q] || {})[a] || [])) next.add(t);
    return next;
  }

  // 部分集合構成: NFA と同じ言葉を受け付ける DFA を作る。
  // DFA の状態 = NFA の状態の集合。名前は集合の要素を NFA の並び順でつないだもの（空集合は "∅"）
  function subsetConstruction(nfa) {
    const order = (set) => nfa.states.filter(q => set.has(q));
    const nameOf = (set) => set.size === 0 ? "∅" : order(set).join("");
    const startSet = new Set([nfa.start]);
    const states = [], delta = {}, accept = [], members = {};
    const queue = [startSet];
    members[nameOf(startSet)] = startSet; states.push(nameOf(startSet));
    while (queue.length) {
      const S = queue.shift(), sn = nameOf(S);
      delta[sn] = {};
      if (order(S).some(q => nfa.accept.includes(q))) accept.push(sn);
      for (const a of nfa.alphabet) {
        const T = nfaStep(nfa, S, a), tn = nameOf(T);
        delta[sn][a] = tn;
        if (!members[tn]) { members[tn] = T; states.push(tn); queue.push(T); }
      }
    }
    return { states, alphabet: nfa.alphabet, start: states[0], accept, delta, members };
  }

  window.Automata = { run, accepts, allStrings, render, nfaStep, subsetConstruction };
})();
