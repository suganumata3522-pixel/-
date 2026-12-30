# -*- coding: utf-8 -*-
"""kNとkgの換算 — 図版"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *
G = 9.80665
F = []


def ceil(f, x, y, w=120):
    """天井（上側に斜線）"""
    f.line(x - w / 2, y, x + w / 2, y, "slate", 3)
    n = int(w / 14)
    for i in range(n): gx = x - w / 2 + (i + 0.3) * w / n; f.line(gx, y - 2, gx + 9, y - 11, "slate", 1.5)


def car(f, x, y, L=170):
    """車（横から見た形）。(x,y)=地面での左端、L=長さ"""
    s = L / 170; P = lambda a, b: (x + a * s, y - b * s)
    f.poly([P(4, 16), P(4, 42), P(34, 48), P(56, 74), P(124, 74), P(148, 46), P(166, 42), P(166, 16)], "#cfdcea", "navy", 2.2)
    f.poly([P(46, 48), P(62, 67), P(88, 67), P(88, 48)], GLASS, "navy", 1.5); f.poly([P(94, 48), P(94, 67), P(120, 67), P(136, 48)], GLASS, "navy", 1.5)
    for a in (38, 132): f.circle(*P(a, 14), 14 * s, "#46607a", "navy", 2); f.circle(*P(a, 14), 5 * s, "white", None)


def f01():
    f = Fig("knk01_toha", 392, "1 kN は、約102 kg の物に働く重力と同じ大きさの力です。", "k（キロ）は1,000倍の意味なので、1 N なら約102 g の物にあたります。矢印の長さは大きさに比例していません。")
    a, b = f.panels(["1 N（ニュートン）", "1 kN（キロニュートン）＝ 1,000 N"], ["n", "t"])
    for p, m, w, h, F_, ln in ((a, "102 g", 74, 50, "約1 N", 34), (b, "102 kg", 122, 84, "約1 kN", 52)):
        x = p.cx - 40; ceil(f, x, 92); yb = 222; f.line(x, 92, x, yb - h, "slate", 2); f.poly([(x - w / 2, yb), (x - w * 0.36, yb - h), (x + w * 0.36, yb - h), (x + w / 2, yb)], CONC2, "navy", 2.2); f.t(x, yb - h * 0.46, m, 17 if w < 100 else 21, "navy", True)
        f.arrow(x, yb + 4, x, yb + 4 + ln, "orange", 5.5 if ln > 40 else 3.6, 14 if ln > 40 else 11)
        f.t(x + 74, yb - h / 2, "質量（物の量）", 16.5, "slate", a="l"); f.t(x + 22, yb + 14 + ln / 2, F_, 21, "orange", True, "l"); f.t(x + 22 + tw(F_, 21, True) + 8, yb + 14 + ln / 2, "重力（力）", 16.5, "slate", a="l")
    F.append(f)


def f02():
    f = Fig("knk02_shitsuryou", 418, "kg は場所が変わっても同じ。N（重さ）は、重力の強さで変わります。", "オレンジの矢印は人に働く重力で、長さは力の大きさに比例させています。")
    a, b = f.panels(["地球に立つと", "月に立つと"], ["n", "n"])
    for p, g, gl, N, n in ((a, 9.8, "約9.8 m/s^2", 60 * 9.8, "約588 N"), (b, 1.62, "約1.62 m/s^2", 60 * 1.62, "約97 N")):
        y = 292; x = p.x0 + 120
        if g > 5: ground(f, p.x0 + 24, p.x1 - 24, y)
        else:
            f.rect(p.x0 + 24, y, p.w - 48, 20, "#e3e5e8"); f.line(p.x0 + 24, y, p.x1 - 24, y, "slate", 3)
            for cx, r in ((60, 13), (150, 9), (250, 16), (350, 11)): f.ellipse(p.x0 + 24 + cx, y + 10, r, 4.5, "#c3c9d0", None)
        person(f, x, y - 1, 170, "slate"); L = N * 0.23; f.arrow(x + 58, y - 160, x + 58, y - 160 + L, "orange", 5 if g > 5 else 4, 14 if g > 5 else 11)
        f.t(x + 84, y - 142, n, 23, "orange", True, "l"); f.t(x + 84, y - 114, "＝ 重さ（重力）", 16.5, "slate", a="l")
        f.t(x + 84, y - 66, "質量 60 kg", 21, "navy", True, "l"); f.t(x + 84, y - 38, "重力加速度 " + gl, 16.5, "slate", a="l")
    F.append(f)


def f03():
    f = Fig("knk03_newton", 470, "重力は、1 kg の物を1秒ごとに約9.8 m/s ずつ速くします。だから約9.8 N です。", "同じ質量なら、増え方が9.8倍で力も9.8倍です。")
    a, b = f.panels(["1 N の力で、横に押し続ける", "手を離して、落とす"], ["n", "t"])
    # 左：なめらかな床。x = 1/2・1・t^2
    y = 236; s = 112; X = lambda t: a.x0 + 118 + s * 0.5 * t * t; w = 42
    f.line(a.x0 + 24, y, a.x1 - 20, y, "slate", 3); f.t(a.cx, 90, "質量 1 kg の箱（まさつのない床）", 16.5, "slate")
    for t in (0, 1, 2):
        x = X(t); f.rect(x - w / 2, y - w, w, w, CONC if t < 2 else "#b9cbdb", "navy", 2); f.t(x, y - w / 2, "1 kg", 15, "navy", True)
        f.t(x, y - w - 18, f"{t}秒", 16, "slate"); f.t(x, y + 22, f"{t} m/s", 16, "blue", True)
    f.hload(X(0) - w / 2, y - w / 2, 34, "1 N", size=19); f.arrow(X(1) + 36, y - w / 2, X(2) - w / 2 - 12, y - w / 2, "blue", 2.6, 10)
    f.t(a.cx, 304, "速さが1秒ごとに 1 m/s ずつ増える", 17, "blue", True); f.t(a.cx, 344, "この力の大きさが 1 N", 21, "orange", True)
    # 右：落下。y = 1/2・9.8・t^2
    k = 200 / 19.6; Y = lambda t: 104 + k * 0.5 * 9.8 * t * t; x = b.x0 + 92; w = 34
    f.line(x, Y(0), x, Y(2), "line", 1.6, "5 5")
    for t in (0, 1, 2):
        yy = Y(t); f.rect(x - w / 2, yy - w / 2, w, w, CONC if t < 2 else "#b9cbdb", "navy", 2); f.t(x, yy, "1 kg", 13, "navy", True)
        f.t(x - 28, yy, f"{t}秒", 16, "slate", a="r"); f.t(x + 30, yy, f"{0 if t == 0 else 9.8 * t:.3g} m/s", 16, "blue", True, "l")
    f.arrow(x, Y(2) + w / 2 + 3, x, Y(2) + w / 2 + 45, "orange", 5, 13); f.t(x + 18, Y(2) + w / 2 + 24, "重力 約9.8 N", 19, "orange", True, "l")
    f.lines(b.x0 + 206, 176, ["速さが1秒ごとに", "約9.8 m/s ずつ増える"], 17, "blue", True, "l"); f.t(b.x0 + 206, 240, "＝ 重力加速度", 16.5, "slate", a="l")
    F.append(f)


def f04():
    f = Fig("knk04_chizu", 430, "質量から力へは 9.8 を掛け、力から質量へは 9.8 で割ります。", "kN から kg へ一気に直すときは、約102 を掛けます。1,000 ÷ 9.8 ≒ 102 だからです。")
    f.panels(["質量（物の量）", "力（重さ・荷重）"], ["n", "t"], divider=False)
    xl, xr, y1, y2, w, h = 140, 800, 132, 294, 150, 66
    for x, y, s, fl, c in ((xl, y1, "t", HEAD_N, "navy"), (xl, y2, "kg", HEAD_N, "navy"), (xr, y1, "kN", HEAD_T, "teald"), (xr, y2, "N", HEAD_T, "teald")):
        f.rect(x - w / 2, y - h / 2, w, h, fl, c, 2.4, rx=8); f.t(x, y, s, 30, c, True)
    a, b = xl + w / 2 + 14, xr - w / 2 - 14
    for y in (y1, y2):
        f.arrow(a, y - 11, b, y - 11, "orange", 3.6, 13); f.arrow(b, y + 11, a, y + 11, "blue", 3.6, 13)
        up = y == y1; f.t(470 if up else 600, y - 31, "× 9.8", 21, "orange", True); f.t(300 if up else 470, y + 31, "÷ 9.8", 21, "blue", True)
    for x in (xl, xr):
        f.arrow(x - 13, y1 + h / 2 + 8, x - 13, y2 - h / 2 - 8, "slate", 2.4, 10); f.arrow(x + 13, y2 - h / 2 - 8, x + 13, y1 + h / 2 + 8, "slate", 2.4, 10)
        f.t(x - 26, (y1 + y2) / 2, "× 1,000", 16, "slate", a="r"); f.t(x + 26, (y1 + y2) / 2, "÷ 1,000", 16, "slate", a="l")
    p, q = (b - 6, y1 + h / 2 + 2), (a + 6, y2 - h / 2 - 2); f.arrow(*p, *q, "purple", 4.2, 14); f.rect(400, 192, 140, 42, "white"); f.t(470, 213, "× 約102", 23, "purple", True)
    F.append(f)


def f05():
    f = Fig("knk05_keta", 404, "同じ物なら、N の数値は kg の約10倍、kN の数値は t の約10倍です。", "小さくなっていたら、掛ける所を割っています。棒の長さは数値に比例します。")
    a, b = f.panels(["500 kg の物を N で表す", "2 t の物を kN で表す"], ["n", "n"])
    for p, m, mu, fu, wr in ((a, 500, "kg", "N", "51 N"), (b, 2, "t", "kN", "0.2 kN")):
        x = p.x0 + 26; s = (p.w - 60) / (m * 9.8); g = lambda v: f"{v:,.0f}" if v >= 100 else f"{v:g}"
        f.t(x, 88, "質量", 16, "slate", a="l"); f.rect(x, 104, m * s, 34, "#b9cbdb", "navy", 2); f.t(x + m * s + 14, 121, f"{g(m)} {mu}", 21, "navy", True, "l")
        f.t(x, 166, f"9.8 を掛ける（{g(m)} × 9.8）", 16, "slate", a="l"); f.rect(x, 182, m * 9.8 * s, 34, "#fbe3d2", "orange", 2); f.t(x + m * 9.8 * s / 2, 199, f"{g(round(m * 9.8, 1))} {fu}", 21, "orange", True)
        f.check(x + 312, 166, 9); f.t(x + 328, 166, "約10倍", 17, "teald", True, "l")
        f.t(x, 246, f"9.8 で割ってしまう（{g(m)} ÷ 9.8）", 16, "slate", a="l"); f.rect(x, 262, m / 9.8 * s, 34, "#fae9e4", "red", 2); f.t(x + m / 9.8 * s + 14, 279, "約" + wr, 21, "red", True, "l")
        f.cross(x + 312, 246, 7, w=4); f.t(x + 328, 246, "約 1/10", 17, "red", True, "l")
    F.append(f)


def f06():
    f = Fig("knk06_kgf", 398, "1 kgf は、質量 1 kg の物に働く重力です。N に直すと 9.80665 N です。", "kg は質量、kgf は力。数値は同じ「1」でも、表しているものが違います。")
    a, b = f.panels(["1 kgf（キログラム重）", "1 tf（トン重）＝ 1,000 kgf"], ["n", "n"])
    for p, m, w, o, n in ((a, "1 kg", 70, "1 kgf", "9.80665 N"), (b, "1 t", 96, "1 tf", "9.80665 kN")):
        x = p.x0 + 72; yb = 208; cx, cy, dx, dy = box(f, x - w / 2 + 6, yb, w, w * 0.86, w * 0.4); f.t(cx, cy, m, 21, "navy", True)
        f.t(p.x0 + 178, cy, "質量：物の量", 18, "navy", True, "l"); f.arrow(cx, yb + 5, cx, yb + 91, "orange", 6, 16)
        f.path(f"M {cx + 24} {yb + 48} H {cx + 44} M {cx + 58} {yb + 26} H {cx + 44} V {yb + 70} H {cx + 58}", "slate", 1.8)
        X = cx + 70; f.t(X, yb + 26, "昔の単位", 16, "slate", a="l"); f.t(X + 82, yb + 26, o, 21, "orange", True, "l"); f.t(X, yb + 70, "今の単位", 16, "slate", a="l"); f.t(X + 82, yb + 70, n, 21, "orange", True, "l")
    F.append(f)


def f07():
    f = Fig("knk07_marume", 416, "1 t を 10 kN とみなすと約2 % 大きくなり、耐力では危険側になります。", "5 t と 5 tf の例です。目盛りは48〜51の部分だけを拡大しています。")
    a, b = f.panels(["5 t の重さ（支える荷重）", "5 tf の耐力（耐えられる力）"], ["t", "r"])
    for p, ld in ((a, 1), (b, 0)):
        x0, x1 = p.x0 + 40, p.x1 - 40; X = lambda v: x0 + (x1 - x0) * (v - 48) / 3; y = 202; r = 5 * G
        f.line(x0, y, x1, y, "slate", 2.4)
        for v in (48, 49, 50, 51): f.line(X(v), y - 6, X(v), y + 6, "slate", 2); f.t(X(v), y + 22, f"{v}", 16, "slate")
        f.t(x1 + 4, y + 44, "〔kN〕", 15, "slate", a="r"); c = "teal" if ld else "red"
        f.rect(X(r), y - 15, X(50) - X(r), 15, F_T if ld else "#f8dfd8", c, 1.6)
        f.line(X(r), y - 40, X(r), y, "navy", 3); f.line(X(50), y - 40, X(50), y, c, 3)
        f.lines(X(r) - 6, y - 84, ["正しい値", "49.0 kN"], 18, "navy", True); f.lines(X(50) + 6, y - 84, ["10倍した値", "50 kN"], 18, "teald" if ld else "red", True)
        if ld: f.check(p.x0 + 96, 274, 10); f.t(p.x0 + 116, 274, "大きめの荷重で確かめる ＝ 安全側", 18, "teald", True, "l"); f.t(p.cx, 306, "実際は 49.0 kN しかかからない", 16.5, "slate")
        else: f.cross(p.x0 + 96, 274, 8); f.t(p.x0 + 116, 274, "耐力を大きく見すぎる ＝ 危険側", 18, "red", True, "l"); f.t(p.cx, 306, "49.0〜50 kN の荷重を「耐えられる」と誤る", 16.5, "slate")
    F.append(f)


def f08():
    f = Fig("knk08_mijika", 420, "人は約0.6 kN、水 1 m^3 は約10 kN、鉄筋コンクリート 1 m^3 は約24 kN です。", "絵は同じ縮尺、オレンジの棒の長さは重さに比例させています。")
    ps = f.panels(["人", "車", "水 1 m^3", "鉄筋コンクリート"], ["n"] * 4); U = 50; yg = 206
    dat = (("60 kg", 0.06, "約0.59 kN"), ("900 kg とすると", 0.9, "約8.8 kN"), ("約1,000 kg", 1.0, "約9.8 kN"), ("1 m^3 で約2.45 t", 24 / G, "約24 kN"))
    for i, (p, (m, t, k)) in enumerate(zip(ps, dat)):
        ground(f, p.x0 + 12, p.x1 - 12, yg)
        if i == 0: person(f, p.cx, yg - 1, 1.7 * U)
        if i == 1: car(f, p.cx - 85, yg - 1, 3.4 * U)
        if i > 1:
            box(f, p.cx - 38, yg - 2, U, U, U * 0.6, WATER if i == 2 else CONC2, "blue" if i == 2 else "navy"); f.vdim(p.cx - 50, yg - 2 - U, yg - 2, "1 m", side="l")
        f.t(p.cx, 242, m, 18, "navy", True, maxw=p.w - 8); f.t(p.cx, 276, k, 23, "orange", True); L = t * G * 7.4; f.rect(p.x0 + 14, 300, L, 18, "orange")
        f.line(p.x0 + 14, 294, p.x0 + 14, 324, "slate", 2)
    F.append(f)


def slab(f, x, y, w, d, sk, th=16):
    """斜めに見た床。(x,y)=手前の左下"""
    f.poly([(x, y - th), (x + sk, y - th - d), (x + sk + w, y - th - d), (x + w, y - th)], CONC, "navy", 2); f.poly([(x, y), (x, y - th), (x + w, y - th), (x + w, y)], CONC2, "navy", 2)
    f.poly([(x + w, y), (x + w, y - th), (x + w + sk, y - th - d), (x + w + sk, y - d)], "#b9c8d4", "navy", 2)


def f09():
    f = Fig("knk09_yuka", 424, "住宅の床に見込む 1,800 N/m^2 は、1 m^2 あたり約184 kg の物を載せた重さです。", "住宅の居室で、床の構造計算をするときの積載荷重です（建築基準法施行令第85条）。")
    a, b = f.panels(["1 m^2 の床にかかる力", "kg に直すと"], ["n", "t"])
    x, y, w, d, sk = a.x0 + 66, 290, 230, 74, 84; slab(f, x, y, w, d, sk); f.dim(x, x + w, y + 24, "1 m"); f.arrow(x + w + 16, y + 2, x + w + sk + 14, y - d + 2, "slate", 1.6, 8, both=True); f.t(x + w + sk / 2 + 26, y - d / 2 + 10, "1 m", 16, "slate", a="l")
    for v in (0.85, 0.5, 0.15):
        for i in range(5): X, Y = x + w * (i + 0.5) / 5 + sk * v, y - 16 - d * v; f.arrow(X, Y - 40, X, Y, "orange", 2.8, 9)
    f.t(a.cx, 94, "1,800 N/m^2 ＝ 1.8 kN/m^2", 22, "orange", True); f.t(a.cx, 122, "床の全面に、同じ強さでかかると考える", 16, "slate")
    x, y, w, d, sk = b.x0 + 34, 290, 112, 36, 41; slab(f, x, y, w, d, sk, 8); f.dim(x, x + w, y + 24, "1 m")
    for u, v in ((0.5, 0.85), (0.2, 0.2), (0.84, 0.2)): person(f, x + w * u + sk * v, y - 8 - d * v, 1.65 * w, "slate" if v < 0.5 else "#93a4b5")
    X = b.x0 + 226; f.t(X, 122, "1,800 ÷ 9.8", 22, "teald", True, "l"); f.t(X, 156, "≒ 184 kg", 24, "teald", True, "l"); f.t(X, 208, "60 kg の人なら約3人分", 17, "slate", a="l"); f.t(X, 236, "60 × 3 ＝ 180 kg", 17, "slate", a="l"); F.append(f)


def f10():
    f = Fig("knk10_reidai", 408, "350 kg の設備の重さは約3.43 kN、脚1本あたりは約0.86 kN です。", "4本の脚が均等に支える場合です。オレンジの矢印は、脚が床を押す力です。")
    a, b = f.panels(["4本の脚で支える設備", "計算の流れ"], ["n", "t"], [1.05, 1])
    x, y, w, dx, dy = a.x0 + 84, 262, 170, 96, 40; lg = 84; bh = 58
    f.poly([(x - 40, y + 14), (x + dx - 24, y - dy - 12), (x + w + dx + 44, y - dy - 12), (x + w + 28, y + 14)], "#f1f4f6", "line", 1.6)
    feet = [(x + dx, y - dy), (x + w + dx, y - dy), (x, y), (x + w, y)]
    for i, (u, v) in enumerate(feet): top = y - lg if i == 0 else v - lg - 4; f.rect(u - 4, top, 8, v - top, "#46607a")
    ty = y - lg; f.poly([(x - 8, ty), (x + w + 8, ty), (x + w + 8, ty - bh), (x - 8, ty - bh)], STEEL, "navy", 2); f.poly([(x - 8, ty - bh), (x - 8 + dx, ty - bh - dy), (x + w + 8 + dx, ty - bh - dy), (x + w + 8, ty - bh)], CONC, "navy", 2)
    f.poly([(x + w + 8, ty), (x + w + 8 + dx, ty - dy), (x + w + 8 + dx, ty - bh - dy), (x + w + 8, ty - bh)], "#b9c8d4", "navy", 2); f.t(x + w / 2, ty - bh / 2, "設備 350 kg", 21, "navy", True)
    for i, (u, v) in enumerate(feet): f.arrow(u, v + 2, u, v + 38, "orange", 4.2, 12)
    f.t(x + w / 2, y + 54, "脚1本あたり 約0.86 kN", 18, "orange", True)
    Y = 98
    for s, e, c in (("① kg に 9.8 を掛けて N へ", "350 × 9.8 ＝ 3,430 N", "navy"), ("② 1,000 で割って kN へ", "3,430 ÷ 1,000 ＝ 3.43 kN", "navy"), ("③ 脚の本数 4 で割る", "3.43 ÷ 4 ＝ 0.8575 ≒ 0.86 kN", "orange")):
        f.t(b.x0 + 32, Y, s, 16.5, "slate", a="l"); f.t(b.x0 + 54, Y + 30, e, 21, c, True, "l"); Y += 76
        if Y < 300: f.line(b.x0 + 32, Y - 20, b.x1 - 24, Y - 20, "line", 1.3)
    F.append(f)


def f11():
    f = Fig("knk11_machigai", 490, "掛け算の向き、「1 m^2 あたり」、質量と力の3つを見直しましょう。")
    a, b, c = f.panels(["10 kN を kg に直す", "床の kN/m^2 を使う", "t と tf を区別する"], ["n"] * 3); m = 232
    for p in (a, b, c): f.rect(p.x0 + 4, 74, p.w - 8, 146, "#fdf4f1", rx=8); f.rect(p.x0 + 4, m, p.w - 8, 168, "#eef8f4", rx=8); f.cross(p.x0 + 28, 98, 8); f.check(p.x0 + 28, m + 26, 10)
    f.t(a.cx + 14, 98, "9.8 を掛ける", 18, "red", True); f.t(a.cx + 14, m + 26, "約102 を掛ける", 18, "teald", True)
    for y0, u, k, e, c_ in ((74, 23, "98 kg", "10 × 9.8", "red"), (m + 10, 50, "1,020 kg", "10 × 102", "teald")):      # 立方体の一辺は体積（質量）の比に合わせる
        x = a.x0 + 60; yb = y0 + 92; box(f, x - u / 2, yb, u, u, u * 0.5, "#e9eef2"); f.arrow(x, yb + 4, x, yb + 42, "orange", 4.2, 12); f.t(x + 14, yb + 26, "10 kN", 16, "orange", True, "l")
        f.t(a.x0 + 196, y0 + 62, e, 18, c_, True); f.t(a.x0 + 196, y0 + 90, "＝ " + k, 20, c_, True)
    f.t(b.cx + 14, 98, "床全体の力とみる", 18, "red", True); f.rect(b.cx - 100, 126, 200, 26, CONC2, "navy", 2); f.t(b.cx, 139, "10 m^2 の床", 16, "navy", True); f.t(b.cx, 184, "全部で 1.8 kN", 20, "red", True)
    f.t(b.cx + 14, m + 26, "面積を掛ける", 18, "teald", True); yy = m + 104; f.udl(b.cx - 100, b.cx + 100, yy, 26, "1.8 kN/m^2", size=16, w=2.2); f.rect(b.cx - 100, yy, 200, 24, CONC2, "navy", 2); f.t(b.cx, yy + 12, "10 m^2 の床", 16, "navy", True); f.t(b.cx, yy + 46, "1.8 × 10 ＝ 18 kN", 20, "teald", True)
    f.t(c.cx + 14, 98, "同じと考える", 18, "red", True); f.t(c.cx, 140, "1 t ＝ 1 tf", 24, "red", True); f.t(c.cx, 184, "物の量と力は別のもの", 16, "slate")
    f.t(c.cx + 14, m + 26, "質量と力に分ける", 18, "teald", True); X = c.x0 + 66; box(f, X - 28, m + 96, 50, 42, 22); f.t(X - 3, m + 75, "1 t", 18, "navy", True); f.arrow(X - 3, m + 100, X - 3, m + 150, "orange", 4.6, 13)
    f.t(X + 56, m + 74, "質量", 18, "navy", True, "l"); f.t(X + 20, m + 118, "重力 1 tf", 18, "orange", True, "l"); f.t(X + 20, m + 146, "＝ 9.80665 kN", 17, "orange", True, "l"); F.append(f)


def crowd(f, p, y, h=92):
    for i in range(10): person(f, p.x0 + 50 + i * (p.w - 100) / 9, y, h)


def f12():
    f = Fig("knk12_mondai", 316); a, b = f.panels(["問1　25 kN は何 kg の物の重さ？", "問2　80 kg の人が10人。重さは何 kN？"], ["o", "o"], bottom=316)
    x = a.cx - 50; box(f, x - 54, 190, 100, 86, 44); f.t(x - 4, 147, "？ kg", 24, "navy", True); f.arrow(x - 4, 195, x - 4, 270, "orange", 6.5, 17); f.t(x + 18, 234, "重力 25 kN", 21, "orange", True, "l")
    ground(f, b.x0 + 20, b.x1 - 20, 212); crowd(f, b, 211); f.t(b.cx, 90, "1人 80 kg × 10人", 19, "navy", True); f.arrow(b.cx - 60, 232, b.cx - 60, 288, "orange", 6.5, 17); f.t(b.cx - 38, 260, "合計 ？ kN", 21, "orange", True, "l"); F.append(f)


def f13():
    f = Fig("knk13_kaitou", 420, "問1は約2,549 kg（約2.55 t）、問2は約7.85 kN です。", "確かめ：約2.55 t と 25 kN、0.8 t と 7.85 kN。どちらも、kN の数値が t の約10倍です。")
    a, b = f.panels(["問1の解答", "問2の解答"], ["t", "t"])
    x = a.cx - 50; box(f, x - 64, 184, 120, 80, 40); f.t(x - 4, 144, "約2,549 kg", 19, "teald", True); f.arrow(x - 4, 189, x - 4, 250, "orange", 6.5, 17); f.t(x + 18, 222, "重力 25 kN", 20, "orange", True, "l")
    ground(f, b.x0 + 20, b.x1 - 20, 180); crowd(f, b, 179, 86); f.arrow(b.cx - 60, 198, b.cx - 60, 250, "orange", 6.5, 17); f.t(b.cx - 38, 224, "約7.85 kN", 21, "teald", True, "l")
    f.t(a.cx, 282, "25 × 1,000 ＝ 25,000 N", 18, "navy", True); f.t(a.cx, 314, "25,000 ÷ 9.80665 ≒ 2,549 kg", 18, "navy", True)
    f.t(b.cx, 282, "80 × 10 ＝ 800 kg", 18, "navy", True); f.t(b.cx, 314, "800 × 9.80665 ≒ 7,845 N ≒ 7.85 kN", 18, "navy", True); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
