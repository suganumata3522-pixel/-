# -*- coding: utf-8 -*-
"""影響線 — 図版。影響線はすべて il.py（荷重1を動かしてソルバーで解いた点列）から描く"""
from il import *
from kf import *
F = []
GO = "#edc3a4"      # 動かす前後の荷重（うすい橙）
IL = {"RA": ("teal", F_T), "RB": ("teal", F_T), "M": ("red", F_M), "Q": ("blue", F_Q)}


def XX(X0, X1, L=8.0): return lambda v: X0 + (X1 - X0) * v / L


def ild(f, kind, X0, X1, y, sc, L=8.0, c=2.0, w=3):
    """影響線を描く（＋を上）。y=基線、sc=px/高さ1。戻り値 (X, 高さ→y)"""
    X = XX(X0, X1, L); p = [(X(a), y - v * sc) for a, v in il(kind, L, c)]; col, fl = IL[kind]
    f.poly([(X0, y)] + p + [(X1, y)], fl, None); f.poly([(X0, y)] + p + [(X1, y)], "none", col, w, closed=False); f.line(X0, y, X1, y, "navy", 2.2)
    return X, lambda v: y - v * sc


def dot(f, x, y, c="red", r=5.5): f.circle(x, y, r, c, "white", 1.8)
def sb(f, X0, X1, y, s=0.85): f.beam(X0, X1, y); f.support("pin", X0, y + 3.5, s=s); f.support("roller", X1, y + 3.5, s=s)
def ab(f, X0, X1, y): f.t(X0 - 24, y, "A", 19, "navy", True); f.t(X1 + 24, y, "B", 19, "navy", True)


def eye(f, x, y, c="purple", s=1.0):
    """見る場所の目印（目の形）"""
    f.path(f"M {x - 15 * s:.1f} {y:.1f} Q {x:.1f} {y - 15 * s:.1f} {x + 15 * s:.1f} {y:.1f} Q {x:.1f} {y + 15 * s:.1f} {x - 15 * s:.1f} {y:.1f} Z", c, 2.4, "white"); f.circle(x, y, 4.2 * s, c, None)


def cmark(f, x, y, s="C", c="purple"): f.circle(x, y, 6, "white", c, 3); f.t(x, y + 24, s, 19, c, True)


def man(f, x, y, c):
    f.circle(x, y - 62, 9, c, None); f.line(x, y - 53, x, y - 24, c, 6, cap="round")
    for d in (-1, 1): f.line(x, y - 24, x + d * 8, y - 3, c, 4.5, cap="round"); f.line(x, y - 48, x + d * 11, y - 32, c, 3.6, cap="round")


def f01():
    f = Fig("eik01_toha", 432, "人の位置を横軸に、左端の体重計の目盛りを縦軸にした図が、左端の反力の「影響線」です。", "見るのは左端の1か所だけ。動くのは人（荷重）のほうです。板の重さは除いて考えます。")
    a, b = f.panels(["板の橋を渡る人と、左端の体重計", "体重計の目盛りを、人の位置ごとに記録"], ["n", "t"])
    X0, X1, y = a.x0 + 62, a.x1 - 62, 194; X = XX(X0, X1)
    f.rect(X0 - 18, y, X1 - X0 + 36, 13, WOOD, "#8a6a3a", 2)
    f.rect(X0 - 30, y + 15, 60, 24, "#d8efe9", "teal", 2.4, 4); f.t(X0, y + 27, "体重計", 14.5, "teald", True)
    f.poly([(X1 - 20, 286), (X1 - 12, y + 15), (X1 + 12, y + 15), (X1 + 20, 286)], CONC, "slate", 2); f.poly([(X0 - 28, 286), (X0 - 22, y + 41), (X0 + 22, y + 41), (X0 + 28, 286)], CONC, "slate", 2); f.hatch(a.cx, 287, a.w - 30)
    for v, c, s in ((0, "orange", "①"), (4, GO, "②"), (8, GO, "③")): man(f, X(v), y, c); f.t(X(v), 104, s, 19, "orange", True)
    for u, v in ((1.0, 3.0), (5.0, 7.0)): f.arrow(X(u), 160, X(v), 160, "orange", 2.4, 10, dash="6 5")
    f.t(a.cx, 322, "右へ歩くほど、左端の体重計は軽くなる", 17, "navy", True)
    X0, X1 = b.x0 + 62, b.x1 - 62; X, Y = ild(f, "RA", X0, X1, 262, 132)
    for v, s, m, dx, dy in ((0, "1（体重の全部）", "①", 14, -6), (4, "0.5（半分）", "②", 12, -14), (8, "0", "③", 0, -18)):
        e = eta("RA", float(v)); f.line(X(v), Y(e), X(v), 262, "teal", 1.6, "5 4"); dot(f, X(v), Y(e), "teal"); f.t(X(v) + dx, Y(e) + dy, s, 17, "teald", True, "l" if dx else "m"); f.t(X(v), 284, m, 18, "orange", True)
    f.t(b.cx, 322, "横軸：人の位置　／　縦軸：左端の反力の割合", 16.5, "slate", maxw=b.w - 8); F.append(f)


def f02():
    f = Fig("eik02_idou", 416, "荷重の位置が変わると、同じ梁でも反力や曲げモーメントが変わります。", "位置を変えながら働く荷重を「移動荷重」といいます。")
    a, b, c = f.panels(["天井クレーンの走行梁", "車路や駐車場の床の梁", "点検用モノレールの梁"])
    y = 190                                     # クレーン：走行梁を横から見た図
    for x in (a.x0 + 30, a.x1 - 30):
        f.rect(x - 11, 92, 22, 194, STEEL, "navy", 2); s = 1 if x < a.cx else -1; f.poly([(x + s * 12, y + 24), (x + s * 34, y + 24), (x + s * 34, y + 32), (x + s * 12, y + 52)], STEEL, "navy", 2)
    f.rect(a.x0 + 44, y, a.w - 88, 23, STEEL, "navy", 2.2); f.t(a.cx, y + 44, "走行梁", 16.5, "navy", True)
    cx = a.cx - 14; f.rect(cx - 46, y - 32, 92, 14, "orange", None, rx=3); f.rect(cx - 20, y - 66, 40, 34, "#fbeee2", "orange", 2.4)
    for d in (-32, 32): f.circle(cx + d, y - 10, 9, "white", "orange", 3)
    f.arrow(cx + 56, y - 26, cx + 96, y - 26, "orange", 3, 10); f.t(a.cx, 102, "クレーンの端の車輪部分", 16.5, "orange", True); f.hatch(a.cx, 287, a.w - 24)
    y = 196; X0, X1 = b.x0 + 38, b.x1 - 38      # 車
    f.rect(X0 - 20, y, X1 - X0 + 40, 10, CONC2, "slate", 1.8); f.rect(X0 - 8, y + 11, X1 - X0 + 16, 18, STEEL, "navy", 2); f.t(b.cx, y + 48, "床と梁", 16.5, "navy", True)
    for x in (X0, X1): f.rect(x - 11, y + 30, 22, 60, STEEL, "navy", 2)
    cx = b.cx - 16; f.poly([(cx - 58, y - 14), (cx - 58, y - 34), (cx - 34, y - 38), (cx - 18, y - 60), (cx + 22, y - 60), (cx + 40, y - 38), (cx + 60, y - 32), (cx + 60, y - 14)], "#fbeee2", "orange", 2.6)
    for d in (-34, 36): f.circle(cx + d, y - 11, 10, "white", "orange", 3.2)
    f.arrow(cx + 70, y - 26, cx + 108, y - 26, "orange", 3, 10); f.t(cx, y - 80, "車", 16.5, "orange", True); f.hatch(b.cx, 287, b.w - 24)
    f.hatch(c.cx, 96, c.w - 24, side="t"); y = 142; X0, X1 = c.x0 + 38, c.x1 - 38      # モノレール
    for x in (X0, X1): f.line(x, 98, x, y, "navy", 5)
    f.rect(X0 - 14, y, X1 - X0 + 28, 18, STEEL, "navy", 2.2); f.t(X1 - 34, y - 20, "梁", 16.5, "navy", True)
    cx = c.cx - 20; f.rect(cx - 20, y + 20, 40, 14, "orange", None, rx=3); f.line(cx, y + 34, cx, y + 68, "orange", 3); f.rect(cx - 30, y + 68, 60, 40, "#fbeee2", "orange", 2.4); f.t(cx, y + 88, "つり荷", 15.5, "orange", True)
    f.arrow(cx + 42, y + 88, cx + 88, y + 88, "orange", 3, 10)
    for p, s in ((a, "車輪が梁の上を走る"), (b, "車輪が床の上を走る"), (c, "荷が梁の下を動く")): f.t(p.cx, 314, s, 17, "teald", True)
    F.append(f)


def f03():
    f = Fig("eik03_chigai", 552, "M図の横軸は「見る場所」、影響線の横軸は「荷重の位置」です。", "緑の丸は、どちらも「荷重1が左端から4mにあるときの、C点の M」で、同じ値 1.0。縦の縮尺は左右でそろえています。")
    a, b = f.panels(["M図：荷重を止めて、見る場所を動かす", "影響線：見る場所を止めて、荷重を動かす"], ["n", "t"])
    y, sc = 158, 60       # sc は左右共通（高さ1あたりの px）
    X0, X1 = a.x0 + 58, a.x1 - 58; X = XX(X0, X1); m = Beam(8, SUP(8), [("P", 4, 1)]).solve(); f.load(X(4), y - 3, 44, "荷重1（止める）", size=17); sb(f, X0, X1, y); ab(f, X0, X1, y)
    for v in range(1, 8): eye(f, X(v), y + 26, "purple" if v == 2 else "#c3b3dc", 0.8)
    f.arrow(X(1.2), y + 54, X(6.8), y + 54, "purple", 2.4, 10, dash="6 5"); f.t(a.cx, y + 74, "見る場所を動かす", 16.5, "purple", True)
    r = f.beam_diag(m, X0, X1, 284, 1, "M", labels=None, name=False, scale=sc); Y = r["Y"]; f.line(X(2), 284, X(2), Y(1), "red", 1.6, "5 4"); dot(f, X(2), Y(m.at("M", 2)), "teal", 7); f.t(X(2) - 14, Y(1) + 12, "1.0", 18, "teald", True, "r"); f.t(X(4), Y(2) + 18, "2.0", 18, "red", True); f.t(X(2), 268, "C", 18, "purple", True)
    f.t(a.cx, 446, "横軸：見る場所（荷重は 4 m のまま）", 17, "navy", True, maxw=a.w - 6)
    X0, X1 = b.x0 + 58, b.x1 - 58; X = XX(X0, X1)
    for v in (1, 2, 3, 5, 6, 7): f.load(X(v), y - 3, 34, None, GO, 3.8)
    f.load(X(4), y - 3, 34, None); f.arrow(X(1.2), y - 56, X(6.8), y - 56, "orange", 2.4, 10, dash="6 5"); f.t(b.cx, y - 74, "荷重1を動かす", 17, "orange", True); sb(f, X0, X1, y); ab(f, X0, X1, y)
    eye(f, X(2), y + 26, "purple", 0.8); f.t(X(2), y + 52, "C（ここだけを見る）", 16.5, "purple", True)
    X, Y = ild(f, "M", X0, X1, 404, sc); e = eta("M", 4.0); f.line(X(4), 404, X(4), Y(e), "red", 1.6, "5 4"); dot(f, X(4), Y(e), "teal", 7); f.t(X(4) + 14, Y(e) - 12, "1.0", 18, "teald", True, "l"); f.t(X(2), Y(1.5) - 16, "1.5", 18, "red", True); f.t(X(2), 420, "C", 18, "purple", True); f.t(X(4), 420, "4 m", 16, "slate")
    f.t(b.cx, 446, "横軸：荷重の位置（見る場所は C のまま）", 17, "navy", True, maxw=b.w - 6); F.append(f)


def f04():
    f = Fig("eik04_tsukuru", 588, "荷重の位置ごとに「C点の値」だけを拾い、荷重の真下に並べると影響線になります。", "上の4つは M図、下の1つが C点の M の影響線です。縦の寸法は、上下でそろえていません。")
    ps = f.panels(["① 荷重が 1 m", "② 荷重が 2 m（C の上）", "③ 荷重が 4 m", "④ 荷重が 6 m"], gap=16, size=18, bottom=262)
    for p, v in zip(ps, (1, 2, 4, 6)):
        X0, X1 = p.x0 + 26, p.x1 - 26; X = XX(X0, X1); m = Beam(8, SUP(8), [("P", v, 1)]).solve(); f.load(X(v), 129, 32, "1", size=17); f.beam(X0, X1, 132, 6); f.support("pin", X0, 135, s=0.75); f.support("roller", X1, 135, s=0.75)
        r = f.beam_diag(m, X0, X1, 186, 1, "M", labels=None, name=False, scale=26); q = m.at("M", 2); f.line(X(2), 186, X(2), r["Y"](q), "red", 1.5, "4 3"); dot(f, X(2), r["Y"](q)); f.t(X(2), 172, "C", 16, "purple", True); f.t(X(2) + (6 if v < 4 else -10), r["Y"](q) + (18 if v < 4 else 10), f"{q:.2g}" if v != 4 else "1.0", 17, "red", True, "m" if v < 4 else "r")
    p, = f.panels("4つの値を、荷重の位置に並べる（C点の M の影響線）", "t", y=276, hh=44, size=19)
    X0, X1 = 200, 740; X, Y = ild(f, "M", X0, X1, 472, 78); f.t(X0 - 20, 472, "A", 19, "navy", True); f.t(X1 + 20, 472, "B", 19, "navy", True)
    for v, s, k in ((1, "0.75", "①"), (2, "1.5", "②"), (4, "1.0", "③"), (6, "0.5", "④")):
        e = eta("M", float(v)); f.line(X(v), 472, X(v), Y(e), "red", 1.6, "5 4"); dot(f, X(v), Y(e)); f.t(X(v) + (-10 if v == 1 else 12), Y(e) - 13, s, 18, "red", True, "r" if v == 1 else "l"); f.t(X(v), 489, k, 17, "orange", True)
    f.t(X1 + 40, 440, "横軸は荷重の位置", 16, "slate", a="l"); F.append(f)


def f05():
    f = Fig("eik05_hanryoku", 476, "R_A の影響線は、荷重が A で 1、B で 0 になる直線です。", "R_B はその逆。どの位置でも、2つの高さを足すと荷重の大きさ 1 になります。")
    a, b = f.panels(["荷重1が、A から x の位置にあるとき", "x を 0 から 8 m まで動かすと"], ["n", "t"])
    X0, X1, y = a.x0 + 60, a.x1 - 60, 150; X = XX(X0, X1); f.load(X(3), y - 3, 40, "1"); sb(f, X0, X1, y, 0.9); ab(f, X0, X1, y); f.react(X0, 180, "R_A", 28); f.react(X1, 190, "R_B", 28); f.circle(X1, y, 14, "none", "teal", 2.4)
    f.dim(X0, X(3), 262, "x", ext=250); f.dim(X(3), X1, 262, "8 − x", ext=250)
    f.t(a.cx, 298, "B点まわりのつり合い", 16.5, "slate"); f.eq(a.cx, 327, "R_A \\times 8 = 1 \\times (8 - x)", 20); f.eq(a.cx, 360, "R_A = 1 - x \\div 8", 21, "teal")
    X0, X1 = b.x0 + 78, b.x1 - 48
    for k, yb in (("RA", 192), ("RB", 348)):
        X, Y = ild(f, k, X0, X1, yb, 92); f.t(X0 - 16, yb - 40, "R_A" if k == "RA" else "R_B", 20, "teald", True, "r")
        for v in (0, 2, 4, 8):
            e = eta(k, float(v)); s = f"{e:.3g}"
            if e > 1e-9 and v: f.line(X(v), yb, X(v), Y(e), "teal", 1.5, "5 4")
            dot(f, X(v), Y(e), "teal", 5)
            if k == "RA": f.t(X(v) + (0 if v == 8 else 11), Y(e) + (-15 if v == 8 else -8), s, 16.5, "teald", True, "m" if v == 8 else "l")
            else: f.t(X(v) - (0 if v in (0, 8) else 10), Y(e) + (-16 if v in (0, 8) else -11), s, 16.5, "teald", True, "m" if v in (0, 8) else "r")
        f.t(X0, yb + 17, "A", 17, "navy", True); f.t(X1, yb + 17, "B", 17, "navy", True)
        if k == "RA":
            for v in (2, 4): f.t(X(v), yb + 17, f"{v} m", 15.5, "slate")
    for v in (2, 4): f.t(X(v), 365, f"{v} m", 15.5, "slate")
    F.append(f)


def f06():
    f = Fig("eik06_kiru", 512, "荷重が載っていない側を取り出すと、反力だけで C点の M が決まります。", "Q と M_C の矢印は＋の向き。右の図では Q ＝ −R_B となり、実際の Q は下向きです。Q は切り口を通るので、M の式には出ません。")
    a, b = f.panels(["荷重が C より右 → 左側を取り出す", "荷重が C より左 → 右側を取り出す"], ["n", "n"])
    for p, v in ((a, 5), (b, 1)):
        X0, X1, y = p.x0 + 56, p.x1 - 56, 150; X = XX(X0, X1); f.load(X(v), y - 3, 38, "1"); sb(f, X0, X1, y); ab(f, X0, X1, y); f.line(X(2), y - 34, X(2), y + 30, "red", 2.4, "6 4"); f.t(X(2), y - 46 if v == 5 else y + 46, "C で切る", 16.5, "red", True)
        f.line(p.x0 + 20, 216, p.x1 - 20, 216, "line", 1.4)
    y = 270; f.t(a.x0 + 14, 238, "左側だけ", 16, "slate", a="l"); X0, XC = a.x0 + 90, a.x0 + 250; f.beam(X0, XC, y); f.react(X0, y + 2, "R_A", 34); f.t(X0 - 20, y, "A", 19, "navy", True); f.line(XC + 2, y - 26, XC + 2, y + 26, "red", 2.2, "6 4")
    f.arrow(XC + 16, y - 22, XC + 16, y + 26, "blue", 4, 12); f.t(XC + 16, y + 42, "Q", 19, "blue", True); f.moment(XC + 64, y, 24, cw=False, c="red"); f.t(XC + 112, y, "M_C", 20, "red", True); f.dim(X0, XC, 350, "2 m", ext=338); f.eq(a.cx, 396, "M_C = R_A \\times 2", 23, "red")
    f.t(b.x0 + 14, 238, "右側だけ", 16, "slate", a="l"); XC, X1 = b.x0 + 176, b.x1 - 50; f.beam(XC, X1, y); f.react(X1, y + 2, "R_B", 34); f.t(X1 + 20, y, "B", 19, "navy", True); f.line(XC - 2, y - 26, XC - 2, y + 26, "red", 2.2, "6 4")
    f.arrow(XC - 16, y + 26, XC - 16, y - 22, "blue", 4, 12); f.t(XC - 16, y + 42, "Q", 19, "blue", True); f.moment(XC - 64, y, 24, cw=True, c="red"); f.t(XC - 112, y, "M_C", 20, "red", True); f.dim(XC, X1, 350, "6 m", ext=338); f.eq(b.cx, 396, "M_C = R_B \\times 6", 23, "red"); F.append(f)


def f07():
    f = Fig("eik07_mc", 480, "C点の M の影響線は、荷重が C に載ったときに最大 1.5 m となる三角形です。", "C より左では R_B × 6 の線、右では R_A × 2 の線に乗ります。両方の線は C の真上で交わります。")
    p, = f.panels("C点（A から 2 m）の曲げモーメント M_C の影響線", "n"); X0, X1 = 190, 750; X = XX(X0, X1); y = 120
    sb(f, X0, X1, y); ab(f, X0, X1, y); cmark(f, X(2), y); f.line(X(2), y + 40, X(2), 350, "purple", 1.4, "5 5")
    yb, sc = 350, 78; f.curve([(X(v), yb - 2 * eta("RA", v) * sc) for v in (0.0, 1.0, 2.0)], "teal", 2.2, "7 5"); f.curve([(X(v), yb - 6 * eta("RB", v) * sc) for v in (2.0, 2.3, 2.6)], "teal", 2.2, "7 5")
    X, Y = ild(f, "M", X0, X1, yb, sc)
    f.t(X0 - 14, Y(2.0), "R_A × 2 の線", 16.5, "teald", True, "r"); f.t(X(2.6) + 10, Y(6 * eta("RB", 2.6)), "R_B × 6 の線", 16.5, "teald", True, "l")
    dot(f, X(2), Y(1.5)); f.t(X(2) + 9, Y(1.5) + 32, "1.5 m", 18, "red", True, "l"); f.t(X(2) + 7, Y(1.5) + 58, "2 × 6 ÷ 8", 16.5, "red", False, "l")
    for v, s in ((4, "1.0 m"), (6, "0.5 m")): e = eta("M", float(v)); f.line(X(v), yb, X(v), Y(e), "red", 1.6, "5 4"); dot(f, X(v), Y(e)); f.t(X(v) + 12, Y(e) - 12, s, 18, "red", True, "l")
    f.dim(X0, X(2), 380, "2 m", ext=358); f.dim(X(2), X1, 380, "6 m", ext=358); F.append(f)


def f08():
    f = Fig("eik08_tani", 458, "影響線の高さ〔m〕に荷重〔kN〕を掛けると、C点の曲げモーメント〔kN・m〕です。", "右の M図は、同じ荷重を載せて直接解いた結果です。C点の値が一致します。")
    a, b = f.panels(["影響線で求める", "M図で確かめる"], ["t", "n"]); y = 144
    for p in (a, b): X0, X1 = p.x0 + 56, p.x1 - 56; X = XX(X0, X1); f.load(X(4), y - 3, 40, "20 kN"); sb(f, X0, X1, y); ab(f, X0, X1, y); f.t(X(2), y + 22, "C", 18, "purple", True); f.circle(X(2), y, 5, "white", "purple", 2.8)
    X, Y = ild(f, "M", a.x0 + 56, a.x1 - 56, 304, 76); f.line(X(4), 304, X(4), Y(1), "red", 1.8, "5 4"); dot(f, X(4), Y(1), "teal", 6.5); f.t(X(4) + 13, Y(1) - 12, "高さ 1.0 m", 17.5, "teald", True, "l"); f.t(X(2), 321, "C", 17, "purple", True); f.t(X(4), 321, "4 m", 16, "slate")
    f.eq(a.cx, 354, "20\\,kN \\times 1.0\\,m = 20\\,kN・m", 20.5, "teal")
    m = Beam(8, SUP(8), [("P", 4, 20)]).solve(); r = f.beam_diag(m, b.x0 + 56, b.x1 - 56, 216, 1, "M", labels=None, name=False, scale=2.3); X, Y = r["X"], r["Y"]; f.line(X(2), 216, X(2), Y(20), "red", 1.6, "5 4"); dot(f, X(2), Y(m.at("M", 2)), "teal", 6.5); f.t(X(2) - 12, Y(20) + 12, "20 kN・m", 17.5, "teald", True, "r", maxw=100); f.t(X(4), Y(40) + 17, "40 kN・m", 17, "red", True); f.t(b.cx, 354, "C点の値は 20 kN・m", 18, "teald", True); F.append(f)


def f09():
    f = Fig("eik09_q", 470, "C点の Q の影響線は、C のところで −0.25 から ＋0.75 へ、荷重の大きさ 1 だけ跳びます。", "荷重が C より左にあると −、右にあると ＋。C の左右で、Q の向きが入れ替わります。")
    f.panels("C点（A から 2 m）のせん断力 Q_C の影響線", "n"); X0, X1 = 190, 750; X = XX(X0, X1); y = 120
    sb(f, X0, X1, y); ab(f, X0, X1, y); cmark(f, X(2), y)
    f.line(X(2), y + 40, X(2), 196, "purple", 1.4, "5 5"); yb, sc = 308, 142; X, Y = ild(f, "Q", X0, X1, yb, sc)
    dot(f, X(2), Y(0.75), "blue"); dot(f, X(2), Y(-0.25), "blue"); f.t(X(2) + 14, Y(0.75) - 10, "＋0.75", 18, "blue", True, "l"); f.t(X(2) + 14, Y(-0.25) + 4, "−0.25", 18, "blue", True, "l")
    f.vdim(X0 - 28, Y(0.75), Y(-0.25), "段差 1", "slate", 16.5, "l", ext=X(2) - 8)
    for v, s in ((4, "0.5"), (6, "0.25")): e = eta("Q", float(v)); f.line(X(v), yb, X(v), Y(e), "blue", 1.6, "5 4"); dot(f, X(v), Y(e), "blue"); f.t(X(v) + 11, Y(e) - 12, s, 18, "blue", True, "l")
    f.t(X(3), Y(0.25), "＋", 22, "blue", True); f.t(X(1.55), Y(-0.09), "−", 18, "blue", True)
    f.t(X(5), 336, "荷重が C より右：Q_C ＝ R_A", 17, "navy", True); f.t(X0 - 6, 370, "荷重が C より左：Q_C ＝ R_A − 1", 17, "navy", True, "l"); F.append(f)


def car(f, xa, xb, y, sa, sb_):
    """車輪2つの車両。(xa,xb)=車輪の中心、y=梁の上面"""
    l, r = min(xa, xb) - 40, max(xa, xb) + 40; f.rect(l, y - 62, r - l, 42, "#fbeee2", "orange", 2.6, 8)
    for x, s in ((xa, sa), (xb, sb_)): f.circle(x, y - 12, 11, "white", "orange", 3.4); f.t(x, y - 41, s, 18, "orange", True)


def f10():
    f = Fig("eik10_sharyou", 500, "荷重が2つあるときは、それぞれの真下の高さを掛けて、足し合わせます。", "重いほうの車輪 20 kN を C に、10 kN を右 2 m に置いた場合です。")
    f.panels("車輪2つの車両（間隔 2 m）が載ったときの M_C", "t"); X0, X1 = 170, 770; X = XX(X0, X1); y = 158
    car(f, X(2), X(4), y - 4, "20 kN", "10 kN"); sb(f, X0, X1, y); ab(f, X0, X1, y)
    for v in (2, 4): f.line(X(v), y + 10, X(v), 344, "orange", 1.6, "6 5")
    f.dim(X(2), X(4), 192, "2 m"); X, Y = ild(f, "M", X0, X1, 344, 82); dot(f, X(2), Y(1.5)); dot(f, X(4), Y(1.0)); f.t(X(2) - 14, Y(1.5) - 8, "1.5 m", 18, "red", True, "r"); f.t(X(4) + 12, Y(1.0) - 12, "1.0 m", 18, "red", True, "l"); f.t(X(2), 361, "C", 18, "purple", True)
    f.eq(470, 394, "M_C = 20 \\times 1.5 + 10 \\times 1.0 = 30 + 10 = 40\\,kN・m", 21, "red"); F.append(f)


def f11():
    f = Fig("eik11_hikaku", 436, "4つの置き方を比べると、20 kN を C に、10 kN を右に置いたときが最大です。", "左が 10、右が 20 の向き（②と③）で比べると、軽い 10 kN が C に載る②のほうが大きくなります。")
    q = [([(2, 20), (4, 10)], "① 20 を C、10 を右", "20×1.5 ＋ 10×1.0"), ([(2, 10), (4, 20)], "② 10 を C、20 を右", "10×1.5 ＋ 20×1.0"), ([(2, 20), (0, 10)], "③ 20 を C、10 を左", "20×1.5 ＋ 10×0"), ([(2, 10), (0, 20)], "④ 10 を C、20 を左", "10×1.5 ＋ 20×0")]
    for i, (p, (ld, _, s)) in enumerate(zip(f.panels([k[1] for k in q], ["t", "n", "n", "n"], gap=16, size=18), q)):
        X0, X1 = p.x0 + 30, p.x1 - 30; X, Y = ild(f, "M", X0, X1, 222, 50)
        for v, P in ld: f.load(X(v), 136, 40 if P == 20 else 20, str(P), w=5.6 if P == 20 else 3.4, gap=0, size=17); f.line(X(v), 138, X(v), 222, "orange", 1.3, "4 4"); dot(f, X(v), Y(eta("M", float(v))), "red", 4.5)
        f.t(X(2), 239, "C", 16, "purple", True); f.t(p.cx, 270, s, 16, "navy", True, maxw=p.w - 6)
        v = Mc(ld); c = "teald" if i == 0 else "slate"; f.rect(p.x0 + 14, 294, (p.w - 28) * v / 40, 18, "teal" if i == 0 else "#a9b9c8"); f.t(p.cx, 332, f"{v:.0f} kN・m", 21, c, True)
    F.append(f)


def f12():
    f = Fig("eik12_menseki", 494, "等分布荷重では、荷重 w に影響線の面積を掛けると答えになります。", "細かく分けた荷重の「大きさ × 高さ」を全部足すと、w × 面積になるからです。")
    a, b = f.panels(["短い区間に分けて考える", "全部を足すと、面積になる"], ["n", "t"])
    for p in (a, b):
        X0, X1 = p.x0 + 50, p.x1 - 50; X = XX(X0, X1); f.udl(X0, X1, 140, 30, "5 kN/m", w=2.2, lx=p.cx if p is b else X(6)); sb(f, X0, X1, 143, 0.8); f.t(X(2), 164, "C", 17, "purple", True)
        if p is a: f.rect(X(3.7), 106, X(4.3) - X(3.7), 30, "orange"); f.t(X(3.4), 88, "細い区間の荷重", 16.5, "orange", True)
        if p is b: X, Y = ild(f, "M", X0, X1, 300, 74)
        else:
            Y = lambda v: 300 - v * 74; pt = il("M"); f.poly([(X(u), Y(v)) for u, v in pt], "none", "red", 3, closed=False); f.line(X0, 300, X1, 300, "navy", 2.2)
            f.poly([(X(3.7), 300), (X(3.7), Y(eta("M", 3.7))), (X(4.3), Y(eta("M", 4.3))), (X(4.3), 300)], "#e9a694", "red", 2); f.line(X(4), 146, X(4), Y(1.05), "orange", 1.6, "5 4"); f.t(X(4.3) + 10, Y(1.0) - 6, "その真下の高さ", 16.5, "red", True, "l")
        f.t(X(2), 317, "C", 17, "purple", True)
    f.t(a.cx, 352, "細い区間の荷重 × 高さ", 17.5, "navy", True); f.t(a.cx, 382, "＝ w × 塗った部分の面積", 17.5, "red", True)
    f.t(X(3.1), 276, "面積 6 m^2", 19, "red", True); f.t(X(2) - 12, Y(1.5) - 2, "1.5 m", 17, "red", True, "r"); f.dim(X0, X1, 336, "8 m", ext=326)
    f.t(b.cx, 366, "8 × 1.5 ÷ 2 ＝ 6 m^2", 17.5, "navy", True); f.t(b.cx, 394, "5 × 6 ＝ 30 kN・m", 19, "red", True); F.append(f)


def f13():
    f = Fig("eik13_pl4", 478, "単純梁に荷重が1つなら、梁全体で最大の M は、中央に載ったときの PL/4 です。", "この図は M図です。荷重の位置ごとに描き、いちばん深い点（赤い丸）を破線でつなぎました。")
    f.panels("20 kN を動かしたときの M図の変化", "n"); X0, X1 = 170, 770; X = XX(X0, X1); y = 158
    for v in (1, 2, 6): f.load(X(v), y - 3, 40, None, GO, 4)
    f.load(X(4), y - 3, 40, "20 kN"); sb(f, X0, X1, y); ab(f, X0, X1, y); yb, sc = 226, 3.1
    for v in (1, 2, 4, 6): f.t(X(v), y + 26, f"{v} m", 17, "orange", True)
    for v in (4, 1, 2, 6):
        m = Beam(8, SUP(8), [("P", v, 20)]).solve(); p = [(X(a), yb + q * sc) for a, q in zip(m.x, m.M)]
        if v == 4: f.poly(p, F_M, None)
        f.poly(p, "none", "red" if v == 4 else "#dd9a8b", 3 if v == 4 else 2, closed=False)
    f.curve([(X(i / 8), yb + (Beam(8, SUP(8), [("P", i / 8, 20)]).solve().at("M", i / 8) if 0 < i < 64 else 0) * sc) for i in range(65)], "slate", 1.8, "6 5"); f.line(X0, yb, X1, yb, "navy", 2.4)
    for v, s, dx, dy in ((1, "17.5", -12, 8), (2, "30", -12, 10), (4, "40 kN・m（20 × 8 ÷ 4）", 0, 21), (6, "30", 12, 10)): q = Beam(8, SUP(8), [("P", v, 20)]).solve().peak()[0][0]; dot(f, X(v), yb + q * sc); f.t(X(v) + dx, yb + q * sc + dy, s, 18, "red", True, "m" if not dx else ("r" if dx < 0 else "l"))
    F.append(f)


def f14():
    f = Fig("eik14_machigai", 498, "横軸の意味・縦軸の単位・＋と−の範囲の3つを、使う前に確かめます。", "右の欄は、5 kN/m が、載る場所の変わる荷重のとき。梁や床の自重は、いつも全体に載せます。")
    ps = f.panels(["横軸を読み違える", "縦軸の単位を忘れる", "−の範囲にも載せる"])
    for p in ps: f.cross(p.x0 + 18, 86, 7); f.check(p.x0 + 18, 260, 9); f.line(p.x0 + 6, 240, p.x1 - 6, 240, "line", 1.3)
    for ok, y in ((0, 176), (1, 352)):
        c = "teald" if ok else "slate"; p = ps[0]; X, Y = ild(f, "M", p.x0 + 52, p.x1 - 34, y, 46); f.line(X(4), y, X(4), Y(1), "red", 1.5, "4 4"); dot(f, X(4), Y(1), "teal"); f.t(X(4) + 10, Y(1) - 11, "1.0", 16.5, "teald", True, "l")
        eye(f, X(2 if ok else 4), y + 15, "purple", 0.7); f.t(X(2) - 18, y + 16, "C", 16, "purple", True, "r") if ok else None
        if ok: f.load(X(4), Y(1) - 6, 24, None, w=4)
        f.t(p.cx, y + 42, "荷重が 4 m のときの C の M" if ok else "「4 m の位置の M」と読む", 16, c, bool(ok), maxw=p.w - 6)
        p = ps[1]; X, Y = ild(f, "M", p.x0 + 52, p.x1 - 34, y, 46); f.load(X(2), Y(1.5), 24, None, w=4) if ok else None; dot(f, X(2), Y(1.5)); f.t(X(2) + 14, Y(1.5) - 6, "1.5 m" if ok else "1.5 kN・m", 17, "teald" if ok else "red", True, "l"); f.t(X(2), y + 16, "C", 16, "purple", True)
        f.t(p.cx, y + 42, "20 kN × 1.5 m ＝ 30 kN・m" if ok else "高さをそのまま答えにする", 16, c, bool(ok), maxw=p.w - 6)
        p = ps[2]; X, Y = ild(f, "Q", p.x0 + 52, p.x1 - 34, y - 6, 50); f.udl(X(2 if ok else 0), X(8), y - 56, 15, None, w=1.8); f.t(X(2), Y(-0.25) + 13, "C", 16, "purple", True)
        f.t(p.cx, y + 42, "右側だけ：Q_C ＝ 11.25 kN" if ok else "全体に載せる：Q_C ＝ 10 kN", 16, c, bool(ok), maxw=p.w - 6)
    F.append(f)


def f15():
    f = Fig("eik15_mondai", 290); f.panels("練習問題：中央の C点の曲げモーメントを、影響線で求めよう", "o", bottom=290)
    X0, X1 = 200, 740; X = XX(X0, X1, 6.0); y = 150; f.load(X(4), y - 3, 44, "12 kN"); sb(f, X0, X1, y, 0.95); ab(f, X0, X1, y); cmark(f, X(3), y)
    f.dim(X(3), X(4), 210, "1 m", ext=190); f.dim(X0, X(3), 250, "3 m", ext=192); f.dim(X(3), X1, 250, "3 m", ext=214); F.append(f)


def f16():
    f = Fig("eik16_kaitou", 440, "影響線の頂点は 1.5 m、12 kN の真下の高さは 1.0 m なので、M_C ＝ 12 kN・m です。", "確かめ：R_A ＝ 12 × 2 ÷ 6 ＝ 4 kN、M_C ＝ 4 × 3 ＝ 12 kN・m で一致します。")
    f.panels("解答：C点の M の影響線", "t"); X0, X1 = 200, 740; X = XX(X0, X1, 6.0); y = 142; f.load(X(4), y - 3, 38, "12 kN"); sb(f, X0, X1, y); ab(f, X0, X1, y); f.circle(X(3), y, 5.5, "white", "purple", 3); f.t(X(3), y + 23, "C", 18, "purple", True)
    f.line(X(4), y + 8, X(4), 312, "orange", 1.6, "6 5"); X, Y = ild(f, "M", X0, X1, 312, 78, 6.0, 3.0); dot(f, X(3), Y(eta("M", 3.0, 6.0, 3.0))); dot(f, X(4), Y(eta("M", 4.0, 6.0, 3.0)), "teal", 6.5); f.t(X(3) - 14, Y(1.5) - 8, "1.5 m（3 × 3 ÷ 6）", 18, "red", True, "r"); f.t(X(4) + 14, Y(1.0) - 10, "1.0 m（1.5 × 2 ÷ 3）", 18, "teald", True, "l")
    f.dim(X0, X(3), 338, "3 m", ext=320); f.dim(X(3), X(4), 338, "1 m", ext=320); f.dim(X(4), X1, 338, "2 m", ext=320); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13, f14, f15, f16): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
