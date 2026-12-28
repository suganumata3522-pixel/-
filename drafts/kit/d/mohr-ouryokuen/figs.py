# -*- coding: utf-8 -*-
"""モールの応力円 — 図版。四角の矢印も円も、応力テンソルの座標変換の結果から描く
約束: x右向き・y上向き。角度は反時計回りが＋。σは引張＋。τは「四角を時計回りに回そうとする面」で＋（円の上側）。"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np
from kf import *
F = []


# ───────── 力学（check.py でも使う） ─────────
def tensor(sx, sy, tau):
    """tau=右の面のτ（時計回り＋）。右の面で時計回り＝下向きなので、通常の τxy（上向き＋）とは逆符号"""
    return np.array([[sx, -tau], [-tau, sy]], float)


def traction(S, deg):
    """外向き法線が x 軸から反時計回りに deg の面の (σ, τ(時計回り＋), 法線n, 面に働くせん断力の向き×大きさ)"""
    a = math.radians(deg); n = np.array([math.cos(a), math.sin(a)]); p = S @ n; s = float(p @ n); q = p - s * n
    clock = np.array([n[1], -n[0]])            # 法線から時計回りに90度＝四角を時計回りに回す向き
    return s, float(q @ clock), n, q


def circle_of(S):
    c = (S[0, 0] + S[1, 1]) / 2; r = math.hypot((S[0, 0] - S[1, 1]) / 2, S[0, 1]); return c, r


# ───────── 部品 ─────────
def elem(f, cx, cy, h, S, deg=0, k=0.7, kt=None, faces=(0, 1, 2, 3), sig=True, tau=True, ls=None, lt=None, fill=CONC, size=17, w=4.2, mn=0):
    """応力を受ける四角。h=半分の大きさ(px)、k=px/(N/mm²)。ls={面: 文字 or (文字,dx,dy)}（面 0右 1上 2左 3下）"""
    kt = kt or k; P = lambda v: (cx + v[0], cy - v[1]); rot = math.radians(deg)
    R = np.array([[math.cos(rot), -math.sin(rot)], [math.sin(rot), math.cos(rot)]])
    f.poly([P(R @ np.array(v)) for v in ((h, h), (-h, h), (-h, -h), (h, -h))], fill, "slate", 2.4, join="miter")
    for i in faces:
        s, t, n, q = traction(S, deg + 90 * i); m = n * h; off = 6
        if tau and abs(t) > 1e-6:
            d = q / np.linalg.norm(q); L = max(abs(t) * kt, mn); c = m + n * 9; a, b = P(c - d * L / 2), P(c + d * L / 2); f.arrow(*a, *b, "blue", w, 12); off = 18
            if lt and i in lt:
                z = lt[i]; z = z if isinstance(z, tuple) else (z, 0, 0); x, y = P(c + d * (L / 2 + 13) + n * 6); f.t(x + z[1], y + z[2], z[0], size, "blue", True)
        if sig and abs(s) > 1e-6:
            L = max(abs(s) * k, mn); a, b = P(m + n * off), P(m + n * (off + L)); col = "teal" if s > 0 else "purple"
            f.arrow(*(a + b if s > 0 else b + a), col, w, 12)
            if ls and i in ls:
                z = ls[i]; z = z if isinstance(z, tuple) else (z, 0, 0); ww = tw(z[0], size, True) / 2; e = off + L + 7 + abs(n[0]) * ww + abs(n[1]) * size * 0.55; x, y = P(m + n * e)
                f.t(x + z[1], y + z[2], z[0], size, "teald" if s > 0 else "purple", True)


class Ax:
    """σ-τ 座標。(ox,oy)=原点の px、s=px/(N/mm²)"""
    def __init__(self, f, ox, oy, s, lo, hi, tmax, tau_x=0, names=("σ", "τ"), tlo=None):
        self.f, self.ox, self.oy, self.s = f, ox, oy, s; tlo = tmax if tlo is None else tlo
        f.arrow(self.X(lo), oy, self.X(hi), oy, "slate", 1.9, 10); f.arrow(ox, self.Y(-tlo), ox, self.Y(tmax), "slate", 1.9, 10)
        f.t(self.X(hi) + 13, oy, names[0], 19, "slate", True); f.t(ox - 15, self.Y(tmax) + 6, names[1], 19, "slate", True)
    def X(self, v): return self.ox + v * self.s
    def Y(self, v): return self.oy - v * self.s
    def P(self, a, b): return self.X(a), self.Y(b)
    def at(self, S, deg): s, t, _, _ = traction(S, deg); return self.P(s, t)
    def circ(self, S, c="navy", w=3, fill="none", dash=None):
        self.f.poly([self.at(S, i * 1.0) for i in range(180)], fill, c, w, dash=dash)
    def dot(self, a, b, c="orange", r=6): self.f.circle(self.X(a), self.Y(b), r, c, "white", 1.4)
    def arc(self, S, d0, d1, r, c="red", w=2.6, arrow=True):
        """中心のまわりの弧。面を d0→d1 度回したときの円の上の動き（計算値）"""
        cc = circle_of(S)[0]; pts = []
        for i in range(41):
            s, t, _, _ = traction(S, d0 + (d1 - d0) * i / 40); a = math.atan2(t, s - cc); pts.append((self.X(cc) + r * math.cos(a), self.oy - r * math.sin(a)))
        if arrow: self.f.curve(pts[:-4], c, w); self.f.arrow(*pts[-6], *pts[-1], c, w, 10)
        else: self.f.curve(pts, c, w)
        return pts[20]


def ang(f, cx, cy, r, d0, d1, c="red", w=2.6, arrow=True):
    """実際の向きの弧（度・反時計回り＋）"""
    pts = [(cx + r * math.cos(math.radians(d0 + (d1 - d0) * i / 40)), cy - r * math.sin(math.radians(d0 + (d1 - d0) * i / 40))) for i in range(41)]
    if arrow: f.curve(pts[:-5], c, w); f.arrow(*pts[-7], *pts[-1], c, w, 10)
    else: f.curve(pts, c, w)


BAR, EX1, PRAC, SHEAR, ISO = tensor(100, 0, 0), tensor(80, 20, 40), tensor(60, 0, 40), tensor(0, 0, 50), tensor(-50, -50, 0)
TH1 = -0.5 * math.degrees(math.atan2(40, 30))      # 例題1：主応力の面の向き（−＝時計回り）約 -26.57
THS = TH1 + 45                                     # 最大せん断応力度（円の上端）の面 約 +18.43


def g01():
    f = Fig("moe01_toha", 392, "同じ棒でも、切る向きで応力度の大きさと種類が変わります。", "σは面に垂直な応力度、τは面に沿う応力度です。")
    a, b = f.panels(["まっすぐに切る", "45度に切る"], ["n", "t"])
    for p, deg in ((a, 0), (b, 45)):
        y, hh, xm = 176, 46, p.cx - 6; tn = math.tan(math.radians(deg)); xl = p.x0 + 92; xr = p.x1 - 26
        f.poly([(xl, y - hh), (xm - hh * tn, y - hh), (xm + hh * tn, y + hh), (xl, y + hh)], STEEL, "navy", 2.4, join="miter")
        f.poly([(xr, y - hh), (xm - hh * tn, y - hh), (xm + hh * tn, y + hh), (xr, y + hh)], "none", "#a9b7c5", 1.8, dash="6 5")
        f.arrow(xl - 6, y, xl - 66, y, "orange", 5, 14); f.t(xl - 40, y - 24, "引張", 17, "orange", True)
        s, t, n, q = traction(BAR, deg); k = 1.0
        if deg == 0:
            for dy in (-27, 0, 27): f.arrow(xm + 5, y + dy, xm + 5 + s * k, y + dy, "teal", 4.2, 12)
            f.t(p.cx, 258, "σ ＝ 100　　τ ＝ 0", 20, "navy", True); f.t(p.cx, 288, "面を引き離す応力度だけ", 16, "slate")
        else:
            o = np.array([xm, y]); N = np.array([n[0], -n[1]]); D = np.array([q[0], -q[1]]) / np.linalg.norm(q)
            c = o + N * 9; f.arrow(*(c - D * t * k * 0.5), *(c + D * t * k * 0.5), "blue", 4.2, 12); f.arrow(*(o + N * 18), *(o + N * (18 + s * k)), "teal", 4.2, 12)
            f.t(xm + 64, y - 26, "σ", 20, "teald", True); e = c + D * t * k * 0.5; f.t(e[0] + 16, e[1] - 6, "τ", 20, "blue", True)
            f.t(p.cx, 258, "σ ＝ 50　　τ ＝ 50", 20, "teald", True); f.t(p.cx, 288, "面をずらす応力度も現れる", 16, "slate")
    f.t(a.x1 - 6, 84, "単位 N/mm^2", 15, "slate", a="r"); F.append(f)


def g02():
    f = Fig("moe02_atsumeru", 480, "切る向きを少しずつ変えて (σ, τ) を打つと、点は円に並びます。", "角度は、まっすぐな切り口から反時計回りに測ったものです。")
    a, b = f.panels(["引張の棒を、いろいろな向きに切る", "切り口の (σ, τ) を点にする"], ["n", "t"])
    cols = {0: "orange", 30: "purple", 45: "teal", 60: "blue", 90: "red"}
    y, hh, x0, x1 = 226, 78, a.x0 + 62, a.x1 - 62; f.rect(x0, y - hh, x1 - x0, 2 * hh, STEEL, "navy", 2.4)
    f.arrow(x0 - 5, y, x0 - 52, y, "orange", 5, 14); f.arrow(x1 + 5, y, x1 + 52, y, "orange", 5, 14)
    for d, c in cols.items():
        r = math.radians(d + 90); L = 130 if d == 90 else hh / abs(math.sin(r)); dx, dy = L * math.cos(r), -L * math.sin(r); f.line(a.cx - dx, y - dy, a.cx + dx, y + dy, c, 2.8)
        if d == 0: f.t(a.cx + 4, y - hh - 16, "0度", 16, c, True)
        elif d == 90: f.t(a.cx + 108, y - 15, "90度", 16, c, True)
        elif d == 30: f.t(a.cx - dx, y + hh + 17, "30度", 16, c, True)
        else: f.t(a.cx + dx, y - hh - 16, f"{d}度", 16, c, True)
    f.circle(a.cx, y, 5, "navy", None); f.t(a.cx, 350, "切るのは、どれも同じ点", 17, "navy", True); f.t(a.cx, 376, "引張の応力度は 100 N/mm^2", 15.5, "slate")
    A = Ax(f, b.x0 + 86, 236, 2.75, -16, 124, 62, tlo=56)
    A.circ(BAR, "#8fa3b7", 2.2)
    for i in range(0, 180, 15):
        s, t, _, _ = traction(BAR, i)
        if i not in cols: A.dot(s, t, "#8fa3b7", 4)
    f.t(A.X(50), A.Y(-30), "90度を超えた面", 15.5, "slate", True)
    lab = {0: ("0度 (100, 0)", 6, 22, "l"), 30: ("30度 (75, 43)", 12, -8, "l"), 45: ("45度 (50, 50)", 0, -18, "m"), 60: ("60度 (25, 43)", -12, -10, "r"), 90: ("90度 (0, 0)", 10, 20, "l")}
    for d, c in cols.items():
        s, t, _, _ = traction(BAR, d); A.dot(s, t, c, 6.5); L = lab[d]; hx = A.X(s) + L[1]
        if d == 60: f.t(A.X(0) + 20, A.Y(62) + 6, "60度 (25, 43)", 15.5, c, True, "l"); f.line(A.X(s), A.Y(62) + 18, A.X(s), A.Y(t) - 8, c, 1.2); continue
        if d == 45: f.t(A.X(50) + 24, A.Y(t) - 17, L[0], 15.5, c, True, "l"); f.line(A.X(50) + 22, A.Y(t) - 13, A.X(50) + 5, A.Y(t) - 5, c, 1.2); continue
        if d == 0: f.t(b.x1 - 4, A.Y(t) + 22, L[0], 15.5, c, True, "r"); continue
        f.t(hx, A.Y(t) + L[2], L[0], 15.5, c, True, L[3])
    F.append(f)


def g03():
    f = Fig("moe03_naze", 442, "面が広くなる分と、力が分かれる分で、cosθ が2回かかります。", "2倍の角 2θ を使って書き直すと、中心 σ_0/2、半径 σ_0/2 の円になります。")
    a, b, c = f.panels(["① 切り口は広くなる", "② 力は2つに分かれる", "③ 割り算する"], ["n", "n", "t"], [1, 1, 1.12]); th = 30; r = math.radians(th)
    y, hh = 164, 50; xm = a.cx + 10; tn = math.tan(r); f.poly([(a.x0 + 40, y - hh), (xm - hh * tn, y - hh), (xm + hh * tn, y + hh), (a.x0 + 40, y + hh)], STEEL, "navy", 2.4, join="miter")
    f.line(xm - hh * tn, y - hh, xm + hh * tn, y + hh, "red", 4.5); f.line(xm - hh * tn, y - hh - 0, xm - hh * tn, y + hh, "slate", 1.8, "6 5"); f.arrow(a.x0 + 36, y, a.x0 + 4, y, "orange", 4.6, 13)
    f.t(xm + 32, y - 8, "切り口", 16.5, "red", True, "l"); f.t(xm - hh * tn - 8, y + 6, "A", 18, "slate", True, "r")
    ang(f, xm - hh * tn, y - hh, 58, -90, -60, "slate", 1.8, False); f.t(xm - hh * tn + 19, y + 24, "θ", 17, "slate", True)
    f.t(a.cx, 252, "切り口の面積", 17, "navy", True); f.eq(a.cx, 300, r"\frac{A}{cosθ}", 21, "red")
    x, y2 = b.x0 + 60, 176; L = 158; n = (math.cos(r), -math.sin(r)); N = L * math.cos(r); T = L * math.sin(r); q = (math.sin(r), math.cos(r))
    f.arrow(x, y2, x + L, y2, "orange", 5, 14); f.arrow(x, y2, x + N * n[0], y2 + N * n[1], "teal", 4.6, 13); f.arrow(x, y2, x + T * q[0], y2 + T * q[1], "blue", 4.6, 13)
    f.line(x + N * n[0], y2 + N * n[1], x + L, y2, "slate", 1.4, "5 4"); f.line(x + T * q[0], y2 + T * q[1], x + L, y2, "slate", 1.4, "5 4")
    f.line(x - 46 * q[0], y2 - 46 * q[1], x - 2 * q[0], y2 - 2 * q[1], "red", 4); f.t(x + L + 12, y2, "P", 19, "orange", True, "l")
    f.t(x + N * n[0] - 34, y2 + N * n[1] - 8, "P cosθ", 17, "teald", True, "r"); f.t(x + T * q[0] - 8, y2 + T * q[1] + 14, "P sinθ", 17, "blue", True, "m"); ang(f, x, y2, 50, 0, th, "slate", 1.8, False); f.t(x + 63, y2 - 16, "θ", 17, "slate", True)
    f.t(b.cx, 290, "面に垂直な力と、沿う力", 17, "navy", True); f.t(b.cx, 318, "P ＝ σ_0 A", 17, "slate")
    f.eq(c.x0 + 12, 96, r"σ = \frac{P cosθ}{A/cosθ} = σ_0 cos^2θ", 19, "teald", "l"); f.eq(c.x0 + 34, 155, r"= \frac{σ_0}{2} + \frac{σ_0}{2}cos2θ", 20, "teald", "l")
    f.line(c.x0 + 8, 196, c.x1 - 12, 196, "line", 1.4)
    f.eq(c.x0 + 12, 240, r"τ = \frac{P sinθ}{A/cosθ} = σ_0 sinθcosθ", 19, "blue", "l"); f.eq(c.x0 + 34, 304, r"= \frac{σ_0}{2}sin2θ", 20, "blue", "l"); F.append(f)


def g04():
    f = Fig("moe04_yakusoku", 440, "この記事では、σは引張が＋、τは時計回りに回す面が＋です。", "となりの面は必ず逆回りです。右の面が上向きなら、＋と−は入れ替わります。")
    a, b, c = f.panels(["垂直応力度 σ", "右と左の面のτ", "上と下の面のτ"], ["n", "n", "n"])
    for y, S, s, col in ((136, tensor(50, 0, 0), "引張は ＋", "teald"), (246, tensor(-50, 0, 0), "圧縮は −", "purple")):
        elem(f, a.cx, y, 26, S, k=1.05, faces=(0, 2)); f.t(a.cx, y + 47, s, 18, col, True)
    for p, fc, cw, m, s in ((b, (0, 2), True, "時計回り → τ は ＋", "円の上側に打つ"), (c, (1, 3), False, "反時計回り → τ は −", "円の下側に打つ")):
        elem(f, p.cx, 178, 56, tensor(0, 0, 50), kt=2.0, faces=fc, w=5); f.moment(p.cx, 178, 25, cw, c="red", w=3.4)
        f.t(p.cx, 292, m, 18.5, "teald" if cw else "red", True); f.t(p.cx, 322, s, 16.5, "slate")
    F.append(f)


def g05():
    f = Fig("moe05_nibai", 478, "面を30度回すと、円の上では同じ向きに60度回ります。", "90度回した面はとなりの面、180度回した面は裏側の面。だから180度で円を1周します。")
    a, b = f.panels(["実際の面の向き", "円の上の点"], ["n", "t"]); cx, cy, r = a.cx - 40, 268, 124; cols = {0: "orange", 30: "red", 90: "blue"}
    f.circle(cx, cy, 5, "navy", None)
    for d, c in cols.items():
        q = math.radians(d); n = (math.cos(q), -math.sin(q)); t = (-n[1], n[0]); f.arrow(cx + 6 * n[0], cy + 6 * n[1], cx + (r - 5) * n[0], cy + (r - 5) * n[1], c, 2.6, 10); f.line(cx + r * n[0] - 28 * t[0], cy + r * n[1] - 28 * t[1], cx + r * n[0] + 28 * t[0], cy + r * n[1] + 28 * t[1], c, 7)
    f.t(cx + r + 16, cy + 6, "右の面", 18, "orange", True, "l"); q = math.radians(30); f.t(cx + r * math.cos(q) + 14, cy - r * math.sin(q) - 14, "30度の面", 18, "red", True, "l"); f.t(cx + 44, cy - r, "上の面（90度）", 18, "blue", True, "l")
    ang(f, cx, cy, 62, 0, 30, "red"); f.t(cx + 86, cy - 21, "30度", 16, "red", True); ang(f, cx, cy, 38, 0, 90, "blue"); f.t(cx - 14, cy - 44, "90度", 16, "blue", True, "r")
    f.t(a.cx, 352, "矢印は、面に垂直な方向を示す", 16, "slate")
    A = Ax(f, b.x0 + 70, 232, 2.7, -14, 124, 60, tlo=58); A.circ(EX1); cc, R = circle_of(EX1)
    for d, c in cols.items(): f.line(A.X(cc), A.oy, *A.at(EX1, d), c, 2.4)
    f.circle(A.X(cc), A.oy, 4.5, "navy", None)
    for d, c in cols.items(): s, t, _, _ = traction(EX1, d); A.dot(s, t, c, 7)
    A.arc(EX1, 0, 30, 58); A.arc(EX1, 0, 90, 34, "blue"); f.t(A.X(cc) + 5, A.oy - 76, "60度", 16.5, "red", True); f.t(A.X(cc) - 46, A.oy + 18, "180度", 16.5, "blue", True, "r")
    x, y = A.at(EX1, 0); f.t(x + 12, y - 8, "右の面", 18, "orange", True, "l"); x, y = A.at(EX1, 30); f.t(x - 6, y - 31, "30度の面", 18, "red", True, "l"); x, y = A.at(EX1, 90); f.t(x + 18, y - 4, "上の面", 18, "blue", True, "l"); F.append(f)


def pts2(f, A, S, lab=True, guide=True, c0="orange", c1="blue"):
    for d, c, nm in ((0, c0, 1), (90, c1, -1)):
        s, t, _, _ = traction(S, d); x, y = A.P(s, t)
        if guide: f.line(x, A.oy, x, y, "slate", 1.4, "5 4"); f.line(A.ox, y, x, y, "slate", 1.4, "5 4")
        A.dot(s, t, c, 7)


def g06():
    f = Fig("moe06_mondai1", 456, "右の面と上の面の応力度を、2つの点にして打ちます。", "右の面のτは時計回りなので＋、上の面のτは反時計回りなので − です。")
    a, b = f.panels(["例題1の応力度（単位 N/mm^2）", "① 2つの点を打つ"], ["o", "t"])
    elem(f, a.cx, 220, 52, EX1, k=0.9, kt=1.7, mn=30, ls={0: "σ_x ＝ 80", 1: "σ_y ＝ 20", 2: "80", 3: "20"}, lt={0: ("τ ＝ 40", 28, 2), 1: ("40", 0, 0)}, size=19)
    A = Ax(f, b.x0 + 92, 214, 2.7, -18, 112, 56, tlo=54); pts2(f, A, EX1)
    f.t(A.X(80) + 12, A.Y(40) - 8, "(80, 40)", 18, "orange", True, "l"); f.t(A.X(80) + 12, A.Y(40) + 18, "右の面", 16, "orange", True, "l"); f.t(A.X(20) + 14, A.Y(-40) + 4, "(20, −40)　上の面", 17, "blue", True, "l")
    f.t(A.ox - 8, A.Y(40), "40", 16, "slate", a="r"); f.t(A.ox - 8, A.Y(-40), "−40", 16, "slate", a="r"); f.t(A.X(80), A.oy + 16, "80", 16, "slate"); f.t(A.X(20), A.oy - 15, "20", 16, "slate"); F.append(f)


def g07():
    f = Fig("moe07_en", 456, "2点を結ぶと中心が決まり、中心から点までが半径になります。", "2点は円の直径の両端です。")
    a, b = f.panels(["② 2点を結んで中心を出す", "③ 円を描く"], ["n", "t"])
    for p, full in ((a, False), (b, True)):
        A = Ax(f, p.x0 + 84, 214, 2.7, -18, 116, 56, tlo=54)
        if full:
            f.poly([A.P(50, 0), A.P(80, 0), A.P(80, 40)], "#fdefe3"); A.circ(EX1)
            f.line(*A.P(80, 0), *A.P(80, 40), "slate", 1.8, "5 4"); f.line(*A.P(50, 0), *A.P(80, 40), "red", 3); f.line(*A.P(50, 0), *A.P(20, -40), "slate", 1.8, "5 4")
        else: f.line(*A.P(20, -40), *A.P(80, 40), "navy", 2.6)
        pts2(f, A, EX1, guide=False); f.circle(*A.P(50, 0), 5.5, "red", None)
        if full:
            f.t(A.X(65), A.oy + 16, "30", 17, "slate", True); f.t(A.X(80) + 8, A.Y(18), "40", 17, "slate", True, "l"); f.t(A.X(50) - 14, A.Y(29), "半径 50", 18, "red", True); f.eq(A.X(41), A.oy + 54, r"\sqrt{30^2+40^2} = 50", 19, "red", "l")
        else:
            f.t(A.X(80) + 12, A.Y(40) - 4, "(80, 40)", 17, "orange", True, "l"); f.t(A.X(20) + 14, A.Y(-40) + 6, "(20, −40)", 17, "blue", True, "l"); f.t(A.X(50) - 10, A.oy - 20, "中心 50", 18, "red", True, "r"); f.eq(A.X(56), A.oy + 40, r"\frac{80+20}{2} = 50", 18, "red", "l")
    F.append(f)


def g08():
    f = Fig("moe08_yomu", 470, "左右の端が主応力、上下の端が最大のせん断応力度です。", "左右の端では τ ＝ 0。上下の端では、σ に中心の値 50 が残ります。")
    a, b = f.panels(["④ 左右の端を読む", "⑤ 上下の端を読む"], ["t", "t"])
    for p, k in ((a, 0), (b, 1)):
        A = Ax(f, p.x0 + 84, 224, 2.6, -22, 122, 63, tlo=60); A.circ(EX1); pts2(f, A, EX1, guide=False, c0="#e9b48d", c1="#9dbfdc"); f.circle(*A.P(50, 0), 4.5, "navy", None)
        if k == 0:
            A.dot(100, 0, "red", 8); A.dot(0, 0, "red", 8); f.t(A.X(100) - 12, A.oy + 20, "σ_1 ＝ 100", 18.5, "red", True, "r"); f.t(A.X(0) + 14, A.oy - 20, "σ_2 ＝ 0", 18.5, "red", True, "l")
        else:
            for t in (50, -50): f.line(*A.P(50, 0), *A.P(50, t), "blue", 2.2, "6 4"); A.dot(50, t, "blue", 8)
            f.t(A.X(50) + 14, A.Y(50) - 14, "τ_{max} ＝ 50", 18.5, "blue", True, "l"); f.t(A.X(50) + 8, A.oy + 18, "σ ＝ 50", 17, "navy", True, "l"); f.t(A.X(50) + 14, A.Y(-50) + 14, "大きさは同じ 50", 16, "blue", True, "l")
    F.append(f)


def g09():
    f = Fig("moe09_muki", 470, "円の上で動いた角度の半分だけ、面を同じ向きに回します。", "主応力の面とせん断が最大の面は、26.6 ＋ 18.4 ＝ 45度ずれています。")
    a, b, c = f.panels(["円の上で動く角度", "主応力の面", "せん断が最大の面"], ["n", "t", "n"], [1.1, 1, 1]); y = 206; k = 0.58
    A = Ax(f, a.x0 + 44, 214, 1.96, -14, 122, 62, tlo=56); A.circ(EX1); cc, R = circle_of(EX1); O = A.P(cc, 0)
    f.line(*O, *A.P(100, 0), "red", 2.6); f.line(*O, *A.P(50, 50), "blue", 2.4); f.line(*O, *A.P(80, 40), "orange", 2.6)
    A.arc(EX1, 0, TH1, 30); A.arc(EX1, 0, THS, 62, "blue"); f.circle(*O, 4.5, "navy", None)
    A.dot(100, 0, "red", 7); A.dot(50, 50, "blue", 7); pts = A.P(80, 40); f.circle(*pts, 7, "orange", "white", 1.4)
    f.t(O[0] + 60, O[1] - 20, "53.1度", 16, "red", True); f.t(O[0] - 9, O[1] - 58, "36.9度", 16, "blue", True, "r")
    f.t(pts[0] + 11, pts[1] - 6, "右の面", 16, "orange", True, "l"); f.t(A.X(100) + 5, A.oy + 19, "右端", 16, "red", True, "l"); f.t(A.X(50), A.Y(50) - 18, "上端", 16, "blue", True)
    f.t(a.cx, 342, "右端へ 時計回り53.1度", 16.5, "red", True); f.t(a.cx, 368, "上端へ 反時計回り36.9度", 16.5, "blue", True)
    for p in (b, c): f.line(p.cx, y, p.x1 - 12, y, "slate", 1.3, "6 5")
    elem(f, b.cx, y, 42, EX1, TH1, k=k, ls={0: ("σ_1 ＝ 100", -36, 10), 2: ("100", 6, -4)}); ang(f, b.cx, y, 124, 0, TH1, "red"); f.t(b.x1 - 6, y - 16, "26.6度", 16.5, "red", True, "r")
    q = math.radians(TH1 + 90); n = (math.cos(q), -math.sin(q)); f.line(b.cx + 45 * n[0], y + 45 * n[1], b.cx + 74 * n[0], y + 74 * n[1], "slate", 1.4); f.t(b.cx + 40, y - 80, "σ_2 ＝ 0", 17, "teald", True)
    f.t(b.cx, 342, "τ ＝ 0 になる", 17, "teald", True); f.t(b.cx, 368, "53.1度の半分だけ時計回り", 16, "slate")
    elem(f, c.cx, y, 42, EX1, THS, k=k, kt=1.4, ls={0: ("50", 0, -4), 1: "50", 2: "50", 3: "50"}); ang(f, c.cx, y, 126, 0, THS, "red"); f.t(c.x1 - 4, y + 16, "18.4度", 16.5, "red", True, "r")
    f.t(c.cx, 342, "τ ＝ 50（最大）、σ も 50", 17, "blue", True); f.t(c.cx, 368, "36.9度の半分だけ反時計回り", 16, "slate"); F.append(f)


def g10():
    f = Fig("moe10_shiki", 480, "公式は、円の中心と半径をそのまま書いたものです。", "右端は「中心＋半径」、左端は「中心−半径」と読めば覚えやすくなります。")
    a, b = f.panels(["円で見ると", "式で書くと"], ["n", "t"], [1.18, 1]); S = tensor(100, 40, 40); cc, R = circle_of(S)
    A = Ax(f, a.x0 + 52, 232, 3.0, -10, 138, 55, tlo=56); f.poly([A.P(cc, 0), A.P(100, 0), A.P(100, 40)], "#fdefe3"); A.circ(S)
    f.line(*A.P(100, 0), *A.P(100, 40), "blue", 2.6); f.line(*A.P(cc, 0), *A.P(100, 0), "teal", 3.4); f.line(*A.P(cc, 0), *A.P(100, 40), "red", 3); f.line(*A.P(cc, 0), *A.P(40, -40), "slate", 1.6, "5 4")
    pts2(f, A, S, guide=False); f.circle(*A.P(cc, 0), 5.5, "red", None); A.dot(cc + R, 0, "navy", 6.5); A.dot(cc - R, 0, "navy", 6.5)
    f.t(A.X(100) + 12, A.Y(40) - 8, "(σ_x, τ)", 18, "orange", True, "l"); f.t(A.X(40) - 10, A.Y(-40) + 16, "(σ_y, −τ)", 18, "blue", True, "r"); f.t(A.X(100) + 8, A.Y(20), "τ", 19, "blue", True, "l"); f.t(A.X(cc) + 28, A.Y(28), "R", 20, "red", True, "r"); f.t(A.X(cc) - 8, A.oy - 18, "C", 20, "red", True, "r")
    f.eq(A.X(86), A.oy + 38, r"\frac{σ_x-σ_y}{2}", 20, "teald"); f.t(A.X(cc + R) + 8, A.oy + 20, "σ_1", 19, "navy", True, "l"); f.t(A.X(cc - R) - 8, A.oy + 20, "σ_2", 19, "navy", True, "r")
    x = b.x0 + 20; f.t(x, 88, "中心", 17, "slate", a="l"); f.eq(x + 64, 98, r"C = \frac{σ_x+σ_y}{2}", 21, "red", "l")
    f.t(x, 158, "半径", 17, "slate", a="l"); f.eq(x + 64, 172, r"R = \sqrt{\left(\frac{σ_x-σ_y}{2}\right)^2+τ^2}", 20, "red", "l"); f.line(x, 224, b.x1 - 16, 224, "line", 1.4)
    f.t(x, 256, "主応力", 17, "slate", a="l"); f.eq(x + 78, 256, r"σ_1 = C + R", 21, "navy", "l"); f.eq(x + 78, 296, r"σ_2 = C - R", 21, "navy", "l"); f.t(x, 344, "最大せん断", 17, "slate", a="l"); f.eq(x + 104, 344, r"τ_{max} = R", 21, "blue", "l"); F.append(f)


def g11():
    f = Fig("moe11_mittsu", 560, "引張だけ、せん断だけ、同じ圧縮だけ。円の位置と大きさで見分けます。", "3つの円は同じ縮尺で描いています。単位は N/mm^2 です。")
    ps = f.panels(["① 引張だけ", "② せん断だけ", "③ 四方から同じ圧縮"], ["n", "n", "n"]); y = 134
    a = ps[0]; f.poly([(a.cx - 104, y - 34), (a.cx - 72, y - 34), (a.cx - 58, y - 20), (a.cx + 58, y - 20), (a.cx + 72, y - 34), (a.cx + 104, y - 34), (a.cx + 104, y + 34), (a.cx + 72, y + 34), (a.cx + 58, y + 20), (a.cx - 58, y + 20), (a.cx - 72, y + 34), (a.cx - 104, y + 34)], STEEL, "navy", 2.2)
    for dx in (-36, -18, 0, 18, 36): f.line(a.cx + dx - 19, y - 19, a.cx + dx + 19, y + 19, "blue", 2)      # 45度の面（＼）＝図1・図2の切り口と同じ向き
    f.arrow(a.cx - 108, y, a.cx - 142, y, "orange", 4.6, 12); f.arrow(a.cx + 108, y, a.cx + 142, y, "orange", 4.6, 12); f.t(a.cx, 200, "軟鋼に出る45度のすべり模様", 16, "blue", True)
    elem(f, ps[1].cx, y, 32, SHEAR, kt=1.1); f.t(ps[1].cx, 200, "右と左、上と下のずれ", 16, "blue", True)
    elem(f, ps[2].cx, y - 6, 22, ISO, k=0.5); f.t(ps[2].cx, 200, "どの面にも同じ圧縮", 16, "purple", True)
    for p, S, ox in ((ps[0], BAR, 56), (ps[1], SHEAR, 142), (ps[2], ISO, 190)):
        A = Ax(f, p.x0 + ox, 338, 1.75, -(ox - 14) / 1.75, (p.w - ox - 34) / 1.75, 66, tlo=58); cc, R = circle_of(S)
        if R > 0: A.circ(S, "navy", 3); f.circle(*A.P(cc, 0), 4, "navy", None)
        if S is BAR:
            A.dot(50, 50, "blue", 6.5); f.t(A.X(50) + 12, A.Y(50) - 20, "τ ＝ 50（45度の面）", 15.5, "blue", True); A.dot(100, 0, "teal", 6.5); f.t(A.X(100) - 9, A.oy + 17, "100", 16.5, "teald", True, "r")
        elif S is SHEAR:
            A.dot(50, 0, "teal", 6.5); A.dot(-50, 0, "purple", 6.5); f.t(A.X(50) + 6, A.oy + 18, "50", 16.5, "teald", True, "l"); f.t(A.X(-50) - 4, A.oy + 18, "−50", 16.5, "purple", True, "r")
        else: A.dot(-50, 0, "purple", 7.5); f.t(A.X(-50), A.oy + 20, "−50 の1点だけ", 16, "purple", True)
    for p, s in zip(ps, ("左端が原点を通る", "中心が原点に来る", "円が点になり τ ＝ 0")): f.t(p.cx, 456, s, 18, "teald", True)
    F.append(f)


def zig(x0, y0, x1, y1, n=8, amp=2.6):
    L = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    return [(x0 + (x1 - x0) * i / n + nx * amp * (0 if i in (0, n) else (-1) ** i), y0 + (y1 - y0) * i / n + ny * amp * (0 if i in (0, n) else (-1) ** i)) for i in range(n + 1)]


def g12():
    f = Fig("moe12_hibiware", 430, "せん断だけを受ける四角は、45度の向きに引っ張られています。", "コンクリートは引張に弱いので、引張に直角な向きにひびが入ります。")
    a, b, c = f.panels(["① 梁の支点の近く", "② 四角を取り出す", "③ 45度回して見る"], ["n", "n", "r"], [1.5, 1, 1])
    x0, x1, yt, yb = a.x0 + 34, a.x1 - 34, 142, 206; f.udl(x0, x1, yt, 28, "床の重さ"); f.rect(x0, yt, x1 - x0, yb - yt, CONC, "slate", 2.2)
    xl, xr = x0 + 14, x1 - 14; f.react(xl, f.support("pin", xl, yb + 1), None, 30); f.react(xr, f.support("roller", xr, yb + 1), None, 26)
    for dx in (22, 86): f.curve(zig(x0 + dx, yb - 4, x0 + dx + 54, yt + 6), "red", 2.6); f.curve(zig(x1 - dx, yb - 4, x1 - dx - 54, yt + 6), "red", 2.6)
    ex, ey = x0 + 81, (yt + yb) / 2; f.rect(ex - 11, ey - 11, 22, 22, "none", "navy", 2.6); f.t(a.cx, 236, "斜めひび割れ", 17, "red", True); f.line(a.cx - 34, 225, x0 + 105, yb - 21, "slate", 1.3); f.line(a.cx + 34, 225, x1 - 105, yb - 21, "slate", 1.3)
    f.t(a.cx, 286, "□ は断面の高さの中央", 16.5, "navy", True); f.t(a.cx, 314, "ひび割れる前は σ ＝ 0、τ だけ", 16, "slate")
    elem(f, b.cx, 172, 44, SHEAR, kt=1.5, lt={0: ("τ", 5, -2)}, size=19); f.t(b.cx, 286, "左の面は上向き", 16.5, "navy", True); f.t(b.cx, 314, "右の面は下向きのずれ", 16, "slate")
    elem(f, c.cx, 172, 36, SHEAR, -45, k=0.68); f.t(c.cx + 48, 246, "σ_1 ＝ τ（引張）", 17, "teald", True); f.t(c.cx + 48, 98, "σ_2 ＝ −τ（圧縮）", 17, "purple", True); u = 36 * math.cos(math.radians(45)); f.curve(zig(c.cx - u + 3, 172 + u - 3, c.cx + u - 3, 172 - u + 3, 6, 2.4), "red", 3)
    f.t(c.cx, 286, "赤い線がひび割れ", 16.5, "red", True); f.t(c.cx, 314, "引張は右下と左上の向き", 16, "slate"); F.append(f)


CO, PHI, S3 = 10.0, 30.0, 20.0                     # 地盤の図（説明用の値）
def touch(c=CO, phi=PHI, s3=S3): p = math.radians(phi); R = (c * math.cos(p) + s3 * math.sin(p)) / (1 - math.sin(p)); return s3 + R, R


def g13():
    f = Fig("moe13_jiban", 440, "上から押す力を強めると円が大きくなり、線に触れたところで崩れます。", "円は上半分だけを示しています。圧縮を＋にとるので、横軸の向きはこれまでの図と逆です。")
    a, b, c = f.panels(["土を取り出す", "円が線より下", "円が線に触れる"], ["n", "t", "r"], [0.72, 1, 1])
    elem(f, a.cx, 196, 34, tensor(-24, -60, 0), k=0.72, ls={1: "上から", 0: ("横から", -10, -22)}); f.t(a.cx, 324, "上と横から圧縮", 16.5, "navy", True)
    C2, R2 = touch(); p = math.radians(PHI)
    for q, C_, R_, col, m in ((b, S3 + 17, 17.0, "teal", "まだ崩れない"), (c, C2, R2, "red", "崩れる")):
        s = 2.35;
        ox, oy = q.x0 + 34, 282; X = lambda v: ox + v * s; Y = lambda v: oy - v * s
        f.arrow(ox - 14, oy, X(106), oy, "slate", 1.9, 10); f.arrow(ox, oy + 10, ox, Y(86), "slate", 1.9, 10); f.t(X(106), oy + 42, "圧縮 σ", 16, "slate", True, "r"); f.t(ox + 14, Y(86) + 4, "τ", 19, "slate", True, "l")
        f.line(X(0), Y(CO), X(98), Y(CO + 98 * math.tan(p)), "navy", 3); f.t(X(30), Y(CO + 60 * math.tan(p)) - 8, "土の強さの線", 16, "navy", True)
        f.curve([(X(C_ + R_ * math.cos(math.radians(i))), Y(R_ * math.sin(math.radians(i)))) for i in range(0, 181, 3)], col, 3.2)
        if q is c: f.circle(X(C_ - R_ * math.sin(p)), Y(R_ * math.cos(p)), 6.5, "red", "white", 1.4)
        f.t(X(C_) if q is c else X(82), oy - 18, m, 17, "teald" if q is b else "red", True); f.line(X(S3), oy - 5, X(S3), oy + 5, "slate", 1.6); f.t(X(S3), oy + 17, "横", 16, "slate"); f.line(X(C_ + R_), oy - 5, X(C_ + R_), oy + 5, "slate", 1.6); f.t(X(C_ + R_), oy + 17, "上", 16, "slate")
    F.append(f)


def g14():
    f = Fig("moe14_machigai", 520, "角度は半分に、2点は上下に。せん断が最大の面には σ も残ります。", "値は例題1のものです。円を描き終えたら、この3つを確かめましょう。")
    ps = f.panels(["回す角度", "τ の符号", "せん断が最大の面"], ["n", "n", "n"]); ym = 240
    for p in ps: f.cross(p.x0 + 16, 82); f.check(p.x0 + 16, ym + 20); f.line(p.x0 + 4, ym, p.x1 - 4, ym, "line", 1.4)
    a = ps[0]
    for y, d, s, col in ((138, 2 * TH1, "円の53.1度のまま回す", "slate"), (330, TH1, "半分の約26.6度だけ回す", "teald")):
        r = math.radians(d); f.line(a.cx - 60, y, a.cx + 76, y, "slate", 1.4, "6 5"); L = 62; f.arrow(a.cx - 30, y, a.cx - 30 + L * math.cos(r) * 1.25, y - L * math.sin(r) * 1.25, "red" if d == 2 * TH1 else "teal", 4, 12); ang(f, a.cx - 30, y, 40, 0, d, "red" if d == 2 * TH1 else "teal", 2.2, False)
        f.t(a.cx + 22, y - 15, "53.1度" if d == 2 * TH1 else "26.6度", 16, "red" if d == 2 * TH1 else "teald", True, "l"); f.t(a.cx, 218 if y < 200 else 402, s, 16.5, col, y > 200, maxw=a.w - 8)
    b = ps[1]
    for y, sg, s, col in ((146, 1, "2点とも上側に打つ", "slate"), (326, -1, "右の面の点は上側、上の面の点は下側", "teald")):
        k = 0.92; ox = b.cx - 58; f.arrow(ox - 14, y, ox + 124, y, "slate", 1.6, 8); f.arrow(ox, y + 48, ox, y - 54, "slate", 1.6, 8); P = [(ox + 80 * k, y - 40 * k), (ox + 20 * k, y - sg * 40 * k)]
        f.line(*P[0], *P[1], "red" if sg > 0 else "navy", 2, "5 4"); f.circle(*P[0], 6, "orange", "white", 1.2); f.circle(*P[1], 6, "blue", "white", 1.2); f.t(b.cx, 218 if sg > 0 else 402, s, 16.5, col, sg < 0, maxw=b.w - 8); f.t(ox + 134, y, "σ", 16, "slate", True); f.t(ox - 12, y - 48, "τ", 16, "slate", True)
        if sg < 0: f.circle(ox + 50 * k, y, 4.5, "red", None); f.t(P[0][0] + 11, P[0][1], "右の面", 15, "orange", True, "l"); f.t(P[1][0] + 11, P[1][1] + 2, "上の面", 15, "blue", True, "l")
        else: f.t(P[1][0] - 9, P[1][1] - 18, "上の面", 15, "blue", True, "l"); f.t(P[0][0] - 8, P[0][1] - 18, "右の面", 15, "orange", True, "l")
    c = ps[2]
    for y, S, s, col in ((146, tensor(0, 0, 50), "σ は 0 だと思う", "slate"), (322, EX1, "中心の値 σ ＝ 50 が残る", "teald")):
        elem(f, c.cx, y, 22, S, 0 if S is not EX1 else THS, k=0.52, kt=0.76, w=3.4); f.t(c.cx, 218 if y < 200 else 402, s, 16.5, col, y > 200)
    F.append(f)


def g15():
    f = Fig("moe15_mondai", 402); a, b = f.panels(["練習問題（単位 N/mm^2）", "ここに円を描いてみよう"], ["o", "n"])
    elem(f, a.cx, 206, 54, PRAC, k=0.95, kt=1.7, ls={0: "60", 2: "60"}, lt={0: ("40", 6, 0)}, size=19); f.t(a.cx, 344, "上と下の面の σ は 0", 16.5, "slate")
    s = 2.4; ox, oy = b.x0 + 126, 224; X = lambda v: ox + v * s; Y = lambda v: oy - v * s
    for v in range(-40, 101, 20): f.line(X(v), Y(60), X(v), Y(-60), "#dbe4ec", 1.2)
    for v in range(-60, 61, 20): f.line(X(-40), Y(v), X(100), Y(v), "#dbe4ec", 1.2)
    f.arrow(X(-46), oy, X(108), oy, "slate", 1.9, 10); f.arrow(ox, Y(-60), ox, Y(66), "slate", 1.9, 10); f.t(X(108) + 13, oy, "σ", 19, "slate", True); f.t(ox - 14, Y(66) + 2, "τ", 19, "slate", True)
    f.t(X(50), Y(-60) + 18, "1マスは 20 N/mm^2", 15.5, "slate"); F.append(f)


def g16():
    f = Fig("moe16_kaitou", 474, "中心30、半径50。主応力は 80 と −20、最大せん断は 50 です。", "σ_2 が − なので、その向きには圧縮が働きます。")
    a, b = f.panels(["円で読む", "主応力の向き"], ["t", "t"], [1.2, 1]); A = Ax(f, a.x0 + 150, 226, 2.6, -46, 112, 62, tlo=60); cc, R = circle_of(PRAC)
    A.circ(PRAC); f.line(*A.P(cc, 0), *A.P(60, 40), "red", 2.8); f.line(*A.P(cc, 0), *A.P(0, -40), "slate", 1.6, "5 4"); pts2(f, A, PRAC, guide=False); f.circle(*A.P(cc, 0), 5, "red", None)
    f.t(A.X(60) + 12, A.Y(40) - 6, "(60, 40)", 17, "orange", True, "l"); f.t(A.X(0) - 12, A.Y(-40) + 14, "(0, −40)", 17, "blue", True, "r"); f.t(A.X(cc) + 10, A.oy + 19, "中心 30", 16.5, "red", True, "l"); f.t(A.X(cc) + 22, A.Y(26), "50", 17, "red", True, "r")
    A.dot(80, 0, "navy", 6.5); A.dot(-20, 0, "navy", 6.5); f.t(A.X(80) + 6, A.oy + 20, "80", 18, "navy", True, "l"); f.t(A.X(-20) - 6, A.oy + 20, "−20", 18, "navy", True, "r"); A.dot(cc, 50, "blue", 6.5); f.t(A.X(cc) + 6, A.Y(50) - 17, "τ_{max} ＝ 50", 17, "blue", True, "l")
    y = 208; f.line(b.cx, y, b.x1 - 24, y, "slate", 1.3, "6 5"); elem(f, b.cx, y, 46, PRAC, TH1, k=0.82, mn=26, ls={0: ("80", -22, 12), 1: ("−20", 0, 0), 2: ("80", 0, 0), 3: ("−20", 0, 0)}, size=18); ang(f, b.cx, y, 134, 0, TH1, "red"); f.t(b.x1 - 6, y - 16, "26.6度", 16.5, "red", True, "r")
    f.t(b.cx, 350, "右の面を時計回りに約26.6度", 17, "teald", True); f.t(b.cx, 376, "緑は引張、紫は圧縮", 16, "slate"); F.append(f)


for fn in (g01, g02, g03, g04, g05, g06, g07, g08, g09, g10, g11, g12, g13, g14, g15, g16): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
