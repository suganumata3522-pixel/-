# -*- coding: utf-8 -*-
"""分布荷重と置き換え — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from mech import Beam, Frame, val
S = [(0, "pin"), (6, "roller")]          # 例題の梁はすべてスパン 6 m
SOIL, FADE, PALE = "#e6d5b8", "#c3cfda", "#e3b894"
F = []


def simple(f, X0, X1, y, s=0.85, w=6):
    f.beam(X0, X1, y, w); f.support("pin", X0, y + w / 2, s=s); f.support("roller", X1, y + w / 2, s=s)


def side_tri(f, x, y0, y1, h0, h1, n=6, gap=6):
    """壁の左側から右へ押す分布荷重。y0=上端 y1=下端、h0,h1=上端・下端の長さ(px)"""
    xb = x - gap; H = lambda y: h0 + (h1 - h0) * (y - y0) / (y1 - y0)
    f.poly([(xb, y0), (xb - h0, y0), (xb - h1, y1), (xb, y1)], "#fbeee2"); f.line(xb - h0, y0, xb - h1, y1, "orange", 2.8)
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n
        if H(y) > 12: f.arrow(xb - H(y), y, xb, y, "orange", 2.6, 8.5)


def f01():
    f = Fig("bkj01_toha", 366, "荷重は、かかり方によって4つの形に分けて考えます。", "単位を見ると、1点の力か、広がる荷重か、回そうとする荷重かがわかります。")
    ps = f.panels(["集中荷重", "等分布荷重", "等変分布荷重", "モーメント荷重"], gap=16, size=19)
    for i, p in enumerate(ps):
        X0, X1 = p.x0 + 28, p.x1 - 28; y = 160
        if i == 0: f.load(p.cx, y - 3, 44, "P"); simple(f, X0, X1, y)
        elif i == 1: f.udl(X0, X1, y - 3, 34, "w"); simple(f, X0, X1, y)
        elif i == 2:
            f.udl(X0, X1, 116, 1, None, h2=34, w=2.2); f.beam(X0, X1, 119, 6); f.t(X0 + 34, 88, "三角形", 15, "slate")
            f.udl(X0, X1, 196, 18, None, h2=38, w=2.2); f.beam(X0, X1, 199, 6); f.t(X0 + 34, 152, "台形", 15, "slate")
        else: simple(f, X0, X1, y); f.moment(p.cx, y, 24, True, "M")
        f.t(p.cx, 234, ["1点に集まる", "同じ強さで広がる", "強さが直線で変わる", "回そうとする"][i], 16.5, "navy", True, maxw=p.w - 4)
        f.t(p.cx, 262, ["単位 kN", "単位 kN/m", "単位 kN/m", "単位 kN・m"][i], 16.5, "orange", True)
    F.append(f)


def f02():
    f = Fig("bkj02_jitsurei", 388, "建物の中では、載るものや押すものによって荷重の形が決まります。", "オレンジの矢印が、部材にかかる荷重です。")
    ps = f.panels(["柱が梁に載る", "床が梁に載る", "土が壁を押す", "看板が柱に付く"], gap=16, size=19)
    p = ps[0]; y = 176; X0, X1 = p.x0 + 18, p.x1 - 18
    for x in (X0, X1 - 22): f.rect(x, y + 20, 22, 74, CONC, "slate", 1.8)
    f.rect(X0, y, X1 - X0, 20, CONC2, "navy", 2); f.rect(p.cx - 15, 84, 30, y - 84, CONC, "slate", 1.8); f.arrow(p.cx, 100, p.cx, y - 2, "orange", 4.6); f.t(p.cx + 24, 118, "上の柱", 15, "slate", a="l"); f.t(p.cx, y + 44, "梁", 16, "navy", True)
    p = ps[1]; X0, X1 = p.x0 + 18, p.x1 - 18
    for x in (X0, X1 - 22): f.rect(x, y + 20, 22, 74, CONC, "slate", 1.8)
    f.rect(X0, y, X1 - X0, 20, CONC2, "navy", 2); f.rect(X0, y - 12, X1 - X0, 11, WOOD, "#8a6a3a", 1.6); f.udl(X0 + 2, X1 - 2, y - 14, 36); f.t(p.cx, 108, "床と人と家具の重さ", 15, "slate"); f.t(p.cx, y + 44, "梁", 16, "navy", True)
    p = ps[2]; xw = p.x0 + 142; y0, y1 = 100, 262; f.rect(p.x0 + 12, y0, xw - p.x0 - 12, y1 - y0, SOIL); f.line(p.x0 + 12, y0, xw, y0, "#8a6a3a", 2.4); f.rect(xw, y0 - 8, 16, y1 - y0 + 8, CONC2, "navy", 2); f.rect(xw - 34, y1, 74, 14, CONC2, "navy", 2)
    side_tri(f, xw + 4, y0, y1 - 4, 1, 84); f.t(p.x0 + 44, 124, "土", 17, "#6d5227", True); f.t(xw + 40, 176, "壁", 16, "navy", True)
    p = ps[3]; xc = p.x0 + 60; f.rect(xc - 9, 92, 18, 166, CONC2, "navy", 2); f.hatch(xc, 259, 70); f.line(xc + 9, 124, xc + 124, 124, "navy", 5); f.rect(xc + 62, 134, 60, 42, "#d8efe9", "teal", 2)
    for dx in (72, 112): f.line(xc + dx, 126, xc + dx, 134, "slate", 2)
    f.t(xc + 92, 155, "看板", 16, "teald", True); f.arrow(xc + 92, 180, xc + 92, 222, "orange", 4.6); f.t(xc + 92, 238, "重さ", 16, "orange", True); f.moment(xc, 124, 26, True, None); f.t(xc + 74, 98, "柱を回す", 15.5, "orange", True)
    for i, p in enumerate(ps): f.t(p.cx, 293, ["集中荷重", "等分布荷重", "三角形分布荷重", "モーメント荷重"][i], 17, "navy", True)
    F.append(f)


def f03():
    f = Fig("bkj03_tani", 420, "面の荷重に幅を掛けると線の荷重、さらに長さを掛けると力になります。", "kN/m^2 × m ＝ kN/m、kN/m × m ＝ kN。単位も掛け算でつながっています。")
    a, b, c = f.panels(["面の荷重 kN/m^2", "線の荷重 kN/m", "力 kN"], ["n", "n", "t"], [1.12, 1, 1])
    X0, X1 = a.x0 + 24, a.x1 - 62; f.t(a.cx - 18, 82, "床を真上から見た図", 15.5, "slate"); f.rect(X0, 106, X1 - X0, 124, "#f3f6f9", "line", 1.6); f.rect(X0, 137, X1 - X0, 62, "#fbeee2", "orange", 2, dash="6 4")
    for y in (106, 168, 230): f.line(X0, y, X1, y, "navy", 7 if y == 168 else 5)
    f.t((X0 + X1) / 2, 152.5, "5 kN/m^2", 17, "orange", True); f.vdim(X1 + 16, 137, 199, "2 m", ext=X1 + 3); f.dim(X0, X1, 258, "6 m", ext=238); f.t((X0 + X1) / 2, 184.5, "この梁が受け持つ幅", 15, "slate")
    X0, X1 = b.x0 + 34, b.x1 - 34; f.udl(X0, X1, 165, 38, "10 kN/m"); simple(f, X0, X1, 168); f.dim(X0, X1, 258, "6 m", ext=214)
    X0, X1 = c.x0 + 34, c.x1 - 34; f.load(c.cx, 165, 48, "60 kN"); simple(f, X0, X1, 168); f.dim(X0, c.cx, 258, "3 m", ext=214); f.dim(c.cx, X1, 258, "3 m", ext=214)
    for p, s in ((a, "床にかかる重さ"), (b, "5 × 幅 2 m ＝ 10 kN/m"), (c, "10 × 長さ 6 m ＝ 60 kN")): f.t(p.cx, 306, s, 18, "teald" if p is c else "navy", True, maxw=p.w - 4)
    F.append(f)


def f04():
    f = Fig("bkj04_gensoku", 474, "合力の大きさは分布図の面積、位置は分布図の図心です。", "図心は、その形を1点で支えてつり合う位置（重心）のことです。")
    ps = f.panels(["等分布", "三角形分布", "台形分布"])
    for i, p in enumerate(ps):
        X0, X1 = p.x0 + 36, p.x1 - 36; X = lambda v: X0 + (X1 - X0) * v; y = 142; y2 = 272
        if i == 0: f.udl(X0, X1, y - 3, 38, "w")
        elif i == 1: f.udl(X0, X1, y - 3, 1, None, h2=44); f.t(X1 + 18, y - 28, "w_0", 18, "orange", True)
        else: f.udl(X0, X1, y - 3, 22, None, h2=44); f.t(X0 - 22, y - 16, "w_1", 18, "orange", True); f.t(X1 + 18, y - 28, "w_2", 18, "orange", True); f.line(X0, y - 29, X1, y - 29, "red", 2.2, "6 4")
        f.beam(X0, X1, y, 6); f.arrow(p.cx, y + 14, p.cx, y + 44, "slate", 5, 13); f.beam(X0, X1, y2, 6)
        if i == 0: f.load(X(.5), y2 - 3, 46, "W"); f.dim(X0, X(.5), y2 + 30, "L/2", ext=y2 + 8); f.dim(X(.5), X1, y2 + 30, "L/2", ext=y2 + 8)
        elif i == 1: f.load(X(2 / 3), y2 - 3, 46, "W"); f.dim(X0, X(2 / 3), y2 + 30, "2L/3", ext=y2 + 8); f.dim(X(2 / 3), X1, y2 + 30, "L/3", ext=y2 + 8)
        else: f.load(X(.5), y2 - 3, 46, "W_1"); f.load(X(2 / 3), y2 - 3, 46, None); f.t(X(2 / 3) + 14, y2 - 67, "W_2", 18, "orange", True); f.dim(X0, X(.5), y2 + 30, "L/2", ext=y2 + 8); f.dim(X(2 / 3), X1, y2 + 30, "L/3", ext=y2 + 8)
        if i == 0: f.eq(p.cx, 356, "W = wL", 20, "teal")
        elif i == 1: f.eq(p.cx, 356, "W = \\frac{w_0 L}{2}", 20, "teal")
        else: f.eq(p.cx, 340, "W_1 = w_1 L", 18.5, "teal"); f.eq(p.cx, 368, "W_2 = (w_2 - w_1)L \\div 2", 18.5, "teal")
    F.append(f)


def f05():
    f = Fig("bkj05_naze", 424, "1mごとに分けて足しても、1本にまとめても、A点を回す働きは同じです。", "だから、単純梁の支点の反力も同じになります。")
    a, b = f.panels(["1mごとの荷重に分ける", "1本にまとめる"], ["n", "t"])
    for p, k in ((a, 0), (b, 1)):
        X0, X1 = p.x0 + 50, p.x1 - 50; X = lambda v: X0 + (X1 - X0) * v / 6; y = 168
        if k == 0:
            for i in range(6): f.rect(X(i) + 1.5, y - 40, X(1) - X0 - 3, 34, "#fbeee2", PALE, 1.4); f.load(X(i + .5), y - 3, 46, None, w=4)
            f.t(p.cx, 96, "10 kN が 6 本", 18, "orange", True); [f.line(x, 216, x, e, "slate", 1.1, op=0.7) for x, e in ((X0, 277), (X(.5), 249), (X(1.5), 277))]; f.arrow(X0, 244, X(.5), 244, "slate", 1.6, 8, both=True); f.t(X(.5) + 8, 244, "0.5 m", 15, "slate", a="l"); f.arrow(X0, 272, X(1.5), 272, "slate", 1.6, 8, both=True); f.t(X(1.5) + 10, 272, "1.5 m、2.5 m、… 5.5 m", 15, "slate", a="l")
        else: f.load(X(3), y - 3, 46, "60 kN"); f.dim(X0, X(3), 244, "3 m", ext=216); f.dim(X(3), X1, 244, "3 m", ext=216)
        simple(f, X0, X1, y); f.t(X0 - 24, y, "A", 19, "navy", True); f.t(X1 + 24, y, "B", 19, "navy", True)
        f.t(p.cx, 312, "10 ×（0.5＋1.5＋ … ＋5.5）＝ 180 kN・m" if k == 0 else "60 × 3 ＝ 180 kN・m", 18, "navy" if k == 0 else "teald", True, maxw=p.w - 6)
    F.append(f)


def f06():
    f = Fig("bkj06_juushin", 498, "三角形の図心は、大きい側から L/3 の位置にあります。", "d は大きい側から図心までの距離、割合はもとの三角形の面積を1とした値です。")
    a, b = f.panels(["厚紙の三角形を、指で支える", "3つに分けて、割合を見る"], ["n", "n"])
    X0, X1 = a.x0 + 60, a.x1 - 70; X = lambda v: X0 + (X1 - X0) * v; y = 214; f.poly([(X0, y), (X1, y), (X1, y - 118)], "#fbeee2", "orange", 2.6)
    g = (X(2 / 3), y - 118 / 3); f.line(g[0], g[1], g[0], y, "teal", 1.8, "5 4"); f.circle(*g, 5.5, "teal", None); f.t(g[0] - 14, g[1] + 14, "図心", 16.5, "teald", True, a="r")
    f.path(f"M {g[0] - 15:.1f} {y + 68} L {g[0] - 15:.1f} {y + 18} A 15 15 0 0 1 {g[0] + 15:.1f} {y + 18} L {g[0] + 15:.1f} {y + 68}", "#a8743f", 2.2, "#f6dcc0"); f.path(f"M {g[0] - 8:.1f} {y + 30} L {g[0] - 8:.1f} {y + 18} A 8 8 0 0 1 {g[0] + 8:.1f} {y + 18} L {g[0] + 8:.1f} {y + 30} Z", "#a8743f", 1.4, "#fdf1e4")
    f.t(X1 + 39, y - 60, "大きい側", 15.5, "orange", True); f.dim(X0, X(2 / 3), 306, "2L/3", ext=290); f.dim(X(2 / 3), X1, 306, "d（＝L/3）", ext=290); f.t(X0 + 92, y + 26, "ここでつり合う", 16.5, "teald", True, a="m"); f.t(a.cx, 388, "三角形は、縦の高い側ほど重い", 16.5, "slate")
    X0, X1 = b.x0 + 60, b.x1 - 60; X = lambda v: X0 + (X1 - X0) * v; H = 156; y = 254; M = X(.5)
    f.poly([(X0, y), (M, y), (M, y - H / 2)], "#fbeee2", "orange", 2.4); f.rect(M, y - H / 2, X1 - M, H / 2, F_Q, "blue", 2.4); f.poly([(M, y - H / 2), (X1, y - H / 2), (X1, y - H)], "#fbeee2", "orange", 2.4)
    f.circle(X(1 / 3), y - H / 6, 5, "orange", None); f.circle(X(.75), y - H / 4, 5, "blue", None); f.circle(X(5 / 6), y - H * 2 / 3, 5, "orange", None)
    f.t(X(.06), y - 78, "①", 19, "orange", True); f.t(X(.06) + 14, y - 78, "4分の1", 16, "orange", True, a="l"); f.t(M + 14, y - 58, "②", 19, "blue", True, a="l"); f.t(M + 38, y - 58, "2分の1", 16, "blue", True, a="l"); f.t(X(.46), y - H + 26, "③ 4分の1", 16, "orange", True)
    for x, yt, yb, c in ((5 / 6, y - H * 2 / 3, 284, "orange"), (.75, y - H / 4, 314, "blue"), (1 / 3, y - H / 6, 344, "orange")): f.line(X(x), yt + 6, X(x), yb, c, 1.3, "4 4")
    f.line(M, y + 4, M, 344, "slate", 1.1, op=0.7); f.line(X1, y + 4, X1, 344, "slate", 1.1, op=0.7)
    f.arrow(X(5 / 6), 284, X1, 284, "slate", 1.6, 8, both=True); f.arrow(X(.75), 314, X1, 314, "slate", 1.6, 8, both=True); f.dim(X(1 / 3), M, 344, "d/2"); f.dim(M, X1, 344, "L/2")
    f.t(X1 + 8, 284, "③ d/2", 16, "orange", True, a="l"); f.t(X1 + 8, 314, "② L/4", 16, "blue", True, a="l"); f.t(X(1 / 3) - 10, 344, "① L/2＋d/2", 16, "orange", True, a="r"); f.t(b.cx, 388, "①と③は、もとの三角形を半分に縮めた形", 16.5, "slate", maxw=b.w - 6); F.append(f)


def f07():
    f = Fig("bkj07_rei1", 440, "反力を求めるときは、三角形分布を36kNの1本に置き換えます。", "赤い点線の矢印が置き換えた合力です。もとの分布荷重と二重に数えないようにします。")
    a, b = f.panels(["分布荷重を1本に置き換える", "式にすると"], ["n", "t"], [1.4, 1])
    X0, X1, y = a.x0 + 70, a.x1 - 84, 196; X = lambda v: X0 + (X1 - X0) * v / 6; f.udl(X0, X1, y - 3.5, 1, None, h2=52); f.t(X1 + 12, y - 36, "12 kN/m", 17, "orange", True, a="l")
    f.arrow(X(4), 108, X(4), y - 6, "red", 4.6, 13, "8 5"); f.t(X(4), 92, "W ＝ 36 kN", 18, "red", True); f.beam(X0, X1, y); f.support("pin", X0, y + 3); f.support("roller", X1, y + 3); f.react(X0, y + 33, "R_A", 32); f.react(X1, y + 42, "R_B", 32); f.t(X0 - 28, y, "A", 19, "navy", True); f.t(X1 + 30, y, "B", 19, "navy", True)
    f.dim(X0, X(4), 326, "4 m", ext=314); f.dim(X(4), X1, 326, "2 m", ext=314)
    f.t(b.cx, 84, "合力の大きさ（三角形の面積）", 16, "slate", maxw=b.w); f.eq(b.cx, 114, "W = 12 \\times 6 \\div 2 = 36\\,kN", 19); f.line(b.x0 + 24, 140, b.x1 - 24, 140, "line", 1.4)
    f.t(b.cx, 162, "A点まわり：右回り ＝ 左回り", 16, "slate"); f.eq(b.cx, 194, "36 \\times 4 = R_B \\times 6", 20); f.eq(b.cx, 226, "R_B = 24\\,kN", 21, "teal"); f.line(b.x0 + 24, 250, b.x1 - 24, 250, "line", 1.4)
    f.t(b.cx, 272, "上向き ＝ 下向き", 16, "slate"); f.eq(b.cx, 302, "R_A + 24 = 36", 20); f.eq(b.cx, 334, "R_A = 12\\,kN", 21, "teal"); F.append(f)


def f08():
    f = Fig("bkj11_rei1qm", 520, "Q が 0 になる、左から約3.46mの位置で M は最大になります。", "荷重の大きい右側に寄りますが、合力の位置（4m）とは一致しません。")
    b = Beam(6, S, [("tri", 0, 6, 0, 12, "12 kN/m")]).solve(); X0, X1 = 200, 740; r = f.beam_load(b, X0, X1, 86, react="num", w_h=46, react_L=28, lbl=False); X = r["X"]; (M, xm), _ = b.peak()
    f.line(X(xm), 96, X(xm), 340, "slate", 1.3, "5 5"); f.beam_diag(b, X0, X1, 246, 46, "Q", labels=[(0, "12 kN", 10, -14), (6, "−24 kN", -34, 8)], signs=False); f.beam_diag(b, X0, X1, 340, 56, "M", labels=[(xm, "約27.7 kN・m", 0, 18)])
    f.t(X1 + 10, 58, "12 kN/m", 17, "orange", True, a="l"); f.t(X0 - 22, 86, "A", 19, "navy", True); f.t(X1 + 22, 92, "B", 19, "navy", True); f.dim(X0, X(xm), 184, "約3.46 m");
    f.t(X1 + 34, 246, "Q ＝ 12 − x^2", 17, "blue", True, a="l"); f.t(X1 + 34, 346, "M ＝ 12x − x^3/3", 17, "red", True, a="l"); F.append(f)


def f09():
    f = Fig("bkj08_rei2", 414, "台形は長方形と三角形に分け、別々に求めた反力を足します。", "左は 18 ＋ 6 ＝ 24 kN、右は 18 ＋ 12 ＝ 30 kN です。")
    ps = f.panels(["台形分布", "長方形の分", "三角形の分"], ["t", "n", "n"], gap=40, divider=False)
    for k, p in enumerate(ps):
        ld = [("tri", 0, 6, 6, 12), ("w", 0, 6, 6), ("tri", 0, 6, 0, 6)][k]; b = Beam(6, S, [ld]).solve(); X0, X1 = p.x0 + 36, p.x1 - 36; X = lambda v: X0 + (X1 - X0) * v / 6; y = 180
        f.udl(X0, X1, y - 3, [26, 26, 1][k], None, h2=[52, 26, 26][k])
        if k == 0: f.t(X0 + 2, y - 48, "6 kN/m", 16, "orange", True); f.t(X1 - 8, y - 72, "12 kN/m", 16, "orange", True)
        elif k == 1: f.t(X0 + 10, y - 48, "6 kN/m", 16, "orange", True)
        else: f.t(X1 - 2, y - 48, "6 kN/m", 16, "orange", True)
        simple(f, X0, X1, y)
        if k: x = [0, 3, 4][k]; f.arrow(X(x), y - 78, X(x), y - 6, "red", 4.4, 12, "7 4"); f.t(X(x), y - 92, ["", "36 kN", "18 kN"][k], 17, "red", True)
        for x, bt in ((0, y + 29), (6, y + 36)): f.react(X(x), bt, f"{b.react[x][1]:.0f} kN", 30)
        if k: f.dim(X0, X([0, 3, 4][k]), 308, ["", "3 m", "4 m"][k], ext=290)
    f.t((ps[0].x1 + ps[1].x0) / 2, 180, "＝", 28, "navy", True); f.t((ps[1].x1 + ps[2].x0) / 2, 180, "＋", 28, "navy", True); F.append(f)


def f10():
    f = Fig("bkj09_kahi", 560, "反力は同じでも、梁の中の Q と M は同じになりません。", "合計60kNは同じです。中央の M は、置き換えると45から90kN・mへ2倍になります。")
    a, b = f.panels(["分布のまま（正しい値）", "1本に置き換えた場合"], ["t", "r"])
    for p, ld, k in ((a, ("w", 0, 6, 10, "10 kN/m"), 0), (b, ("P", 3, 60, "60 kN"), 1)):
        bm = Beam(6, S, [ld]).solve(); X0, X1 = p.x0 + 62, p.x1 - 50; X = f.beam_load(bm, X0, X1, 142, react="num", P_len=40, w_h=30, react_L=26)["X"]
        f.beam_diag(bm, X0, X1, 288, 1, "Q", labels=[(0, "30 kN", 34, -14) if k == 0 else (1.5, "30 kN", 0, -16), (6, "−30 kN", -34, 14) if k == 0 else (4.5, "−30 kN", 0, 16)], scale=1.05, signs=False); f.t((X0 + X1) / 2, 200, "反力は 30 kN ずつ", 16.5, "teald", True)
        f.beam_diag(bm, X0, X1, 364, 1, "M", labels=[(3, "45 kN・m", 0, 18) if k == 0 else (3, "90 kN・m", 0, 18)], scale=0.82)
    F.append(f)


def f11():
    f = Fig("bkj10_kiru", 460, "切ってから、取り出した側に載っている分だけをまとめます。", "右の計算では、左側に載っているはずの 20 kN が消えてしまいます。")
    a, b = f.panels(["切ったあとにまとめる", "切る前に全体をまとめる"], ["t", "r"]); y = 184
    for p, k in ((a, 0), (b, 1)):
        X0, X1 = p.x0 + 50, p.x1 - 40; X = lambda v: X0 + (X1 - X0) * v / 6; xc = X(2)
        f.beam(xc + 3, X1, y, 7, FADE); f.beam(X0, xc, y)
        if k == 0:
            f.udl(X0, xc, y - 3.5, 32, None); f.udl(xc + 6, X1, y - 3.5, 32, None, c=FADE, fill=False); f.arrow(X(1), y - 74, X(1), y - 6, "red", 4.6, 13, "8 5"); f.t(X(1), y - 88, "10 × 2 ＝ 20 kN", 16.5, "red", True); f.dim(X(1), xc, 250, "1 m", ext=200); f.t(X(4.2), y - 54, "10 kN/m", 16, "slate")
        else: f.arrow(X(3), y - 74, X(3), y - 6, "red", 4.6, 13, "8 5"); f.t(X(3), y - 88, "60 kN", 17, "red", True); f.t(X(3) + 14, y - 42, "切り口の外にある", 15.5, "slate", a="l")
        f.line(xc + 1, y - 46, xc + 1, y + 34, "red", 2.4, "6 4"); f.t(xc + 10, y + 24, "切り口", 15.5, "red", True, a="l"); f.react(X0, y, "30 kN", 34); f.dim(X0, xc, 282, "2 m", ext=268 if k == 0 else 252)
        f.eq(p.cx, 326, "M = 30 \\times 2 - 20 \\times 1 = 40\\,kN・m" if k == 0 else "M = 30 \\times 2 = 60\\,kN・m", 19, "teal" if k == 0 else "red")
        f.t(p.cx, 356, "正しい" if k == 0 else "荷重の分を引いていないので誤り", 16.5, "teald" if k == 0 else "red", True)
    F.append(f)


def f12():
    f = Fig("bkj12_ichibu", 576, "置き換えた線（灰色の点線）は、荷重が載っていない右半分では一致します。", "左半分では合いません。最大の M は、2.25mで切ってから、左側の27kNだけをまとめて求めます。")
    b = Beam(6, S, [("w", 0, 3, 12, "12 kN/m")]).solve(); q = Beam(6, S, [("P", 1.5, 36)]).solve(); X0, X1 = 200, 740; X = f.beam_load(b, X0, X1, 80, react="num", react_L=28)["X"]
    f.line(X(3), 90, X(3), 360 + 27 * 74 / 30.375, "slate", 1.3, "5 5"); f.dim(X0, X(3), 196, "3 m"); f.dim(X(3), X1, 196, "3 m")
    f.beam_diag(b, X0, X1, 272, 46, "Q", labels=[(0, "27 kN", 36, -12), (5, "−9 kN", 0, 16)], signs=False); s = f.beam_diag(b, X0, X1, 360, 74, "M", labels=None)["scale"]
    f.curve([(X(u), 360 + v * s) for u, v in zip(q.x, q.M)], "#8a97a5", 2.6, "6 5"); (M, xm), _ = b.peak(); f.line(X(xm), 272, X(xm), 360 + M * s, "slate", 1.3, "5 5"); f.dim(X0, X(xm), 326, "2.25 m"); f.circle(X(xm), 272, 4.5, "blue", None); f.t(X(xm) - 10, 288, "Q ＝ 0", 15.5, "blue", True, a="r"); f.circle(X(xm), 360 + M * s, 4.5, "red", None); f.line(X(3), 360, X(3), 360 + 27 * s, "slate", 1.3, "5 5"); f.circle(X(3), 360 + 27 * s, 4.5, "red", None)
    f.leader(X(3) + 26, 468, X(xm), 360 + M * s, "red"); f.t(X(3) + 32, 472, "最大 約30.4 kN・m", 17, "red", True, a="l"); f.leader(X0 + 52, 454, X(1.5) - 3, 360 + 40.5 * s, "#8a97a5"); f.t(X0 + 44, 464, "置き換えると 40.5 kN・m", 16, "slate", a="r")
    f.t(X0 - 22, 80, "A", 19, "navy", True); f.t(X1 + 22, 80, "B", 19, "navy", True); f.t(X1 + 46, 80, "合計 36 kN", 16, "slate", a="l"); f.leader(X(4) - 6, 436, X(3), 360 + 27 * s, "red"); f.t(X(4), 438, "荷重の端：9 × 3 ＝ 27 kN・m", 16.5, "red", True, a="l"); F.append(f)


def f13():
    f = Fig("bkj13_moment", 536, "モーメント荷重の位置で、M図には 24 kN・m の段差ができます。", "反力は、左が下向き4kN、右が上向き4kNの組です。合計は0で、回転だけを打ち消します。")
    b = Beam(6, S, [("M", 3, -24, "24 kN・m")]).solve(); X0, X1 = 200, 740; X = f.beam_load(b, X0, X1, 84, react="num", react_L=30)["X"]; f.line(X(3), 108, X(3), 330, "slate", 1.3, "5 5"); f.dim(X0, X(3), 192, "3 m"); f.dim(X(3), X1, 192, "3 m")
    f.beam_diag(b, X0, X1, 270, 46, "M", labels=[(3, "−12 kN・m", -14, -8), (3, "＋12 kN・m", 14, 10)]); f.t(X(1.0), 234, "上側が引張", 16, "slate"); f.t(X(5.0), 306, "下側が引張", 16, "slate"); f.t(X1 + 34, 270, "段差は 24", 16, "red", a="l")
    f.line(X0, 392, X1, 392, "slate", 1.4); f.beam_defl(b, X0, X1, 392, 26); f.t(X0 - 16, 392, "たわみ", 18, "orange", True, a="r"); f.t(X(1.4), 350, "左半分は上へ", 16, "slate"); f.t(X(4.6), 436, "右半分は下へ", 16, "slate")
    f.t(X0 - 22, 84, "A", 19, "navy", True); f.t(X1 + 22, 84, "B", 19, "navy", True); f.t(X1 + 34, 135, "4 × 6 ＝ 24", 16, "teald", a="l"); F.append(f)


def f14():
    f = Fig("bkj14_machigai", 462, "合力の位置は「大きい側からL/3」、大きさは「面積」で確かめます。")
    ps = f.panels(["合力の位置①", "合力の位置②", "kN と kN/m"])
    for p in ps: f.cross(p.x0 + 18, 86, 7); f.check(p.x0 + 18, 250, 9); f.line(p.x0 + 6, 228, p.x1 - 6, 228, "line", 1.3)
    for i, p in enumerate(ps):
        X0, X1 = p.x0 + 44, p.x1 - 40; X = lambda v: X0 + (X1 - X0) * v
        for y, good in ((158, 0), (322, 1)):
            c, z = ("teald", "teal") if good else ("red", "red")
            if i < 2:
                f.udl(X0, X1, y - 3, 1 if i == 0 else 40, None, h2=40 if i == 0 else 1, w=2, c=PALE); f.beam(X0, X1, y, 6); x = [[.5, 2 / 3], [2 / 3, 1 / 3]][i][good]; f.arrow(X(x), y - 62, X(x), y - 6, z, 4.6, 13)
                if i == 0: f.dim(X(x), X1, y + 22, "L/3" if good else "L/2", ext=y + 7)
                else: f.dim(X0, X(x), y + 22, "L/3", ext=y + 7) if good else f.dim(X(x), X1, y + 22, "L/3", ext=y + 7)
                s = [["真ん中に置く", "大きい側（右）から L/3"], ["小さい側から測る", "大きい側（左）から L/3"]][i][good]
            else:
                f.udl(X0, X1, y - 3, 26, None, w=2, c=PALE); f.beam(X0, X1, y, 6); f.arrow(X(.5), y - 62, X(.5), y - 6, z, 4.6, 13); f.t(X(.5) + 14, y - 50, "10 × 6 ＝ 60 kN" if good else "10 kN", 16, c, True, a="l"); f.dim(X0, X1, y + 22, "6 m", ext=y + 7); s = ["10 kN/m を 10 kN と読む", "長さを掛けて力にする"][good]
            f.t(p.cx, y + 52, s, 16.5 if good else 16, c if good else "slate", bool(good), maxw=p.w - 6)
    F.append(f)


WX = dict(H=168, s=56)      # 壁の図：1 m = 56 px
def wall(): return Frame().node("A", 0, 0).node("B", 0, 3).member("k", "A", "B").support("A", "fix").udl("k", 30, 0, 3, w2=0, direction="right")


def f15():
    f = Fig("bkj15_mondai", 336); a, b = f.panels(["練習問題：土を支える壁", "力学のモデル（壁の幅1mあたり）"], ["o", "o"], bottom=336)
    y0, y1 = 110, 278; xw = a.cx + 30; f.rect(a.x0 + 40, y0, xw - a.x0 - 40, y1 - y0, SOIL); f.line(a.x0 + 40, y0, xw, y0, "#8a6a3a", 2.4); f.rect(xw, y0 - 8, 20, y1 - y0 + 8, CONC2, "navy", 2); f.rect(xw - 60, y1, 130, 20, CONC2, "navy", 2); f.t(a.x0 + 140, 190, "土", 20, "#6d5227", True); f.t(xw + 44, 180, "壁", 18, "navy", True); f.t(xw + 5, 312, "基礎", 16.5, "slate")
    xw = b.cx + 20; fr = wall(); v = f.frame(fr, xw, y1, 56); side_tri(f, xw, y0, y1, 1, 100); v.members().supports(); f.t(xw - 118, y1 - 4, "30 kN/m", 18, "orange", True, a="r"); f.vdim(xw + 56, y0, y1, "3 m", ext=xw + 12); f.t(xw, 306, "付け根", 16.5, "slate"); F.append(f)


def f16():
    f = Fig("bkj16_kaitou", 440, "合力45kNが底から1mにあるので、付け根の M は 45 kN・m です。", "深さ1.5mの M は、切り口より上に載っている分だけをまとめて求めます。")
    a, b, c = f.panels(["合力と位置", "M図", "深さ1.5mで切る（拡大）"], ["n", "t", "n"]); y0, y1 = 104, 272; fr = wall(); r = fr.solve()
    xw = a.cx + 36; side_tri(f, xw, y0, y1, 1, 84); f.frame(fr, xw, y1, 56).members().supports(); yy = y1 - 56; f.arrow(xw - 118, yy, xw - 7, yy, "red", 4.6, 13, "8 5"); f.t(xw - 104, yy - 20, "45 kN", 18, "red", True); f.vdim(xw + 24, yy, y1, "1 m", ext=xw + 8); f.vdim(xw + 68, y0, y1, "3 m", ext=xw + 8); f.t(xw - 84, y1 + 20, "30 kN/m", 16.5, "orange", True); f.t(a.cx, 326, "30 × 3 ÷ 2 ＝ 45 kN", 17.5, "red", True)
    xw = b.cx + 46; v = f.frame(fr, xw, y1, 56); v.diag(r, "M", 1.9); v.members().supports(); f.t(xw - 96, y1 + 20, "45 kN・m", 18, "red", True); m = v.tip(r, "k", 1.5, "M", 1.9); f.circle(*m, 4.5, "red", None); f.t(m[0] - 12, m[1] - 4, "約5.6 kN・m", 16.5, "red", True, a="r"); f.t(xw + 14, y0 + 36, "土の側が", 15.5, "slate", a="l"); f.t(xw + 14, y0 + 58, "引張", 15.5, "slate", a="l"); f.t(b.cx, 326, "45 × 1 ＝ 45 kN・m", 17.5, "red", True)
    xw = c.cx + 8; k = 1.45; yc = y0 + 84 * k; f.mem((xw, y0), (xw, yc)); side_tri(f, xw, y0, yc, 1, 78, 5); yy = yc - 28 * k; f.line(xw - 90, yc + 2, xw + 60, yc + 2, "red", 2.4, "6 4"); f.t(xw + 36, yc + 18, "切り口", 15.5, "red", True)
    f.arrow(xw - 112, yy, xw - 7, yy, "red", 4.6, 13, "8 5"); f.t(xw - 92, yy - 20, "11.25 kN", 16.5, "red", True); f.vdim(xw + 20, yy, yc, "0.5 m", ext=xw + 8); f.t(xw - 62, yc + 20, "15 kN/m", 16.5, "orange", True); f.vdim(xw + 76, y0, yc, "1.5 m", ext=xw + 8); f.t(c.cx, 326, "11.25 × 0.5 ＝ 約5.6 kN・m", 17.5, "red", True, maxw=c.w - 2); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f09, f10, f11, f08, f12, f13, f14, f15, f16): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
