# -*- coding: utf-8 -*-
"""曲げモーメントとは — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from kb import *
from mech import Beam, Frame
SS = lambda L: [(0, "pin"), (L, "roller")]
EX = Beam(8, SS(8), [("P", 3, 40, "40 kN")]).solve()       # 例題1（「せん断力とは」と共通）
F = []


class Fig(Fig):
    """等分布荷重の端の矢印が固定端の壁に重ならないよう、固定端の位置の矢印だけを省く"""
    _wall = ()

    def beam_load(self, b, x0, x1, y, **k):
        self._wall = [x0 + (x1 - x0) * v / b.L for v, s in b.supports if s == "fix"]
        try: return super().beam_load(b, x0, x1, y, **k)
        finally: self._wall = ()

    def udl(self, *a, **k): self._udl = True; super().udl(*a, **k); self._udl = False
    _udl = False

    def arrow(self, xa, ya, xb, yb, *a, **k):
        if self._udl and any(abs(xa - v) < 1 for v in self._wall): return
        return super().arrow(xa, ya, xb, yb, *a, **k)


def arc_pts(cx, y, half, R, off=0.0, n=40, a0=-1, a1=1):
    """中立軸の長さ 2*half・半径 R で下に凸に曲がった部材の、中立軸から off（下が＋）の線。中立軸の最下点が (cx, y)"""
    th = half / R
    return [(cx + (R + off) * math.sin(th * (a0 + (a1 - a0) * i / n)), y - R + (R + off) * math.cos(th * (a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def f01():
    f = Fig("mgm01_toha", 392, "曲げモーメントは、部材を曲げようとして、部材の中に生じる働きです。", "切り口の左右には、向きが反対で大きさが同じ M が、一対になって現れます。")
    a, b = f.panels(["定規を両手で曲げると", "まん中で切って、中をのぞくと"], ["n", "t"])
    y, R, H = 176, 300, 120; top, bot = arc_pts(a.cx, y, H, R, -11), arc_pts(a.cx, y, H, R, 11)
    f.poly(top + bot[::-1], "#fff8e6", "slate", 2.2)
    for i in range(1, 40, 2):
        (x0, y0), (x1, y1) = top[i], arc_pts(a.cx, y, H, R, -4)[i]; f.line(x0, y0, x1, y1, "slate", 1.3)
    xl, xr, ye = top[0][0] - 6, top[-1][0] + 6, (top[0][1] + bot[0][1]) / 2
    f.moment(xl - 30, ye, 25, cw=True, c="orange"); f.moment(xr + 30, ye, 25, cw=False, c="orange")
    f.t(xl - 14, ye + 50, "左手", 17, "orange", True); f.t(xr + 14, ye + 50, "右手", 17, "orange", True)
    f.t(a.cx, 128, "上の面は縮む", 17, "purple", True); f.t(a.cx, 214, "下の面は伸びる", 17, "teald", True)
    f.t(a.cx, 262, "手の力は両端にしか加えていないのに、", 16, "slate"); f.t(a.cx, 286, "定規は全体が曲がる", 16, "slate")
    y = 164; g = 58; w = 112
    for s in (-1, 1):
        x0 = b.cx + s * g; f.rect(min(x0, x0 + s * w), y - 14, w, 28, "#fff8e6", "slate", 2.2); f.line(x0, y - 24, x0, y + 24, "red", 2.4, "6 4")
        f.moment(x0 + s * (w + 26), y, 19, cw=s < 0, c="orange"); f.moment(x0 - s * 27, y, 19, cw=s > 0, c="red")
    f.t(b.cx - 27, y - 38, "M", 20, "red", True); f.t(b.cx + 27, y - 38, "M", 20, "red", True)
    f.t(b.cx - g - w / 2, y + 40, "左の部分", 16.5, "navy", True); f.t(b.cx + g + w / 2, y + 40, "右の部分", 16.5, "navy", True)
    f.t(b.cx, 244, "赤い矢印が曲げモーメント M", 18, "red", True); f.t(b.cx, 274, "切る前は、となりの部分から受けていた働き", 16, "slate", maxw=b.w - 10); F.append(f)


def f02():
    f = Fig("mgm02_chigai", 432, "外から回す働きが力のモーメント、中で生じるのが曲げモーメントです。", "どちらも大きさは「力 × 距離」で求めるので、単位も同じになります。")
    a, b = f.panels(["力のモーメント（外から回す）", "曲げモーメント（部材の中）"], ["n", "t"])
    bx, y = a.x0 + 104, 176; xe = a.x1 - 62
    f.rect(bx + 26, y - 9, xe - bx - 14, 18, STEEL, "navy", 2.2, rx=8); f.circle(bx, y, 32, STEEL, "navy", 2.2)
    f.poly([(bx + 17 * math.cos(math.radians(60 * i + 30)), y + 17 * math.sin(math.radians(60 * i + 30))) for i in range(6)], "white", "navy", 2.2)
    f.load(xe, y - 9, 46, "力 F"); f.moment(bx, y, 48, cw=True, c="orange", start=-200, span=150); f.t(bx - 4, y - 68, "回そうとする", 16.5, "orange", True)
    f.dim(bx, xe, 238, "距離 r", ext=y + 34); f.t(bx, 268, "ボルト", 16, "slate"); f.eq(a.cx + 14, 312, "F \\times r", 22, "orange")
    X0, X1, y = b.x0 + 60, b.x1 - 60, 146; xc = X0 + 0.36 * (X1 - X0)
    f.beam(X0, X1, y); f.support("fix", X0, y, side="l", s=0.8); f.load(X1, y - 3, 32, "力 P"); f.line(xc, y - 26, xc, y + 24, "red", 2.4, "6 4"); f.t(xc, y - 38, "ここで切る", 16, "red", True)
    y = 226; f.beam(xc, X1, y); f.load(X1, y - 3, 32, "P", lside="r"); f.line(xc, y - 24, xc, y + 24, "red", 2.4, "6 4"); f.moment(xc - 74, y, 21, cw=False, c="red"); f.t(xc - 74, y - 38, "M", 20, "red", True); f.t((xc + X1) / 2, 200, "先端側を取り出す", 16, "slate")
    f.arrow(xc - 16, y + 24, xc - 16, y - 22, "blue", 4.2, 12); f.t(xc - 16, y + 40, "Q", 18, "blue", True)
    f.dim(xc, X1, 268, "距離 x", ext=y + 30); f.eq(b.cx + 14, 312, "M = P \\times x", 22, "red"); F.append(f)


def f03():
    f = Fig("mgm03_naka", 486, "曲げモーメントの中身は、押す力 C と引く力 T の一対の力です。", "幅120 × 高さ240 mm の長方形断面で、もとの形に戻る範囲（弾性）の計算例です。")
    a, b, c = f.panels(["① 曲げる前と後", "② 切り口の力の分布", "③ 1本ずつにまとめる"], ["n", "n", "t"], [1.02, 1, 1.02])
    # ① 曲がる前後（中立軸の長さは変わらない）
    H, h = 104, 27; y = 112; f.rect(a.cx - H, y - h, 2 * H, 2 * h, WOOD, "#8a6a3a", 2)
    for i in range(1, 6): x = a.cx - H + 2 * H * i / 6; f.line(x, y - h, x, y + h, "#8a6a3a", 1.4)
    f.t(a.cx, 156, "曲げる前", 16, "slate"); y, R = 268, 190; up, dn = arc_pts(a.cx, y, H, R, -h), arc_pts(a.cx, y, H, R, h); f.poly(up + dn[::-1], WOOD, "#8a6a3a", 2)
    for i in range(1, 6):
        t = -1 + 2 * i / 6; p, q = arc_pts(a.cx, y, H, R, -h, 1, t, t)[0], arc_pts(a.cx, y, H, R, h, 1, t, t)[0]; f.line(*p, *q, "#8a6a3a", 1.4)
    f.curve(arc_pts(a.cx, y, H, R), "slate", 1.8, "6 4")
    f.arrow(a.cx - 46, 212, a.cx - 6, 217, "purple", 3.4, 10); f.arrow(a.cx + 46, 212, a.cx + 6, 217, "purple", 3.4, 10); f.t(a.cx, 190, "上は縮む", 17, "purple", True)
    f.arrow(a.cx - 8, 311, a.cx - 52, 305, "teal", 3.4, 10); f.arrow(a.cx + 8, 311, a.cx + 52, 305, "teal", 3.4, 10); f.t(a.cx, 334, "下は伸びる", 17, "teald", True); f.t(a.cx, 368, "破線：長さが変わらない所（中立軸）", 14.5, "slate", maxw=a.w - 4)
    # ② 三角形の分布（0.72 px/mm）
    s = 0.72; yt = 118; hh = 240 * s; ym = yt + hh / 2; yb = yt + hh; wmax = 84
    for p, sh in ((b, 92), (c, 60)):
        xf = p.x0 + sh; f.rect(xf - 52, yt, 52, hh, WOOD, None); f.line(xf - 52, yt, xf, yt, "#8a6a3a", 2); f.line(xf - 52, yb, xf, yb, "#8a6a3a", 2); f.line(xf, yt - 8, xf, yb + 8, "red", 2.4)
    xf = b.x0 + 92; f.poly([(xf, yt), (xf + wmax, yt), (xf, ym)], F_N, "purple", 2); f.poly([(xf, yb), (xf + wmax, yb), (xf, ym)], F_T, "teal", 2)
    for k in range(4):
        r = 1 - 0.23 * k - 0.05; d = r * hh / 2; f.arrow(xf + wmax * r, ym - d, xf + 3, ym - d, "purple", 2.6, 9); f.arrow(xf + 3, ym + d, xf + wmax * r, ym + d, "teal", 2.6, 9)
    f.t(xf + wmax + 14, yt + 18, "圧縮", 17, "purple", True, "l"); f.t(xf + wmax + 14, yb - 18, "引張", 17, "teald", True, "l"); f.line(xf - 52, ym, xf + 118, ym, "slate", 1.4, "6 4"); f.t(xf + 124, ym, "0", 17, "slate", a="l")
    f.t(b.cx, yb + 32, "端ほど大きく、まん中は 0", 16, "slate"); f.t(xf - 26, ym - 18, "梁", 16, "navy", True); f.vdim(b.x0 + 28, yt, yb, "", side="l"); f.t(b.x0 + 14, ym, "240 mm", 15, "slate", rot=-90)
    # ③ 合力
    xf = c.x0 + 60; yc, yT = yt + 40 * s, yb - 40 * s; f.arrow(xf + 92, yc, xf + 4, yc, "purple", 7, 18); f.arrow(xf + 4, yT, xf + 92, yT, "teal", 7, 18)
    f.t(xf + 50, yc - 21, "C", 20, "purple", True); f.t(xf + 50, yT + 22, "T", 20, "teald", True); f.vdim(xf + 108, yc, yT, "j", "red", 19); f.t(xf + 118, ym + 24, "160 mm", 16, "red", a="l")
    f.t(xf + 104, yc - 17, "56.25 kN", 17, "purple", True, "l"); f.t(xf + 104, yT + 17, "56.25 kN", 17, "teald", True, "l"); f.eq(c.cx, yb + 34, "M = C \\times j", 20, "red"); f.t(c.cx, yb + 62, "56.25 × 0.16 ＝ 9 kN・m", 17, "red", True); F.append(f)


def f04():
    f = Fig("mgm04_seifu", 452, "どちらの面が引っ張られるかで、正曲げと負曲げを見分けます。", "赤い M図は、引っ張られる側（引張側）に描いてあります。橙の破線は、曲がった形です。")
    a, b, c = f.panels(["正曲げ（下側が引張）", "負曲げ（上側が引張）", "柱（左右で見る）"], ["n", "n", "t"])
    bm = Beam(6, SS(6), [("P", 3, 30, "荷重")]).solve(); X0, X1 = a.x0 + 40, a.x1 - 40; f.beam_load(bm, X0, X1, 134, P_len=30); f.beam_defl(bm, X0, X1, 137, 26)
    f.beam_diag(bm, X0, X1, 226, 46, "M", labels=None, name=False); f.t(a.cx, 244, "M図", 17, "red", True)
    cb = Beam(4, [(0, "fix")], [("P", 4, 30, "荷重")]).solve(); X0, X1 = b.x0 + 54, b.x1 - 44; f.beam_load(cb, X0, X1, 134, P_len=30); f.beam_defl(cb, X0, X1, 137, 30)
    f.beam_diag(cb, X0, X1, 260, 46, "M", labels=None, name=False); f.t(X0 + 44, 244, "M図", 17, "red", True)
    for p, u, v, s in ((a, "上：圧縮", "下：引張", "例：単純梁のまん中"), (b, "上：引張", "下：圧縮", "例：片持ち梁の付け根")):
        cu, cv = ("purple", "teald") if p is a else ("teald", "purple")
        f.t(p.cx - 50, 304, u, 17.5, cu, True); f.t(p.cx + 50, 304, v, 17.5, cv, True); f.t(p.cx, 338, s, 16, "slate")
    fr = Frame(); fr.node("A", 0, 0).node("B", 0, 3); fr.member("AB", "A", "B").support("A", "fix").nodal("B", fx=10); r = fr.solve(); mg = 30 / abs(r.info["AB"]["v"][-1])
    v = f.frame(fr, c.x0 + 128, 262, 50); v.defl(r, mg); v.diag(r, "M", 1.5); v.members().supports(); x, y = v.pt("B"); f.hload(x, y, 34, "水平力", lpos="above", size=17)
    f.t(x - 60, 236, "M図", 17, "red", True, "r"); f.t(x + 40, 206, "右側は圧縮", 16.5, "purple", True, "l"); f.t(x + 40, 236, "左側は引張", 16.5, "teald", True, "l")
    f.t(c.cx, 304, "「下側」がない", 17.5, "navy", True); f.t(c.cx, 338, "左右のどちらが引張かで示す", 16, "slate"); F.append(f)


def f05():
    f = Fig("mgm05_tejun", 422, "切る → 片側だけ取り出す → 切り口まわりに足す、の3手順です。", "例題1：長さ8 m の単純梁の、荷重の位置で M を求めているところです。")
    a, b, c = f.panels(["① 知りたい位置で切る", "② 片側だけ取り出す", "③ 切り口まわりに足す"], ["n", "n", "t"], [1.16, 0.95, 1])
    X0, X1, y = a.x0 + 36, a.x1 - 36, 164; X = lambda v: X0 + (X1 - X0) * v / 8
    r = f.beam_load(EX, X0, X1, y, react="num", P_len=40, react_L=28); f.line(X(3) - 11, y - 34, X(3) - 11, 236, "red", 2.4, "6 4"); f.t(X(3) - 11, 250, "切る", 17, "red", True)
    f.dim(X(0), X(3), 290, "3 m", ext=278); f.dim(X(3), X(8), 290, "5 m", ext=278); f.t(X0 - 20, y, "A", 18, "navy", True); f.t(X1 + 20, y, "B", 18, "navy", True)
    x0, x1 = b.x0 + 34, b.x0 + 150; f.beam(x0, x1, y); f.react(x0, y + 2, "25 kN", 34); f.line(x1 + 2, y - 26, x1 + 2, y + 26, "red", 2.4, "6 4")
    f.arrow(x1 + 16, y - 26, x1 + 16, y + 26, "blue", 4.2, 12); f.t(x1 + 16, y + 42, "Q", 19, "blue", True); f.moment(x1 + 62, y, 21, cw=False, c="red"); f.t(x1 + 62, y + 42, "M", 20, "red", True)
    f.t(b.cx, 258, "切り口に M と Q を描く", 16.5, "navy", True); f.t(b.cx, 288, "（図の向きを＋とする）", 15.5, "slate")
    x0, x1 = c.x0 + 48, c.x1 - 72; f.beam(x0, x1, y); f.react(x0, y + 2, "25 kN", 34); f.circle(x1, y, 7, "red", None); f.t(x1 + 14, y, "切り口", 16, "red", True, "l"); f.dim(x0, x1, 120, "距離 3 m", ext=y - 8)
    f.eq(c.cx, 258, "M = 25 \\times 3", 21, "red"); f.eq(c.cx, 292, "= 75\\,kN・m", 21, "red"); F.append(f)


def f06():
    f = Fig("mgm06_dochira", 430, "左側で計算しても右側で計算しても、答えは同じ 30 kN・m です。", "力の数が少ない側を選ぶと、計算が短くなります。")
    a, b = f.panels(["左側（外からの力が2つ）", "右側（外からの力が1つ）"], ["n", "t"], [1.45, 1])
    s = 52; y = 158; X0 = a.x0 + 60; X = lambda v: X0 + s * v
    f.load(X(3), y - 3, 40, "40 kN"); f.beam(X(0), X(6), y); f.react(X(0), y + 2, "25 kN", 34); f.t(X(0) - 20, y, "A", 18, "navy", True); f.line(X(6) + 2, y - 26, X(6) + 2, y + 26, "red", 2.4, "6 4")
    f.arrow(X(6) + 16, y + 26, X(6) + 16, y - 26, "blue", 4.2, 12); f.t(X(6) + 22, y + 42, "Q（15 kN）", 16, "blue", True); f.moment(X(6) + 64, y, 21, cw=False, c="red"); f.t(X(6) + 64, y - 38, "M", 20, "red", True)
    f.dim(X(3), X(6), 246, "3 m", ext=234); f.line(X(3), y + 8, X(3), 236, "slate", 1.2, "4 4"); f.dim(X(0), X(6), 274, "6 m", ext=234); f.eq(a.cx, 318, "M = 25 \\times 6 - 40 \\times 3 = 150 - 120 = 30", 20, "red")
    X0 = b.x0 + 142 - 6 * s
    f.beam(X(6), X(8), y); f.react(X(8), y + 2, "15 kN", 34); f.t(X(8) + 20, y, "B", 18, "navy", True); f.line(X(6) - 2, y - 26, X(6) - 2, y + 26, "red", 2.4, "6 4")
    f.arrow(X(6) - 16, y - 26, X(6) - 16, y + 26, "blue", 4.2, 12); f.t(X(6) - 26, y + 42, "Q（15 kN）", 16, "blue", True); f.moment(X(6) - 64, y, 21, cw=True, c="red"); f.t(X(6) - 64, y - 38, "M", 20, "red", True)
    f.dim(X(6), X(8), 246, "2 m", ext=234); f.eq(b.cx, 318, "M = 15 \\times 2 = 30", 20, "red"); F.append(f)


def f07():
    f = Fig("mgm07_hikaku", 674, "合計 60 kN と長さ 6 m が同じでも、M は支え方と載せ方で大きく変わります。", "赤い M図は、すべて同じ縮尺で、引っ張られる側に描いてあります。")
    ps = f.panels(["片持ち梁", "単純梁", "両端固定梁"], bottom=f.bottom); SC = 0.56; W10 = ("w", 0, 6, 10, "10 kN/m"); P60 = ("P", 3, 60, "60 kN"); sup = ([(0, "fix")], SS(6), [(0, "fix"), (6, "fix")])
    for i, p in enumerate(ps):
        bm = Beam(6, sup[i], [W10]).solve(); X0, X1 = p.x0 + 44, p.x1 - 44; f.beam_load(bm, X0, X1, 134, w_h=28, sup_s=0.85); y = 296 if i == 0 else 236; mid = (X0 + X1) / 2
        f.beam_diag(bm, X0, X1, y, 1, "M", labels=None, name=False, scale=SC)
        if i == 0: f.t(X0 + 36, 204, "180 kN・m（上側が引張）", 17, "red", True, "l")
        if i == 1: f.t(mid, 282, "45 kN・m", 17, "red", True)
        if i == 2: f.t(X0 - 8, 202, "30", 17, "red", True, "l"); f.t(X1 + 8, 202, "30", 17, "red", True, "r"); f.t(mid, 264, "15 kN・m", 17, "red", True)
    f.line(12, 330, W - 12, 330, "line", 1.6)
    p = ps[0]; x = p.x0 + 66; f.line(x, 420, x, 420 + 90 * SC, "red", 4); f.line(x - 9, 420, x + 9, 420, "red", 2.4); f.line(x - 9, 420 + 90 * SC, x + 9, 420 + 90 * SC, "red", 2.4)
    f.t(x + 20, 420 + 45 * SC, "M図のこの高さが 90 kN・m", 15.5, "red", True, "l", maxw=p.x1 - x - 24); f.t(p.cx, 382, "上の段：全体に 10 kN/m", 16, "slate"); f.t(p.cx, 510, "下の段：中央に 60 kN", 16, "slate"); f.t(p.cx, 542, "片持ち梁は、中央に集めても", 16, "slate"); f.t(p.cx, 566, "付け根は 180 kN・m のまま", 16, "red", True)
    for i in (1, 2):
        p = ps[i]; bm = Beam(6, sup[i], [P60]).solve(); X0, X1 = p.x0 + 44, p.x1 - 44; mid = (X0 + X1) / 2; f.beam_load(bm, X0, X1, 418, P_len=38, sup_s=0.85); y = 500; f.beam_diag(bm, X0, X1, y, 1, "M", labels=None, name=False, scale=SC)
        if i == 1: f.t(mid, y + 90 * SC + 17, "90 kN・m", 17, "red", True)
        else: f.t(X0 - 8, y - 40, "45", 17, "red", True, "l"); f.t(X1 + 8, y - 40, "45", 17, "red", True, "r"); f.t(mid, y + 45 * SC + 17, "45 kN・m", 17, "red", True)
    F.append(f)


def f08():
    f = Fig("mgm08_saidai", 490, "M が最大になる候補は、Q の符号が変わる位置と、固定された端です。", "Q図は上を＋、M図は引張側に描いています。まず、この位置の値を比べます。")
    ps = f.panels(["荷重の位置（単純梁）", "固定端（片持ち梁）", "支点の上（連続梁）"], ["t", "t", "t"])
    bs = (EX, Beam(4, [(0, "fix")], [("w", 0, 4, 10, "w")]).solve(), Beam(12, [(0, "pin"), (6, "roller"), (12, "roller")], [("w", 0, 12, 10, "w")]).solve())
    for i, (p, bm) in enumerate(zip(ps, bs)):
        X0, X1 = p.x0 + 46, p.x1 - 22; r = f.beam_load(bm, X0, X1, 132, P_len=26, w_h=24, sup_s=0.8, lbl=i > 0); X = r["X"]; xm = X((3, 0, 6)[i]); yq, ym = 222, (310, 352, 330)[i]
        if i == 0: f.t(X(3) + 12, 104, "40 kN", 17, "orange", True, "l")
        f.beam_diag(bm, X0, X1, yq, 28, "Q", labels=None, name=False, signs=False); f.beam_diag(bm, X0, X1, ym, 46, "M", labels=None, name=False); f.t(X0 - 10, yq, "Q", 18, "blue", True, "r"); f.t(X0 - 10, ym, "M", 18, "red", True, "r")
        if i != 1: f.line(xm, 178 if i else 142, xm, ym + (46 if i == 0 else -46), "slate", 1.4, "5 5")
        f.circle(xm, ym + (46 if i == 0 else -46), 5.5, "red", None)
        for v, q in (((1.5, "＋"), (5.5, "−")), ((0.7, "＋"),), ((5.45, "−"), (6.55, "＋")))[i]: f.t(X(v), yq - bm.at("Q", v) * 28 / max(abs(z) for z in bm.Q) / 2, q, 14, "blue", True)
    f.t(ps[0].cx + 12, 384, "＋から−に変わる所で最大", 16, "navy", True, maxw=ps[0].w - 40)
    f.t(ps[1].x0 + 66, 298, "端で最大（上側が引張）", 16, "navy", True, "l", maxw=ps[1].w - 70); f.t(ps[2].cx + 6, 384, "−から＋に変わる所（上側が引張）", 15.5, "navy", True, maxw=ps[2].w - 6); F.append(f)


def f09():
    f = Fig("mgm09_junmage", 548, "Q が 0 の区間では曲げモーメントが一定になり、これを純曲げといいます。", "梁の自重を無視した場合です。梁の曲げ実験では、この載せ方がよく使われます。")
    b = Beam(6, SS(6), [("P", 2, 20, "20 kN"), ("P", 4, 20, "20 kN")]).solve(); X0, X1 = 200, 740; X = lambda v: X0 + (X1 - X0) * v / 6
    f.rect(X(2), 84, X(4) - X(2), 370, "#eef8f4"); r = f.beam_load(b, X0, X1, 88, react="num", P_len=40, react_L=28)
    f.t(X(3), 106, "純曲げの区間", 17, "teald", True); [(f.arrow(X(v), 206, X(v + 2), 206, "slate", 1.6, 8, both=True), f.t(X(v + 1), 192, "2 m", 16, "slate")) for v in (0, 2, 4)]
    f.beam_diag(b, X0, X1, 278, 40, "Q", labels=[(0, "20 kN", 34, -16), (6, "−20 kN", -34, 16)]); f.beam_diag(b, X0, X1, 370, 56, "M", labels=None)
    f.t(X(3), 262, "Q ＝ 0", 18, "blue", True); f.t(X(3), 398, "40 kN・m で一定", 18, "red", True); f.t(X1 + 34, 278, "中央 20 − 20 ＝ 0", 16, "blue", a="l"); f.t(X1 + 34, 392, "中央 20 × 2 ＝ 40", 16, "red", a="l"); F.append(f)


def f10():
    f = Fig("mgm10_jitsumu", 428, "M図を見ると、鉄筋を多く入れる側と、継手を置く位置が決めやすくなります。", "柱と一体の梁に、鉛直の荷重が載った例です。地震のときは、端の下側も引張になることがあります。")
    a, b = f.panels(["鉄筋コンクリートの梁", "鉄骨の梁"], ["n", "n"]); bm = Beam(6, [(0, "fix"), (6, "fix")], [("w", 0, 6, 10)]).solve(); x0f = 6 * (0.5 - math.sqrt(3) / 6)
    for p, rc in ((a, 1), (b, 0)):
        X0, X1 = p.x0 + 62, p.x1 - 62; X = lambda v: X0 + (X1 - X0) * v / 6; yt, yb = 126, 178
        for x, s in ((X0, -1), (X1, 1)): f.rect(min(x, x + s * 38), 92, 38, 122, CONC2 if rc else STEEL, "navy", 2)
        if rc:
            f.rect(X0, yt, X1 - X0, yb - yt, CONC, "navy", 2)
            for y in (yt + 11, yb - 11): f.line(X0 - 26, y, X1 + 26, y, "teal", 2)
            for u, v, y in ((-26, X(1.7) - X0, yt + 11), (X(4.3) - X0, X1 - X0 + 26, yt + 11), (X(1.2) - X0, X(4.8) - X0, yb - 11)): f.line(X0 + u, y, X0 + v, y, "teal", 6.5)
            f.t(X(0.95), yt - 18, "上側に多く", 16.5, "teald", True); f.t(X(5.05), yt - 18, "上側に多く", 16.5, "teald", True); f.t(X(3), yb + 20, "下側に多く", 16.5, "teald", True)
        else:
            f.rect(X0, yt, X1 - X0, yb - yt, "white", "navy", 2); f.rect(X0, yt, X1 - X0, 8, "navy"); f.rect(X0, yb - 8, X1 - X0, 8, "navy")
            for v in (x0f, 6 - x0f):
                x = X(v); f.rect(x - 24, yt - 5, 48, 5, "orange"); f.rect(x - 24, yb, 48, 5, "orange"); f.rect(x - 22, yt + 12, 44, 28, "#fbe3cf", "orange", 1.8); f.line(x, yt, x, yb, "navy", 1.6)
                f.t(x, yt - 22, "継手", 17, "orange", True); f.line(x, yb + 10, x, 278, "slate", 1.4, "5 5")
        f.beam_diag(bm, X0, X1, 278, 40, "M", labels=None, name=False); f.t(X0 - 10, 278, "M図", 17, "red", True, "r")
        f.t(X(3), 324, "太い緑の線：引っ張られる側の鉄筋" if rc else "継手は、曲げの小さい位置に置くことが多い", 16, "navy", True, maxw=p.w - 10)
    F.append(f)


def f11():
    f = Fig("mgm11_machigai", 548, "距離の測り方、M図を描く側、荷重をまとめる順番を見直します。", "上の段が間違い、下の段が正しい考え方です。")
    ps = f.panels(["距離の測り方", "M図を描く側", "等分布荷重のまとめ方"], ["n", "n", "n"]); ym = 262
    for p in ps: f.cross(p.x0 + 18, 86, 7); f.check(p.x0 + 18, ym + 24, 9); f.line(p.x0 + 6, ym, p.x1 - 6, ym, "line", 1.4)
    p = ps[0]; s = 32
    for y, ok in ((206, 0), (406, 1)):
        x0 = p.x0 + 64; x1, y1 = x0 + 4 * s, y - 3 * s; f.mem((x0, y), (x1, y1)); f.support("fix", x0, y, "b", 0.9); f.load(x1, y1 - 3, 28, "10 kN", lside="r"); f.circle(x0, y, 6, "red", None)
        if ok: f.line(x1, y1 + 6, x1, y + 24, "slate", 1.2, "4 4"); f.dim(x0, x1, y + 24, "4 m", c="teald", ext=y + 12); f.t(p.x0 + 6, 312, "M を求める点", 16, "red", True, "l"); f.t(p.x0 + 6, 333, "（固定された根元）", 15, "red", a="l"); f.line(x0 - 14, 346, x0 - 3, y - 9, "red", 1.4); f.t(p.cx, 452, "力に直角な距離 4 m で 40 kN・m", 16.5, "teald", True, maxw=p.w - 6)
        else:
            nx, ny = -0.6 * 15, -0.8 * 15; f.arrow(x0 + nx, y + ny, x1 + nx, y1 + ny, "red", 1.8, 8, both=True); f.t((x0 + x1) / 2 - 22, (y + y1) / 2 - 22, "5 m", 17, "red", True, "r"); f.t(p.cx, 240, "材に沿う 5 m で 50 kN・m とする", 16, "slate", maxw=p.w - 6)
    p = ps[1]; cb = Beam(4, [(0, "fix")], [("P", 4, 10)]).solve(); X0, X1 = p.x0 + 64, p.x1 - 44
    f.poly([(X0, 140), (X0, 186), (X1, 140)], F_M, "red", 2.4); f.beam(X0, X1, 140, 6); f.support("fix", X0, 140, "l", 0.8); f.load(X1, 137, 28); f.t(p.cx, 240, "圧縮側（下側）に描いてしまう", 16, "slate")
    y = 386; f.beam_diag(cb, X0, X1, y, 46, "M", labels=None, name=False); f.beam(X0, X1, y, 6); f.support("fix", X0, y, "l", 0.8); f.load(X1, y - 3, 28); f.t(p.cx, 452, "引張側（上側）に描く", 16.5, "teald", True)
    p = ps[2]; X0, X1 = p.x0 + 50, p.x1 - 34; X = lambda v: X0 + (X1 - X0) * v / 6
    y = 168; f.udl(X0, X1, y - 2, 18, w=1.6, c="#e3b894"); f.beam(X0, X1, y, 6); f.react(X0, y, "30", 24, w=3.6, size=16); f.react(X1, y, "30", 24, w=3.6, size=16); f.load(X(3), y - 2, 44, w=4.8); f.t(X(3) + 12, y - 48, "全部で 60 kN", 16, "orange", True, "l"); f.t(p.cx, 240, "先に全体をまとめ 90 kN・m とする", 16, "slate", maxw=p.w - 6)
    y = 366; f.udl(X0, X(3), y - 2, 18, w=1.6, c="#e3b894"); f.beam(X0, X(3), y, 6); f.react(X0, y, "30", 24, w=3.6, size=16); f.line(X(3) + 2, y - 26, X(3) + 2, y + 22, "red", 2.2, "6 4"); f.load(X(1.5), y - 2, 42, w=4.8); f.t(X(1.5) + 12, y - 46, "左半分の 30 kN", 16, "orange", True, "l"); f.t(X(3) + 12, y, "切り口", 16, "red", True, "l")
    f.dim(X(1.5), X(3), y + 30, "1.5 m", size=15, ext=y + 6); f.t(p.cx, 452, "切ってからまとめて 45 kN・m", 16.5, "teald", True, maxw=p.w - 6); F.append(f)


Q1 = lambda: Beam(2, [(0, "fix")], [("w", 0, 2, 6, "6 kN/m")]).solve()
Q2 = lambda: Beam(4, SS(4), [("P", 1, 10, "10 kN")]).solve()


def f12():
    f = Fig("mgm12_mondai", 290); a, b = f.panels(["問題1　付け根の M は？", "問題2　荷重の位置の M は？"], ["o", "o"], bottom=290)
    r = f.beam_load(Q1(), a.x0 + 90, a.x1 - 70, 148, w_h=34); f.dim(r["X"](0), r["X"](2), 226, "2 m", ext=184)
    r = f.beam_load(Q2(), b.x0 + 64, b.x1 - 64, 148, P_len=40); X = r["X"]; f.dim(X(0), X(1), 226, "1 m", ext=204); f.dim(X(1), X(4), 226, "3 m", ext=204); f.t(X(0) - 24, 148, "A", 18, "navy", True); f.t(X(4) + 24, 148, "B", 18, "navy", True); F.append(f)


def f13():
    f = Fig("mgm13_kaitou", 440, "問題1は 12 kN・m（上側が引張）、問題2は 7.5 kN・m（下側が引張）です。", "2つの M図は同じ縮尺です。問題2は、右側から計算しても 2.5 × 3 ＝ 7.5 になります。")
    a, b = f.panels(["問題1の解答", "問題2の解答"], ["t", "t"]); s = 5
    b1, b2 = Q1(), Q2(); X0, X1 = a.x0 + 90, a.x1 - 70; f.beam_load(b1, X0, X1, 140, w_h=30); f.beam_diag(b1, X0, X1, 274, 1, "M", labels=[(0, "12 kN・m", 16, -10)], scale=s); xm = X0 + (X1 - X0) / 2
    f.t(a.cx, 318, "合計 6 × 2 ＝ 12 kN、付け根まで 1 m", 16, "slate"); f.eq(a.cx, 344, "M = 12 \\times 1 = 12", 19, "red")
    X0, X1 = b.x0 + 90, b.x1 - 50; r = f.beam_load(b2, X0, X1, 140, P_len=36, react="num", react_L=26); f.beam_diag(b2, X0, X1, 246, 1, "M", labels=[(1, "7.5 kN・m", 14, 10)], scale=s)
    f.t(b.cx, 318, "R_A ＝ 7.5 kN、荷重まで 1 m", 16, "slate"); f.eq(b.cx, 344, "M = 7.5 \\times 1 = 7.5", 19, "red"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
