# -*- coding: utf-8 -*-
"""荷重の種類 — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *
from mech import Beam
F = []; OT = "#b24d0c"; SNOW = "#e8f2fa"


class Fig(Fig):
    """数式の = と × の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("\\approx ", "≒").replace("×", "\\,×\\,").replace("=", "\\,=\\,").replace("≒", "\\,≒\\,"), *a, **k)


def impact(h, d): return 1 + math.sqrt(1 + 2 * h / d)      # 高さ h から落としたときの倍率（d=静かに載せたときのたわみ）


# ───── 小さな絵 ─────
def shelf(f, x, y, w=56, h=74, c="navy"):
    """本棚。(x, y)=左下"""
    f.rect(x, y - h, w, h, "#f3e3c3", c, 2)
    for i in range(3):
        yy = y - h + h * (i + 1) / 3; f.line(x, yy, x + w, yy, c, 1.6)
        for j in range(5): f.rect(x + 5 + j * (w - 10) / 5, yy - h / 3 * 0.72, (w - 10) / 5 - 2, h / 3 * 0.72 - 1, ("#9fb3c6", "#d9b9a0", "#a9cdbf")[(i + j) % 3])


def snow(f, x1, x2, y, t=16):
    n = 24; f.poly([(x1, y)] + [(x1 + (x2 - x1) * i / n, y - t * (0.82 + 0.18 * math.cos(i * 1.7)) * (0.55 if i in (0, n) else 1)) for i in range(n + 1)] + [(x2, y)], SNOW, "blue", 1.6)


def mini(f, x, y, w, h, n=2, c="navy", lw=5):
    """小さな骨組（正面）。(x, y)=左下。戻り値=各階の y（下から）"""
    ys = [y - h * i / n for i in range(n + 1)]; f.line(x, y, x, y - h, c, lw); f.line(x + w, y, x + w, y - h, c, lw); [f.line(x - lw / 2, v, x + w + lw / 2, v, c, lw) for v in ys[1:]]; return ys


def desk(f, x, y, w=44, h=22, c="slate"): f.line(x, y - h, x + w, y - h, c, 3.4); f.line(x + 5, y, x + 5, y - h, c, 2.6); f.line(x + w - 5, y, x + w - 5, y - h, c, 2.6); f.rect(x + w * 0.42, y - h - 16, 17, 13, GLASS, c, 1.6)


def f01():
    f = Fig("kjs01_toha", 474, "建築基準法施行令が挙げる荷重の種類は、5つです。", "5つを1枚にまとめた図です。実際の計算では、同時に起こる組み合わせを決めて足します。")
    f.panels("建物にかかる5つの荷重", ["n"]); s = 21; gy = 336; ox, oy = 344, gy - 12; ground(f, 150, 790, gy); P = frame_section(f, ox, oy, [6, 6], [3.6, 3.4], s, gl=0.57); top = P(0, 7.0)[1]; L, R = P(-0.25, 0)[0], P(12.25, 0)[0]
    snow(f, L, R, top, 17); [f.load(L + 20 + (R - L - 40) * i / 4, top - 17, 32, None, w=3.6, gap=3) for i in range(5)]; f.t((L + R) / 2, 98, "積雪荷重 S（雪の重さ）", 18, OT, True)
    for i in range(4): y = P(0, 6.6 - i * 1.95)[1]; f.arrow(L - 74, y, L - 6, y, "orange", 4, 12)
    f.t(L - 86, P(0, 6.0)[1], "風圧力 W", 18, OT, True, "r"); f.t(L - 86, P(0, 6.0)[1] + 25, "風が押す・引く力", 15, "slate", a="r")
    for z in (6.9, 3.5): f.arrow(R + 6, P(0, z)[1], R + 74, P(0, z)[1], "orange", 4.6, 13)
    f.t(R + 86, P(0, 6.0)[1], "地震力 K", 18, OT, True, "l"); f.t(R + 86, P(0, 6.0)[1] + 25, "揺れで生じる力", 15, "slate", a="l")
    person(f, P(2, 0)[0], P(0, 0)[1], 40); desk(f, P(3.3, 0)[0], P(0, 0)[1]); shelf(f, P(9.2, 0)[0], P(0, 0)[1], 30, 42); person(f, P(8.2, 0)[0], P(0, 0)[1], 40); person(f, P(4.4, 0)[0], P(0, 3.6)[1], 38); person(f, P(9.6, 0)[0], P(0, 3.6)[1], 38)
    f.leader(R + 80, 286, P(9.9, 0)[0], P(0, 1.0)[1]); f.t(R + 86, 276, "積載荷重 P", 18, OT, True, "l"); f.t(R + 86, 301, "人や家具の重さ", 15, "slate", a="l")
    f.leader(L - 80, 290, L + 5, P(0, 1.0)[1]); f.t(L - 86, 280, "固定荷重 G", 18, OT, True, "r"); f.t(L - 86, 305, "建物そのものの重さ", 15, "slate", a="r"); F.append(f)


def f02():
    f = Fig("kjs02_muki", 428, "重さは鉛直（上下）に、地震・風・土の圧力はおもに水平（横）に働きます。", "風は、屋根や庇（ひさし）を持ち上げる向きにも働きます。")
    a, b, c = f.panels(["鉛直荷重（上下の向き）", "水平荷重（横の向き）", "風の上向きの力"], ["n", "o", "r"], [1, 1.2, 1])
    x, w = a.cx - 76, 152; ground(f, a.x0 + 14, a.x1 - 14, 312); mini(f, x, 312, w, 176); f.udl(x, x + w, 134, 24, "雪・屋根の重さ", size=16.5); f.udl(x + 6, x + w - 6, 222, 22, "人・家具・床の重さ", size=16)
    x, w, gy = b.cx - 58, 116, 238; f.rect(b.x0 + 10, gy, x - b.x0 - 10, 84, SOIL); f.rect(x + w, gy, b.x1 - 10 - x - w, 84, SOIL); f.line(b.x0 + 10, gy, x, gy, "slate", 3); f.line(x + w, gy, b.x1 - 10, gy, "slate", 3); mini(f, x, gy, w, 128); f.line(x, gy, x, gy + 78, "navy", 7); f.line(x + w, gy, x + w, gy + 78, "navy", 7); f.line(x - 3, gy + 78, x + w + 3, gy + 78, "navy", 7); f.line(x, gy, x + w, gy, "navy", 5)
    for y in (124, 158, 192, 222): f.arrow(x - 60, y, x - 6, y, "orange", 4, 11)
    f.t(x - 70, 172, "風", 19, OT, True, "r")
    for y in (gy - 128, gy - 64): f.arrow(x + w + 6, y, x + w + 60, y, "orange", 4.4, 12)
    f.t(x + w + 70, (gy - 96), "地震", 19, OT, True, "l")
    for i, L in enumerate((14, 26, 38, 50)): y = gy + 14 + i * 19; f.arrow(x + w + 7 + L, y, x + w + 7, y, "orange", 3, 8); f.arrow(x - 7 - L, y, x - 7, y, "orange", 3, 8)
    f.t(x + w + 64, gy + 52, "土圧", 18, OT, True, "l"); f.t(x + w / 2, gy + 40, "地下室", 16, "slate")
    x, y, w, h = c.cx - 46, 312, 128, 128; ground(f, c.x0 + 10, c.x1 - 10, y); f.rect(x, y - h, w, h, "#f7f3ea", "navy", 2.4); f.rect(x - 10, y - h - 10, w + 20, 10, ED, "navy", 2); f.rect(x + 20, y - 62, 34, 62, "#d8c39a", "navy", 1.6); f.rect(x - 58, y - 76, 58, 8, ED, "navy", 2)
    for i in range(4): q = x + 4 + (w - 8) * i / 3; f.arrow(q, y - h - 14, q, y - h - 52, "orange", 4, 11)
    for q in (x - 44, x - 18): f.arrow(q, y - 28, q, y - 64, "orange", 3.6, 10)
    f.arrow(c.x0 + 6, y - 100, c.x0 + 44, y - 100, "blue", 3, 10); f.t(c.x0 + 24, y - 120, "風", 18, "blue", True); f.t(x + w / 2, y - h - 72, "屋根を持ち上げる力", 16.5, OT, True); F.append(f)


ED = "#9fb3c6"
def static(t): return 1.0
def repeat(t): return 1 + 0.45 * math.sin(2 * math.pi * 4 * t)
def moving(t):
    """長さ 1 の単純梁の上を荷重が通るときの、中央のたわみ（中央に載ったとき＝1）"""
    if not 0 < t < 1: return 0.0
    a = min(t, 1 - t); return a * (3 - 4 * a * a)
def sudden(t, z=0.05):
    """急に載せたとき（減衰つきの1自由度）。最後は 1 に落ち着く"""
    if t < 0: return 0.0
    w = 2 * math.pi * 6; wd = w * math.sqrt(1 - z * z); return 1 - math.exp(-z * w * t) * (math.cos(wd * t) + z / math.sqrt(1 - z * z) * math.sin(wd * t))


def f03():
    f = Fig("kjs03_jikan", 440, "静荷重は時間がたっても変わらず、動荷重は変化したり動いたりします。", "グラフの縦軸は、梁の真ん中のたわみです。実際の荷重の変わり方は、ものによって違います。")
    ps = f.panels(["静荷重", "動荷重：繰り返し", "動荷重：移動", "動荷重：衝撃"], ["t", "o", "o", "o"], size=18.5)
    for i, p in enumerate(ps):
        x1, x2, y = p.x0 + 26, p.x1 - 26, 156; f.beam(x1, x2, y, 6); f.support("pin", x1, y + 3, s=0.72); f.support("roller", x2, y + 3, s=0.72); cx = p.cx; yy = y - 3
        if i == 0: shelf(f, cx - 26, yy, 52, 62)
        if i == 1: f.rect(cx - 34, yy - 40, 68, 40, STEEL, "navy", 2); f.circle(cx, yy - 20, 13, "white", "navy", 2); f.line(cx - 9, yy - 29, cx + 9, yy - 11, "navy", 3); f.line(cx - 9, yy - 11, cx + 9, yy - 29, "navy", 3); [f.path(f"M {cx + d * 44} {yy - 34} q {d * 8} 7 0 14 q {-d * 8} 7 0 14", "red", 2.4) for d in (-1, 1)]; f.t(cx, yy - 58, "機械の振動", 15.5, "slate")
        if i == 2: X = cx - 30; f.poly([(X - 28, yy - 8), (X - 28, yy - 24), (X - 16, yy - 24), (X - 8, yy - 38), (X + 14, yy - 38), (X + 22, yy - 24), (X + 34, yy - 20), (X + 34, yy - 8)], GLASS, "navy", 2); [f.circle(X + d, yy - 7, 7, "white", "navy", 2.6) for d in (-14, 20)]; f.arrow(X + 42, yy - 20, X + 82, yy - 20, "red", 3, 10); f.t(cx, yy - 58, "走る車", 15.5, "slate")
        if i == 3: weight(f, cx, yy - 26, "", 50, 34); f.arrow(cx, yy - 22, cx, yy - 1, "red", 3, 9); f.t(cx + 34, yy - 36, "ドン", 17, "red", True, "l")
        P = axes(f, p.x0 + 34, 322, 142, 84, "時間", "たわみ", (0, 1), (0, 2), size=14.5); fn = (static, repeat, moving, sudden)[i]; T = [k / 300 for k in range(301)]
        pts = [P(t, fn(t)) for t in T] if i < 2 else [P(t, moving((t - 0.12) / 0.76)) for t in T] if i == 2 else [P(t, sudden(t - 0.1)) for t in T]; f.curve(pts, "teal" if i == 0 else "red", 2.8)
        if i == 3: f.line(*P(0, 1), *P(1, 1), "slate", 1.3, "5 4")
    F.append(f)


def f04():
    f = Fig("kjs04_katachi", 420, "荷重のかかり方は、集中・分布・モーメントの3つに分けられます。", "橙の破線は、計算したたわみの形です。実際より大きく描いています。")
    ps = f.panels(["集中荷重（1点）", "分布荷重（広がる）", "モーメント荷重（回す）"], ["n", "n", "n"], size=20); y = 176
    for p, ld, u, e1, e2 in zip(ps, (("P", 3, 10), ("w", 0, 6, 10), ("M", 3, -10)), ("単位：kN", "単位：kN/m", "単位：kN・m"), ("梁の上に立つ柱", "床や雪の重さ", "手すりを横に押す力"), ("機械を置いた所", "壁に当たる風", "突き出した看板")):
        b = Beam(6, [(0, "pin"), (6, "roller")], [ld]).solve(); x0, x1 = p.x0 + 42, p.x1 - 42; f.beam_defl(b, x0, x1, y, 24, w=3)
        if ld[0] == "M": f.line(p.cx, y, p.cx, y - 74, "slate", 6); f.hload(p.cx, y - 70, 44, "押す", size=16.5, gap=5); f.beam(x0, x1, y); [f.support(k, x, y + 3) for k, x in (("pin", x0), ("roller", x1))]; f.moment(p.cx, y, 24, True, None, span=230, start=-170)
        else: f.beam_load(b, x0, x1, y, w_h=36, P_len=56)
        f.t(p.cx, 250, u, 19, OT, True); f.t(p.cx, 284, e1, 16.5, "slate"); f.t(p.cx, 310, e2, 16.5, "slate")
    F.append(f)


def f05():
    f = Fig("kjs05_kumiawase", 446, "いつもかかる G ＋ P が長期、まれな荷重を足したものが短期です。", "一般の区域の場合です（建築基準法施行令第82条の表）。雪・風・地震は、別々に組み合わせます。")
    ps = f.panels(["長期（常時）", "短期（積雪時）", "短期（暴風時）", "短期（地震時）"], ["t", "o", "o", "o"], size=19); gy = 262
    for i, p in enumerate(ps):
        w = 100; x = p.cx - w / 2; f.line(p.x0 + 14, gy, p.x1 - 14, gy, "slate", 3); ys = mini(f, x, gy, w, 128); person(f, x + 30, gy - 2, 38); desk(f, x + 48, gy - 2, 38, 18); person(f, x + 68, ys[1] - 3, 38)
        if i == 1: snow(f, x - 2, x + w + 2, ys[2] - 3, 14); [f.load(x + 10 + 40 * k, ys[2] - 17, 24, None, w=3.6, gap=3) for k in range(3)]
        if i == 2: [f.arrow(x - 46, yy, x - 5, yy, "orange", 4, 11) for yy in (146, 180, 214, 246)]
        if i == 3: [f.arrow(x + w + 4, yy, x + w + 48, yy, "orange", 4.4, 12) for yy in ys[1:]]; f.arrow(p.cx - 34, gy + 14, p.cx + 34, gy + 14, "red", 2.8, 9, both=True)
        ch = ["G", "P"] + [None, "S", "W", "K"][i:i + 1] * (i > 0); n = len(ch); bw, gp = 42, 24; X = p.cx - (n * bw + (n - 1) * gp) / 2
        for k, s in enumerate(ch):
            xx = X + k * (bw + gp); hot = k == 2; f.rect(xx, 290, bw, 38, "#fbe3d2" if hot else "#e6eef5", "orange" if hot else "navy", 2.2, rx=5); f.t(xx + bw / 2, 309, s, 20, OT if hot else "navy", True)
            if k: f.t(xx - gp / 2, 309, "＋", 19, "slate", True)
        f.t(p.cx, 347, ("いつもかかる", "雪が積もったとき", "強い風のとき", "地震のとき")[i], 15.5, "slate")
    F.append(f)


def room(f, x, y, w, h, fix):
    """部屋の断面。fix=True なら建物を、False なら人と物を強調する"""
    A, B = ("navy", "#7f95ab") if fix else ("#c3ced8", "#dfe6ec"); cf, cs = (CONC2, "navy") if fix else ("#f3f5f7", "#b9c5d0"); f.rect(x, y, w, 20, cf, cs, 2); f.rect(x, y - h - 18, w, 18, cf, cs, 2); f.rect(x, y - h, 14, h, cf, cs, 2); f.rect(x + w - 14, y - h, 14, h, cf, cs, 2); f.rect(x + w / 2 - 12, y - h, 24, 20, cf, cs, 2)
    pc = "#c3ced8" if fix else OT; person(f, x + 62, y - 1, 74, pc); person(f, x + 214, y - 1, 74, pc)
    if fix: f.rect(x + 238, y - 66, 40, 66, "none", "#c3ced8", 1.8); f.line(x + 104, y - 32, x + 168, y - 32, "#c3ced8", 4); f.line(x + 110, y, x + 110, y - 32, "#c3ced8", 3); f.line(x + 162, y, x + 162, y - 32, "#c3ced8", 3)
    else: shelf(f, x + 238, y, 40, 66, OT); desk(f, x + 104, y, 64, 32, OT)


def f06():
    f = Fig("kjs06_kotoba", 418, "建物そのものの重さが固定荷重、人や物の重さが積載荷重です。", "2つの合計は、全荷重（TL）と書かれることがあります。")
    a, b = f.panels(["固定荷重（死荷重・DL）", "積載荷重（活荷重・LL）"], ["n", "o"])
    for p, fx, l1, l2 in ((a, True, "柱・梁・床・壁・天井・仕上げ", "dead load（建物に固定された重さ）"), (b, False, "人・家具・本・商品", "live load（人や物など、入れ替わる重さ）")): room(f, p.cx - 150, 232, 300, 112, fx); f.t(p.cx, 282, l1, 18, "navy" if fx else OT, True); f.t(p.cx, 312, l2, 16.5, "slate")
    F.append(f)


def f07():
    f = Fig("kjs07_juuryou", 420, "重量は物の重さ、荷重は建物や部材が受ける力です。", "左の図は、床の真ん中に本棚を置いた場合です。床そのものの重さは省いています。")
    a, b = f.panels(["本棚の重さは、2本の梁に分かれる", "重さを支えなくても、荷重はかかる"], ["n", "n"]); x0, x1, y = a.cx - 128, a.cx + 128, 190
    f.rect(x0 - 16, y, x1 - x0 + 32, 13, CONC2, "navy", 2); [f.hsec(x, y + 13 + 26, 52, 34, 5, 6) for x in (x0, x1)]; shelf(f, a.cx - 30, y, 60, 84); f.arrow(a.cx + 50, y - 78, a.cx + 50, y - 8, "slate", 4.4); f.t(a.cx + 62, y - 60, "重量 約2 kN", 17.5, "navy", True, "l"); f.t(a.cx + 62, y - 36, "（200 kg）", 15.5, "slate", a="l")
    for x in (x0, x1): f.arrow(x, y + 72, x, y + 112, "orange", 4.4, 12); f.t(x, y + 128, "荷重 約1 kN", 17, OT, True)
    f.t(a.cx, y + 34, "床", 15.5, "slate"); f.t(x0 + 32, y + 40, "梁", 15.5, "slate"); f.t(x1 - 32, y + 40, "梁", 15.5, "slate")
    x, gy = b.cx - 6, 292; ground(f, b.x0 + 24, b.x1 - 24, gy); f.rect(x, gy - 176, 26, 176, CONC2, "navy", 2.2); [f.line(x + 26, gy - z, x + 120, gy - z, "navy", 7) for z in (96, 172)]; f.line(x + 118, gy, x + 118, gy - 176, "navy", 7)
    for i in range(6): f.arrow(x - 92, gy - 164 + i * 30, x - 6, gy - 164 + i * 30, "orange", 4, 12)
    f.t(x - 104, gy - 106, "風", 20, OT, True, "r"); f.t(x - 104, gy - 78, "（荷重）", 15.5, "slate", a="r"); f.t(x + 13, gy + 26, "壁", 16, "slate"); F.append(f)


def f08():
    f = Fig("kjs08_shougeki", 442, "同じ重さでも、急に載せると力は最大2倍、落とすとさらに大きくなります。", "弾性の範囲で、エネルギーの損失を無視した計算です。たわみは大きく描いています。")
    ps = f.panels(["ゆっくり載せる", "すぐ上で急に放す", "10 mm の高さから落とす"], ["t", "o", "r"]); k = 8; y = 196; d = 2.0
    for p, m, lab, mul in zip(ps, (1.0, impact(0, d), impact(10, d)), ("2 mm", "最大 4 mm", "最大 約8.6 mm"), ("力は 1倍", "力は 最大2倍", "力は 最大 約4.3倍")):
        x0, x1 = p.x0 + 34, p.x1 - 34; b = Beam(4, [(0, "pin"), (4, "roller")], [("P", 2, 1)]).solve(); g = max(-v for v in b.v); w = d * m * k; X = lambda t: x0 + (x1 - x0) * t / 4
        [f.line(u, y, v, y, "#b9c5d0", 5) for u, v in ([(x0, x1)] if p is ps[2] else [(x0, p.cx - 30), (p.cx + 30, x1)])]; f.curve([(X(a), y - v / g * w) for a, v in zip(b.x, b.v)], "navy", 6); f.support("pin", x0, y + 3, s=0.85); f.support("roller", x1, y + 3, s=0.85); weight(f, p.cx, y + w - 3, "W", 52, 38)
        if p is ps[2]: q = y - 10 * k; f.poly([(p.cx - 26, q), (p.cx - 18.7, q - 38), (p.cx + 18.7, q - 38), (p.cx + 26, q)], "none", "orange", 1.8, dash="5 4"); f.vdim(p.cx + 46, q, y, "10 mm", ext=p.cx + 20, size=16.5)
        if p is ps[1]: q = y - 3; f.poly([(p.cx - 26, q), (p.cx - 18.7, q - 38), (p.cx + 18.7, q - 38), (p.cx + 26, q)], "none", "orange", 1.8, dash="5 4")
        if p is ps[2]: f.arrow(p.cx - 44, y - 78, p.cx - 44, y - 12, "red", 3, 10)
        f.line(p.cx, y + w, p.cx, y + w + 12, "red", 1.4); f.t(p.cx, 288, "たわみ " + lab, 17, "red", True); f.t(p.cx, 326, mul, 20, "teald" if m == 1 else "red", True)
    F.append(f)


def f09():
    f = Fig("kjs09_bairitsu", 424, "高さ 0 で急に放しても、力は最大2倍です。高いほど倍率は大きくなります。", "ゆっくり載せたときのたわみ δ が 2 mm の場合のグラフです。"); a, b = f.panels(["落とす高さと、力の倍率", "倍率の式"], ["n", "t"], [1.5, 1])
    f.t(a.x0 + 277, 326, "落とす高さ h〔mm〕", 16.5, "slate", True); P = axes(f, a.x0 + 72, 284, 410, 168, "", "倍率", (0, 20), (0, 6), xt=[(0, "0"), (5, "5"), (10, "10"), (15, "15"), (20, "20")], yt=[(1, "1"), (2, "2"), (4, "4"), (6, "6")]); f.line(*P(0, 1), *P(20, 1), "teal", 1.8, "6 5"); f.t(P(10.6, 0)[0], P(0, 1)[1] - 13, "ゆっくり載せたとき（1倍）", 15.5, "teald", True, "l")
    f.curve([P(i / 5, impact(i / 5, 2)) for i in range(101)], "red", 3.6)
    for h, s, dx, dy in ((0, "2倍", 13, 12), (10, "約4.3倍", -4, -22), (20, "約5.6倍", -10, -20)): q = P(h, impact(h, 2)); f.circle(q[0], q[1], 6.5, "red", "white", 2); f.t(q[0] + dx, q[1] + dy, s, 18, "red", True, "l" if h == 0 else "r")
    f.eq(b.cx, 112, "倍率=1+\\sqrt{1+\\frac{2h}{δ}}", 22, "red"); f.t(b.cx, 160, "h：落とす高さ", 16.5, "slate"); f.t(b.cx, 185, "δ：ゆっくり載せたときのたわみ", 16.5, "slate", maxw=b.w - 8); f.line(b.x0 + 24, 210, b.x1 - 24, 210, "line", 1.5)
    f.t(b.cx, 232, "h ＝ 10 mm、δ ＝ 2 mm なら", 16.5, "navy", True); f.eq(b.cx, 276, "1+\\sqrt{1+\\frac{2×10}{2}}≒4.3", 20, "red"); F.append(f)


def f10():
    f = Fig("kjs10_nagare", 478, "荷重は、床から順に受け渡されて、最後は地盤に届きます。", "重さは柱へ集まって下り、横の力は床を通って、柱・壁・ブレースに分かれて下ります。"); a, b = f.panels(["鉛直荷重の流れ", "水平荷重の流れ"], ["n", "o"]); s = 33; kx, ky = 0.46, 0.33
    GR = "#f1eadf"
    for p in (a, b):
        ox, oy = p.x0 + 82, 334; P = lambda x, y, z, ox=ox, oy=oy: (ox + s * (x + kx * y), oy - s * (z + ky * y)); H = 3.8; mem = lambda q, r, w, c="navy": f.mem(P(*q), P(*r), w, c)
        f.poly([P(-1.2, -1.2, -0.35), P(7.2, -1.2, -0.35), P(7.2, 7.4, -0.35), P(-1.2, 7.4, -0.35)], GR)
        for x, y in ((0, 6), (6, 6), (0, 0), (6, 0)): q = P(x, y, 0); f.poly([(q[0] - 17, q[1] + 10), (q[0] - 9, q[1] - 4), (q[0] + 9, q[1] - 4), (q[0] + 17, q[1] + 10)], CONC2, "navy", 1.8)
        mem((0, 6, 0), (0, 6, H), 6, "#5f7a96"); mem((6, 6, 0), (6, 6, H), 6, "#5f7a96")
        if p is b: f.poly([P(1.8, 6, 0), P(4.2, 6, 0), P(4.2, 6, H), P(1.8, 6, H)], CONC, "#5f7a96", 1.8)
        f.poly([P(0, 0, H), P(6, 0, H), P(6, 6, H), P(0, 6, H)], "#e4ebf1", None, op=0.88); mem((0, 6, H), (6, 6, H), 6, "#5f7a96"); mem((0, 0, H), (0, 6, H), 7); mem((6, 0, H), (6, 6, H), 7)
        if p is a: mem((0, 3, H), (6, 3, H), 4.5, "blue")
        mem((0, 0, H), (6, 0, H), 8); mem((0, 0, 0), (0, 0, H), 8); mem((6, 0, 0), (6, 0, H), 8)
        if p is a:
            for x in (1.6, 3, 4.4): q = P(x, 4.4, H); f.arrow(q[0], q[1] - 40, q[0], q[1] - 2, "orange", 3.6, 11)
            m = P(3, 3, H); f.arrow(m[0] + 14, m[1] + 9, P(5.6, 3, H)[0], m[1] + 9, "red", 2.8, 9); f.arrow(m[0] - 14, m[1] + 9, P(0.45, 3, H)[0], m[1] + 9, "red", 2.8, 9)
            for x in (0, 6): u, v = P(x, 2.6, H), P(x, 0.5, H); o = 11 if x else -11; f.arrow(u[0] + o, u[1], v[0] + o, v[1], "red", 2.8, 9); q = P(x, 0, 2.9); r = P(x, 0, 0.7); f.arrow(q[0] + 13 * (1 if x else -1), q[1], r[0] + 13 * (1 if x else -1), r[1], "red", 2.8, 9); q = P(x, 0, -0.4); f.arrow(q[0], q[1] + 2, q[0], q[1] + 26, "red", 2.8, 9)
            q = P(3, 5.2, H); f.t(P(3, 0, 0)[0] + 60, 84, "① 床", 17, "navy", True, "l"); f.leader(P(3, 0, 0)[0] + 84, 97, *P(5.0, 5.2, H)); q = P(6, 2.4, H); f.t(ox + 304, q[1] + 6, "③ 大梁", 17, "navy", True, "l"); f.leader(ox + 300, q[1] + 6, *q); q = P(6, 0, 2.0); f.t(q[0] + 26, q[1] + 6, "④ 柱", 17, "navy", True, "l"); f.t(ox + 272, oy + 5, "⑤ 基礎", 17, "navy", True, "l"); f.leader(ox + 268, oy + 5, ox + 212, oy + 4); f.rect(ox + 60, oy + 4, 76, 20, GR); f.t(ox + 98, oy + 14, "⑥ 地盤", 17, "navy", True); f.t(ox + 24, 84, "② 小梁", 17, "blue", True); f.leader(ox + 40, 97, *P(0.9, 3, H), c="blue")
        else:
            f.poly([P(1.8, 0, 0), P(4.2, 0, 0), P(4.2, 0, H - 0.12), P(1.8, 0, H - 0.12)], CONC2, "navy", 2.2); q = P(6, 3, H)
            for y in (1.2, 3, 4.8): u = P(3.4, y, H); f.arrow(u[0] - 40, u[1], u[0] + 22, u[1], "orange", 4, 12)
            u = P(3, 0, 3.0); v = P(3, 0, 0.9); f.arrow(u[0] - 30, u[1], u[0] + 28, u[1], "red", 3, 10); f.arrow(u[0], u[1] + 12, u[0], v[1], "red", 3, 10); f.arrow(u[0] - 30, P(0, 0, 0)[1] - 12, u[0] + 28, P(0, 0, 0)[1] - 12, "red", 3, 10)
            f.t(P(3, 0, 0)[0] + 40, 84, "① 床（水平に硬い面）", 17, "navy", True, "l"); f.leader(P(3, 0, 0)[0] + 84, 97, *P(5.0, 5.2, H)); f.t(ox + 300, 196, "② 柱・壁", 17, "navy", True, "l"); f.t(ox + 300, 220, "ブレース", 17, "navy", True, "l"); f.t(ox + 272, oy + 5, "③ 基礎", 17, "navy", True, "l"); f.leader(ox + 268, oy + 5, ox + 212, oy + 4); f.rect(ox + 60, oy + 4, 76, 20, GR); f.t(ox + 98, oy + 14, "④ 地盤", 17, "navy", True)
    F.append(f)


def f11():
    f = Fig("kjs11_machigai", 440, "重さの持ち主・力の生まれ方・続く時間を、分けて考えます。", "雪を短期とするのは、一般の区域の場合です。"); a, b, c = f.panels(["建物の重さと積載荷重", "地震力の正体", "鉛直荷重と長期荷重"], ["r", "r", "r"], size=20)
    f.rect(a.x0 + 40, 176, a.w - 80, 20, CONC2, "navy", 2); person(f, a.cx - 50, 175, 66, OT); shelf(f, a.cx + 10, 175, 48, 60, OT); f.t(a.x0 + 36, 208 + 2, "床のコンクリート", 15.5, "navy", True, "l")
    x = b.cx - 46; f.line(b.x0 + 26, 190, b.x1 - 26, 190, "slate", 3); ys = mini(f, x, 190, 92, 104, lw=5); [f.arrow(x + 97, y, x + 142, y, "orange", 4.4, 12) for y in ys[1:]]; [f.circle(x + 46, y, 9, "navy", None) for y in ys[1:]]; f.arrow(b.cx + 40, 207, b.cx - 40, 207, "red", 3.4, 11); f.t(b.cx - 50, 207, "地面の動き", 15.5, "red", True, "r")
    x = c.cx - 56; f.line(c.x0 + 26, 200, c.x1 - 26, 200, "slate", 3); ys = mini(f, x, 200, 112, 84, 1); snow(f, x - 2, x + 114, ys[1] - 3, 16); [f.load(x + 16 + 40 * k, ys[1] - 19, 22, None, w=3.4, gap=3) for k in range(3)]
    for p, n1, n2, o1, o2 in ((a, "床の重さを", "積載荷重に数える", "床は固定荷重", "人と物が積載荷重"), (b, "風のように外から", "押してくる力", "建物の重さに比例して", "生じる力（慣性の力）"), (c, "鉛直荷重 ＝ 長期荷重", None, "雪は鉛直でも短期の", "組み合わせに入れる")):
        f.rect(p.x0 + 4, 228, p.w - 8, 56, "#fdf1ee", None); f.rect(p.x0 + 4, 290, p.w - 8, 56, "#e9f6f2", None); f.cross(p.x0 + 26, 256, 7.5); f.check(p.x0 + 26, 318, 9.5)
        if n2: f.t(p.x0 + 48, 245, n1, 16.5, "red", True, "l"); f.t(p.x0 + 48, 268, n2, 16.5, "red", True, "l")
        else: f.t(p.x0 + 48, 256, n1, 17, "red", True, "l")
        f.t(p.x0 + 48, 307, o1, 16.5, "teald", True, "l"); f.t(p.x0 + 48, 330, o2, 16.5, "teald", True, "l")
    F.append(f)


def f12():
    f = Fig("kjs12_mondai", 330); f.panels("練習問題：身近な荷重を分類しよう", ["o"], bottom=330); gy = 214; W5 = 940 / 5
    for i, s in enumerate(("① 床の上の本棚", "② 屋根に積もった雪", "③ 窓に当たる風", "④ 動き出す", "⑤ 擁壁を押す土")):
        cx = W5 * (i + 0.5); f.t(cx, 238, s, 16.5, "navy", True)
        if i: f.line(W5 * i, 76, W5 * i, 256, "line", 1.4)
        if i == 0: f.rect(cx - 66, gy - 14, 132, 14, CONC2, "navy", 2); shelf(f, cx - 34, gy - 14, 68, 92)
        if i == 1: house(f, cx - 48, gy, 96, 56, 34, over=12); f.poly([(cx - 60, gy - 47.5), (cx, gy - 90), (cx + 60, gy - 47.5), (cx + 60, gy - 60), (cx, gy - 104), (cx - 60, gy - 60)], SNOW, "blue", 1.8)
        if i == 2: f.rect(cx + 4, gy - 122, 14, 122, CONC2, "navy", 2); f.rect(cx + 6, gy - 96, 10, 62, GLASS, "blue", 1.8); [f.arrow(cx - 60, y, cx - 2, y, "orange", 4, 11) for y in (gy - 88, gy - 65, gy - 42)]; f.line(cx - 64, gy, cx + 64, gy, "slate", 3)
        if i == 3: f.t(cx, 258, "エレベーター", 16.5, "navy", True); f.line(cx - 34, 76, cx - 34, gy, "slate", 2.4); f.line(cx + 34, 76, cx + 34, gy, "slate", 2.4); f.line(cx, 78, cx, 116, "slate", 2.4); f.rect(cx - 27, 116, 54, 74, "#f7f3ea", "navy", 2.4); person(f, cx, 187, 50); f.arrow(cx + 56, 172, cx + 56, 124, "red", 3.4, 11)
        if i == 4: f.poly([(cx - 6, gy), (cx - 6, gy - 104), (cx + 78, gy - 104), (cx + 78, gy)], SOIL); f.poly([(cx - 58, gy), (cx - 58, gy - 12), (cx - 18, gy - 12), (cx - 18, gy - 110), (cx - 6, gy - 110), (cx - 6, gy - 12), (cx + 26, gy - 12), (cx + 26, gy)], CONC2, "navy", 2.2, join="miter"); [f.arrow(cx - 2 + L, y, cx - 2, y, "orange", 3, 9) for L, y in ((16, gy - 84), (28, gy - 60), (42, gy - 36))]; f.line(cx - 82, gy, cx - 58, gy, "slate", 3)
    f.t(470, 288, "（1）鉛直荷重？ 水平荷重？　　（2）静荷重？ 動荷重？", 19, "navy", True); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
