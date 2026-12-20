# automata_opt — オートマトンと数理最適化を、手を動かして学ぶ

オートマトン（有限オートマトン・正規表現・文脈自由文法など）と数理最適化（線形計画・整数計画・凸最適化など）を、
読むだけでなく、自分で作って動かしながら学ぶためのプロジェクト。

**見る: https://meratory5.github.io/automata_opt/** （GitHub Pages）

| ページ | 中身 |
|---|---|
| [DFA を動かす](https://meratory5.github.io/automata_opt/dfa.html) | 6 つの例（1 が偶数個、改札、ab を含む、末尾 01、2 進数で 3 の倍数、150 円の自販機）に文字列を読ませ、1 文字ずつ状態が移るのを見る。遷移表、受理される言葉の一覧つき。<kbd>→</kbd> で 1 文字進む |
| [DFA パズル](https://meratory5.github.io/automata_opt/puzzle.html) | 9 問＋おまけ 1 問（作れない問題）。遷移表を埋めて機械を作り、長さ 8 までの全文字列で答え合わせ。解けた問題はブラウザ（localStorage）に保存 |
| [NFA](https://meratory5.github.io/automata_opt/nfa.html) | 分身する機械 NFA（3 例）を動かし、同時に、部分集合構成で直した DFA の上でも同じ所が光る。「後ろから 3 文字目が 1」で 4 状態 → 8 状態に増える |
| [正規表現](https://meratory5.github.io/automata_opt/regex.html) | 正規表現（`| * + ? ( )`、英数字）を入れると、グルシコフの構成で ε なしの NFA にし、部分集合構成で DFA にして描く。1 文字ずつ動かせる。まとめて試す欄は、ブラウザの RegExp の答えと突き合わせる |
| [最小化](https://meratory5.github.io/automata_opt/minimize.html) | 6 状態で作った DFA 3 例（1 が偶数個、ab を含む＋辿り着けない状態、6 で割った余り）を、区別の表（表埋め法）で 1 段ずつ最小化。× のマスに区別に使える文字列を書く |
| [チューリング機械](https://meratory5.github.io/automata_opt/turing.html) | テープとヘッドの機械を 1 手ずつ。例: 2 進数に 1 を足す、回文、aⁿbⁿ（DFA では作れない）、3 状態のビジービーバー。規則表の今使う行が光る。1 万手で打ち切り |
| [線形計画](https://meratory5.github.io/automata_opt/lp.html) | パン屋の LP を平面の図で。利益の線、答えが角になること、シンプレックス法で角をたどる動き、整数計画とのちがい |
| [シンプレックス表](https://meratory5.github.io/automata_opt/simplex.html) | 表（タブロー）でシンプレックス法を 1 手ずつ。入る列・出る行・比・ピボットを色で示し、言葉で説明。分数で正確。問題は書き換えられる（≤ の条件、変数 6 つまで）。2 変数なら通った角を図に描く |
| [最短路](https://meratory5.github.io/automata_opt/dijkstra.html) | 9 つの町の地図でダイクストラ法を 1 手ずつ（確定・見積もりの書き換え・最短路木）。町のクリックで出発地・目的地、道の数字のクリックで時間を変える |
| [ナップサック](https://meratory5.github.io/automata_opt/knapsack.html) | 6 つの荷物とリュック（重さの上限 1〜15）。自分で詰める欄、動的計画法の表を 1 マスずつ埋める（入れない＝青・入れる＝オレンジ）、逆にたどって入れた荷物（緑）、貪欲法との比べ |

## 決まったこと

- 2026-12-19 作成
- GitHub: https://github.com/meratory5/automata_opt （**公開**。2026-12-20 に利用者の指示で非公開から切り替えた）
- Pages: `main` ブランチの `docs/` を公開（2026-12-20 設定）。push すると 1 分ほどで反映される
- 置き場: `P:\project\automata_opt`。説明は日本語
- 作り方: **Web（Pages で見る、動く図）と Python（同じことをコードで）の両方**。始める単元は **DFA**（オートマトン）と **2 変数の線形計画**（最適化）。
  2026-12-20 に、利用者が「面白いものを作り続けて git に上げて、Pages も見たい」と任せたので Claude が決めた。利用者は「さっぱりわからない」ところから始めるので、前の知識が要らない所から入る
- Web 版は**ビルドなしの素の HTML / JS**（`docs/` をそのまま配る。three.js などの外のライブラリも使っていない）

## フォルダの形

```
automata_opt/
├── README.md
├── docs/                 GitHub Pages で公開する Web 版
│   ├── index.html        入口
│   ├── dfa.html          DFA を動かす
│   ├── puzzle.html       DFA パズル（問題は中の PUZZLES 配列。答えの例は sol）
│   ├── nfa.html          NFA と部分集合構成
│   ├── regex.html        正規表現 → NFA（グルシコフ）→ DFA
│   ├── minimize.html     DFA の最小化（表埋め法）
│   ├── turing.html       チューリング機械
│   ├── lp.html           線形計画
│   ├── simplex.html      シンプレックス法の表（タブロー）
│   ├── dijkstra.html     最短路（ダイクストラ法）
│   ├── knapsack.html     ナップサック問題（動的計画法）
│   └── assets/
│       ├── automata.js   DFA の計算（run / accepts / allStrings）、NFA（nfaStep / subsetConstruction）、状態図の SVG 描画（render。NFA の複数の行き先・光る状態の集合にも対応）
│       ├── nav.js        上のメニュー（ページを足したら PAGES に 1 行）
│       └── style.css
├── automata/             オートマトン: 解説 README.md と dfa.py
├── optimization/         最適化: 解説 README.md と lp2d.py（角を全部調べる）・simplex.py（表のシンプレックス法）・dijkstra.py（最短路）・knapsack.py（ナップサック）
└── tests/test_basic.py   python -m pytest tests
```

## 手元で動かす

```powershell
python -m http.server 8811 --bind 127.0.0.1 --directory docs   # → http://localhost:8811/
python automata/dfa.py
python optimization/lp2d.py
python -m pytest tests
```

`docs/` の HTML はファイルを直接開いても動く作り（ES modules を使わず、`<script src>` で読む）。ただし直接開いて確かめてはいない。確かめたのは上の http.server 経由（Claude の内蔵ブラウザ）。

## 確かめたこと（2026-12-20）

- パズル 9 問の答えの例が、どれも判定で「正解」になる（ブラウザで全問流した）
- NFA 3 例と、部分集合構成で作った DFA が、長さ 9 までの全文字列で同じ答えを出す（ブラウザで確かめた）。DFA の状態数は 4・8・5
- 正規表現 17 個（ページの例 8 個と、`a?`・`(a|)b`・`(a*)*`・`(ab|a)(bc|c)` などの変わった形 9 個）で、グルシコフの NFA・それを直した DFA・ブラウザの RegExp の 3 つが、長さ 7 までの全文字列で同じ答えを出した。`(a|b)*a(a|b)^k` の DFA は k=1..5 で 5, 9, 17, 33, 65 状態（ほぼ倍々）
- 最小化のページ: 3 例とも、表に書いた区別の文字列（9・8・12 個）が本当に区別していて、まとめた組は長さ 8 までのどの文字列でも区別できない（ブラウザで確かめた）。6→2、6→3（s5 を消去）、6→3 状態
- チューリング機械のページ: 足し算は 0〜299 の全部で n+1 になる、回文と aⁿbⁿ は a/b の長さ 0〜8 の全 511 個で正しく受理・はじく（ブラウザで確かめた）。ビジービーバー（A0:1RB A1:1R停止 B0:0RC B1:1RB C0:1LC C1:1LA）は 14 手で止まり 1 を 6 個書く（ページで数えた）
- JS の RegExp は `a**` を受け付けない（Nothing to repeat）が、このページは `(a*)*` と同じに扱う
- LP の答え: 最初の設定で (2, 6) 利益 36、作業時間 14 で (4.4, 4.8) 利益 37.2／整数なら (4, 5) 利益 37。Web 版と Python 版で一致
- pytest 13 本が通る（ナップサックは、ランダムな 100 問と元の荷物の重さ 0〜15 で、全部の組み合わせを試した答えと一致。ダイクストラ法は、ランダムな道の時間 100 通りでフロイド–ワーシャル法と全点の距離が一致）。以下は 9 本の時点の中身:（DFA 5 つを長さ 8〜10 までの全文字列で条件と突き合わせ、LP、シンプレックス法。シンプレックス法はランダムな 2 変数の問題 200 個で、角を全部調べる方法と最大値が一致）
- シンプレックス表のページで 4 例を最後まで解いた: パン屋 (0,0)→(0,7)→(2,6) で 36、変数 3 つ (0,0,0)→(5/2,0,0)→(2,0,1) で 13、分数の例 (22/5, 24/5) で 186/5、上限なしの例は「非有界」と出る。Python 版と同じ道のり
- 最短路のページ: ランダムな道の時間 60 通り × 出発地・目的地 72 組 = 4320 組で、フロイド–ワーシャル法と最短時間・道のりの長さが一致（ブラウザで確かめた）。最初の地図で 家 → 山 は 17 分（家 → 公園 → 病院 → 川 → 山）
- ナップサックのページ: 重さ 1〜15 のすべてで、表の答えと逆にたどった荷物が、全部の組み合わせ（2^6 通り）を試した最善と一致（ブラウザで確かめた）。重さ 10 では貪欲法が 19（テント・水筒）、最善は 20（寝袋・食料）
- 表のマスに `row` という class を付けたら、共通 CSS の `.row`（flex）に当たって表が崩れた。ページ内の class は共通 CSS の名前（row, chip, card, panel など）を避ける
- スマホ幅（375px）: パズルのページは確かめて直した（一覧を横並びに、2 列を 1 列に）。DFA・LP のページのスマホ幅は未確認

## 分かったこと・はまった点

- **無料プランでは、非公開リポジトリに Pages を付けられない**（API が 422「Your current plan does not support GitHub Pages for this repository」）。公開にすると付けられた
- P: ドライブの git は dubious ownership で止まるので、`git config --global --add safe.directory P:/project/automata_opt` を入れてある

## まだ決めていないこと（未定）

| 項目 | 状態 |
|---|---|
| 次の単元の順番 | 未定。候補（各フォルダの README の「次にやること」）: DFA の最小化／シンプレックス法の表、双対、最短路・ナップサック |
| スライド（liveslides）を作るか | 未定 |
| 教科書・参考書を決めるか | 未定 |
