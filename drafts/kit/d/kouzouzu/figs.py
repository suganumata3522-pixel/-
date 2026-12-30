# -*- coding: utf-8 -*-
"""構造図 — 図版。例の建物の寸法・符号・断面は、下の表（XS〜REB, Q〜QL）だけから描く。"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *
F = []; HI, LT = "#f8d2b6", "#f4f7fa"                                   # 注目する梁の塗り・床の塗り
# 例の建物（m, mm）
XS, YS, XB = [0, 7, 14], [0, 6], [3.5, 10.5]                            # 通り芯と小梁の位置
LV = dict(GL=-0.3, F1=0.0, F2=4.0, FR=7.6)                              # 1FL からの高さ
MEM = {"C1": (600, 600), "G1": (400, 700), "G2": (350, 650), "B1": (300, 600)}
REB = {"端部": (4, 3), "中央": (3, 4)}; BAR, STP = "D25", "D13@200"      # G1 の（上端筋, 下端筋）の本数
HS = (400, 200, 8, 13)
# 練習問題の建物
QX, QY, QC = [0, 8, 14], [0, 7], 700
QL = {"G1": (400, 750), "G2": (350, 600), "G3": (400, 700), "G4": (450, 750), "B1": (300, 600)}
QM = {("X", 0): "G1", ("X", 1): "G2", ("Y", 0): "G3", ("Y", 1): "G4", ("Y", 2): "G3"}      # X=横向き（区間）, Y=縦向き（通り）


def ob(ox, oy, s, k=0.5, a=38):
    """斜めから見た図の座標。x=右、y=奥、z=上（m）"""
    ca, sa = k * math.cos(math.radians(a)), k * math.sin(math.radians(a)); return lambda x, y, z: (ox + s * (x + ca * y), oy - s * (z + sa * y))


def grid(f, P, xs, ys, nx=None, ny=None, ext=24, r=14, size=14.5, c="teal", top=8):
    """通り芯（一点鎖線）と通り符号の丸"""
    x0, x1, y0, y1 = P(xs[0], 0)[0], P(xs[-1], 0)[0], P(0, ys[0])[1], P(0, ys[-1])[1]
    for i, x in enumerate(xs): q = P(x, 0)[0]; f.line(q, y1 - top, q, y0 + ext, c, 1.3, CHAIN); nx and bubble(f, q, y0 + ext + r, nx[i], r, c, size)
    for i, y in enumerate(ys): q = P(0, y)[1]; f.line(x0 - ext, q, x1 + top, q, c, 1.3, CHAIN); ny and bubble(f, x0 - ext - r, q, ny[i], r, c, size)


def fuse(f, ox, oy, s, hl=(), dash=None, xs=XS, ys=YS, xb=XB, col=0.6, c="navy", sw=1.7, slab=LT, fill="white", colc="navy", gw=(0.4, 0.35, 0.3), nx=None, ny=None, **g):
    """例の建物の伏図。hl=[("X", 通り j, 区間 i)] を目立たせる。戻り値 P(x,y)"""
    P = lambda x, y: (ox + s * x, oy - s * y); R = lambda x0, y0, x1, y1, h=False: f.rect(*P(x0, y1), s * (x1 - x0), s * (y1 - y0), HI if h else fill, "orange" if h else c, 2.4 if h else sw, dash=None if h else dash)
    f.rect(*P(xs[0] - gw[1] / 2, ys[-1] + gw[0] / 2), s * (xs[-1] - xs[0] + gw[1]), s * (ys[-1] - ys[0] + gw[0]), slab)
    for x in xb: R(x - gw[2] / 2, ys[0] + gw[0] / 2, x + gw[2] / 2, ys[-1] - gw[0] / 2, ("B", x) in hl)
    for i, x in enumerate(xs): R(x - gw[1] / 2, ys[0] + col / 2, x + gw[1] / 2, ys[-1] - col / 2, ("Y", i) in hl)
    for j, y in enumerate(ys):
        for i in range(len(xs) - 1): R(xs[i] + col / 2, y - gw[0] / 2, xs[i + 1] - col / 2, y + gw[0] / 2, ("X", j, i) in hl)
    grid(f, P, xs, ys, nx, ny, **g)
    for x in xs:
        for y in ys: f.rect(*P(x - col / 2, y + col / 2), s * col, s * col, colc)
    return P


NX, NY = ["X1", "X2", "X3"], ["Y1", "Y2"]


def f01():
    f = Fig("kzz01_toha", 398, "同じ階でも、意匠図は部屋、構造図は骨組、設備図は配管や電気を表します。", "3枚とも、例の建物の2階を上から見た図です。丸の付いた線（通り芯）が、共通の目印になります。")
    ps = f.panels(["意匠図", "構造図", "設備図"], ["n", "t", "n"]); s = 15.6; oy = 206
    for p, k in zip(ps, "ABC"):
        ox = p.x0 + 52; P = lambda x, y: (ox + s * x, oy - s * y)
        if k == "B":
            fuse(f, ox, oy, s, nx=NX, ny=NY, ext=14, r=13, size=14, gw=(0.55, 0.5, 0.42), col=0.9); [f.t(P(x, 0)[0], P(0, y)[1] + d, "G1", 15, "navy", True) for x in (1.75, 8.75) for y, d in ((6, 15), (0, -15))]
            for x in XB: f.t(P(x, 0)[0] + 6, P(0, 3)[1], "B1", 15, "navy", True, "l")
        else:
            c = "navy" if k == "A" else "#a9b9c8"; f.rect(*P(-0.2, 6.2), 14.4 * s, 6.4 * s, "#fffdf7" if k == "A" else "#fbfcfd", c, 4 if k == "A" else 2.4); grid(f, P, XS, YS, NX, NY, ext=14, r=13, size=14); [f.rect(*P(x - 0.45, y + 0.45), 0.9 * s, 0.9 * s, "#c9d5e2" if k == "A" else "#e3e9ef", c, 1.4) for x in XS for y in YS]
        if k == "A":
            for x0, x1 in ((1.4, 5.4), (8.2, 12.6)): f.line(*P(x0, -0.2), *P(x1, -0.2), "white", 5); f.line(*P(x0, -0.35), *P(x1, -0.35), "blue", 1.4); f.line(*P(x0, -0.05), *P(x1, -0.05), "blue", 1.4)
            f.line(*P(9, 0), *P(9, 4.3), "navy", 3); f.line(*P(9, 5.8), *P(9, 6), "navy", 3); x, y = P(9, 4.3); r = 1.5 * s; f.path(f"M {x:.1f} {y:.1f} L {x + r:.1f} {y:.1f} A {r:.1f} {r:.1f} 0 0 0 {x:.1f} {y - r:.1f}", "slate", 1.4)
            for x in (1.2, 3.5, 5.8): f.rect(*P(x, 2.2), 1.7 * s, 0.9 * s, "#f0e0c2", "#b9a071", 1.2)
            f.ellipse(P(11.7, 0)[0], P(0, 1.75)[1], 24, 11, "#f0e0c2", "#b9a071", 1.2); f.t(P(4.2, 0)[0], P(0, 3.9)[1], "事務室", 16, "navy", True); f.t(P(11.6, 0)[0], P(0, 3.5)[1], "会議室", 16, "navy", True)
        if k == "C":
            f.rect(*P(0.8, 3.45), 12.2 * s, 0.62 * s, "#cfe3f3", "blue", 1.6)
            for x in (2.2, 5.2, 8.6, 11.8): f.rect(*P(x - 0.2, 4.6), 0.4 * s, 1.15 * s, "#cfe3f3", "blue", 1.3); f.rect(*P(x - 0.42, 5.3), 0.84 * s, 0.75 * s, "white", "blue", 1.6)
            for x in (1.4, 4.4, 7.6, 10.8): f.rect(*P(x, 1.9), 1.8 * s, 0.42 * s, "#fff0b8", "#b98a3a", 1.4)
            f.line(*P(0.9, 0.75), *P(13.2, 0.75), "red", 2.2, "7 4")
    for p, u, v in zip(ps, ("部屋・窓・仕上げ", "柱・梁・床の骨組", "空調・照明・配管"), ("間取りや見た目を決める図", "支える部材を決める図", "暮らしや仕事を支える図")): f.t(p.cx, 270, u, 18, "teald" if p is ps[1] else "navy", True); f.t(p.cx, 296, v, 15.5, "slate")
    F.append(f)


def frame3d(f, O, H1, H2, hi="navy", lo="navy", w=5):
    """例の建物の骨組を斜めから。lo=2階の床まで、hi=その上"""
    ln = lambda p, q, c, ww: f.line(*O(*p), *O(*q), c, ww, cap="round")
    for y in (6, 0):
        for x in XS: ln((x, y, 0), (x, y, H1), lo, w + 1.5); ln((x, y, H1), (x, y, H2), hi, w + 1.5)
        for z, c in ((H1, lo), (H2, hi)):
            ln((0, y, z), (14, y, z), c, w)
            if y: [ln((x, 0, z), (x, 6, z), c, w) for x in XS]


def f02():
    f = Fig("kzz02_fusezu", 462, "伏図は、床の高さで建物を水平に切り、柱・梁・床の並びを描いた図です。", "G1 や B1 は部材の符号（名前）です。右の図は、例の建物の2階の伏図を簡単にしたものです。")
    a, b = f.panels(["建物を水平に切って、上から見る", "2階伏図の例"], ["n", "t"]); O = ob(a.x0 + 44, 344, 21, 0.6, 36); H1, H2 = 4.0, 7.6; ln = lambda p, q, c, w: f.line(*O(*p), *O(*q), c, w, cap="round"); CO = "#a9b9c8"
    for y in (6,):
        for x in XS: ln((x, y, 0), (x, y, H1), CO, 6)
        ln((0, y, H1), (14, y, H1), "navy", 6)
    for x in XS: ln((x, 0, H1), (x, 6, H1), "navy", 6)
    for x in XB: ln((x, 0.4, H1), (x, 5.6, H1), "navy", 3.6)
    for x in XS: ln((x, 0, 0), (x, 0, H1), CO, 7)
    ln((0, 0, H1), (14, 0, H1), "navy", 6); z = 5.0; e = 0.9; f.poly([O(-e, -e, z), O(14 + e, -e, z), O(14 + e, 6 + e, z), O(-e, 6 + e, z)], "#bfe3dc", "teal", 2, op=0.42)
    for x in XS:
        for y in (0, 6): ln((x, y, H1), (x, y, z), "#46607a", 7); q = O(x, y, z); f.rect(q[0] - 6, q[1] - 4, 12, 8, "navy")
    X = O(9.5, 3, z); f.arrow(X[0], 78, X[0], X[1] - 22, "orange", 5.5, 16); f.t(X[0] - 14, 98, "上から見る", 18, "#b24d0c", True, "r"); q = O(-0.2, 4.6, z); f.leader(76, 156, q[0], q[1]); f.t(a.x0 + 12, 142, "切る面（2階の床の少し上）", 16.5, "teald", True, "l")
    P = fuse(f, b.x0 + 92, 286, 22, nx=NX, ny=NY, ext=26, r=15, size=15, gw=(0.5, 0.45, 0.36), col=0.8)
    for x in (1.75, 8.75):
        for y, d in ((6, 18), (0, -18)): f.t(P(x, 0)[0], P(0, y)[1] + d, "G1", 17, "navy", True)
    for x, d in ((0, 9), (7, 9), (14, -9)): f.t(P(x, 0)[0] + d, P(0, 3)[1], "G2", 17, "navy", True, "l" if d > 0 else "r")
    for x in XB: f.t(P(x, 0)[0] + 8, P(0, 3)[1], "B1", 17, "blue", True, "l")
    for x in XS: f.t(P(x, 0)[0], P(0, 6)[1] - 24, "C1", 17, "purple", True)
    for x in (5.2, 12.2): f.t(P(x, 0)[0], P(0, 1.6)[1], "S1", 16, "slate")
    f.dim(P(0, 0)[0], P(7, 0)[0], 92, "7 m", ext=108); f.dim(P(7, 0)[0], P(14, 0)[0], 92, "7 m", ext=108); f.t(b.cx + 14, 362, "C1 柱　G1・G2 大梁　B1 小梁　S1 床", 16, "slate"); F.append(f)


LC = dict(R="blue", F2="orange", F="purple")                          # 屋根・2階・基礎の伏図の色


def f03():
    f = Fig("kzz03_kaigoto", 420, "伏図は、床の高さごとに描き分けます。", "2階伏図に描かれるのは、2階の床を支える梁です。1階の部屋から見ると、天井の上にある梁になります。")
    a, b, c, d = f.panels(["どの高さの図か", "① 基礎伏図", "② 2階伏図", "③ 屋根伏図"], ["n"] * 4, [1.42, 1, 1, 1], size=19.5); s = 13.8; ox, oy = a.x0 + 22, 250; X = lambda x: ox + s * x; Y = lambda z: oy - s * z
    ground(f, a.x0 + 2, X(14.6), Y(-0.3))
    for x in XS: f.rect(X(x - 0.3), Y(7.6), 0.6 * s, 7.6 * s, "#dfe6ee", "slate", 1.4)
    for z, k in ((7.6, "R"), (4.0, "F2")): f.rect(X(-0.3), Y(z), 14.6 * s, 0.75 * s, "#f8d2b6" if k == "F2" else "#cfe3f3", LC[k], 2)
    f.rect(X(-0.3), Y(-0.5), 14.6 * s, 1.0 * s, "#e0d6ef", "purple", 2); [f.rect(X(x - 1), Y(-1.5), 2 * s, 0.55 * s, "#e0d6ef", "purple", 2) for x in XS]
    for z, n, k, u in ((7.22, "③", "R", "屋根"), (3.62, "②", "F2", "2階の床"), (-1.0, "①", "F", "基礎")): f.line(X(14.4), Y(z), X(15.6), Y(z), LC[k], 1.8); f.t(X(15.8), Y(z), n, 20, LC[k], True, "l")
    f.t(X(7), Y(9.4), "建物を横から見た切り口", 15, "slate"); f.t(X(3.5), Y(5.5), "2階", 15.5, "slate"); f.t(X(3.5), Y(1.7), "1階", 15.5, "slate")
    s = 11.4
    for p, k in ((b, "F"), (c, "F2"), (d, "R")):
        ox2, oy2 = p.cx - 7 * s, 218; P = lambda x, y: (ox2 + s * x, oy2 - s * y); cc = LC[k]
        if k == "F": [f.rect(*P(x - 1.05, y + 1.05), 2.1 * s, 2.1 * s, "#e0d6ef", "purple", 1.6) for x in XS for y in YS]
        fuse(f, ox2, oy2, s, c=cc, gw=(0.5, 0.46, 0.4), xb=[] if k == "F" else XB, col=0.75, slab="none" if k == "F" else LT, ext=6, sw=1.6); t = {"F": ("FG1", "FG2"), "F2": ("G1", "G2"), "R": ("RG1", "RG2")}[k]
        f.t(P(1.8 if k != "F" else 3.5, 0)[0], P(0, 6)[1] + 15, t[0], 14.5, cc, True); f.t(P(7, 0)[0] + 7, P(0, 2.6)[1], t[1], 14.5, cc, True, "l")
    for p, u, v in ((b, "基礎と基礎梁", "杭を描く図もある"), (c, "2階の床と、", "それを支える梁"), (d, "屋根と、", "それを支える梁")): f.t(p.cx, 270, u, 17, LC[{b: "F", c: "F2", d: "R"}[p]], True); f.t(p.cx, 296, v, 17 if p is not b else 15.5, LC[{b: "F", c: "F2", d: "R"}[p]] if p is not b else "slate", p is not b)
    F.append(f)


def f04():
    f = Fig("kzz04_miage", 470, "見下げは床を上から見た図、見上げは下から天井側を見た図です。", "線の使い分けは一例です。設計事務所で違うので、図面の題名と注記で確かめます。")
    a, b = f.panels(["どちらから見るか（横から見た切り口）", "同じ場所を描いた伏図の例"], ["n", "t"], [1, 1.12]); s = 33; ox, oy = a.x0 + 82, 352; X = lambda x: ox + s * x; Y = lambda z: oy - s * z
    f.rect(X(-0.3), Y(6.9), 0.6 * s, 6.9 * s, "#dfe6ee", "slate", 1.6); f.rect(X(6.7), Y(6.9), 0.6 * s, 6.9 * s, "#dfe6ee", "slate", 1.6); f.line(X(-0.9), Y(0), X(7.9), Y(0), "slate", 3)
    f.poly([(X(-0.3), Y(4)), (X(7.3), Y(4)), (X(7.3), Y(3.3)), (X(6.7), Y(3.3)), (X(6.7), Y(3.8)), (X(3.65), Y(3.8)), (X(3.65), Y(3.4)), (X(3.35), Y(3.4)), (X(3.35), Y(3.8)), (X(0.3), Y(3.8)), (X(0.3), Y(3.3)), (X(-0.3), Y(3.3))], HI, "orange", 2.2, join="miter")
    person(f, X(1.9), Y(4), 1.65 * s, "blue"); person(f, X(1.9), Y(0), 1.65 * s, "teal"); f.arrow(X(2.45), Y(5.5), X(3.9), Y(4.12), "blue", 4, 12); f.arrow(X(2.45), Y(1.55), X(3.9), Y(3.25), "teal", 4, 12)
    f.t(X(4.05), Y(5.6), "見下げ", 21, "blue", True, "l"); f.t(X(4.05), Y(4.9), "上から見る", 16, "blue", a="l"); f.t(X(4.05), Y(1.75), "見上げ", 21, "teald", True, "l"); f.t(X(4.05), Y(1.05), "下から見る", 16, "teald", a="l"); f.t(X(-0.55), Y(5.2), "2階", 17, "slate", a="r"); f.t(X(-0.55), Y(1.7), "1階", 17, "slate", a="r")
    s = 21.5
    for cx, t, c, dash, u, v in ((b.x0 + 132, "見下げ図", "blue", "6 4", "梁は床に隠れる", "→ 破線で描く例"), (b.x0 + 366, "見上げ図", "teal", None, "梁が手前に見える", "→ 実線で描く例")):
        P = lambda x, y: (cx - 3.5 * s + s * x, 252 - s * y); fuse(f, cx - 3.5 * s, 252, s, dash=dash, xs=[0, 7], xb=[3.5], c=c if c != "teal" else "teal", gw=(0.5, 0.45, 0.4), col=0.8, nx=["X1", "X2"], ext=20, r=14, size=14.5, fill="none" if dash else "white")
        f.t(cx, 90, t, 20, "teald" if c == "teal" else c, True); f.t(cx, 330, u, 16.5, "teald" if c == "teal" else c, True); f.t(cx, 355, v, 16, "slate")
    F.append(f)


def level_marks(f, X, Y, x, L=58, **k): [level(f, X(x), Y(LV[a]), t, L, c="teal", size=16) for a, t in (("FR", "RFL"), ("F2", "2FL"), ("F1", "1FL"))]


def jiku(f, X, Y, s, hl=None, wall=True, sym=True, found=True):
    """Y1 通りの軸組図。hl=(階のキー, 区間)"""
    hG = MEM["G1"][1] / 1000; cw = 0.3
    if found:
        f.rect(X(0.3), Y(0), 13.4 * s, 0.2 * s, "#dfe6ee", "slate", 1.2); f.rect(X(0.3), Y(-0.5), 13.4 * s, 1.0 * s, "#e9eef3", "navy", 1.6); [f.rect(X(x - 1), Y(-1.5), 2 * s, 0.5 * s, "#d6dfe7", "navy", 1.6) for x in XS]
    zb = -1.5 if found else 0.0
    if wall:
        f.rect(X(7.3), Y(3.3), 6.4 * s, (3.3 + (0.5 if found else 0)) * s, "#d9dfe5", "slate", 1.4); [(f.rect(X(x + 0.3), Y(7.6 - hG), 6.4 * s, (3.6 - hG) * s, "#f3f1ea", "slate", 1.2), f.rect(X(x + 1.9), Y(6.35), 3.2 * s, 1.35 * s, GLASS, "blue", 1.6)) for x in (0, 7)]
    for x in XS: f.rect(X(x - cw), Y(LV["FR"]), 2 * cw * s, (LV["FR"] - zb) * s, "#c9d5e2", "navy", 1.8)
    for k in ("F2", "FR"):
        for i in range(2): h = hl == (k, i); f.rect(X(XS[i] + cw), Y(LV[k]), (7 - 2 * cw) * s, hG * s, HI if h else "white", "orange" if h else "navy", 2.6 if h else 1.8)


def f05():
    f = Fig("kzz05_jikugumi", 486, "軸組図は、1つの通りで建物を縦に切り、骨組を横から見た図です。", "例の建物の Y1 通りです。▽は高さの記号で、FL は床の高さ、GL は地面の高さを表します。")
    a, b = f.panels(["どこで切るか（伏図）", "Y1通り軸組図の例"], ["n", "t"], [0.74, 1.8]); s = 12.6; P = fuse(f, a.x0 + 58, 226, s, nx=NX, ny=NY, ext=16, r=13, size=14, gw=(0.5, 0.45, 0.4), col=0.8); y = P(0, 0)[1]
    f.line(P(-0.9, 0)[0], y, P(14.7, 0)[0], y, "red", 3.4); [f.arrow(P(x, 0)[0], y + 84, P(x, 0)[0], y + 56, "red", 3.6, 11) for x in (0, 14)]; f.t(P(7, 0)[0], y + 72, "Y1 通りで切り、", 16, "red", True); f.t(P(7, 0)[0], y + 96, "矢印の向きに見る", 16, "red", True)
    s = 25.5; ox, oy = b.x0 + 98, 334; X = lambda x: ox + s * x; Y = lambda z: oy - s * z; ground(f, X(-1.9), X(15.6), Y(LV["GL"])); jiku(f, X, Y, s)
    for i, x in enumerate(XS): f.line(X(x), 98, X(x), Y(7.6) - 2, "teal", 1.3, CHAIN); bubble(f, X(x), 84, NX[i], 14, "teal", 14.5)
    for i in range(2): f.arrow(X(XS[i]) + 2, 116, X(XS[i + 1]) - 2, 116, "slate", 1.6, 8, both=True); f.rect(X(XS[i] + 3.5) - 20, 106, 40, 20, "white"); f.t(X(XS[i] + 3.5), 116, "7 m", 16, "slate"); f.t(X(XS[i] + 3.5), Y(7.25), "RG1", 15, "navy", True); f.t(X(XS[i] + 3.5), Y(3.65), "2G1", 15, "navy", True); f.t(X(XS[i] + 3.5), Y(-1.02), "FG1", 15, "navy", True)
    f.t(X(10.5), Y(1.7), "EW18（耐震壁）", 17, "navy", True); [f.t(X(x), Y(5.68), "窓", 16, "blue", True) for x in (3.5, 10.5)]; level_marks(f, X, Y, 14.3); f.t(X(-2.0), Y(LV["GL"]) , "GL", 16, "slate", True, "r")
    f.vdim(X(0) - 26, Y(7.6), Y(4.0), "3.6 m", side="l", ext=X(-0.4)); f.vdim(X(0) - 26, Y(4.0), Y(0), "4.0 m", side="l", ext=X(-0.4)); f.t(X(0) + 13, Y(1.8), "C1", 16, "purple", True, "l"); f.t(X(0) - 32, Y(-1.75), "F1", 16, "slate", True, "r"); F.append(f)


def rcsec(f, cx, cy, k, b, h, top, bot, tc="orange", bc="blue", r=4.6, cover=52, sel=True):
    """RC梁の断面。top/bot=本数"""
    B, H = b * k, h * k; f.rect(cx - B / 2, cy - H / 2, B, H, CONC, "navy", 2.4); q = cover * k; f.rect(cx - B / 2 + q - r - 1.5, cy - H / 2 + q - r - 1.5, B - 2 * q + 2 * r + 3, H - 2 * q + 2 * r + 3, "none", "teal", 2, rx=4)
    for n, y, c in ((top, cy - H / 2 + q, tc), (bot, cy + H / 2 - q, bc)):
        for i in range(n): f.circle(cx - B / 2 + q + (B - 2 * q) * i / (n - 1), y, r, c, None)
    return cx - B / 2, cx + B / 2, cy - H / 2, cy + H / 2


def f06():
    f = Fig("kzz06_list", 494, "部材リストには、符号ごとの断面の寸法と、鉄筋や鋼材が書かれています。", "数値は説明用の架空の例です。左右の断面は、縮尺をそろえていません。")
    a, b = f.panels(["鉄筋コンクリートの梁 G1", "鉄骨の梁 SG1"], ["n", "n"], [1.9, 1]); xs = [a.x0 + 8, a.x0 + 118, a.x0 + 355, a.x1 - 8]; ys = [72, 104, 300, 332, 364, 396]
    f.rect(xs[0], ys[0], xs[-1] - xs[0], ys[1] - ys[0], HEAD_N); f.rect(xs[0], ys[0], xs[1] - xs[0], ys[-1] - ys[0], HEAD_N)
    for y in ys: f.line(xs[0], y, xs[-1], y, "line", 1.6)
    for x in xs: f.line(x, ys[0], x, ys[-1], "line", 1.6)
    mid = lambda i: (ys[i] + ys[i + 1]) / 2
    for i, (t, c) in enumerate((("位置", "navy"), ("断面", "navy"), ("上端筋", "orange"), ("下端筋", "blue"), ("あばら筋", "teald"))): f.t((xs[0] + xs[1]) / 2, mid(i), t, 17, "#b24d0c" if c == "orange" else c, True)
    W, H = MEM["G1"]
    for j, pos in enumerate(("端部", "中央")):
        cx = (xs[j + 1] + xs[j + 2]) / 2; t, u = REB[pos]; f.t(cx, mid(0), pos, 18, "navy", True); x0, x1, y0, y1 = rcsec(f, cx + 8, mid(1) - 9, 0.225, W, H, t, u); f.vdim(x0 - 14, y0, y1, str(H), side="l", ext=x0 - 3); f.t(cx + 8, y1 + 14, str(W), 16, "slate")
        f.t(cx, mid(2), f"{t}-{BAR}", 18, "#b24d0c", True); f.t(cx, mid(3), f"{u}-{BAR}", 18, "blue", True); f.t(cx, mid(4), STP, 18, "teald", True)
    k = 0.42; h, w, tw_, tf = HS; cx, cy = b.cx + 4, 214; f.hsec(cx, cy, h * k, w * k, tw_ * k, tf * k, STEEL, "navy", 2); f.vdim(cx - w * k / 2 - 18, cy - h * k / 2, cy + h * k / 2, str(h), side="l", ext=cx - w * k / 2 - 4);     f.arrow(cx - w * k / 2, cy - h * k / 2 - 16, cx + w * k / 2, cy - h * k / 2 - 16, "slate", 1.6, 8, both=True); f.t(cx, cy - h * k / 2 - 32, str(w), 16, "slate"); f.leader(cx + 34, cy, cx + 1, cy); f.t(cx + 39, cy, "ウェブ 8", 16, "slate", a="l"); f.leader(cx + 50, cy + h * k / 2 - 30, cx + 28, cy + h * k / 2 - 3); f.t(cx + 42, cy + h * k / 2 - 42, "フランジ 13", 16, "slate", a="l", maxw=106)
    f.t(b.cx, 340, "H-400×200×8×13", 20, "navy", True); f.t(b.cx, 370, "高さ×幅×ウェブ×フランジ", 16, "slate"); F.append(f)


def f07():
    f = Fig("kzz07_fugou", 500, "アルファベットが部材の種類を、数字がその中の番号を表します。", "EW18 の 18 は壁の厚さ（18 cm）です。階を表す 2 や R は省いています。符号は設計事務所で違います。")
    f.panels("符号と部材の対応（骨組を斜めから見た図）", ["n"]); O = ob(236, 330, 28, 0.62, 36); H1, H2 = 3.6, 6.9; Lx = 14; CO = "#8fa3b8"; ln = lambda p, q, c, w: f.line(*O(*p), *O(*q), c, w, cap="round"); zf = -1.0
    ln((0, 6, zf), (Lx, 6, zf), "#c5ced8", 6); [ln((x, 0, zf), (x, 6, zf), "#c5ced8", 6) for x in XS]
    for x in XS: ln((x, 6, zf), (x, 6, H1), "#c5ced8", 7); ln((x, 6, H1), (x, 6, H2), "#c5ced8", 7)
    ln((0, 6, H1), (Lx, 6, H1), CO, 5); ln((0, 6, H2), (Lx, 6, H2), CO, 5)
    f.poly([O(7, 0, H1), O(14, 0, H1), O(14, 6, H1), O(7, 6, H1)], "#dfe8ee", None, op=0.9); f.poly([O(14, 0, H1), O(16, 0, H1), O(16, 6, H1), O(14, 6, H1)], "#f8d2b6", "orange", 1.8)
    for x in XS: ln((x, 0, H1), (x, 6, H1), "navy", 6); ln((x, 0, H2), (x, 6, H2), "navy", 6)
    for z in (H1, H2): ln((3.5, 0.3, z), (3.5, 5.7, z), "blue", 4.4)
    f.poly([O(7.3, 0, zf), O(13.7, 0, zf), O(13.7, 0, H1), O(7.3, 0, H1)], "#c9d5e2", "slate", 1.6)
    ln((0.2, 0, 0.1), (6.8, 0, H1 - 0.2), "red", 3.4); ln((6.8, 0, 0.1), (0.2, 0, H1 - 0.2), "red", 3.4)
    for x in XS:
        for d in (-0.45, 0.45): f.rect(O(x + d, 0, -1.9)[0] - 5, O(0, 0, -1.9)[1], 10, 34, "#e9e0d2", "slate", 1.4)
    ln((0, 0, zf), (Lx, 0, zf), "teal", 8)
    for x in XS: ln((x, 0, zf), (x, 0, H2), "purple", 9); q = O(x, 0, -1.35); f.rect(q[0] - 26, q[1], 52, 16, "#d6dfe7", "navy", 1.8)
    ln((0, 0, H1), (Lx, 0, H1), "navy", 7); ln((0, 0, H2), (Lx, 0, H2), "navy", 7)
    def lab(p, tx, ty, s_, u, c, a="l"):
        x, y = O(*p); g = -6 if a == "l" else 6; f.leader(tx + g, ty, x, y); f.t(tx, ty, s_, 20, c, True, a); f.t(tx + (tw(s_, 20, True) + 8) * (1 if a == "l" else -1), ty + 1, u, 16, "slate", a=a)
    lab((0, 0, 5.4), 196, O(0, 0, 5.4)[1], "C1", "柱", "purple", "r"); lab((1.6, 0, 1.0 - 0.13), 196, O(0, 0, 1.6)[1], "V1", "ブレース", "red", "r"); lab((2.6, 0, zf), 196, O(0, 0, -0.35)[1], "FG1", "基礎梁", "teald", "r"); lab((-0.7, 0, -1.6), 196, O(0, 0, -1.62)[1], "F1", "基礎", "navy", "r"); lab((0.3, 0, -2.7), 196, O(0, 0, -2.85)[1], "P1", "杭", "slate", "r")
    [(f.t(x, y, s_, 20, c, True, "l"), f.t(x + 32, y + 1, u, 16, "slate", a="l")) for x, y, s_, u, c in ((336, 152, "G1", "大梁", "navy"), (380, 115, "B1", "小梁", "blue"))]; lab((14, 3.6, H2), 740, 92, "G2", "大梁", "navy"); lab((12.4, 3.8, H1), 740, 146, "S1", "床（スラブ）", "slate"); lab((15.4, 3.2, H1), 740, 200, "CS1", "片持ちの床", "#b24d0c"); lab((12.6, 0, 1.2), 740, 254, "EW18", "耐震壁", "navy"); F.append(f)


def f08():
    f = Fig("kzz08_tsuiseki", 504, "1本の梁を伏図 → 軸組図 → リストの順に追うと、位置・高さ・断面がそろいます。", "オレンジ色の部分が、3枚とも同じ梁（2階の床を支える G1）です。")
    a, b, c = f.panels(["① 伏図で位置", "② 軸組図で高さ", "③ リストで断面"], ["t", "t", "t"]); s = 15.2; P = fuse(f, a.x0 + 62, 214, s, hl=[("X", 0, 0)], nx=NX, ny=NY, ext=18, r=14, size=14.5, gw=(0.66, 0.5, 0.42), col=0.9)
    f.t(P(3.5, 0)[0] - 26, P(0, 0)[1] - 20, "G1", 20, "#b24d0c", True); f.t(P(10.5, 0)[0] - 22, P(0, 0)[1] - 18, "G1", 15.5, "slate"); [f.t(P(x, 0)[0] - 22, P(0, 6)[1] + 18, "G1", 15.5, "slate") for x in (3.5, 10.5)]; f.t(a.x0 + 14, 82, "2階伏図", 16, "slate", a="l")
    s = 15.2; ox, oy = b.x0 + 40, 254; X = lambda x: ox + s * x; Y = lambda z: oy - s * z; f.line(X(-1.2), Y(0), X(15.2), Y(0), "slate", 2.4); jiku(f, X, Y, s, hl=("F2", 0), wall=False, found=False)
    for i, x in enumerate(XS): bubble(f, X(x), 110, NX[i], 14, "teal", 14.5); f.line(X(x), 124, X(x), Y(7.6), "teal", 1.2, CHAIN)
    f.t(b.x0 + 14, 82, "Y1通り軸組図", 16, "slate", a="l"); f.line(X(14.3), Y(4), X(15.4), Y(4), "teal", 1.8); f.t(X(15.5), Y(4), "2FL", 14.5, "teald", True, "l", maxw=30); f.line(X(14.3), Y(0), X(15.4), Y(0), "teal", 1.8); f.t(X(15.5), Y(0), "1FL", 14.5, "teald", True, "l", maxw=30); f.t(X(3.5), Y(4.95), "G1", 20, "#b24d0c", True); f.arrow(X(2.6), Y(3.3) + 2, X(2.6), Y(0) - 2, "teal", 2, 8, both=True); f.t(X(2.6) + 8, Y(1.65), "3.3 m", 16, "teald", True, "l")
    W, H = MEM["G1"]; t, u = REB["端部"]; x0, x1, y0, y1 = rcsec(f, c.cx - 46, 186, 0.235, W, H, t, u, tc="orange", bc="blue"); f.vdim(x0 - 12, y0, y1, str(H), side="l", ext=x0 - 3); f.t(c.cx - 46, y1 + 14, str(W), 16, "slate"); f.t(c.x0 + 14, 82, "リスト G1 端部", 16, "slate", a="l")
    f.leader(x1 + 18, y0 + 6, x1 - 13, y0 + 13); f.t(x1 + 22, y0 + 5, f"上端筋 {t}-{BAR}", 15.5, "#b24d0c", True, "l", maxw=112); f.leader(x1 + 18, 186, x1 - 9, 186); f.t(x1 + 22, 186, STP, 15.5, "teald", True, "l"); f.leader(x1 + 18, y1 - 6, x1 - 13, y1 - 13); f.t(x1 + 22, y1 - 5, f"下端筋 {u}-{BAR}", 15.5, "blue", True, "l", maxw=112)
    for p, ls in ((a, ("Y1 通り、X1〜X2 の間", "スパンは 7 m")), (b, ("梁の上端は 2FL", "1FL から梁の下は 3.3 m")), (c, ("幅 400 mm、せい 700 mm", "鉄筋の本数と太さ"))): f.rect(p.x0 + 6, 324, p.w - 12, 78, "#eef8f5", None); f.t(p.cx, 348, ls[0], 18, "teald", True, maxw=p.w - 24); f.t(p.cx, 378, ls[1], 18, "teald", True, maxw=p.w - 24)
    F.append(f)


def f09():
    f = Fig("kzz09_junban", 355); f.steps(("見る図面", "確かめること"), [("構造特記仕様書", "材料の強さや、鉄筋のつなぎ方など、全体に共通する決まり"), ("伏図", "柱・梁・床の位置と符号、通り芯の間隔（スパン）"), ("軸組図", "階高、梁の高さ、壁や開口、ブレースの位置"), ("部材リスト", "符号ごとの断面の寸法と、鉄筋や鋼材"), ("詳細図", "鉄筋の組み方や、鉄骨の接合部の納まり")]); F.append(f)


def f10():
    f = Fig("kzz10_shougou", 474, "構造図は、意匠図と計算書の両方に照らし合わせて確かめます。", "どちらも、わざと食い違わせた例です。食い違いが残ると、現場でつくり直すことになりかねません。")
    a, b = f.panels(["意匠図と：窓と耐震壁がぶつかる", "計算書と：断面の寸法が違う"], ["r", "r"], size=20); s = 24; w, h = 7, 4
    for cx, t, k in ((a.x0 + 116, "意匠図", 0), (a.x1 - 116, "構造図（軸組図）", 1)):
        X = lambda x: cx - 3.5 * s + s * x; Y = lambda z: 246 - s * z; f.t(cx, 96, t, 18, "navy", True); f.rect(X(0), Y(4), 7 * s, 4 * s, "#f3f1ea" if not k else "#d9dfe5", "slate", 1.6)
        for x in (0, 7): f.rect(X(x) - 7, Y(4), 14, 4 * s, "#c9d5e2", "navy", 1.8)
        f.rect(X(0) - 7, Y(4), 7 * s + 14, 0.7 * s, "white", "navy", 1.8); f.line(X(-0.7), Y(0), X(7.7), Y(0), "slate", 2.6)
        if not k: f.rect(X(1.8), Y(2.6), 3.4 * s, 1.6 * s, GLASS, "blue", 2.2); f.t(X(3.5), Y(1.8), "窓", 18, "blue", True)
        else: f.t(X(3.5), Y(1.9), "EW18", 19, "navy", True); f.t(X(3.5), Y(1.0), "開口なし", 15.5, "slate")
        for i, x in enumerate((0, 7)): f.line(X(x), Y(0) + 4, X(x), Y(0) + 18, "teal", 1.4); bubble(f, X(x), Y(0) + 32, ("X2", "X3")[i], 14, "teal", 14.5)
    f.cross(a.cx, 198, 11); f.t(a.cx, 332, "窓を描いた所が、耐震壁になっている", 17.5, "red", True); f.t(a.cx, 360, "通り芯・柱・開口・床の高さを比べる", 16.5, "teald", True)
    k = 0.2
    for cx, t, H, c in ((b.x0 + 130, "計算書", 750, "slate"), (b.x1 - 118, "部材リスト", 700, "navy")):
        f.t(cx, 96, t, 18, "navy", True); f.t(cx, 124, "G1", 17, "navy", True); y1 = 290; W = 400 * k; f.rect(cx - W / 2, y1 - H * k, W, H * k, CONC, c, 2.4); f.vdim(cx - W / 2 - 14, y1 - H * k, y1, str(H), c="red", size=18, side="l", ext=cx - W / 2 - 3); f.t(cx, y1 + 16, "400", 16, "slate")
    y = 290 - 750 * k; f.line(b.x0 + 176, y, b.x1 - 72, y, "red", 1.6, "6 4"); f.cross(b.cx - 24, 216, 11); f.t(b.cx, 332, "梁の高さが 50 mm 小さく描かれている", 17.5, "red", True); f.t(b.cx, 360, "符号・断面・鉄筋・材料の強さを比べる", 16.5, "teald", True); F.append(f)


def f11():
    f = Fig("kzz11_machigai", 494, "階・向き・上下を取り違えると、別の部材を見てしまいます。", "見上げ図の向きは、よくある描き方の例です。通り符号の並びで確かめれば、取り違えを防げます。")
    a, b, c = f.panels(["2G1 はどこの梁？", "見上げ図の左右は？", "上端筋はどちら側？"], ["r", "r", "r"], size=20)
    for p, ng, ok in ((a, "2階の天井の上にある梁", "2階の床を支える梁"), (b, "左右を入れ替えて読む", "X1、X2 の順のまま読む"), (c, "本数の多い側が上端筋", "上の列が上端筋")): f.rect(p.x0 + 6, 316, p.w - 12, 36, "#fdf1ee", None); f.rect(p.x0 + 6, 360, p.w - 12, 36, "#e9f6f2", None); f.cross(p.x0 + 26, 334, 7.5); f.check(p.x0 + 26, 378, 9.5); f.t(p.x0 + 44, 334, ng, 17, "red", True, "l", maxw=p.w - 54); f.t(p.x0 + 44, 378, ok, 17, "teald", True, "l", maxw=p.w - 54)
    s = 24; X = lambda x: a.x0 + 48 + s * x; Y = lambda z: 292 - s * z; f.line(X(-0.7), Y(0), X(7.7), Y(0), "slate", 2.8)
    for x in (0, 7): f.rect(X(x) - 7, Y(7.6), 14, 7.6 * s, "#dfe6ee", "slate", 1.6)
    for z, fl, cc in ((7.6, "#fbe6df", "red"), (4.0, "#cfeae3", "teal")): f.rect(X(0) - 7, Y(z), 7 * s + 14, 0.8 * s, fl, cc, 2.6)
    f.t(X(3.5), Y(5.2), "2階", 18, "slate", True); f.t(X(3.5), Y(1.5), "1階", 18, "slate", True); f.cross(X(3.5), Y(7.2), 6.5, w=3.6); f.t(X(3.5), Y(3.6), "2G1", 16.5, "teald", True); f.line(X(7.35), Y(4), X(8.1), Y(4), "teal", 1.8); f.t(X(8.3), Y(4), "2FL", 15.5, "teald", True, "l", maxw=40)
    s = 9.6
    for y0, nx, okk in ((124, ["X3", "X2", "X1"], False), (238, NX, True)):
        ox = b.x0 + 84; P = lambda x, y: (ox + s * x, y0 + 52 - s * y); xb = [3.5] if okk else [10.5]; cc = "teal" if okk else "red"; fuse(f, ox, y0 + 52, s, c=cc, xb=xb, gw=(0.55, 0.55, 0.5), col=0.95, slab="#f3faf8" if okk else "#fdf6f3", colc=cc)
        for i, x in enumerate(XS): bubble(f, P(x, 0)[0], y0 - 24, nx[i], 13, cc, 14)
        if okk: f.check(b.x0 + 34, y0 + 24, 10)
        else: f.cross(b.x0 + 34, y0 + 24, 8)
    k = 0.215; t, u = REB["中央"]; W, H = MEM["G1"]; x0, x1, y0, y1 = rcsec(f, c.cx - 40, 186, k, W, H, t, u); f.t(c.cx - 40, 92, "G1 中央の断面", 16.5, "slate"); f.leader(x1 + 22, y0 + 12, x1 - 12, y0 + 12); f.t(x1 + 27, y0 + 4, "上端筋", 17, "#b24d0c", True, "l"); f.t(x1 + 27, y0 + 26, f"{t}-{BAR}", 16, "#b24d0c", a="l"); f.leader(x1 + 22, y1 - 12, x1 - 12, y1 - 12); f.t(x1 + 27, y1 - 26, "下端筋", 17, "blue", True, "l"); f.t(x1 + 27, y1 - 4, f"{u}-{BAR}", 16, "blue", a="l"); f.t(c.cx, 286, "本数は、場所によって変わる", 16, "slate"); F.append(f)


def f12():
    f = Fig("kzz12_mondai", 392); a, b = f.panels(["練習問題：2階伏図", "梁リスト（幅 × せい、mm）"], ["o", "o"], [1.75, 1], bottom=392); s = 27; ox, oy = a.x0 + 112, 312
    P = fuse(f, ox, oy, s, xs=QX, ys=QY, xb=[4], col=QC / 1000, gw=(0.45, 0.45, 0.32), nx=NX, ny=NY, ext=20, r=15, size=15)
    for i in range(2):
        for y, d in ((7, 18), (0, -18)): f.t(P((QX[i] + QX[i + 1]) / 2 + (1.6 if i == 0 else 0), 0)[0], P(0, y)[1] + d, QM["X", i], 18, "navy", True)
    for i, x in enumerate(QX): sd = -1 if i == 2 else 1; f.t(P(x, 0)[0] + sd * 10, P(0, 3.5)[1], QM["Y", i], 18, "navy", True, "l" if sd > 0 else "r")
    f.t(P(4, 0)[0] + 9, P(0, 3.5)[1], "B1", 18, "blue", True, "l")
    for i in range(2): f.dim(P(QX[i], 0)[0], P(QX[i + 1], 0)[0], 84, f"{QX[i + 1] - QX[i]} m", ext=P(0, 7)[1] - 14)
    f.vdim(P(14, 0)[0] + 30, P(0, 7)[1], P(0, 0)[1], f"{QY[1]} m", ext=P(14, 0)[0] + 12); f.t(P(14, 0)[0] + 22, 350, "柱 700 角", 15.5, "slate", a="l"); f.line(P(14, 0)[0] + 20, 344, P(14, 0)[0] + 10, 320, "slate", 1.4)
    x0, x1 = b.x0 + 26, b.x1 - 26; xm = x0 + 88; y = 84; f.rect(x0, y, x1 - x0, 36, HEAD_N); f.t((x0 + xm) / 2, y + 18, "符号", 17, "navy", True); f.t((xm + x1) / 2, y + 18, "断面", 17, "navy", True)
    for i, (k, (w, h)) in enumerate(QL.items()): yy = y + 36 + 40 * i; f.line(x0, yy, x1, yy, "line", 1.5); f.t((x0 + xm) / 2, yy + 20, k, 19, "blue" if k[0] == "B" else "navy", True); f.t((xm + x1) / 2, yy + 20, f"{w} × {h}", 19, "ink")
    ye = y + 36 + 40 * len(QL); f.line(x0, ye, x1, ye, "line", 1.5); [f.line(x, y, x, ye, "line", 1.5) for x in (x0, xm, x1)]; f.t(b.cx, ye + 28, "数値は架空の例です", 15.5, "slate"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
