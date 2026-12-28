# -*- coding: utf-8 -*-
"""アーチとケーブル構造 — 図版。形・M図・矢印の長さは計算値から描く"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from mech import Beam
from arch import para, circ, arch, catenary, length
F = []; LB = 40; SS = [(0, "pin"), (LB, "roller")]
P8 = para(LB, 8); P4 = para(LB, 4); P2 = para(LB, 2)
BEAM = Beam(LB, SS, [("w", 0, LB, 10, "w = 10 kN/m")]).solve()


class Axis:
    """曲線部材。x0〜x1 に長さ L を割り付け、縦横同じ縮尺で描く（sgn=1 アーチ / -1 ケーブル）"""
    def __init__(s, f, x0, x1, yb, L=LB, y=P8, sgn=1): s.f, s.x0, s.yb, s.L, s.y, s.g, s.s = f, x0, yb, L, y, sgn, (x1 - x0) / L; s.x1 = x1
    def P(s, x): return (s.x0 + s.s * x, s.yb - s.g * s.s * s.y(x))
    def pts(s, a=0, b=None, n=80): b = s.L if b is None else b; return [s.P(a + (b - a) * i / n) for i in range(n + 1)]
    def draw(s, w=7, c="navy", a=0, b=None, dash=None): s.f.curve(s.pts(a, b), c, w, dash); return s
    def pins(s, right="pin", hinge=True, sc=1.0):
        s.f.support("pin", *s.P(0)[:1], s.yb + 3, s=sc); s.f.support(right, s.P(s.L)[0], s.yb + 3, s=sc)
        if hinge: s.f.node(*s.P(s.L / 2), 5.5)
        return s
    def walls(s, h=52):
        s.f.hatch(s.x0, s.yb, h, side="l"); s.f.hatch(s.x1, s.yb, h, side="r"); return s
    def on(s, h=30, a=0, b=None, n=9, w=2.4):
        """曲線に沿う等分布荷重（鉛直の厚さ一定＝水平距離1mあたり一定）"""
        b = s.L if b is None else b; g = 6; top = [(x, y - g - h) for x, y in s.pts(a, b, 40)]; low = [(x, y - g) for x, y in s.pts(a, b, 40)]
        s.f.poly(top + low[::-1], "#fbeee2"); s.f.curve(top, "orange", 2.8)
        for i in range(n + 1): x, y = s.P(a + (b - a) * i / n); s.f.arrow(x, y - g - h, x, y - g, "orange", w, 8.5)
        return s
    def mdiag(s, xs, M, k):
        """M図：曲線に直角に、引張側へ（＋＝アーチの内側）"""
        tip = []
        for x, m in zip(xs, M):
            e = 1e-4 * s.L; (xa, ya), (xb, yb) = s.P(max(0, x - e)), s.P(min(s.L, x + e)); l = math.hypot(xb - xa, yb - ya); X, Y = s.P(x); tip.append((X - (yb - ya) / l * m * k, Y + (xb - xa) / l * m * k))
        s.f.poly(tip + [s.P(x) for x in reversed(xs)], F_M, None); s.f.curve(tip, "red", 2.6); return tip


def f01():
    f = Fig("arc01_toha", 404, "アーチは圧縮、ケーブルは引張で荷重を運びます。", "同じ荷重なら、2つの形は上下をひっくり返した関係になります。")
    a, b = f.panels(["アーチ：上にふくらむ", "ケーブル：下に垂れる"], ["n", "n"])
    A = Axis(f, a.x0 + 80, a.x1 - 80, 216); f.udl(A.x0, A.x1, A.P(20)[1] - 6, 26, "荷重"); A.draw().pins(hinge=False)
    B = Axis(f, b.x0 + 80, b.x1 - 80, 156, sgn=-1); B.walls().on(26, a=1.6, b=38.4); B.draw(4.5); f.t(b.cx, 134, "荷重", 18, "orange", True)
    for p, s in ((a, 1), (b, 0)):
        y = 284; x0, x1 = p.x0 + 104, p.x0 + 176; f.rect(x0, y - (9 if s else 4), x1 - x0, 18 if s else 8, F_N, "purple", 2.2)
        if s: f.arrow(x0 - 46, y, x0 - 6, y, "purple", 4.4); f.arrow(x1 + 46, y, x1 + 6, y, "purple", 4.4)
        else: f.arrow(x0 - 4, y, x0 - 46, y, "purple", 4.4); f.arrow(x1 + 4, y, x1 + 46, y, "purple", 4.4)
        f.t(p.x0 + 240, y - 12, "押し縮める力" if s else "引き伸ばす力", 16, "slate", a="l"); f.t(p.x0 + 240, y + 13, "＝ 圧縮力" if s else "＝ 引張力", 19, "purple", True, "l")
    F.append(f)


def f02():
    f = Fig("arc02_kurabe", 462, "両脚が開かない放物線のアーチなら、2000 kN・m の曲げがほぼ 0 になります。", "どちらもスパン 40 m、荷重 10 kN/m。M図は同じ縮尺です。支点が横に動かないことが条件です。")
    a, b = f.panels(["まっすぐな梁", "アーチ（高さ 8 m）"], ["r", "t"]); k = 0.036
    X0, X1 = a.x0 + 60, a.x1 - 60; f.beam_load(BEAM, X0, X1, 176, w_h=28); f.beam_diag(BEAM, X0, X1, 262, 1, "M", labels=None, name=False, scale=k); f.t(a.x0 + 30, 262, "M図", 17, "red", True); f.t(a.cx, 352, "2000 kN・m", 20, "red", True)
    A = Axis(f, b.x0 + 60, b.x1 - 60, 196); f.udl(A.x0, A.x1, A.P(20)[1] - 6, 26, "w = 10 kN/m"); A.draw().pins()
    r, xs, M = arch(LB, P8, 10); D = Axis(f, b.x0 + 60, b.x1 - 60, 322); D.mdiag(xs, M, k); D.draw(3); f.t(b.x0 + 30, 322, "M図", 17, "red", True); f.t(b.cx, 296, "ほぼ 0", 20, "teald", True); f.t(b.cx, 352, "圧縮力だけで支える", 18, "purple", True); F.append(f)


def f03():
    f = Fig("arc03_thrust", 408, "スラストは外向き、水平反力は内向き。大きさは同じで、向きが反対です。", "どちらも横向きの力だけを描いています。縦の力は省略しました。")
    a, b = f.panels(["スラスト：アーチが支点を押す力", "水平反力：支点がアーチを押し返す力"], ["n", "t"]); y = 208
    for p, s in ((a, 1), (b, 0)):
        A = Axis(f, p.x0 + 112, p.x1 - 112, y); f.udl(A.x0, A.x1, A.P(20)[1] - 6, 24, "荷重")
        for x, d in ((A.x0, -1), (A.x1, 1)): f.poly([(x - 34 * d, y + 5), (x + 40 * d, y + 5), (x + 48 * d, y + 46), (x - 42 * d, y + 46)], CONC, "slate", 1.8)
        f.line(p.x0 + 14, y + 46, p.x1 - 14, y + 46, "slate", 1.8); A.draw(7, "navy" if not s else "#9db0c3")
        for x, d, an in ((A.x0, -1, "l"), (A.x1, 1, "r")):
            if s: f.arrow(x + d * 10, y - 8, x + d * 76, y - 8, "purple", 5.4, 15)
            else: f.arrow(x + d * 76, y - 8, x + d * 10, y - 8, "teal", 5.4, 15)
            f.t(p.x0 + 12 if d < 0 else p.x1 - 12, y - 36, "スラスト" if s else "反力 H", 17, "purple" if s else "teald", True, an)
        f.t(p.cx, 280, "支点は、外へ開かれそうになる" if s else "支点は、内向きに踏ん張る", 18, "purple" if s else "teald", True); f.t(p.cx, 306, "矢印は「支点が受ける力」" if s else "矢印は「アーチが受ける力」", 16, "slate")
    F.append(f)


def f04():
    f = Fig("arc04_hanbun", 448, "頂部のまわりの回転のつり合いから、H ＝ 2000 ÷ 8 ＝ 250 kN と求まります。", "頂部のピンでは曲げが 0。切り口に残るのは、横向きの力 H だけです。")
    a, b = f.panels(["頂部で切って、左半分を取り出す", "頂部まわりのつり合い"], ["n", "t"], [1.42, 1])
    yb = 270; A = Axis(f, a.x0 + 104, a.x0 + 104 + 560, yb); cx, cy = A.P(20); mx = A.P(10)[0]
    f.rect(A.x0, 112, cx - A.x0, 24, "#fbeee2"); f.line(A.x0, 112, cx, 112, "orange", 2.6); f.arrow(mx, 114, mx, A.P(10)[1] - 6, "orange", 4.8); f.t(mx, 92, "10 × 20 ＝ 200 kN", 18, "orange", True)
    A.draw(7, b=20); f.arrow(A.x0 - 72, yb, A.x0 - 8, yb, "teal", 4.8); f.t(A.x0 - 42, yb - 20, "H", 20, "teald", True); f.arrow(A.x0, yb + 50, A.x0, yb + 8, "teal", 4.8); f.t(A.x0 - 12, yb + 38, "200 kN", 18, "teald", True, "r")
    f.arrow(cx + 72, cy, cx + 10, cy, "purple", 4.8); f.t(cx + 68, cy - 20, "H", 20, "purple", True); f.circle(cx, cy, 13, "none", "red", 2.4); f.t(cx + 16, 124, "頂部", 17, "red", True, "l")
    xv = cx + 100; f.line(A.x0 + 10, yb, xv + 8, yb, "slate", 1.2, "5 5"); f.line(cx + 78, cy, xv + 8, cy, "slate", 1.2); f.vdim(xv, cy, yb, "8 m", side="l"); f.dim(A.x0, mx, 346, "10 m", ext=334); f.dim(mx, cx, 346, "10 m", ext=334); f.line(mx, A.P(10)[1] + 8, mx, 334, "slate", 1.1, "4 5")
    f.t(b.cx, 90, "右回り ＝ 左回り", 17, "slate"); f.eq(b.cx, 124, "200 \\times 20 = 200 \\times 10 + H \\times 8", 19.5); f.eq(b.cx, 160, "4000 = 2000 + 8H", 19.5); f.eq(b.cx, 212, "H = \\frac{2000}{8} = 250\\,kN", 22, "teal"); f.line(b.x0 + 20, 254, b.x1 - 20, 254, "line", 1.4)
    f.t(b.cx, 280, "2000 は単純梁の中央の M と同じ", 16.5, "slate", maxw=b.w - 8); f.eq(b.cx, 324, "H = \\frac{wL^2}{8} \\div f = \\frac{wL^2}{8f}", 21, "teal"); F.append(f)


def f05():
    f = Fig("arc05_keshiau", 470, "荷重による曲げを、水平反力 H による逆向きの曲げが打ち消します。", "左と中央は、頂部のピンを固めたアーチで考えています。中央以外の位置でも、足すとちょうど 0 です。")
    ps = f.panels(["荷重だけ", "水平反力 H だけ", "両方が同時にはたらく"], ["n", "n", "t"], gap=40, divider=False); k = 0.027
    _, xs, M1 = arch(LB, P8, 10, crown=False, sup=("pin", "roller")); _, _, M2 = arch(LB, P8, 0, crown=False, sup=("pin", "roller"), fxB=-250)
    for i, (p, M) in enumerate(zip(ps, (M1, M2, [u + v for u, v in zip(M1, M2)]))):
        A = Axis(f, p.x0 + 52, p.x1 - 52, 178)
        if i != 1: f.udl(A.x0, A.x1, A.P(20)[1] - 5, 22, "10 kN/m", size=16)
        A.draw(6).pins("roller" if i < 2 else "pin", hinge=i == 2, sc=0.85)
        if i > 0:
            for x, d, an in ((A.x0, -1, 1), (A.x1, 1, 1)): f.arrow(x + d * 44, 178, x + d * 10, 178, "teal", 4.2, 12)
            f.t(p.cx, 178 if i == 1 else 184, "H ＝ 250 kN", 16, "teald", True)
        y0 = 280; X = lambda x: A.x0 + A.s * x; pts = [(X(x), y0 + m * k) for x, m in zip(xs, M)]
        if i < 2: f.poly(pts, F_M, None); f.curve(pts, "red", 2.6)
        f.line(A.x0, y0, A.x1, y0, "navy", 2.6)
        if i == 0: f.t(p.cx, y0 + 74, "2000 kN・m", 17.5, "red", True); f.t(p.cx, y0 + 98, "内側が引張", 15.5, "slate")
        if i == 1: f.t(p.cx, y0 + 18, "250 × 8 ＝ 2000 kN・m", 17, "red", True); f.t(p.cx, y0 + 44, "外側が引張", 15.5, "slate")
        if i == 2: f.t(p.cx, y0 + 24, "曲げ ＝ 0", 19, "teald", True); f.t(p.cx, y0 + 52, "圧縮力だけが残る", 16, "slate")
    f.t(ps[0].x0 + 22, 280, "M図", 16.5, "red", True); f.t((ps[0].x1 + ps[1].x0) / 2, 254, "＋", 28, "navy", True); f.t((ps[1].x1 + ps[2].x0) / 2, 254, "＝", 28, "navy", True); F.append(f)


def f06():
    f = Fig("arc06_takasa", 392, "高さを半分にすると、水平反力 H もスラストも2倍になります。", "スパン 40 m、荷重 10 kN/m。矢印は水平反力 H で、長さを大きさに合わせています。")
    for p, y, h, H in zip(f.panels(["高さ f ＝ 8 m", "高さ f ＝ 4 m（低いアーチ）"], ["t", "r"]), (P8, P4), (8, 4), (250, 500)):
        A = Axis(f, p.x0 + 98, p.x1 - 98, 206, y=y); f.udl(A.x0, A.x1, A.P(20)[1] - 6, 26, "10 kN/m"); f.vdim(p.cx, A.P(20)[1] + 4, 206, f"{h} m"); f.line(A.x0 + 16, 206, A.x1 - 16, 206, "slate", 1.2, "5 5"); A.draw().pins(hinge=False)
        for x, d in ((A.x0, -1), (A.x1, 1)): L = H * 0.15; f.arrow(x + d * (10 + L), 206, x + d * 10, 206, "teal", 5, 14)
        for x, an in ((p.x0 + 14, "l"), (p.x1 - 14, "r")): f.t(x, 178, f"{H} kN", 18, "teald", True, an)
        f.eq(p.cx, 274, f"H = \\frac{{10 \\times 40^2}}{{8 \\times {h}}} = {H}\\,kN", 21, "teal")
    F.append(f)


def f07():
    f = Fig("arc07_jikuryoku", 444, "曲げが出ないアーチなら、縦の力と横の力を合わせたものが支点の軸力です。", "合わせた力の傾きが、支点でのアーチの傾きと一致するためです。力の三角形は同じ縮尺です。")
    k = 0.45
    for p, y, h, H, N in zip(f.panels(["高さ f ＝ 8 m", "高さ f ＝ 4 m（低いアーチ）"], ["t", "r"]), (P8, P4), (8, 4), (250, 500), (320, 539)):
        ox, oy = p.x0 + 270, 184; s = 13; pts = [(ox + s * x * 0.5 / 1, oy - s * y(x * 0.5)) for x in [i / 4 for i in range(0, 81)]]
        f.curve(pts, "navy", 8); f.t(pts[-1][0] - 6, pts[-1][1] + 34, "アーチ", 17, "navy", True); a, b = ox - H * k, oy + 200 * k
        f.arrow(a, b, ox - 1, b, "teal", 4.4); f.arrow(ox, b + 2, ox, oy + 7, "teal", 4.4); d = math.hypot(H, 200); f.arrow(a, b, ox - 9 * H / d, oy + 9 * 200 / d, "purple", 5.4, 15); f.circle(ox, oy, 5, "white", "navy", 2.6)
        f.t(ox + 14, (oy + b) / 2, "V ＝ 200 kN", 17, "teald", True, "l"); f.t((a + ox) / 2, b + 20, f"H ＝ {H} kN", 17, "teald", True); f.t((a + ox) / 2 - 22, (oy + b) / 2 - 22, f"約{N} kN", 18.5, "purple", True, "r")
        f.eq(p.cx, 330, f"N = \\sqrt{{{H}^2 + 200^2}} \\approx {N}\\,kN", 20, "purple")
    F.append(f)


def f08():
    f = Fig("arc08_ukekata", 422, "スラストの受け方は、踏ん張る・結ぶ・打ち消し合うの3つです。", "タイ材とは、両脚を結んで引張力を受ける部材のことです。")
    a, b, c = f.panels(["基礎で踏ん張る", "タイ材で結ぶ", "隣のアーチで打ち消す"]); y = 204
    A = Axis(f, a.x0 + 74, a.x1 - 74, y); f.rect(a.x0 + 6, y + 14, a.w - 12, 62, "#efe6d6"); f.line(a.x0 + 6, y + 14, a.x1 - 6, y + 14, "#8a6a3a", 2)
    for x, d in ((A.x0, -1), (A.x1, 1)): f.poly([(x - d * 24, y + 4), (x + d * 22, y + 4), (x + d * 30, y + 60), (x - d * 32, y + 60)], CONC, "slate", 2); f.arrow(x + d * 6, y - 8, x + d * 58, y - 8, "purple", 4.6, 13)
    A.draw(7); f.t(A.x0 + 2, y + 34, "基礎", 16, "navy", True); f.t(A.x1 - 2, y + 34, "基礎", 16, "navy", True); f.t(a.cx, y + 34, "地盤", 16, "#6d4f22"); f.t(a.x0 + 6, y - 34, "スラスト", 16, "purple", True, "l"); f.t(a.cx, 304, "地盤と基礎が押し返す", 17, "navy", True)
    B = Axis(f, b.x0 + 62, b.x1 - 62, y); B.draw(7); f.line(B.x0, y, B.x1, y, "purple", 4); B.pins("roller", hinge=False); m = b.cx
    f.rect(m - 24, y - 5, 48, 10, F_N, "purple", 2); f.arrow(m - 10, y - 15, m - 46, y - 15, "purple", 3.6, 11); f.arrow(m + 10, y - 15, m + 46, y - 15, "purple", 3.6, 11); f.t(m, y + 20, "タイ材（引張）", 17, "purple", True); f.t(b.cx, 268, "引張力 ＝ H", 16.5, "slate"); f.t(b.cx, 304, "鉛直荷重では、支点に横の力が残らない", 17, "navy", True, maxw=b.w - 2)
    x0 = c.x0 + 38; st = (c.w - 76) / 3
    for i in range(3): Axis(f, x0 + i * st, x0 + (i + 1) * st, y - 8).draw(6)
    for i in range(4): x = x0 + i * st; f.rect(x - 8, y - 5, 16, 62, CONC, "slate", 1.8)
    f.hatch(c.cx, y + 58, c.w - 30)
    for i in (1, 2):
        x = x0 + i * st; f.arrow(x - 34, y - 58, x - 4, y - 58, "purple", 3.6, 10); f.arrow(x + 34, y - 58, x + 4, y - 58, "purple", 3.6, 10); f.line(x, y - 50, x, y - 16, "purple", 1.3, "3 4")
    for x, d in ((x0, -1), (x0 + 3 * st, 1)): f.arrow(x + d * 2, y - 14, x + d * 34, y - 14, "purple", 4.4, 12)
    f.t(c.cx, y - 82, "左右から同じ力で押す", 16, "purple", True); f.t(c.cx, 304, "残るのは両端のスラストだけ", 17, "navy", True); F.append(f)


def f09():
    f = Fig("arc09_katachi", 434, "曲げが 0 になるのは、荷重の分布とアーチの形が合っているときだけです。", "高さ 8 m の3ヒンジアーチ。M図は同じ縮尺で、引張側に描いています。")
    k = 0.2
    for p, y, wr, (s1, c1, s2) in zip(f.panels(["全体に載る・放物線", "左半分だけに載る・放物線", "全体に載る・円弧"], ["t", "r", "o"]), (P8, P8, circ(LB, 8)), (10, 0, 10), (("曲げ 0", "teald", "荷重と形が合っている"), ("最大 250 kN・m", "red", "載った側は内側が引張"), ("最大 約80 kN・m", "red", "外側が引張"))):
        r, xs, M = arch(LB, y, 10, wr); X0, X1 = p.x0 + 30, p.x1 - 30; T = Axis(f, X0, X1, 158, y=y); yt = T.P(20)[1] - 6
        f.udl(X0, X1 if wr else p.cx, yt, 20, "10 kN/m", size=16); T.draw(5.5).pins(sc=0.75)
        A = Axis(f, X0, X1, 272, y=y); A.mdiag(xs, M, k); A.draw(3); f.node(*A.P(20), 4.5)
        f.t(p.cx, 309, s1, 18.5, c1, True); f.t(p.cx, 336, s2, 16, "slate")
    F.append(f)


def f10():
    f = Fig("arc10_cable", 404, "ケーブルは、曲げが 0 になる形に自分から変わります。", "3つともサグ（たるみの深さ）はスパンの5分の1。形は計算値から描いています。")
    a, b, c = f.panels(["等分布荷重 → 放物線", "集中荷重 → 折れ線", "自重だけ → 懸垂線"])
    A = Axis(f, a.x0 + 42, a.x1 - 42, 160, sgn=-1); A.walls(44).on(28, a=1.8, b=38.2, n=8); A.draw(4.5); f.t(a.cx, 144, "w", 19, "orange", True)
    two = Beam(LB, SS, [("P", 12, 20), ("P", 28, 20)]).solve(); mx = two.at("M", 12); B = Axis(f, b.x0 + 42, b.x1 - 42, 160, y=lambda x: two.at("M", x) / mx * 8, sgn=-1); B.walls(44); f.curve([B.P(x) for x in (0, 12, 28, 40)], "navy", 4.5)
    for x in (12, 28): X, Y = B.P(x); f.load(X, Y, 44, "P"); f.circle(X, Y, 4.5, "navy", None)
    d, q = catenary(LB, 8); C = Axis(f, c.x0 + 42, c.x1 - 42, 160, y=d, sgn=-1); C.walls(44); C.draw(4.5); S = length(d, 20)
    for i in range(-4, 5): x = 20 + q * math.asinh(i * S / 4.5 / q); X, Y = C.P(x); f.arrow(X, Y + 5, X, Y + 33, "orange", 2.4, 8.5)      # ケーブルに沿って等間隔
    f.t(a.cx, 262, "水平 1 m あたりの重さが同じ", 16, "slate"); f.t(a.cx, 292, "吊橋の床を吊るケーブル", 16.5, "navy", True); f.t(b.cx, 262, "荷重の間はまっすぐ", 16, "slate"); f.t(b.cx, 292, "おもりを2つ下げたひも", 16.5, "navy", True); f.t(c.cx, 262, "長さ 1 m あたりの重さが同じ", 16, "slate"); f.t(c.cx, 292, "電線・鎖", 16.5, "navy", True); F.append(f)


def f11():
    f = Fig("arc11_sag", 460, "サグを半分にすると、水平方向の張力は2倍になります。", "スパン 40 m、荷重 10 kN/m。サグ 8 m の 250 kN は、高さ 8 m のアーチの H と同じ値です。")
    a, b = f.panels(["サグと、支点が引っ張る力 H", "サグを小さくしていくと"], ["n", "r"], [1.3, 1])
    for i, (y, h, H, c) in enumerate(((P8, 8, 250, "teal"), (P4, 4, 500, "teal"), (P2, 2, 1000, "teal"))):
        yy = 116 + i * 94; X0, X1 = a.x0 + 156, a.x1 - 156; A = Axis(f, X0, X1, yy, y=y, sgn=-1); f.line(X0 + 6, yy, X1 - 6, yy, "slate", 1.2, "5 5"); A.draw(4.5); L = H * 0.085
        for x, d in ((X0, -1), (X1, 1)): f.circle(x, yy, 5, "navy", None); f.arrow(x + d * 7, yy, x + d * (7 + L), yy, c, 4.6, 13)
        f.t(a.x0 + 14, yy + 32, f"サグ {h} m", 17, "navy", True, "l"); f.t(a.x1 - 14, yy + 32, f"{H} kN", 18, "teald", True, "r")
    gx, gy, sx, sy = b.x0 + 68, 336, 33, 0.21; X = lambda s: gx + s * sx; Y = lambda H: gy - H * sy
    f.arrow(gx, gy, gx + 318, gy, "slate", 1.8, 10); f.arrow(gx, gy, gx, 92, "slate", 1.8, 10); f.t(gx + 12, 84, "H（kN）", 16, "slate", a="l"); f.t(X(6), gy + 18, "サグ（m）", 16, "slate")
    f.curve([(X(s), Y(2000 / s)) for s in [1.75 + i * 0.05 for i in range(145)]], "red", 3)
    for s, H, dx, dy in ((2, 1000, 14, -2), (4, 500, 14, -10), (8, 250, 0, -20)):
        f.line(X(s), Y(H), X(s), gy, "slate", 1.2, "4 4"); f.circle(X(s), Y(H), 5, "red", None); f.t(X(s) + dx, Y(H) + dy, H, 17, "red", True, "l" if dx else "m"); f.t(X(s), gy + 18, s, 16, "slate")
    F.append(f)


def f12():
    f = Fig("arc12_doko", 556, "長い距離を柱なしで渡りたい場所で、アーチとケーブルが活躍します。", "紫の部分が、圧縮または引張で荷重を運ぶ主役の部材です。")
    T = f.panels(["アーチ：石橋", "アーチ：体育館の屋根", "アーチ：トンネル"], ["n"] * 3, bottom=238); U = f.panels(["ケーブル：吊橋", "ケーブル：斜張橋", "ケーブル：吊屋根"], ["t"] * 3, y=246, bottom=470)
    p = T[0]; s = 5.6; x0 = p.cx - 100; A = Axis(f, x0, x0 + 200, 208, L=40, y=circ(40, 13)); R = (400 + 169) / 26 * A.s; cy = A.P(20)[1] + R
    out = [(p.cx + (x - p.cx) * (R + 22) / R, cy + (y - cy) * (R + 22) / R) for x, y in A.pts()]; yt = min(q[1] for q in out) - 8
    f.poly([(p.x0 + 12, 208), (p.x0 + 12, yt), (p.x1 - 12, yt), (p.x1 - 12, 208)] + out[::-1], CONC, None); f.poly(A.pts() + out[::-1], F_N, "purple", 2.2); f.line(p.x0 + 12, yt, p.x1 - 12, yt, "navy", 4)
    for i in range(1, 14): j = round(80 * i / 14); f.line(*A.pts()[j], *out[j], "purple", 1.6)
    for q in (p.x0 + 30, p.x1 - 30): f.line(q - 18, 208, q + 18, 208, "slate", 2)
    f.t(p.cx, 196, "石は引張に弱い", 15.5, "slate")
    p = T[1]; A = Axis(f, p.x0 + 46, p.x1 - 46, 146, y=para(40, 8)); f.line(A.x0, 146, A.x1, 146, "purple", 2.6); A.draw(6, "purple")
    for x in (A.x0, A.x1): f.line(x, 148, x, 210, "navy", 7)
    f.hatch(p.cx, 211, p.w - 40); f.t(p.cx, 168, "両脚をタイ材で結ぶ例", 15.5, "slate")
    p = T[2]; f.rect(p.x0 + 12, 80, p.w - 24, 128, "#efe6d6"); arcp = [(p.cx + 58 * math.cos(math.radians(t)), 162 - 58 * math.sin(math.radians(t))) for t in range(-0, 181, 4)]; inn = [(p.cx + 48 * math.cos(math.radians(t)), 162 - 48 * math.sin(math.radians(t))) for t in range(0, 181, 4)]
    f.poly([(p.cx + 58, 208)] + arcp + [(p.cx - 58, 208), (p.cx - 48, 208)] + inn[::-1] + [(p.cx + 48, 208)], F_N, "purple", 2.2); f.poly([(p.cx + 47, 207)] + inn + [(p.cx - 47, 207)], "white"); f.line(p.x0 + 12, 208, p.x1 - 12, 208, "slate", 2)
    for t in (45, 90, 135): c, z = math.cos(math.radians(t)), math.sin(math.radians(t)); L = 22 if t == 90 else 34; f.arrow(p.cx + (62 + L) * c, 162 - (62 + L) * z, p.cx + 62 * c, 162 - 62 * z, "orange", 3.2, 10)
    f.t(p.cx - 104, 176, "土の圧力", 15.5, "orange", True)
    p = U[0]; xa, xb, yd = p.cx - 78, p.cx + 78, 416; f.rect(p.x0 + 4, yd + 34, p.w - 8, 5, "#dce7ef")
    A = Axis(f, xa, xb, 334, y=para(40, 17), sgn=-1); f.line(p.x0 + 14, yd, p.x1 - 14, yd, "navy", 6)
    for x in range(4, 40, 4): X, Y = A.P(x); f.line(X, Y, X, yd, "purple", 1.4)
    for x, e in ((xa, p.x0 + 24), (xb, p.x1 - 24)): f.line(x, 330, x, yd + 34, "navy", 8); f.line(x, 334, e, yd - 2, "purple", 3.6); f.rect(e - 14, yd - 2, 28, 24, CONC, "slate", 1.8)
    A.draw(4, "purple")
    p = U[1]; f.line(p.cx, 318, p.cx, 450, "navy", 9)
    for i in range(4):
        for d in (-1, 1): f.line(p.cx, 324 + i * 14, p.cx + d * (122 - i * 26), 414, "purple", 2.8)
    f.line(p.x0 + 12, 416, p.x1 - 12, 416, "navy", 6); f.rect(p.x0 + 4, 450, p.w - 8, 5, "#dce7ef")
    p = U[2]; xa, xb = p.cx - 82, p.cx + 82; A = Axis(f, xa, xb, 344, y=para(40, 6), sgn=-1); f.poly([(xa + 5, 350)] + [(x, y) for x, y in A.pts()] + [(xb - 5, 350)], "none")
    for x, e in ((xa, p.x0 + 18), (xb, p.x1 - 18)): f.line(x, 338, x, 444, "navy", 9); f.line(x, 344, e, 442, "purple", 3.6)
    A.draw(5, "purple"); f.hatch(p.cx, 445, p.w - 16); f.t(p.cx, 408, "柱のない大空間", 15.5, "slate"); F.append(f)


def f13():
    f = Fig("arc13_tashikame", 422, "軸力だけで支える形は、ゆがみ・支点の動き・端部の納まりを必ず確かめます。", "図の変形は大げさに描いています。灰色が元の形、橙の破線が変形後の形です。")
    ps = f.panels(["アーチの座屈", "支点の移動", "ケーブルの変形", "端部の定着"], ["r"] * 4, gap=16, size=19); G = "#b3c1ce"
    p = ps[0]; A = Axis(f, p.x0 + 26, p.x1 - 26, 210, y=para(40, 12)); f.udl(A.x0, A.x1, A.P(20)[1] - 12, 20); A.draw(5, G); Axis(f, A.x0, A.x1, 210, y=lambda x: P8(x) * 1.5 + 2.6 * math.sin(2 * math.pi * x / 40)).draw(3, "orange", dash="8 6"); A.pins(hinge=False, sc=0.75)
    p = ps[1]; A = Axis(f, p.x0 + 34, p.x1 - 34, 210, y=para(40, 12)); r, xs, _ = arch(40, para(40, 12), 0, crown=False, sup=("pin", "roller"), fxB=1); u = [r.disp_node[i] for i in range(81)]; m = 5 / u[80][0]; A.draw(5, G)
    f.curve([(A.x0 + A.s * (x + (a[0]) * m - 2.5), 210 - A.s * (para(40, 12)(x) + a[1] * m)) for x, a in zip(xs, u)], "orange", 3, "8 6"); A.pins(hinge=False, sc=0.75)
    for x, d in ((A.x0, -1), (A.x1, 1)): f.arrow(x + d * 2, 256, x + d * 30, 256, "slate", 2, 9)
    f.t(p.cx, 256, "支点が開く", 15.5, "slate", True); X, Y = A.P(20); f.arrow(X, Y, X, 210 - A.s * (12 + u[40][1] * m), "slate", 2, 8); f.t(X, Y - 20, "頂部が下がる", 15.5, "slate", True)
    p = ps[2]; Q = Beam(40, SS, [("w", 0, 40, 10)]).solve(); H8 = Beam(40, SS, [("w", 0, 40, 4), ("w", 0, 20, 16)]).solve(); S = length(para(40, 10), 40); lo, hi = 10., 5000.
    for _ in range(80):
        h = (lo + hi) / 2; q = lambda x: H8.at("M", x) / h
        if length(q, 40, 400) > S: lo = h
        else: hi = h
    A = Axis(f, p.x0 + 26, p.x1 - 26, 146, y=para(40, 10), sgn=-1); A.walls(40).draw(4, G); N = Axis(f, A.x0, A.x1, 146, y=q, sgn=-1); N.draw(3, "orange", dash="8 6"); 
    for x in (3, 7.5, 12, 16.5): X, _ = N.P(x); f.arrow(X, 104, X, 136, "orange", 2.8, 9)
    f.line(N.P(3)[0], 104, N.P(16.5)[0], 104, "orange", 2.8); f.t(N.P(9.75)[0], 90, "片寄った荷重", 15.5, "orange", True)
    p = ps[3]; f.poly([(p.cx - 86, 196), (p.cx + 8, 196), (p.cx + 8, 250), (p.cx - 86, 250)], CONC, "slate", 2.2); f.hatch(p.cx - 39, 251, 126); f.line(p.cx - 56, 226, p.cx + 74, 118, "navy", 5); a = math.atan2(-108, 130)
    f.poly([(p.cx - 56 + 16 * math.sin(a), 226 - 16 * math.cos(a)), (p.cx - 56 - 16 * math.sin(a), 226 + 16 * math.cos(a))], "none", "navy", 6); f.arrow(p.cx + 18, 144, p.cx + 58, 144 - 40 * 108 / 130, "purple", 4.2, 12); f.t(p.cx - 24, 138, "引張力", 16.5, "purple", True)
    for p, s, z in zip(ps, ("細いと急に形がゆがむ", "支点の動きも確かめる", "形がくずれ、風で揺れる", "引き抜けない納まりにする"), ("圧縮材だから座屈がある", "頂部にピンがないと曲げも生じる", "振動・吹き上げも確認", "張力をすべて受け止める")): f.t(p.cx, 288, s, 16.5, "navy", True, maxw=p.w - 4); f.t(p.cx, 315, z, 15, "slate", maxw=p.w - 4)
    F.append(f)


def f14():
    f = Fig("arc14_machigai", 460, "力の向き・アーチの高さ・ケーブルの役目の3つを、最後に見直します。")
    ps = f.panels(["スラストの向き", "アーチの高さ", "ケーブルの役目"])
    for p in ps: f.cross(p.x0 + 18, 86, 7); f.check(p.x0 + 18, 240, 9); f.line(p.x0 + 6, 220, p.x1 - 6, 220, "line", 1.3)
    p = ps[0]
    for y, d, s in ((158, -1, "スラストは内向き"), (312, 1, "スラストは外向き")):
        A = Axis(f, p.cx - 74, p.cx + 74, y); A.draw(6).pins(hinge=False, sc=0.75)
        for x, e in ((A.x0, -1), (A.x1, 1)): (f.arrow(x + e * 56, y, x + e * 14, y, "purple", 4.6, 13) if d < 0 else f.arrow(x + e * 14, y, x + e * 56, y, "purple", 4.6, 13))
        f.t(p.cx, y + 44, s, 16 if d < 0 else 16.5, "slate" if d < 0 else "teald", d > 0)
    f.t(p.cx, 382, "内向きなのは水平反力", 15.5, "slate")
    p = ps[1]
    for y, s, z in ((158, "低いほど支点が楽になる", 0), (312, "低いほど H は大きい", 1)):
        A = Axis(f, p.cx - 62, p.cx + 62, y, y=P4); A.draw(6).pins(hinge=False, sc=0.75); L = 58 if z else 14
        for x, e in ((A.x0, -1), (A.x1, 1)): f.arrow(x + e * (13 + L), y, x + e * 13, y, "teal", 4.6, 12)
        f.t(p.cx, y + 44, s, 16.5 if z else 16, "teald" if z else "slate", bool(z))
    f.t(p.cx, 382, "高さが半分なら H は2倍", 15.5, "slate")
    p = ps[2]
    y = 142; pts = [(p.cx - 60 + i * 1.5, y + 16 * math.sin(math.pi * i / 80) + 0 * i) for i in range(81)]; f.curve(pts, "navy", 4); f.line(p.cx - 60, y, p.cx + 60, y, "slate", 1.2, "5 5"); f.arrow(p.cx - 114, y, p.cx - 68, y, "red", 4.4, 12); f.arrow(p.cx + 114, y, p.cx + 68, y, "red", 4.4, 12); f.t(p.cx, 202, "押しても支えてくれる", 16, "slate")
    y = 296; f.line(p.cx - 60, y, p.cx + 60, y, "navy", 4); f.arrow(p.cx - 66, y, p.cx - 112, y, "purple", 4.4, 12); f.arrow(p.cx + 66, y, p.cx + 112, y, "purple", 4.4, 12); f.t(p.cx, 356, "受けられるのは引張だけ", 16.5, "teald", True); f.t(p.cx, 382, "押すとたるんで力を伝えない", 15.5, "slate"); F.append(f)


def f15():
    f = Fig("arc15_mondai", 360); f.panels("練習問題：H・V と、支点の軸力 N を求めよう", ["o"], bottom=360)
    A = Axis(f, 260, 680, 256, L=20, y=para(20, 5)); f.udl(260, 680, A.P(10)[1] - 8, 28, "6 kN/m"); f.vdim(470, A.P(10)[1] + 9, 254, "5 m"); f.line(280, 256, 660, 256, "slate", 1.2, "5 5"); A.draw(7.5).pins(); f.dim(260, 680, 340, "20 m", ext=330)
    for x, d, s in ((260, -1, "l"), (680, 1, "r")): f.hload(x + d * 8, 256, 44, "H", "teal", right=d < 0)
    for x, d, an in ((260, -1, "r"), (680, 1, "l")): f.react(x, 287, None, 34); f.t(x + d * 14, 312, "V", 18, "teald", True, an)
    F.append(f)


def f16():
    f = Fig("arc16_kaitou", 432, "H ＝ 60 kN、V ＝ 60 kN、支点の軸力 N は約 84.9 kN です。", "H と V が等しいので、支点でのアーチの傾きは 45 度になります。")
    a, b = f.panels(["水平反力 H と鉛直反力 V", "支点の軸力 N"], ["n", "t"], [1.35, 1]); s = 0.62
    A = Axis(f, a.x0 + 122, a.x1 - 122, 236, L=20, y=para(20, 5)); f.udl(A.x0, A.x1, A.P(10)[1] - 8, 26, "6 kN/m"); A.draw().pins()
    for x, d, an in ((A.x0, -1, "l"), (A.x1, 1, "r")): f.arrow(x + d * (14 + 60 * s), 236, x + d * 14, 236, "teal", 4.6, 13); f.t(a.x0 + 14 if d < 0 else a.x1 - 14, 210, "H ＝ 60 kN", 17, "teald", True, an); f.react(x, 268, "V ＝ 60 kN", 60 * s)
    f.eq(a.cx, 284, "H = \\frac{6 \\times 20^2}{8 \\times 5} = 60\\,kN", 20, "teal")
    k = 1.7; ox, oy = b.x0 + 236, 112; bx, by = ox - 60 * k, oy + 60 * k; f.arrow(bx, by, ox - 2, by, "teal", 4.4); f.arrow(ox, by + 2, ox, oy + 4, "teal", 4.4); f.arrow(bx, by, ox - 6, oy + 6, "purple", 5.4, 15)
    f.t(ox + 12, (oy + by) / 2, "V ＝ 60", 17, "teald", True, "l"); f.t((bx + ox) / 2, by + 20, "H ＝ 60", 17, "teald", True); f.t((bx + ox) / 2 - 16, (oy + by) / 2 - 18, "N", 21, "purple", True, "r"); f.eq(b.cx, 290, "N = \\sqrt{60^2 + 60^2} \\approx 84.9\\,kN", 20, "purple"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13, f14, f15, f16): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
