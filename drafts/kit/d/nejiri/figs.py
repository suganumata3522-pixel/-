# -*- coding: utf-8 -*-
"""ねじり — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from mech import Beam
LA = -250      # 部材の左端に付ける矢印の始点。奥から下を通って手前へ上がり、矢じりが手前（左の弧の上）に来る
F = []; TC = "purple"      # ねじりの図（T図・ねじれる向き）は紫


# ───── 立体の部品（x=右・y=上・z=手前。奥は右上へずれる斜投影） ─────
class P3:
    KX, KY = 0.45, 0.30
    def __init__(self, f, ox, oy, s): self.f, self.ox, self.oy, self.s = f, ox, oy, s
    def p(self, x, y, z): return (self.ox + self.s * (x - self.KX * z), self.oy - self.s * (y - self.KY * z))
    def pts(self, ps): return [self.p(*q) for q in ps]
    def box(self, x0, x1, y0, y1, z0, z1, cols=(CONC, "#eef3f6", CONC2), c="slate", sw=2.0):
        """前面・上面・右端面（見える3面）"""
        for q, fl in (([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], cols[0]), ([(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], cols[1]), ([(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], cols[2])):
            self.f.poly(self.pts(q), fl, c, sw)
    def ring(self, x, R, plus=True, a0=-120, span=250, c=TC, w=4.2, y=0, z=0, hd=14):
        """部材の軸まわりに回す矢印。plus=True で『上が手前へ・手前が下へ』"""
        g = 1 if plus else -1; q = [self.p(x, y + R * math.cos(math.radians(g * (a0 + span * i / 60))), z + R * math.sin(math.radians(g * (a0 + span * i / 60)))) for i in range(61)]
        k = 60; L = 0
        while L < hd * 0.8 and k > 1: L += math.dist(q[k], q[k - 1]); k -= 1
        self.f.curve(q[:k + 1], c, w); self.f.arrow(*q[k - 1], *q[60], c, w, hd)


def twist_solid(f, p, sec, L, th, n, cols, lines, c="slate", warp=None, closed=True, inner=None, lw=1.6):
    """断面 sec=[(y,z)…] を x 方向に押し出し、x での回転角 th(x)（＋は上→手前）で回した立体。面を全部塗ってから、棱線 lines（sec の番号）を連続した線で重ねる。
    inner を渡すと筒の内側の面もその色で塗る。戻り値 P(i, j) は点の px 座標"""
    m = len(sec); ms = m if closed else m - 1
    def P(i, j):
        x = L * i / n; y, z = sec[j % m]; a = th(x); ca, sa = math.cos(a), math.sin(a); return p.p(x + (warp(j) if warp else 0), y * ca - z * sa, z * ca + y * sa)
    def area(i, j): s = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]; return s, sum(s[k][0] * s[(k + 1) % 4][1] - s[(k + 1) % 4][0] * s[k][1] for k in range(4))
    q = {(i, j): area(i, j) for i in range(n) for j in range(ms)}
    def ridge(vis, w):                       # 見える範囲だけを、途切れない1本の折れ線で描く
        for j in lines:
            run = []
            for i in range(n + 1):
                on = i < n and any(vis(q[i, k][1]) for k in (((j - 1) % m, j % m) if closed else (j - 1, j)) if 0 <= k < ms)
                if on: run = run or [P(i, j)]; run.append(P(i + 1, j))
                elif run: f.curve(run, c, w); run = []
    if inner:
        for (i, j), (s, A) in q.items():
            if A <= 0: f.poly(s, inner, inner, 0.8)
        ridge(lambda A: A <= 0, lw * .7)
    for (i, j), (s, A) in q.items():
        if A > 0: f.poly(s, cols(j), cols(j), 0.8)
    ridge(lambda A: A > 0, lw); return P


def rot(pts, cx, cy, deg, dx=0, dy=0):
    a = math.radians(deg); return [(cx + dx + (x - cx) * math.cos(a) - (y - cy) * math.sin(a), cy + dy + (x - cx) * math.sin(a) + (y - cy) * math.cos(a)) for x, y in pts]
def box(cx, cy, b, h): return [(cx - b / 2, cy - h / 2), (cx + b / 2, cy - h / 2), (cx + b / 2, cy + h / 2), (cx - b / 2, cy + h / 2)]
def hpts(cx, cy, H, B, tw_, tf):
    x0, x1, y0, y1 = cx - B / 2, cx + B / 2, cy - H / 2, cy + H / 2; a, b = cx - tw_ / 2, cx + tw_ / 2
    return [(x0, y0), (x1, y0), (x1, y0 + tf), (b, y0 + tf), (b, y1 - tf), (x1, y1 - tf), (x1, y1), (x0, y1), (x0, y1 - tf), (a, y1 - tf), (a, y0 + tf), (x0, y0 + tf)]
def dot(f, x, y, c="navy"): f.circle(x, y, 4, c, None)
def tdiag(f, b, X0, X1, y, h):
    """T図。一様な梁では『T の変わり方』が『単純梁の Q の変わり方』と同じ式になるので、計算結果 b.Q から描く"""
    m = max(abs(v) for v in b.Q); X = lambda v: X0 + (X1 - X0) * v / b.L; pts = [(X0, y)] + [(X(a), y - v / m * h) for a, v in zip(b.x, b.Q)] + [(X1, y)]
    f.poly(pts, F_N, None); f.poly(pts, "none", TC, 2.6, closed=False); f.line(X0, y, X1, y, "navy", 2.6); f.t(X0 - 16, y, "T図", 18, TC, True, "r"); return X


def f01():
    f = Fig("njr01_toha", 424, "曲げは部材を「反らせる力」、ねじりは軸まわりに「ひねる力」です。", "雑巾をしぼるとき、両手は棒の軸まわりに逆向きに回っています。これがねじりです。")
    a, b = f.panels(["曲げ：反らせる", "ねじり：軸まわりにひねる"], ["n", "t"])
    bm = Beam(3, [(0, "fix")], [("P", 3, 10, "押す")]).solve(); X0, X1, y = a.x0 + 74, a.x1 - 74, 168
    f.support("fix", X0, y, "l", s=1.2); f.beam(X0, X1, y, 7, "#b7c3cf"); f.load(X1, y - 4, 44, "押す")
    X = lambda v: X0 + (X1 - X0) * v / 3; m = max(abs(v) for v in bm.v); f.curve([(X(u), y - v / m * 62) for u, v in zip(bm.x, bm.v)], "navy", 7)
    f.t(X1 + 6, y + 88, "先端がいちばん下がる", 16.5, "navy", True, "r"); f.t(a.cx, 306, "部材の軸が曲がる", 18, "navy", True)
    p = P3(f, b.x0 + 76, 180, 74); h = 0.42; 
    L = 3.9; p.ring(-0.5, 0.72, False, a0=LA, span=212)
    sec = [(h, h), (-h, h), (-h, -h), (h, -h)]; P = twist_solid(f, p, sec, L, lambda x: math.radians(75) * (x / L - 0.5), 40, lambda j: ("#d5e3ea", "#c3d3dc", "#bfd0da", "#eef4f7")[j], range(4), lw=2)
    for j in range(4):                       # 左端の輪郭（手前の面がある辺だけ見える）
        (ax, ay), (bx, by), (ex, ey) = P(0, j), P(0, j + 1), P(1, j)
        if (ex - ax) * (by - ay) - (bx - ax) * (ey - ay) > 0: f.line(ax, ay, bx, by, "slate", 2, cap="round")
    e = [(y0 * math.cos(math.radians(37.5)) - z0 * math.sin(math.radians(37.5)), z0 * math.cos(math.radians(37.5)) + y0 * math.sin(math.radians(37.5))) for y0, z0 in sec]
    f.poly(p.pts([(L, u, v) for u, v in e]), CONC2, "slate", 2); p.ring(L + 0.42, 0.72, True, a0=-150)
    f.t(b.cx, 278, "両端が逆向きに回る", 16.5, TC, True); f.t(b.cx, 306, "軸はまっすぐのまま、面がひねれる", 18, "teald", True); F.append(f)


def f02():
    f = Fig("njr02_zure", 532, "ずれた荷重は「中心に載る荷重」と「ねじり」に分けられます。", "P は荷重の大きさ、e は中心からの横ずれ、T はねじりモーメントです。図は梁の断面です。")
    ps = f.panels(["中心からずれた荷重", "中心に載る荷重", "ねじり"], ["r", "n", "n"], gap=44, divider=False); B, H, e, yc, y2 = 104, 92, 40, 178, 342
    for i, p in enumerate(ps):
        x = p.cx; f.poly(box(x, yc, B, H), CONC, "slate", 2.2); dot(f, x, yc)
        f.poly(box(x, y2, B, H), "none", "slate", 1.6, dash="6 5"); dy, dg = (18 if i < 2 else 0), (13 if i != 1 else 0)
        f.poly(rot(box(x, y2, B, H), x, y2, dg, 0, dy), CONC2, "navy", 2.4); dot(f, x, y2 + dy); f.t(x, 252, "このときの動き", 16, "slate")
        if i == 0:
            f.line(x, yc - 4, x, 108, "slate", 1.4, "5 4"); f.load(x + e, yc - H / 2, 44, "P", lside="r"); f.arrow(x, 114, x + e, 114, "slate", 1.6, 8, both=True); f.t(x - 8, 112, "e", 19, "slate", True, "r")
        elif i == 1: f.load(x, yc - H / 2, 44, "P", lside="r")
        else: f.moment(x, yc, 30, True, None, TC, 4, start=-200); f.eq(x, 106, "T = P \\times e", 21, "purple")
        f.t(x, 434, ("下がりながら回る", "下がるだけ", "回るだけ")[i], 17.5, ("red", "navy", "purple")[i], True)
    f.t((ps[0].x1 + ps[1].x0) / 2, yc, "＝", 30, "navy", True); f.t((ps[1].x1 + ps[2].x0) / 2, yc, "＋", 30, "navy", True)
    f.t((ps[0].x1 + ps[1].x0) / 2, y2, "＝", 30, "navy", True); f.t((ps[1].x1 + ps[2].x0) / 2, y2, "＋", 30, "navy", True); F.append(f)


def f03():
    f = Fig("njr03_tatemono", 432, "重さが梁の芯や、支える線からずれると、ねじりが生じます。", "橙色は重さの位置、e は梁の芯からの横ずれです。③の a は e と別の長さで、P×a が梁1本のねじりにはなりません。")
    ps = f.panels(["① 庇・バルコニー", "② 片側の外壁", "③ 折れ曲がった梁", "④ 片側だけの床"], gap=16, size=18)
    p = ps[0]; x, y = p.x0 + 52, 176; f.rect(x, y - 36, 146, 15, CONC2, "slate", 2); f.poly(box(x, y, 50, 72), CONC, "slate", 2.2); f.load(x + 80, y - 36, 42); f.moment(x, y + 4, 17, True, None, TC, 3.6, start=-200)
    f.line(x, y + 40, x, 246, "slate", 1.4, "5 4"); f.line(x + 80, y - 18, x + 80, 246, "slate", 1.4, "5 4"); f.arrow(x, 238, x + 80, 238, "slate", 1.6, 8, both=True); f.t(x + 40, 224, "e", 18, "slate", True)
    p = ps[1]; x = p.x0 + 74; f.poly(box(x, y, 50, 72), CONC, "slate", 2.2); f.rect(x + 25, y - 26, 27, 9, "slate"); f.rect(x + 25, y + 17, 27, 9, "slate"); f.rect(x + 52, 92, 20, 124, WOOD, "#8a6a3a", 2); f.load(x + 62, 262, 36, None, gap=6); f.moment(x, y, 17, True, None, TC, 3.6, start=-200)
    f.line(x, y + 40, x, 246, "slate", 1.4, "5 4"); f.arrow(x, 238, x + 57, 238, "slate", 1.6, 8, both=True); f.t(x + 28, 224, "e", 18, "slate", True); f.t(x + 82, 104, "壁", 16.5, "#8a6a3a", True, "l")
    p = ps[2]; xc, yc, ax, by = p.x0 + 46, 100, p.x0 + 176, 246; f.poly([(xc, by), (xc, yc), (ax, yc)], "none", "slate", 20, closed=False, join="miter"); f.poly([(xc, by), (xc, yc), (ax, yc)], "none", CONC, 16, closed=False, join="miter")
    f.rect(xc - 14, by - 14, 28, 28, "navy"); f.rect(ax - 14, yc - 14, 28, 28, "navy"); f.line(xc, by, ax, yc, "slate", 1.6, "6 5")
    dx, dy = ax - xc, yc - by; k = ((0) * dx + (yc - by) * dy) / (dx * dx + dy * dy); fx, fy = xc + k * dx, by + k * dy
    f.circle(xc, yc, 7, "orange", "white", 2); f.arrow(xc, yc, fx, fy, "slate", 1.6, 8, both=True); f.t((xc + fx) / 2 + 13, (yc + fy) / 2 - 5, "a", 18, "slate", True); f.t(ax + 2, 134, "柱", 16.5, "navy", True); f.t(xc + 34, by + 2, "柱", 16.5, "navy", True)
    f.t(p.cx + 34, 206, "角に荷重", 15.5, "orange", True)
    p = ps[3]; x = p.x1 - 58; f.rect(p.x0 + 14, y - 36, x - p.x0 - 14, 15, CONC2, "slate", 2); f.poly(box(x, y, 50, 72), CONC, "slate", 2.2); f.udl(p.x0 + 18, x - 30, y - 36, 26); f.moment(x, y + 4, 17, False, None, TC, 3.6, start=20)
    f.load(x - 27, y - 14, 0.1) if 0 else None; f.arrow(x - 29, y - 18, x - 29, y + 20, "orange", 4.6); f.line(x, y + 40, x, 246, "slate", 1.4, "5 4"); f.line(x - 29, y + 26, x - 29, 246, "slate", 1.4, "5 4"); f.arrow(x - 29, 238, x, 238, "slate", 1.6, 8, both=True); f.t(x - 40, 238, "e", 18, "slate", True, "r")
    for p, s, u in zip(ps, ("断面図", "断面図", "平面図", "断面図"), ("先に重さがある", "壁の芯がずれる", "支える線からずれる", "側面に載せた床")): f.t(p.cx, 288, s, 16, "slate"); f.t(p.cx, 316, u, 17, "navy", True, maxw=p.w - 6)
    F.append(f)


def f04():
    f = Fig("njr04_hisashi", 414, "庇の重さは、梁を 1 m あたり 6.75 kN・m の強さでひねります。", "奥行き 1 m 分を切り出した断面図です。e は、庇の重さの合力が梁の芯からずれている長さです。")
    a, b = f.panels(["梁と庇を、断面図で見る", "奥行き 1 m あたりで計算する"], ["n", "t"], [1.12, 1])
    x, s, y = a.x0 + 96, 172, 206; f.rect(x, y - 48, 1.5 * s, 20, CONC2, "slate", 2.2); f.poly(box(x, y, 74, 96), CONC, "slate", 2.4); dot(f, x, y + 4)
    f.udl(x, x + 1.5 * s, y - 49, 32, "6 kN/m^2"); f.arrow(x + .75 * s, y - 26, x + .75 * s, y + 26, "orange", 6, 16); f.t(x + .75 * s + 14, y + 2, "合力 9 kN/m", 17.5, "orange", True, "l"); f.moment(x, y + 4, 25, True, None, TC, 4, start=-200); f.eq(x - 62, y + 4, "m_T", 21, TC)
    f.line(x, y + 50, x, 316, "slate", 1.2, "5 4"); f.dim(x, x + .75 * s, 284, "0.75 m", ext=y + 32); f.dim(x, x + 1.5 * s, 312, "1.5 m", ext=y - 22)
    for i, (l, e, c) in enumerate((("庇の重さの合力", "6 \\times 1.5 = 9\\,kN/m", "orange"), ("合力までの横ずれ", "e = 1.5 \\div 2 = 0.75\\,m", "navy"), ("1 m あたりのねじり", "m_T = 9 \\times 0.75 = 6.75\\,kN・m/m", "purple"))):
        f.t(b.cx, 92 + i * 80, l, 16.5, "slate"); f.eq(b.cx, 122 + i * 80, e, 21, c)
        if i < 2: f.line(b.x0 + 30, 148 + i * 80, b.x1 - 30, 148 + i * 80, "line", 1.4)
    F.append(f)


def f05():
    f = Fig("njr05_tzu", 530, "ねじりモーメントは両端で最大の 20.25 kN・m、中央で 0 になります。", "＋と−は、切り口をひねる向きが左右で逆だという印です。左側を＋としました。")
    bm = Beam(6, [(0, "pin"), (6, "roller")], [("w", 0, 6, 6.75)]).solve(); X0, X1 = 216, 696; s = (X1 - X0) / 6; p = P3(f, X0, 178, s); hb, d = 0.28, 0.45
    p.ring(-0.42, 0.62, True, a0=-150, c="teal"); p.box(0, 6, -d, d - 0.16, -hb, hb); p.box(0, 6, d - 0.16, d, -1.5, hb, ("#dfe8ed", "#f1f5f8", CONC2))
    for i in range(7): x, y = p.p(0.25 + i * 5.5 / 6, d, -0.75); f.load(x, y, 40, w=3.6, gap=2)
    f.t(*[v + w for v, w in zip(p.p(3, d, -0.75), (0, -60))], "庇の重さ（梁の芯からずれている）", 17, "orange", True)
    p.ring(6.42, 0.62, True, a0=-150, c="teal"); f.t(134, 262, "20.25 kN・m", 17, "teald", True); f.t(134, 286, "柱が止める", 15.5, "slate"); f.t(782, 262, "20.25 kN・m", 17, "teald", True); f.t(782, 286, "柱が止める", 15.5, "slate")
    f.t(p.p(3, -0.07, hb)[0], p.p(3, -0.07, hb)[1], "梁", 17, "navy", True); X = lambda v: X0 + (X1 - X0) * v / 6; f.dim(X(0), X(6), 266, "6 m")
    f.line(X(3), 280, X(3), 420, "slate", 1.3, "5 5"); tdiag(f, bm, X0, X1, 364, 56); f.t(X0 - 8, 316, "＋20.25", 18, TC, True, "r"); f.t(X1 + 8, 414, "−20.25", 18, TC, True, "l"); f.t(X(3) + 12, 344, "中央で 0", 17, TC, True, "l")
    f.t(X1 + 24, 336, "6.75 × 6 ÷ 2", 17, TC, a="l"); f.t(X1 + 24, 362, "＝ 20.25", 17, TC, a="l"); F.append(f)


def f06():
    f = Fig("njr06_maruboh", 414, "せん断応力度は中心で 0、外側の表面で最大になります。", "材料が弾性（力を抜くと元に戻る範囲）で、丸い断面のときの分布です。")
    a, b, c = f.panels(["切り口に生じる応力度", "直径に沿った大きさ", "式にすると"], ["n", "n", "t"]); R, y = 88, 176
    f.circle(a.cx, y, R, STEEL, "navy", 2.6); dot(f, a.cx, y)
    for r, n, w in ((30, 4, 2.2), (56, 6, 3.0), (80, 8, 4.0)):
        for i in range(n):
            t0 = 360 * i / n - 90; L = 360 / n * (0.30 + 0.42 * r / 80); q = [(a.cx + r * math.cos(math.radians(t0 + L * k / 14)), y + r * math.sin(math.radians(t0 + L * k / 14))) for k in range(15)]; hd = 7 + r / 20; kk = 14
            while math.dist(q[kk], q[14]) < hd * 0.8: kk -= 1
            f.curve(q[:kk + 1], "blue", w); f.arrow(*q[kk], *q[14], "blue", w, hd)
    f.t(a.cx, 294, "断面をぐるっと回る", 17.5, "blue", True)
    x, m = b.cx, 92; f.circle(x, y, R, "none", "#b7c3cf", 1.8, "6 5"); f.line(x - R, y, x + R, y, "navy", 2.4)
    f.poly([(x, y), (x + R, y - m * 0.75), (x + R, y)], F_Q, "blue", 2.4); f.poly([(x, y), (x - R, y + m * 0.75), (x - R, y)], F_Q, "blue", 2.4)
    for k in (.4, .7, 1): f.arrow(x + R * k, y, x + R * k, y - m * .75 * k, "blue", 2.4, 8) if False else None
    for k in (.45, .72, 1):
        f.arrow(x + R * k, y - m * .75 * k, x + R * k, y, "blue", 2.4, 8); f.arrow(x - R * k, y + m * .75 * k, x - R * k, y, "blue", 2.4, 8)
    f.eq(x + R + 6, y - m * .75 - 16, "\\tau_{max}", 19, "blue"); f.t(x + 6, y + 20, "中心 0", 16.5, "navy", True, "l"); f.t(x, 294, "中心から離れるほど大きい", 17.5, "blue", True)
    f.eq(c.cx, 122, "\\tau = \\frac{T\\,r}{J}", 27, "blue")
    for i, (k, v) in enumerate((("T", "ねじりモーメント"), ("r", "中心からの距離"), ("J", "ねじり定数"))): f.t(c.x0 + 62, 196 + i * 34, k, 19, "navy", True); f.t(c.x0 + 86, 196 + i * 34, v, 17, "slate", a="l")
    f.t(c.cx, 300, "J が大きいほどねじれにくい", 16.5, "teald", True); F.append(f)


def f07():
    f = Fig("njr07_tsutsu", 440, "切れ目を1本入れるだけで、筒は急にねじれやすくなります。", "同じ強さでひねったときの模式図です。紙を丸めた筒で、手ざわりの違いを試せます。")
    a, b = f.panels(["切れ目のない筒（閉じた断面）", "縦に切れ目を入れた筒（開いた断面）"], ["t", "r"]); R, L = 0.62, 3.3
    for q, op in ((a, 0), (b, 1)):
        p = P3(f, q.x0 + 94, 190, 80); n = 48; a0 = math.radians(66); ph = [2 * math.pi * k / n for k in range(n + 1)]
        sec = [(R * math.cos(a0 + t), R * math.sin(a0 + t)) for t in ph]; tot = math.radians(40) if op else 0; k = tot / L
        W_ = (lambda j: -k * R * R * (ph[j] - math.pi)) if op else None        # 板の中心面にせん断ひずみがない条件 ∂u/∂s ＝ −Rθ'
        p.ring(-0.46, 0.95, False, a0=LA, span=212)
        P = twist_solid(f, p, sec if op else sec[:-1], L, lambda x: tot * (x / L - .5), 22, lambda j: "#a9bcc8", range(4, n - 1, 4) if op else range(0, n, 4), "#6f8797", W_, not op, "#f0dfbf", 1.4)
        env = lambda g: [g((P(i, j) for j in range(n)), key=lambda v: v[1]) for i in range(23)]      # 筒の上下の輪郭
        for e in (env(min), env(max)): f.curve(e, "#8a6a3a", 2.4)
        def seen(j): (ax, ay), (bx, by), (ex, ey) = P(0, j), P(0, j + 1), P(1, j); return (ex - ax) * (by - ay) - (bx - ax) * (ey - ay) > 0
        for j in range(n):
            if seen(j): f.line(*P(0, j), *P(0, j + 1), "#8a6a3a", 2.4, cap="round")
        for i, st in ((0, "slate"), (22, "navy")):
            x = L * i / 22; t = tot * (x / L - .5); rim = [(x + (W_(j) if op else 0), y * math.cos(t) - z * math.sin(t), z * math.cos(t) + y * math.sin(t)) for j, (y, z) in enumerate(sec)]
            if i: f.curve(p.pts(rim), "#8a6a3a", 2.8)
        if op:
            for j in (0, n): f.curve(p.pts([(L * i / 22 + W_(j), *(lambda t: (sec[j][0] * math.cos(t) - sec[j][1] * math.sin(t), sec[j][1] * math.cos(t) + sec[j][0] * math.sin(t)))(tot * (i / 22 - .5))) for i in range(23)]), "red", 3)
        p.ring(L + 0.42, 0.95, True, a0=-150)
        f.t(q.cx, 300, ("ほとんどねじれない", "切れ目の両側が前後にずれて、大きくねじれる")[op], 18, ("teald", "red")[op], True, maxw=q.w - 10); f.t(q.cx, 328, ("力が筒を一周できる", "力が一周できない")[op], 16.5, "slate")
    F.append(f)


def flow(f, pts, c="blue", w=3.2, hd=11, ends=True): f.curve(pts[:-1] + [tuple(a + (b - a) * 0.6 for a, b in zip(pts[-2], pts[-1]))], c, w) if math.dist(pts[-2], pts[-1]) > hd * 2 else f.curve(pts[:-1], c, w); f.arrow(*pts[-2], *pts[-1], c, w, hd)


def f08():
    f = Fig("njr08_nagare", 526, "切れ目が1本あるだけで、ねじれにくさ J は 300分の1 になります。", "板の中心線で一辺 200 mm、板の厚さ 10 mm の場合です。図では板を厚く描いています。")
    a, b = f.panels(["閉じた断面：一周できる", "開いた断面：板の中で行って戻る"], ["t", "r"]); S, t, y = 150, 30, 176
    for q, op in ((a, 0), (b, 1)):
        x = q.cx; o, i = S / 2 + t / 2, S / 2 - t / 2; f.rect(x - o, y - o, 2 * o, 2 * o, STEEL, "navy", 2.4); f.rect(x - i, y - i, 2 * i, 2 * i, "white", "navy", 2.4)
        if not op:
            m = S / 2; g = 12
            for A, B in (((x - m + g, y - m), (x + m - g, y - m)), ((x + m, y - m + g), (x + m, y + m - g)), ((x + m - g, y + m), (x - m + g, y + m)), ((x - m, y + m - g), (x - m, y - m + g))): f.arrow(*A, *B, "blue", 4.6, 14)
            f.vdim(x - o - 24, y - m, y + m, "", ext=x - m - 6); f.t(x - o - 36, y - 11, "うで", 16.5, "navy", True, "r"); f.t(x - o - 36, y + 12, "200 mm", 15.5, "slate", a="r"); f.t(x, y - 12, "うでは", 16.5, "navy", True); f.t(x, y + 12, "断面の幅ほど", 16.5, "navy", True)
        else:
            f.rect(x - 7, y + i - 3, 14, t + 6, "white"); f.line(x - 7, y + i, x - 7, y + o, "navy", 2.4); f.line(x + 7, y + i, x + 7, y + o, "navy", 2.4); u, v = o - 8, i + 8
            f.curve([(x - 16, y + u), (x - u, y + u), (x - u, y - u), (x + u, y - u), (x + u, y + u), (x + 16, y + u), (x + 16, y + v), (x + v, y + v), (x + v, y - v), (x - v, y - v), (x - v, y + v), (x - 16, y + v), (x - 16, y + u)], "blue", 2.6)
            for A, B in (((x - 10, y - u), (x + 22, y - u)), ((x + 10, y - v), (x - 22, y - v)), ((x + u, y - 10), (x + u, y + 22)), ((x + v, y + 10), (x + v, y - 22)), ((x - u, y + 10), (x - u, y - 22)), ((x - v, y - 10), (x - v, y + 22))): f.arrow(*A, *B, "blue", 2.6, 11)
            f.t(x, y - 12, "うでは", 16.5, "navy", True); f.t(x, y + 12, "板厚ほど", 16.5, "navy", True); f.t(x + 22, y + o + 16, "切れ目", 16, "red", True, "l"); f.line(x + 16, y + o + 12, x + 2, y + o - 6, "red", 1.5)
        f.eq(q.cx, 326, ("J = \\frac{4A^2 t}{s}", "J = \\frac{s\\,t^3}{3}")[op], 23, ("teal", "red")[op]); f.t(q.cx, 384, ("8000 cm^4", "約 26.7 cm^4")[op], 22, ("teald", "red")[op], True); f.t(q.cx, 418, ("A：板の中心線が囲む面積", "s：中心線の長さ　t：板の厚さ")[op], 16, "slate")
    F.append(f)


def f09():
    f = Fig("njr09_hkei", 432, "H形鋼は曲げには強く、ねじりには弱い断面です。", "同じ断面でも、抵抗する「うで」の長さが、曲げとねじりで大きく違います。")
    a, b, c = f.panels(["曲げを受けるH形鋼", "ねじりを受けるH形鋼", "ねじりには角形鋼管"], ["n", "r", "t"]); y = 174
    x0, x1 = a.x0 + 34, a.x0 + 152; f.rect(x0, y - 70, x1 - x0, 140, "#eef3f7", "navy", 2.2); f.rect(x0, y - 70, x1 - x0, 14, STEEL, "navy", 2.2); f.rect(x0, y + 56, x1 - x0, 14, STEEL, "navy", 2.2)
    f.arrow(x1 + 60, y - 63, x1 + 5, y - 63, "purple", 5, 14); f.arrow(x1 + 3, y + 63, x1 + 60, y + 63, "teal", 5, 14); f.t(x1 + 66, y - 63, "圧縮", 16.5, "purple", True, "l"); f.t(x1 + 66, y + 63, "引張", 16.5, "teald", True, "l")
    f.vdim(x1 + 26, y - 50, y + 50, ""); f.t(x1 + 36, y, "うで＝高さ", 16.5, "navy", True, "l"); f.t(a.x0 + 93, y, "横から見た図", 15, "slate"); f.t(a.cx, 276, "上下のフランジが", 17, "navy", True); f.t(a.cx, 302, "離れているので強い", 17, "navy", True)
    x = b.cx; H, B, tw_, tf = 150, 128, 24, 24; f.hsec(x, y, H, B, tw_, tf)
    def loop(cx, cy, w, h):      # 板1枚の中を右回りに一周
        f.poly([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)], "none", "blue", 2.6)
        if w > h: f.arrow(cx - 4, cy - h / 2, cx + 18, cy - h / 2, "blue", 2.6, 10); f.arrow(cx + 4, cy + h / 2, cx - 18, cy + h / 2, "blue", 2.6, 10)
        else: f.arrow(cx + w / 2, cy - 4, cx + w / 2, cy + 18, "blue", 2.6, 10); f.arrow(cx - w / 2, cy + 4, cx - w / 2, cy - 18, "blue", 2.6, 10)
    loop(x, y - H / 2 + tf / 2, B - 14, 11); loop(x, y + H / 2 - tf / 2, B - 14, 11); loop(x, y, 11, H - 2 * tf - 10); f.t(x, 276, "板の中で行って戻るだけ", 17, "red", True); f.t(x, 302, "うで＝板厚ほど", 17, "red", True)
    x = c.cx; o, i = 68, 48; f.rect(x - o, y - o, 2 * o, 2 * o, STEEL, "navy", 2.4, 8); f.rect(x - i, y - i, 2 * i, 2 * i, "white", "navy", 2.4, 4); m = 58
    for A, B_ in (((x - m + 8, y - m), (x + m - 8, y - m)), ((x + m, y - m + 8), (x + m, y + m - 8)), ((x + m - 8, y + m), (x - m + 8, y + m)), ((x - m, y + m - 8), (x - m, y - m + 8))): f.arrow(*A, *B_, "blue", 4.2, 13)
    f.t(x, 276, "力が一周できる", 17, "teald", True); f.t(x, 302, "うで＝断面の幅", 17, "teald", True); F.append(f)


def f10():
    f = Fig("njr10_hibi", 418, "ねじりのひび割れは、らせん状に梁を一周します。", "どちらも前から透かして見た図です。実線が前と上の面、破線が裏の面のひび割れです。")
    a, b = f.panels(["せん断によるひび割れ", "ねじりによるひび割れ"], ["n", "r"]); L, h, d = 4.4, 1.1, 0.8
    for q, tor in ((a, 0), (b, 1)):
        p = P3(f, q.x0 + 86, 190, 62)
        if tor: p.ring(-0.5, 0.92, False, a0=LA, span=212)
        p.box(0, L, -h / 2, h / 2, -d / 2, d / 2)
        def seg(x0, p0, x1, p1, dash=None):      # 端(0〜L)で切って描く。p=(y,z)
            a, b_ = max(x0, 0), min(x1, L)
            if a < b_ - .02:
                at = lambda x: tuple(u + (v - u) * (x - x0) / (x1 - x0) for u, v in zip(p0, p1)); f.line(*p.p(a, *at(a)), *p.p(b_, *at(b_)), "red", 2.6 if dash else 3.4, *([dash] if dash else []))
        if tor:                                   # 1本のらせん：前面→上面→裏面→下面（1周 3.8）。間隔 1.9 で2本
            for x in (-3.55, -1.65, 0.25, 2.15): seg(x, (-h / 2, d / 2), x + h, (h / 2, d / 2)); seg(x + h, (h / 2, d / 2), x + h + d, (h / 2, -d / 2)); seg(x + h + d, (h / 2, -d / 2), x + 2 * h + d, (-h / 2, -d / 2), "7 5")
        else:
            for x in (0.5, 1.6, 2.7): seg(x, (-h / 2, d / 2), x + h, (h / 2, d / 2)); f.line(*p.p(x + h, h / 2, d / 2), *p.p(x + h, h / 2, -d / 2), "red", 3.4); seg(x, (-h / 2, -d / 2), x + h, (h / 2, -d / 2), "7 5")
        if tor:
            p.ring(L + 0.46, 0.92, True, a0=-150)
        else:
            x, y = p.p(0, 0, 0); f.arrow(x - 40, y + 34, x - 40, y - 34, "teal", 5, 14); x, y = p.p(L, 0, 0); f.arrow(x + 36, y - 34, x + 36, y + 34, "orange", 5, 14)
        f.t(q.cx, 278, ("前と裏が同じ向きに傾く", "前と裏で傾きが逆になる")[tor], 18, ("navy", "red")[tor], True); f.t(q.cx, 306, ("1枚の斜めの面で割れる", "ひび割れが面をまたいで回る")[tor], 16.5, "slate")
    F.append(f)


def f11():
    f = Fig("njr11_hokyou", 432, "閉じたあばら筋と、四隅・側面の軸方向筋の両方が必要です。", "らせんのひび割れは4つの面すべてに出るため、どの面でも鉄筋がまたぐようにします。")
    a, b, c = f.panels(["ひび割れと鉄筋（横から）", "上が開いたあばら筋", "閉じたあばら筋"], ["n", "r", "t"], [1.25, 1, 1]); y0, y1 = 96, 232
    X0, X1 = a.x0 + 18, a.x1 - 18; f.rect(X0, y0, X1 - X0, y1 - y0, CONC, "slate", 2)
    for yy in (y0 + 14, (y0 + y1) / 2, y1 - 14): f.line(X0, yy, X1, yy, "navy", 3.4)
    n = 7
    for i in range(n): x = X0 + 24 + i * (X1 - X0 - 48) / (n - 1); f.line(x, y0 + 9, x, y1 - 9, "teal", 3.6)
    for i in range(2): x = X0 + 28 + i * 128; f.line(x, y1, x + (y1 - y0), y0, "red", 3.6)
    f.t(a.x0 + 70, 262, "縦：あばら筋", 17, "teald", True); f.t(a.x1 - 78, 262, "横：軸方向筋", 17, "navy", True); f.t(a.cx, 298, "斜めのひび割れを、縦と横で縫う", 17, "red", True)
    for q, ok in ((b, 0), (c, 1)):
        x, y = q.cx, 164; B, H = 104, 136; f.rect(x - B / 2, y - H / 2, B, H, CONC, "slate", 2.2); u, v = B / 2 - 13, H / 2 - 13
        if ok: f.poly([(x - u, y - v), (x + u, y - v), (x + u, y + v), (x - u, y + v)], "none", "teal", 5)
        else: f.poly([(x - u, y - v), (x - u, y + v), (x + u, y + v), (x + u, y - v)], "none", "teal", 5, closed=False)
        for sx in (-1, 1):
            for yy in ((-1, 0, 1) if ok else (-1, 1)): f.circle(x + sx * (u - 9), y + yy * (v - 9), 6, "navy", None)
        if not ok: f.line(x - B / 2 - 6, y - H / 2 - 9, x + B / 2 + 6, y - H / 2 + 1, "none", 1) if 0 else None; f.cross(x, y - v + 1, 9)
        f.t(x, 262, ("上の面で途切れる", "四隅と側面に軸方向筋")[ok], 17, ("red", "teald")[ok], True); f.t(x, 298, ("せん断には効いても、ねじりに弱い", "4つの面をぐるっと囲む")[ok], 16, "slate", maxw=q.w - 4)
    F.append(f)


def f12():
    f = Fig("njr12_shurui", 484, "つり合いねじりは「ないと落ちる」、変形適合ねじりは「ほかへ回せる」。", "右の2つは、小梁の両端を、片側にしか床がない大梁と一体につくった場合の模式図です。")
    ps = f.panels(["つり合いねじり", "変形適合：ひび割れ前", "変形適合：ひび割れ後"], ["r", "n", "t"], [0.86, 1, 1], size=19)
    p = ps[0]; x, y = p.x0 + 74, 170; Q = [(x, y - 36), (x + 146, y - 36), (x + 146, y - 21), (x, y - 21)]
    f.poly(rot(Q, x, y, 24), "none", "red", 1.8, dash="6 5"); f.poly(rot(box(x, y, 52, 72), x, y, 24), "none", "red", 1.8, dash="6 5"); f.poly(Q, CONC2, "slate", 2.2); f.poly(box(x, y, 52, 72), CONC, "slate", 2.4); f.load(x + 84, y - 36, 44, "庇の重さ"); f.moment(x, y + 2, 17, False, None, "teal", 4, start=20)
    f.t(p.cx, 258, "梁がねじりで止めないと", 16.5, "red", True); f.t(p.cx, 284, "庇ごと回って落ちる", 16.5, "red", True); f.t(p.cx, 338, "必ず全部を受け持つ", 17, "navy", True); f.t(p.cx, 366, "（減らして考えられない）", 15.5, "slate")
    sc = 1.15
    for p, m0, dg in ((ps[1], 20, 3), (ps[2], 4, 10)):
        bm = Beam(6, [(0, "pin"), (6, "roller")], [("w", 0, 6, 10), ("M", 0, m0), ("M", 6, -m0)]).solve(); X0, X1 = p.x0 + 46, p.x1 - 46; y = 150; X = lambda v: X0 + (X1 - X0) * v / 6
        f.udl(X0 + 22, X1 - 22, y - 26, 22, "床の重さ", size=16); mv = 13.0 / 0.0 if 0 else None
        k = math.tan(math.radians(dg)) / (abs(bm.th[0]) or 1) * (X1 - X0) / 6 if m0 != 45 else 1; q = [(X(u), y - 14 - v * k * 1.0) for u, v in zip(bm.x, bm.v)]; q2 = [(X(u), y + 8 - v * k * 1.0) for u, v in zip(bm.x, bm.v)]
        f.poly(q + q2[::-1], CONC2, "slate", 2)
        for xx, g in ((X0, dg), (X1, -dg)): f.poly(rot(box(xx, y + 8, 38, 60), xx, y + 8, g), CONC, "slate", 2.4)
        f.t(X0, y + 58, "大梁", 15.5, "navy", True); f.t(X1, y + 58, "大梁", 15.5, "navy", True); f.t(p.cx, y + 58, "小梁", 15.5, "navy", True)
        f.beam_diag(bm, X0, X1, 272, 1, "M", labels=None, name=False, scale=sc); f.t(p.cx, 272 - 16, "小梁の M図", 15.5, "red") if m0 == 4 else f.t(p.cx, 272 - 16, "小梁の M図", 15.5, "red")
        f.t(p.cx, 350 - 12, ("大梁がねじって端を止める", "大梁がやわらかくなり、端が回る")[m0 == 4], 16.5, ("navy", "teald")[m0 == 4], True, maxw=p.w - 4); f.t(p.cx, 366, ("端の曲げ＝大梁へのねじり", "中央の曲げが増えて支える")[m0 == 4], 15.5, "slate")
    F.append(f)


def f13():
    f = Fig("njr13_sakekata", 424, "まず「ずれをなくす」、残ったねじりを「閉じた断面」で受けます。", "荷重の位置と床・小梁の配置を見直すだけで、ねじりを大きく減らせることがあります。")
    ps = f.panels(["① 反対側にも床", "② 小梁の向きを変える", "③ 芯に載せる", "④ 閉じた断面"], "tttt", [1, 1.5, 0.8, 0.8], gap=16, size=18); y = 180
    p = ps[0]; x = p.cx; f.rect(x - 92, y - 36, 184, 15, CONC2, "slate", 2); f.poly(box(x, y, 48, 72), CONC, "slate", 2.2); f.udl(x - 90, x - 8, y - 37, 28); f.udl(x + 8, x + 90, y - 37, 28)
    f.moment(x - 58, y + 12, 17, False, None, TC, 3.4, start=20); f.moment(x + 58, y + 12, 17, True, None, TC, 3.4, start=-200); f.t(x, 246, "等しければ打ち消し合う", 16, TC, True, maxw=p.w - 8)
    p = ps[1]
    for k, (cx, ok) in enumerate(((p.x0 + 76, 0), (p.x1 - 76, 1))):
        x0, x1, y0, y1 = cx - 56, cx + 56, 108, 208
        for i in (1, 2):
            if not ok: xx = x0 + 112 * i / 3; f.line(xx, y0, xx, y1, "slate", 3.4); f.arrow(xx, y1 - 38, xx, y1 - 6, "orange", 4, 12)
            else: yy = y0 + 100 * i / 3; f.line(x0, yy, x1, yy, "slate", 3.4); f.arrow(x0 + 38, yy, x0 + 6, yy, "orange", 4, 12); f.arrow(x1 - 38, yy, x1 - 6, yy, "orange", 4, 12)
        for sx, xx in ((-1, x0), (1, x1)):
            for yy in (y0, y1): f.line(xx, yy, xx + sx * 17, yy, "navy", 5)
            if ok:
                for i in (1, 2): f.line(xx, y0 + 100 * i / 3, xx + sx * 17, y0 + 100 * i / 3, "slate", 3.4)
        for A, B_ in (((x0, y0), (x1, y0)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1))): f.line(*A, *B_, "navy", 5)
        f.line(x0, y1, x1, y1, "teal" if ok else "red", 8)
        for xx in (x0, x1):
            for yy in (y0, y1): f.rect(xx - 8, yy - 8, 16, 16, "navy")
        f.t(cx, 234, ("外周の梁に掛かる", "外周の梁に掛けない")[ok], 15.5, ("red", "teald")[ok], True)
    f.arrow(p.cx - 11, 158, p.cx + 12, 158, "slate", 4, 13); f.t(p.cx, 82, "平面図", 15.5, "slate")
    p = ps[2]; x = p.cx; f.rect(x - 12, 100, 24, 72, WOOD, "#8a6a3a", 2); f.poly(box(x, 208, 52, 72), CONC, "slate", 2.2); f.line(x, 82, x, 254, "red", 1.5, "9 4"); f.t(x + 22, 126, "壁", 16.5, "#8a6a3a", True, "l"); f.t(x + 32, 192, "梁", 16.5, "navy", True, "l"); f.t(x - 8, 88, "芯", 16, "red", True, "r")
    p = ps[3]; x = p.cx - 14; f.rect(x - 38, y - 38, 76, 76, STEEL, "navy", 2.4, 6); f.rect(x - 27, y - 27, 54, 54, "white", "navy", 2.2, 3); f.rect(x + 38, y - 38, 48, 11, "slate"); f.load(x + 70, y - 38, 44); f.moment(x, y, 16, True, None, TC, 3.6, start=-200); f.t(p.cx, 246, "ねじりを受けきる", 16, "teald", True)
    for p, s in zip(ps, ("床をつないで一体にする", "外周の梁の負担を減らす", "横ずれを 0 にする", "角形鋼管を使う")): f.t(p.cx, 290, s, 17, "navy", True, maxw=p.w - 4)
    F.append(f)


def f14():
    f = Fig("njr14_machigai", 470, "ずれは断面図で見ます。庇の曲げは、梁にとってはねじりです。")
    ps = f.panels(["ずれ e を見る向き", "庇の曲げは梁の何になるか", "横座屈との違い"], "nnn", size=19)
    for p in ps[:2]: f.cross(p.x0 + 18, 86, 7)
    for p in ps[:2]: f.check(p.x0 + 18, 252, 9)
    for p in ps: f.line(p.x0 + 6, 232, p.x1 - 6, 232, "line", 1.3)
    p = ps[0]; X0, X1 = p.x0 + 50, p.x1 - 40; y = 142; xm = (X0 + X1) / 2; f.beam(X0, X1, y, 6); f.support("pin", X0, y + 3, s=.8); f.support("roller", X1, y + 3, s=.8); f.load(xm + 44, y - 3, 34); f.line(xm, y - 34, xm, y + 34, "slate", 1.3, "5 4"); f.arrow(xm, y + 24, xm + 44, y + 24, "slate", 1.6, 7, both=True)
    f.t(p.cx, 208, "長さ方向のずれ：ねじりは出ない", 15.5, "slate", maxw=p.w - 6); x, y = p.cx - 16, 340; f.poly(box(x, y, 60, 72), CONC, "slate", 2.2); f.rect(x + 30, y - 36, 40, 14, CONC2, "slate", 2); f.load(x + 56, y - 36, 34); f.line(x, 268, x, y + 54, "slate", 1.3, "5 4"); f.line(x + 56, y - 20, x + 56, y + 54, "slate", 1.3, "5 4"); f.arrow(x, y + 48, x + 56, y + 48, "slate", 1.6, 8, both=True); f.t(x + 68, y + 48, "e", 17, "slate", True, "l")
    f.t(p.x0 + 34, 252, "断面の横ずれ", 16, "teald", True, "l") if 0 else f.t(x - 40, y, "断面図", 15.5, "slate", a="r")
    p = ps[1]; X0, X1 = p.x0 + 60, p.x1 - 46; y = 132; f.beam(X0, X1, y, 6); [f.rect(v - 8, y - 42, 16, 84, CONC2, "slate", 2) for v in (X0 - 11, X1 + 11)]; f.udl(X0 + 30, X1 - 30, y - 3, 20); f.moment(X0, y, 24, False, None, "red", 3.6, start=35); f.moment(X1, y, 24, True, None, "red", 3.6, start=-215); f.t(p.cx, 208, "梁の端の曲げに足してしまう", 15.5, "slate")
    x, y = p.cx - 44, 330; f.rect(x, y - 36, 128, 14, CONC2, "slate", 2); f.poly(box(x, y, 52, 72), CONC, "slate", 2.2); f.load(x + 84, y - 36, 34); f.moment(x, y + 2, 17, True, None, TC, 4, start=-200); f.t(x + 42, y + 14, "軸まわりに回す", 16, TC, True, "l")
    p = ps[2]
    for y, tb in ((148, 1), (330, 0)):
        x = p.cx - 40; f.poly(hpts(x, y, 88, 56, 7, 9), "none", "slate", 1.6, dash="5 4"); q = rot(hpts(x, y, 88, 56, 7, 9), x, y, 16, 24 if tb else 0, 4 if tb else 0); f.poly(q, STEEL, "navy", 2.2)
        if tb: f.load(x, y - 44, 30); f.t(x + 78, y - 12, "芯に載っても", 15.5, "slate", a="l", maxw=108); f.t(x + 78, y + 12, "横へ逃げる", 16, "red", True, "l")
        else: k = rot(box(x + 45, y - 40, 34, 8), x, y, 16); f.poly(k, "slate", None); f.load(k[1][0] - 8, k[1][1] - 2, 32); f.t(x + 74, y - 4, "ずれて載る", 15.5, "slate", a="l"); f.t(x + 74, y + 20, "から回る", 15.5, "slate", a="l")
    f.t(p.cx, 208 + 8, "横座屈", 17, "red", True) ; f.t(p.cx, 392, "ねじり", 17, TC, True); f.t(ps[0].cx, 392 + 14, "", 15) if 0 else None
    F.append(f)


def f15():
    f = Fig("njr15_mondai", 334); a, b = f.panels(["練習問題：断面図", "練習問題：横から見た図"], "oo", [0.8, 1], bottom=334)
    x, y = a.cx - 40, 208; f.poly(box(x, y, 80, 104), CONC, "slate", 2.4); f.rect(x + 40, y - 52, 66, 20, CONC2, "slate", 2.2); dot(f, x, y); f.load(x + 84, y - 52, 50, "40 kN"); f.line(x, y + 6, x, 306, "slate", 1.2, "5 4"); f.dim(x, x + 84, 296, "0.3 m", ext=y - 26)
    X0, X1, y = b.x0 + 82, b.x1 - 82, 194; f.rect(X0, y - 20, X1 - X0, 40, CONC, "slate", 2.2)
    for x in (X0, X1): f.rect(x - (30 if x == X0 else 0), 92, 30, 190, CONC2, "slate", 2.2)
    f.load(b.cx, y - 20, 48, "40 kN"); f.dim(X0, b.cx, 262, "3 m", ext=y + 26); f.dim(b.cx, X1, 262, "3 m", ext=y + 26); f.t(b.cx, 306, "両端は、柱が回転を止める", 16.5, "slate"); F.append(f)


def f16():
    f = Fig("njr16_kaitou", 484, "梁に加わるねじりは 12 kN・m、両端では 6 kN・m ずつになります。", "荷重が奥側にずれている場合の図です。T図は、例題1と同じく左側を＋としました。")
    bm = Beam(6, [(0, "pin"), (6, "roller")], [("P", 3, 12)]).solve(); X0, X1 = 226, 706; s = (X1 - X0) / 6; p = P3(f, X0, 172, s); h, d = .3, .3
    p.box(2.7, 3.3, d - .16, d, -1.7, -h, ("#dfe8ed", "#f1f5f8", CONC2)); p.ring(-0.42, 0.55, True, a0=-150, c="teal"); p.box(0, 6, -d, d, -h, h); p.ring(6.42, 0.55, True, a0=-150, c="teal"); p.ring(3, 0.62, False, a0=-195, span=225)
    x, y = p.p(3, d, -1.45); f.load(x, y, 46, "40 kN"); f.t(x + 44, y - 6, "受け材", 16, "slate", a="l")
    f.t(X0 + 20, 82, "T ＝ 40 × 0.3 ＝ 12 kN・m", 18, TC, True, "l"); f.t(140, 246, "6 kN・m", 17, "teald", True); f.t(140, 270, "柱が止める", 15.5, "slate"); f.t(792, 246, "6 kN・m", 17, "teald", True); f.t(792, 270, "柱が止める", 15.5, "slate")
    X = tdiag(f, bm, X0, X1, 322, 48); f.line(X(3), 226, X(3), 370, "slate", 1.3, "5 5"); f.t(X(1.5), 298, "＋6", 19, TC, True); f.t(X(4.5), 346, "−6", 19, TC, True); f.t(X1 + 26, 310, "段差は", 16.5, TC, a="l"); f.t(X1 + 26, 334, "12 kN・m", 16.5, TC, a="l"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13, f14, f15, f16): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
