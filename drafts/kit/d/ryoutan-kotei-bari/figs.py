# -*- coding: utf-8 -*-
"""両端固定梁 — 図版。梁・骨組の図はすべて計算結果（mech）から描く"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from mech import Beam, Frame, val
PIN, FIX, FR = [(0, "pin"), (6, "roller")], [(0, "fix"), (6, "fix")], [(0, "fix"), (6, "roller")]
UDL = [("w", 0, 6, 20, "20 kN/m")]
XI = (1 - 1 / math.sqrt(3)) / 2            # 変曲点 0.2113
F = []


class Fig(Fig):
    """固定端では、等分布荷重の矢印を壁の線から少し離して描く"""
    ins = (0, 0)
    def beam_load(self, b, *a, **k):
        e = {x for x, kd in b.supports if kd == "fix"}; self.ins = (9 if 0 in e else 0, 9 if b.L in e else 0); r = super().beam_load(b, *a, **k); self.ins = (0, 0); return r
    def udl(self, x1, x2, *a, **k): super().udl(x1 + self.ins[0], x2 - self.ins[1], *a, **k)


SKIN = "#f6dcc4"


def end_m(f, X0, X1, y, s):
    """固定端のモーメント反力（左端は反時計回り、右端は時計回り）"""
    f.moment(X0 - 40, y, 20, cw=False, c="teal"); f.moment(X1 + 40, y, 20, cw=True, c="teal"); f.t(X0 - 42, y - 44, s, 16, "teald", True); f.t(X1 + 42, y - 44, s, 16, "teald", True)


def bend(b, x0, x1, y, h, d, n=80):
    """せい d(px) の梁を、計算したたわみ曲線に沿って描くための上面・下面の点列"""
    m = max(abs(v) for v in b.v); C_ = [(x0 + (x1 - x0) * i / n, y - b.at("v", b.L * i / n) / m * h) for i in range(n + 1)]; up, dn = [], []
    for i in range(n + 1):
        (xa, ya), (xb, yb) = C_[max(i - 1, 0)], C_[min(i + 1, n)]; l = math.hypot(xb - xa, yb - ya); nx, ny = -(yb - ya) / l, (xb - xa) / l
        up.append((C_[i][0] - nx * d / 2, C_[i][1] - ny * d / 2)); dn.append((C_[i][0] + nx * d / 2, C_[i][1] + ny * d / 2))
    return up, dn


def fist(f, x, y, s=1):
    """定規を握る手（模式図）。s=1 左手, -1 右手"""
    f.rect(x - 60 if s > 0 else x + 6, y - 15, 54, 34, SKIN, "#a8754a", 2, rx=10)
    f.rect(x - 32, y - 30, 64, 62, SKIN, "#a8754a", 2.2, rx=15)
    for i in (1, 2, 3): f.line(x - 32 + 16 * i, y - 6, x - 32 + 16 * i, y + 26, "#a8754a", 1.8, cap="round")


def f01():
    f = Fig("rkb01_toha", 384, "両端が回らないように留められた梁を「両端固定梁」といいます。", "支点が、上下・左右の動きに加えて回転も止めています。")
    a, b = f.panels(["定規の両端を握って押すと", "力学のモデルにすると"], ["n", "t"])
    bm = Beam(6, FIX, [("w", 0, 6, 20, "荷重")]).solve(); X0, X1, y = a.x0 + 88, a.x1 - 88, 174
    up, dn = bend(bm, X0, X1, y, 26, 11); f.poly(up + dn[::-1], WOOD, "#8a6a3a", 2.2)
    fist(f, X0 - 18, y, 1); fist(f, X1 + 18, y, -1); f.load(a.cx, y + 20, 42, "押す")
    f.t(X0 - 18, 226, "回らない", 17, "teald", True); f.t(X1 + 18, 226, "回らない", 17, "teald", True); f.t(a.cx, 262, "手で握った端は、水平のまま", 16.5, "slate")
    X0, X1 = b.x0 + 60, b.x1 - 60; f.beam_load(bm, X0, X1, 160); f.t(X0 + 6, 220, "固定端", 18, "teald", True); f.t(X1 - 6, 220, "固定端", 18, "teald", True); f.dim(X0, X1, 266, "スパン L", ext=246); F.append(f)


def f02():
    f = Fig("rkb02_hippari", 494, "引っ張られる側は、端では上、中央では下に入れ替わります。", "たわみは大きく拡大した図です。M図は、引っ張られる側に描きます。")
    f.panels("両端固定梁の曲がり方"); bm = Beam(6, FIX, UDL).solve(); X0, X1 = 150, 790; y = 178; n = 200
    up, dn = bend(bm, X0, X1, y, 58, 26, n); f.poly(up + dn[::-1], "#e6edf4", "navy", 2); k = round(XI * n)
    for seg in (up[:k + 1], dn[k:n - k + 1], up[n - k:]): f.curve(seg, "red", 6)
    f.support("fix", X0, y, "l", 1.1); f.support("fix", X1, y, "r", 1.1); f.udl(X0 + 10, X1 - 10, 124, 22, "荷重", size=17)
    f.t(X0 + 72, 142, "上側が伸びる", 17, "red", True); f.t(X1 - 72, 142, "上側が伸びる", 17, "red", True); f.t(470, 272, "下側が伸びる", 17, "red", True)
    f.beam_diag(bm, X0, X1, 362, 44, "M", labels=None)
    for u in (XI, 1 - XI): f.line(X0 + (X1 - X0) * u, 214, X0 + (X1 - X0) * u, 362, "slate", 1.3, "5 5")
    f.t(X0 + 4, 302, "上側引張", 16, "red", a="l"); f.t(X1 - 4, 302, "上側引張", 16, "red", a="r"); f.t(470, 396, "下側引張", 16, "red"); F.append(f)


def f03():
    f = Fig("rkb03_hikaku", 482, "M図の形は同じです。両端固定にすると、全体が 60 だけ持ち上がります。", "端 60 と中央 30 を足すと、単純梁の中央の値 90 に戻ります。")
    ps = f.panels(["単純梁", "両端固定梁", "重ねて比べる"], ["n", "t", "n"]); s, k = Beam(6, PIN, UDL).solve(), Beam(6, FIX, UDL).solve(); y, sc = 262, 0.95
    for p, b in zip(ps[:2], (s, k)):
        X0, X1 = p.x0 + 40, p.x1 - 40; f.beam_load(b, X0, X1, 134, w_h=28, sup_s=0.85); f.beam_diag(b, X0, X1, y, 1, "M", labels=None, name=False, scale=sc)
    p = ps[0]; f.t(p.cx, y + 90 * sc + 20, "中央 90 kN・m", 18, "red", True); f.t(p.x0 + 40, y - 20, "0", 17, "red", True); f.t(p.x1 - 40, y - 20, "0", 17, "red", True)
    p = ps[1]; f.t(p.cx, y + 30 * sc + 20, "中央 30 kN・m", 18, "red", True); f.t(p.x0 + 86, y - 46, "端 60", 18, "red", True); f.t(p.x1 - 86, y - 46, "端 60", 18, "red", True)
    p = ps[2]; X0, X1 = p.x0 + 40, p.x1 - 40; X = lambda v: X0 + (X1 - X0) * v / 6
    f.line(X0, y, X1, y, "navy", 2.6); f.curve([(X(i / 10), y + s.at("M", i / 10) * sc) for i in range(61)], "slate", 2.4, "7 5"); f.curve([(X(i / 10), y + k.at("M", i / 10) * sc) for i in range(61)], "red", 2.8)
    for v in (0, 1, 3, 5, 6): f.arrow(X(v), y + s.at("M", v) * sc - 2, X(v), y + k.at("M", v) * sc + 3, "teal", 3, 10)
    f.t(X(3) + 12, y + 56, "60", 17, "teald", True, "l"); f.t(X(3), y - 58, "どこでも 60 上がる", 17, "teald", True); f.t(p.cx, y + 90 * sc + 20, "点線：単純梁", 16, "slate"); F.append(f)


def f04():
    f = Fig("rkb04_sendan", 442, "左右対称なら、端を固定してもせん断力は単純梁と同じです。", "両端固定梁の端には、このほかに回転を止めるモーメント 60 kN・m が生じます。")
    for p, s in zip(f.panels(["単純梁", "両端固定梁"], ["n", "t"]), (PIN, FIX)):
        b = Beam(6, s, UDL).solve(); X0, X1 = p.x0 + 84, p.x1 - 84; f.beam_load(b, X0, X1, 130, react="num", w_h=28, react_L=26, sup_s=0.9); f.beam_diag(b, X0, X1, 296, 40, "Q", labels=[(0, "60 kN", 28, -14), (6, "−60 kN", -28, 14)], name=False); f.t(X0 - 14, 296, "Q図", 17, "blue", True, "r")
        if s is FIX: end_m(f, X0, X1, 130, "60 kN・m")
    F.append(f)


U2 = 5 * 20 * 6**4 / 384                                         # 単純梁の中央たわみ（EI=1）
BS = [Beam(6, PIN, [("w", 0, 6, 20, "w")]).solve(), Beam(6, PIN, [("M", 0, 60), ("M", 6, -60)]).solve(), Beam(6, FIX, [("w", 0, 6, 20, "w")]).solve()]


def f05():
    f = Fig("rkb05_naze", 446, "荷重で回った分を、端のモーメントでちょうど戻すのが固定端です。", "回った角度と戻した角度を等しいとおくと、M ＝ wL^2/12 が出てきます。")
    ps = f.panels(["① 端を自由にする", "② 端を逆向きに曲げる", "③ 回転がちょうど 0"], ["n", "n", "t"], gap=40, divider=False); y = 168
    for i, (p, b) in enumerate(zip(ps, BS)):
        X0, X1 = p.x0 + 46, p.x1 - 46; X = lambda v: X0 + (X1 - X0) * v / 6; h = max(abs(v) for v in b.v) / U2 * 60; k = 60 / U2
        if i == 1:
            f.beam(X0, X1, y, 5, "#b7c3cf"); f.support("pin", X0, y + 3, s=0.85); f.support("roller", X1, y + 3, s=0.85); f.moment(X0, y, 30, cw=False, c="red", span=150, start=-75); f.moment(X1, y, 30, cw=True, c="red", span=150, start=-105); f.t(X0 - 28, y - 38, "M", 19, "red", True); f.t(X1 + 28, y - 38, "M", 19, "red", True)
        else:
            f.udl(X0 + (9 if i else 0), X1 - (9 if i else 0), y - 2, 26, "w"); f.beam(X0, X1, y, 5, "#b7c3cf")
            for x, kd in b.supports: f.support(kd, X(x), y + (0 if kd == "fix" else 3), side="l" if x == 0 else "r", s=0.85)
        f.beam_defl(b, X0, X1, y, h)
        if i < 2:
            for s_, x in ((1, 0), (-1, 6)):
                th = b.th[0] if x == 0 else b.th[-1]; l = 58; dx = l * 6 / (X1 - X0); c = "red" if i else "blue"; f.line(X(x), y, X(x) + s_ * l, y - s_ * th * dx * k, c, 2.4); an = math.atan(s_ * th * dx * k / l); f.curve([(X(x) + s_ * 34 * math.cos(an * q / 12), y - 34 * math.sin(an * q / 12)) for q in range(13)], c, 2); f.t(X(x) + s_ * 54, y + (17 if i == 0 else -17), "θ_1" if i == 0 else "θ_2", 17, c, True)
    p = ps[0]; f.eq(p.cx, 292, "\\theta_1 = \\frac{wL^3}{24EI}", 22, "blue"); f.t(p.cx, 344, "荷重で端が回る", 17, "slate")
    p = ps[1]; f.t(p.cx, 98, "上にそる", 17, "orange", True); f.eq(p.cx, 292, "\\theta_2 = \\frac{ML}{2EI}", 22, "red"); f.t(p.cx, 344, "端が逆に回る", 17, "slate")
    p = ps[2]; f.t(p.cx, 220, "端は水平のまま", 17, "teald", True); f.eq(p.cx, 292, "M = \\frac{wL^2}{12}", 24, "teal"); f.t(p.cx, 344, "θ_1 ＝ θ_2 から求まる", 17, "slate")
    f.t((ps[0].x1 + ps[1].x0) / 2, y, "＋", 28, "navy", True); f.t((ps[1].x1 + ps[2].x0) / 2, y, "＝", 28, "navy", True); F.append(f)


def f06():
    f = Fig("rkb06_menseki", 452, "放物線の面積を長方形にならすと、高さは 3分の2 の wL^2/12 です。", "左右対称の梁では、端の回転角は「M図の面積の半分 ÷ EI」になります。")
    ps = f.panels(["① 荷重による M図", "② 端のモーメントによる M図", "③ 面積を等しくする"], ["n", "n", "t"], size=20); sc, y = 1.12, 118
    s, m = BS[0], BS[1]
    for i, p in enumerate(ps):
        X0, X1 = p.x0 + 34, p.x1 - (34 if i < 2 else 34); X = lambda v: X0 + (X1 - X0) * v / 6; par = [(X(j / 10), y + s.at("M", j / 10) * sc) for j in range(61)]
        if i == 0:
            f.poly(par[:31] + [(X(3), y)], "#eeb5a7"); f.poly([(X(3), y)] + par[30:], F_M); f.curve(par, "red", 2.6); f.line(X(3), y, X(3), y + 90 * sc, "red", 1.6, "5 4"); f.line(X0, y, X1, y, "navy", 2.6)
            f.eq(X(4.05), y + 34, "\\frac{wL^2}{8}", 20, "red"); f.t(X(1.95), y + 30, "半分", 17, "red", True)
            f.t(p.cx, 248, "面積の半分", 16.5, "slate"); f.eq(p.cx, 288, "\\frac{2}{3} \\times \\frac{wL^2}{8} \\times \\frac{L}{2} = \\frac{wL^3}{24}", 20, "red")
        elif i == 1:
            y2 = y + 90; f.rect(X0, y2 - 60 * sc, (X1 - X0) / 2, 60 * sc, "#eeb5a7"); f.rect(X(3), y2 - 60 * sc, (X1 - X0) / 2, 60 * sc, F_M); f.poly([(X0, y2), (X0, y2 - 60 * sc), (X1, y2 - 60 * sc), (X1, y2)], "none", "red", 2.6, closed=False); f.line(X(3), y2 - 60 * sc, X(3), y2, "red", 1.6, "5 4"); f.line(X0, y2, X1, y2, "navy", 2.6)
            f.t(X(1.5), y2 - 33, "半分", 17, "red", True); f.t(X(4.5), y2 - 33, "高さ M", 17, "red", True); f.t(p.cx, 248, "面積の半分", 16.5, "slate"); f.eq(p.cx, 288, "M \\times \\frac{L}{2} = \\frac{ML}{2}", 20, "red")
        else:
            f.poly(par, F_M); f.rect(X0, y, X1 - X0, 60 * sc, "none", "teal", 2.8, dash="8 5"); f.curve(par, "red", 2.6); f.line(X0, y, X1, y, "navy", 2.6)
            f.eq(X(3), y + 31, "M = \\frac{wL^2}{12}", 20, "teal"); f.t(p.cx, 248, "はみ出た分で、すき間が埋まる", 16.5, "slate", maxw=p.w - 4); f.eq(p.cx, 288, "\\frac{wL^3}{24} = \\frac{ML}{2}", 20, "teal")
    f.t(ps[0].cx, 340, "÷ EI で、回った角度 θ_1", 16, "slate"); f.t(ps[1].cx, 340, "÷ EI で、戻した角度 θ_2", 16, "slate"); f.t(ps[2].cx, 340, "θ_1 ＝ θ_2 のとき", 16, "slate"); F.append(f)


def f07():
    f = Fig("rkb07_shuchu", 466, "中央に集中荷重が載ると、端と中央はどちらも PL/8 になります。", "単純梁の 60 が、端 30 と中央 30 に半分ずつ分かれます。")
    for p, s, t in zip(f.panels(["単純梁", "両端固定梁"], ["n", "t"]), (PIN, FIX), "nt"):
        b = Beam(6, s, [("P", 3, 40, "40 kN")]).solve(); X0, X1 = p.x0 + 56, p.x1 - 56; y = 238; f.beam_load(b, X0, X1, 140, P_len=40, sup_s=0.9); f.beam_diag(b, X0, X1, y, 1, "M", labels=None, name=False, scale=0.95)
        if t == "n": f.t(p.cx, y + 74, "60 kN・m", 18, "red", True); f.eq(p.cx, 352, "\\frac{PL}{4} = \\frac{40 \\times 6}{4} = 60", 20, "red")
        else: f.t(p.cx, y + 46, "30 kN・m", 18, "red", True); f.t(X0 + 64, y - 30, "30 kN・m", 18, "red", True); f.t(X1 - 64, y - 30, "30 kN・m", 18, "red", True); f.eq(p.cx, 352, "\\frac{PL}{8} = \\frac{40 \\times 6}{8} = 30", 20, "teal")
    F.append(f)


def f08():
    f = Fig("rkb08_tawami", 490, "両端固定のたわみは、等分布荷重で5分の1、中央集中で4分の1です。", "左右それぞれの区画の中では、上下の梁を同じ倍率で拡大しています。")
    for p, ld, es, rt in zip(f.panels(["等分布荷重", "中央に集中荷重"]), ([("w", 0, 6, 20, "w")], [("P", 3, 40, "P")]), (("\\frac{5wL^4}{384EI}", "\\frac{wL^4}{384EI}"), ("\\frac{PL^3}{48EI}", "\\frac{PL^3}{192EI}")), ("5分の1", "4分の1")):
        s, k = Beam(6, PIN, ld).solve(), Beam(6, FIX, ld).solve(); X0, X1 = p.x0 + 44, p.x0 + 304; m = -min(s.v)
        for b, y, e, nm in ((s, 138, es[0], "単純梁"), (k, 298, es[1], "両端固定梁")):
            f.beam_load(b, X0, X1, y, P_len=32, w_h=26, sup_s=0.85); f.beam_defl(b, X0, X1, y + 4, -min(b.v) / m * 62); f.t(p.x0 + 384, y - 34, nm, 17, "navy", True); f.eq(p.x0 + 384, y + 12, e, 22, "navy" if b is s else "teal")
        f.t(p.x0 + 384, 362, rt, 20, "teald", True)
    F.append(f)


def f08b():
    f = Fig("rkb08b_kirikuchi", 418, "切り口まわりのモーメントのつり合いから、中央の M は 30 kN・m です。", "左右対称なので中央のせん断力は 0 で、切り口に残るのは M だけです。"); f.panels("中央で切り、左半分にはたらく力をすべて描く")
    X0, X1, y = 150, 560, 196; c = (X0 + X1) / 2; f.udl(X0, X1, y - 3, 26, None); f.beam(X0, X1, y, 7); f.load(c, y - 33, 34, "荷重の合計 60 kN", gap=2)
    f.moment(X0 - 42, y, 22, cw=False, c="teal"); f.t(X0 - 46, y - 44, "60 kN・m", 17, "teald", True); f.react(X0, y + 2, "60 kN", 34)
    f.line(X1, y - 52, X1, y + 40, "red", 2.2, "7 5"); f.t(X1, y + 54, "切り口（中央）", 16, "red"); f.moment(X1 + 42, y, 22, cw=False, c="red"); f.t(X1 + 42, y - 44, "M", 20, "red", True)
    f.dim(c, X1, 290, "1.5 m", ext=272); f.dim(X0, X1, 322, "3 m", ext=304)
    x = 652; f.t(x, 128, "切り口まわりのモーメント（kN・m）", 16, "navy", True, "l", maxw=280)
    for i, (s, co) in enumerate((("反力　＋60 × 3 ＝ ＋180", "teald"), ("荷重　−60 × 1.5 ＝ −90", "orange"), ("端のモーメント　−60", "teald"))): f.t(x, 164 + 32 * i, s, 17, co, True, "l")
    f.line(x, 252, x + 236, 252, "slate", 1.4); f.t(x, 276, "合計　M ＝ 30（下側引張）", 17.5, "red", True, "l"); F.append(f)


def f09():
    f = Fig("rkb09_henkyoku", 500, "端から約 0.211L の位置で、曲げモーメントは 0 になります。", "この点を変曲点といい、梁の曲がる向きがここで入れ替わります。"); b = Beam(6, FIX, UDL).solve(); X0, X1 = 170, 770; X = lambda v: X0 + (X1 - X0) * v; a_, c_ = X(XI), X(1 - XI)
    f.beam_load(b, X0, X1, 74, w_h=26); f.t(X0 - 20, 170, "たわみ", 18, "orange", True, "r"); f.t(X0 - 20, 278, "M図", 18, "red", True, "r")
    f.line(X0, 156, X1, 156, "slate", 1.4); f.beam_defl(b, X0, X1, 156, 40); f.beam_diag(b, X0, X1, 284, 48, "M", labels=None, name=False)
    for x in (a_, c_): f.line(x, 84, x, 372, "slate", 1.3, "5 5"); f.circle(x, 284, 5.5, "red", "white", 2); f.circle(x, 156 - b.at("v", (x - X0) / (X1 - X0) * 6) / -min(b.v) * 40, 5, "orange", "white", 2)
    f.t(X0 + 4, 220, "60 kN・m", 17, "red", True, "l"); f.t(X1 - 4, 220, "60 kN・m", 17, "red", True, "r"); f.t(470, 328, "30 kN・m", 17, "red", True); f.t(470, 224, "M ＝ 0 の点は2か所", 17, "navy", True); f.line(384, 234, a_ + 7, 280, "slate", 1.4); f.line(556, 234, c_ - 7, 280, "slate", 1.4)
    f.dim(X0, a_, 368, "約1.27 m", ext=300); f.dim(a_, c_, 368, "約3.46 m"); f.dim(c_, X1, 368, "約1.27 m", ext=300); F.append(f)


def f10():
    f = Fig("rkb10_jitsumu", 452, "鉄骨の継手も RC の鉄筋も、M図の形に合わせて考えます。", "鉛直荷重のM図です。地震のときはM図の形が変わるので、別に確かめます。"); a, b = f.panels(["鉄骨：継手を M が小さい位置へ", "RC：主筋を M が大きい側へ"], ["n", "n"]); k = Beam(6, FIX, UDL).solve()
    for i, p in enumerate((a, b)):
        X0, X1 = p.x0 + 66, p.x1 - 66; X = lambda v: X0 + (X1 - X0) * v; y0, y1 = 122, 172
        if i == 0:
            for x in (X0 - 28, X1): f.rect(x, 90, 28, 124, STEEL, "navy", 2)
            f.rect(X0, y0, X1 - X0, y1 - y0, "#f3f6f9", "navy", 2); f.rect(X0, y0, X1 - X0, 7, "navy"); f.rect(X0, y1 - 7, X1 - X0, 7, "navy")
            for u in (XI, 1 - XI):
                f.rect(X(u) - 17, y0 + 12, 34, y1 - y0 - 24, "#fbd9bd", "orange", 2); f.line(X(u), y0, X(u), y1, "white", 2.4); f.line(X(u) - 24, y0 - 3, X(u) + 24, y0 - 3, "orange", 5); f.line(X(u) - 24, y1 + 3, X(u) + 24, y1 + 3, "orange", 5)
                for sx in (-9, 9):
                    for sy in (-6, 6): f.circle(X(u) + sx, 147 + sy, 2.2, "orange", None)
            f.t(p.cx, 88, "継手（ボルト接合）", 17, "orange", True); f.line(p.cx - 80, 92, X(XI) + 6, 114, "orange", 1.5); f.line(p.cx + 80, 92, X(1 - XI) - 6, 114, "orange", 1.5); f.t(p.cx, 147, "梁", 17, "navy", True)
        else:
            f.poly([(X0 - 34, 90), (X0, 90), (X0, y0), (X1, y0), (X1, 90), (X1 + 34, 90), (X1 + 34, 214), (X1, 214), (X1, y1 + 10), (X0, y1 + 10), (X0, 214), (X0 - 34, 214)], CONC, "slate", 2)
            f.line(X0 - 24, y0 + 9, X1 + 24, y0 + 9, "navy", 3); f.line(X0 - 24, y1 + 1, X1 + 24, y1 + 1, "navy", 3)
            f.line(X0 - 24, y0 + 17, X(0.31), y0 + 17, "red", 4.4); f.line(X(0.69), y0 + 17, X1 + 24, y0 + 17, "red", 4.4); f.line(X(0.18), y1 - 7, X(0.82), y1 - 7, "red", 4.4)
            f.t(p.cx, 88, "端は上端筋を多く", 16, "red", True); f.leader(p.cx - 72, 94, X(0.22), y0 + 17, "red"); f.leader(p.cx + 72, 94, X(0.78), y0 + 17, "red"); f.t(p.cx, 204, "中央は下端筋を多く", 16, "red", True)
        f.beam_diag(k, X0, X1, 292, 44, "M", labels=None, name=False); f.t(X0 - 12, 292, "M図", 16, "red", True, "r")
        for u in (XI, 1 - XI): f.line(X(u), 184 if i == 0 else 216, X(u), 292, "slate", 1.3, "5 5"); f.circle(X(u), 292, 4.5, "red", "white", 1.8)
        f.t(p.cx, 344, "継手の位置で M はほぼ 0" if i == 0 else "上端筋＝上側の主筋、下端筋＝下側の主筋", 16, "slate", maxw=p.w - 10)
    F.append(f)


def f11():
    f = Fig("rkb11_ittan", 478, "片方がローラーだと、固定端の曲げは wL^2/8 まで大きくなります。", "正の曲げが最大になるのは中央ではなく、ローラーから 3L/8 の位置です。"); b = Beam(6, FR, UDL).solve(); X0, X1 = 190, 690; r = f.beam_load(b, X0, X1, 82, react={0: "75 kN", 6: "45 kN"}, w_h=28, react_L=26); X = r["X"]
    f.moment(X0 - 46, 82, 22, cw=False, c="teal"); f.t(X0 - 50, 42, "90 kN・m", 17, "teald", True)
    f.beam_diag(b, X0, X1, 292, 1, "M", labels=None, scale=0.8); f.t(X0 + 14, 212, "90 kN・m", 18, "red", True, "l"); f.t(X(3.75), 292 + 50.625 * .8 + 20, "約50.6 kN・m", 18, "red", True); f.line(X(3.75), 92, X(3.75), 292 + 50.6 * .8, "slate", 1.3, "5 5"); f.dim(X(3.75), X(6), 260, "3L/8 ＝ 2.25 m", ext=284)
    f.t(716, 86, "ローラー支点", 16, "slate", a="l"); f.t(716, 246, "固定端の曲げ", 16, "slate", a="l"); f.eq(716, 284, "\\frac{wL^2}{8} = 90", 20, "red", "l"); f.t(716, 326, "正の最大", 16, "slate", a="l"); f.eq(716, 364, "\\frac{9wL^2}{128} \\approx 50.6", 20, "red", "l"); F.append(f)


def portal(k=0.5, h=3.0):
    fr = Frame().node("A", 0, 0).node("C", 0, h).node("D", 6, h).node("B", 6, 0).member("AC", "A", "C", EI=k * h / 6).member("CD", "C", "D").member("DB", "D", "B", EI=k * h / 6).support("A", "fix").support("B", "fix").udl("CD", 20); return fr, fr.solve()


def f12():
    f = Fig("rkb12_koteido", 570, "隣のスパンの影響が小さければ、実際の梁は両者のあいだにあります。", "端の回転を止める力が弱いほど、曲げは端から中央へ移ります。合計は 90 のままです。")
    ps = f.panels(["端が自由に回る", "柱が回転をおさえる", "端がまったく回らない"], ["n", "o", "n"]); sc, y, px, yM = 0.6, 124, 34, 316; fr, r = portal(); mg = 40 / U2
    for i, p in enumerate(ps):
        X0, X1 = p.cx - 3 * px, p.cx + 3 * px; X = lambda v: X0 + (X1 - X0) * v / 6; d = 9 if i == 2 else 0; f.udl(X0 + d, X1 - d, y - 3, 22, "20 kN/m", size=16)
        if i == 1:
            v = f.frame(fr, X0, y + 3 * px, px); v.members(6).supports(s=0.75); v.defl(r, mg); M = lambda x: val(r, "CD", "M", x)
        else:
            b = Beam(6, PIN if i == 0 else FIX, UDL).solve(); f.beam(X0, X1, y, 6); f.beam_defl(b, X0, X1, y, -min(b.v) * mg); M = lambda x, b=b: b.at("M", x)
            for x, kd in b.supports: f.support(kd, X(x), y + (0 if kd == "fix" else 3), side="l" if x == 0 else "r", s=0.85)
        pts = [(X(q / 10), yM + M(q / 10) * sc) for q in range(61)]; f.poly([(X0, yM)] + pts + [(X1, yM)], F_M); f.poly([(X0, yM)] + pts + [(X1, yM)], "none", "red", 2.6, closed=False); f.line(X0, yM, X1, yM, "navy", 2.6)
        if i == 0: f.t(p.x0 + 8, yM - 26, "梁の M図", 16, "red", True, "l")
        f.t(p.cx, 396, f"端 {abs(M(0)):.0f}　中央 {M(3):.0f}", 20, "red", True); f.t(p.cx, 432, ["単純梁", "実際の梁の一例", "両端固定梁"][i], 18, "navy", True); f.t(p.cx, 460, ["柱がとてもやわらかい極端", "柱のかたさが梁の半分のとき", "柱がとてもかたい極端"][i], 15.5, "slate", maxw=p.w - 6)
    F.append(f)


def f13():
    f = Fig("rkb13_anzen", 460, "端は両端固定、中央は単純梁の値で、それぞれ厳しいほうを確かめます。", "隣のスパンの影響がなく、左右の端が同じ条件の場合です。連続梁などでは、端が 60 を超えることがあります。"); a, b = f.panels(["「完全に固定」と決めつける", "両方の条件で確かめる"], ["r", "t"]); s, k = Beam(6, PIN, UDL).solve(), Beam(6, FIX, UDL).solve(); _, r = portal(); sc, y = 1.0, 186
    X0, X1 = a.x0 + 60, a.x1 - 60; X = lambda v: X0 + (X1 - X0) * v / 6; act = [(X(j / 10), y + val(r, "CD", "M", j / 10) * sc) for j in range(61)]; asm = [(X(j / 10), y + k.at("M", j / 10) * sc) for j in range(61)]
    f.poly([(X0, y)] + act + [(X1, y)], F_M); f.curve(act, "red", 2.8); f.curve(asm, "slate", 2.4, "7 5"); f.line(X0, y, X1, y, "navy", 2.8)
    f.t(a.cx, 201, "想定 30", 15.5, "slate", True); f.t(a.cx, 266, "実際 60 kN・m", 18, "red", True); f.t(X(1.75), 118, "点線：想定（端は固定）", 16, "slate", a="l"); f.t(a.cx, 304, "端が回ると、この例では中央が2倍", 17.5, "red", True, maxw=a.w - 8); f.t(a.cx, 334, "中央の強さが足りなくなるおそれ", 16, "slate")
    X0, X1 = b.x0 + 60, b.x1 - 60; X = lambda v: X0 + (X1 - X0) * v / 6; n = int(XI * 60)
    f.beam_diag(s, X0, X1, y - 20, 1, "M", labels=None, name=False, scale=sc)
    for j0, j1 in ((0, 0.0), (1, 1.0)):
        pts = [(X(6 * abs(j0 - t * XI / 20)), y - 20 + k.at("M", 6 * abs(j0 - t * XI / 20)) * sc) for t in range(21)]; e = X0 if j0 == 0 else X1; f.poly([(e, y - 20)] + pts, F_T); f.curve([(e, y - 20)] + pts, "teal", 2.8)
    f.line(X0, y - 20, X1, y - 20, "navy", 2.8); f.t(X0 + 26, 122, "端 60", 18, "teald", True, "l"); f.t(X1 - 26, 122, "端 60", 18, "teald", True, "r"); f.t(b.cx, 122, "両端固定の値", 16, "teald"); f.t(b.cx, 200, "中央 90", 18, "red", True); f.t(b.cx, 224, "単純梁の値", 16, "red")
    f.t(b.cx, 304, "端は 60、中央は 90 で見ておく", 17.5, "teald", True); f.t(b.cx, 334, "隣のスパンの影響がなく、左右同じ条件のとき", 16, "slate"); F.append(f)


def f14():
    f = Fig("rkb14_machigai", 470, "端と中央の値、M図の向き、支点の動きの3つを見直します。", "数値の単位は kN・m。右下は、右の支点が少し沈んで端が 90 と 30 になった例です。"); ps = f.panels(["両端固定の端と中央の値", "M図を描く側", "支点が沈むと"]); k = Beam(6, FIX, UDL).solve(); sc = 0.62
    for p in ps: f.cross(p.x0 + 18, 84, 7); f.check(p.x0 + 18, 236, 9); f.line(p.x0 + 6, 214, p.x1 - 6, 214, "line", 1.3)
    p = ps[0]; X0, X1 = p.x0 + 52, p.x1 - 40; X = lambda v: X0 + (X1 - X0) * v / 6
    f.poly([(X0, 128)] + [(X(j / 10), 128 + (k.at("M", j / 10) + 30) * sc) for j in range(61)] + [(X1, 128)], F_M, "red", 2.4); f.line(X0, 128, X1, 128, "navy", 2.6); f.t(X0 + 24, 98, "30", 17, "red", True); f.t(X1 - 24, 98, "30", 17, "red", True); f.t(p.cx, 144, "60", 17, "red", True); f.t(p.cx, 192, "両端固定なのに端を 1/24 とする", 16, "slate")
    f.beam_diag(k, X0, X1, 290, 1, "M", labels=None, name=False, scale=sc); f.t(X0 + 42, 262, "60", 17, "red", True); f.t(X1 - 42, 262, "60", 17, "red", True); f.t(p.cx, 324, "30", 17, "red", True); f.t(p.cx, 362, "端 1/12、中央 1/24", 16.5, "teald", True)
    p = ps[1]; X0, X1 = p.x0 + 52, p.x1 - 40; X = lambda v: X0 + (X1 - X0) * v / 6
    f.poly([(X0, 118)] + [(X(j / 10), 118 + abs(k.at("M", j / 10)) * sc) for j in range(61)] + [(X1, 118)], F_M, "red", 2.4); f.beam(X0, X1, 118, 5); f.t(p.cx, 192, "全部を下側に描く", 16, "slate")
    f.beam_diag(k, X0, X1, 290, 1, "M", labels=None, name=False, scale=sc); f.beam(X0, X1, 290, 5); f.t(p.cx, 362, "端は上、中央は下に描く", 16.5, "teald", True)
    p = ps[2]; X0, X1 = p.x0 + 52, p.x1 - 40; X = lambda v: X0 + (X1 - X0) * v / 6
    f.beam_diag(k, X0, X1, 134, 1, "M", labels=None, name=False, scale=sc); f.t(X0 + 42, 104, "60", 17, "red", True); f.t(X1 - 42, 104, "60", 17, "red", True); f.t(p.cx, 192, "沈んでも同じ値だと思う", 16, "slate")
    # 右の支点だけ沈下：6EIδ/L^2 ＝ 30 kN・m となる量。左端 -(60+30)、右端 -(60-30) を直線で足す
    f.poly([(X0, 302)] + [(X(j / 10), 302 + (k.at("M", j / 10) - 30 + 10 * j / 10) * sc) for j in range(61)] + [(X1, 302)], F_M, "red", 2.4); f.line(X0, 302, X1, 302, "navy", 2.6); f.t(X0 + 34, 252, "90", 17, "red", True); f.t(X1 - 10, 270, "30", 17, "red", True); f.arrow(X1 + 16, 300, X1 + 16, 330, "orange", 3.4, 10); f.t(X(3), 337, "中央 30", 17, "red", True); f.t(X1 - 4, 340, "沈む", 16, "orange", True); f.t(p.cx, 362, "端の値が左右で変わる", 16.5, "teald", True); F.append(f)


def f15():
    f = Fig("rkb15_mondai", 282); f.panels("練習問題：端と中央の曲げモーメント、端のせん断力を求めよう", ["o"], bottom=282)
    b = Beam(10, [(0, "fix"), (10, "fix")], [("w", 0, 10, 12, "w = 12 kN/m")]).solve(); X0, X1 = 200, 740; f.beam_load(b, X0, X1, 158, w_h=36); f.t(X0 - 28, 158, "A", 19, "navy", True); f.t(X1 + 28, 158, "B", 19, "navy", True); f.dim(X0, X1, 238, "L ＝ 10 m", ext=202); F.append(f)


def f16():
    f = Fig("rkb16_kaitou", 546, "端は 100 kN・m、中央は 50 kN・m、端のせん断力は 60 kN です。", "確かめ：100 ＋ 50 ＝ 150 で、単純梁の 12 × 10^2 ÷ 8 ＝ 150 と一致します。"); b = Beam(10, [(0, "fix"), (10, "fix")], [("w", 0, 10, 12, "12 kN/m")]).solve(); X0, X1 = 180, 700; X = lambda v: X0 + (X1 - X0) * v / 10
    f.beam_load(b, X0, X1, 76, react="num", w_h=28, react_L=26); f.beam_diag(b, X0, X1, 230, 38, "Q", labels=[(0, "60 kN", 34, -14), (10, "−60 kN", -30, 14)]); f.beam_diag(b, X0, X1, 384, 62, "M", labels=None); f.t(X0 + 14, 314, "100 kN・m", 17, "red", True, "l"); f.t(X1 - 14, 314, "100 kN・m", 17, "red", True, "r"); f.t(X(5), 432, "50 kN・m", 17, "red", True)
    end_m(f, X0, X1, 76, "100 kN・m"); f.t(X1 + 84, 80, "合計 120 kN", 16, "slate", a="l"); f.t(X1 + 34, 230, "120 ÷ 2 ＝ 60", 16, "blue", a="l"); f.t(X1 + 34, 354, "12 × 10^2 ÷ 12 ＝ 100", 16, "red", a="l"); f.t(X1 + 34, 412, "12 × 10^2 ÷ 24 ＝ 50", 16, "red", a="l"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f08b, f09, f10, f11, f12, f13, f14, f15, f16): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
