# -*- coding: utf-8 -*-
"""剛接合とピン接合 — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *; from ks import *
from mech import Beam, Frame
F = []
WC, GP, SP = "#b24d0c", "#a5dccf", "#b9d6ef"      # 溶接の文字 / ガセット / 添え板
EI400 = 205000 * 23700e4 * 1e-9      # H-400×200×8×13 の EI〔kN・m2〕


class Fig(Fig):
    """数式の = と × の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("×", "\\,×\\,").replace("=", "\\,=\\,").replace("≒", "\\,≒\\,"), *a, **k)


def cut(f, x, y, w, h, fill, c, ends, sw=2.2, z=5):
    """端が続く板。ends に含む側（t b l r）だけを破断線にする"""
    f.rect(x, y, w, h, fill, None)
    for k, a in dict(t=(x, y, x + w, y), b=(x, y + h, x + w, y + h), l=(x, y, x, y + h), r=(x + w, y, x + w, y + h)).items():
        if k not in ends: f.line(*a, c, sw, cap="square")
    for k in ends: zigh(f, x, x + w, y if k == "t" else y + h, c, sw, z) if k in "tb" else zig(f, x if k == "l" else x + w, y, y + h, c, sw, z)


def rigid_mark(f, x, y, s=14): f.rect(x - s / 2, y - s / 2, s, s, "teal", "white", 1.6)
def pin_mark(f, x, y, r=7.5): f.circle(x, y, r, "white", "orange", 3.4)


def stub(f, x0, x1, y, H, tf=9, sw=2.2):
    """左へ続く梁の端（左の端の線は描かない）"""
    f.rect(x0, y, x1 - x0, H, STEEL, None); [f.line(x0, y + d, x1, y + d, "navy", sw) for d in (0, tf, H - tf, H)]; f.line(x1, y - 1, x1, y + H + 1, "navy", sw)


def ell(pin):
    """柱と梁のL形の骨組。梁の右端はピン"""
    fr = Frame(); fr.node("A", 0, 0).node("C", 0, 3).node("M", 2.6, 3).node("B", 5.2, 3)
    fr.member("col", "A", "C", EI=1, EA=1e5).member("b1", "C", "M", EI=1, EA=1e5, hinge_i=pin).member("b2", "M", "B", EI=1, EA=1e5).support("A", "fix").support("B", "pin").nodal("M", fy=-1); return fr, fr.solve()


def f01():
    f = Fig("stg01_toha", 480, "剛接合は角度が変わらず、ピン接合は角度が変わります。", "細い線が力をかける前、太い線がかけた後です。変形は、大きく描いています。")
    ps = f.panels(["剛接合：直角のまま", "ピン接合：角度が変わる"], ["t", "o"]); s, mag = 58, 11
    for p, pin in zip(ps, (False, True)):
        fr, r = ell(pin); ox, oy = p.x0 + 82, 300; v = f.frame(fr, ox, oy, s)
        for m in fr.members.values(): f.line(*v.pt(m["i"]), *v.pt(m["j"]), "#9fb0c2", 2.4, "7 5")
        v.defl(r, mag, "navy", 7, None); v.supports(); x, y = v.pt("C"); th = -r.info["b1"]["th"][0] * mag / s; X, Y = v.pt("M"); dy = -[a for a in r.info["b2"]["v"]][0] * mag; f.load(X, Y + dy - 4, 50, "力", size=18)
        e1 = (math.cos(th), math.sin(th)); th2 = -r.info["col"]["th"][-1] * mag / s; e2 = (-math.sin(th2), math.cos(th2)); q = 30
        if pin: pts = [(x + 46 * math.cos(a), y + 46 * math.sin(a)) for a in [th + (math.pi / 2 - th) * k / 14 for k in range(15)]]; f.curve(pts, "orange", 3.4); pin_mark(f, x, y, 9); f.t(x + 54, y + 62, "角度が変わる", 17.5, WC, True, "l")
        else: f.curve([(x + q * e1[0], y + q * e1[1]), (x + q * (e1[0] + e2[0]), y + q * (e1[1] + e2[1])), (x + q * e2[0], y + q * e2[1])], "teal", 3.4); rigid_mark(f, x, y, 16); f.t(x + 48, y + 54, "直角のまま", 17.5, "teald", True, "l")
        f.t(x - 30, y + 92, "柱", 17.5, "navy", True); f.t(X + 92, Y - 24, "梁", 17.5, "navy", True)
    a, b = ps; f.rect(a.x0 + 70, 340, 62, 42, "#fbf3e2", "#7a5a40", 7); [f.line(a.x0 + 70 + i * 62 - (3.5 if i == 0 else -3.5), 340 + j * 42 - (3.5 if j == 0 else -3.5), a.x0 + 70 + i * 62 + (4 if i == 0 else -4), 340 + j * 42 + (4 if j == 0 else -4), "white", 1.6) for i in (0, 1) for j in (0, 1)]; f.t(a.x0 + 152, 361, "額縁の角のように、固い", 17, "teald", True, "l")
    hx, hy = b.x0 + 96, 366; f.rect(hx - 48, hy - 7, 42, 13, BOLT, "navy", 1.8); c, s_ = math.cos(math.radians(38)), math.sin(math.radians(38)); f.poly([(hx + 6 * c + 7 * s_, hy - 6 * s_ + 7 * c), (hx + 48 * c + 7 * s_, hy - 48 * s_ + 7 * c), (hx + 48 * c - 6 * s_, hy - 48 * s_ - 6 * c), (hx + 6 * c - 6 * s_, hy - 6 * s_ - 6 * c)], BOLT, "navy", 1.8); f.circle(hx, hy, 9, "white", "navy", 2.4); f.t(b.x0 + 158, 361, "ちょうつがいのように、回る", 17, WC, True, "l"); F.append(f)


def f02():
    f = Fig("stg02_chikara", 500, "ピン接合は、曲げモーメントだけを伝えません。", "押す・引く力と、上下にずらす力は、どちらの接合でも伝わります。")
    ps = f.panels(["軸力 N", "せん断力 Q", "曲げモーメント M"], ["n", "n", "r"], size=20.5)
    for k, p in enumerate(ps):
        for j, (nm, y0, bg, tc) in enumerate((("剛接合", 66, "#eaf6f2", "teald"), ("ピン接合", 236, "#fdf3ea", WC))):
            f.rect(p.x0 + 4, y0, p.w - 8, 160, bg, None); f.t(p.x0 + 16, y0 + 20, nm, 17.5, tc, True, "l"); x, y = p.x0 + 70, y0 + 82; cut(f, x - 26, y - 42, 26, 84, COLF, "navy", "tb", 2, 4); f.rect(x + 2, y - 11, 96, 22, STEEL, "navy", 2); (rigid_mark if j == 0 else pin_mark)(f, x + 1, y)
            X = x + 98
            if k == 0: f.arrow(X + 5, y, X + 52, y, "purple", 5, 14); f.t(X + 30, y - 22, "N", 19, "purple", True)
            elif k == 1: f.arrow(X - 6, y - 60, X - 6, y - 14, "blue", 5, 14); f.t(X + 14, y - 40, "Q", 19, "blue", True)
            else: f.moment(X + 6, y, 27, True, None, "red", 4.4, span=210, start=-120); f.t(X + 50, y - 20, "M", 19, "red", True)
            bad = k == 2 and j == 1; (f.cross(p.x1 - 60, y0 + 136, 9) if bad else f.check(p.x1 - 62, y0 + 136)); f.t(p.x1 - 80, y0 + 136, "伝わらない" if bad else "伝わる", 17, "red" if bad else "teald", True, "r")
    F.append(f)


def f03():
    f = Fig("stg03_osamari", 510, "梁のフランジまでつなぐと剛接合、ウェブだけならピン接合です。", "1本の柱の左右に、2つの接合を並べた説明用の図です。柱は角形鋼管、梁はH形鋼です。")
    f.panels(["剛接合（柱の左側）", "ピン接合（柱の右側）"], ["t", "o"], divider=False); xc, B, y, H, tf = 470, 104, 158, 168, 11
    r = conn(f, xc, y, B, H, tf, L=250, kind="through", sides="l", bolt_n=4, up=76, dn=76); bolts(f, [r["xl"] - 39], [y + tf + 26 + (H - 2 * tf - 52) * i / 3 for i in range(4)], 6); xr = xc + B / 2; x0 = xr + 30; x1 = 800
    hside(f, x0, x1, y, H, tf, cutr=True); plate(f, xr, y + 32, 84, H - 64, GP, "teald"); bolts(f, [xr + 62], [y + 50, y + 84, y + 118], 6); fillet(f, xr, y + 32, 9, "ne"); fillet(f, xr, y + H - 32, 9, "se")
    f.t(xc, y + H / 2, "柱", 20, "navy", True); f.t(r["x0"] + 74, y + H / 2, "梁", 20, "navy", True); f.t(x1 - 70, y + H / 2, "梁", 20, "navy", True)
    f.t(126, 92, "フランジを溶接する", 18, "red", True); f.leader(206, 98, r["xl"] - r["e"] - 3, r["yt"] - 5, "red")
    f.t(126, 372, "ウェブも留める", 17.5, "navy", True); f.leader(190, 364, r["xl"] - 30, y + H - 40); f.t(r["xl"] - 140, 398, "上下のフランジが柱とつながる", 16.5, "teald", True)
    f.t(676, 92, "フランジにすき間がある", 18, WC, True); f.leader(600, 104, xr + 22, y + 6, WC); f.t(706, 372, "ウェブだけをボルトで留める", 17.5, "navy", True); f.leader(600, 362, xr + 62, y + 124); f.t(706, 398, "端は少し回転できる", 16.5, WC, True); F.append(f)


def f04():
    f = Fig("stg04_naze", 500, "曲げは、離れた2枚のフランジを押し引きする力に変わります。", "せい 400 mm の梁（H-400×200×8×13）の端に、100 kN・m の曲げがかかる例です。")
    a, b = f.panels(["フランジで受ける：腕が長い", "ウェブのボルトで受ける：腕が短い"], ["t", "o"], size=19.5); y, H, tf = 118, 176, 13
    x0, x1 = a.x0 + 150, a.x0 + 330; hside(f, x0, x1, y, H, tf, cutr=True); f.arrow(x0 - 4, y + 6, x0 - 66, y + 6, "teal", 6, 16); f.arrow(x0 - 66, y + H - 6, x0 - 4, y + H - 6, "purple", 6, 16); f.t(x0 - 74, y + 6, "引く", 17.5, "teald", True, "r"); f.t(x0 - 74, y + H - 6, "押す", 17.5, "purple", True, "r")
    f.vdim(x0 - 34, y + 20, y + H - 20, "387 mm", "navy", 17.5, "l"); f.moment(x1 + 34, y + H / 2, 34, True, None, "red", 5, span=200, start=-100); f.t(x1 + 40, y - 20, "100 kN・m", 18, "red", True); f.eq(a.cx, 338, r"100÷0.387≒258\,kN", 22, "teald"); f.t(a.cx, 378, "フランジ1枚に約 258 kN", 17.5, "navy", True)
    X0, X1 = b.x0 + 120, b.x0 + 300; f.rect(X0 - 66, y + 14, 66, H - 28, "none", None); cut(f, X0 - 92, y - 22, 30, H + 44, COLF, "navy", "tb"); hside(f, X0 - 42, X1, y, H, tf, cutr=True); plate(f, X0 - 62, y + 24, 86, H - 48, GP, "teald"); cy = y + H / 2; ys = [cy + k * 35.2 for k in (-1.5, -0.5, 0.5, 1.5)]; bolts(f, [X0], ys, 6.5)
    for yy, k in zip(ys, (-3, -1, 1, 3)): L = 22 * abs(k); sg = -1 if k < 0 else 1; f.arrow(X0 + sg * 11, yy, X0 + sg * (11 + L), yy, "red", 3.6 if abs(k) == 3 else 2.6, 11)
    f.moment(X1 + 34, cy, 34, True, None, "red", 5, span=200, start=-100); f.t(X1 + 40, y - 20, "100 kN・m", 18, "red", True); f.t(b.cx, 334, "外側のボルト1本に 375 kN", 19, "red", True); f.t(b.cx, 364, "M20 の1本は 70.7 kN まで（1面・短期）", 16.5, "navy"); f.t(b.cx, 390, "受けきれず、端が回転する", 17, WC, True); F.append(f)


def f05():
    f = Fig("stg05_hari", 560, "両端を剛接合にすると、中央の曲げは3分の1、たわみは5分の1です。", "スパン 6 m、荷重 20 kN/m、H-400×200×8×13 の例です。剛接合は、端がまったく回らないとみました。")
    a, b = f.panels(["両端がピン接合", "両端が剛接合"], ["o", "t"]); c1 = Beam(6, [(0, "pin"), (6, "roller")], [("w", 0, 6, 20, "20 kN/m")], EI=EI400).solve(); c2 = Beam(6, [(0, "fix"), (6, "fix")], [("w", 0, 6, 20, "20 kN/m")], EI=EI400).solve(); sc = 0.72
    for p, bm, lab in ((a, c1, [(3, "90 kN・m", 0, 18)]), (b, c2, [(0, "60 kN・m", 52, -10), (6, "60 kN・m", -52, -10), (3, "30 kN・m", 0, 18)])):
        X0, X1 = p.x0 + 54, p.x1 - 54; f.beam_load(bm, X0, X1, 134, w_h=30); f.dim(X0, X1, 182, "6.0 m", "navy", 16.5); f.beam_diag(bm, X0, X1, 260, 1, "M", labels=lab, scale=sc, signs=False); d = -min(bm.v) * 1000
        f.line(X0, 392, X1, 392, "slate", 1.6, "6 5"); f.beam_defl(bm, X0, X1, 392, d * 5.2); f.t(p.cx, 392 + d * 5.2 + 20, "たわみ 約 %.1f mm" % d, 18, WC, True)
    f.t(a.cx, 216, "端の曲げは 0", 16.5, "slate"); F.append(f)


def portal(kind):
    fr = Frame(); fr.node("A", 0, 0).node("C", 0, 3).node("D", 4.4, 3).node("B", 4.4, 0); p = kind != "rigid"
    fr.member("AC", "A", "C", EI=1, EA=40 if p else 1e4).member("CD", "C", "D", EI=1, EA=40 if p else 1e4, hinge_i=p, hinge_j=p).member("DB", "D", "B", EI=1, EA=40 if p else 1e4).support("A", "pin").support("B", "pin").nodal("C", fx=1)
    if kind == "brace": fr.member("AD", "A", "D", EI=1e-4, EA=12, hinge_i=True, hinge_j=True)
    return fr, fr.solve() if kind != "pin" else None


def f06():
    f = Fig("stg06_yoko", 480, "ピン接合だけの骨組は、横の力で倒れます。ブレースが必要です。", "柱の脚もピンの例です。変形は、大きく描いています。ブレースは、斜めに入れる部材です。")
    ps = f.panels(["剛接合の骨組", "ピン接合だけ", "ピン接合＋ブレース"], ["t", "r", "o"], size=20.5); s = 44
    for p, k in zip(ps, ("rigid", "pin", "brace")):
        fr, r = portal(k); ox, oy = p.x0 + 62, 292; v = f.frame(fr, ox, oy, s); P = {n: v.pt(n) for n in "ACDB"}
        for m in fr.members.values(): f.line(*v.pt(m["i"]), *v.pt(m["j"]), "#9fb0c2", 2.2, "6 5")
        if r: mg = 3.4 if k == "rigid" else 9; v.defl(r, mg, "navy", 6.5, None); I = r.info["CD"]; Q = {n: (P[n][0] + I["ux"][e] * mg, P[n][1] - I["v"][e] * mg) for n, e in (("C", 0), ("D", -1))}
        else: dx = 62; f.mem(P["A"], (P["C"][0] + dx, P["C"][1] + 15), 6.5); f.mem(P["B"], (P["D"][0] + dx, P["D"][1] + 15), 6.5); f.mem((P["C"][0] + dx, P["C"][1] + 15), (P["D"][0] + dx, P["D"][1] + 15), 6.5)
        v.supports(); f.hload(P["C"][0] - (4 if r else -46), P["C"][1] + (0 if r else 14), 42, None)
        if k == "pin": [pin_mark(f, P[n][0] + 62, P[n][1] + 15) for n in "CD"]
        else: [(pin_mark if k == "brace" else rigid_mark)(f, *Q[n]) for n in "CD"]
        f.t(p.x0 + 44 if r else p.x0 + 100, 118, "横の力", 17, WC, True)
    a, b, c = ps; f.t(a.cx, 346, "柱と梁が曲がって踏んばる", 17, "teald", True); f.t(a.cx, 372, "ラーメン構造", 16.5, "slate"); f.t(b.cx, 346, "抵抗できずに倒れる", 17, "red", True); f.t(b.cx, 372, "不安定な骨組", 16.5, "slate"); f.t(c.cx, 346, "三角形になり、倒れない", 17, WC, True); f.t(c.cx, 372, "ブレース構造", 16.5, "slate"); F.append(f)


def f07():
    f = Fig("stg07_hangou", 480, "実際の接合部は、剛とピンの間にあり、計算ではどちらかに近いとみます。", "グラフは、傾向を表す概念図です。その中間を、半剛接合といいます。")
    a, b = f.panels(["曲げモーメントと回転の関係", "回りにくさの順"], ["n", "n"], [1.15, 1]); ox, oy, w, h = a.x0 + 74, 342, 350, 236; f.arrow(ox, oy, ox + w, oy, "slate", 2.2, 10); f.arrow(ox, oy, ox, oy - h, "slate", 2.2, 10)
    f.t(ox + w - 4, oy + 24, "接合部の回転角", 16.5, "slate", a="r"); f.t(ox + 4, oy - h - 16, "曲げモーメント", 16.5, "slate")
    f.curve([(ox + 92 * t, oy - 205 * (1 - math.exp(-7 * t)) - 9 * t) for t in [k / 40 for k in range(41)]], "teal", 5); f.curve([(ox + 300 * t, oy - 128 * (1 - math.exp(-3.2 * t))) for t in [k / 30 for k in range(31)]], "navy", 5); f.curve([(ox + 320 * t, oy - 24 * (1 - math.exp(-4 * t))) for t in [k / 30 for k in range(31)]], "orange", 5)
    f.t(ox + 106, oy - 214, "剛接合（ほとんど回らない）", 17, "teald", True, "l"); f.t(ox + 190, oy - 146, "半剛接合", 17, "navy", True, "l"); f.t(ox + 120, oy - 44, "ピン接合（よく回る）", 17, WC, True, "l")
    for k, (nm, sub, c, ang) in enumerate((("剛接合", "フランジを溶接", "teald", 2), ("半剛接合", "露出柱脚など", "navy", 9), ("ピン接合", "ウェブだけをボルト留め", WC, 19))):
        y = 122 + k * 88; x = b.x0 + 44; cut(f, x - 22, y - 30, 22, 66, COLF, "navy", "tb", 1.8, 4); t = math.radians(ang); f.line(x, y, x + 104, y, "#9fb0c2", 2, "6 5"); f.line(x, y, x + 104 * math.cos(t), y + 104 * math.sin(t), "navy", 7); (rigid_mark if k == 0 else pin_mark if k == 2 else lambda f, x, y: f.circle(x, y, 7, "#c9d6e2", "navy", 2.6))(f, x, y); f.t(x + 128, y - 6, nm, 18, c, True, "l"); f.t(x + 128, y + 18, sub, 16, "slate", a="l")
    F.append(f)


def f08():
    f = Fig("stg08_zumen", 500, "図面の三角の印は剛接合、計算モデルの丸はピン接合です。", "よく使われる描き方の例です。会社によって違うので、図面の凡例で確かめます。")
    a, b = f.panels(["構造図（床を上から見た図）", "計算モデル（骨組の図）"], ["n", "n"], [1.1, 1]); xs = [a.x0 + 70, a.x1 - 70]; ys = [126, 322]
    for y in ys: f.line(xs[0], y, xs[1], y, "navy", 4.5)
    for x in xs: f.line(x, ys[0], x, ys[1], "navy", 4.5)
    m = [xs[0] + (xs[1] - xs[0]) * k / 3 for k in (1, 2)]; [f.line(x, ys[0] + 9, x, ys[1] - 9, "navy", 2.6) for x in m]
    for x in xs:
        for y in ys: f.rect(x - 12, y - 12, 24, 24, "white", "navy", 2.6); f.line(x, y - 12, x, y + 12, "navy", 2); f.line(x - 12, y, x + 12, y, "navy", 2)
    tri = lambda x, y, d: f.poly([(x, y), (x + d[0] * 17 + d[1] * 8, y + d[1] * 17 + d[0] * 8), (x + d[0] * 17 - d[1] * 8, y + d[1] * 17 - d[0] * 8)], "teal")
    for x, q in ((xs[0], 1), (xs[1], -1)):
        for y in ys: tri(x + q * 13, y, (q, 0))
    for y, q in ((ys[0], 1), (ys[1], -1)):
        for x in xs: tri(x, y + q * 13, (0, q))
    f.t(a.cx, 94, "大梁", 17.5, "navy", True); f.leader(a.cx, 105, a.cx, ys[0] - 2); f.t(a.cx, 226, "小梁", 17.5, "navy", True); f.leader(a.cx - 22, 226, m[0] + 2, 232); f.leader(a.cx + 22, 226, m[1] - 2, 232); f.t(a.x0 + 24, 364, "▲", 17, "teal", True, "l"); f.t(a.x0 + 46, 364, "印：剛接合", 17, "teald", True, "l"); f.t(a.x0 + 178, 364, "印なし（すき間）：ピン接合", 17, WC, True, "l")
    X = [b.x0 + 62, b.x0 + 210, b.x1 - 58]; Y = [126, 300]
    for x in X: f.mem((x, Y[0]), (x, Y[1]), 6); f.support("fix" if x != X[2] else "pin", x, Y[1] + (0 if x != X[2] else 3))
    f.mem((X[0], Y[0]), (X[1], Y[0]), 6); f.mem((X[1] + 15, Y[0]), (X[2] - 15, Y[0]), 6); [f.circle(X[1] + 15, Y[0], 7.5, "white", "orange", 3.4), f.circle(X[2] - 15, Y[0], 7.5, "white", "orange", 3.4)]
    f.t((X[0] + X[1]) / 2, 94, "線がつながる", 16.5, "teald", True); f.t((X[0] + X[1]) / 2, 156, "剛接合", 17.5, "teald", True); f.t((X[1] + X[2]) / 2, 94, "端に丸がある", 16.5, WC, True); f.t((X[1] + X[2]) / 2, 156, "ピン接合", 17.5, WC, True); f.t((X[0] + X[1]) / 2, 364, "脚は固定", 16.5, "slate"); f.t(X[2] - 6, 364, "脚はピン", 16.5, "slate"); F.append(f)


def f09():
    f = Fig("stg09_tsukaiwake", 540, "大梁と柱は剛接合、小梁とブレースの端はピン接合が基本です。", "鉄骨造の代表的な使い分けです。柱脚は形式によって、ピンに近いものから固定に近いものまであります。")
    f.panels("1つの骨組で見る、剛接合とピン接合", ["n"], divider=False); xs = [150, 390, 630, 790]; yb, y1, y2 = 372, 250, 126
    f.line(60, yb + 24, 880, yb + 24, "slate", 2.2); [f.rect(x - 30, yb + 6, 60, 18, CONC, "navy", 1.6) for x in xs]
    for x in xs: f.rect(x - 9, y2 - 9, 18, yb - y2 + 9, COLF, "navy", 2); f.rect(x - 22, yb, 44, 7, BOLT, "navy", 1.6)
    for y in (y1, y2):
        for p, q in zip(xs, xs[1:]): f.rect(p + 9, y - 9, q - p - 18, 18, STEEL, "navy", 2)
    for y0, y3 in ((yb, y1), (y1, y2)): b0 = y0 if y0 == yb else y0 - 9; f.poly([(xs[2] + 9, b0), (xs[2] + 9, b0 - 34), (xs[2] + 42, b0 - 34), (xs[2] + 42, b0)], GP, "teald", 1.6); f.poly([(xs[3] - 9, y3 + 9), (xs[3] - 9, y3 + 43), (xs[3] - 42, y3 + 43), (xs[3] - 42, y3 + 9)], GP, "teald", 1.6); f.line(xs[2] + 30, b0 - 24, xs[3] - 30, y3 + 33, "navy", 5); pin_mark(f, xs[2] + 30, b0 - 24); pin_mark(f, xs[3] - 30, y3 + 33)
    for y in (y1, y2):
        for p, q in zip(xs[:3], xs[1:3]): rigid_mark(f, p + 9, y, 15); rigid_mark(f, q - 9, y, 15)
        for p, q in zip(xs[:2], xs[1:3]): mx = (p + q) / 2; f.hsec(mx, y - 1, 14, 16, 3, 3, "#f0c79a", WC, 1.5)
        pin_mark(f, xs[2] + 15, y, 6.5); pin_mark(f, xs[3] - 15, y, 6.5)
    f.t(270, 84, "大梁と柱：剛接合", 18, "teald", True); f.leader(214, 96, xs[0] + 14, y2 - 6, "teald"); f.t(510, 84, "小梁（切り口）", 17, WC, True); f.leader(510, 96, 510, y2 - 10, WC); f.t(270, 196, "小梁と大梁：ピン接合", 17.5, WC, True); f.leader(270, 208, 270, y1 - 10, WC); None
    f.t(826, 84, "ブレースの両端：ピン接合", 17.5, WC, True, "m", maxw=222); f.leader(820, 96, xs[3] - 24, y2 + 36, WC); f.t(510, 322, "柱脚：形式による", 17.5, "navy", True); f.leader(572, 334, xs[2] - 18, yb + 2); f.leader(448, 334, xs[1] + 18, yb + 2)
    rigid_mark(f, 96, 424, 15); f.t(112, 424, "剛接合", 16.5, "teald", True, "l"); pin_mark(f, 206, 424); f.t(222, 424, "ピン接合", 16.5, WC, True, "l"); F.append(f)


def f10():
    f = Fig("stg10_yousetsu", 500, "溶接かボルトかではなく、フランジをつないでいるかで見分けます。", "中央は、フランジにも添え板（スプライスプレート）を当て、ボルトで留めた例です。")
    a, b, c = f.panels(["溶接で剛接合", "ボルトで剛接合", "ボルトでピン接合"], ["t", "t", "o"], size=20.5); y, H, tf, B = 150, 124, 9, 56
    r = conn(f, a.x0 + 62, y, B, H, tf, L=170, kind="through", sides="r", bolt_n=3, up=52, dn=52); f.t(a.cx + 34, 96, "フランジを溶接", 16.5, "red", True); f.leader(a.cx - 10, 107, r["xr"] + r["e"] + 2, r["yt"] - 5, "red")
    xc = b.x0 + 62; r = conn(f, xc, y, B, H, tf, L=62, kind="through", sides="r", bolt_n=3, up=52, dn=52, web="none"); g = r["x1"]; f.rect(g - 8, y - 9, 20, H + 18, "white", None); stub(f, g - 20, g, y, H, tf); hside(f, g + 5, b.x1 - 16, y, H, tf, cutr=True)
    for yy in (y - 7, y + H): f.rect(g - 50, yy, 104, 7, SP, "blue", 1.8); [f.line(g + 2 + q * k, yy - 5, g + 2 + q * k, yy + 12, "navy", 4) for q in (-1, 1) for k in (16, 32, 46)]
    f.rect(g - 30, y + 24, 64, H - 48, SP, "blue", 1.8); bolts(f, [g - 16, g + 20], [y + 38, y + 62, y + 86], 4, "dot"); f.t(b.cx + 20, 96, "フランジに添え板", 16.5, "blue", True); f.leader(b.cx + 20, 107, g + 4, y - 5, "blue")
    xc = c.x0 + 62; colside(f, xc, y - 52, y + H + 52, B); xr = xc + B / 2; hside(f, xr + 20, c.x1 - 16, y, H, tf, cutr=True); plate(f, xr, y + 24, 58, H - 48, GP, "teald", 1.8); bolts(f, [xr + 42], [y + 38, y + 62, y + 86], 4, "dot"); f.t(c.cx + 30, 96, "フランジは離れる", 16.5, WC, True); f.leader(c.cx - 10, 107, xr + 14, y + 4, WC)
    for p, t1, t2, col in ((a, "工場や現場で溶接", "曲げが伝わる", "teald"), (b, "現場はボルトだけ", "曲げが伝わる", "teald"), (c, "現場はボルトだけ", "曲げは伝わりにくい", WC)): f.t(p.cx, 362, t2, 18, col, True); f.t(p.cx, 388, t1, 16, "slate")
    F.append(f)


def f11():
    f = Fig("stg11_kouzou", 490, "鉄骨造では、剛接合とピン接合を選べます。", "計算での、代表的な扱い方です。木造でも、特別な金物で曲げを伝える工法があります。")
    a, b, c = f.panels(["鉄筋コンクリート造", "鉄骨造", "木造（軸組）"], ["n", "t", "n"], size=20.5)
    x, y = a.cx - 40, 150; concrete(f, x - 30, 84, 60, 236, CONC, None, n=40); concrete(f, x + 30, y, 148, 66, CONC, None, n=30); f.curve([(x - 30, 84), (x - 30, 320)], "navy", 2.4); f.curve([(x + 30, 84), (x + 30, y), (x + 178, y)], "navy", 2.4); f.curve([(x + 178, y + 66), (x + 30, y + 66), (x + 30, 320)], "navy", 2.4)
    for dx in (-18, 18): rebar(f, [(x + dx, 84), (x + dx, 320)])
    rebar(f, [(x + 178, y + 12), (x - 6, y + 12), (x - 6, y + 56)]); rebar(f, [(x + 178, y + 54), (x + 6, y + 54), (x + 6, y + 20)]); f.t(a.cx + 52, 116, "鉄筋が続く", 16.5, REBAR, True); f.leader(a.cx + 52, 128, a.cx + 40, y + 11, REBAR)
    r = conn(f, b.cx, 138, 54, 92, 8, L=74, kind="through", sides="l", bolt_n=3, up=52, dn=90); xr = b.cx + 27; hside(f, xr + 18, b.x1 - 12, 138, 92, 8, cutr=True); plate(f, xr, 158, 46, 52, GP, "teald", 1.8); bolts(f, [xr + 33], [170, 184, 198], 3.6, "dot"); f.t(b.cx - 74, 254, "剛接合", 16.5, "teald", True); f.t(b.cx + 82, 254, "ピン接合", 16.5, WC, True)
    X, Y = c.cx - 46, 152; f.rect(X + 24, Y, 160, 56, WOOD, "navy", 2.2); f.rect(X - 24, 84, 48, 236, "#f3e2c0", "navy", 2.2); f.rect(X - 2, Y + 14, 26, 28, "#e0c795", "navy", 1.6, dash="5 4"); f.line(X - 34, Y + 22, X + 92, Y + 22, "navy", 4); f.rect(X - 38, Y + 14, 8, 16, BOLT, "navy", 1.4); f.circle(X + 84, Y + 22, 6, BOLT, "navy", 1.6); f.t(c.cx + 48, 116, "金物で引き寄せる", 16.5, "navy", True); f.leader(c.cx + 30, 128, X + 52, Y + 20)
    for p, s1, s2, col in ((a, "一体に固まる → 剛接合", "コンクリートと鉄筋が連続する", "teald"), (b, "つなぎ方で選ぶ", "フランジをつなぐか、離すか", "navy"), (c, "ピン接合とみる", "柱と梁の間が、少し回る", WC)): f.t(p.cx, 346, s1, 17.5, col, True); f.t(p.cx, 373, s2, 15.5, "slate")
    F.append(f)


def f12():
    f = Fig("stg12_machigai", 566, "つなぎ方、図面とモデルの一致、ボルトまでのずれを確かめます。", "ピン接合でも、ボルトと溶接には、ずれによる小さな曲げがかかります。")
    ps = f.panels(["ボルトなら全部ピン", "図面とモデルが違う", "ピンは曲げがゼロ"], ["r", "r", "r"], size=19.5)
    for p in ps: f.rect(p.x0 + 4, 64, p.w - 8, 186, "#fdf1ed", None); f.rect(p.x0 + 4, 258, p.w - 8, 216, "#e9f6f1", None); f.cross(p.x0 + 24, 86); f.check(p.x0 + 24, 282)
    a, b, c = ps
    for y0, ok in ((92, 0), (286, 1)):
        x = a.cx - 78; hside(f, x, x + 74, y0 + 16, 84, 8, cutl=True); hside(f, x + 79, x + 158, y0 + 16, 84, 8, cutr=True); f.rect(x + 50, y0 + 36, 54, 44, SP, "blue", 1.6); bolts(f, [x + 62, x + 92], [y0 + 47, y0 + 69], 3.4, "dot")
        for yy in (y0 + 9, y0 + 100): f.rect(x + 34, yy, 86, 7, SP, "blue", 1.6); [f.line(x + 77 + q * k, yy - 4, x + 77 + q * k, yy + 11, "navy", 3.4) for q in (-1, 1) for k in (14, 28, 40)]
        f.t(a.cx, y0 + 130, "ピン接合と決めつける" if not ok else "フランジもつなぐので、剛接合", 16.5, "red" if not ok else "teald", True)
        if ok: f.t(a.cx, y0 + 158, "つないだ場所を見て決める", 15.5, "slate")
    for y0, ok in ((92, 0), (286, 1)):
        f.t(b.cx - 66, y0 + 10, "モデル", 15.5, "slate"); f.t(b.cx + 66, y0 + 10, "図面", 15.5, "slate"); x = b.cx - 108; f.mem((x, y0 + 26), (x, y0 + 96), 5); f.mem((x + 8, y0 + 56), (x + 84, y0 + 56), 5); pin_mark(f, x + 9, y0 + 56, 7); X = b.cx + 20; cut(f, X, y0 + 26, 26, 74, COLF, "navy", "tb", 1.8, 4); g = 2 if not ok else 14; hside(f, X + 26 + g, X + 110, y0 + 34, 56, 6, cutr=True); plate(f, X + 26, y0 + 46, 34, 32, GP, "teald", 1.6); bolts(f, [X + 50], [y0 + 54, y0 + 70], 3.2, "dot")
        if not ok: [f.poly([(X + 22, yy), (X + 33, yy), (X + 27.5, yy + 9)], "red") for yy in (y0 + 31, y0 + 81)]
        f.t(b.cx, y0 + 130, "モデルはピン、図面は溶接" if not ok else "モデルも図面もピン", 16.5, "red" if not ok else "teald", True)
        if ok: f.t(b.cx, y0 + 158, "計算の仮定と、納まりをそろえる", 15.5, "slate")
    for y0, ok in ((92, 0), (286, 1)):
        X = c.cx - 92; cut(f, X, y0 + 14, 14, 92, "#b8c4d1", "navy", "tb", 1.8, 4); hside(f, X + 40, X + 176, y0 + 22, 76, 7, cutr=True); plate(f, X + 14, y0 + 36, 76, 48, GP, "teald", 1.8); bolts(f, [X + 74], [y0 + 47, y0 + 60, y0 + 73], 3.4, "dot")
        if ok: f.arrow(X + 74, y0 + 8, X + 74, y0 + 34, "blue", 3.6, 10); f.t(X + 96, y0 + 10, "60 kN", 16.5, "blue", True, "l"); f.dim(X + 14, X + 74, y0 + 112, "60 mm", "red", 15.5, ext=None); f.t(c.cx, y0 + 152, "60×0.06 ＝ 3.6 kN・m", 17, "teald", True); f.t(c.cx, y0 + 176, "ボルトと溶接の計算に入れる", 15.5, "slate")
        else: f.t(c.cx, y0 + 130, "ずれによる曲げを忘れる", 16.5, "red", True)
    F.append(f)


def f13():
    f = Fig("stg13_mondai", 398, None); a, b, c = f.panels(["A", "B", "C"], ["o", "o", "o"], bottom=344); y, H, tf, B = 130, 118, 9, 54
    conn(f, a.x0 + 62, y, B, H, tf, L=170, kind="through", sides="r", bolt_n=3, up=46, dn=46)
    xc = b.x0 + 62; colside(f, xc, y - 46, y + H + 46, B); xr = xc + B / 2; hside(f, xr + 20, b.x1 - 16, y, H, tf, cutr=True); plate(f, xr, y + 22, 58, H - 44, GP, "teald", 1.8); bolts(f, [xr + 42], [y + 36, y + 59, y + 82], 4, "dot")
    r = conn(f, c.x0 + 62, y, B, H, tf, L=62, kind="through", sides="r", bolt_n=3, up=46, dn=46, web="none"); g = r["x1"]; f.rect(g - 8, y - 9, 20, H + 18, "white", None); stub(f, g - 20, g, y, H, tf); hside(f, g + 5, c.x1 - 16, y, H, tf, cutr=True)
    for yy in (y - 7, y + H): f.rect(g - 50, yy, 104, 7, SP, "blue", 1.8); [f.line(g + 2 + q * k, yy - 5, g + 2 + q * k, yy + 12, "navy", 4) for q in (-1, 1) for k in (16, 32, 46)]
    f.rect(g - 30, y + 22, 64, H - 44, SP, "blue", 1.8); bolts(f, [g - 16, g + 20], [y + 36, y + 59, y + 82], 4, "dot")
    for p, s in ((a, "フランジを溶接、ウェブはボルト"), (b, "ウェブだけをボルト"), (c, "フランジもウェブも、添え板とボルト")): f.t(p.cx, 326, s, 16, "navy", True, maxw=p.w - 10)
    f.t(470, 366, "A・B・C は、それぞれ剛接合ですか、ピン接合ですか？", 19, "navy", True); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
