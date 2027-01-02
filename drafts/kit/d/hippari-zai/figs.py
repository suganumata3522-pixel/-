# -*- coding: utf-8 -*-
"""引張材の設計 — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *; from ks import *
from mech import Frame
F = []
WC, GP, GREY = "#b24d0c", "#a5dccf", "#d5dbe1"      # 注意の文字 / ガセット / 力が届かない部分


class Fig(Fig):
    """数式の = と × の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("×", "\\,×\\,").replace("=", "\\,=\\,").replace("≒", "\\,≒\\,").replace("≦", "\\,≦\\,"), *a, **k)


def hatchbox(f, x, y, w, h, c="red", fill="#fbe3dc", d=9):
    """取り除く部分（斜線）"""
    f.rect(x, y, w, h, fill, None); k = d
    while k < w + h: f.line(x + max(0, k - h), y + min(h, k), x + min(w, k), y + max(0, k - w), c, 1.3); k += d
    f.rect(x, y, w, h, "none", c, 1.8)


def ell(f, x, y, A, B, t, **k): angsec(f, x, y, A, B, t, **k)


def warren():
    """平行弦トラス（斜材は交互）。単位荷重で解く"""
    fr = Frame(); n = 4
    for i in range(n + 1): fr.node(f"b{i}", i, 0)
    for i in range(n): fr.node(f"t{i}", i + .5, .8)
    m = lambda a, b: fr.member(a + b, a, b, EI=1e-4, EA=1e3, hinge_i=True, hinge_j=True)
    [m(f"b{i}", f"b{i+1}") for i in range(n)]; [m(f"t{i}", f"t{i+1}") for i in range(n - 1)]
    for i in range(n): m(f"b{i}", f"t{i}"); m(f"t{i}", f"b{i+1}")
    fr.support("b0", "pin").support(f"b{n}", "roller"); [fr.nodal(f"t{i}", fy=-1) for i in range(n)]
    return fr, fr.solve()


def f01():
    f = Fig("hpz01_toha", 580, "引張材は、引っ張られる部材です。緑の部材がそれに当たります。", "ブレースは、横の力の向きが逆になると、押される側に変わります。")
    top = f.panels(["ブレース", "トラスの下側の材"], ["n", "n"], bottom=242, size=19.5); bot = f.panels(["つり材", "タイバー"], ["n", "n"], y=252, size=19.5)
    G = "teal"
    a, b = top; x0, x1, y0, y1 = a.cx - 105, a.cx + 105, 214, 92; f.mem((x0, y0), (x0, y1), 6); f.mem((x1, y0), (x1, y1), 6); f.mem((x0, y1), (x1, y1), 6); f.mem((x0, y0), (x1, y1), 7, G); [f.node(x, y, 5.5) for x in (x0, x1) for y in (y0, y1)]; f.hload(x0 - 8, y1, 46, None); f.t(x0 - 34, y1 - 20, "横の力", 16.5, WC, True); f.line(x0 - 26, y0 + 9, x1 + 26, y0 + 9, "slate", 2); f.t(x1 - 70, y1 + 76, "引張", 17, "teald", True)
    fr, r = warren(); s = 88; ox, oy = b.cx - 2 * s, 196; v = f.frame(fr, ox, oy, s)
    for k, m in fr.members.items(): N = r.info[k]["N"][0]; f.mem(v.pt(m["i"]), v.pt(m["j"]), 7 if N > .01 and k[0] == "b" and k[2] == "b" else 5.5, G if N > .01 else "navy")
    [f.node(*v.pt(n), 5) for n in fr.nodes]; v.supports(s=0.8); [f.load(v.pt(f"t{i}")[0], v.pt(f"t{i}")[1] - 6, 26, None, w=3.6) for i in range(4)]; f.t(b.cx, 223, "下側の材が引張", 16.5, "teald", True)
    c, d = bot; X = c.cx - 96; f.rect(X - 22, 318, 22, 168, CONC, "navy", 2); f.mem((X, 444), (X + 200, 444), 8); f.mem((X, 340), (X + 168, 440), 6, G); f.node(X + 2, 340, 5); f.node(X + 168, 441, 5); f.node(X + 2, 444, 5); [f.load(X + k, 478, 26, None, w=3.4) for k in (40, 90, 140, 190)]; f.t(X + 104, 366, "引張", 17, "teald", True, "l"); f.t(X + 214, 444, "ひさし", 16.5, "navy", a="l")
    p, q, t = (d.cx - 130, 456), (d.cx + 130, 456), (d.cx, 356); f.mem(p, t, 7); f.mem(t, q, 7); f.mem(p, q, 6, G); [f.node(*z, 5.5) for z in (p, q, t)]; f.support("pin", p[0], p[1] + 4, s=0.8); f.support("roller", q[0], q[1] + 4, s=0.8)
    for k in (-1, 1): [f.load(d.cx + k * u, 356 + 100 * u / 130 - 7, 24, None, w=3.4) for u in (44, 88)]
    f.load(d.cx, 350, 26, None, w=3.4); f.t(d.cx, 438, "引張", 17, "teald", True); F.append(f)


def f02():
    f = Fig("hpz02_chigai", 510, "引張材は、引っ張られてもまっすぐです。断面積で強さが決まります。", "圧縮材は、細長いと横に曲がります。この現象を座屈といいます。")
    a, b = f.panels(["引張材：ひもを引く", "圧縮材：細い棒を押す"], ["t", "r"]); x0, x1 = a.x0 + 86, a.x1 - 86
    f.curve([(x0 + (x1 - x0) * k / 40, 112 + 16 * math.sin(math.pi * k / 40)) for k in range(41)], "#9fb0c2", 3, "7 5"); f.line(x0, 158, x1, 158, "teal", 7); f.arrow(x0 - 8, 158, x0 - 58, 158, "orange", 5, 14); f.arrow(x1 + 8, 158, x1 + 58, 158, "orange", 5, 14); f.t(a.cx, 190, "まっすぐになる", 18, "teald", True)
    X0, X1 = b.x0 + 86, b.x1 - 86; f.line(X0, 112, X1, 112, "#9fb0c2", 3, "7 5"); f.curve([(X0 + 6 + (X1 - X0 - 12) * k / 40, 158 - 34 * math.sin(math.pi * k / 40)) for k in range(41)], "purple", 7); f.arrow(X0 - 56, 158, X0 - 2, 158, "orange", 5, 14); f.arrow(X1 + 56, 158, X1 + 2, 158, "orange", 5, 14); f.t(b.cx, 190, "横に曲がる（座屈）", 18, "purple", True)
    f.line(a.x0 + 30, 216, a.x1 - 30, 216, "line", 1.6); f.line(b.x0 + 30, 216, b.x1 - 30, 216, "line", 1.6); y = 284; r = 22; S = math.pi * r * r
    f.rect(a.cx - 148, y - S / 76 / 2, 76, S / 76, STEEL, "navy", 2.2); f.circle(a.cx, y, r, STEEL, "navy", 2.2); ell(f, a.cx + 84, y + 34, 68, 68, 12.1); f.t(a.cx, 346, "同じ断面積なら、形が違っても", 17, "navy", True); f.t(a.cx, 372, "受けられる力は同じ", 17, "navy", True); f.t(a.cx, 400, "平鋼・丸鋼・山形鋼の切り口", 15.5, "slate")
    f.circle(b.cx - 92, y, r, STEEL, "navy", 2.2); R = 40; ri = math.sqrt(R * R - r * r); f.circle(b.cx + 84, y, R, STEEL, "navy", 2.2); f.circle(b.cx + 84, y, ri, "white", "navy", 2.2); f.arrow(b.cx - 54, y, b.cx + 26, y, "slate", 3.4, 11); f.t(b.cx, 346, "同じ断面積でも、広がった形のほうが", 17, "navy", True); f.t(b.cx, 372, "大きな力を受けられる", 17, "navy", True); f.t(b.cx, 400, "丸鋼と、鋼管の切り口", 15.5, "slate"); F.append(f)


def f03():
    f = Fig("hpz03_nagare", 470, None); y = f.steps(("すること", "中身"), [("引張力を求める", "ふだんの力（長期）と、地震や風のときの力（短期）に分ける"), ("必要な断面積を出す", "引張力 ÷ 許容引張応力度（1 mm²あたりに受けてよい力）"), ("部材を仮に選ぶ", "山形鋼・平鋼・丸鋼などから、少し大きめを選ぶ"), ("有効断面積を求める", "ボルトの孔と、力が届きにくい部分を引く"), ("応力度を比べる", "引張力 ÷ 有効断面積 ≦ 許容引張応力度"), ("接合部と伸びを見る", "ボルトの本数、板の厚さ、伸びとたるみを確かめる")]); f.h = y + 2; F.append(f)


def flow(y0, x, a, B):
    """半径 a の孔をよける力の線。y0=遠くでの高さ（孔の中心から）、B=板の半幅"""
    if y0 == 0: return 0
    lo, hi = abs(y0), abs(y0) + a + 1
    for _ in range(50):
        m = (lo + hi) / 2
        if m * (1 - a * a / (x * x + m * m)) < abs(y0): lo = m
        else: hi = m
    return math.copysign(abs(y0) + (lo - abs(y0)) * (1 - (y0 / B)**2), y0)


def f04():
    f = Fig("hpz04_ana", 510, "孔の所では、残った断面だけで同じ力を受けます。", "平鋼（平らな鋼の板）100×12 mm に、M20 用の孔（直径 22 mm）が1つある例です。")
    a, b = f.panels(["正面から見た、力の流れ", "孔の位置の切り口"], ["n", "n"], [1.25, 1]); s = 2.1; B = 50 * s; x0, x1, cy = a.x0 + 62, a.x1 - 62, 206; cx = (x0 + x1) / 2; f.rect(x0, cy - B, x1 - x0, 2 * B, "#eaf6f2", "navy", 2.4); R = 11 * s
    for k in (-44, -34, -24, -14.5, -6, 6, 14.5, 24, 34, 44): f.curve([(x0 + (x1 - x0) * i / 60, cy + flow(k * s, x0 + (x1 - x0) * i / 60 - cx, R * 1.06, B)) for i in range(61)], "teal", 2.2)
    f.circle(cx, cy, R, "white", "navy", 2.4); f.line(cx, cy - B - 16, cx, cy - R, "red", 2.4, "7 4"); f.line(cx, cy + R, cx, cy + B + 16, "red", 2.4, "7 4"); f.t(cx, cy - B - 28, "ここで切る", 17, "red", True); f.arrow(x0 - 8, cy, x0 - 52, cy, "orange", 5.5, 15); f.arrow(x1 + 8, cy, x1 + 52, cy, "orange", 5.5, 15); f.t(a.cx, cy + B + 42, "孔のわきで、力の線が混み合う", 17.5, "teald", True)
    X = b.cx - 50; S = 2.1; yy = cy - B; t = 12 * S; f.rect(X, yy, t, 39 * S, GP, "teald", 2.4); hatchbox(f, X, yy + 39 * S, t, 22 * S); f.rect(X, yy + 61 * S, t, 39 * S, GP, "teald", 2.4); f.vdim(X - 24, yy, yy + 100 * S, "100", "navy", 17, "l"); f.line(X + t + 4, yy + 39 * S, X + t + 34, yy + 39 * S, "red", 1.4); f.line(X + t + 4, yy + 61 * S, X + t + 34, yy + 61 * S, "red", 1.4); f.vdim(X + t + 24, yy + 39 * S, yy + 61 * S, "22（孔）", "red", 17, "r"); f.dim(X, X + t, yy + 100 * S + 18, "12", "navy", 17); f.t(X + t + 22, yy + 20 * S, "残る断面", 17, "teald", True, "l"); f.t(X + t + 22, yy + 80 * S, "残る断面", 17, "teald", True, "l")
    f.eq(b.cx, cy + B + 66, r"(100-22)×12=936\,mm^2", 21, "teald"); F.append(f)


def f05():
    f = Fig("hpz05_chidori", 500, "孔が互い違いに並ぶときは、2つの孔を両方引けば、安全側です。", "板の幅 150 mm、厚さ 12 mm、孔 22 mm の例です。互い違いの並びを、千鳥（ちどり）といいます。")
    ps = f.panels(["まっすぐ切る：孔1つ", "斜めにつなぐ：孔2つ"], ["n", "t"]); s = 1.22; H = 150 * s
    for k, p in enumerate(ps):
        x0, x1, y = p.x0 + 56, p.x1 - 56, 92; f.rect(x0, y, x1 - x0, H, STEEL, "navy", 2.4); R = 11 * s; ya, yb = y + 40 * s, y + 110 * s; xa = [p.cx - 92, p.cx, p.cx + 92]; xb = [p.cx - 46, p.cx + 46]
        for x in xa: f.circle(x, ya, R, "white", "navy", 2.2)
        for x in xb: f.circle(x, yb, R, "white", "navy", 2.2)
        f.arrow(x0 - 6, y + H / 2, x0 - 48, y + H / 2, "orange", 5, 14); f.arrow(x1 + 6, y + H / 2, x1 + 48, y + H / 2, "orange", 5, 14); X = xa[2]; c = "red"
        if k == 0: f.line(X, y - 10, X, ya - R, c, 3); f.line(X, ya + R, X, y + H + 10, c, 3)
        else: d = math.hypot(xb[1] - X, yb - ya); ux, uy = (xb[1] - X) / d, (yb - ya) / d; f.line(X, y - 10, X, ya - R, c, 3); f.line(X + ux * R, ya + uy * R, xb[1] - ux * R, yb - uy * R, c, 3); f.line(xb[1], yb + R, xb[1], y + H + 10, c, 3)
        f.t(p.cx, 326, ("(150 − 22) × 12 ＝ 1,536 mm²", "(150 − 2 × 22) × 12 ＝ 1,272 mm²")[k], 19.5, ("navy", "teald")[k], True); f.t(p.cx, 374, ("斜めに切れる場合を見落とす", "小さいほうの値で設計する")[k], 17.5, ("red", "teald")[k], True)
    F.append(f)


def outleg(f, x0, x1, yb, h, tl, nb, pb, e, gx0, gt, sw=2.2, cutr=True):
    """突出脚を正面から見た図。yb=角（下の面）の高さ、h=脚の長さ、tl=留めた脚の厚さ、gx0=ガセットの左端、gt=ガセットの厚さ。戻り値=ボルトの x"""
    f.rect(x0, yb - h, x1 - x0, h, STEEL, None); f.line(x0, yb, x0, yb - h, "navy", sw); f.line(x0, yb - h, x1, yb - h, "navy", sw); f.line(x0, yb, x1, yb, "navy", sw); f.line(x0, yb - tl, x1, yb - tl, "navy", 1.4)
    if cutr: zig(f, x1, yb - h, yb, "navy", 2, 5)
    xs = [x0 + e + pb * i for i in range(nb)]; f.rect(gx0, yb, xs[-1] + e - gx0, gt, GP, "teald", sw); return xs


def f06():
    f = Fig("hpz06_tosshutsu", 520, "片側の脚だけを留めると、突出脚の先には力が届きにくくなります。", "L形の断面の鋼材を、山形鋼（アングル）といいます。右は、力の広がりを表す概念図です。")
    a, b = f.panels(["切り口", "突出脚を正面から見る"], ["n", "n"], [1, 1.45]); s = 2.1; x, y = a.cx - 66, 300; f.rect(x - 34, y, 75 * s + 50, 9 * s, GP, "teald", 2.2); ell(f, x, y, 75 * s, 75 * s, 6 * s); bolt(f, x + 40 * s, y - 6 * s, y + 9 * s, 16 * s * 0.8)
    f.t(x + 26, 126, "突出脚", 18, "red", True, "l"); f.leader(x + 24, 132, x + 15, 160, "red"); f.t(x + 30, 196, "留めた脚", 18, "navy", True, "l"); f.leader(x + 66, 208, x + 44, y - 8); f.t(a.cx, 368, "ガセットプレート", 17, "teald", True); f.leader(a.cx - 46, 357, x - 12, y + 16, "teald"); f.t(a.cx + 92, 246, "ボルト", 17, "navy", True); f.leader(a.cx + 84, 257, x + 40 * s + 12, y - 24)
    X0, X1, h = b.x0 + 66, b.x1 - 58, 75 * s; xs = outleg(f, X0, X1, y, h, 6 * s, 3, 66, 40, X0 - 46, 9 * s)
    S = lambda t: max(0, min(1, t))**2 * (3 - 2 * max(0, min(1, t))); L = lambda xx, top, w: [(u, y - 13 - (top * h - 13) * S((u - xx) / w)) for u in [xx + (X1 - 6 - xx) * k / 60 for k in range(61)]]
    f.rect(X0, y - h, X1 - X0, h - 12.6, "#e6f4f0", None); tp = L(xs[0], .95, 292); f.poly([(X0, y - 12.6), (X0, y - h), (X1 - 6, y - h)] + tp[::-1], "#c6ced7", None); zig(f, X1, y - h, y, "navy", 2, 5); f.line(X0, y - 12.6, X0, y - h, "navy", 2.2); f.line(X0, y - h, X1, y - h, "navy", 2.2); f.line(X0, y - 12.6, X1, y - 12.6, "navy", 1.4)
    for xx, w, tops in zip(xs, (292, 200, 110), ((.72, .83, .95), (.41, .51, .61), (.14, .22, .31))): [f.curve(L(xx, t, w), "teal", 2) for t in tops]
    [bolt(f, xx, y - 12.6, y + 9 * s, 15) for xx in xs]
    f.arrow(X0 - 50, y + 9, X0 - 96, y + 9, "orange", 5, 14); f.arrow(X1 + 8, y - h * .36, X1 + 54, y - h * .36, "orange", 5, 14); f.t(X0 + 74, y - h + 34, "力が届かない", 17.5, "navy", True)
    f.line(xs[2], y - h - 20, xs[2], y - 14, "red", 2.6, "7 4"); f.t(xs[2], y - h - 32, "ここで確かめる", 17, "red", True); f.t(b.cx, 368, "離れるにつれて、全体に力が広がる", 17, "teald", True); F.append(f)


def f07():
    f = Fig("hpz07_hikizan", 560, "有効断面積は、全体の 864 mm² から 549 mm² まで減ります。", "L-75×75×6（脚の長さ 75 mm、厚さ 6 mm）を、M16（孔 18 mm）で片側だけ留める例です。角の丸みは省きました。")
    ps = f.panels(["① 全体の断面積", "② 孔を引く", "③ 突出脚の半分も引く"], ["n", "o", "r"], size=19.5); s = 2.35
    for k, p in enumerate(ps):
        x, y = p.cx - 84, 288; f.rect(x - 14, y, 75 * s + 28, 9 * s, "#eef5f3", "#9cc9bd", 1.6); ell(f, x, y, 75 * s, 75 * s, 6 * s, fill=GP, c="teald")
        if k >= 1: hatchbox(f, x + 31 * s, y - 6 * s, 18 * s, 6 * s, d=7); f.t(x + 40 * s, y - 32, "18×6", 17, "red", True); f.line(x + 40 * s, y - 22, x + 40 * s, y - 15, "red", 1.6)
        if k == 2: hatchbox(f, x, y - 75 * s, 6 * s, 34.5 * s, d=8); f.t(x + 26, y - 58 * s, "69×6 の半分", 17, "red", True, "l")
        if k == 0: f.vdim(x - 20, y - 75 * s, y, "75", "navy", 16.5, "l"); f.t(x + 26, y - 40 * s, "69×6", 17, "teald", True, "l"); f.t(x + 40 * s, y - 32, "75×6", 17, "teald", True)
        f.eq(p.cx, 348, (r"75×6\,+\,69×6", r"864\,-\,18×6", r"756\,-\,69×6÷2")[k], 19, "slate", b=False); f.eq(p.cx, 392, (r"864\,mm^2", r"756\,mm^2", r"549\,mm^2")[k], 23, ("navy", WC, "red")[k]); f.t(p.cx, 434, ("もとの 100 %", "88 %", "64 %")[k], 18, "navy", True)
    F.append(f)


def f08():
    f = Fig("hpz08_henshin", 500, "1本だけ添えると、力の線がずれて、曲げが加わります。", "切り口の重心（図心）を通る線を、部材の軸線といいます。図は、ずれを大きく描いています。")
    a, b = f.panels(["片側に1本", "両側に1本ずつ"], ["r", "t"]); s = 1.0; h = 78
    for k, p in enumerate((a, b)):
        x0, x1, y = p.x0 + 104, p.x1 - 76, 214 if k == 0 else 205; g = 14; xs = [x0 + 26 + 34 * i for i in range(3)]; gx = p.x0 + 52
        f.rect(x0, y - h, x1 - x0, h, STEEL, None); f.line(x0, y, x0, y - h, "navy", 2.2); f.line(x0, y - h, x1, y - h, "navy", 2.2); f.line(x0, y, x1, y, "navy", 2.2); f.line(x0, y - 7, x1, y - 7, "navy", 1.3); zig(f, x1, y - h, y, "navy", 2, 5)
        if k: f.rect(x0, y + g, x1 - x0, h, STEEL, None); f.line(x0, y + g, x0, y + g + h, "navy", 2.2); f.line(x0, y + g + h, x1, y + g + h, "navy", 2.2); f.line(x0, y + g, x1, y + g, "navy", 2.2); f.line(x0, y + g + 7, x1, y + g + 7, "navy", 1.3); zig(f, x1, y + g, y + g + h, "navy", 2, 5)
        f.rect(gx, y, xs[2] + 26 - gx, g, GP, "teald", 2.2); [bolt(f, xx, y - 7, y + g + (7 if k else 0), 10) for xx in xs]; cy = y + g / 2; f.arrow(gx - 4, cy, gx - 46, cy, "orange", 5, 14)
        if k == 0:
            yc = y - 24; f.line(x0 - 18, yc, x1 + 6, yc, "red", 2.2, "9 5"); f.arrow(x1 + 10, yc, x1 + 56, yc, "orange", 5, 14); X = xs[2] + 62; f.line(xs[2] + 30, cy, X + 14, cy, "red", 1.6, "4 4"); f.arrow(X, yc, X, cy, "red", 2.6, 8, both=True); f.t(X + 12, y + 24, "ずれ", 17.5, "red", True, "l"); f.t(x1 - 62, yc - 18, "軸線", 17, "red", True)
        else:
            for yc in (y - 24, y + g + 24): f.line(x0 - 10, yc, x1 + 4, yc, "red", 2, "9 5"); f.arrow(x1 + 8, yc, x1 + 46, yc, "orange", 4, 12)
    ya = 334; X0, X1 = a.x0 + 100, a.x1 - 100; f.curve([(X0 + (X1 - X0) * i / 40, ya + 30 * math.sin(math.pi * i / 40)) for i in range(41)], "navy", 6); f.line(X0, ya, X1, ya, "#9fb0c2", 2, "6 5"); f.t(a.cx, 392, "引っ張ると、弓なりに曲がる", 17.5, "red", True)
    f.line(b.x0 + 100, ya + 8, b.x1 - 100, ya + 8, "navy", 7); f.t(b.cx, 392, "ずれが打ち消し合い、まっすぐ", 17.5, "teald", True); F.append(f)


def f09():
    f = Fig("hpz09_rei", 540, "床をつる部材に、いつも 70 kN の引張力がかかる例です。", "つり材は L-75×75×6。両端を、M16 の高力ボルト3本で、ガセットプレートに留めます。")
    a, b = f.panels(["全体", "端の納まり"], ["n", "n"], [1, 1.1]); x = a.cx; f.hsec(x, 104, 62, 50, 6, 8); f.rect(x - 92, 66, 184, 8, CONC, "navy", 1.6); f.rect(x - 7, 135, 14, 34, GP, "teald", 1.8); f.rect(x - 7, 312, 14, 34, GP, "teald", 1.8); f.rect(x - 8, 152, 16, 178, "#bfe3d8", "teald", 2.2); f.hsec(x, 368, 44, 46, 6, 7); f.load(x, 440, 42, None); f.t(x + 18, 420, "70 kN", 18, "orange", True, "l")
    f.t(x + 60, 104, "上の梁", 17.5, "navy", True, "l"); f.t(x + 60, 368, "つられた床の梁", 17.5, "navy", True, "l"); f.t(x + 26, 240, "つり材", 18, "teald", True, "l"); f.vdim(x - 34, 152, 330, "3.0 m", "navy", 17, "l")
    X = b.cx - 36; w = 75 * 1.5; f.rect(X - 26, 76, w + 52, 224, GP, "teald", 2.2); f.rect(X - 60, 64, w + 120, 13, STEEL, "navy", 2); cut(f, X, 112, w, 314, STEEL, "navy", "b"); f.line(X + 9, 112, X + 9, 426, "navy", 1.6); bolts(f, [X + 60], [146, 206, 266], 10); f.t(X + w + 42, 206, "M16 を3本", 17.5, "navy", True, "l"); f.leader(X + w + 38, 206, X + 74, 206); f.t(X + w + 42, 130, "ガセット", 17, "teald", True, "l"); f.t(X + w + 42, 154, "プレート", 17, "teald", True, "l"); f.leader(X + w + 40, 140, X + w + 18, 140, "teald"); f.line(X - 16, 266, X + 46, 266, "red", 2.4, "7 4"); f.line(X + 75, 266, X + w + 16, 266, "red", 2.4, "7 4"); f.t(X + w + 42, 276, "孔を引く位置", 17, "red", True, "l"); f.leader(X + w + 38, 274, X + w + 20, 267, "red"); f.t(X + w + 42, 372, "L-75×75×6", 17.5, "navy", True, "l"); f.leader(X + w + 38, 372, X + w + 2, 372); F.append(f)


def cut(f, x, y, w, h, fill, c, ends, sw=2.2, z=5):
    """端が続く板。ends に含む側（t b l r）だけを破断線にする"""
    f.rect(x, y, w, h, fill, None)
    for k, a in dict(t=(x, y, x + w, y), b=(x, y + h, x + w, y + h), l=(x, y, x, y + h), r=(x + w, y, x + w, y + h)).items():
        if k not in ends: f.line(*a, c, sw, cap="square")
    for k in ends: zigh(f, x, x + w, y if k == "t" else y + h, c, sw, z) if k in "tb" else zig(f, x if k == "l" else x + w, y, y + h, c, sw, z)


def f10():
    f = Fig("hpz10_hikaku", 430, "同じ 70 kN でも、有効断面積で割ると 128 N/mm² まで上がります。", "156 N/mm² は、基準強度 F ＝ 235 N/mm² の鋼材の、長期の許容引張応力度です。")
    f.panels("引張力 70 kN を、3つの断面積で割る", ["n"], divider=False); x0, k = 330, 3.0; yy = [118, 190, 262]
    for v in (0, 50, 100, 150): f.line(x0 + v * k, 296, x0 + v * k, 304, "slate", 1.6); f.t(x0 + v * k, 316, str(v), 15.5, "slate")
    f.t(x0 + 200 * k - 14, 316, "N/mm²", 15.5, "slate", a="r")
    for y, (nm, sub, v, c) in zip(yy, (("全体の断面積", "70,000 ÷ 864", 70000 / 864, "#9ccfc3"), ("孔を引いた断面積", "70,000 ÷ 756", 70000 / 756, "#9ccfc3"), ("有効断面積", "70,000 ÷ 549", 70000 / 549, "teal"))): f.rect(x0, y - 16, v * k, 32, c, None, rx=3); f.t(x0 - 16, y - 11, nm, 17.5, "navy", True, "r"); f.t(x0 - 16, y + 12, sub, 15.5, "slate", a="r"); f.t(x0 + v * k + 10, y, "%.0f" % v, 20, "navy", True, "l")
    f.line(x0, 84, x0, 300, "navy", 2.2); f.line(x0, 300, x0 + 180 * k, 300, "slate", 1.4); X = x0 + 156 * k; f.line(X, 84, X, 300, "red", 3); f.t(X + 12, 104, "上限 156", 18, "red", True, "l"); F.append(f)


def f11():
    f = Fig("hpz11_marukou", 480, "丸鋼は、ねじの谷の分だけ細い、ねじ部で強さが決まります。", "M16（ねじの外径 16 mm、ねじ山の間隔 2 mm）の例です。山形鋼のような、突出脚の低減はありません。")
    f.panels("丸鋼のつり材・タイバー", ["n"], divider=False); s = 3.6; cy, x0, xm, x1 = 156, 70, 372, 590; R = 8 * s; p = 2 * s; ri = (16 - 1.2268 * 2) / 2 * s
    f.rect(x0, cy - R, xm - x0, 2 * R, STEEL, None); f.line(x0, cy - R, xm, cy - R, "navy", 2.4); f.line(x0, cy + R, xm, cy + R, "navy", 2.4); zig(f, x0, cy - R, cy + R, "navy", 2, 5); n = int((x1 - xm) / p); up = [(xm + p * i + (p / 2 if j else 0), cy - (ri if j else R)) for i in range(n) for j in (0, 1)] + [(xm + p * n, cy - R)]; f.poly(up + [(x, 2 * cy - y) for x, y in reversed(up)], STEEL, "navy", 2); xe = xm + p * n
    f.arrow(x0 - 8, cy, x0 - 54, cy, "orange", 5, 14); f.t((x0 + xm) / 2, cy, "軸", 19, "navy", True); f.t((xm + xe) / 2, cy - R - 26, "ねじ部", 19, "red", True); X = xm + p * 22.5; f.line(X, cy - R - 12, X, cy + R + 12, "red", 2.4, "7 4"); f.line(x0 + 84, cy - R - 12, x0 + 84, cy + R + 12, "teal", 2.4, "7 4")
    c1, c2 = (x0 + 84, 290), (X, 290); f.circle(*c1, R, GP, "teald", 2.4); f.circle(*c2, R, "#fbe3dc", "red", 1.6); f.circle(*c2, math.sqrt(157 / math.pi) * s, GP, "teald", 2.2); f.t(c1[0], 340, "軸の断面積", 16.5, "navy"); f.eq(c1[0], 370, r"201\,mm^2", 21, "navy"); f.t(c2[0], 340, "ねじ部の有効断面積", 16.5, "navy"); f.eq(c2[0], 370, r"157\,mm^2", 21, "red"); f.line(c1[0], cy + R + 16, c1[0], 256, "teal", 1.6, "3 4"); f.line(c2[0], cy + R + 16, c2[0], 256, "red", 1.6, "3 4")
    f.rect(662, 112, 250, 224, "#f2f7fa", "line", 1.6, 8); f.t(787, 140, "受けられる引張力（長期）", 16.5, "navy", True, maxw=236); f.eq(787, 184, r"157×156", 20, "slate", b=False); f.eq(787, 226, r"≒24.5\,kN", 25, "teald"); f.t(787, 276, "軸の 201 mm² で計算すると、", 15.5, "slate", maxw=236); f.t(787, 302, "約3割、多く見てしまう", 16.5, "red", True); F.append(f)


def f12():
    f = Fig("hpz12_machigai", 560, "引くのは孔の直径です。突出脚を見て、伸びは全体の断面積で求めます。", "高力ボルトの孔は、ねじの太さより 2 mm 大きくあけるのが基本です。")
    ps = f.panels(["ボルトの太さを引く", "突出脚を忘れる", "伸びも有効断面積で"], ["r", "r", "r"], size=19.5)
    for p in ps: f.rect(p.x0 + 4, 64, p.w - 8, 196, "#fdf1ed", None); f.rect(p.x0 + 4, 268, p.w - 8, 200, "#e9f6f1", None); f.cross(p.x0 + 24, 86); f.check(p.x0 + 24, 292)
    a, b, c = ps
    for y0, ok in ((162, 0), (366, 1)):
        R = 42; f.circle(a.cx, y0 - 12, R, "white", "navy", 2.4); f.circle(a.cx, y0 - 12, R * 16 / 18, BOLT, "navy", 2); w = R if ok else R * 16 / 18; yy = y0 + 46; f.line(a.cx - w, y0 - 12, a.cx - w, yy + 4, "teal" if ok else "red", 1.4); f.line(a.cx + w, y0 - 12, a.cx + w, yy + 4, "teal" if ok else "red", 1.4); f.arrow(a.cx - w, yy, a.cx + w, yy, "teal" if ok else "red", 2.6, 9, both=True); f.t(a.cx, yy + 22, "孔の 18 mm を引く" if ok else "M16 だから 16 mm", 17, "teald" if ok else "red", True); f.t(a.cx + 62, y0 - 40, "孔", 16, "navy", True, "l"); f.leader(a.cx + 60, y0 - 36, a.cx + 32, y0 - 38)
        x, y, s = b.cx - 62, y0 + 44, 1.42; ell(f, x, y, 75 * s, 75 * s, 6 * s * 1.25, fill=GP, c="teald"); hatchbox(f, x + 31 * s, y - 10.6, 18 * s, 10.6, d=6)
        if ok: hatchbox(f, x, y - 75 * s, 10.6, 34.5 * s, d=7)
        f.t(b.cx, y + 24, "549 mm²（半分を無効）" if ok else "756 mm²（孔だけ）", 17, "teald" if ok else "red", True); xa, xb, yc = c.cx - 110, c.cx + 96, y0 - 14; hh = 17
        f.rect(xa, yc - hh, xb - xa, 2 * hh, STEEL if not ok else GP, "navy", 2.2); [f.circle(xx, yc, 6.5, "white", "navy", 1.8) for xx in (xa + 15, xa + 35, xb - 15, xb - 35)]; f.rect(xb + 1, yc - hh, 9, 2 * hh, "#f6c9a8", "orange", 1.6); f.t(c.cx, yc + 38, "孔のない部分が長い" if ok else "伸び", 16, "navy" if ok else "slate", ok); f.t(c.cx, y0 + 68, "864 mm² で割る" if ok else "549 mm² で割る", 17, "teald" if ok else "red", True)
    F.append(f)


def f13():
    f = Fig("hpz13_mondai", 400, None); a, b = f.panels(["問1　平鋼", "問2　山形鋼の片側留め"], ["o", "o"]); s = 1.15; H = 125 * s; x0, x1, y = a.x0 + 82, a.x1 - 76, 112; f.rect(x0, y, x1 - x0, H, STEEL, "navy", 2.4); [f.circle(x0 + 60 + 66 * i, y + H / 2, 11 * s, "white", "navy", 2.2) for i in range(3)]; f.vdim(x0 - 18, y, y + H, "125", "navy", 17, "l"); f.arrow(x1 + 6, y + H / 2, x1 + 54, y + H / 2, "orange", 5, 14); f.t(a.cx, 302, "厚さ 9 mm、M20（孔 22 mm）", 17.5, "navy", True); f.t(a.cx, 336, "有効断面積は？", 18, WC, True)
    S = 2.5; x, yy = b.cx - 92, 268; f.rect(x - 20, yy, 65 * S + 40, 9 * S * .8, "#eef5f3", "#9cc9bd", 1.6); ell(f, x, yy, 65 * S, 65 * S, 6 * S); f.rect(x + 26 * S, yy - 6 * S, 18 * S, 6 * S, "white", "navy", 1.8); f.vdim(x - 18, yy - 65 * S, yy, "65", "navy", 17, "l"); f.t(x + 30, 150, "L-65×65×6", 18, "navy", True, "l"); f.t(x + 30, 178, "M16（孔 18 mm）", 17, "navy", a="l"); f.t(b.cx, 318, "70 kN（長期）を受けられる？", 18, WC, True); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
