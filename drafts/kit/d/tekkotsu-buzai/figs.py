# -*- coding: utf-8 -*-
"""鉄骨の部材名称 — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *; from ks import *
F = []
WC, SP, GP, DIA = "#b24d0c", "#cfe0f3", "#a5dccf", "#aebfd0"
# 部材ごとの色（記事を通して同じ）
HA, OB, KB, BR, MB, MY, DB, TN = "#1b3557", "#1f6fb2", "#0b8a74", "#6b4aa0", "#c0392b", "#d0660f", "#6f7d12", "#2a8ca6"
PALE = "#c6d0da"


class Fig(Fig):
    """数式の記号の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("×", "\\,×\\,").replace("=", "\\,=\\,").replace("≒", "\\,≒\\,").replace("÷", "\\,÷\\,"), *a, **k)


def proj(ox, oy, s, kx=.5, ky=.34): return lambda x, y, z=0: (ox + s * (x + kx * y), oy - s * (z + ky * y))
def seg(f, P, a, b, c, w, **k): f.line(*P(*a), *P(*b), c, w, **k)
def lab(f, x, y, s, c, tx, ty, a="l", size=17.5, dx=None):
    f.t(x, y, s, size, c, True, a); w = len(s) * size * .5; f.leader(x + (-6 if a == "l" else 6), y, tx, ty, c)


def foot(f, P, x, y, s=1.0): X, Y = P(x, y, 0); f.rect(X - 11 * s, Y, 22 * s, 9 * s, CONC, "navy", 1.4)


def f01():
    f = Fig("tkb01_biru", 580, "床の重さは、小梁・大梁・柱の順に集まり、基礎へ伝わります。", "事務所ビルのような、何階もある鉄骨造の例です。名前の色は、部材の色とそろえました。")
    f.panels("何階もある鉄骨造（ビル）", ["n"], divider=False); P = proj(242, 456, 47); X, D, Z = (0, 4, 8), 4.4, (3, 6)
    for x in X: seg(f, P, (x, D, 0), (x, D, 6), "#8b9bb0", 5); foot(f, P, x, D, .8)
    for z in Z: seg(f, P, (0, D, z), (8, D, z), "#8fb6d8", 4.5)
    f.poly([P(4, 0, 3), P(6, 0, 3), P(6, D, 3), P(4, D, 3)], "#dcebee", "#6d98a4", 1.4)
    for i in range(1, 11): seg(f, P, (4, D * i / 11, 3), (6, D * i / 11, 3), "#6d98a4", 1.3)
    f.poly([P(6, 0, 3), P(8, 0, 3), P(8, D, 3), P(6, D, 3)], "#e9e4d8", "#8d8570", 1.6)
    for z in Z:
        for x in (2, 6): seg(f, P, (x, 0, z), (x, D, z), KB, 4.5)
        for x in X: seg(f, P, (x, 0, z), (x, D, z), OB, 5.5)
        seg(f, P, (0, 0, z), (8, 0, z), OB, 7.5)
    seg(f, P, (0, 0, 0), (4, 0, 3), BR, 5); seg(f, P, (6, 0, 0), (6, 0, 3), MB, 4.5)
    for x in X: seg(f, P, (x, 0, 0), (x, 0, 6), HA, 9.5); X0, Y0 = P(x, 0, 0); f.rect(X0 - 12, Y0 - 5, 24, 5, GP, "navy", 1.4); foot(f, P, x, 0, 1.15)
    for s, c, y, t in (("大梁（おおばり）", OB, 142, P(.9, 0, 6)), ("柱（はしら）", HA, 242, P(0, 0, 4.4)), ("ブレース", BR, 356, P(1.2, 0, .9)), ("ベースプレート", "#0b6a58", 432, (P(0, 0, 0)[0] - 10, P(0, 0, 0)[1] - 2))): lab(f, 196, y, s, c, *t, a="r")
    f.t(640, 82, "小梁（こばり）", 17.5, KB, True); f.leader(622, 93, *P(6, 3.5, 6), KB)
    for s, c, y, t in (("床スラブ", "#7a6d45", 226, P(7.2, 3.2, 3)), ("デッキプレート", "#3d7482", 290, P(5.2, 1.0, 3)), ("間柱（まばしら）", MB, 404, P(6, 0, 1.2))): lab(f, 752, y, s, c, *t)
    F.append(f)


def souko(f, P, hi=None, k=1.0, yn=(6, 4, 2, 0)):
    """倉庫の骨組。hi=色を付ける部材の集まり（None はすべて）"""
    on = lambda n: hi is None or n in hi
    col = lambda n, c: c if on(n) else PALE
    z = lambda x: 2.6 + .3 * min(x, 6 - x)
    def frame(y):
        fr = y == 0
        for x in (0, 6): seg(f, P, (x, y, 0), (x, y, 2.6), col("柱", HA if fr else "#5f7590"), (8.5 if fr else 5.5) * k); foot(f, P, x, y, .9 * k)
        for a, b in (((0, y, 2.6), (3, y, 3.5)), ((3, y, 3.5), (6, y, 2.6))): seg(f, P, a, b, col("大梁", OB if fr else "#6ba0cc"), (7.5 if fr else 5) * k)
    order = [n for n in ("sub", "main")]
    for y in yn[:-1]: frame(y)
    for x in (0, 6): seg(f, P, (x, 0, 2.6), (x, 6, 2.6), col("つなぎ梁", TN), 5 * k)
    if on("壁ブレース") or hi: [seg(f, P, a, b, col("壁ブレース", BR), 3 * k) for a, b in (((6, 0, 0), (6, 2, 2.6)), ((6, 2, 0), (6, 0, 2.6)))]
    for h in (.65, 1.3, 1.95): seg(f, P, (6, 0, h), (6, 6, h), col("胴縁", DB), 3.2 * k)
    [seg(f, P, a, b, col("屋根ブレース", BR), 3 * k) for a, b in (((3, 0, 3.5), (6, 2, 2.6)), ((6, 0, 2.6), (3, 2, 3.5)))]
    for x in (1, 2, 3, 4, 5): seg(f, P, (x, 0, z(x)), (x, 6, z(x)), col("母屋", MY), 3.4 * k)
    for x in (2, 4): seg(f, P, (x, 0, 0), (x, 0, z(x)), col("間柱", MB), 4.5 * k); foot(f, P, x, 0, .6 * k)
    frame(0)


def f02():
    f = Fig("tkb02_souko", 560, "倉庫や工場では、母屋が屋根を、胴縁と間柱が壁を支えます。", "平屋の鉄骨造の例です。名前の色は、部材の色とそろえました。左側の壁の胴縁は省いています。")
    f.panels("平屋の鉄骨造（倉庫・工場）", ["n"], divider=False); P = proj(196, 430, 58); souko(f, P); z = lambda x: 2.6 + .3 * min(x, 6 - x)
    for s, c, y, t in (("大梁（おおばり）", OB, 196, P(1.5, 0, z(1.5))), ("柱（はしら）", HA, 330, P(0, 0, 1.2))): lab(f, 156, y, s, c, *t, a="r", size=17)
    f.t(262, 106, "母屋（もや）", 17.5, MY, True); f.leader(300, 117, *P(2, 3.4, z(2)), MY)
    for s, c, y, t in (("屋根ブレース", BR, 104, P(4.1, 1.27, z(4.1) + .0)), ("つなぎ梁", TN, 178, P(6, 5.2, 2.6)), ("胴縁（どうぶち）", DB, 262, P(6, 4.8, 1.3)), ("壁ブレース", BR, 346, P(6, 1.5, .65)), ("間柱（まばしら）", MB, 420, P(4, 0, .5))): lab(f, 752, y, s, c, *t, size=17)
    F.append(f)


def f03():
    f = Fig("tkb03_shuyou", 470, "主架構は地震と風に耐える骨組、二次部材は屋根・壁・床を支える部材です。", "同じ倉庫の図で、色を付けた部材が違います。二次部材も、なくてはならない部材です。")
    a, b = f.panels(["主架構（しゅかこう）", "二次部材（にじぶざい）"], ["n", "o"]); s = 37
    souko(f, proj(a.x0 + 62, 300, s), {"柱", "大梁", "つなぎ梁", "屋根ブレース", "壁ブレース"}, .8); souko(f, proj(b.x0 + 62, 300, s), {"母屋", "胴縁", "間柱"}, .8)
    f.t(a.cx, 336, "柱・大梁・ブレースなど", 18, "navy", True); f.t(a.cx, 362, "骨組全体の形を保つ", 16.5, "slate"); f.t(b.cx, 336, "母屋・胴縁・間柱・小梁など", 18, WC, True); f.t(b.cx, 362, "受けた力を、主架構へ渡す", 16.5, "slate"); F.append(f)


def boltrow(f, g, ys, k=(14, 28, 42)):
    for y0, y1 in ys: [f.line(g + q * d, y0, g + q * d, y1, "navy", 3.6) for q in (-1, 1) for d in k]


def f04():
    f = Fig("tkb04_hashira", 580, "柱のまわりには、梁の力を通す板と、基礎に留める板があります。", "角形鋼管の柱に、H形鋼の大梁をつないだ例を、横から見た図です。")
    f.panels("柱と大梁、柱と基礎", ["n"], divider=False); xc, B, y, H, tf = 380, 78, 140, 116, 12; yb = 408
    f.rect(xc - B / 2, 92, B, yb - 92, COLF, None); [f.line(xc + s * B / 2, 92, xc + s * B / 2, yb, "navy", 2.6) for s in (-1, 1)]; f.poly([(xc - B / 2 - 8, 92), (xc - 12, 92), (xc - 5, 85), (xc + 5, 99), (xc + 12, 92), (xc + B / 2 + 8, 92)], "none", "navy", 2.2, closed=False)
    fr = xc + B / 2 + 12; fl = xc - B / 2 - 12; g = fr + 132
    hside(f, 196, fl, y, H, tf, cutl=True); f.rect(fr, y, g - 4 - fr, H, "#f6ddc8", None); [f.line(fr, y + d, g - 4, y + d, "navy", 2.2) for d in (0, tf, H - tf, H)]; f.line(g - 4, y, g - 4, y + H, "navy", 2.2); hside(f, g + 4, 724, y, H, tf, cutr=True)
    [f.rect(xc - B / 2 - 12, yy - 9, B + 24, 18, DIA, "navy", 2) for yy in (y + tf / 2, y + H - tf / 2)]
    for yy, q in ((y, -1), (y + H, 1)): f.rect(g - 50, yy - (7 if q < 0 else 0), 100, 7, SP, "blue", 1.7); f.rect(g - 50, yy + (tf if q < 0 else -tf - 7), 100, 7, SP, "blue", 1.7); boltrow(f, g, [(yy - 12, yy + tf + 12) if q < 0 else (yy - tf - 12, yy + 12)])
    f.rect(g - 30, y + 28, 60, H - 56, SP, "blue", 1.7); bolts(f, [g - 17, g + 17], [y + 40, y + 58, y + 76], 4, "dot")
    f.rect(xc - 92, yb, 184, 13, GP, "teald", 2); f.rect(xc - 92, yb + 13, 184, 8, "#eee6d6", "navy", 1.4); f.rect(xc - 130, yb + 21, 260, 62, CONC, "navy", 2); [anchor(f, xc + s * 68, yb, yb + 72, 8, "plate", 1, 9) for s in (-1, 1)]
    lab(f, 168, 112, "ダイアフラム", "#4b647f", fl + 4, y + 2, a="r"); lab(f, 168, 200, "大梁", OB, 206, 200, a="r"); lab(f, 168, 330, "柱（角形鋼管）", HA, xc - B / 2 + 6, 330, a="r"); lab(f, 168, 414, "ベースプレート", "#0b6a58", xc - 86, yb + 6, a="r"); lab(f, 168, 462, "基礎", "slate", xc - 120, yb + 54, a="r")
    lab(f, 742, 106, "添え板とボルト", "#1f6fb2", g + 30, y - 8); lab(f, 742, 306, "ブラケット", WC, fr + 40, y + H - 30); lab(f, 742, 376, "アンカーボルト", "navy", xc + 73, yb - 14)
    f.t(742, 196, "大梁", 17.5, OB, True, "l"); f.leader(736, 196, 706, 196, OB); F.append(f)


def f05():
    f = Fig("tkb05_hari", 520, "小梁は、ガセットプレートで大梁につなぎます。スチフナーは、補強の板です。", "ウェブは、上下のフランジをつなぐ縦の板です。薄いので、力が集まる所を板で補強します。")
    a, b = f.panels(["大梁を横から見た図", "切り口"], ["n", "t"], [1.25, 1]); y, H, tf = 158, 170, 13; x0, x1 = a.x0 + 18, a.x1 - 18; hside(f, x0, x1, y, H, tf, cutl=True, cutr=True)
    xs, xg = a.x0 + 150, a.x0 + 356; f.rect(xs - 5, y + tf, 10, H - 2 * tf, GP, "teald", 2); f.rect(xg - 5, y + tf, 10, H - 2 * tf, GP, "teald", 2); f.hsec(xg + 10, y + 78, 104, 64, 7, 9, "#d5efe6", KB)
    f.t(xs, 108, "スチフナー", 17.5, "teald", True); f.leader(xs, 119, xs, y + 40, "teal"); f.t(xg + 8, 108, "小梁（切り口）", 17.5, KB, True); f.leader(xg + 8, 119, xg + 12, y + 30, KB); f.t(a.x0 + 74, 372, "大梁のウェブ", 17, "navy", True); f.leader(a.x0 + 74, 361, a.x0 + 74, y + 120); f.t(xg - 42, 372, "ガセットプレート", 17, "teald", True); f.leader(xg - 30, 361, xg - 2, y + 146, "teal")
    f.t(xs + 96, 404, "大梁のフランジ", 17, "navy", True); f.leader(xs + 96, 393, xs + 78, y + H - 5)
    cx, cy, B, tw = b.x0 + 112, y + H / 2, 128, 11; f.hsec(cx, cy, H, B, tw, tf); xr = cx + tw / 2; f.poly([(xr, y + tf), (cx + B / 2 + 4, y + tf), (cx + B / 2 + 46, y + tf + 14), (cx + B / 2 + 46, y + 124), (cx + B / 2 + 4, y + H - tf), (xr, y + H - tf)], GP, "teald", 2)
    xk = cx + B / 2 + 14; yk, hk = y + 26, 104; f.rect(xk, yk, b.x1 - 20 - xk, hk, "#d5efe6", None, op=.94); [f.line(xk, yk + d, b.x1 - 20, yk + d, KB, 2.2) for d in (0, 9, hk - 9, hk)]; f.line(xk, yk, xk, yk + hk, KB, 2.2); zig(f, b.x1 - 20, yk, yk + hk, KB); bolts(f, [xk + 17], [yk + 28, yk + 52, yk + 76], 5.4, "hex")
    f.t(cx, 108, "大梁", 18, OB, True); f.leader(cx, 119, cx, y + 5, OB); f.t(b.x1 - 76, 130, "小梁", 18, KB, True); f.leader(b.x1 - 76, 141, b.x1 - 80, yk + 20, KB); f.t(b.x1 - 96, 356, "高力ボルト", 17, "navy", True); f.leader(b.x1 - 110, 345, xk + 20, yk + 80); f.t(b.x0 + 92, 384, "ガセットプレート", 17, "teald", True); f.leader(b.x0 + 104, 373, cx + 40, y + H - tf - 14, "teal"); F.append(f)


def cee(f, x, y, H, B, l, t, c="navy", fill=STEEL, sw=2):
    """リップ溝形鋼の切り口。x,y=左上、右が開く"""
    f.poly([(x, y), (x + B, y), (x + B, y + l), (x + B - t, y + l), (x + B - t, y + t), (x + t, y + t), (x + t, y + H - t), (x + B - t, y + H - t), (x + B - t, y + H - l), (x + B, y + H - l), (x + B, y + H), (x, y + H)], fill, c, sw)


def f06():
    f = Fig("tkb06_katachi", 480, "H形鋼は、上下のフランジと、間のウェブでできています。", "切り口の形と、各部の名前です。大きさの比は、実際と違います。")
    a, b, c = f.panels(["H形鋼（柱・梁）", "角形鋼管（柱）", "母屋や胴縁の形"], ["n", "n", "o"], [1.2, 1, 1]); cy, H, B, tw, tf = 236, 190, 120, 12, 18; cx = a.cx - 12; f.hsec(cx, cy, H, B, tw, tf)
    for q in (-1, 1):
        for s in (-1, 1): X, Y = cx + q * tw / 2, cy + s * (H / 2 - tf); f.path(f"M {X} {Y - s * 13} Q {X} {Y} {X + q * 13} {Y} L {X} {Y} Z", "navy", 1.4, STEEL)
    f.t(a.x1 - 40, 112, "フランジ", 17.5, OB, True); f.leader(a.x1 - 60, 123, cx + 46, cy - H / 2 + 10, OB); f.t(a.x1 - 34, 262, "ウェブ", 17.5, KB, True); f.leader(a.x1 - 60, 258, cx + 3, cy + 14, KB); f.vdim(cx - B / 2 - 20, cy - H / 2, cy + H / 2, "せい", "navy", 17, "l"); f.dim(cx - B / 2, cx + B / 2, cy + H / 2 + 20, "幅", "navy", 17); f.t(a.x1 - 44, 190, "すみの丸み", 15.5, "slate"); f.leader(a.x1 - 66, 180, cx + 9, cy - H / 2 + tf + 4)
    boxsec(f, b.cx, cy, 156, 156, 15, 30); f.t(b.cx, cy, "中は空洞", 16.5, "slate"); f.t(b.cx - 40, 112, "平らな面", 17, OB, True); f.leader(b.cx - 36, 123, b.cx - 26, cy - 72, OB); f.t(b.cx + 74, 366, "角の丸み", 17, KB, True); f.leader(b.cx + 76, 355, b.cx + 70, cy + 70, KB); f.t(b.cx - 62, 366, "板の厚さ", 17, "navy", True); f.leader(b.cx - 62, 355, b.cx - 70, cy + 40)
    cee(f, c.cx - 104, 156, 150, 74, 24, 8); f.t(c.cx - 66, 112, "C形鋼", 17.5, DB, True); f.t(c.cx - 62, 366, "リップ（折り返し）", 15.5, "navy", True); f.leader(c.cx - 46, 355, c.cx - 34, 292); x, y, t = c.cx + 34, 306, 12; f.poly([(x, y), (x, y - 92), (x + t, y - 92), (x + t, y - t), (x + 92, y - t), (x + 92, y)], STEEL, "navy", 2); f.t(c.cx + 84, 180, "山形鋼", 17.5, DB, True); F.append(f)


def f07():
    f = Fig("tkb07_yuka", 520, "床は、梁の上にデッキプレートを敷き、コンクリートを打ってつくります。", "スタッドは、コンクリートの床と梁が、ずれないように留めるピンです。")
    a, b = f.panels(["梁を横から見た図", "梁の切り口"], ["n", "t"], [1.5, 1]); x0, x1, yt = a.x0 + 20, a.x1 - 20, 262; top = yt - 84; hside(f, x0, x1, yt, 104, 11, cutl=True, cutr=True); pw = (x1 - x0) / 7; dh = 30; pts = []
    for i in range(7): u = x0 + pw * i; pts += [(u, yt), (u + pw * .46, yt), (u + pw * .58, yt - dh), (u + pw * .88, yt - dh)]
    pts.append((x1, yt)); f.poly([(x0, top), (x1, top)] + pts[::-1], "#e9e4d8", None); f.line(x0, top, x1, top, "#8d8570", 2); f.curve(pts, "#3d7482", 4); f.line(x0 + 6, top + 22, x1 - 6, top + 22, "#a03a2a", 2.6); [f.circle(x0 + 22 + 34 * i, top + 27, 3, "#a03a2a", None) for i in range(int((x1 - x0 - 30) / 34))]
    for i in range(7): u = x0 + pw * i + pw * .23; f.rect(u - 4, yt - 50, 8, 50, "#9fb0c2", "navy", 1.5); f.rect(u - 9, yt - 56, 18, 8, "#9fb0c2", "navy", 1.5)
    f.t(a.x0 + 104, 112, "コンクリート", 17.5, "#7a6d45", True); f.leader(a.x0 + 104, 123, a.x0 + 104, top + 10, "#7a6d45"); f.t(a.x0 + 268, 112, "溶接金網や鉄筋", 17, "#a03a2a", True); f.leader(a.x0 + 268, 123, a.x0 + 268, top + 21, "#a03a2a"); f.t(a.x0 + 454, 112, "頭付きスタッド", 17, "navy", True); u = x0 + pw * 5 + pw * .23; f.leader(a.x0 + 448, 123, u, yt - 50); f.t(a.x0 + 150, 404, "デッキプレート", 17.5, "#3d7482", True); f.leader(a.x0 + 150, 393, x0 + pw * 1.72, yt - dh + 2, "#3d7482"); f.t(a.x0 + 390, 404, "大梁・小梁", 17.5, OB, True); f.leader(a.x0 + 390, 393, a.x0 + 390, yt + 70, OB)
    cx, H, B, tw, tf = b.cx, 104, 92, 8, 11; o = 9; xl, xr, yb = cx - B / 2, cx + B / 2, yt + H
    f.rect(b.x0 + 14, top, b.w - 28, 84, "#e9e4d8", None); f.line(b.x0 + 14, top, b.x1 - 14, top, "#8d8570", 2); f.line(b.x0 + 14, yt - 2, b.x1 - 14, yt - 2, "#3d7482", 4); f.line(b.x0 + 14, yt - dh, b.x1 - 14, yt - dh, "#3d7482", 1.5, "5 4"); f.line(b.x0 + 20, top + 22, b.x1 - 20, top + 22, "#a03a2a", 2.6)
    f.poly([(xl - o, yt), (xl - o, yt + tf + o), (cx - tw / 2 - o, yt + tf + o), (cx - tw / 2 - o, yb - tf - o), (xl - o, yb - tf - o), (xl - o, yb + o), (xr + o, yb + o), (xr + o, yb - tf - o), (cx + tw / 2 + o, yb - tf - o), (cx + tw / 2 + o, yt + tf + o), (xr + o, yt + tf + o), (xr + o, yt)], "#f6e3b0", "#a98a2c", 1.6); f.hsec(cx, yt + H / 2, H, B, tw, tf); [(f.rect(cx + q * 22 - 4, yt - 52, 8, 50, "#9fb0c2", "navy", 1.5), f.rect(cx + q * 22 - 9, yt - 58, 18, 8, "#9fb0c2", "navy", 1.5)) for q in (-1, 1)]
    f.t(b.cx, 112, "床の重さと力を、梁へ渡す", 16.5, "navy", True); f.t(b.x1 - 62, 404, "耐火被覆", 17.5, "#8a6d14", True); f.leader(b.x1 - 76, 393, xr + 6, yb - 6, "#a98a2c"); f.t(b.x0 + 78, 404, "梁（H形鋼）", 17, OB, True); f.leader(b.x0 + 92, 393, cx - 2, yt + 74, OB); F.append(f)


def f08():
    f = Fig("tkb08_yane", 540, "屋根の重さは、屋根材から母屋へ、母屋から大梁へ伝わります。", "母屋は、大梁の上に、ピース（小さな板）で留めます。屋根ブレースは、屋根の面のゆがみを防ぎます。")
    a, b = f.panels(["横から見た図", "上から見た図"], ["n", "t"], [1.1, 1]); x0, x1, y0 = a.x0 + 74, a.x1 - 52, 334; k = -.3; H = 54; Y = lambda x: y0 + k * (x - x0); f.poly([(x0, Y(x0)), (x1, Y(x1)), (x1, Y(x1) + H), (x0, Y(x0) + H)], STEEL, None); [f.line(x0, Y(x0) + d, x1, Y(x1) + d, "navy", 2.2) for d in (0, 8, H - 8, H)]; f.line(x0, Y(x0), x0, Y(x0) + H, "navy", 2.2); zig(f, x1, Y(x1) - 2, Y(x1) + H + 2); f.rect(x0 - 40, Y(x0) - 2, 40, 104, COLF, None); [f.line(xx, Y(x0) - 2, xx, Y(x0) + 102, "navy", 2.4) for xx in (x0 - 40, x0)]; f.line(x0 - 40, Y(x0) - 2, x0, Y(x0) - 2, "navy", 2.4); zigh(f, x0 - 40, x0, Y(x0) + 102)
    th = math.atan(k); n = (math.sin(th), -math.cos(th)); tv = (math.cos(th), math.sin(th)); hm = 34
    for i in range(5):
        x = x0 + 16 + (x1 - x0 - 50) * i / 4; p = (x, Y(x)); Q = lambda u, v: (p[0] + tv[0] * u + n[0] * v, p[1] + tv[1] * u + n[1] * v); f.poly([Q(-9, 0), Q(-3, 0), Q(-3, 26), Q(-9, 26)], GP, "teald", 1.5); f.poly([Q(-3, 2), Q(17, 2), Q(17, 10), Q(13, 10), Q(13, 6), Q(1, 6), Q(1, hm - 4), Q(13, hm - 4), Q(13, hm - 8), Q(17, hm - 8), Q(17, hm), Q(-3, hm)], "#f3c79b", MY, 1.6)
    R = lambda x, v: (x + n[0] * v, Y(x) + n[1] * v); f.poly([R(x0 - 50, hm + 2), R(x1 + 8, hm + 2), R(x1 + 8, hm + 9), R(x0 - 50, hm + 9)], "#8fa3b8", "navy", 1.6)
    f.t(a.x0 + 128, 156, "屋根材", 17.5, "navy", True); f.leader(a.x0 + 134, 167, *R(x0 + 92, hm + 6)); f.t(a.x0 + 262, 112, "母屋（もや）", 17.5, MY, True); x = x0 + 16 + (x1 - x0 - 50) * 3 / 4; f.leader(a.x0 + 270, 123, x + 2, Y(x) - 20, MY); f.t(a.x0 + 330, 404, "大梁", 18, OB, True); f.leader(a.x0 + 326, 393, a.x0 + 300, Y(a.x0 + 300) + 30, OB); f.t(a.x0 + 190, 428, "母屋を留めるピース", 16.5, "teald", True); x = x0 + 16 + (x1 - x0 - 50) * 1 / 4; f.leader(a.x0 + 176, 417, x - 5, Y(x) - 8, "teal"); f.t(a.x0 + 62, 240, "軒（のき）", 16.5, "slate", True); f.t(a.x1 - 52, 150, "棟（むね）側", 16.5, "slate", True); f.leader(a.x0 + 56, 251, x0 - 36, Y(x0) - 27)
    X = [b.x0 + 58, b.cx, b.x1 - 58]; yt, yb = 150, 384; f.rect(X[0], yt, X[2] - X[0], yb - yt, "#f6f8fa", None)
    for i in range(6): y = yt + (yb - yt) * i / 5; f.line(X[0], y, X[2], y, MY, 3.6)
    for p, q in (((X[0], yt), (X[1], yb)), ((X[1], yt), (X[0], yb))): f.line(*p, *q, BR, 3)
    for x in X: f.line(x, yt, x, yb, OB, 7)
    f.t(b.cx, 130, "棟（むね）", 16.5, "slate", True); f.t(b.cx, 406, "軒（のき）", 16.5, "slate", True); f.t(b.x0 + 30, 430, "けらば", 16, "slate", True); f.leader(b.x0 + 36, 419, X[0] - 2, 372)
    f.t(b.x1 - 92, 434, "屋根ブレース", 16.5, BR, True); f.leader(b.x1 - 128, 423, X[0] + 84, yt + (yb - yt) * 84 / (X[1] - X[0]), BR); F.append(f)


def f09():
    f = Fig("tkb09_kabe", 520, "外壁は胴縁に留め、胴縁は柱と間柱が支えます。", "右の図は、壁を水平に切って、上から見た図です。窓のまわりには、補強の部材を足します。")
    a, b = f.panels(["外から見た図（外壁を外した所）", "水平に切った図"], ["n", "t"], [1.1, 1]); x0, x1, yt, yb = a.x0 + 54, a.x1 - 54, 120, 384; xm = (x0 + x1) / 2
    f.line(a.x0 + 16, yb, a.x1 - 16, yb, "slate", 2.2); ys = [yt + 46 + 40 * i for i in range(6)]
    f.rect(x0, yt - 8, x1 - x0, 16, "#bcd6ec", OB, 2)
    wx0, wx1, wy0, wy1 = xm + 40, x1 - 40, ys[1], ys[3]
    for i, y in enumerate(ys):
        if i == 2: f.line(x0, y, wx0, y, DB, 5); f.line(wx1, y, x1, y, DB, 5)
        else: f.line(x0, y, x1, y, DB, 5)
    f.rect(wx0, wy0, wx1 - wx0, wy1 - wy0, GLASS, None); [f.line(x, wy0, x, wy1, "#5f7590", 5) for x in (wx0, wx1)]; [f.line(wx0, y, wx1, y, DB, 5) for y in (wy0, wy1)]; f.line(xm, yt + 8, xm, yb, MB, 9); [f.line(x, yt - 8, x, yb, HA, 15) for x in (x0, x1)]
    f.t(x0 - 2, 404, "柱", 18, HA, True); f.t(xm, 404, "間柱", 18, MB, True); f.t(x1, 404, "柱", 18, HA, True); f.t((x0 + xm) / 2 + 4, ys[2] + 20, "胴縁", 18, DB, True); f.t((wx0 + wx1) / 2, (wy0 + wy1) / 2, "窓", 17, "navy"); f.t(wx1 - 36, 428, "窓の補強", 16.5, "#46607c", True); f.leader(wx1 - 40, 417, wx1 - 2, wy1 - 12, "#5f7590")
    y = 210; X0, X1 = b.x0 + 26, b.x1 - 26; f.rect(X0, y - 46, X1 - X0, 14, "#8fa3b8", "navy", 1.8); f.rect(X0, y - 32, X1 - X0, 24, "#dfe3bd", DB, 2); xs = (X0 + 42, b.cx, X1 - 42)
    for x in (xs[0], xs[2]): boxsec(f, x, y + 30, 66, 66, 8, 14)
    f.poly([(xs[1] - 21, y - 3), (xs[1] + 21, y - 3), (xs[1] + 21, y + 4), (xs[1] + 3, y + 4), (xs[1] + 3, y + 50), (xs[1] + 21, y + 50), (xs[1] + 21, y + 57), (xs[1] - 21, y + 57), (xs[1] - 21, y + 50), (xs[1] - 3, y + 50), (xs[1] - 3, y + 4), (xs[1] - 21, y + 4)], "#f5d6d2", MB, 2)
    for x in xs: f.rect(x - 8, y - 8, 16, 5, GP, "teald", 1.3)
    f.t(b.cx, 104, "外（風が当たる側）", 16.5, "blue", True); [f.arrow(x, 118, x, 158, "#1f6fb2", 3.4, 10) for x in (b.cx - 90, b.cx, b.cx + 90)]; f.t(b.x0 + 92, 330, "柱", 18, HA, True); f.leader(b.x0 + 88, 319, xs[0] + 14, y + 58, HA); f.t(b.cx + 2, 330, "間柱", 18, MB, True); f.leader(b.cx, 319, b.cx, y + 54, MB); f.t(b.x1 - 84, 356, "胴縁", 18, DB, True); f.leader(b.x1 - 92, 345, b.cx + 74, y - 18, DB); f.t(b.x0 + 54, 128, "外壁材", 17, "navy", True); f.leader(b.x0 + 56, 139, b.x0 + 62, y - 40); f.t(b.cx, 424, "風の力：外壁材 → 胴縁 → 柱・間柱", 16.5, "navy", True); F.append(f)


def f10():
    f = Fig("tkb10_naname", 470, "斜めの部材は、骨組を三角形にして、ゆがみを防ぎます。", "ブレースは「筋かい」ともいいます。方杖（ほうづえ）は、柱と梁の角に入れる短い斜めの部材です。")
    a, b, c = f.panels(["壁のブレース", "方杖（ほうづえ）", "屋根・床のブレース"], ["n", "n", "t"]); y0, y1 = 130, 322
    for p, k in ((a, 0), (b, 1)):
        x0, x1 = p.x0 + 44, p.x1 - 44
        if k == 0: [f.line(x0, q, x1, r, BR, 4.5) for q, r in ((y0, y1), (y1, y0))]
        else: [f.line(x, y0 + 62, x + s * 62, y0, BR, 6) for x, s in ((x0, 1), (x1, -1))]
        f.line(x0, y0, x1, y0, OB, 9); [f.line(x, y0 - 4, x, y1, HA, 10) for x in (x0, x1)]; f.line(p.x0 + 16, y1 + 2, p.x1 - 16, y1 + 2, "slate", 2.2); [f.rect(x - 14, y1 + 2, 28, 10, CONC, "navy", 1.4) for x in (x0, x1)]
    x0, x1 = c.x0 + 34, c.x1 - 34; xm = c.cx; [f.line(x0, y, xm, y2, BR, 3.6) for y, y2 in ((y0, y1), (y1, y0))]; [f.line(x0, y, x1, y, TN if y in (y0, y1) else MY, 6 if y in (y0, y1) else 3.4) for y in (y0, y0 + 64, y0 + 128, y1)]; [f.line(x, y0, x, y1, OB, 8) for x in (x0, xm, x1)]; [f.rect(x - 9, y - 9, 18, 18, HA, None) for x in (x0, xm, x1) for y in (y0, y1)]
    f.t(a.cx, 360, "横から見た図", 16.5, "slate"); f.t(b.cx, 360, "横から見た図", 16.5, "slate"); f.t(c.cx, 360, "上から見た図", 16.5, "slate"); f.t(a.cx, 104, "地震と風の、横の力に耐える", 16, BR, True); f.t(b.cx, 104, "柱と梁の角を固める", 16, BR, True); f.t(c.cx, 104, "屋根や床の面を、固くする", 16, BR, True); F.append(f)


def f11():
    f = Fig("tkb11_nagare", 540, "屋根の重さは、母屋 7.2 kN、大梁 57.6 kN、柱 28.8 kN と伝わります。", "屋根の重さと雪を 0.8 kN/m² とした例です。母屋・大梁・柱そのものの重さは、含めていません。")
    a, b = f.panels(["上から見た図", "大梁と柱を、横から見た図"], ["n", "t"], [1, 1.15]); X = [a.x0 + 84, a.x0 + 242, a.x0 + 400]; yt, yb = 128, 372; dy = (yb - yt) / 8; f.rect(X[0] + 79, yt + dy * 2.5, 158, dy, "#fbd9b0", None)
    for i in range(9): f.line(X[0], yt + dy * i, X[2], yt + dy * i, MY, 3.2)
    for x in X: f.line(x, yt, x, yb, OB, 7); [f.rect(x - 9, y - 9, 18, 18, HA, None) for y in (yt, yb)]
    f.dim(X[0], X[1], 398, "6 m", "navy", 17); f.dim(X[1], X[2], 398, "6 m", "navy", 17); f.vdim(X[0] - 24, yt, yb, "12 m", "navy", 17, "l"); f.t(a.cx + 8, 100, "母屋1本が大梁に渡す範囲", 16.5, WC, True); f.leader(a.cx + 60, 111, X[1] + 30, yt + dy * 3 - 4, WC); f.t(a.cx + 8, 428, "1.5 m × 6 m = 9 m²", 17, WC, True)
    x0, x1 = b.x0 + 56, b.x1 - 56; y = 222; s = (x1 - x0) / 8
    for i in range(9): x = x0 + s * i; e = i in (0, 8); f.arrow(x, y - (36 if e else 58), x, y - 8, "orange", 3.6, 10)
    f.line(x0, y, x1, y, OB, 11); [f.line(x, y, x, 336, HA, 11) for x in (x0, x1)]; f.line(b.x0 + 20, 342, b.x1 - 20, 342, "slate", 2.2); [f.rect(x - 16, 342, 32, 11, CONC, "navy", 1.5) for x in (x0, x1)]; f.t(b.cx, 138, "中ほどの7か所 7.2 kN、両端 3.6 kN", 17, WC, True); f.t(b.cx, 256, "合計 57.6 kN", 18.5, OB, True); f.dim(x0, x1, 292, "12 m", "navy", 17); [f.arrow(x, 404, x, 360, "green", 5, 14) for x in (x0, x1)]; f.t(x0 + 16, 398, "28.8 kN", 18, "teald", True, "l"); f.t(x1 - 16, 398, "28.8 kN", 18, "teald", True, "r"); F.append(f)


def f12():
    f = Fig("tkb12_miwake", 490, "何につながり、何を受けるかで、似た名前を見分けます。", "左は上から、中央は横から、右は建物の角を横から見た図です。")
    a, b, c = f.panels(["大梁と小梁", "柱と間柱", "母屋と胴縁"], ["n", "n", "n"]); x0, x1, y0, y1 = a.x0 + 46, a.x1 - 46, 116, 296; [f.line(x, y0, x, y1, KB, 5) for x in (x0 + (x1 - x0) / 3, x0 + (x1 - x0) * 2 / 3)]; [f.line(x0, y, x1, y, OB, 8) for y in (y0, y1)]; [f.line(x, y0, x, y1, OB, 8) for x in (x0, x1)]; [f.rect(x - 11, y - 11, 22, 22, HA, None) for x in (x0, x1) for y in (y0, y1)]
    f.t(a.cx, 332, "柱につながる：大梁", 17, OB, True); f.t(a.cx, 360, "梁につながる：小梁", 17, KB, True)
    x0 = b.x0 + 62; xs = b.x1 - 52; f.line(x0, 130, b.cx - 22, 130, OB, 10); zig(f, b.cx - 22, 118, 142); f.line(x0, 126, x0, 296, HA, 12); f.line(b.x0 + 18, 299, b.x1 - 14, 299, "slate", 2.2); [f.arrow(x, 88, x, 120, "orange", 4, 11) for x in (x0, x0 + 44)]; f.t(x0 + 88, 98, "重さ", 16.5, WC, True)
    f.hsec(xs, 138, 40, 34, 6, 7, "#bcd6ec", OB); f.line(xs, 160, xs, 296, MB, 9); f.rect(xs - 26, 120, 9, 176, "#8fa3b8", "navy", 1.5); [f.arrow(xs - 78, y, xs - 30, y, "#1f6fb2", 3, 9) for y in (176, 212, 248)]; f.t(xs - 62, 276, "風", 16.5, "#1f6fb2", True); f.t(b.cx, 332, "床や屋根の重さを支える：柱", 16.5, HA, True); f.t(b.cx, 360, "壁が受ける風を支える：間柱", 16.5, MB, True)
    x0, y0 = c.x0 + 74, 178; x1 = c.x1 - 22; k = -.34; Y = lambda x: y0 + k * (x - x0); f.line(x0, y0, x1, Y(x1), OB, 9); f.line(x0, y0 - 2, x0, 296, HA, 11); f.line(c.x0 + 18, 299, c.x1 - 18, 299, "slate", 2.2); th = math.atan(k); n = (math.sin(th), -math.cos(th))
    for i in range(4): x = x0 + 14 + i * 52; f.circle(x + n[0] * 14, Y(x) + n[1] * 14, 7.5, "#f3c79b", MY, 2.4)
    f.line(x0 - 30 + n[0] * 26, Y(x0 - 30) + n[1] * 26, x1 + n[0] * 26, Y(x1) + n[1] * 26, "#8fa3b8", 5)
    for y in (196, 226, 256, 284): f.rect(x0 - 21, y - 7, 14, 14, "#dfe3bd", DB, 2.4)
    f.line(x0 - 27, 190, x0 - 27, 296, "#8fa3b8", 5); f.t(c.cx, 332, "屋根材を受ける：母屋", 17, MY, True); f.t(c.cx, 360, "外壁材を受ける：胴縁", 17, DB, True); F.append(f)


def f13():
    f = Fig("tkb13_mondai", 470, None); a, b = f.panels(["問1　ア〜オの部材の名前は？", "問2　柱にかかる重さは？"], ["o", "o"], [1.45, 1]); P = proj(a.x0 + 66, 400, 48); souko(f, P, set(), .95); z = lambda x: 2.6 + .3 * min(x, 6 - x)
    for (A, B_, w) in (((6, 0, 0), (6, 0, 2.6), 8), ((0, 0, 2.6), (3, 0, 3.5), 7.5), ((2, 0, z(2)), (2, 6, z(2)), 4), ((6, 0, 1.3), (6, 6, 1.3), 4), ((2, 0, 0), (2, 0, z(2)), 5)): seg(f, P, A, B_, "red", w)
    for s, (x, y), (tx, ty) in (("ア", (P(0, 0, 0)[0] + 20, 190), P(1.1, 0, z(1.1))), ("イ", (P(2, 0, 0)[0] + 42, 378), P(2, 0, .45)), ("ウ", (P(6, 0, 0)[0] - 44, 330), P(6, 0, .8)), ("エ", (P(2, 3, 0)[0] - 34, 108), P(2, 3.4, z(2))), ("オ", (P(6, 6, 0)[0] + 34, 330), P(6, 4.8, 1.3))): f.t(x, y, s, 22, "red", True); f.leader(x + (13 if tx > x else -13), y + 4, tx, ty, "red")
    x0, x1, y = b.x0 + 62, b.x1 - 62, 214; [f.arrow(x0 + (x1 - x0) * i / 6, y - 46, x0 + (x1 - x0) * i / 6, y - 8, "orange", 3.4, 10) for i in range(7)]; f.line(x0, y, x1, y, OB, 10); [f.line(x, y, x, 330, HA, 11) for x in (x0, x1)]; f.line(b.x0 + 24, 334, b.x1 - 24, 334, "slate", 2.2); f.dim(x0, x1, 262, "10 m", "navy", 17); f.t(b.cx, 92, "屋根の重さと雪 1.0 kN/m²", 17, "navy", True); f.t(b.cx, 120, "大梁どうしの間隔 5 m", 17, "navy", True); f.t(b.cx, 366, "大梁1本と、両端の柱", 16.5, "slate"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
