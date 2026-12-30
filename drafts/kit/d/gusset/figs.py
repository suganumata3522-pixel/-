# -*- coding: utf-8 -*-
"""ガセットプレート — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *; from ks import *
F = []
WC = "#b24d0c"
GP, SP, ST, RB, FL, DI = "#a5dccf", "#b9d6ef", "#d8c9ec", "#f8dca8", "#f3b8aa", "#8ea2b6"      # 板の色：ガセット・スプライス・スチフナー・リブ・フィラー・ダイアフラム（全部の図で共通）
T30 = math.tan(math.radians(30))


class Fig(Fig):
    """数式の = と × の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("\\approx ", "≒").replace("×", "\\,×\\,").replace("=", "\\,=\\,").replace("≒", "\\,≒\\,"), *a, **k)


def cut(f, x, y, w, h, fill, c, ends, sw=2.2, z=5):
    """端が続く板。ends に含む側（t b l r）だけを破断線にする"""
    f.rect(x, y, w, h, fill, None)
    for k, a in dict(t=(x, y, x + w, y), b=(x, y + h, x + w, y + h), l=(x, y, x, y + h), r=(x + w, y, x + w, y + h)).items():
        if k not in ends: f.line(*a, c, sw, cap="square")
    for k in ends: zigh(f, x, x + w, y if k == "t" else y + h, c, sw, z) if k in "tb" else zig(f, x if k == "l" else x + w, y, y + h, c, sw, z)


class Brace:
    """右上へ伸びるブレースの向きの座標。(wx,wy)=軸線の起点、th=角度、u=軸線に沿った距離、v=軸線から右下への距離"""
    def __init__(s, wx, wy, th): s.w, s.c, s.s = (wx, wy), math.cos(math.radians(th)), math.sin(math.radians(th))
    def __call__(s, u, v=0): return (s.w[0] + u * s.c + v * s.s, s.w[1] - u * s.s + v * s.c)
    def band(s, f, u0, u1, w, fill=STEEL, end=True, op=None):
        """ブレース本体。u1 側は続く"""
        h = w / 2; f.poly([s(u0, -h), s(u1, -h), s(u1, h), s(u0, h)], fill, None); f.curve([s(u1, -h), s(u0, -h), s(u0, h), s(u1, h)], "navy", 2.2)
        f.curve([s(u1, -h - 4), s(u1, -8), s(u1 + 5, -4), s(u1 - 5, 4), s(u1, 8), s(u1, h + 4)], "navy", 2)
        f.curve([s(u0, h * 0.62), s(u1, h * 0.62)], "navy", 1.4)
    def bolts(s, f, us, r, v=0, kind="hex"):
        for u in us: a = s(u, v); bolts(f, [a[0]], [a[1]], r, kind)


def corner(f, X, Y, B, H, gw, gh, ue, hw, th, up, rt, dn=40, lf=36, wy=None, wx=None):
    """柱（右面 X）と梁（上面 Y）の角に付くガセット。戻り値=Brace"""
    cut(f, X - B, Y - up, B, up + H + dn, COLF, "navy", "tb", 2.4); hside(f, X, X + rt, Y, H, 8, cutr=True)
    b = Brace(X - B / 2 if wx is None else wx, Y + H / 2 if wy is None else wy, th); f.poly([(X, Y), (X, Y - gh), b(ue, -hw), b(ue, hw), (X + gw, Y)], GP, "teald", 2.4); return b


def f01():
    f = Fig("gsp01_toha", 470, "ガセットは向きの違う部材を、スプライスは同じ部材どうしをつなぐ板です。", "ガセットは柱や梁に溶接しておき、ブレースをボルトで留めます。スプライスは両側をボルトで留めます。")
    a, b = f.panels(["ガセットプレート", "スプライスプレート（添え板）"], ["t", "n"]); X, Y = a.x0 + 142, 318
    br = corner(f, X, Y, 60, 42, 150, 138, 232, 34, 42, 232, 262, 18); br.band(f, 122, 356, 34); br.bolts(f, (144, 176, 208), 7)
    f.t(X - 30, 142, "柱", 18, "navy", True); f.t(X + 226, Y + 21, "梁", 18, "navy", True); q = br(306, -34); f.t(q[0] - 4, q[1] - 6, "ブレース", 18, "navy", True, "r"); f.t(X + 172, 262, "ガセット", 17, "teald", True, "l"); f.t(X + 172, 285, "プレート", 17, "teald", True, "l"); f.leader(X + 168, 278, X + 122, 296, "teald")
    y, H, cx = 166, 96, b.cx; hside(f, b.x0 + 26, cx - 4, y, H, 9, cutl=True); hside(f, cx + 4, b.x1 - 26, y, H, 9, cutr=True)
    f.rect(cx - 78, y - 9, 156, 9, SP, "blue", 2); f.rect(cx - 78, y + H, 156, 9, SP, "blue", 2); f.rect(cx - 48, y + 20, 96, H - 40, SP, "blue", 2.2); f.line(cx - 4, y + 20, cx - 4, y + H - 20, "blue", 1.2, "4 3"); f.line(cx + 4, y + 20, cx + 4, y + H - 20, "blue", 1.2, "4 3")
    bolts(f, [cx - 34, cx - 17, cx + 17, cx + 34], [y + 31, y + 48, y + 65], 4, "dot"); [f.line(cx + q * k, yy - 6, cx + q * k, yy + 15, "navy", 4) for q in (-1, 1) for k in (18, 36, 54, 68) for yy in (y - 9, y + H - 6)]
    f.t(b.x0 + 84, y + 48, "梁", 18, "navy", True); f.t(b.x1 - 84, y + 48, "梁", 18, "navy", True); f.t(cx, 108, "スプライスプレート", 17, "blue", True); f.leader(cx, 120, cx - 6, y - 5, "blue"); f.t(cx, 314, "同じ梁を、途中で1本に継ぐ", 17.5, "navy", True); f.t(cx, 342, "（黒い点と黒い棒は高力ボルト）", 15.5, "slate"); F.append(f)


def f02():
    f = Fig("gsp02_zentai", 560, "鉄骨の板は、付く場所と役割で名前が変わります。", "柱は角形鋼管、梁はH形鋼の例です。フィラープレートは、継手にすき間があるときだけ入ります。")
    f.panels("1つの骨組で見る、板の名前", ["n"], divider=False); xl, xr, B, y, H, g = 208, 700, 46, 196, 50, 424; C = (xl + xr) / 2
    f.rect(40, g + 26, 860, 24, CONC, "navy", 1.8)
    for x in (xl, xr):
        cut(f, x - B / 2, 118, B, g - 118, COLF, "navy", "t", 2.4)
    # 梁とスプライス
    q1, q2 = xl + B / 2 + 98, xr - B / 2 - 150; hside(f, xl + B / 2, q1 - 2, y, H, 7); hside(f, q1 + 2, q2 - 2, y, H, 7); hside(f, q2 + 2, xr - B / 2, y, H, 7)
    for q in (q1, q2):
        f.rect(q - 34, y - 6, 68, 6, SP, "blue", 1.8); f.rect(q - 34, y + H, 68, 6, SP, "blue", 1.8); f.rect(q - 22, y + 12, 44, H - 24, SP, "blue", 2); bolts(f, [q - 13, q + 13], [y + 19, y + 31], 3.4, "dot")
    # 梁の上に立つ柱とスチフナー
    cut(f, C - 15, 128, 30, y - 128, COLF, "navy", "t", 2.2); [f.rect(C + q * 12 - 4, y + 7, 8, H - 14, ST, "purple", 1.8) for q in (-1, 1)]; f.rect(C - 24, y - 7, 48, 7, "#9fb0c2", "navy", 1.8)
    # ブレース
    x0, y0, x1, y1 = xl, g + 8, xr, y + H / 2; th = math.degrees(math.atan2(y0 - y1, x1 - x0)); L = math.hypot(x1 - x0, y1 - y0); br = Brace(x0, y0, th)
    X, Yb = xl + B / 2, g; f.poly([(X, Yb), (X, Yb - 62), br(118, -15), br(118, 15), (X + 88, Yb)], GP, "teald", 2.2); X2, Y2 = xr - B / 2, y + H; f.poly([(X2, Y2), (X2, Y2 + 84), br(372, 15), br(372, -15), (X2 - 88, Y2)], GP, "teald", 2.2)
    h = 9; f.poly([br(62, -h), br(422, -h), br(422, h), br(62, h)], STEEL, "navy", 2); f.curve([br(62, 4), br(422, 4)], "navy", 1.2); br.bolts(f, (74, 90, 106, 380, 396, 412), 3.6, kind="dot")
    for x in (xl, xr):
        for v in (y + 3.5, y + H - 3.5): f.rect(x - B / 2 - 8, v - 6, B + 16, 12, DI, "navy", 1.8)
    # 柱脚
    for x in (xl, xr):
        f.rect(x - 56, g, 112, 11, "#9fb0c2", "navy", 2); f.rect(x - 52, g + 11, 104, 15, "#d9d3c4", "navy", 1.4)
        for q in (-1, 1): f.rect(x + q * 44 - 3, g - 14, 6, 14, BOLT, "navy", 1.4)
        qs = (-1,) if x == xl else (-1, 1)
        for q in qs: f.poly([(x + q * B / 2, g), (x + q * B / 2, g - 34), (x + q * (B / 2 + 14), g)], RB, WC, 1.8)
    lab = lambda x, yy, s, c, a, p: (f.t(x, yy, s, 17, c, True, a), f.leader(*p, c))
    lab(24, 150, "ダイアフラム", "navy", "l", (90, 163, xl - B / 2 - 4, y + 3)); lab(q1 - 34, 90, "スプライスプレート", "blue", "m", (q1 - 28, 102, q1 - 12, y - 3)); lab(C + 92, 118, "スチフナー", "purple", "l", (C + 90, 124, C + 14, y + 16)); f.t(C, 90, "梁の上に立つ柱", 15.5, "slate"); f.line(C, 101, C, 118, "slate", 1.3)
    lab(796, 300, "ガセット", "teald", "l", (790, 300, X2 - 14, Y2 + 48)); f.t(796, 323, "プレート", 17, "teald", True, "l"); f.t(C + 62, 366, "ブレース", 17, "navy", True, "l"); lab(24, 378, "リブプレート", "#b24d0c", "l", (94, 391, xl - B / 2 - 6, g - 9)); lab(796, 392, "ベース", "slate", "l", (790, 394, xr + 50, g + 5)); f.t(796, 415, "プレート", 17, "slate", True, "l"); f.t(C, g + 38, "基礎", 15.5, "slate"); F.append(f)


def f03():
    f = Fig("gsp03_kobari", 456, "ガセットの片方は溶接し、もう片方はボルトで留めます。", "小梁を留める例です。大梁は、小梁と直角の向きにかかっています。")
    a, b = f.panels(["大梁の切り口と、小梁を横から見た図", "上から見た切り口（ウェブの高さで切る）"], ["n", "t"], [1, 1], size=18.5); cx, y, H = a.x0 + 118, 104, 210
    xe = cx + 74 + 60; f.poly([(cx + 5, y + 14), (cx + 58, y + 14), (cx + 68, y + 36), (xe, y + 36), (xe, y + 132), (cx + 68, y + 132), (cx + 5, y + H - 14)], GP, "teald", 2.2); f.hsec(cx, y + H / 2, H, 130, 10, 14); f.t(cx - 38, y + H / 2, "大梁", 17.5, "navy", True)
    x0 = cx + 74; f.poly([(x0, y + 20), (a.x1 - 14, y + 20), (a.x1 - 14, y + 148), (x0, y + 148)], STEEL, None)
    for v in (20, 29, 139, 148): f.line(x0, y + v, a.x1 - 14, y + v, "navy", 2.2)
    f.line(x0, y + 20, x0, y + 148, "navy", 2.2); zig(f, a.x1 - 14, y + 20, y + 148); f.curve([(x0, y + 36), (xe, y + 36), (xe, y + 132), (x0, y + 132)], "teal", 2, "5 4"); bolts(f, [x0 + 30], [y + 54, y + 84, y + 114], 6)
    f.t(a.x1 - 70, y + 84, "小梁", 17.5, "navy", True); f.t(a.x1 - 6, 334, "ガセットプレート", 17, "teald", True, "r"); f.leader(a.x1 - 142, 328, cx + 32, y + 148, "teald")
    X = b.x0 + 108; yc = 200; cut(f, X - 13, 84, 26, 236, "#b8c4d1", "navy", "tb"); f.t(X - 26, 112, "大梁の", 16.5, "navy", True, "r"); f.t(X - 26, 135, "ウェブ", 16.5, "navy", True, "r")
    f.rect(X + 13, yc, 176, 24, GP, "teald", 2.4); fillet(f, X + 13, yc, 22, "ne"); fillet(f, X + 13, yc + 24, 22, "se"); cut(f, X + 80, yc - 20, b.x1 - 14 - X - 80, 20, STEEL, "navy", "r"); bolt(f, X + 134, yc - 20, yc + 24, 20)
    f.t(X + 30, 134, "工場で溶接", 17.5, WC, True, "l"); f.leader(X + 58, 146, X + 20, yc - 8, WC); f.t(X + 150, 112, "現場でボルト", 17.5, "navy", True, "l"); f.leader(X + 176, 124, X + 146, yc - 32); f.t(X + 170, 276, "小梁のウェブ", 16.5, "navy", True, "l"); f.leader(X + 236, 264, X + 250, yc - 10); f.t(X + 30, 300, "ガセットプレート", 16.5, "teald", True, "l"); f.leader(X + 66, 288, X + 62, yc + 14, "teald"); F.append(f)


def f04():
    f = Fig("gsp04_splice", 506, "梁の継手では、ふつう、フランジもウェブも両側から板で挟みます。", "せいやボルトの数は一例です。切り口の図では、ボルトを省いています。")
    a, b = f.panels(["横から見た図", "切り口（継手の位置）"], ["n", "t"], [1.05, 1]); cx, y, H, tf = a.cx, 134, 190, 14
    hside(f, a.x0 + 16, cx - 4, y, H, tf, cutl=True); hside(f, cx + 4, a.x1 - 16, y, H, tf, cutr=True)
    for yy in (y - 12, y + tf, y + H - tf - 12, y + H): f.rect(cx - 120, yy, 240, 12, SP, "blue", 2)
    f.rect(cx - 70, y + 40, 140, H - 80, SP, "blue", 2.4); f.line(cx - 4, y + 40, cx - 4, y + H - 40, "blue", 1.3, "5 4"); f.line(cx + 4, y + 40, cx + 4, y + H - 40, "blue", 1.3, "5 4"); bolts(f, [cx - 50, cx - 25, cx + 25, cx + 50], [y + 58, y + 95, y + 132], 6, "tor")
    for q in (-1, 1):
        for k in (24, 52, 80, 106):
            for t0, t1 in ((y - 12, y + tf + 12), (y + H + 12, y + H - tf - 12)):
                s = 1 if t1 > t0 else -1; f.rect(cx + q * k - 7, min(t0, t0 - s * 7), 14, 7, BOLT, "navy", 1.4); f.rect(cx + q * k - 7, min(t1, t1 + s * 8), 14, 8, BOLT, "navy", 1.4); f.line(cx + q * k, t0, cx + q * k, t1, "navy", 1.3, "4 3")
    f.t(a.x0 + 60, y + H / 2, "梁", 18, "navy", True); f.t(a.x1 - 60, y + H / 2, "梁", 18, "navy", True); f.t(cx, 88, "高力ボルト", 16.5, "navy", True); f.leader(cx + 46, 92, cx + 78, y - 16); f.t(cx, 370, "部材どうしは、すき間をあけて向き合う", 16, "slate")
    X, h, bw, tw_ = b.cx - 30, 226, 160, 14; y0 = 104; f.hsec(X, y0 + 12 + h / 2 + 6, h, bw, tw_, 18); t = y0 + 18; bt = t + h
    f.rect(X - bw / 2, t - 14, bw, 14, SP, "blue", 2.2); f.rect(X - bw / 2, bt, bw, 14, SP, "blue", 2.2)
    for q in (-1, 1):
        w = 54; x = X + q * (bw / 2 - w) if q > 0 else X - bw / 2
        for yy in (t + 18, bt - 18 - 14): f.rect(x, yy, w, 14, SP, "blue", 2.2)
        xw = X + q * tw_ / 2; f.rect(min(xw, xw + q * 11), t + 54, 11, h - 108, SP, "blue", 2.2)
    xr = b.x1 - 6
    for yy, s, n, p in ((112, "外側", "1枚", (X + bw / 2 - 6, t - 7)), (178, "内側", "2枚", (X + bw / 2 - 10, t + 25)), (246, "ウェブの両側", "2枚", (X + tw_ / 2 + 6, t + 118))):
        f.t(xr, yy, s + " " + n, 17.5, "blue", True, "r"); f.leader(xr - tw(s + " " + n, 17.5, True) - 6, yy + 2, *p, "blue")
    f.t(X, 384, "フランジ（1＋2）× 上下 ＋ ウェブ 2 ＝ 8枚", 17, "blue", True, maxw=b.w - 10); F.append(f)


def f05():
    f = Fig("gsp05_mensu", 430, "両側から挟むと摩擦面が2つになり、ボルト1本で伝えられる力は2倍になります。", "ボルトの締める力と、板の表面の状態が同じ場合の比較です。")
    a, b = f.panels(["片側だけに板を当てる", "両側から挟む"], ["n", "t"])
    for p, two in ((a, 0), (b, 1)):
        y, t, ts = 172, 32, 24; x0, x1 = p.x0 + 54, p.x1 - 54; cx = p.cx
        cut(f, x0, y, cx + 74 - x0, t, STEEL, "navy", "l"); cut(f, cx - 74, y + t, x1 - cx + 74, ts, SP, "blue", "r")
        if two: cut(f, cx - 74, y - ts, x1 - cx + 74, ts, SP, "blue", "r")
        bolt(f, cx, y - ts if two else y, y + t + ts, 24)
        for v in ((y + t, y) if two else (y + t,)):
            for u, w in ((cx - 72, cx - 14), (cx + 14, cx + 72)): f.line(u, v, w, v, "red", 6)
        f.arrow(x0 - 8, y + t / 2, x0 - 48, y + t / 2, "teal", 5); f.t(x0 - 26, y - 14, "引く", 16.5, "teald", True)
        for v in ((y + t + ts / 2, y - ts / 2) if two else (y + t + ts / 2,)): f.arrow(x1 + 8, v, x1 + 46, v, "teal", 5 if not two else 3.4, 13 if not two else 10)
        f.t(x0 + 6, y + t + 20, "部材", 16.5, "navy", True, "l"); f.t(x1 - 6, y - ts - 18 if two else y + 8, "添え板", 16.5, "blue", True, "r")
        f.leader(cx - 46, 288, cx - 44, y + t + 3, "red"); f.t(cx, 300, "摩擦面は 2つ" if two else "摩擦面は 1つ", 19, "red", True)
    F.append(f)


def f06():
    f = Fig("gsp06_stiffener", 480, "スチフナーは、力の集まる所や薄いウェブに付けて、板の変形を防ぎます。", "紫の板がスチフナーです。ふつう、ウェブの両側に溶接します。")
    a, b, c = f.panels(["荷重の真下に入れる", "柱に水平に入れる", "間隔をあけて入れる"], ["n", "n", "n"], size=20)
    y, H = 178, 122; hside(f, a.x0 + 14, a.x1 - 14, y, H, 11, cutl=True, cutr=True); cut(f, a.cx - 21, 108, 42, y - 108, COLF, "navy", "t"); f.arrow(a.cx + 54, 104, a.cx + 54, 158, "orange", 5); f.t(a.cx + 66, 126, "大きな力", 17, WC, True, "l"); [f.rect(a.cx + q * 17 - 5, y + 11, 10, H - 22, ST, "purple", 2.2) for q in (-1, 1)]
    f.t(a.x0 + 60, y + H / 2, "梁", 17.5, "navy", True); f.t(a.cx, 334, "集まった力を受け止め、", 17, "purple", True); f.t(a.cx, 358, "ウェブがつぶれるのを防ぐ", 17, "purple", True)
    X, B, tf = b.cx - 46, 96, 11; f.rect(X - B / 2, 84, B, 224, STEEL, None)
    for u in (-B / 2, -B / 2 + tf, B / 2 - tf, B / 2): f.line(X + u, 84, X + u, 308, "navy", 2.2)
    zigh(f, X - B / 2, X + B / 2, 84); zigh(f, X - B / 2, X + B / 2, 308); y2, H2 = 136, 118; hside(f, X + B / 2, b.x1 - 14, y2, H2, 11, cutr=True)
    for v in (y2, y2 + H2 - 11): f.rect(X - B / 2 + tf, v, B - 2 * tf, 11, ST, "purple", 2.2)
    f.t(X, y2 + H2 / 2, "柱", 17.5, "navy", True); f.t(b.x1 - 62, y2 + H2 / 2, "梁", 17.5, "navy", True); f.t(b.cx, 334, "梁のフランジの力を", 17, "purple", True); f.t(b.cx, 358, "H形鋼の柱へ渡す", 17, "purple", True); f.t(b.x0 + 4, 112, "H形鋼", 15.5, "slate", a="l")
    y3, H3 = 128, 172; hside(f, c.x0 + 14, c.x1 - 14, y3, H3, 11, cutl=True, cutr=True); xs = [c.cx + k * 72 for k in (-1.5, -0.5, 0.5, 1.5)]; [f.rect(x - 5, y3 + 11, 10, H3 - 22, ST, "purple", 2.2) for x in xs]
    f.arrow(xs[1] + 7, 104, xs[2] - 7, 104, "slate", 1.8, 8, both=True); [f.line(x, 98, x, y3 - 3, "slate", 1.1) for x in xs[1:3]]; f.t(c.cx, 86, "間隔", 16, "slate"); f.t(c.cx, y3 + H3 / 2, "ウェブ", 16.5, "navy", True); f.t(c.cx, 334, "ウェブを小さく区切り、", 17, "purple", True); f.t(c.cx, 358, "波打つのを防ぐ", 17, "purple", True); F.append(f)


def f07():
    f = Fig("gsp07_rib", 460, "リブプレートは、板が曲がるのを抑える、三角形に近い板です。", "柱が引き上げられるときの柱脚です。変形は大きく描いています。")
    a, b = f.panels(["リブなし：板が曲がる", "リブあり：曲がりにくい"], ["r", "t"]); B, La, Le, yb, t = 84, 62, 26, 300, 14
    for p, d in ((a, 26), (b, 0)):
        X = p.cx; f.rect(X - 172, yb + t + (0), 344, 46, CONC, "navy", 2); xs = [i * 2.0 for i in range(int((B / 2 + La + Le) / 2) + 1)]
        def w(x):
            u = max(0.0, x - B / 2)
            if u <= La: z = u / La; return d * (1 - z * z * (3 - z) / 2)
            return -d * 1.5 / La * (u - La)
        if not d: pts = [(X - B / 2 - La - Le, yb), (X + B / 2 + La + Le, yb), (X + B / 2 + La + Le, yb + t), (X - B / 2 - La - Le, yb + t)]
        else:
            lim = lambda x: max(w(x), 0.0); L = [(X + s * x, yb - lim(x)) for s, xx in ((-1, reversed(xs)), (1, xs)) for x in xx]; pts = L + [(q[0], q[1] + t) for q in reversed(L)]
        f.poly(pts, "#9fb0c2", "navy", 2.2); cut(f, X - B / 2, 138 - d, B, yb - 138, COLF, "navy", "t", 2.4)
        for s in (-1, 1): x = X + s * (B / 2 + La); f.rect(x - 5, yb - 24, 10, 24 + t + 34, "#dbe3ec", "navy", 1.6); f.rect(x - 11, yb - 13, 22, 11, BOLT, "navy", 1.6)
        if not d:
            for s in (-1, 1): f.poly([(X + s * B / 2, yb), (X + s * B / 2, yb - 86), (X + s * (B / 2 + 14), yb - 86), (X + s * (B / 2 + 45), yb - 12), (X + s * (B / 2 + 45), yb)], RB, WC, 2.2)
            f.t(X + B / 2 + 74, 196, "リブ", 17.5, WC, True, "l"); f.t(X + B / 2 + 74, 219, "プレート", 17.5, WC, True, "l"); f.leader(X + B / 2 + 70, 210, X + B / 2 + 20, 238, WC)
        else: f.t(X + B / 2 + 66, 212, "ベースプレート", 16.5, "red", True, "l"); f.t(X + B / 2 + 66, 235, "が曲がる", 16.5, "red", True, "l"); f.leader(X + B / 2 + 62, 226, X + B / 2 + 14, 280, "red")
        f.arrow(X, 130 - d, X, 94 - d, "orange", 5, 12); f.t(X + 16, 104 - d, "引き上げる力", 17, WC, True, "l"); f.t(X - B / 2 - La - 12, 250, "アンカーボルト", 15.5, "slate", a="r", maxw=112); f.leader(X - B / 2 - La - 24, 260, X - B / 2 - La - 4, yb - 18); f.t(X - 130, yb + t + 25, "基礎", 16, "slate")
    F.append(f)


def f08():
    f = Fig("gsp08_filler", 446, "継ぐ板の厚さが違うときは、できるすき間をフィラープレートで埋めます。", "厚さ 13 mm と 9 mm のフランジを継ぐ例です。内側の面をそろえ、ボルトは省いています。")
    a, b = f.panels(["そのまま継ぐ：すき間ができる", "フィラーを入れる：板が密着する"], ["r", "t"]); s = 4.0; y1 = 236
    for p, ok in ((a, 0), (b, 1)):
        x0, x1, cx = p.x0 + 22, p.x1 - 22, p.cx; t1, t2 = 13 * s, 9 * s; cut(f, x0, y1 - t1, cx - 5 - x0, t1, STEEL, "navy", "l"); cut(f, cx + 5, y1 - t2, x1 - cx - 5, t2, STEEL, "navy", "r"); f.t(x0 + 62, y1 - t1 / 2, "13 mm", 17.5, "navy", True); f.t(x1 - 62, y1 - t2 / 2, "9 mm", 17.5, "navy", True)
        f.rect(cx - 124, y1 - t1 - 32, 248, 32, SP, "blue", 2.2); f.t(cx, y1 - t1 - 16, "外側の添え板", 16, "blue", True); f.rect(cx - 124, y1, 248, 32, SP, "blue", 2.2); f.t(cx, y1 + 16, "内側の添え板", 16, "blue", True)
        if ok: f.rect(cx + 5, y1 - t1, 119, 4 * s, FL, "red", 2); f.t(cx + 76, 100, "フィラープレート 4 mm", 17.5, "red", True); f.line(cx + 158, 112, cx + 158, y1 - t1 + 8, "red", 1.5); f.line(cx + 158, y1 - t1 + 8, cx + 118, y1 - t1 + 8, "red", 1.5); f.circle(cx + 118, y1 - t1 + 8, 3, "red", None); f.check(p.x0 + 44, 312, 11); f.t(p.x0 + 66, 312, "すき間がなくなり、摩擦が効く", 18, "teald", True, "l")
        else: f.rect(cx + 6, y1 - t1 + 2, 117, 4 * s - 3, "white", None); f.t(cx + 76, 100, "すき間 13 − 9 ＝ 4 mm", 17.5, "red", True); f.line(cx + 158, 112, cx + 158, y1 - t1 + 8, "red", 1.5); f.line(cx + 158, y1 - t1 + 8, cx + 104, y1 - t1 + 8, "red", 1.5); f.circle(cx + 104, y1 - t1 + 8, 3, "red", None); f.cross(p.x0 + 44, 312, 9); f.t(p.x0 + 66, 312, "板が離れていて、摩擦が効かない", 18, "red", True, "l")
        f.t(p.cx, 344, "すき間が 1 mm を超えるときに入れる" if ok else "締めても、押さえる力が正しく伝わらない", 15.5, "slate")
    F.append(f)


def f09():
    f = Fig("gsp09_nagare", 530, "ブレースの力は、ボルト → ガセット → 溶接 の順に、柱と梁へ伝わります。", "ブレースの軸線を、柱と梁の軸線の交点に合わせます。一点鎖線が、それぞれの軸線です。")
    f.panels("ブレースが引っ張られるときの力の道すじ", ["n"], divider=False); X, Y, B, H = 250, 350, 76, 56; br = corner(f, X, Y, B, H, 232, 176, 330, 52, 36, 276, 420, 28); W = br.w
    for q in ((X, Y, X, Y - 176), (X, Y, X + 232, Y)): f.line(*q, WELD, 8)
    br.band(f, 172, 440, 46); br.bolts(f, (198, 246, 294), 10); f.line(W[0], 78, W[0], 432, "slate", 1.6, CHAIN); f.line(164, W[1], 668, W[1], "slate", 1.6, CHAIN); p0, p1 = br(-46), br(170); f.line(*p0, *p1, "red", 2, CHAIN); f.circle(*W, 6, "red", "white", 1.6)
    f.arrow(*br(456), *br(522), "teal", 6, 15); f.t(648, 82, "引く力", 18, "teald", True, "l")
    for u in (198, 246, 294): f.arrow(*br(u - 12, 32), *br(u - 54, 62), "navy", 1.8, 8, "3 4"); f.arrow(*br(u - 12, -32), *br(u - 54, -62), "navy", 1.8, 8, "3 4")
    f.t(158, 410, "交点", 17, "red", True, "r"); f.line(161, 406, W[0] - 6, W[1] + 3, "red", 1.4)
    for yy, t, c, q in ((160, "① ブレース", "navy", br(404, 14)), (214, "② ボルト", "navy", (br(294)[0] + 13, br(294)[1])), (268, "③ ガセットプレート", "teald", (X + 204, Y - 34)), (322, "④ 溶接", WC, (X + 204, Y - 2))): f.t(618, yy, t, 18.5, c, True, "l"); f.leader(612, yy + 1, *q, c)
    f.lines(690, 376, ["板の中の矢印は、", "力が伝わる道すじです。", "引かれる向きではありません。"], 15.5, "slate", a="l", lh=1.45)
    f.t(X - B - 14, 196, "⑤ 柱と梁", 18.5, "navy", True, "r"); f.leader(X - B - 52, 208, X - B + 12, 236); F.append(f)


def gfan(f, cx, cy, s, n, gw=240, t=(1, 1), p=60, bw=75, pull=True, full=None, lx=52, rx=40):
    """横向きに置いたガセットと、30°の広がり。cx=最後（左端）のボルト、cy=軸線、s=px/mm、n=ボルトの数、gw=板の幅(mm)。左が溶接側"""
    h = gw * s / 2; L = (n - 1) * p * s; x1 = cx + L; we = L * T30
    f.poly([(cx - lx * s, cy - h), (cx + 6 * s, cy - h), (x1 + rx * s, cy - 48 * s), (x1 + rx * s, cy + 48 * s), (cx + 6 * s, cy + h), (cx - lx * s, cy + h)], GP, "teald", 2.4)
    f.poly([(x1, cy), (cx, cy - we), (cx, cy + we)], "#e3f5ef", None); return h, L, x1, we


def f10():
    f = Fig("gsp10_yuukou", 516, "ガセットの引張は、板の全幅ではなく、30° に広がった有効幅で確かめます。", "30° は、よく使われる考え方です。採用する指針で確認します。")
    a, b = f.panels(["力が 30° ずつ広がる", "厚さ 9 mm の計算例"], ["n", "t"], [1.12, 1]); s = 1.12; cx, cy = a.x0 + 146, 224; h, L, x1, we = gfan(f, cx, cy, s, 3)
    f.line(cx - 52 * s, cy - h, cx - 52 * s, cy + h, WELD, 7); bh = 37 * s; cut(f, cx - 40 * s, cy - bh, a.x1 - 86 - cx + 40 * s, 2 * bh, "none", "navy", "r", 1.8)
    for q in (-1, 1): f.line(x1, cy, cx, cy + q * we, "red", 2.2, "7 5")
    f.line(cx, cy - we, cx, cy + we, "red", 4); bolts(f, [cx + k * 60 * s for k in range(3)], [cy], 10, "tor"); f.arrow(a.x1 - 74, cy, a.x1 - 14, cy, "teal", 6, 14)
    f.t(a.x1 - 42, cy - 24, "150 kN", 17, "teald", True); angle(f, x1, cy, 46, 150, 180, None, "red", 2.2); f.t(x1 - 5, cy - 27, "30°", 16, "red", True)
    f.dim(cx, cx + 60 * s, cy + bh + 18, "60", ext=cy + 14); f.dim(cx + 60 * s, x1, cy + bh + 18, "60", ext=cy + 14); f.vdim(cx - 74 * s, cy - we, cy + we, "139", "red", 17, "l", ext=cx - 4); f.t(cx - 52 * s, cy + h + 20, "溶接した側", 16, WC, True)
    f.t(x1 + 18, cy - h + 6, "最初のボルト", 16, "navy", True, "l"); f.leader(x1 + 62, cy - h + 18, x1 + 11, cy - 8); f.t(cx + 6, cy - h - 22, "最後のボルト", 16, "navy", True); f.leader(cx + 6, cy - h - 11, cx + 2, cy - 12); f.t(a.x1 - 4, cy + 60, "ブレース", 16.5, "navy", True, "r"); 
    f.t(b.x0 + 12, 84, "① 有効幅", 17, "navy", True, "l"); f.eq(b.cx, 116, "2×120×\\,tan30°≒138.6\\,mm", 19.5, "red"); f.line(b.x0 + 12, 146, b.x1 - 12, 146, "line", 1.5)
    f.t(b.x0 + 12, 170, "② 孔を引いた断面積", 17, "navy", True, "l"); f.eq(b.cx, 202, "(138.6−22)×9≒1049\\,mm^2", 19.5); f.line(b.x0 + 12, 232, b.x1 - 12, 232, "line", 1.5)
    f.t(b.x0 + 12, 256, "③ 応力度", 17, "navy", True, "l"); f.eq(b.cx, 302, "\\frac{150000}{1049}≒143\\,N/mm^2", 20); f.t(b.cx, 356, "短期の許容 235 以下なので、OK", 18, "teald", True); F.append(f)


def f11():
    f = Fig("gsp11_machigai", 540, "軸線を交点に合わせ、有効幅で計算し、板の名前は柱の形とあわせて読みます。", "軸線がずれると、「力 × ずれ」の曲げが接合部に加わります。応力度の単位は N/mm^2 です。")
    a, b, c = f.panels(["軸線がずれている", "板の全幅で計算する", "名前を取り違える"], ["r", "r", "o"], size=20); R = ((1, 72), (0, 268))
    for p in (a, b, c):
        for ng, y in R:
            tri = ng and p is c; f.rect(p.x0 + 4, y, p.w - 8, 184, "#fdf4ea" if tri else "#fdf1ee" if ng else "#e9f6f2", None)
            if tri: f.poly([(p.x0 + 26, y + 12), (p.x0 + 15, y + 32), (p.x0 + 37, y + 32)], "none", "orange", 4)
            else: (f.cross if ng else f.check)(p.x0 + 26, y + 24, 9 if ng else 11)
    for ng, y in R:
        X, Y, B, H = a.x0 + 104, y + 99, 34, 26; cut(f, X - B, y + 12, B, 134, COLF, "navy", "tb", 2, 4); hside(f, X, X + 150, Y, H, 5, cutr=True, sw=1.8); W = (X - B / 2, Y + H / 2); off = 56 if ng else 0; br = Brace(W[0] + off, W[1], 42)
        f.poly([(X, Y), (X, Y - (54 if ng else 66)), br(118 if ng else 126, -17), br(118 if ng else 126, 17), (X + (100 if ng else 88), Y)], GP, "teald", 2); g = 8; f.poly([br(62, -g), br(148, -g), br(148, g), br(62, g)], STEEL, "navy", 1.8); br.bolts(f, (74, 92, 110), 3.4, kind="dot")
        f.line(W[0], y + 8, W[0], y + 150, "slate", 1.3, CHAIN); f.line(X - B - 8, W[1], X + 156, W[1], "slate", 1.3, CHAIN); f.line(*br(-off * br.c - 16 if ng else -8), *br(62), "navy" if ng else "teal", 2, "6 4"); f.circle(*W, 4.5, "navy" if ng else "teal", None)
        if ng: ft = br(-off * br.c); f.line(*W, *ft, "red", 3.4); m = 8; f.curve([br(-off * br.c + m), br(-off * br.c + m, -m), br(-off * br.c, -m)], "red", 1.6); f.t(ft[0] + 18, ft[1] + 6, "ずれ", 16.5, "red", True, "l")
        f.t(a.cx + 6, y + 169, "余分な曲げが加わる" if ng else "3本の軸線が1点で交わる", 16.5, "red" if ng else "teald", True, maxw=a.w - 16)
        s = 0.44; cx, cy = b.x0 + 118, y + 78; h, L, x1, we = gfan(f, cx, cy, s, 3, lx=60, rx=50); k = h if ng else we; [f.line(x1, cy, cx, cy + q * we, "red" if ng else "teal", 1.8, "5 4") for q in (-1, 1)]; f.line(cx, cy - k, cx, cy + k, "red" if ng else "teal", 5); bolts(f, [cx + j * 60 * s for j in range(3)], [cy], 4, "dot"); f.arrow(x1 + 30, cy, x1 + 66, cy, "teal", 4, 11)
        f.t(x1 + 28, cy - 30, "240 mm" if ng else "139 mm", 17.5, "red" if ng else "teald", True, "l"); f.t(b.cx, y + 148, "応力度は約 76" if ng else "応力度は約 143", 16.5, "red" if ng else "teald", True); f.t(b.cx, y + 168, "実際より小さく出て、危険側" if ng else "有効幅で確かめる", 15.5, "red" if ng else "teald", maxw=b.w - 14)
    y = 72; Hs = lambda x, yy: ([f.rect(x + (4 if q > 0 else -4 - 26), yy - 34, 26, 68, ST, "purple", 1.8) for q in (-1, 1)], f.hsec(x, yy, 84, 72, 8, 8, sw=2)); Hs(c.cx, y + 74); f.t(c.cx, y + 146, "H形鋼の柱の板も、", 16, WC, True); f.t(c.cx, y + 167, "ダイアフラムと呼ぶことがある", 16, WC, True, maxw=c.w - 14)
    y = 268; x1, x2 = c.x0 + 88, c.x1 - 74; Hs(x1, y + 74); f.rect(x2 - 40, y + 34, 80, 80, "#dfe6ee", "navy", 2, rx=14); f.rect(x2 - 33, y + 41, 66, 66, DI, "navy", 1.8, rx=8); f.t(x1, y + 146, "H形鋼", 15.5, "slate"); f.t(x2, y + 146, "角形鋼管", 15.5, "slate"); f.t(x1, y + 168, "水平スチフナー", 16.5, "purple", True); f.t(x2, y + 168, "ダイアフラム", 16.5, "navy", True); F.append(f)


def f12():
    f = Fig("gsp12_mondai", 420); a, = f.panels("練習問題：ボルト4本のときの、有効幅と断面積を求めよう", ["o"], bottom=420); s = 1.0; cx, cy = 300, 214; h, L, x1, we = gfan(f, cx, cy, s, 4, gw=260, rx=44); f.line(cx - 52, cy - h, cx - 52, cy + h, WELD, 7); bh = 37; cut(f, cx - 40, cy - bh, 380, 2 * bh, "none", "navy", "r", 1.8)
    for q in (-1, 1): f.line(x1, cy, cx, cy + q * we, "red", 2.2, "7 5")
    f.line(cx, cy - we, cx, cy + we, "red", 4); bolts(f, [cx + k * 60 for k in range(4)], [cy], 10, "tor"); f.arrow(cx + 352, cy, cx + 408, cy, "teal", 6, 14); f.t(cx + 420, cy, "引く力", 18, "teald", True, "l"); angle(f, x1, cy, 50, 150, 180, None, "red", 2.2); f.t(x1 - 4, cy - 26, "30°", 16, "red", True)
    for k in range(3): f.dim(cx + 60 * k, cx + 60 * k + 60, cy + 62, "60", ext=cy + 14)
    f.vdim(cx - 74, cy - we, cy + we, "有効幅は？", "red", 18, "l", ext=cx - 4); f.t(560, 100, "ガセットの厚さ 9 mm", 18, "teald", True, "l"); f.t(560, 128, "孔 22 mm（M20）", 18, "navy", True, "l"); f.leader(552, 104, 400, 142, "teald"); f.t(470, 392, "（1）有効幅は何 mm ？　（2）孔を引いた断面積は何 mm^2 ？", 19, "navy", True); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
