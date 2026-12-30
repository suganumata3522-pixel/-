# -*- coding: utf-8 -*-
"""柱の種類 — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *
from mech import Frame, Beam, val
F = []; SU, GA, NA = "orange", "blue", "navy"                      # 隅柱・側柱・中柱
SUF, GAF, NAF = "#fbe3d2", "#d9e8f5", "#d3dce6"                    # 受け持つ床の塗り
WD, WL, WC = "#cf9a4a", "#f0e0c2", "#8a6a35"                       # 木：強調・ふつう・輪郭


class Fig(Fig):
    """数式の = と × の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("×", "\\,×\\,").replace("=", "\\,=\\,"), *a, **k)


def ob(ox, oy, s, k=0.5, a=38):
    """斜めから見た図の座標。x=右、y=奥、z=上（m）"""
    ca, sa = k * math.cos(math.radians(a)), k * math.sin(math.radians(a)); return lambda x, y, z: (ox + s * (x + ca * y), oy - s * (z + sa * y))


def multi(nx, ny, sx, hy, w=0, lat=(), EIb=2.0):
    """nx スパン・ny 層のラーメン。節点 n{i}{j}、柱 c{i}{j}（j 階）、梁 b{i}{j}（上の床 j）。lat=各階の横の力"""
    fr = Frame()
    for i in range(nx + 1):
        for j in range(ny + 1): fr.node(f"n{i}{j}", i * sx, j * hy)
    for i in range(nx + 1):
        for j in range(ny): fr.member(f"c{i}{j}", f"n{i}{j}", f"n{i}{j + 1}")
        fr.support(f"n{i}0", "fix")
    for i in range(nx):
        for j in range(1, ny + 1):
            fr.member(f"b{i}{j}", f"n{i}{j}", f"n{i + 1}{j}", EI=EIb)
            if w: fr.udl(f"b{i}{j}", w)
    for j, p in enumerate(lat, 1): fr.nodal(f"n0{j}", fx=p)
    return fr


kind = lambda i, j, n=2: SU if i in (0, n) and j in (0, n) else (GA if i in (0, n) or j in (0, n) else NA)


def f01():
    f = Fig("hsr01_yakuwari", 440, "柱は床や屋根の重さを下へ伝え、ラーメン構造では地震の横の力にも抵抗します。", "左は圧縮力の大きさを線の太さで、右は変形を大きくして描いています。どちらも計算結果です。")
    a, b = f.panels(["床の重さを、基礎へ伝える", "地震の横の力に、曲がりながら抵抗する"], ["n", "n"]); s = 27; h = 3.5
    fr = multi(2, 2, 6, h, w=20); r = fr.solve(); v = f.frame(fr, a.x0 + 68, 312, s); mx = max(abs(val(r, f"c{i}{j}", "N", 1)) for i in range(3) for j in range(2))
    for j in (1, 2): f.udl(v.P(0, 0)[0], v.P(12, 0)[0], v.P(0, j * h)[1] - 5, 17, w=2)
    for i in range(3):
        for j in range(2): p, q = v.P(6 * i, j * h), v.P(6 * i, (j + 1) * h); f.line(*p, *q, "purple", 3 + 15 * abs(val(r, f"c{i}{j}", "N", 1)) / mx)
    for i in range(2):
        for j in (1, 2): f.mem(v.P(6 * i, j * h), v.P(6 * (i + 1), j * h), 6)
    for i in range(3): X, Y = v.P(6 * i, 0); f.rect(X - 22, Y, 44, 12, CONC2, "navy", 1.8); f.arrow(X, Y + 15, X, Y + 42, "purple", 3.6, 11)
    f.t(v.P(3, 0)[0], v.P(0, 1.6)[1], "太いほど", 16, "purple"); f.t(v.P(3, 0)[0], v.P(0, 1.6)[1] + 22, "圧縮が大きい", 16, "purple", True); f.t(v.P(6, 0)[0], v.P(0, 7)[1] - 42, "屋根や床の重さ", 17, "#b24d0c", True); f.t(v.P(12, 0)[0] + 18, v.P(0, 5.2)[1], "柱", 18, "purple", True, "l"); f.t(v.P(3, 0)[0], v.P(0, 0)[1] + 26, "基礎", 16, "slate")
    fr = multi(2, 2, 6, h, lat=(10, 14)); r = fr.solve(); v = f.frame(fr, b.x0 + 92, 312, 25); v.members(5, "#a9b9c8"); m = max(max(abs(t) for t in r.info[k]["v"]) for k in ("c01", "c11")); v.supports(s=0.85); v.defl(r, 38 / max(m, 1e-9), w=3.4)
    for j, L in ((1, 34), (2, 46)): f.hload(*v.P(0, j * h), L)
    f.t(v.P(0, 0)[0] - 10, v.P(0, 7)[1] - 26, "地震の力", 17, "#b24d0c", True, "r")
    f.t(b.cx, 340, "柱に、曲げとせん断が生じる", 17.5, "red", True); F.append(f)


def f02():
    f = Fig("hsr02_ichi", 454, "角にあるのが隅柱、外周の途中にあるのが側柱、内側にあるのが中柱です。", "右の図は、床や屋根を省いて、1階分の骨組だけを描いています。色は左の図とそろえています。")
    a, b = f.panels(["上から見た図（平面図）", "斜めから見た骨組"], ["n", "n"]); s = 17; xs = [0, 6, 12]
    P = plan(f, a.x0 + 92, 292, xs, xs, s, ["X1", "X2", "X3"], ["Y1", "Y2", "Y3"], col=0)
    for i in range(3):
        for j in range(3): x, y = P(xs[i], xs[j]); f.rect(x - 10, y - 10, 20, 20, kind(i, j), "white", 1.5)
    x = P(12, 0)[0] + 34
    for y, c, nm, n in ((112, SU, "隅柱", "角の4本"), (186, GA, "側柱", "外周の途中の4本"), (260, NA, "中柱", "内側の1本")): f.rect(x, y - 9, 18, 18, c); f.t(x + 26, y, nm, 19, c, True, "l"); f.t(x, y + 27, n, 15.5, "slate", a="l")
    O = ob(b.x0 + 44, 330, 22, 0.5, 38); H = 5.2; ln = lambda p, q, c, w: f.line(*O(*p), *O(*q), c, w, cap="round")
    for j in (2, 1, 0):
        for i in range(3): ln((xs[i], xs[j], 0), (xs[i], xs[j], H), kind(i, j), 11)
        ln((0, xs[j], H), (12, xs[j], H), "#9fb3c6", 6)
        if j: [ln((x_, xs[j - 1], H), (x_, xs[j], H), "#9fb3c6", 6) for x_ in xs]
    q = O(0, 0, 1.6); f.t(q[0] - 12, q[1], "隅柱", 17, SU, True, "r", maxw=44); q = O(6, 0, 0.9); f.t(q[0] + 13, q[1], "側柱", 17, GA, True, "l"); q = O(6, 6, H); f.leader(q[0] + 14, 100, q[0], q[1] + 24); f.t(q[0] + 16, 86, "中柱", 17, NA, True); F.append(f)


def f03():
    f = Fig("hsr03_futan", 468, "この並びなら、側柱は中柱の半分、隅柱は4分の1の床を支えます。", "隣の柱との中間までを受け持つと考え、床 1 m^2 あたり 8 kN と仮定した、1階分の見積もりです。")
    a, b = f.panels(["1本の柱が受け持つ床（負担面積）", "1階分の重さで比べる"], ["n", "t"]); s = 19; xs = [0, 6, 12]; ox, oy = a.x0 + 96, 348; P = lambda x, y: (ox + s * x, oy - s * y)
    f.rect(*P(0, 12), 12 * s, 12 * s, "#fafbfd"); f.rect(*P(3, 9), 6 * s, 6 * s, "#c9d5e2"); f.rect(*P(9, 9), 3 * s, 6 * s, "#c3dcf0"); f.rect(*P(0, 3), 3 * s, 3 * s, "#f8d2b6")
    for x in xs: f.line(*P(x, 0), *P(x, 12), "#9fb3c6", 5); f.line(*P(0, x), *P(12, x), "#9fb3c6", 5)
    for m in (3, 9): f.line(*P(m, 0), *P(m, 12), "slate", 1.3, "5 4"); f.line(*P(0, m), *P(12, m), "slate", 1.3, "5 4")
    for i in range(3):
        for j in range(3): x, y = P(xs[i], xs[j]); f.rect(x - 9, y - 9, 18, 18, kind(i, j), "white", 1.5)
    for x, y, t, c in ((4.42, 7.5, "36 m^2", NA), (10.5, 7.4, "18 m^2", GA), (1.5, 1.55, "9 m^2", "#b24d0c")): f.t(*P(x, y), t, 16.5, c, True)
    f.dim(P(0, 0)[0], P(6, 0)[0], 92, "6 m", ext=P(0, 12)[1] - 12); f.dim(P(6, 0)[0], P(12, 0)[0], 92, "6 m", ext=P(0, 12)[1] - 12); f.vdim(P(0, 0)[0] - 26, P(0, 12)[1], P(0, 6)[1], "6 m", side="l", ext=P(0, 0)[0] - 12); f.vdim(P(0, 0)[0] - 26, P(0, 6)[1], P(0, 0)[1], "6 m", side="l", ext=P(0, 0)[0] - 12)
    f.vdim(P(12, 0)[0] + 24, P(0, 9)[1], P(0, 6)[1], "3 m", ext=P(12, 0)[0] + 3); f.vdim(P(12, 0)[0] + 24, P(0, 6)[1], P(0, 3)[1], "3 m", ext=P(12, 0)[0] + 3)
    k = 300 / 288; x0 = b.x0 + 78
    for y, nm, A, c, fl in ((112, "中柱", 36, NA, "#c9d5e2"), (204, "側柱", 18, GA, "#c3dcf0"), (296, "隅柱", 9, SU, "#f8d2b6")):
        N = A * 8; f.t(x0 - 14, y + 26, nm, 19, c, True, "r"); f.t(x0 + 8, y - 10, f"{A} m^2 × 8 kN/m^2 ＝", 16.5, "slate", a="l"); f.rect(x0, y + 8, N * k, 34, fl, c, 2.2); f.t(x0 + N * k / 2 if N > 100 else x0 + N * k + 10, y + 25, f"{N} kN", 19, c, True, "m" if N > 100 else "l")
    [f.line(x0, y + 2, x0, y + 48, "navy", 2.4) for y in (112, 204, 296)]; F.append(f)


def f04():
    f = Fig("hsr04_jishin", 474, "隅柱は、左右・前後のどちらに揺れても「端の柱」になります。", "左は、横の力だけを受けた骨組の計算例です。実際には、建物の重さによる圧縮も加わります。")
    a, b = f.panels(["横の力で、端の柱に大きな力が加わる", "揺れの向きと、端になる柱（上から見た図）"], ["n", "t"], size=20); s = 20; h = 3.5; fr = multi(2, 3, 6, h, lat=(10, 20, 30)); r = fr.solve(); v = f.frame(fr, a.x0 + 122, 312, s)
    mx = max(abs(val(r, f"c{i}0", "N", 1)) for i in range(3))
    for i in range(2):
        for j in (1, 2, 3): f.mem(v.P(6 * i, j * h), v.P(6 * (i + 1), j * h), 5, "#8fa3b8")
    for i in range(3):
        for j in range(3): N = val(r, f"c{i}{j}", "N", 1); z = abs(N) < 0.02 * mx; f.line(*v.P(6 * i, j * h), *v.P(6 * i, (j + 1) * h), ZERO if z else (TENS if N > 0 else COMP), 4 if z else 4 + 11 * abs(N) / mx)
    f.hatch((v.P(0, 0)[0] + v.P(12, 0)[0]) / 2, v.P(0, 0)[1] + 1, 300)
    for j, L in ((1, 20), (2, 34), (3, 48)): f.hload(*v.P(0, j * h), L)
    f.t(v.P(0, 0)[0] - 10, v.P(0, 3 * h)[1] - 24, "地震の力", 17, "#b24d0c", True, "r"); X0, X2 = v.P(0, 0)[0], v.P(12, 0)[0]
    f.arrow(X0 - 24, 288, X0 - 24, 246, "teal", 4.4, 12); f.t(X0 - 34, 268, "引き抜き", 17, "teald", True, "r"); f.arrow(X2 + 24, 246, X2 + 24, 288, "purple", 4.4, 12); f.t(X2 + 34, 268, "圧縮", 17, "purple", True, "l")
    legend(f, a.x0 + 88, 350, [(TENS, "引っ張られる", 7), (COMP, "押される", 9), (ZERO, "ほぼ 0", 4)])
    for k, (cx, t, hor) in enumerate(((b.x0 + 116, "左右に揺れる", True), (b.x1 - 116, "前後に揺れる", False))):
        S = 12; P = lambda x, y: (cx - 6 * S + S * x, 268 - S * y); f.t(cx, 82, t, 18, "navy", True); f.rect(*P(0, 12), 12 * S, 12 * S, "#f6f9fb", "#9fb3c6", 4)
        f.line(*P(6, 0), *P(6, 12), "#9fb3c6", 4); f.line(*P(0, 6), *P(12, 6), "#9fb3c6", 4)
        for i in range(3):
            for j in range(3):
                e = i in (0, 2) if hor else j in (0, 2); c = i in (0, 2) and j in (0, 2); q = P(6 * i, 6 * j); d = 20 if c else 15; f.rect(q[0] - d / 2, q[1] - d / 2, d, d, SU if c else ("#f4bd97" if e else "#c3ced9"), "white", 1.4)
        if hor: f.arrow(cx - 50, 105, cx + 50, 105, "orange", 4, 12, both=True)
        else: f.arrow(cx + 6 * S + 22, 148, cx + 6 * S + 22, 244, "orange", 4, 12, both=True)
    for y, d, c, t in ((308, 20, SU, "隅柱：どちらの向きでも端になる"), (340, 15, "#f4bd97", "側柱：片方の向きだけ端になる")): f.rect(b.x0 + 92 - d / 2, y - d / 2, d, d, c); f.t(b.x0 + 112, y, t, 17, "#b24d0c" if c == SU else "slate", c == SU, "l")
    F.append(f)


def f05():
    f = Fig("hsr05_tooshi", 462, "通し柱は1階から2階の上まで1本、管柱は階ごとに分かれた柱です。", "木造2階建ての骨組の例です。見やすいように、部材を実際より太く描いています。")
    a, b = f.panels(["骨組を横から見る", "2階の床の高さを拡大"], ["n", "t"], [1.35, 1]); s = 38; ox, oy = a.x0 + 148, 344; X = lambda x: ox + s * x; Y = lambda z: oy - s * z; L = 5.46; w = 0.3
    ground(f, X(-1.0), X(L + 1.0), Y(0)); R = lambda x0, z0, x1, z1, fl, c=WC, sw=1.8: f.rect(X(x0), Y(z1), s * (x1 - x0), s * (z1 - z0), fl, c, sw)
    R(-0.3, -0.36, L + 0.3, 0.42, CONC2, "navy"); R(-0.25, 0.42, L + 0.25, 0.66, WL); zb, zt = 3.3, 3.66
    for x in (1.82, 3.64): R(x - w / 2, 0.66, x + w / 2, zb, WL); R(x - w / 2, zt, x + w / 2, 6.35, WL)
    R(w / 2, zb, L - w / 2, zt, WL)
    for x in (0, L): R(x - w / 2, 0.66, x + w / 2, 6.35, WD)
    R(-0.35, 6.35, L + 0.35, 6.68, WL)
    f.leader(X(-0.75), Y(4.9), X(-0.02), Y(4.9)); f.t(X(-0.85), Y(4.9), "通し柱", 19, "#8a5a12", True, "r"); f.leader(X(1.18), Y(5.4), X(1.8), Y(5.1)); f.t(X(1.12), Y(5.62), "管柱", 17, "slate", True); f.leader(X(1.18), Y(2.0), X(1.8), Y(1.75)); f.t(X(1.12), Y(2.25), "管柱", 17, "slate", True)
    for z, t in ((6.5, "軒桁（のきげた）"), (3.48, "胴差し（どうさし）"), (0.54, "土台")): f.leader(X(L + 0.62), Y(z), X(L - 0.55 if t[0] == "胴" else L + 0.1), Y(z)); f.t(X(L + 0.7), Y(z), t, 15.5, "slate", a="l")
    f.t(X(2.73), Y(4.75), "2階", 17, "navy", True); f.t(X(2.73), Y(1.75), "1階", 17, "navy", True)
    y0, y1, ym = 92, 322, 208; x = b.x0 + 80; f.rect(x + 15, ym - 20, 78, 40, WL, WC, 1.8); f.rect(x - 15, y0, 30, y1 - y0, WD, WC, 2); f.t(x + 54, ym, "胴差し", 15.5, "slate"); f.t(x + 22, 128, "通し柱", 19, "#8a5a12", True, "l"); f.t(x + 22, 290, "1本で続く", 16.5, "#8a5a12", a="l")
    x = b.x0 + 278; f.rect(x - 15, y0, 30, ym - 20 - y0, WL, WC, 2); f.rect(x - 15, ym + 20, 30, y1 - ym - 20, WL, WC, 2); f.rect(x - 76, ym - 20, 152, 40, WL, WC, 1.8); f.t(x - 46, ym, "胴差し", 15.5, "slate"); f.t(x + 22, 128, "2階の管柱", 17, "slate", True, "l"); f.t(x + 22, 290, "1階の管柱", 17, "slate", True, "l"); f.t(x, 346, "胴差しの所で分かれる", 16.5, "slate"); F.append(f)


def f06():
    f = Fig("hsr06_mabashira", 456, "間柱は、木造では壁の板を留める下地、鉄骨造では外壁を支える柱です。", "床や屋根の重さは主柱が受け、間柱にはふつう負担させません。壁の板は、右半分だけ張った様子です。")
    a, b, c = f.panels(["木造の壁（正面）", "鉄骨造の外壁（正面）", "外壁を横から見る"], ["n", "n", "n"], [1.1, 1.1, 0.9]); y0, y1 = 112, 318
    x0, x1 = a.x0 + 44, a.x1 - 44; f.rect(x0 - 12, y0 - 18, x1 - x0 + 24, 18, WL, WC, 1.8); f.rect(x0 - 12, y1, x1 - x0 + 24, 14, WL, WC, 1.8); n = 4; st = (x1 - x0) / n; ct = [x0 + st * i for i in range(n + 1)]
    for i in (1, 2, 3): f.rect(ct[i] - 4, y0, 8, y1 - y0, WL, WC, 1.5)
    for i in (0, 4): f.rect(ct[i] - 11, y0, 22, y1 - y0, WD, WC, 2)
    f.rect(ct[2], y0 + 3, ct[4] - ct[2], y1 - y0 - 6, "#dfe8ee", "slate", 1.6, op=0.82)
    for x in (ct[2] + 3, ct[3], ct[4] - 4): [f.circle(x, y0 + 14 + 25.5 * i, 1.9, "navy", None) for i in range(8)]
    f.t(ct[0] + 2, y1 + 32, "主柱", 18, "#8a5a12", True); f.leader(ct[1], y1 + 20, ct[1], y1 - 20); f.t(ct[1] + 4, y1 + 32, "間柱", 18, "navy", True); f.t((ct[2] + ct[4]) / 2 + 4, y1 + 32, "板を釘で留める", 16, "slate"); f.t(a.cx, 80, "壁の下地", 16.5, "slate")
    x0, x1 = b.x0 + 40, b.x1 - 40; f.rect(x0 - 14, y0 - 18, x1 - x0 + 28, 18, "#aebfd0", "navy", 1.8); f.rect(x0 - 14, y1, x1 - x0 + 28, 14, "#aebfd0", "navy", 1.8); cs = [x0 + (x1 - x0) * i / 3 for i in range(4)]
    for i in (1, 2): f.rect(cs[i] - 5, y0, 10, y1 - y0, "#c3dcf0", "blue", 1.8)
    for i in (0, 3): f.rect(cs[i] - 13, y0, 26, y1 - y0, "#aebfd0", "navy", 2)
    X = (cs[1] + cs[2]) / 2; f.rect(X, y0 + 3, cs[3] - X, y1 - y0 - 6, "#f3f1ea", "slate", 1.6, op=0.86); [f.line(X, y0 + 3 + (y1 - y0 - 6) * i / 4, cs[3], y0 + 3 + (y1 - y0 - 6) * i / 4, "slate", 1.2) for i in (1, 2, 3)]
    f.t(cs[0] + 2, y1 + 32, "主柱", 18, "navy", True); f.leader(cs[1], y1 + 20, cs[1], y1 - 20); f.t(cs[1] + 2, y1 + 32, "間柱", 18, "blue", True); f.t((X + cs[3]) / 2 + 4, y1 + 32, "外壁", 16.5, "slate"); f.t(b.cx, 80, "外壁を留める", 16.5, "slate")
    x = c.x0 + 118; bm = Beam(4, [(0, "pin"), (4, "roller")], [("w", 0, 4, 1)]).solve(); mv = max(abs(t) for t in bm.v); Yv = lambda z: y1 - (y1 - y0) * z / 4
    f.rect(x - 24, y0 - 4, 10, y1 - y0 + 8, "#f3f1ea", "slate", 1.6)
    for i in range(6): yy = y0 + 18 + 34 * i; f.arrow(x - 78, yy, x - 28, yy, "orange", 3, 9)
    f.rect(x - 6, y0, 12, y1 - y0, "#c3dcf0", "blue", 1.8); f.curve([(x + abs(t) / mv * 26, Yv(z)) for z, t in zip(bm.x, bm.v)], "orange", 3.2, "8 6")
    for y in (y0 - 9, y1 + 9): f.hsec(x + 4, y, 18, 30, 3.5, 4, "#aebfd0", "navy", 1.6)
    f.t(x - 88, y0 + 103, "風", 19, "#b24d0c", True, "r"); f.t(x + 40, y0 + 88, "間柱が", 16.5, "blue", True, "l"); f.t(x + 40, y0 + 111, "曲がって", 16.5, "blue", True, "l"); f.t(x + 40, y0 + 134, "支える", 16.5, "blue", True, "l"); f.t(x + 28, y0 - 9, "梁", 16, "navy", True, "l"); f.t(x + 28, y1 + 9, "梁", 16, "navy", True, "l"); f.t(x - 20, y1 + 34, "外壁", 16, "slate"); f.line(x - 20, y1 + 22, x - 19, y1 + 5, "slate", 1.3); F.append(f)


def portal():
    fr = Frame(); fr.node("A", 0, 0).node("B", 0, 4).node("C", 6, 4).node("D", 6, 0); fr.member("AB", "A", "B", EI=1).member("BC", "B", "C", EI=2).member("DC", "D", "C", EI=1).support("A", "fix").support("D", "fix").nodal("B", fx=90); return fr


def f07():
    f = Fig("hsr07_chuutou", 430, "横の力を受けるラーメンの柱は、柱頭と柱脚の近くで曲げが大きくなります。", "柱脚を固定した1階建ての計算例です。赤い図は曲げの大きさで、引っ張られる側に描いています。")
    a, b = f.panels(["柱の部分の名前", "柱に生じる曲げ（計算例）"], ["n", "t"]); fr = portal(); r = fr.solve(); s = 45; v = f.frame(fr, a.x0 + 120, 316, s); f.line(*v.pt("B"), *v.pt("C"), "#8fa3b8", 10, cap="round"); [f.line(*v.pt(p), *v.pt(q), "navy", 14) for p, q in (("A", "B"), ("D", "C"))]; v.supports()
    x, _ = v.pt("D")
    for z, t, u in ((3.75, "柱頭", "ちゅうとう"), (0.25, "柱脚", "ちゅうきゃく")):
        for q in ("A", "D"): X = v.pt(q)[0]; f.circle(X, v.P(0, z)[1], 17, "none", "orange", 3)
        f.line(v.pt("A")[0] + 18, v.P(0, z)[1], v.pt("A")[0] + 36, v.P(0, z)[1] + (14 if z > 2 else -14), "orange", 1.8); f.t(v.P(3, 0)[0], v.P(0, z)[1] + (30 if z > 2 else -26), f"{t}（{u}）", 18, "#b24d0c", True)
    f.t(v.P(3, 0)[0], v.P(0, 4)[1] - 20, "梁", 17, "slate"); f.t(v.P(6, 0)[0] + 18, v.P(0, 2)[1], "柱", 18, "navy", True, "l"); sc = 0.52; v = f.frame(fr, b.x0 + 104, 316, s); v.members(5, "#8fa3b8"); v.supports(); v.diag(r, "M", sc, mems=["AB", "DC"]); f.hload(*v.pt("B"), 46, "90 kN", lpos="above", size=17)
    for m, x0 in (("AB", 0), ("DC", 6)):
        M0, M1 = val(r, m, "M", 0), val(r, m, "M", 4, "l"); X = v.P(x0, 0)[0]
        for z, M in ((0, M0), (4, M1)): q = v.tip(r, m, z if z == 0 else 3.999, "M", sc); sd = 1 if q[0] > X else -1; f.t(q[0] + sd * 8, q[1] + (-10 if z == 0 else (22 if x0 == 0 else 12)), f"{abs(M):.0f}", 19, "red", True, "l" if sd > 0 else "r")
    f.t(v.P(3, 0)[0], v.P(0, 2)[1] - 10, "途中で 0 になり、", 16.5, "red"); f.t(v.P(3, 0)[0], v.P(0, 2)[1] + 14, "両端で大きい", 16.5, "red", True); f.t(b.x1 - 10, 82, "単位：kN・m", 15, "slate", a="r"); F.append(f)


def f08():
    f = Fig("hsr08_chuusei", 420, "考えている力の向きに平行な辺が柱せい、直角な辺が柱幅です。", "同じ柱でも、力の向きが変わると、柱せいと柱幅が入れ替わります。寸法は一例です。")
    a, b = f.panels(["左右の力を考えるとき", "前後の力を考えるとき（同じ柱）"], ["n", "n"]); k = 0.2; B, D = 800 * k, 600 * k
    for p, hor in ((a, True), (b, False)):
        cx, cy = p.cx - 6, 206; f.rect(cx - B / 2, cy - D / 2, B, D, CONC2, "navy", 2.6); q = 13; pts = [(cx - B / 2 + q + (B - 2 * q) * i / 4, cy + sg * (D / 2 - q)) for i in range(5) for sg in (-1, 1)] + [(cx + sg * (B / 2 - q), cy - D / 2 + q + (D - 2 * q) * i / 3) for i in (1, 2) for sg in (-1, 1)]
        f.rect(cx - B / 2 + q - 5, cy - D / 2 + q - 5, B - 2 * q + 10, D - 2 * q + 10, "none", "slate", 1.4, rx=4); [f.circle(x, y, 4, "navy", None) for x, y in pts]
        cs, cb = "red", "slate"
        f.arrow(cx - B / 2, cy + D / 2 + 22, cx + B / 2, cy + D / 2 + 22, cs if hor else cb, 2.4, 9, both=True)
        f.arrow(cx + B / 2 + 22, cy - D / 2, cx + B / 2 + 22, cy + D / 2, cb if hor else cs, 2.4, 9, both=True)
        f.t(cx, cy + D / 2 + 46, ("柱せい" if hor else "柱幅") + " 800 mm", 18, cs if hor else cb, True); f.t(cx + B / 2 + 34, cy - 12, "柱幅" if hor else "柱せい", 18, cb if hor else cs, True, "l"); f.t(cx + B / 2 + 34, cy + 12, "600 mm", 18, cb if hor else cs, True, "l")
        if hor: f.arrow(cx - B / 2 - 92, cy, cx - B / 2 - 10, cy, "orange", 6, 17); f.t(cx - B / 2 - 54, cy - 22, "力", 19, "#b24d0c", True)
        else: f.arrow(cx, 76, cx, cy - D / 2 - 8, "orange", 6, 17); f.t(cx + 16, 102, "力", 19, "#b24d0c", True, "l")
    F.append(f)


def f09():
    f = Fig("hsr09_hashiragata", 436, "壁の面から出っ張って見える柱の部分を、柱型といいます。", "柱 700 mm 角、壁の厚さ 200 mm で、柱と壁の外側の面をそろえた例です。")
    a, b = f.panels(["上から見た切り口", "部屋の中から見た様子"], ["n", "n"]); k = 0.2; x0, x1, yt = a.x0 + 26, a.x1 - 26, 120; cx = a.cx - 20; T, D = 200 * k, 700 * k
    f.rect(x0, yt, x1 - x0, T, CONC, "slate", 2); f.rect(cx - D / 2, yt, D, D, "#c3cfda", "navy", 2.6); f.rect(cx - D / 2, yt + T, D, D - T, "#f8d2b6", "orange", 2.6); f.t(cx, yt + T + (D - T) / 2, "柱型", 21, "#b24d0c", True); f.t(cx, yt + T / 2, "柱", 18, "navy", True); f.t(x0 + 46, yt + T / 2, "壁", 18, "slate", True); f.t(cx, 96, "屋外", 17, "slate"); f.t(x0 + 46, yt + T + 70, "室内", 17, "slate")
    f.vdim(cx + D / 2 + 26, yt + T, yt + D, "500 mm 出る", c="#b24d0c", ext=cx + D / 2 + 4); f.dim(cx - D / 2, cx + D / 2, yt + D + 26, "700 mm", ext=yt + D + 4); f.arrow(x1 - 22, yt, x1 - 22, yt + T, "slate", 1.6, 8, both=True); f.t(x1 - 30, yt + T / 2, "200 mm", 15.5, "slate", a="r")
    s = 82; O = ob(b.x0 + 34, 344, s, 0.9, 40); W_, Hh = 3.6, 2.5   # 手前へ来るほど y が小さい。壁は y=1
    f.poly([O(0, 1, 0), O(W_, 1, 0), O(W_, 0, 0), O(0, 0, 0)], "#efe6d6", None); f.poly([O(0, 1, 0), O(W_, 1, 0), O(W_, 1, Hh), O(0, 1, Hh)], "#f3f6f9", "slate", 1.8)
    q0, q1, d = 1.25, 1.95, 0.5; f.poly([O(q0, 1 - d, 0), O(q1, 1 - d, 0), O(q1, 1 - d, Hh), O(q0, 1 - d, Hh)], "#fbe3d2", "orange", 2.4); f.poly([O(q1, 1 - d, 0), O(q1, 1, 0), O(q1, 1, Hh), O(q1, 1 - d, Hh)], "#f0bf9c", "orange", 2.4); f.poly([O(q0, 1 - d, Hh), O(q1, 1 - d, Hh), O(q1, 1, Hh), O(q0, 1, Hh)], "#fdf1e8", "orange", 2)
    X, Y = O((q0 + q1) / 2, 1 - d, 1.3); f.t(X, Y, "柱型", 20, "#b24d0c", True); X, Y = O(3.0, 1, 1.7); f.t(X, Y, "壁", 18, "slate", True); person(f, O(3.0, 0.45, 0)[0], O(3.0, 0.45, 0)[1], 1.7 * s * 0.98); X, Y = O(0.5, 0.35, 0); f.t(X, Y, "床", 16.5, "slate"); F.append(f)


def f10():
    f = Fig("hsr10_zairyou", 420, "同じ縮尺で並べると、材料によって柱の太さと形が違うことがわかります。", "寸法は一例で、木造は住宅、ほかは数階建てのビルを想定しています。必要な大きさは建物ごとに違います。")
    a, b, c, d = f.panels(["鉄筋コンクリート", "鉄骨（角形鋼管）", "鉄骨（H形鋼）", "木材"], ["n"] * 4, size=19); k = 0.27; cy = 184
    s = 600 * k; f.rect(a.cx - s / 2, cy - s / 2, s, s, CONC2, "navy", 2.4); q = 15; f.rect(a.cx - s / 2 + q - 5, cy - s / 2 + q - 5, s - 2 * q + 10, s - 2 * q + 10, "none", "slate", 1.6, rx=5)
    for i in range(4):
        for j in range(4):
            if i in (0, 3) or j in (0, 3): f.circle(a.cx - s / 2 + q + (s - 2 * q) * i / 3, cy - s / 2 + q + (s - 2 * q) * j / 3, 4.2, "navy", None)
    f.t(a.cx, 292, "600 × 600", 18, "navy", True); f.t(a.cx, 322, "鉄筋が入る", 16, "slate")
    s = 350 * k; t = 12 * k; f.rect(b.cx - s / 2, cy - s / 2, s, s, "#8fa3b8", "navy", 1.8, rx=8); f.rect(b.cx - s / 2 + t + 1, cy - s / 2 + t + 1, s - 2 * t - 2, s - 2 * t - 2, "white", "navy", 1.4, rx=5); f.t(b.cx, 292, "□-350×350×12", 18, "navy", True); f.t(b.cx, 322, "中は空どう", 16, "slate")
    f.hsec(c.cx, cy, 300 * k, 300 * k, 10 * k + 1, 15 * k + 0.5, "#8fa3b8", "navy", 1.6); f.t(c.cx, 292, "H-300×300×10×15", 18, "navy", True, maxw=c.w - 6); f.t(c.cx, 322, "向きで曲げの強さが違う", 16, "slate", maxw=c.w - 4)
    for x, m in ((d.cx - 46, 105), (d.cx + 46, 120)): s = m * k; f.rect(x - s / 2, cy - s / 2, s, s, WL, WC, 2.2); f.line(x - s / 2 + 4, cy - 5, x + s / 2 - 4, cy - 5, WC, 1); f.line(x - s / 2 + 4, cy + 5, x + s / 2 - 4, cy + 5, WC, 1); f.t(x, cy + 44, f"{m} 角", 17, "#8a5a12", True)
    f.t(d.cx, 292, "105 角・120 角", 18, "navy", True); f.t(d.cx, 322, "住宅の柱の例", 16, "slate"); f.t(a.x0 + 8, 82, "単位：mm", 15, "slate", a="l"); F.append(f)


def f11():
    f = Fig("hsr11_machigai", 486, "名前や見た目だけで決めず、どんな力を受けるかを確かめます。", "撤去や変更をしてよいかは、図面と計算書を確かめ、必要なら構造の専門家に相談します。")
    ps = f.panels(["間柱は抜いてよい？", "隅柱は細くてよい？", "長い辺が柱せい？"], ["r", "r", "r"], size=20); a, b, c = ps
    for p, ng, g1, g2 in ((a, "構造に関係ない", "風や、耐力壁の板を", "支えることがある"), (b, "床が狭く、軽いから", "地震のとき、大きく", "押され、引かれる"), (c, "長い辺だから", "力の向きに平行な辺を", "柱せいと呼ぶ")):
        f.rect(p.x0 + 6, 284, p.w - 12, 38, "#fdf1ee", None); f.rect(p.x0 + 6, 328, p.w - 12, 64, "#e9f6f2", None); f.cross(p.x0 + 28, 303, 8); f.check(p.x0 + 28, 360, 10); f.t(p.x0 + 48, 303, ng, 18, "red", True, "l", maxw=p.w - 60); f.t(p.x0 + 48, 347, g1, 17.5, "teald", True, "l", maxw=p.w - 58); f.t(p.x0 + 48, 373, g2, 17.5, "teald", True, "l", maxw=p.w - 58)
    x0, x1, y0, y1 = a.x0 + 40, a.x1 - 40, 96, 258; f.rect(x0 - 10, y0 - 14, x1 - x0 + 20, 14, WL, WC, 1.6); f.rect(x0 - 10, y1, x1 - x0 + 20, 12, WL, WC, 1.6); xm = (x0 + x1) / 2
    for x in (x0, x1): f.rect(x - 9, y0, 18, y1 - y0, WD, WC, 1.8)
    f.rect(xm - 5, y0, 10, y1 - y0, "#fdf1ee", "red", 1.8, dash="6 4"); f.rect(x0, y0 + 4, xm - x0, y1 - y0 - 8, "#dfe8ee", "slate", 1.4, op=0.8)
    for x in (x0 + 4, xm - 3): [f.circle(x, y0 + 14 + 22 * i, 1.9, "navy", None) for i in range(7)]
    f.t((x0 + xm) / 2, 176, "耐力壁の板", 15.5, "slate", maxw=xm - x0 - 14); f.leader(xm + 40, 150, xm + 2, 140); f.t(xm + 56, 162, "間柱", 17, "navy", True)
    s = 13; P = lambda x, y: (b.cx - 6 * s + s * x, 252 - s * y); f.rect(*P(0, 12), 12 * s, 12 * s, "#f6f9fb", "#9fb3c6", 4); f.line(*P(6, 0), *P(6, 12), "#9fb3c6", 4); f.line(*P(0, 6), *P(12, 6), "#9fb3c6", 4); f.rect(*P(0, 3), 3 * s, 3 * s, "#f8d2b6")
    for i in range(3):
        for j in range(3): q = P(6 * i, 6 * j); f.rect(q[0] - 8, q[1] - 8, 16, 16, SU if i in (0, 2) and j in (0, 2) else "#8fa3b8", "white", 1.2)
    f.arrow(P(0, 0)[0] - 34, P(0, 12)[1] + 50, P(0, 0)[0] - 34, P(0, 12)[1] + 104, "orange", 3.4, 10, both=True); f.arrow(b.cx - 32, 78, b.cx + 32, 78, "orange", 3.4, 10, both=True); f.t(P(1.7, 0)[0], P(0, 2.05)[1], "9 m^2", 14.5, "#b24d0c", True)
    X, Y = c.cx - 8, 178; w, h = 132, 92; f.rect(X - w / 2, Y - h / 2, w, h, CONC2, "navy", 2.4); f.arrow(X, 78, X, Y - h / 2 - 5, "orange", 5, 14); f.t(X + 14, 96, "力", 17, "#b24d0c", True, "l"); f.arrow(X + w / 2 + 14, Y - h / 2, X + w / 2 + 14, Y + h / 2, "teal", 2.6, 9, both=True); f.t(X + w / 2 + 22, Y, "柱せい", 16, "teald", True, "l", maxw=62); f.arrow(X - w / 2, Y + h / 2 + 16, X + w / 2, Y + h / 2 + 16, "slate", 2.2, 9, both=True); f.t(X, Y + h / 2 + 38, "柱幅", 16, "slate", True); F.append(f)


def f12():
    f = Fig("hsr12_mondai", 384); a, b = f.panels(["練習問題：柱の並び（上から見た図）", "支える階の数（横から見た図）"], ["o", "o"], bottom=384); s = 14; ox, oy = a.x0 + 118, 322; P = lambda x, y: (ox + s * x, oy - s * y); xs, ys = [0, 8, 16], [0, 6, 12]
    f.rect(*P(4, 9), 8 * s, 6 * s, "#fbe3d2")
    for x in xs: f.line(*P(x, 0), *P(x, 12), "#9fb3c6", 5)
    for y in ys: f.line(*P(0, y), *P(16, y), "#9fb3c6", 5)
    for i, x in enumerate(xs):
        for j, y in enumerate(ys): q = P(x, y); d = 20 if i == j == 1 else 14; f.rect(q[0] - d / 2, q[1] - d / 2, d, d, "navy" if i == j == 1 else "#8fa3b8", "white", 1.4)
    f.dim(P(0, 0)[0], P(8, 0)[0], 118, "8 m", ext=P(0, 12)[1] - 10); f.dim(P(8, 0)[0], P(16, 0)[0], 118, "8 m", ext=P(0, 12)[1] - 10); f.vdim(P(0, 0)[0] - 24, P(0, 12)[1], P(0, 6)[1], "6 m", side="l", ext=P(0, 0)[0] - 10); f.vdim(P(0, 0)[0] - 24, P(0, 6)[1], P(0, 0)[1], "6 m", side="l", ext=P(0, 0)[0] - 10)
    f.leader(P(10.2, 0)[0], 346, P(8, 0)[0] + 6, P(0, 6)[1] + 8); f.t(P(10.2, 0)[0] + 6, 352, "この中柱", 17, "navy", True, "l"); f.t(P(16, 0)[0] - 50, 84, "床 1 m^2 あたり 10 kN", 17.5, "#b24d0c", True)
    S = 14; h = 3.6; X = lambda x: b.x0 + 118 + S * x; Y = lambda z: 326 - 17 * z; ground(f, X(-2.4), X(18.4), Y(0))
    for x in xs: f.line(X(x), Y(0), X(x), Y(3 * h), "navy" if x == 8 else "#a9b9c8", 9 if x == 8 else 6)
    for j in (1, 2, 3): f.line(X(0), Y(j * h), X(16), Y(j * h), "#8fa3b8", 7); f.line(X(4), Y(j * h), X(12), Y(j * h), "orange", 7); [f.arrow(X(x), Y(j * h) - 28, X(x), Y(j * h) - 6, "orange", 2.4, 8) for x in (4.6, 6.6, 9.4, 11.4)]; f.t(X(16) + 14, Y(j * h), ("2階の床", "3階の床", "屋根")[j - 1], 16, "slate", a="l")
    f.circle(X(8), Y(1.4), 20, "none", "red", 3); f.t(X(8) + 28, Y(1.4), "軸力は？", 18, "red", True, "l"); f.t(b.cx, 366, "3つの床を、1階の中柱が支える", 16.5, "slate"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
