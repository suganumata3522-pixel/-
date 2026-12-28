# -*- coding: utf-8 -*-
"""2025年改正の壁量計算と柱の小径 — 図版"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
F = []
BR = "#8a6a3a"; YEL = "#f3d27a"; WALLC = "#f7efe0"; PLY = "#e3c48f"; GLASS = "#cfe3f1"


# ── 計算（図の数値はすべてここから） ──
def Lw(Ai, w, A, C0=0.2): return Ai * C0 * w / (0.0196 * A)
def de(l, Wd): return 0.027 * l + 22.5 * Wd / l
def alpha_h(Ld, H0): return min(1.0, 3.5 * Ld / H0) if H0 > 3200 else 1.0


# ── 部品 ──
def house(f, cx, gy, w, fh, floors=1, rh=34, solar=False, ins=False, ground=True, roof="#9aa9b8", eave=14):
    """家の模式図。(cx,gy)=地面の中央。戻り値=軒の高さ y, 棟の高さ y"""
    top = gy - fh * floors; x0, x1 = cx - w / 2, cx + w / 2
    f.rect(x0, top, w, fh * floors, WALLC, "navy", 2.2)
    if ins:
        f.rect(x0 + 3, top + 3, 6, fh * floors - 6, YEL); f.rect(x1 - 9, top + 3, 6, fh * floors - 6, YEL); f.rect(x0 + 10, top + 3, w - 20, 6, YEL)
    for k in range(floors):
        y = top + fh * k
        if k: f.line(x0, y, x1, y, "navy", 2.2)
        for s in (-1, 1): f.rect(cx + s * w * 0.23 - w * 0.09, y + fh * 0.32, w * 0.18, fh * 0.36, GLASS, "navy", 1.5)
    f.poly([(x0 - eave, top), (cx, top - rh), (x1 + eave, top)], roof, "navy", 2.2)
    if solar:
        ex, ey = x1 + eave, top; P = lambda t, d: (cx + (ex - cx) * t + d * rh / math.hypot(ex - cx, rh), top - rh + rh * t - d * (ex - cx) / math.hypot(ex - cx, rh))
        f.poly([P(0.12, 3), P(0.86, 3), P(0.86, 10), P(0.12, 10)], "#24508a", "navy", 1.4)
        for t in (0.305, 0.49, 0.675): f.line(*P(t, 3), *P(t, 10), "white", 1.2)
    if ground: f.hatch(cx, gy, w + 44)
    return top, top - rh


def num(f, x, y, n, c="teal"): f.circle(x, y, 14, c, None); f.t(x, y, n, 17, "white", True)


def f01():
    f = Fig("hkr01_kawatta", 440, "屋根の重さの2区分をやめ、建物の実際の重さから壁の量を決めるようになりました。", "「必要壁量 ≦ 存在壁量（実際にある壁の量）」で確かめる流れは、改正後も同じです。")
    a, b = f.panels(["改正前：屋根の重さで表を引く", "改正後：建物の重さから計算する"], ["n", "t"], [1, 1.12])
    for cx, nm, rf, v in ((a.x0 + 112, "軽い屋根", "#cfd9e2", 29), (a.x1 - 112, "重い屋根", "#6f7f90", 33)):
        house(f, cx, 252, 104, 52, 2, 30, roof=rf); f.t(cx, 88, nm, 18, "navy", True); f.t(cx, 284, f"{v} cm/m^2", 20, "navy", True)
    f.t(a.cx, 318, "2階建ての1階の値。壁や断熱材の違いは入らない", 15.5, "slate", maxw=a.w - 10)
    cx = b.cx; tp, rg = house(f, cx, 252, 124, 52, 2, 34, solar=True, ins=True)
    L, R = b.x0 + 100, b.x1 - 106
    for x, y, s, px, py, an in ((L, 102, "屋根", cx - 34, tp - 14, "r"), (L, 172, "外壁・内壁", cx - 62, 172, "r"), (L, 226, "断熱材", cx - 56, 226, "r"), (R, 102, "太陽光発電", cx + 50, tp - 20, "l"), (R, 172, "窓", cx + 38, 174, "l"), (R, 226, "床・家具など", cx + 58, 201, "l")):
        f.leader(x + (6 if an == "r" else -6), y, px, py); f.t(x, y, s, 16.5, "orange", True, an)
    f.t(cx, 284, "全部の重さを足して計算", 20, "teald", True); f.t(cx, 318, "仕様が変われば、必要な壁の量も変わる", 15.5, "slate"); F.append(f)


def f02():
    f = Fig("hkr02_basho", 500, "壁の量と数え方、柱の太さ、高い階の扱いなどが変わりました。", "番号は、下の表の番号と同じです。")
    f.panels("木造の骨組で見る、主な変更点6つ"); x0, x1 = 318, 622; yg, y1, y2 = 372, 262, 152; H = 9
    cols = [x0, 394, 470, 546, x1]
    f.poly([(x0 - 26, y2 - 4), ((x0 + x1) / 2, y2 - 50), (x1 + 26, y2 - 4)], "#dfe6ed", "slate", 2)
    # 垂れ壁・腰壁（2階中央） / 合板（1階右） / 筋かい（1階左）
    f.rect(394, y2 + 4, 152, 24, "#cfe9e1", "teal", 1.6); f.rect(394, y1 - 38, 152, 34, "#cfe9e1", "teal", 1.6); f.rect(394, y2 + 28, 152, y1 - 38 - y2 - 28, GLASS)
    f.rect(546, y1 + 4, x1 - 546, yg - y1 - 8, PLY, BR, 1.6)
    f.line(x0 + 3, yg - 5, 394 - 3, y1 + 5, BR, 9)
    for x in cols:
        for a, b in ((y2, y1), (y1, yg)):
            if x == 470 and a == y2: continue
            f.rect(x - H / 2, a, H, b - a, WOOD, BR, 1.5)
    for y in (y2, y1, yg): f.rect(x0 - 10, y - 5, x1 - x0 + 20, 10, WOOD, BR, 1.5)
    f.hatch((x0 + x1) / 2, yg + 6, 380)
    I = [(1, 24, 108, "必要壁量", "建物の重さから求める", 436, y2 - 26, "l"), (3, 24, 206, "垂れ壁・腰壁など", "条件つきで数えてよい", 412, y1 - 20, "l"), (5, 24, 312, "筋かいと高い階", "3.2 m を超えると低減など", 350, 320, "l"),
         (6, 684, 108, "構造計算をする場合", "壁量計算は不要になる", None, None, "l"), (2, 684, 206, "柱の小径（太さ）", "建物の重さから求める", x1, 206, "l"), (4, 684, 312, "壁倍率の上限", "5倍以下 → 7倍以下", 596, 330, "l")]
    for n, x, y, s, u, px, py, an in I:
        num(f, x + 12, y, n); f.t(x + 34, y, s, 18, "navy", True, "l"); f.t(x + 34, y + 25, u, 15.5, "slate", a="l")
        if px: f.leader(x + 40 + tw(s, 18, True) if x < 400 else x - 8, y, px, py, "teal")
    F.append(f)


def f03():
    f = Fig("hkr03_naze", 420, "建物が重くなると、同じ揺れでも地震力が大きくなります。", "地震力は、重さに比例するからです。1.2倍は説明用の仮の値で、矢印の長さも同じ比です。")
    a, b = f.panels(["これまでの仕様の家", "断熱材・太陽光発電・重い窓の家"], ["n", "o"])
    for p, k, s in ((a, 1.0, False), (b, 1.2, True)):
        cx = p.cx + 46; tp, rg = house(f, cx, 262, 150, 62, 2, 38, solar=s, ins=s)
        L = 100 * k; X = cx - 75 - 22; f.arrow(X - L, tp + 5, X, tp + 5, "orange", 6, 16); f.t(X - L / 2, tp - 20, f"地震力 {k:.1f}", 18, "orange", True)
        f.t(cx, 298, f"重さ {k:.1f}" + ("" if s else "（基準）"), 19, "navy", True)
    f.t(b.x0 + 14, 210, "黄色：断熱材", 15.5, "slate", a="l"); f.t(b.x0 + 14, 236, "屋根の青：太陽光", 15.5, "slate", a="l"); F.append(f)


def f04():
    f = Fig("hkr04_shiki", 490, "地震力を「壁1cmの強さ」で割り、さらに床面積で割った値が L_w です。", "壁の強さは、壁倍率1の壁で表します。長さ1mで 1.96 kN、1cmなら 0.0196 kN です。")
    y = 52; f.t(330, y, "L_w", 29, "navy", True, "r"); f.t(355, y, "＝", 27, "navy", True); f.t(500, y - 24, "A_i・C_0・Σw_i", 27, "orange", True); f.line(384, y, 616, y, "navy", 2.6)
    f.t(456, y + 26, "0.0196", 27, "purple", True); f.t(514, y + 26, "・", 27, "navy", True); f.t(556, y + 26, "A_{fi}", 27, "teald", True)
    f.t(646, y, "〔cm/m^2〕", 18, "slate", a="l")
    a, b, c = f.panels(["① その階に働く地震力", "② 壁1cmあたりの強さ", "③ 床1m^2あたりに直す"], ["o", "n", "t"], y=112, hh=48, size=20)
    cx = a.cx + 34; tp, _ = house(f, cx, 336, 120, 74, 1, 34); f.arrow(cx - 154, tp + 4, cx - 80, tp + 4, "orange", 6, 15); f.t(cx - 122, tp - 22, "A_i・C_0・Σw_i", 18, "orange", True); f.t(a.cx, 376, "重さ × 揺れの割合〔kN〕", 16.5, "navy", True)
    x0 = b.cx - 78; f.rect(x0, 236, 150, 100, PLY, BR, 2); f.rect(x0 + 66, 236, 9, 100, "purple"); f.hatch(b.cx - 3, 338, 190); f.arrow(x0 - 48, 242, x0 - 6, 242, "purple", 4, 12)
    f.leader(b.cx + 40, 212, x0 + 71, 240, "purple"); f.t(b.cx + 6, 200, "1cm → 0.0196 kN", 17, "purple", True); f.t(b.cx, 376, "壁1m なら 1.96 kN（壁倍率1）", 16.5, "navy", True)
    x0, y0, g = c.cx - 90, 214, 30
    for i in range(6):
        for j in range(4): f.rect(x0 + i * g, y0 + j * g, g, g, F_T if (i, j) == (2, 1) else "white", "slate", 1.1)
    f.rect(x0, y0, 6 * g, 4 * g, "none", "navy", 3); f.rect(x0 + 2 * g, y0 + g, g, g, "none", "teal", 3); f.t(c.cx, 352, "ます目1つ ＝ 1 m^2", 16, "teald", True); f.t(c.cx, 376, "床面積 A_{fi}〔m^2〕で割る", 16.5, "navy", True); F.append(f)


def f05():
    f = Fig("hkr05_omosa", 470, "Σw_i は、その階の高さの真ん中より上にある重さの合計です。", "赤い点線より上の、オレンジ色の部分を数えます。壁の重さは上下に半分ずつ分かれます。")
    a, b = f.panels(["2階の Σw_i に入る重さ", "1階の Σw_i に入る重さ"], ["n", "t"])
    for p, k in ((a, 2), (b, 1)):
        cx = p.cx - 50; w = 190; gy, m, tp = 370, 258, 146; hf = 112
        x0, x1 = cx - w / 2, cx + w / 2; cut = tp + hf / 2 if k == 2 else m + hf / 2; col = "#f6cfae"
        f.rect(x0, cut, w, gy - cut, "#f3f6f9"); f.rect(x0, tp, w, cut - tp, "#fdefe3"); f.poly([(x0 - 18, tp), (cx, tp - 46), (x1 + 18, tp)], col, "orange", 2.4)
        for x in (x0, x1 - 11):
            f.rect(x, tp, 11, cut - tp, col, "orange", 1.6); f.rect(x, cut, 11, gy - cut, "#dde5ec", "slate", 1.4)
        f.rect(x0, m - 6, w, 12, col if k == 1 else "#dde5ec", "orange" if k == 1 else "slate", 1.8)
        f.line(x0 - 34, cut, x1 + 34, cut, "red", 2, "8 5"); f.hatch(cx, gy, w + 60)
        yy = (tp, m) if k == 2 else (m, gy); xd = x1 + 52
        f.line(x1 + 22, yy[0], xd + 8, yy[0], "slate", 1.1); f.line(x1 + (10 if k == 2 else 32), yy[1], xd + 8, yy[1], "slate", 1.1)
        f.vdim(xd, yy[0], cut, "階高の半分", size=15); f.vdim(xd, cut, yy[1], "階高の半分", size=15)
        f.t(cx, tp - 66, "天井断熱材・太陽光も含む", 16.5, "orange", True); f.t(cx, tp - 17, "屋根", 16, "navy", True); f.t(cx, tp + 28, "2階の壁（上半分）", 16, "navy", True)
        if k == 1:
            f.t(cx, tp + 72, "2階の壁（下半分）", 16, "navy", True); f.t(cx, m + 20, "2階の床・積載荷重", 16, "navy", True); f.t(cx, gy - 24, "1階の壁（下半分）", 15.5, "slate")
        else: f.t(cx, m - 22, "2階の壁（下半分）", 15.5, "slate"); f.t(cx, m + 50, "1階", 16, "slate")
    f.t(b.cx - 50, 300, "1階の壁（上半分）", 16, "navy", True); F.append(f)


def f06():
    f = Fig("hkr06_reidai", 440, "重さが2割増えると、地震に対する必要壁量も2割増えます。", "平屋の例です。重さは説明用の仮の値です。風の必要壁量は別に求めます。")
    a, b, c = f.panels(["重さ 100 kN の場合", "重さ 120 kN の場合", "必要壁量 L_w の比較"], ["n", "o", "t"], [1, 1, 0.95])
    v = [Lw(1, 100, 50), Lw(1, 120, 50)]
    for p, w, s, r in ((a, 100, False, v[0]), (b, 120, True, v[1])):
        house(f, p.cx, 196, 150, 62, 1, 38, solar=s, ins=s); f.t(p.cx, 222, "50 m^2", 16, "slate")
        f.eq(p.cx, 262, f"\\frac{{1.0 × 0.2 × {w}}}{{0.0196 × 50}} ＝ \\frac{{{0.2 * w:.0f}}}{{0.98}}", 18, "navy"); f.t(p.cx, 312, f"約{r:.1f} cm/m^2", 19, "teald" if not s else "orange", True)
        f.t(p.cx, 340, f"必要壁量 約{r * 50 / 100:.1f} m", 17, "navy", True)
    s = 7.6; y0 = 312
    for x, q, col, n in ((c.cx - 58, v[0], "teal", "100 kN"), (c.cx + 58, v[1], "orange", "120 kN")):
        f.rect(x - 30, y0 - q * s, 60, q * s, _c(col)); f.t(x, y0 - q * s - 16, f"{q:.1f}", 20, col, True); f.t(x, y0 + 20, n, 16.5, "navy", True)
    f.line(c.x0 + 30, y0, c.x1 - 30, y0, "navy", 2.2); f.t(c.cx + 58, 220, "1.2倍", 19, "white", True); F.append(f)


def f07():
    f = Fig("hkr07_hikaku", 460, "この仕様の例では、改正前の表より1階は約1.4倍、2階は約1.3倍になります。", "仕様が変われば倍率も変わります。どの家でもこの倍率になるわけではありません。")
    a, b = f.panels(["国の資料の入力例", "床面積に乗ずる数値〔cm/m^2〕"], ["n", "t"], [1, 1.35])
    cx = a.cx; house(f, cx, 236, 128, 52, 2, 36, solar=True, ins=True); f.t(cx - 84, 158, "2.86 m", 15.5, "slate", a="r"); f.t(cx - 84, 210, "3.00 m", 15.5, "slate", a="r"); f.t(cx + 84, 158, "50 m^2", 15.5, "slate", a="l"); f.t(cx + 84, 210, "50 m^2", 15.5, "slate", a="l")
    f.lines(cx, 270, ["瓦屋根（ふき土無）・サイディング", "太陽光発電設備等 260 N/m^2", "断熱材：天井 100、外壁 70 N/m^2"], 16, "navy", lh=1.6, maxw=a.w - 6)
    y0, s = 324, 4.5
    for gx, n, old, new in ((b.x0 + 140, "1階", 33, 46), (b.x0 + 370, "2階", 21, 28)):
        for dx, v, col, l in ((-46, old, "#9aa9b8", "改正前"), (46, new, TEAL, "改正後")):
            f.rect(gx + dx - 34, y0 - v * s, 68, v * s, col); f.t(gx + dx, y0 - v * s - 16, v, 21, "slate" if dx < 0 else "teald", True); f.t(gx + dx, y0 - 16, l, 15.5, "navy" if dx < 0 else "white", True)
        f.t(gx, y0 + 26, n, 19, "navy", True); f.t(gx - 46, y0 - new * s - 16, f"約{new / old:.1f}倍", 18, "orange", True)
    f.line(b.x0 + 30, y0, b.x1 - 30, y0, "navy", 2.2); f.t(b.x0 + 370, 98, "改正前＝重い屋根の表の値", 15.5, "slate"); F.append(f)


def f08():
    f = Fig("hkr08_hashira", 480, "柱が長いほど、また支える重さが大きいほど、太い柱が必要です。", "右は、横架材間の距離 ℓ を2700mmとした計算例です。重さは仮の値です。縦軸・横軸は0から始めていません。")
    a, b = f.panels(["柱の小径と、式に入れる値", "重さ W_d と必要な柱の小径"], ["n", "t"], [1, 1.25])
    x = a.x0 + 150; f.rect(x - 90, 112, 180, 26, WOOD, BR, 2); f.rect(x - 90, 290, 180, 22, WOOD, BR, 2); f.rect(x - 13, 138, 26, 152, WOOD, BR, 2)
    for i in range(6): f.arrow(x - 75 + i * 30, 84, x - 75 + i * 30, 108, "orange", 3, 9)
    f.t(x + 100, 94, "重さ W_d", 17, "orange", True, "l"); f.t(x + 100, 125, "梁などの横架材", 15.5, "slate", a="l"); f.t(x + 100, 301, "土台など", 15.5, "slate", a="l")
    f.vdim(x - 52, 138, 290, "ℓ", size=20, side="l"); f.arrow(x - 40, 214, x - 15, 214, "teal", 2.4, 9); f.arrow(x + 40, 214, x + 15, 214, "teal", 2.4, 9); f.t(x + 48, 214, "d_e（柱の小径）", 17, "teald", True, "l")
    f.eq(a.cx, 366, "\\frac{d_e}{ℓ} ＝ 0.027 ＋ \\frac{22.5 W_d}{ℓ^2}", 21, "navy")
    X = lambda w: b.x0 + 82 + (w - 1000) / 5000 * 350; Y = lambda d: 322 - (d - 70) * 3.7
    f.line(X(1000), Y(70), X(6100), Y(70), "slate", 2); f.line(X(1000), Y(70), X(1000), Y(132), "slate", 2)
    for w in range(1000, 6001, 1000): f.line(X(w), Y(70), X(w), Y(70) + 6, "slate", 1.6); f.t(X(w), Y(70) + 20, w, 15, "slate")
    for d, s in ((105, "105角"), (120, "120角")): f.line(X(1000), Y(d), X(6000), Y(d), "slate", 1.5, "6 5"); f.t(X(1000) - 9, Y(d), d, 16, "navy", True, "r"); f.t(X(1000) + 12, Y(d) - 14, s, 16, "slate", a="l")
    f.t(X(1000) - 9, Y(80), 80, 15, "slate", a="r"); f.t(b.cx + 20, Y(70) + 46, "単位面積あたりの重さ W_d〔N/m^2〕", 15.5, "slate"); f.t(b.x0 + 14, 82, "必要な小径 d_e〔mm〕", 15.5, "slate", a="l")
    f.curve([(X(w), Y(de(2700, w))) for w in range(1000, 6001, 100)], "teal", 3.4); p = (X(3000), Y(de(2700, 3000))); f.line(p[0], p[1], p[0], Y(70), "red", 1.6, "5 4"); f.circle(*p, 6, "red", None)
    f.t(p[0] + 14, p[1] + 20, f"{de(2700, 3000):.1f} mm", 19, "red", True, "l"); f.t(p[0] + 14, p[1] + 44, "→ 105角なら足りる", 16, "red", a="l"); F.append(f)


def frame_wall(f, x0, x1, yt, yb, posts, h=10):
    for y in (yt - 14, yb): f.rect(x0 - 14, y, x1 - x0 + 28, 14, WOOD, BR, 1.8)
    for x in posts: f.rect(x - h / 2, yt, h, yb - yt, WOOD, BR, 1.6)


def f09():
    f = Fig("hkr09_jun", 480, "柱と間柱に釘で留めた面材や、窓の上下の壁も、条件を満たせば数えられます。", "面材とは、合板や石こうボードのような板のことです。木ずりにも同様の規定があります。")
    a, b = f.panels(["準耐力壁（面材）", "垂れ壁・腰壁（面材）"], ["n", "t"], [1, 1.2]); yt, yb = 116, 316; H = yb - yt
    x0, x1 = a.x0 + 150, a.x0 + 262; frame_wall(f, x0, x1, yt, yb, [x0, (x0 + x1) / 2, x1]); f.rect(x0 - 3, yt + 20, x1 - x0 + 6, H * 0.82, "#cfe9e1", "teal", 2.4, op=0.82)
    for yy in range(int(yt + 34), int(yt + 20 + H * 0.82), 24):
        for x in (x0, (x0 + x1) / 2, x1): f.circle(x, yy, 2.4, "navy", None)
    f.vdim(x0 - 36, yt, yb, "内法", size=16, side="l", ext=x0 - 14); f.t(x0 - 46, yt + H / 2 + 24, "寸法", 16, "slate", a="r"); f.vdim(x1 + 30, yt + 20, yt + 20 + H * 0.82, "80%以上", size=17, c="teald", side="r", ext=x1 + 5)
    f.dim(x0, x1, 350, "90cm以上", c="teald"); f.leader(x1 + 44, 300, x1, yt + 34 + 24 * 6, "slate"); f.t(x1 + 50, 300, "点は釘", 15.5, "slate", a="l")
    xs = [b.x0 + 40, b.x0 + 110, b.x0 + 230, b.x0 + 300]; frame_wall(f, xs[0], xs[-1], yt, yb, xs)
    for k in (0, 2): f.rect(xs[k] + 5, yt, xs[k + 1] - xs[k] - 10, H, PLY, BR, 1.4); f.lines((xs[k] + xs[k + 1]) / 2, yt + 74, ["耐", "力", "壁"], 17, "navy", True, lh=1.35)
    for u, v, s in ((yt, 40, "垂れ壁"), (yb - 66, 66, "腰壁")): f.rect(xs[1] + 5, u, 110, v, "#cfe9e1", "teal", 2.2); f.t((xs[1] + xs[2]) / 2, u + v / 2, s, 17, "teald", True)
    f.rect(xs[1] + 5, yt + 40, 110, H - 106, GLASS); f.t((xs[1] + xs[2]) / 2, yt + 86, "窓", 17, "blue")
    X = xs[-1] + 34; f.vdim(X, yt, yt + 40, "36cm以上", size=16, c="teald", ext=xs[-1] + 14); f.vdim(X, yb - 66, yb, "36cm以上", size=16, c="teald", ext=xs[-1] + 14); f.dim(xs[1], xs[2], 350, "90cm〜2m", c="teald")
    f.lines(X - 6, yt + 78, ["両側に耐力壁か", "準耐力壁が必要"], 15.5, "orange", True, "l", lh=1.45); F.append(f)


def f10():
    f = Fig("hkr10_hanbun", 470, "準耐力壁等で必要壁量の半分を超えて数えるなら、確認する項目が増えます。", "比べるのは、各階・各方向ごとです。1か所でも半分を超えたら、全体を「半分超」として扱います。")
    a, b = f.panels(["半分以下の場合", "半分を超える場合"], ["t", "o"])
    for p, j, t, rows in ((a, 0.30, 0.80, [("四分割法", "耐力壁だけで確かめる"), ("柱頭・柱脚の接合部", "耐力壁だけで確かめる ※"), ("柱が折れないこと", "追加の確認は不要")]), (b, 0.65, 0.45, [("四分割法", "準耐力壁等も含める"), ("柱頭・柱脚の接合部", "準耐力壁等も含める"), ("柱が折れないこと", "確認が必要")])):
        x0 = p.x0 + 40; W1 = 330; y = 134; f.rect(x0, y, W1 * j, 44, "#7cc4b6", "teal", 2); f.rect(x0 + W1 * j, y, W1 * t, 44, PLY, BR, 2); f.t(x0 + W1 * j / 2, y + 22, "準耐力壁等", 16.5, "navy", True, maxw=W1 * j - 4); f.t(x0 + W1 * (j + t / 2), y + 22, "耐力壁", 17, "navy", True)
        for v, s, c in ((0.5, "半分", "red"), (1.0, "必要壁量", "navy")): f.line(x0 + W1 * v, y - 14, x0 + W1 * v, y + 56, c, 2.2, "6 4"); f.t(x0 + W1 * v, y - 28, s, 16, c, True)
        f.line(x0, y - 14, x0, y + 56, "navy", 2.2); f.t(x0, y + 72, "0", 15, "slate")
        for i, (k, v) in enumerate(rows):
            yy = 244 + i * 44; red = p is b
            if i: f.line(p.x0 + 14, yy - 22, p.x1 - 14, yy - 22, "line", 1.2)
            f.t(p.x0 + 22, yy, k, 16.5, "navy", True, "l"); f.t(p.x1 - 22, yy, v, 16.5, "orange" if red else "teald", True, "r")
    f.t(a.cx, 370, "※ 壁倍率1.5倍を超える準耐力壁等は、その倍率を入れて確かめる", 14.5, "slate", maxw=a.w); F.append(f)


def f11():
    f = Fig("hkr11_sujikai", 470, "高さが3.2mを超える筋かいの壁は、壁倍率を低減して数えます。", "幅が同じまま背が高くなると、筋かいが立ってきて、横からの力に効きにくくなるためです。")
    a, b = f.panels(["3.2m以下と、超えた場合", "低減係数 α_h（柱の間隔 910mm）"], ["n", "t"], [1, 1.15]); yb = 330; s = 0.052
    for cx, H0, col in ((a.x0 + 120, 2900, "teal"), (a.x0 + 300, 3500, "orange")):
        w = 910 * s * 1.3; h = H0 * s * 1.0; x0, x1 = cx - w / 2, cx + w / 2; yt = yb - h
        f.line(x0 + 3, yb - 3, x1 - 3, yt + 5, BR, 9)
        for x in (x0, x1): f.rect(x - 5, yt, 10, h, WOOD, BR, 1.6)
        f.rect(x0 - 14, yt - 5, w + 28, 12, WOOD, BR, 1.6); f.rect(x0 - 14, yb - 5, w + 28, 12, WOOD, BR, 1.6); f.vdim(x1 + 28, yt - 5, yb - 5, f"H_0 {H0 / 1000:.1f}m", size=16, ext=x1 + 14)
        f.t(cx, yt - 28, "低減なし" if H0 <= 3200 else f"{alpha_h(910, H0):.2f}倍", 19, col, True)
        f.dim(x0, x1, yb + 24, "L_d", size=16)
    X = lambda h: b.x0 + 78 + (h - 2600) / 1500 * 370; Y = lambda v: 318 - (v - 0.7) * 600
    f.line(X(2600), Y(0.7), X(4100), Y(0.7), "slate", 2); f.line(X(2600), Y(0.7), X(2600), Y(1.06), "slate", 2)
    for h in (2800, 3200, 3600, 4000): f.line(X(h), Y(0.7), X(h), Y(0.7) + 6, "slate", 1.6); f.t(X(h), Y(0.7) + 20, f"{h / 1000:.1f}", 15, "slate")
    for v in (0.8, 0.9, 1.0): f.line(X(2600) - 5, Y(v), X(2600), Y(v), "slate", 1.6); f.t(X(2600) - 11, Y(v), f"{v:.1f}", 15, "slate", a="r")
    f.line(X(3200), Y(1.0), X(3200), Y(0.7), "slate", 1.4, "5 4"); f.curve([(X(h), Y(alpha_h(910, h))) for h in range(2600, 4001, 10)], "teal", 3.4)
    p = (X(3500), Y(alpha_h(910, 3500))); f.circle(*p, 6, "orange", None); f.t(p[0] + 12, p[1] - 14, "3.5 m → 0.91", 18, "orange", True, "l"); f.t(b.cx + 20, Y(0.7) + 46, "横架材の上端どうしの高さ H_0〔m〕", 15.5, "slate"); f.eq(X(2660), Y(0.80), "α_h ＝ \\frac{3.5 L_d}{H_0}", 21, "navy", "l"); f.t(X(2900), Y(1.0) - 18, "1.0（低減なし）", 16, "teald", True); F.append(f)


def f12():
    f = Fig("hkr12_menseki", 450, "200m^2は「審査を省略できる範囲」、300m^2は「壁量計算を使える範囲」です。", "別の話の数字です。審査が省略される平屋でも、壁量などの基準は守らなければなりません。")
    a, b = f.panels(["確認申請で、構造の審査は？", "構造は、壁量計算で確かめられる？"], ["n", "t"])
    for p, lim, ok, tg, tn in ((a, 200, ("平屋",), "省略", "審査あり"), (b, 300, ("平屋", "2階建て"), "使える", "構造計算が必要")):
        x0, x1, y0, rh = p.x0 + 82, p.x1 - 22, 96, 60; X = lambda v: x0 + (x1 - x0) * v / 400
        for i, n in enumerate(("3階建て", "2階建て", "平屋")):
            y = y0 + i * rh; good = n in ok; f.t(x0 - 10, y + rh / 2, n, 16.5, "navy", True, "r"); f.rect(x0, y, X(400) - x0, rh - 4, "#fdefe3")
            if good: f.rect(x0, y, X(lim) - x0, rh - 4, "#bfe5da")
        for i, n in enumerate(("3階建て", "2階建て", "平屋")):
            yy = y0 + i * rh + rh / 2 - 2
            if n in ok: f.t(X(lim / 2), yy, tg, 19, "teald", True); f.t(X((lim + 400) / 2), yy, tn if lim == 200 else "構造計算", 19 if lim == 200 else 16, "orange", True)
            else: f.t(X(200), yy, tn, 19, "orange", True)
        yb = y0 + 3 * rh; f.line(x0, yb, x1, yb, "slate", 2)
        for v in (0, 100, 200, 300, 400): f.line(X(v), yb, X(v), yb + 6, "slate", 1.6); f.t(X(v), yb + 20, v, 18 if v == lim else 15, "red" if v == lim else "slate", v == lim)
        f.line(X(lim), y0 + rh * (3 - len(ok)), X(lim), yb, "red", 2.4); f.t((x0 + x1) / 2, yb + 46, "延べ面積〔m^2〕", 15.5, "slate")
    f.t(a.cx, 348, "建築士が設計した、平屋かつ200m^2以下（新3号）", 15.5, "slate", maxw=a.w - 6); f.t(b.cx, 348, "2階以下・300m^2以下・高さ16m以下", 15.5, "slate", maxw=b.w - 6); F.append(f)


def f13():
    f = Fig("hkr13_keika", 460, "経過措置は終わっています。見るのは確認済証の日でなく、着工した日です。", "対象の基準は壁量と柱の小径、対象の建物は延べ面積300m^2以内の旧4号建築物でした。")
    f.panels("改正前の壁量・柱の小径の基準によることができた期間"); X1, X2 = 330, 610; y0, y1 = 122, 346
    f.rect(X1, y0, X2 - X1, y1 - y0, "#e0f1eb"); f.rect(X2, y0, 900 - X2, y1 - y0, "#fdefe3")
    for x, s in ((X1, "2025年4月1日 施行"), (X2, "2026年3月31日 終了")): f.line(x, y0 - 8, x, y1, "red", 2.4); f.t(x, y0 - 26, s, 17, "red", True)
    R = [("期間内に着工", 390, 500, "teal", "改正前の基準でもよかった", 470, "m"), ("着工が遅れた", 480, 690, "orange", "改正後の基準に適合するかを確認", 757, "m"), ("申請も着工も終了後", 660, 770, "orange", "改正後の基準", 730, "m")]
    for i, (n, xa, xb, c, s, tx, an) in enumerate(R):
        y = 152 + i * 74; f.t(30, y + 8, n, 18, "navy", True, "l"); f.line(xa, y, xb, y, c, 4); f.circle(xa, y, 8, "white", c, 3); f.poly([(xb, y - 11), (xb + 11, y + 8), (xb - 11, y + 8)], _c(c)); f.t(tx, y + 25, s, 16.5, "teald" if c == "teal" else c, True)
        if i: f.line(24, y - 36, 900, y - 36, "line", 1.3)
    f.circle(48, 360, 7, "white", "slate", 2.6); f.t(62, 360, "確認済証の交付", 15.5, "slate", a="l"); f.poly([(212, 351), (221, 367), (203, 367)], SLATE); f.t(228, 360, "着工", 15.5, "slate", a="l"); F.append(f)


def f14():
    f = Fig("hkr14_gokai", 486, "重さしだいで壁の量は変わります。壁量のほかにも、確かめる項目があります。", "左の図は仕様どうしの比較です。軽い仕様でも、改正前の表より小さいとは限りません。")
    a, b, c = f.panels(["一律に厳しくなった", "太陽光は後から載せても同じ", "壁量だけ見ればよい"], ["r", "r", "r"], size=17.5)
    for p in (a, b, c): f.cross(p.x0 + 18, 27, 6.5, w=4)
    s = 74
    for cx, w, sol, h, col, n in ((a.cx - 62, 74, False, 32, "teal", "軽い仕様"), (a.cx + 74, 74, True, 66, "orange", "重い仕様")):
        house(f, cx, 190, w, 34, 2, 22, solar=sol, ground=False, eave=8, roof="#cfd9e2" if not sol else "#6f7f90"); f.rect(cx - 26, 290 - h, 52, h, _c(col)); f.t(cx, 306, n, 16.5, col, True)
    f.line(a.x0 + 24, 290, a.x1 - 24, 290, "navy", 2)
    f.t(a.cx + 6, 208, "必要壁量", 15.5, "slate")
    house(f, b.cx, 238, 116, 48, 2, 34, solar=True); f.t(b.x1 - 6, 108, "＋13 kN", 19, "orange", True, "r"); f.lines(b.cx, 272, ["1階の必要壁量が", "約1.3 m 増える"], 17, "orange", True, lh=1.5); f.lines(b.cx, 324, ["壁倍率1に直した長さ。縦横それぞれに必要", "（260 N/m^2 × 50 m^2 の例）"], 14.5, "slate", lh=1.45, maxw=b.w - 4)
    for (x, y, k, u) in ((c.x0 + 8, 112, "壁量", "足りるか"), (c.x0 + 8, 160, "四分割法", "偏りはないか"), (c.x0 + 8, 208, "接合部", "引き抜けないか"), (c.x0 + 8, 256, "柱の小径", "細すぎないか")):
        f.rect(x, y, c.w - 16, 40, "#ecf6f3"); f.check(x + 22, y + 20, 8, w=3.2); f.t(x + 42, y + 20, k, 17, "navy", True, "l"); f.t(c.x1 - 18, y + 20, u, 15.5, "slate", a="r")
    for p, s in ((a, "実際の重さに合わせた"), (b, "重さが増えたら確かめ直す"), (c, "4つとも確かめる")): f.check(p.x0 + 20, 372, 9, w=3.6); f.t(p.x0 + 38, 372, s, 18, "teald", True, "l", maxw=p.w - 44)
    F.append(f)


def f15():
    f = Fig("hkr15_mondai", 380, "L_w、必要壁量、壁倍率2.5の壁の長さを求めてください。", "いずれも地震に対する値です。重さは説明用の仮の値です。")
    a, b = f.panels(["平屋の住宅", "式に入れる値"], ["n", "o"], [1.1, 1]); cx = a.cx
    house(f, cx, 226, 200, 84, 1, 44); f.t(cx, 262, "床面積 60 m^2", 18, "navy", True)
    f.arrow(cx - 200, 146, cx - 124, 146, "orange", 6, 15); f.t(cx - 172, 120, "地震力", 18, "orange", True)
    for i, (k, v) in enumerate((("負担する重さ Σw_i", "150 kN"), ("標準せん断力係数 C_0", "0.2"), ("A_i（平屋）", "1.0"), ("床面積 A_{fi}", "60 m^2"), ("使う壁の壁倍率", "2.5"))):
        y = 88 + i * 44; f.t(b.x0 + 24, y, k, 17.5, "navy", a="l"); f.t(b.x1 - 24, y, v, 19, "orange", True, "r"); f.line(b.x0 + 14, y + 22, b.x1 - 14, y + 22, "line", 1.2)
    F.append(f)


def f16():
    r = Lw(1, 150, 60); f = Fig("hkr16_kaitou", 480, "地震に対する必要壁量は約15.3m。壁倍率2.5なら各方向に約6.1mです。", "幅0.91mの壁を各方向に8枚置いた例。存在壁量 0.91 × 8 × 2.5 ＝ 18.2m で、地震に対して足ります。")
    a, b = f.panels(["計算", "壁を両方向に配る（平面図）"], ["n", "t"], [1, 1.1])
    f.eq(a.cx, 112, "L_w ＝ \\frac{1.0 × 0.2 × 150}{0.0196 × 60}", 21); f.eq(a.cx, 174, "＝ \\frac{30}{1.176}", 21); f.t(a.cx, 224, f"約{r:.1f} cm/m^2", 22, "teald", True); f.line(a.x0 + 30, 250, a.x1 - 30, 250, "line", 1.4)
    f.t(a.cx, 276, f"必要壁量 {r:.1f} × 60 ＝ 約1530 cm", 18, "navy", True, maxw=a.w - 10); f.t(a.cx, 308, f"＝ 約{r * 60 / 100:.1f} m", 22, "teald", True); f.t(a.cx, 346, f"壁倍率2.5なら {r * 60 / 100:.1f} ÷ 2.5 ＝ 約{r * 60 / 250:.1f} m", 17, "navy", maxw=a.w - 10)
    m = 32; x0, y0 = b.cx - 5 * m, 104; w = 0.91 * m; f.rect(x0, y0, 10 * m, 6 * m, "white", "#9aa9b8", 5)
    for y in (0, 6):
        for x in (0.0, 2.73, 6.36, 9.09): f.line(x0 + x * m, y0 + y * m, x0 + x * m + w, y0 + y * m, "blue", 9)
    for x, ys in ((0, (0, 2.545, 5.09)), (10, (0, 2.545, 5.09)), (5, (0.6, 4.49))):
        if x == 5: f.line(x0 + x * m, y0, x0 + x * m, y0 + 6 * m, "#9aa9b8", 3)
        for y in ys: f.line(x0 + x * m, y0 + y * m, x0 + x * m, y0 + y * m + w, "orange", 9)
    f.dim(x0, x0 + 10 * m, 324, "10 m"); f.vdim(x0 - 24, y0, y0 + 6 * m, "6 m", side="l")
    f.line(b.cx - 190, 356, b.cx - 166, 356, "blue", 9); f.t(b.cx - 158, 356, "横方向に効く壁", 16, "blue", True, "l"); f.line(b.cx + 14, 356, b.cx + 38, 356, "orange", 9); f.t(b.cx + 46, 356, "縦方向に効く壁", 16, "orange", True, "l"); F.append(f)


from kf import _c
for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13, f14, f15, f16): fn()
if __name__ == "__main__": render(F, os.path.join(HERE, "fig"))
