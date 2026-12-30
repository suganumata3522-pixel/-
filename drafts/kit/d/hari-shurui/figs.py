# -*- coding: utf-8 -*-
"""梁の種類 — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *
from mech import Frame, Beam
F = []; G, B = "navy", "blue"                     # 大梁＝紺、小梁＝青
GF, BF, LOADF = "#d3dce6", "#dbe8f4", "#fbeee2"   # 塗り：大梁・小梁・受け持つ床


class Fig(Fig):
    """数式の = と × の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("×", "\\,×\\,").replace("=", "\\,=\\,"), *a, **k)


def fuse(f, ox, oy, xs, ys, s, small=(), nx=None, ny=None, col=0.8, gw=7, bw=4.6, gap=0.22, **k):
    """大梁（紺）と小梁（青）を描き分けた平面図。small=[(x0,y0,x1,y1)] m。戻り値 P"""
    P = plan(f, ox, oy, xs, ys, s, nx, ny, col=0, beams=False, **k)
    for y in ys: f.line(*P(xs[0], y), *P(xs[-1], y), G, gw)
    for x in xs: f.line(*P(x, ys[0]), *P(x, ys[-1]), G, gw)
    for x0, y0, x1, y1 in small:
        L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L * gap, (y1 - y0) / L * gap; f.line(*P(x0 + ux, y0 + uy), *P(x1 - ux, y1 - uy), B, bw)
    for x in xs:
        for y in ys: q = P(x, y); d = col * s; f.rect(q[0] - d / 2, q[1] - d / 2, d, d, "navy")
    return P


def ob(ox, oy, s, k=0.5, a=38):
    """斜めから見た図の座標。x=右、y=奥、z=上（m）"""
    ca, sa = k * math.cos(math.radians(a)), k * math.sin(math.radians(a)); return lambda x, y, z: (ox + s * (x + ca * y), oy - s * (z + sa * y))


def f01():
    f = Fig("hrs01_toha", 456, "梁は横向きの部材で曲げとせん断を、柱は縦向きの部材でおもに圧縮を受けます。", "床の重さを受けるときの図です。柱と梁を一体にした骨組では、地震のとき、柱にも曲げとせん断が生じます。")
    a, b, c = f.panels(["骨組の中の位置", "梁に生じる力", "柱に生じる力"], ["n", "n", "n"], [1.25, 1.2, 0.8]); s = 29; ox, oy = a.x0 + 38, 316
    ground(f, a.x0 + 4, a.x0 + 218, oy + 0.4 * s); P = frame_section(f, ox, oy, [5.4], [3.3, 3.0], s, gl=0.4)
    f.udl(P(0, 0)[0], P(5.4, 0)[0], P(0, 6.3)[1], 24, "屋根や床の重さ", size=16.5); f.udl(P(0.45, 0)[0], P(4.95, 0)[0], P(0, 3.3)[1], 20)
    x = a.x0 + 230
    for y, s_, tx, ty in ((148, "梁（横向き）", P(5.2, 0)[0], P(0, 5.85)[1]), (196, "床", P(5.45, 0)[0], P(0, 3.21)[1]), (268, "柱（縦向き）", P(5.4, 0)[0], P(0, 1.5)[1]), (352, "基礎", P(5.9, 0)[0], P(0, -1.45)[1])):
        f.leader(x - 4, y, tx, ty); f.t(x, y, s_, 17, "navy", s_[0] in "梁柱", "l")
    bm = Beam(6, [(0, "pin"), (6, "roller")], [("w", 0, 6, 10, "床の重さ")]).solve(); x0, x1 = b.x0 + 48, b.x1 - 48
    f.beam_load(bm, x0, x1, 130, w_h=24, sup_s=0.8); f.beam_defl(bm, x0, x1, 130, 24); f.t(b.cx, 174, "たわむ", 16, "#b24d0c", True); f.line(b.x0 + 10, 200, b.x1 - 10, 200, "line", 1.5)
    cx, cy, R, th = b.x0 + 84, 258, 120, 0.92; Q = lambda t, v: (cx + (R + v) * math.sin(t), cy - R + (R + v) * math.cos(t)); T = [-th / 2 + th * i / 30 for i in range(31)]
    f.poly([Q(t, -17) for t in T] + [Q(t, 17) for t in reversed(T)], STEEL, "navy", 2.2)
    for sg in (-1, 1): q = Q(sg * th / 2, 0); f.moment(q[0] + sg * 6, q[1] + 2, 27, sg < 0, None, "red", 3.6, span=170, start=(105 if sg < 0 else 75))
    f.t(cx, 312, "曲げ", 19, "red", True); f.t(cx, 338, "曲げようとする働き", 15.5, "slate")
    cx = b.x1 - 80; f.rect(cx - 42, cy - 36, 42, 46, STEEL, "navy", 2.2); f.rect(cx, cy - 18, 42, 46, STEEL, "navy", 2.2); f.arrow(cx - 56, cy + 22, cx - 56, cy - 28, "blue", 4, 12); f.arrow(cx + 56, cy - 28, cx + 56, cy + 22, "blue", 4, 12)
    f.t(cx, 312, "せん断", 19, "blue", True); f.t(cx, 338, "ずらそうとする働き", 15.5, "slate")
    x = c.cx; f.load(x, 142, 40, "上からの重さ", size=16.5); f.rect(x - 24, 142, 48, 12, "#f3eef9", "purple", 1.6, dash="4 3"); f.rect(x - 24, 154, 48, 92, "#ded3ee", "purple", 2.4); f.react(x, 246, None, 34); f.t(x, 312, "圧縮", 19, "purple", True); f.t(x, 338, "押し縮める働き", 15.5, "slate"); F.append(f)


def f02():
    f = Fig("hrs02_fusezu", 448, "柱につながる梁が大梁、大梁に架かる梁が小梁です。", "伏図（ふせず）は、柱や梁の並びを上から見た図です。右の図は床を省き、骨組だけを描いています。")
    a, b = f.panels(["上から見た図（伏図の例）", "同じ骨組を斜めから見る"], ["n", "n"]); s = 26
    P = fuse(f, a.x0 + 88, 272, [0, 6, 12], [0, 6], s, [(3, 0, 3, 6), (9, 0, 9, 6)], ["X1", "X2", "X3"], ["Y1", "Y2"])
    for x in (3, 9): q = P(x, 3); f.t(q[0] + 9, q[1], "小梁", 18, B, True, "l")
    for x in (3, 9): f.t(P(x, 0)[0], P(0, 6)[1] - 18, "大梁", 18, G, True)
    q = P(0, 3); f.t(q[0] + 11, q[1], "大梁", 18, G, True, "l"); f.leader(P(6, 0)[0] + 60, 334, P(6, 0)[0] + 8, P(0, 0)[1] + 8); f.t(P(6, 0)[0] + 66, 338, "柱", 17, "navy", True, "l")
    O = ob(b.x0 + 28, 326, 27, 0.6); H = 4.4; CO = "#8fa3b8"; ln = lambda p, q, c, w: f.line(*O(*p), *O(*q), c, w, cap="round")
    for x in (0, 6, 12): ln((x, 6, 0), (x, 6, H), CO, 8)
    ln((0, 6, H), (12, 6, H), G, 8)
    for x in (0, 6, 12): ln((x, 0, H), (x, 6, H), G, 8)
    for x in (3, 9): ln((x, 0.45, H), (x, 5.55, H), B, 5.5)
    for x in (0, 6, 12): ln((x, 0, 0), (x, 0, H), CO, 9)
    ln((0, 0, H), (12, 0, H), G, 8)
    q = O(3, 3, H); f.leader(q[0] + 2, 96, *q); f.t(q[0] + 2, 82, "小梁", 18, B, True); q = O(4.4, 0, H); f.leader(q[0], q[1] + 34, *q); f.t(q[0], q[1] + 48, "大梁", 18, G, True); q = O(12, 0, 1.4); f.leader(q[0] - 38, q[1], *q); f.t(q[0] - 44, q[1], "柱", 18, "slate", True, "r"); F.append(f)


def frame3():
    fr = Frame(); [fr.node(n, x, y) for n, x, y in (("A", 0, 0), ("B", 0, 3.6), ("C", 6, 3.6), ("D", 6, 0))]
    fr.member("AB", "A", "B").member("BC", "B", "C").member("DC", "D", "C").support("A", "fix").support("D", "fix").udl("BC", 10); fr.nodal("B", fx=26); return fr


def f03():
    f = Fig("hrs03_yakuwari", 436, "大梁は床の重さと地震の力を、小梁はおもに床の重さを受けます。", "左の破線は、計算した変形を大きく描いたものです。大梁は、柱と一緒に曲がって抵抗します。")
    a, b = f.panels(["大梁：柱と一体で、横の力にも抵抗する", "小梁：床の重さを、両端の大梁へ渡す"], ["n", "n"], size=20); fr = frame3(); r = fr.solve(); s = 45; v = f.frame(fr, a.x0 + 116, 318, s)
    f.udl(v.P(0, 0)[0], v.P(6, 0)[0], v.P(0, 3.6)[1] - 4, 24, "床の重さ", size=17); f.line(*v.pt("A"), *v.pt("B"), "#8fa3b8", 8); f.line(*v.pt("D"), *v.pt("C"), "#8fa3b8", 8); f.line(*v.pt("B"), *v.pt("C"), G, 9, cap="round"); v.supports(); f.hload(*v.pt("B"), 50); f.t(v.pt("B")[0] - 12, v.pt("B")[1] + 22, "地震の力", 17, "#b24d0c", True, "r")
    J = r.info["BC"]; m = max(abs(q) for q in J["ux"] + J["v"]); v.defl(r, 34 / m, w=3.2); f.t(v.P(3, 0)[0] + 16, v.P(0, 2.12)[1], "大梁", 18, G, True); f.t(v.P(0, 0)[0] - 14, v.P(0, 1.7)[1], "柱", 17, "slate", True, "r")
    x0, x1, y = b.x0 + 78, b.x1 - 78, 168; f.udl(x0 + 12, x1 - 12, y, 30, "床の重さ", size=17); f.rect(x0 + 14, y, x1 - x0 - 28, 30, BF, "blue", 2.4); f.t((x0 + x1) / 2, y + 15, "小梁", 18, B, True)
    for x, sd in ((x0, "r"), (x1, "l")): f.hsec(x, y + 23, 46, 24, 4, 5, GF, G); f.arrow(x, y + 54, x, y + 104, "orange", 4.6); f.t(x + (12 if sd == "r" else -12), y + 80, "大梁へ", 17, "#b24d0c", True, "l" if sd == "r" else "r"); f.t(x + (-20 if sd == "r" else 20), y + 23, "大梁", 17, G, True, "r" if sd == "r" else "l")
    f.t(b.cx, 306, "柱にはつながっていない", 18, B, True); f.t(b.cx, 334, "地震の横の力は、ふつう受け持たせない", 16, "slate"); F.append(f)


def f04():
    f = Fig("hrs04_nagare", 480, "小梁のある床の重さは、床 → 小梁 → 大梁 → 柱の順に流れます。", "小梁が受け持つのは、隣の梁との中間までの床です。この例では、左右 1.5 m ずつで幅 3 m になります。")
    a, b = f.panels(["重さが流れる順番（部材を離して描く）", "小梁が受け持つ床の幅（上から見た図）"], ["n", "t"], [1, 1.12], size=19.5); s = 24; O = ob(a.x0 + 74, 380, s, 0.45); z1, z2, z3, zc = 9.3, 6.95, 4.6, 2.3
    ln = lambda p, q, c, w: f.line(*O(*p), *O(*q), c, w, cap="round"); dn = lambda x, y, z0, zz, w=3.2: f.arrow(*O(x, y, z0), *O(x, y, zz), "orange", w, 10)
    for x in (0, 6): ln((x, 6, 0), (x, 6, zc), "#8fa3b8", 8)
    for x in (0, 6): dn(x, 6, z3 - 0.25, zc + 0.15)
    ln((0, 6, z3), (6, 6, z3), G, 7); ln((0, 0, z3), (0, 6, z3), G, 7); ln((6, 0, z3), (6, 6, z3), G, 7); dn(3, 6, z2 - 0.1, z3 + 0.2); ln((0, 0, z3), (6, 0, z3), G, 7); dn(3, 0, z2 - 0.15, z3 + 0.2)
    for x in (0, 6): dn(x, 0, z3 - 0.25, zc + 0.15); ln((x, 0, 0), (x, 0, zc), "#8fa3b8", 9)
    ln((3, 0, z2), (3, 6, z2), B, 7)
    for y in (0.4, 3, 5.6): dn(3, y, z1 - 0.3, z2 + 0.22)
    t = 0.3; f.poly([O(0, 0, z1), O(6, 0, z1), O(6, 6, z1), O(0, 6, z1)], CONC, "navy", 2); f.poly([O(0, 0, z1), O(6, 0, z1), O(6, 0, z1 - t), O(0, 0, z1 - t)], CONC2, "navy", 2); f.poly([O(6, 0, z1), O(6, 6, z1), O(6, 6, z1 - t), O(6, 0, z1 - t)], CONC2, "navy", 2)
    for y in (1.2, 4.8):
        for x in (0.9, 2.3, 3.7, 5.1): f.arrow(*O(x, y, z1 + 0.95), *O(x, y, z1 + 0.05), "orange", 2.2, 7)
    x = a.x0 + 300
    for z, s_, c in ((z1 - 0.1, "① 床", "slate"), (z2, "② 小梁", B), (z3, "③ 大梁", G), (zc / 2 - 0.35, "④ 柱", "slate")): f.t(x, O(0, 3, z)[1], s_, 19, c, True, "l")
    for z0, zz in ((z1, z2), (z2, z3), (z3, zc / 2 - 0.35)): f.arrow(x + 12, O(0, 3, z0)[1] + 16, x + 12, O(0, 3, zz)[1] - 16, "orange", 3.4, 10)
    s = 32; ox, oy = b.x0 + 72, 306; X = lambda m: ox + s * m; Y = lambda m: oy - s * m; f.rect(X(1.5), Y(6), 3 * s, 6 * s, LOADF)
    P = fuse(f, ox, oy, [0, 6], [0, 6], s, [(3, 0, 3, 6)], grid=False, col=0.7)
    for y in (1, 3, 5): f.arrow(X(1.6), Y(y), X(2.75), Y(y), "orange", 3, 9); f.arrow(X(4.4), Y(y), X(3.25), Y(y), "orange", 3, 9)
    f.dim(X(1.5), X(3), oy + 26, "1.5 m", ext=oy + 6); f.dim(X(3), X(4.5), oy + 26, "1.5 m", ext=oy + 6); f.dim(X(0), X(6), 88, "6 m", ext=Y(6) - 14); f.vdim(X(0) - 26, Y(6), Y(0), "6 m", side="l", ext=X(0) - 13)
    x = b.x1 - 106; f.t(x, 126, "床の重さ", 16.5, "slate"); f.t(x, 152, "5 kN/m^2", 20, "#b24d0c", True); f.t(x, 196, "受け持つ幅", 16.5, "slate"); f.eq(x, 222, "1.5+1.5=3\\,m", 18.5, "navy"); f.t(x, 266, "小梁の荷重", 16.5, "slate"); f.eq(x, 292, "5\\times 3=15\\,kN/m", 18.5, "orange"); F.append(f)


def f05():
    f = Fig("hrs05_keisan", 472, "小梁の端の力 45 kN が、大梁への集中荷重になります。", "小梁は両端ピンとして計算しています。梁の自重は省いています。")
    a, b = f.panels(["小梁の計算（スパン 6 m）", "大梁に載る力"], ["n", "t"]); bm = Beam(6, [(0, "pin"), (6, "roller")], [("w", 0, 6, 15, "15 kN/m")]).solve(); x0, x1 = a.x0 + 84, a.x1 - 62
    f.beam_load(bm, x0, x1, 130, react="num", w_h=26, react_L=30); f.beam(x0, x1, 130, 7, B); g = f.beam_diag(bm, x0, x1, 268, 72, "M", labels=[]); f.t(a.cx + 11, g["Y"](67.5) + 18, "67.5 kN・m", 19, "red", True)
    for y0, both, s_, P_ in ((92, False, "床が片側だけ", 45), (238, True, "床が両側にある", 90)):
        f.t(b.x0 + 14, y0 - 8, s_, 17.5, "navy", True, "l"); X0, X1, y = b.x0 + 26, b.x0 + 166, y0 + 66; m = (X0 + X1) / 2
        f.rect(X0, y - 44, X1 - X0, 44, LOADF); f.line(m, y - 44, m, y - 7, B, 4.6)
        if both: f.rect(X0, y, X1 - X0, 40, LOADF); f.line(m, y + 7, m, y + 40, B, 4.6)
        f.line(X0, y, X1, y, G, 7); [f.rect(x - 9, y - 9, 18, 18, "navy") for x in (X0, X1)]
        L0, L1 = b.x0 + 236, b.x1 - 26; M = (L0 + L1) / 2; [f.line(x, y - 26, x, y + 46, "#8fa3b8", 9) for x in (L0, L1)]; f.line(L0, y + 6, L1, y + 6, G, 8); f.load(M, y + 2, 46); f.t(M + 13, y - 32, f"{P_} kN", 20, "orange", True, "l"); f.arrow(b.x0 + 184, y, b.x0 + 214, y, "slate", 3, 10)
    f.t(b.x0 + 96, 366, "上から見た図", 15.5, "slate"); f.t((b.x0 + 236 + b.x1 - 26) / 2, 366, "横から見た図", 15.5, "slate"); F.append(f)


def plate(a, b, x, y, N=40):
    """四辺を単純に支えた板のたわみ（q＝D＝1、ナビエの級数）"""
    return 16 / math.pi**6 * sum(math.sin(m * math.pi * x / a) * math.sin(n * math.pi * y / b) / (m * n * ((m / a)**2 + (n / b)**2)**2) for m in range(1, N, 2) for n in range(1, N, 2))


def f06():
    f = Fig("hrs06_yuka", 462, "6 m 四方の床に小梁を1本入れると、床板のたわみは約6分の1になります。", "四辺を回転できる形で支えた、同じ厚さの板で計算した値です。小梁や大梁のたわみは含みません。")
    a, b = f.panels(["小梁なし：6 m × 6 m の床が1枚", "小梁あり：3 m × 6 m の床が2枚"], ["n", "t"]); s = 18; d0 = plate(6, 6, 3, 3); k = 44 / d0
    for p, small in ((a, False), (b, True)):
        P = lambda x, y: (p.cx - 3 * s + s * x, 206 - s * y); f.rect(*P(0, 6), 6 * s, 6 * s, CONC); cut = P(0, 3)[1]
        for y in (0, 6): f.line(*P(0, y), *P(6, y), G, 6)
        for x in (0, 6): f.line(*P(x, 0), *P(x, 6), G, 6)
        if small: f.line(*P(3, 0.2), *P(3, 5.8), B, 4.6)
        [f.rect(P(x, y)[0] - 7, P(x, y)[1] - 7, 14, 14, "navy") for x in (0, 6) for y in (0, 6)]
        f.line(P(0, 0)[0] - 22, cut, P(6, 0)[0] + 22, cut, "red", 1.8, "8 4 2 4"); f.t(P(6, 0)[0] + 28, cut, "ここで切る", 15.5, "red", a="l"); f.t(P(0, 0)[0] - 28, cut, "上から見た図", 15.5, "slate", a="r")
        S = 52; X = lambda x: p.cx - 3 * S + S * x; y0 = 262; f.line(X(0), y0, X(6), y0, "slate", 1.4, "5 4")
        pts = [(6 * i / 80, plate(6, 6, 6 * i / 80, 3)) for i in range(81)] if not small else [(3 * i / 40, plate(3, 6, 3 * i / 40, 3)) for i in range(41)] + [(3 + 3 * i / 40, plate(3, 6, 3 * i / 40, 3)) for i in range(41)]
        f.poly([(X(x), y0 + w * k) for x, w in pts] + [(X(x), y0 + w * k + 9) for x, w in reversed(pts)], CONC2, "navy", 1.8)
        [f.rect(X(x) - 9, y0 + 11, 18, 34, GF, G, 2) for x in (0, 6)]
        if small: f.rect(X(3) - 7, y0 + 11, 14, 26, BF, B, 2); f.t(X(1.5), y0 + 40, "約 1/6", 20, "teald", True); f.t(X(4.5), y0 + 40, "約 1/6", 20, "teald", True); f.t(X(3), y0 + 52, "小梁", 16, B, True)
        else: f.arrow(X(3), y0, X(3), y0 + 43, "orange", 3, 9); f.t(X(3), y0 + 70, "このたわみを 1 とする", 17, "#b24d0c", True)
        f.t(X(0) - 16, y0 + 30, "大梁", 16, G, True, "r"); f.t(p.cx, 362, "切り口（たわみは大きく描いています）", 15, "slate")
    F.append(f)


W7, S7 = 10, 0.78
def b7():
    return [("単純梁", "両端が回転できる", Beam(6, [(0, "pin"), (6, "roller")], [("w", 0, 6, W7)]).solve()), ("両端固定梁", "両端が回転できない", Beam(6, [(0, "fix"), (6, "fix")], [("w", 0, 6, W7)]).solve()),
            ("片持ち梁", "片側だけで支える", Beam(3, [(0, "fix")], [("w", 0, 3, W7)]).solve()), ("連続梁", "3か所以上で支える", Beam(12, [(0, "pin"), (6, "roller"), (12, "roller")], [("w", 0, 12, W7)]).solve())]


def f07():
    f = Fig("hrs07_sasaekata", 562, "支え方が変わると、曲げが大きくなる場所と、引っ張られる側が変わります。", "赤い図は曲げの大きさで、引っ張られる側に描いています。荷重・縮尺は共通で、スパンは片持ち梁だけ 3 m、ほかは 6 m です。")
    Bs = b7(); p1 = f.panels([Bs[0][0], Bs[1][0]], ["n", "n"], bottom=240, hh=42, size=20); p2 = f.panels([Bs[2][0], Bs[3][0]], ["n", "n"], y=248, bottom=f.bottom, hh=42, size=20); s = 29
    for p, (nm, note, b) in zip(p1 + p2, Bs):
        L = b.L * s; x0 = p.cx - L / 2; y = p.y0 + 54; f.t(p.cx, p.y0 + 6, note, 16, "slate"); f.beam_load(b, x0, x0 + L, y, w_h=20, sup_s=0.72); g = f.beam_diag(b, x0, x0 + L, y + 78, 1, "M", scale=S7, labels=[], name=False); yb = y + 78; T = lambda x, dy, s_: f.t(x, yb + dy, s_, 17, "red", True)
        if nm == "単純梁": T(p.cx, 45 * S7 + 14, "45")
        elif nm == "両端固定梁": T(p.cx, 15 * S7 + 14, "15"); T(x0 - 20, -14, "30"); T(x0 + L + 20, -14, "30")
        elif nm == "片持ち梁": T(x0 - 20, -20, "45")
        else: T(p.cx + 32, -25, "45"); T(x0 + 2.25 * s, 25.3 * S7 + 14, "25.3"); T(x0 + L - 2.25 * s, 25.3 * S7 + 14, "25.3")
    f.t(p1[0].x0 + 10, 228, "単位：kN・m", 15, "slate", a="l"); F.append(f)


def zig(f, x, y0, y1, c="slate"): m = (y0 + y1) / 2; f.curve([(x, y0 - 8), (x, m - 9), (x + 6, m - 4), (x - 6, m + 4), (x, m + 9), (x, y1 + 8)], c, 1.6)


def f08():
    f = Fig("hrs08_setsugou", 462, "フランジまでつなぐと、梁の端の曲げを相手へ伝えられます。", "鉄骨造でよくある形の例です。フランジは H 形の上下の板、ウェブはその間をつなぐ板です。")
    a, b = f.panels(["小梁の端：ウェブだけを留める（ピン接合）", "大梁の端：フランジも留める（剛接合）"], ["n", "n"], size=19.5); k = 0.36; top = 122
    gx = a.x0 + 76; H, W_ = 600 * k, 200 * k; f.hsec(gx, top + H / 2, H, W_, 4.5, 6.5, GF, G); sx = gx + W_ / 2 + 9; h = 400 * k; x1 = a.x1 - 34
    f.rect(sx, top, x1 - sx, h, BF, None); f.line(sx, top, x1, top, B, 2.2); f.line(sx, top + h, x1, top + h, B, 2.2); f.line(sx, top + 5.5, x1, top + 5.5, B, 1.6); f.line(sx, top + h - 5.5, x1, top + h - 5.5, B, 1.6); f.line(sx, top - 1, sx, top + h + 1, B, 2.2); zig(f, x1, top, top + h)
    f.poly([(gx + 2.5, top + 7), (gx + W_ / 2, top + 7), (gx + W_ / 2, top + 20), (sx + 36, top + 20), (sx + 36, top + 124), (gx + W_ / 2, top + 124), (gx + W_ / 2, top + H - 7), (gx + 2.5, top + H - 7)], "#c5d1dd", "navy", 1.6)
    for i in range(4): f.circle(sx + 20, top + 36 + 24 * i, 4.6, "navy", "white", 1.4)
    f.t(sx + 190, top + h / 2, "小梁", 20, B, True); f.t(gx, top + H + 18, "大梁の断面", 16.5, G, True); f.leader(sx + 96, 98, sx + 1, top + 3); f.t(sx + 102, 92, "フランジはつながない", 17, "slate", True, "l")
    f.leader(sx + 96, top + h + 36, sx + 20, top + 108); f.t(sx + 102, top + h + 40, "ウェブをボルトで留める", 17, "navy", True, "l"); f.t(sx + 102, top + h + 70, "端は少し回転できる", 16.5, "teald", True, "l")
    cx0 = b.x0 + 44; cw = 350 * k; cr = cx0 + cw; x1 = b.x1 - 26; f.rect(cx0, 80, cw, 284, "#e6edf4", None); f.line(cx0, 80, cx0, 364, "navy", 2.4); f.line(cr, 80, cr, 364, "navy", 2.4); gs = cr + 10; f.t(cx0 + cw / 2, top + H / 2, "柱", 20, "navy", True)
    f.rect(gs, top, x1 - gs, H, GF, None); [f.line(gs, top + d, x1, top + d, G, 2.2) for d in (0, 6.5, H - 6.5, H)]; f.line(gs, top, gs, top + H, G, 2.2); zig(f, x1, top, top + H)
    for d in (-1, H - 7.5): f.rect(cx0 - 9, top + d, cw + 18, 8.5, "#aebfd0", "navy", 1.8)
    f.rect(cr + 1, top + 38, 46, H - 76, "#c5d1dd", "navy", 1.6); [f.circle(cr + 32, top + 56 + 26 * i, 4.6, "navy", "white", 1.4) for i in range(5)]
    for y in (top, top + H - 7): f.poly([(gs - 4, y - 3), (gs + 7, y - 3), (gs + 1.5, y + 7)], "red")
    f.t(gs + 170, top + H / 2, "大梁", 20, G, True); f.leader(gs + 62, 98, gs + 3, top - 1); f.t(gs + 68, 92, "フランジを溶接でつなぐ", 17, "red", True, "l"); f.t(gs + 140, top + H + 20, "柱と一緒に回る（曲げを伝える）", 16.5, "teald", True); F.append(f)


def f09():
    f = Fig("hrs09_gyakubari", 462, "逆梁にすると、窓の上端を床板の下まで上げられます。", "階高 3.0 m、床板 0.2 m、梁せい 0.6 m で描いた例です。逆梁では、床の上に 0.4 m の立ち上がりができます。")
    a, b = f.panels(["順梁：床の下に梁が出る", "逆梁：床の上に梁が出る"], ["n", "n"]); s = 62; oy = 324
    for p, g in ((a, False), (b, True)):
        X = lambda x: p.x0 + 122 + s * x; Y = lambda z: oy - s * z; lo, hi = (0.4, 2.8) if g else (0.0, 2.4)
        f.rect(X(0.08), Y(hi), 0.12 * s, (hi - lo) * s, "#bfe0ee", "blue", 1.6)
        for z in (0, 3.0):
            zb = z - 0.2 if g else z - 0.6; f.poly([(X(0), Y(zb + 0.6)), (X(0.3), Y(zb + 0.6)), (X(0.3), Y(z)), (X(4.9), Y(z)), (X(4.9), Y(z - 0.2)), (X(0.3), Y(z - 0.2)), (X(0.3), Y(zb)), (X(0), Y(zb))], CONC2, "navy", 2.2, join="miter")
        person(f, X(3.95), Y(0), 1.7 * s); z0 = 2.8 if g else 2.4; f.vdim(X(0) - 20, Y(z0 + 0.6), Y(z0), "梁せい", side="l", ext=X(0) - 3)
        f.line(X(0.24), Y(hi), X(1.62), Y(hi), "teal", 1.4, "5 4"); f.arrow(X(1.5), Y(0), X(1.5), Y(hi), "teal", 2.4, 10, both=True); f.t(X(1.62), Y(hi / 2) , f"窓の上端 {hi:.1f} m", 17, "teald", True, "l", maxw=130); f.t(X(0) - 12, Y((lo + hi) / 2), "窓", 18, "blue", True, "r")
        if g: f.vdim(X(0.3) + 16, Y(0.4), Y(0), "0.4 m", ext=X(0.3) + 3); f.t(X(0) - 12, Y(0.1), "梁", 18, G, True, "r")
        else: f.t(X(0) - 12, Y(-0.3), "梁", 18, G, True, "r")
        f.t(X(3.3), Y(3.0) - 14, "床板", 16, "slate")
    [(f.t(p.x0 + 36, 240, "外", 18, "slate", True), f.t(p.x1 - 44, 168, "室内", 18, "slate", True)) for p in (a, b)]; F.append(f)


def f10():
    f = Fig("hrs10_namae", 424, "何を受けるか、何をつなぐかで、梁の呼び名が変わります。", "色の濃い部分が、それぞれの梁です。耐風梁は切り口を描いています。")
    a, b, c, d = f.panels(["受け梁", "つなぎ梁", "耐風梁", "基礎梁"], ["n"] * 4); CO = "#a9b9c8"
    x0, x1, y = a.x0 + 24, a.x1 - 24, 208; f.line(x0, 292, x0, y, CO, 10); f.line(x1, 292, x1, y, CO, 10); f.line(a.cx, y, a.cx, 128, CO, 10); f.line(a.cx - 62, 128, a.cx + 62, 128, CO, 7); f.load(a.cx, 124, 34); f.rect(x0 - 5, y - 8, x1 - x0 + 10, 16, "navy"); [f.hatch(x, 293, 40) for x in (x0, x1)]
    f.t(a.cx, 320, "上の柱を途中で受ける", 16, "navy", True, maxw=a.w - 4)
    O = ob(b.x0 + 26, 292, 19, 0.62, 40); ys = (0, 4.5, 9); Hh = 3.0; ln = lambda p, q, cc, w: f.line(*O(*p), *O(*q), cc, w, cap="round")
    for i in (2, 1, 0):
        y = ys[i]; [ln((x, y, 0), (x, y, Hh), CO, 6) for x in (0, 4.6)]; ln((0, y, Hh), (4.6, y, Hh), CO, 6)
        if i: [ln((x, ys[i - 1], Hh), (x, y, Hh), "navy", 6.5) for x in (0, 4.6)]
    f.t(b.cx, 320, "骨組どうしをつなぐ", 16, "navy", True)
    x = c.x0 + 92; ground(f, c.x0 + 12, c.x1 - 12, 293); f.rect(x + 12, 100, 34, 192, "#e6edf4", CO, 1.8); f.rect(x, 92, 12, 200, "#f7f3ea", "slate", 1.8); f.rect(x + 12, 92, 70, 16, CO)
    for yy in (120, 152, 184, 216, 248): f.arrow(x - 52, yy, x - 5, yy, "orange", 3.2, 10)
    f.t(x - 58, 184, "風", 18, "#b24d0c", True, "r"); yy = 196; f.rect(x + 13, yy - 17, 7, 34, "navy"); f.rect(x + 20, yy - 3, 34, 6, "navy"); f.rect(x + 54, yy - 17, 7, 34, "navy"); f.t(c.x0 + 34, 80, "外壁", 15.5, "slate"); f.line(c.x0 + 54, 84, x + 4, 98, "slate", 1.3); f.t(c.cx, 320, "外壁の風を受ける", 16, "navy", True)
    gy = 176; ground(f, d.x0 + 6, d.x1 - 6, gy)
    for x in (d.x0 + 48, d.x1 - 48): f.rect(x - 9, 92, 18, 150, "#dfe6ee", CO, 1.8); f.rect(x - 32, 242, 64, 18, CONC2, "slate", 1.8)
    f.rect(d.x0 + 57, 198, d.w - 114, 34, "navy"); f.t(d.cx, gy - 14, "地面", 15.5, "slate"); f.t(d.cx, 320, "基礎どうしをつなぐ", 16, "navy", True); F.append(f)


def f11():
    f = Fig("hrs11_fugou", 492, "符号は「階・役割・番号」を組み合わせて書くことが多いです。", "よく使われる例です。書き方は設計事務所で違うので、図面の凡例（記号の説明）で確かめましょう。")
    a, b = f.panels(["2階の伏図に書かれた符号の例", "符号の読み方"], ["n", "t"], [1.3, 1]); s = 27; ox, oy = a.x0 + 100, 288; P = lambda x, y: (ox + s * x, oy - s * y)
    for x in (0, 6, 12): f.line(*P(x, 0), *P(x, -1.6), G, 6)
    for x in (3, 9): f.line(*P(x, -0.25), *P(x, -1.6), B, 4.6)
    f.line(*P(0, -1.6), *P(12, -1.6), B, 4.6); fuse(f, ox, oy, [0, 6, 12], [0, 6], s, [(3, 0, 3, 6), (9, 0, 9, 6)], ["X1", "X2", "X3"], ["Y1", "Y2"], ext=66, r=16)
    for x in (3, 9): f.t(P(x, 0)[0], P(0, 6)[1] - 16, "G1", 17.5, G, True); f.t(P(x, 0)[0] + 8, P(0, 3)[1], "B1", 17.5, B, True, "l"); f.t(P(x, 0)[0] + 7, P(0, -0.8)[1], "CB1", 16, B, True, "l")
    for x in (1.5, 7.5): f.t(P(x, 0)[0], P(0, 0)[1] - 16, "G1", 17.5, G, True)
    for x, sd in ((0, 1), (6, 1), (12, -1)): f.t(P(x, 0)[0] + sd * 9, P(0, 4.2)[1], "G2", 17.5, G, True, "l" if sd > 0 else "r"); f.t(P(x, 0)[0] + sd * 8, P(0, -0.8)[1], "CG1", 16, G, True, "l" if sd > 0 else "r")
    f.t(P(4.5, 0)[0], P(0, -1.6)[1] + 18, "B2", 16, B, True); f.t(P(9, 0)[0], P(0, -1.6)[1] + 20, "バルコニー", 15.5, "slate")
    def word(y, cells, note):
        n = len(cells); w = 54; x0 = b.cx - n * w / 2; f.t(b.cx, y - 42, note, 16.5, "slate")
        for i, (ch, s_, c) in enumerate(cells):
            x = x0 + w * i; f.rect(x + 3, y - 24, w - 6, 48, "#f4f9f8", c, 2.2, rx=5); f.t(x + w / 2, y, ch, 27, c, True); ly = y + 48 + (26 if i % 2 else 0); f.line(x + w / 2, y + 25, x + w / 2, ly - 11, c, 1.5); f.t(x + w / 2, ly, s_, 16.5, c, True)
    word(132, [("2", "2階", "slate"), ("C", "片持ち", "orange"), ("G", "大梁", "navy"), ("1", "番号", "teal")], "2階の片持ちの大梁"); word(300, [("F", "基礎", "purple"), ("G", "大梁", "navy"), ("1", "番号", "teal")], "基礎梁（地中梁）"); F.append(f)


def f12():
    f = Fig("hrs12_machigai", 520, "名前は役割で決め、小梁の力は、架かった位置の集中荷重で載せます。", "右の曲げは、両端ピンのスパン 6 m の梁で比べた値です。分布荷重に直すと、半分に見積もってしまいます。")
    a, b = f.panels(["大きさで、大梁・小梁を決めてしまう", "小梁の力を、分布荷重で載せてしまう"], ["r", "r"], size=20)
    for p in (a, b): f.rect(p.x0 + 6, 72, p.w - 12, 158, "#fdf4f1", None); f.rect(p.x0 + 6, 242, p.w - 12, 184, "#eef8f5", None); f.cross(p.x0 + 34, 96, 9); f.check(p.x0 + 34, 266, 11)
    f.t(a.x0 + 58, 96, "断面が小さいから小梁", 18, "red", True, "l"); f.hsec(a.x0 + 150, 168, 84, 36, 4, 6, GF, G); f.hsec(a.x0 + 300, 180, 60, 28, 4, 5, BF, B); f.t(a.x0 + 182, 168, "大梁？", 17, G, True, "l"); f.t(a.x0 + 328, 180, "小梁？", 17, B, True, "l")
    f.t(a.x0 + 58, 266, "つながる相手で決める", 18, "teald", True, "l"); s = 21; P = fuse(f, a.x0 + 68, 412, [0, 7], [0, 5.4], s, [(3.5, 0, 3.5, 5.4)], grid=False, col=0.85, bw=7)
    f.t(P(3.5, 0)[0] + 12, P(0, 2.7)[1], "小梁", 17, B, True, "l"); f.t(P(0, 0)[0] + 12, P(0, 2.7)[1], "大梁", 17, G, True, "l"); x = P(7, 0)[0] + 24; f.t(x, 330, "柱につながる → 大梁", 16.5, G, True, "l"); f.t(x, 358, "大梁に架かる → 小梁", 16.5, B, True, "l"); f.t(x, 390, "断面は同じでもよい", 15.5, "slate", a="l")
    x0, x1 = b.x0 + 108, b.x0 + 300; sc = 0.62; w1 = Beam(6, [(0, "pin"), (6, "roller")], [("w", 0, 6, 7.5)]).solve(); w2 = Beam(6, [(0, "pin"), (6, "roller")], [("P", 3, 45)]).solve()
    f.t(b.x0 + 58, 96, "45 kN を 7.5 kN/m に直す", 18, "red", True, "l"); f.beam_load(w1, x0, x1, 144, w_h=18, sup_s=0.7); g = f.beam_diag(w1, x0, x1, 186, 1, "M", scale=sc, labels=[], name=False); f.eq(x1 + 76, 158, "\\frac{7.5\\times 6^2}{8}", 21, "red"); f.t(x1 + 76, 200, "＝ 33.75 kN・m", 17, "red", True)
    f.t(b.x0 + 58, 266, "中央に 45 kN を1本載せる", 18, "teald", True, "l"); f.beam_load(w2, x0, x1, 330, P_len=30, sup_s=0.7); f.beam_diag(w2, x0, x1, 372, 1, "M", scale=sc, labels=[], name=False); f.eq(x1 + 76, 346, "\\frac{45\\times 6}{4}", 21, "teal"); f.t(x1 + 76, 388, "＝ 67.5 kN・m", 17, "teald", True)
    f.t(x0 - 10, 200, "曲げ", 15.5, "red", a="r"); f.t(x0 - 10, 388, "曲げ", 15.5, "red", a="r"); F.append(f)


def f13():
    f = Fig("hrs13_mondai", 366); a, b = f.panels(["練習問題：床を上から見た図", "色を付けた床を受ける小梁"], ["o", "o"], bottom=366); s = 25; ox, oy = a.x0 + 134, 310; P = lambda x, y: (ox + s * x, oy - s * y)
    f.rect(*P(1.25, 8), 2.5 * s, 8 * s, LOADF); fuse(f, ox, oy, [0, 7.5], [0, 8], s, [(2.5, 0, 2.5, 8), (5, 0, 5, 8)], grid=False, col=0.8)
    for i in range(3): f.arrow(P(2.5 * i, 0)[0], 96, P(2.5 * i + 2.5, 0)[0], 96, "slate", 1.6, 8, both=True); f.t(P(2.5 * i + 1.25, 0)[0], 80, "2.5 m", 15.5, "slate")
    f.vdim(P(0, 0)[0] - 26, P(0, 8)[1], P(0, 0)[1], "8 m", side="l", ext=P(0, 0)[0] - 13); f.t(P(2.5, 0)[0], oy + 26, "この小梁", 17, B, True); f.line(P(2.5, 0)[0], oy + 14, P(2.5, 0)[0], oy + 6, B, 1.6); f.t(P(7.5, 0)[0] + 16, P(0, 4)[1], "床の重さ", 16, "slate", a="l"); f.t(P(7.5, 0)[0] + 16, P(0, 4)[1] + 24, "6 kN/m^2", 18, "#b24d0c", True, "l", maxw=90)
    bm = Beam(8, [(0, "pin"), (8, "roller")], [("w", 0, 8, 15, "w ＝ ？")]).solve(); x0, x1 = b.x0 + 70, b.x1 - 70; f.beam_load(bm, x0, x1, 156, react={0: "R ＝ ？", 8: "R ＝ ？"}, w_h=30, dims=[(0, 8, "8 m")]); f.beam(x0, x1, 156, 7, B); f.t(b.cx, 194, "中央の曲げ M ＝ ？", 19, "red", True)
    f.t(b.cx, 336, "両端はピンとします", 16, "slate"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
