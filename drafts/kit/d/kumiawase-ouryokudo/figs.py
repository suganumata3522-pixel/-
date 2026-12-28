# -*- coding: utf-8 -*-
"""組合せ応力度と断面の核 — 図版
図の約束：断面の高さ h は図の横方向、幅 b は縦方向。応力度は上が引張（＋・緑）、下が圧縮（−・紫）。"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from mech import Frame, val
F = []


def sig(N, e, b, h):
    """長方形断面の両端の応力度 (左端, 右端)。荷重は右へ e ずれる。引張＋。N[N], 長さ[mm]"""
    n, m = N / (b * h), N * e / (b * h ** 2 / 6); return -n + m, -n - m


def dist(f, cx, y, w, sl, sr, k, ll=None, lr=None, size=17, name=None):
    """応力度の分布。左端 sl・右端 sr（引張＋を上）、k = px/値"""
    xl, xr = cx - w / 2, cx + w / 2; Y = lambda s: y - s * k
    col = lambda s: ("teal", F_T) if s > 0 else ("purple", F_N)
    if sl * sr < 0:
        xz = xl + w * sl / (sl - sr); parts = [([(xl, y), (xl, Y(sl)), (xz, y)], sl), ([(xr, y), (xr, Y(sr)), (xz, y)], sr)]
    else: parts = [([(xl, y), (xl, Y(sl)), (xr, Y(sr)), (xr, y)], sl if abs(sl) > abs(sr) else sr)]
    for pts, s in parts: f.poly(pts, col(s)[1], col(s)[0], 2.4)
    n = 10
    for i in range(1, n):
        s = sl + (sr - sl) * i / n
        if abs(s * k) > 5: f.line(xl + w * i / n, y, xl + w * i / n, Y(s), col(s)[0], 1, op=0.55)
    f.line(xl, y, xr, y, "navy", 3)
    for x, s, l, a in ((xl, sl, ll, "m"), (xr, sr, lr, "m")):
        if l is None: continue
        if abs(s) < 1e-9: f.t(x, y - 15, l, size, "navy", True)
        else: f.t(x, Y(s) + (-14 if s > 0 else 15), l, size, "teald" if s > 0 else "purple", True)
    return Y


def col(f, cx, yt, yb, w, base=True, mid=True):
    """柱（横から見た図）"""
    f.rect(cx - w / 2, yt, w, yb - yt, CONC, "slate", 2.2)
    if mid: f.line(cx, yt - 8, cx, yb + 2, "slate", 1.3, "9 4 2 4")
    if base: f.hatch(cx, yb, w + 40)


def span(f, x1, y1, x2, y2, ext):
    """文字なしの寸法線（文字は外に置く）。ext = 寸法補助線を伸ばす先（水平なら y、垂直なら x）"""
    for x, y in ((x1, y1), (x2, y2)):
        if y1 == y2: f.line(x, ext, x, y + 5, "slate", 1.1, op=0.7)
        else: f.line(ext, y, x - 5, y, "slate", 1.1, op=0.7)
    f.arrow(x1, y1, x2, y2, "slate", 1.6, 8, both=True)


def f01():
    f = Fig("kao01_toha", 392, "押す位置が端に寄るほど、片側が強く押され、反対側は軽くなります。", "柱や基礎でも、力のかたよりから同じ考え方ができます。")
    ps = f.panels(["真ん中を押す", "少し端を押す", "もっと端を押す"], ["n", "n", "r"]); w, u, y0, yb = 190, 26, 160, 260
    for p, er, main, sub in zip(ps, (0, 1 / 12, 1 / 4), ("全体が同じだけ沈む", "押した側が多く沈む", "反対側が浮き上がる"), ("板は傾かない", "反対側も、まだ押されている", "スポンジは板を引き止められない")):
        xl, xr = p.cx - w / 2, p.cx + w / 2
        if er <= 1 / 6: dl, dr = u * (1 - 6 * er), u * (1 + 6 * er)
        else: c = 3 * (0.5 - er); dr = 2 * u / c; dl = dr * (1 - 1 / c)
        T = lambda t: y0 + dl + (dr - dl) * t
        top = [(xl + w * i / 40, max(y0, T(i / 40))) for i in range(41)]
        f.poly([(xl, yb)] + top + [(xr, yb)], "#f8e7b8", "#a9853a", 2); f.line(xl - 6, y0, xr + 6, y0, "slate", 1.3, "5 4")
        f.poly([(xl, T(0) - 7), (xr, T(1) - 7), (xr, T(1)), (xl, T(0))], WOOD, "#8a6a3a", 1.8); t = 0.5 + er; f.load(xl + w * t, T(t) - 7, 40, "押す力")
        f.hatch(p.cx, yb, w + 44); f.t(p.cx - 30, 242, "スポンジ", 15.5, "#7a5c1e")
        if er == 0: f.t(p.cx, 88, "押す前のスポンジの上面", 15.5, "slate"); f.leader(p.cx - 62, 99, p.cx - 62, y0)
        elif er < 0.2: f.t(xl + 34, 88, "反対側も少し沈む", 15.5, "slate"); f.leader(xl + 18, 99, xl + 18, T(18 / w) - 7)
        f.t(p.cx, 286, main, 17.5, "red" if er > 0.2 else "navy", True)
    F.append(f)


FR = Frame().node("A", 0, 0).node("C", 0, 4).node("D", 6, 4).node("B", 6, 0).member("AC", "A", "C").member("CD", "C", "D").member("DB", "D", "B").support("A", "fix").support("B", "fix").udl("CD", 20)
RF = FR.solve()


def f02():
    f = Fig("kao02_hashira", 398, "柱の断面には、軸力 N と曲げモーメント M が同時に生じます。", "左の柱の上端では、床の重さを支える軸力と、梁から伝わる曲げが重なります。")
    a, b, c = f.panels(["床の重さを受ける骨組", "曲げモーメント図", "左の柱の上端を切ると"], ["n", "n", "t"])
    v = f.frame(FR, a.x0 + 62, 268, 29); v.udl("CD", 30, "20 kN/m"); v.members().supports()
    x, y = v.pt("C"); f.circle(x, y + 14, 17, "none", "red", 2.4, "5 4"); f.dim(v.pt("A")[0], v.pt("B")[0], 296, "6 m"); f.vdim(v.pt("B")[0] + 18, v.pt("D")[1], v.pt("B")[1], "4 m")
    v = f.frame(FR, b.x0 + 62, 268, 29); v.diag(RF, "M", 0.62); v.members(5).supports(s=0.85); x, y = v.tip(RF, "AC", 4, "M", 0.62, "l"); f.t(b.x0 + 96, y + 62, "45 kN・m", 17, "red", True, "l"); f.line(b.x0 + 94, y + 56, x + 6, y + 8, "red", 1.4)
    f.t(b.cx, 296, "柱の上端は外側が引っぱられる", 16, "red")
    cx = c.cx; f.rect(cx - 42, 200, 84, 100, CONC, None); f.path(f"M {cx - 42} 300 L {cx - 42} 200 L {cx + 42} 200 L {cx + 42} 300", "slate", 2.4); f.line(cx - 52, 300, cx + 52, 300, "slate", 1.6, "6 4")
    f.load(cx, 198, 72, "N = 60 kN"); f.moment(cx, 178, 44, True, None, "red", span=100, start=-140); f.t(cx + 48, 154, "M = 45", 17, "red", True, "l"); f.t(cx + 48, 176, "kN・m", 17, "red", True, "l")
    f.t(cx - 50, 246, "引張側", 16.5, "teald", True, "r"); f.t(cx + 50, 246, "圧縮側", 16.5, "purple", True, "l"); f.t(cx - 50, 268, "（外側）", 15, "slate", a="r"); f.t(cx + 50, 268, "（内側）", 15, "slate", a="l"); F.append(f)


def f03():
    f = Fig("kao03_yakusoku", 384, "この記事では、引張を＋、圧縮を−、曲がる方向の寸法を h とします。", "h は「荷重がずれる方向」の寸法です。長い辺がいつも h になるわけではありません。")
    a, b, c = f.panels(["断面の寸法の呼び方", "引張は ＋", "圧縮は −"], ["n", "t", "n"], [1.35, 1, 1])
    w, d = 190, 96; x0, y0 = a.cx - w / 2 + 14, 122; cy = y0 + d / 2; cx = x0 + w / 2
    f.rect(x0, y0, w, d, CONC, "slate", 2.4); f.line(cx, y0 - 14, cx, y0 + d + 8, "red", 1.6, "8 5"); f.t(cx, y0 - 26, "曲げの中心軸", 15.5, "red"); f.circle(cx, cy, 4, "navy", None)
    f.arrow(cx + 4, cy, cx + 50, cy, "orange", 3, 10); f.circle(cx + 54, cy, 5.5, "orange", None); f.t(cx + 50, cy + 24, "荷重", 16, "orange", True); f.t(cx - 14, cy + 24, "中心", 15.5, "navy", a="r")
    f.vdim(x0 - 18, y0, y0 + d, "b", side="l", size=18, ext=x0 - 4); f.dim(x0, x0 + w, 240, "h", size=18, ext=226); f.t(a.cx, 274, "真上から見た図", 16, "slate")
    for p, s in ((b, 1), (c, -1)):
        f.rect(p.cx - 34, 152, 68, 68, F_T if s > 0 else F_N, "slate", 2.2); k = "teal" if s > 0 else "purple"
        for sg in (-1, 1):
            y = 186 + sg * 34; f.arrow(p.cx, y + sg * (4 if s > 0 else 46), p.cx, y + sg * (46 if s > 0 else 4), k, 4.6)
        f.t(p.cx, 88, "柱の小片を横から見た図", 15.5, "slate"); f.t(p.cx + 52, 186, "σ ＝ ＋5" if s > 0 else "σ ＝ −5", 18, "teald" if s > 0 else "purple", True, "l", maxw=96)
        f.t(p.cx, 288, "引っぱられている" if s > 0 else "押されている", 16.5, "slate")
    F.append(f)


def pm(f, ps, y, s=("＋", "＝")):
    for i, c in enumerate(s): f.t((ps[i].x1 + ps[i + 1].x0) / 2, y, c, 30, "navy", True)


def f04():
    f = Fig("kao04_tashizan", 484, "軸力の長方形と曲げの三角形を足すと、合計の分布になります。", "同じ位置どうしを足します。右端は圧縮が増え、左端は圧縮が減ります。")
    ps = f.panels(["軸力 N だけ", "曲げ M だけ", "N と M が同時"], ["n", "n", "t"], gap=44, divider=False); w, k = 176, 46
    for i, p in enumerate(ps):
        col(f, p.cx, 156, 200, w, base=False, mid=False)
        if i != 1: f.load(p.cx, 156, 54, "N")
        if i != 0: f.moment(p.cx, 150, 36, True, None, "red", span=104, start=-142); f.t(p.cx + 46, 134, "M", 19, "red", True, "l")
        sl, sr = ((-1, -1), (0.5, -0.5), (-0.5, -1.5))[i]; dist(f, p.cx, 252, w, sl, sr, k)
        if i == 0: f.eq(p.cx, 340, "-\\frac{N}{A}", 21, "purple")
        elif i == 1:
            f.eq(p.cx - w / 2 - 2, 338, "+\\frac{M}{Z}", 21, "teal"); f.eq(p.cx + w / 2 + 2, 338, "-\\frac{M}{Z}", 21, "purple"); f.line(p.cx - w / 2, 260, p.cx - w / 2, 310, "teal", 1.3, "4 3"); f.line(p.cx + w / 2, 282, p.cx + w / 2, 310, "purple", 1.3, "4 3")
        else:
            f.eq(p.cx - w / 2 + 6, 354, "-\\frac{N}{A}\\,+\\,\\frac{M}{Z}", 19, "purple"); f.eq(p.cx + w / 2 - 8, 354, "-\\frac{N}{A}\\,-\\,\\frac{M}{Z}", 19, "purple"); f.line(p.cx - w / 2, 282, p.cx - w / 2, 324, "purple", 1.3, "4 3")
    pm(f, ps, 252); F.append(f)


def f05():
    f = Fig("kao05_henshin", 412, "ずれた荷重は「中心の荷重 N」と「曲げ M ＝ N × e」に置き換えられます。", "e は、断面の中心から荷重までの距離です。偏心距離といいます。")
    ps = f.panels(["① 荷重が e だけずれている", "② 中心に上下の N を足す", "③ 中心の N と曲げ M"], ["n", "n", "t"]); w, e = 130, 42
    for i, p in enumerate(ps):
        yt, yb = 190, 288; col(f, p.cx, yt, yb, w)
        if i < 2: f.load(p.cx + e, yt, 52, "N")
        if i == 0: f.dim(p.cx, p.cx + e, yt + 34, "e", size=18, ext=yt + 6)
        if i == 1:
            f.arrow(p.cx - 7, yt - 57, p.cx - 7, yt - 5, "slate", 4.2); f.arrow(p.cx + 7, yt - 5, p.cx + 7, yt - 57, "red", 4.2); f.t(p.cx - 7, yt - 74, "N", 18, "slate", True); f.t(p.cx + 9, yt - 74, "N", 18, "red", True)
            f.t(p.cx - 24, yt - 32, "足しても 0", 15.5, "slate", a="r"); f.t(p.cx, 316, "赤と橙の組が、回そうとする", 15.5, "slate")
        if i == 2: f.load(p.cx, yt, 74, "N", "slate"); f.moment(p.cx, yt - 8, 50, True, None, "red", span=106, start=-142); f.t(p.cx + 48, yt - 40, "M ＝ N × e", 17, "red", True, "l", maxw=94)
        if i != 1: f.t(p.cx, 316, "柱を横から見た図" if i == 0 else "①と同じはたらき", 15.5, "slate")
    F.append(f)


def plan(f, cx, cy, h, b, s, dims=True, lb="", lh="", ld=None, e=0):
    """断面（真上から見た図）。h 横・b 縦。s = px/mm"""
    f.rect(cx - h * s / 2, cy - b * s / 2, h * s, b * s, CONC, "slate", 2.4); f.line(cx, cy - b * s / 2 - 10, cx, cy + b * s / 2 + 8, "red", 1.5, "8 5")
    if dims: f.vdim(cx - h * s / 2 - 18, cy - b * s / 2, cy + b * s / 2, lb, side="l", ext=cx - h * s / 2 - 4); f.dim(cx - h * s / 2, cx + h * s / 2, cy + b * s / 2 + 26, lh, ext=cy + b * s / 2 + 5)


def f06():
    f = Fig("kao06_reidai", 398, "例題1　N ＝ 900 kN、M ＝ 90 kN・m を受ける、300 × 600 mm の柱です。", "左右方向に曲がるので、左右の寸法 600 mm が h になります。")
    a, b, c = f.panels(["柱が受ける力", "断面（真上から見る）", "断面の性能"], ["n", "n", "t"], [1, 1.25, 1.15])
    col(f, a.cx, 196, 288, 120); f.load(a.cx, 196, 74, "N = 900 kN"); f.moment(a.cx, 188, 50, True, None, "red", span=106, start=-142); f.t(a.cx + 50, 158, "M ＝ 90", 17, "red", True, "l"); f.t(a.cx + 50, 180, "kN・m", 17, "red", True, "l")
    s = 0.34; cx, cy = b.cx + 24, 172; plan(f, cx, cy, 600, 300, s, lb="b=300", lh="h=600"); f.t(cx, 288, "赤の破線：曲げの中心軸", 15.5, "red")
    f.t(c.cx, 100, "断面積（面の広さ）", 16.5, "slate"); f.eq(c.cx, 132, "A = bh = 180000\\,mm^2", 19); f.line(c.x0 + 22, 162, c.x1 - 22, 162, "line", 1.4)
    f.t(c.cx, 186, "断面係数（曲げへの強さ）", 16.5, "slate"); f.eq(c.cx, 226, "Z = \\frac{bh^2}{6}", 20); f.eq(c.cx, 276, "= 18000000\\,mm^3", 19); F.append(f)


def kekka(f, N, e, b, h, w, k, y=196, fmt="{:g}"):
    ps = f.panels(["軸力による N/A", "曲げによる M/Z", "合計の応力度"], ["n", "n", "t"], gap=44, divider=False)
    n, m = N / (b * h), N * e / (b * h ** 2 / 6); g = lambda s: ("＋" if s > 0 else "−" if s < 0 else "") + fmt.format(abs(s))
    for p, (sl, sr) in zip(ps, ((-n, -n), (m, -m), sig(N, e, b, h))): 
        small = 0 < abs(sl) < 2          # 左端の値が小さいときは、基準線の上に書く
        dist(f, p.cx, y, w, sl, sr, k, None if small else g(sl), g(sr), 20)
        if small: f.t(p.cx - w / 2, y - 16, g(sl), 20, "purple" if sl < 0 else "teald", True)
    pm(f, ps, y); return ps


def f07():
    f = Fig("kao07_kekka", 426, "例題1の答え：右端は圧縮 10 N/mm^2、左端はちょうど 0 です。", "数字の単位は N/mm^2。3つの図は同じ縮尺です。＋は引張、−は圧縮を表します。")
    ps = kekka(f, 900e3, 100, 300, 600, 180, 11)
    f.t(ps[0].cx, 298, "どこも同じ 5 の圧縮", 16.5, "slate"); f.t(ps[1].cx, 298, "端で最大、中心で 0", 16.5, "slate"); f.t(ps[2].cx - 42, 298, "左端は −5 ＋ 5 ＝ 0", 16.5, "teald", True); F.append(f)


def f08():
    f = Fig("kao08_zure", 508, "ずれ e が 100 mm を超えると、反対側の端に引張が生じます。", "N ＝ 900 kN、断面 300 × 600 mm のとき。数字の単位は N/mm^2、3つの図は同じ縮尺です。")
    ps = f.panels(["e ＝ 50 mm", "e ＝ 100 mm", "e ＝ 150 mm"], ["n", "t", "r"]); w = 192; s = w / 600; g = lambda v: ("＋" if v > 0 else "−" if v < 0 else "") + f"{abs(v):g}"
    for p, e, m, c in zip(ps, (50, 100, 150), ("全体が圧縮", "ちょうど境目", "左側に引張が出る"), ("navy", "teald", "red")):
        col(f, p.cx, 146, 200, w, base=False); f.load(p.cx + e * s, 146, 34, "N", size=17); f.dim(p.cx, p.cx + e * s, 170, "e", size=15.5)
        dist(f, p.cx, 252, w, *sig(900e3, e, 300, 600), 9, *[g(v) for v in sig(900e3, e, 300, 600)], 18); f.t(p.cx - 34, 402, m, 18, c, True)
    F.append(f)


def f09():
    f = Fig("kao09_naze", 416, "N/A と M/Z が等しくなるずれが、長方形では h/6 です。", "e がこれより小さければ端まで圧縮のまま、大きければ端に引張が残ります。")
    a, b = f.panels(["境目では、左端で打ち消し合う", "式で書くと"], ["n", "t"], [1.25, 1]); w, k = 170, 56
    x1, x2 = a.x0 + 128, a.x0 + 372
    dist(f, x1, 190, w, -1, -1, k); dist(f, x2, 190, w, 1, -1, k)
    f.arrow(x1 - w / 2 - 16, 190, x1 - w / 2 - 16, 246, "purple", 3, 10); f.eq(x1 - w / 2 - 20, 280, "\\frac{N}{A}", 19, "purple"); f.arrow(x2 - w / 2 - 16, 190, x2 - w / 2 - 16, 134, "teal", 3, 10); f.eq(x2 - w / 2 - 16, 104, "\\frac{M}{Z}", 19, "teal")
    f.t(x1, 104, "軸力の圧縮", 17, "purple", True); f.t(x2 + 34, 104, "曲げの引張と圧縮", 17, "navy", True, maxw=150); f.t((x1 + x2) / 2 + 18, 280, "左端の矢印の長さが同じ → 足すと 0", 16.5, "red", True)
    f.eq(b.cx, 112, "\\frac{N}{A} = \\frac{M}{Z} = \\frac{N\\,e}{Z}", 21); f.t(b.cx, 160, "両側を N で割り、Z を掛ける", 15.5, "slate"); f.eq(b.cx, 204, "e = \\frac{Z}{A} = \\frac{bh^2/6}{bh}", 21); f.eq(b.cx, 280, "e = \\frac{h}{6}", 25, "teal"); F.append(f)


KC = "#a9dccf"


def f10():
    f = Fig("kao10_kaku", 446, "緑の範囲が「断面の核」です。荷重がこの中なら、引張は生じません。", "断面を真上から見た図です。長方形ではひし形、円では直径が4分の1の円になります。")
    a, b = f.panels(["長方形の断面", "円形の断面"], ["n", "n"], [1.15, 1]); w, d = 264, 150; cx, cy = a.cx + 22, 194
    f.rect(cx - w / 2, cy - d / 2, w, d, CONC, "slate", 2.4); f.line(cx - w / 2, cy, cx + w / 2, cy, "slate", 1.1, "9 4 2 4"); f.line(cx, cy - d / 2, cx, cy + d / 2, "slate", 1.1, "9 4 2 4")
    f.poly([(cx - w / 6, cy), (cx, cy - d / 6), (cx + w / 6, cy), (cx, cy + d / 6)], KC, "teal", 2.6); f.circle(cx, cy, 3.5, "navy", None)
    f.dim(cx - w / 2, cx + w / 2, 324, "h", size=18, ext=274); f.dim(cx - w / 6, cx + w / 6, 294, "h/3", size=16, ext=cy + 6)
    f.vdim(cx - w / 2 - 44, cy - d / 2, cy + d / 2, "b", side="l", size=18, ext=cx - w / 2 - 4); span(f, cx - w / 2 - 16, cy - d / 6, cx - w / 2 - 16, cy + d / 6, cx - 4); f.t(cx - w / 2 + 8, cy - 14, "b/3", 16, "slate", a="l")
    f.t(cx + w / 2 - 44, cy - 50, "断面の核", 17, "teald", True); f.line(cx + w / 2 - 60, cy - 40, cx + 20, cy - 6, "teald", 1.5)
    R = 88; cx = b.cx; cy = 184; f.circle(cx, cy, R, CONC, "slate", 2.4); f.line(cx - R, cy, cx + R, cy, "slate", 1.1, "9 4 2 4"); f.line(cx, cy - R, cx, cy + R, "slate", 1.1, "9 4 2 4"); f.circle(cx, cy, R / 4, KC, "teal", 2.6); f.circle(cx, cy, 3.5, "navy", None)
    f.dim(cx - R, cx + R, 324, "直径 D", size=17, ext=cy + 4); span(f, cx - R / 4, 288, cx + R / 4, 288, cy + 8); f.t(cx + R / 4 + 14, 288, "D/4", 16, "slate", a="l"); F.append(f)


PT = (("P1", 1, 0, "teal"), ("P2", 0.5, 0.5, "teal"), ("P3", 1, 1, "red"))          # h方向・b方向のずれ（h/6・b/6 を 1 とする）


def f11():
    f = Fig("kao11_hishigata", 470, "2方向に同時にずれると、曲げの引張が2つ足されるので、範囲が狭くなります。", "P3 は横も縦も h/6・b/6 以内ですが、左下の角に引張が残ります。")
    a, b = f.panels(["荷重の位置（断面を真上から見る）", "左下の角の応力度（N/A を 1 とする）"], ["n", "n"]); w, d = 330, 192; cx, cy = a.cx + 8, 190
    f.rect(cx - w / 2, cy - d / 2, w, d, CONC, "slate", 2.4); f.rect(cx - w / 6, cy - d / 6, w / 3, d / 3, "none", "slate", 1.3, dash="4 4"); f.poly([(cx - w / 6, cy), (cx, cy - d / 6), (cx + w / 6, cy), (cx, cy + d / 6)], KC, "teal", 2.4); f.circle(cx, cy, 3.5, "navy", None)
    for n, u, v, c in PT:
        X, Y = cx + u * w / 6, cy - v * d / 6; f.circle(X, Y, 6.5, c, "white", 1.6)
    f.t(cx + w / 6 + 14, cy + 4, "P1", 17, "teald", True, "l"); f.t(cx + w / 6 + 14, cy - d / 6 - 4, "P3", 17, "red", True, "l"); f.t(cx + 18, cy - d / 6 - 14, "P2", 17, "teald", True); f.line(cx + 20, cy - d / 6 - 4, cx + w / 12 - 1, cy - d / 12 - 6, "teald", 1.3)
    f.circle(cx - w / 2, cy + d / 2, 8, "none", "red", 2.8); f.t(cx - w / 2 + 14, cy + d / 2 - 18, "調べる角", 16, "red", True, "l")
    f.dim(cx, cx + w / 6, 312, "h/6", size=16, ext=cy + 6); f.dim(cx - w / 2, cx + w / 2, 346, "h", size=17, ext=294); f.vdim(cx + w / 2 + 16, cy - d / 6, cy, "b/6", ext=cx + w / 6 + 40)
    y0, k = 214, 62; f.line(b.x0 + 34, y0, b.x1 - 8, y0, "navy", 2.4); f.t(b.x0 + 24, y0, "0", 17, "navy", True, "r")
    for (n, u, v, c), x, r in zip(PT, (b.x0 + 100, b.x0 + 238, b.x0 + 376), ("0（境目）", "0（境目）", "＋1（引張）")):
        f.rect(x - 38, y0, 26, k, F_N, "purple", 2); f.t(x - 25, y0 + k + 14, "−1", 15.5, "purple", True); y = y0 + k; top = y - (u + v) * k; f.arrow(x - 3, y, x - 3, top, "navy", 2, 9)
        for q, fl, nm in ((u, F_T, "h"), (v, "#9fd3c5", "b")):
            if q: f.rect(x + 8, y - q * k, 26, q * k, fl, "teal", 2); f.t(x + 42, y - q * k / 2, "＋" + f"{q:g}", 15.5, "teald", True, "l"); y -= q * k
        f.circle(x + 21, top, 6, "red" if c == "red" else "navy", "white", 1.6); f.t(x, 316, n, 18, "red" if c == "red" else "teald", True); f.t(x, 340, "合計 " + r, 16, "red" if c == "red" else "teald", True, maxw=134)
    f.rect(b.x0 + 40, 92, 15, 15, F_N, "purple", 1.6); f.t(b.x0 + 62, 99.5, "軸力", 15, "slate", a="l"); f.rect(b.x0 + 118, 92, 15, 15, F_T, "teal", 1.6); f.t(b.x0 + 140, 99.5, "h方向の曲げ", 15, "slate", a="l"); f.rect(b.x0 + 248, 92, 15, 15, "#9fd3c5", "teal", 1.6); f.t(b.x0 + 270, 99.5, "b方向の曲げ", 15, "slate", a="l"); f.circle(b.x0 + 384, 99.5, 6, "navy", "white", 1.6); f.t(b.x0 + 396, 99.5, "合計", 15, "slate", a="l"); f.t(b.x0 + 40, 146, "緑の棒は、−1 の高さから上へ積み上げる", 16, "navy", True, "l"); F.append(f)


def up(f, xl, xr, y, l, r, n=6):
    """地盤や下の石が押し返す圧力（底面へ向かう上向きの矢印）"""
    f.poly([(xl, y), (xl, y + l), (xr, y + r), (xr, y)], F_N, "purple", 2)
    for i in range(n + 1):
        h = l + (r - l) * i / n; x = xl + (xr - xl) * i / n
        if h > 12: f.arrow(x, y + h, x, y + 2, "purple", 1.8, 7.5)


def f12():
    f = Fig("kao12_tsukaimichi", 418, "引張を伝えられない継ぎ目や底面では、核の中に収まるかがまず問題になります。", "紫は下から押し返す圧力で、どれも核の中の状態です。圧力の大きさは別に確かめます。")
    a, b, c = f.panels(["石積み・煉瓦の柱", "独立基礎の底面", "擁壁の底面"]); yb = 262
    w = 144; hh = 34; e = w / 8          # 圧力の比 1−6/8 : 1＋6/8 ＝ 1:7
    for i in range(4): f.rect(a.cx - w / 2, yb - hh * (i + 1), w, hh, "#e6dfd3", "#7d7363", 2)
    f.line(a.cx, yb - 4 * hh - 12, a.cx, yb, "slate", 1.3, "9 4 2 4"); f.load(a.cx + e, yb - 4 * hh, 34, "N"); span(f, a.cx, yb - 3.5 * hh + 2, a.cx + e, yb - 3.5 * hh + 2, yb - 4 * hh + 2); f.t(a.cx + e + 12, yb - 3.5 * hh + 1, "e", 17, "slate", a="l"); up(f, a.cx - w / 2, a.cx + w / 2, yb + 3, 9, 63); f.leader(a.cx + w / 2 + 28, 176, a.cx + w / 2 - 2, yb - 2 * hh); f.t(a.cx + w / 2 + 42, 162, "継ぎ目", 16, "slate")
    w = 190; f.rect(b.cx - w / 2, yb - 34, w, 34, CONC, "slate", 2.2); f.rect(b.cx - 24, yb - 114, 48, 80, CONC, "slate", 2.2); f.load(b.cx, yb - 114, 56, "N"); f.moment(b.cx, yb - 118, 38, True, None, "red", span=104, start=-142); f.t(b.cx + 46, yb - 142, "M", 19, "red", True, "l"); up(f, b.cx - w / 2, b.cx + w / 2, yb + 3, 20, 58); f.t(b.cx, yb - 17, "基礎", 16, "slate"); f.t(b.cx, yb - 66, "柱", 16, "slate")
    w = 190; xl, xr = c.cx - w / 2, c.cx + w / 2; ys = yb - 160
    f.poly([(xl + 66, ys), (xr + 20, ys), (xr + 20, yb), (xr, yb), (xr, yb - 26), (xl + 66, yb - 26)], "#efe6d6"); f.poly([(xl, yb), (xl, yb - 26), (xl + 40, yb - 26), (xl + 46, ys), (xl + 66, ys), (xl + 66, yb - 26), (xr, yb - 26), (xr, yb)], CONC, "slate", 2.2)
    for i in range(3): L = 26 + 14 * i; y = ys + 46 + 36 * i; f.arrow(xl + 72 + L, y, xl + 70, y, "orange", 3, 10)
    f.t(xl + 34, ys + 70, "擁壁", 16, "slate", a="r"); f.t(xr + 12, ys + 22, "土が押す", 16, "orange", True, "r"); up(f, xl, xr, yb + 3, 58, 20); F.append(f)


def f13():
    f = Fig("kao13_jiban", 476, "核を外れたあとの分布は、引張に抵抗できるかどうかで変わります。", "荷重 N と底面の寸法を同じにして、e ＝ h/4 で比べた図です。数字は N/A の何倍かを表します。")
    a, b = f.panels(["引張に抵抗できる断面（鋼など）", "引張を伝えない底面（地盤・石積み）"], ["t", "r"]); w, k, y = 240, 48, 222
    for p, g in ((a, 0), (b, 1)):
        col(f, p.cx, 136, 184, w, base=False); f.load(p.cx + w / 4, 136, 38, "N"); f.dim(p.cx, p.cx + w / 4, 160, "h/4", size=15.5)
        if not g: dist(f, p.cx, y, w, 0.5, -2.5, k, None, "−2.5", 19); f.t(p.cx - w / 2 - 12, y - 14, "＋0.5", 19, "teald", True, "r"); f.t(p.cx - 48, y + 144, "左側が引っぱられたまま働く", 17, "teald", True)
        else:
            xl, xr = p.cx - w / 2, p.cx + w / 2; xc = xl + w / 4; mx = 8 / 3; f.poly([(xc, y), (xr, y + mx * k), (xr, y)], F_N, "purple", 2.4)
            for i in range(1, 9): x = xc + (xr - xc) * i / 9; f.line(x, y, x, y + mx * k * i / 9, "purple", 1, op=0.55)
            f.line(xc, y, xr, y, "navy", 3); f.line(xl, y, xc, y, "red", 3, "7 5"); f.t(xr, y + mx * k + 15, "約−2.67", 19, "purple", True); f.t(xl + 26, y + 20, "浮く", 17.5, "red", True); f.t(p.cx - 48, y + 144, "残った範囲だけで押し返す", 17, "red", True)
    F.append(f)


def f14():
    f = Fig("kao14_machigai", 520, "迷ったら「荷重がずれた側ほど強く押される」に立ち戻って確かめます。", "上の段の × が間違い、下の段の ○ が正しい例です。橙の矢印は荷重を表します。")
    ps = f.panels(["Z に入れる h の向き", "＋と−の付け方", "核の大きさ"]); s = 0.2; w = 150
    ys = (158, 330)
    for p in ps: f.line(p.x0 + 14, 252, p.x1 - 14, 252, "line", 1.3); f.cross(p.x0 + 24, 90); f.check(p.x0 + 24, 280)
    p = ps[0]
    for i, y in enumerate(ys):
        cx = p.cx + 6; f.rect(cx - 60, y - 34, 120, 60, CONC, "slate", 2.2); f.line(cx, y - 42, cx, y + 34, "red", 1.4, "7 5"); f.arrow(cx, y - 4, cx + 34, y - 4, "orange", 3, 9); f.circle(cx + 38, y - 4, 5, "orange", None)
        f.t(cx - 68, y - 4, "300", 15.5, "slate", a="r"); f.t(cx + 34, y + 42, "600", 15.5, "slate"); f.t(cx, y + 72, ("Z ＝ 600 × 300^2 ÷ 6", "Z ＝ 300 × 600^2 ÷ 6")[i], 18, ("red", "teald")[i], True)
    p = ps[1]
    for i, y in enumerate(ys):
        cx = p.cx + 6; xw = 130; sl, sr = sig(1, 1 / 12, 1, 1); f.rect(cx - xw / 2, y - 32, xw, 22, CONC, "slate", 2); f.load(cx + 30, y - 32, 28, None); dist(f, cx, y - 2, xw, *((sr, sl) if i == 0 else (sl, sr)), 28); f.t(cx, y + 72, ("荷重の反対側が大きい", "荷重の側が大きい")[i], 17, ("red", "teald")[i], True)
    p = ps[2]
    for i, y in enumerate(ys):
        cx = p.cx + 6; W_, H_ = 180, 74; q = (1 / 3, 1 / 6)[i]; f.rect(cx - W_ / 2, y - 48, W_, H_, CONC, "slate", 2.2); cy = y - 11
        f.poly([(cx - W_ * q, cy), (cx, cy - H_ * q), (cx + W_ * q, cy), (cx, cy + H_ * q)], ("#f3c9be", KC)[i], ("red", "teal")[i], 2.2); f.circle(cx, cy, 3.2, "navy", None); span(f, cx, y + 40, cx + W_ * q, y + 40, cy + 4); f.t(cx - 10, y + 40, ("h/3", "h/6")[i], 16, "slate", a="r"); f.t(cx, y + 72, ("中心から h/3 まで", "中心から h/6 まで")[i], 17, ("red", "teald")[i], True)
    F.append(f)


def f15():
    f = Fig("kao15_mondai", 386, "両端の応力度は、それぞれいくつでしょうか。引張は生じるでしょうか。", "N ＝ 800 kN の荷重が、中心から右へ 50 mm ずれています。", "o")
    a, b = f.panels(["横から見た図", "断面（真上から見た図）"], ["o", "o"]); s = 0.4
    cx = a.cx; col(f, cx, 178, 278, 400 * s); f.load(cx + 50 * s, 178, 52, "N = 800 kN"); span(f, cx, 204, cx + 50 * s, 204, 184); f.t(cx + 50 * s + 14, 226, "e = 50", 15.5, "slate")
    s = 0.38; cx = b.cx + 16; cy = 172; plan(f, cx, cy, 400, 400, s, lb="b=400", lh="h=400"); f.circle(cx, cy, 3.5, "navy", None); f.circle(cx + 50 * s, cy, 6, "orange", None); f.t(cx + 50 * s + 14, cy, "N", 18, "orange", True, "l"); F.append(f)


def f16():
    f = Fig("kao16_kaitou", 426, "右端は圧縮 8.75、左端は圧縮 1.25 N/mm^2。引張は生じません。", "数字の単位は N/mm^2。e ＝ 50 mm は h/6 ＝ 約 66.7 mm より小さいので、核の中です。")
    ps = kekka(f, 800e3, 50, 400, 400, 170, 12); f.t(ps[0].cx, 296, "800000 ÷ 160000", 16.5, "slate"); f.t(ps[1].cx, 296, "M ＝ 800 × 0.05 ＝ 40 kN・m", 16.5, "slate"); f.t(ps[2].cx - 44, 296, "全体が圧縮", 17, "teald", True); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13, f14, f15, f16): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
