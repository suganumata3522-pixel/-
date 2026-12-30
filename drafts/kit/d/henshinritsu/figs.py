# -*- coding: utf-8 -*-
"""偏心率 — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *
F = []


class Fig(Fig):
    """数式の = と × の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("\\approx ", "≒").replace("×", "\\,×\\,").replace("=", "\\,=\\,").replace("≒", "\\,≒\\,"), *a, **k)


def calc(wx, wy, gx, gy):
    """壁の並びから偏心率まで。wx=[(y, K)] X方向に効く壁、wy=[(x, K)] Y方向に効く壁、(gx, gy)=重心"""
    Kx, Ky = sum(k for _, k in wx), sum(k for _, k in wy); ys, xs = sum(y * k for y, k in wx) / Kx, sum(x * k for x, k in wy) / Ky
    KR = sum(k * (y - ys) ** 2 for y, k in wx) + sum(k * (x - xs) ** 2 for x, k in wy); rx, ry = math.sqrt(KR / Kx), math.sqrt(KR / Ky)
    return dict(Kx=Kx, Ky=Ky, xs=xs, ys=ys, KR=KR, rx=rx, ry=ry, ey=gy - ys, ex=gx - xs, Rx=abs(gy - ys) / rx, Ry=abs(gx - xs) / ry)


BASE = ([(0, 30), (8, 10)], [(0, 20), (12, 20)], 6, 4)      # 例題
EVEN = ([(0, 20), (8, 20)], [(0, 20), (12, 20)], 6, 4)      # ずれのない例（図1の左）
FIX1 = ([(0, 30), (8, 20)], [(0, 20), (12, 20)], 6, 4)      # 方法1
INNER = ([(0, 30), (8, 10)], [(3, 20), (9, 20)], 6, 4)      # 左右の壁を内側へ
SHOP = ([(0, 40), (8, 8)], [(0, 10), (12, 10)], 6, 4)       # 店舗（図2）
QUIZ = ([(0, 40), (10, 10)], [(0, 25), (10, 25)], 5, 5)     # 練習問題
FL, ED = "#f4f7fa", "#9fb3c6"


def th(k, s): return max(3.0, k * s * 0.022)      # 壁の線の太さ（硬さに比例）


def floor(f, ox, oy, s, case, Lx=12, Ly=8, walls=True, dim_y=False, faint=()):
    """床の輪郭と壁。(ox, oy)=左下の角。戻り値 P(x, y)"""
    P = lambda x, y: (ox + s * x, oy - s * y); wx, wy = case[0], case[1]; f.rect(ox, oy - s * Ly, s * Lx, s * Ly, FL, ED, 1.8)
    if walls:
        for y, k in wx: t = th(k, s); a = P(Lx * 0.25, y); f.rect(a[0], a[1] - t / 2, s * Lx * 0.5, t, "navy")
        for x, k in wy:
            t = th(k, s); a = P(x, Ly * 0.75)
            if "wy" in faint: f.rect(a[0] - t / 2, a[1], t, s * Ly * 0.5, "#eef1f4", ED, 1.4, dash="4 3")
            else: f.rect(a[0] - t / 2, a[1], t, s * Ly * 0.5, "navy")
    return P


def gpt(f, p, r=7.5): f.circle(p[0], p[1], r, "orange", "white", 2)                       # 重心＝橙の丸
def spt(f, p, r=7.5): f.rect(p[0] - r, p[1] - r, 2 * r, 2 * r, "teal", "white", 2)        # 剛心＝緑の四角


def moved(f, P, case, mag, Lx=12, Ly=8, FF=400.0):
    """右向きの力 FF(kN) を重心にかけたときの床の動き（剛床・弾性）。mag=m/mm。戻り値 D(x, y)=動いた後の px"""
    c = calc(*case); u, t = FF / c["Kx"], FF * c["ey"] / c["KR"]; D = lambda x, y: P(x + mag * (u + t * (y - c["ys"])), y - mag * t * (x - c["xs"])); f.poly([D(0, 0), D(Lx, 0), D(Lx, Ly), D(0, Ly)], "none", "orange", 2.6, dash="8 6"); return D


def f01():
    f = Fig("hsk01_toha", 412, "重心と剛心がずれていると、地震のときに建物がねじれます。", "実線は揺れる前、橙の破線は揺れたときの床です。計算した動きを、250倍に大きく描いています。")
    a, b = f.panels(["重心と剛心が同じ位置 → 平行に動く", "重心と剛心がずれている → ねじれる"], ["t", "r"]); s = 16
    for p, case, cap in ((a, EVEN, "力が1本の線の上で押し合う"), (b, BASE, "力の線がずれるので、床が回る")):
        P = floor(f, p.x0 + 126, 262, s, case); c = calc(*case); G, S = P(6, 4), P(c["xs"], c["ys"]); moved(f, P, case, 0.25)
        f.arrow(S[0], S[1], p.x0 + 100, S[1], "teal", 4.4); f.arrow(G[0], G[1], p.x0 + 392, G[1], "orange", 4.4); f.t(p.x0 + 94, S[1], "抵抗する力", 16.5, "teald", True, "r"); f.t(p.x0 + 398, G[1], "地震力", 16.5, "#b24d0c", True, "l")
        if p is a: spt(f, S, 9.5); gpt(f, G, 5.5); f.t(G[0], G[1] - 24, "重心と剛心", 16.5, "navy", True)
        else: spt(f, S); gpt(f, G); f.t(G[0] - 14, G[1] - 12, "重心", 16.5, "#b24d0c", True, "r"); f.t(S[0] + 15, S[1] + 8, "剛心", 16.5, "teald", True, "l"); f.moment(S[0] + 20, S[1], 122, True, None, "red", 4, span=52, start=-114)
        f.t(p.cx, 308, cap, 17.5, "navy", True)
    F.append(f)


def f02():
    f = Fig("hsk02_mise", 410, "重心は重さの中心、剛心は硬さの中心です。", "壁が奥に寄ると、剛心も奥へ寄ります。左右に揺れると、ガラスの側が大きく動きます。")
    a, b, c = f.panels(["正面から見た店舗", "上から見た平面図", "左右に揺れたとき"], ["n", "n", "r"], [1, 1.04, 1.1]); s = 16
    x, y, w, h = a.x0 + 26, 236, 196, 92; ground(f, a.x0 + 8, a.x1 - 8, y); f.rect(x, y - h, w, h, "#f7f3ea", "navy", 2.2); f.rect(x, y - h, w, 22, ED, "navy", 2); f.t(x + w / 2, y - h + 11, "お店", 14.5, "white", True)
    f.rect(x + 8, y - h + 28, w - 16, h - 28, GLASS, "navy", 1.8); [f.line(x + 8 + (w - 16) * i / 6, y - h + 28, x + 8 + (w - 16) * i / 6, y, "navy", 1.4) for i in range(1, 6)]; person(f, x + w + 30, y - 1, 50); f.t(a.cx, 286, "道路側は全面ガラス", 17, "navy", True)
    k = calc(*SHOP)
    for p, ox in ((b, b.x0 + 54), (c, c.x0 + 34)):
        P = lambda u, v, ox=ox: (ox + s * u, 246 - s * v); f.rect(ox, 246 - 8 * s, 12 * s, 8 * s, FL, ED, 1.8); f.rect(ox, 246 - 7, 12 * s, 14, "navy"); [f.rect(P(u, 0)[0] - 4, P(0, 3)[1], 8, 3 * s, "navy") for u in (0, 12)]
        f.rect(ox, P(0, 8)[1] - 4, 12 * s, 8, GLASS, "blue", 1.6); [f.line(ox + 2 * s * i, P(0, 8)[1] - 4, ox + 2 * s * i, P(0, 8)[1] + 4, "blue", 1.2) for i in range(1, 6)]; G, S = P(6, 4), P(k["xs"], k["ys"])
        if p is b: spt(f, S); gpt(f, G); f.t(G[0] + 14, G[1], "重心", 17, "#b24d0c", True, "l"); f.t(S[0] + 14, S[1] - 2, "剛心", 17, "teald", True, "l"); f.t(P(6, 0)[0], 94, "ガラス（道路側）", 16.5, "blue", True); f.t(P(6, 0)[0], 272, "奥の壁", 16.5, "navy", True)
        else:
            D = moved(f, P, SHOP, 0.17, FF=480); q0, q1 = P(6, 8), D(6, 8); f.arrow(q0[0], 82, q1[0], 82, "red", 4, 11); f.t(q0[0] - 8, 82, "大きく動く", 16.5, "red", True, "r"); q0, q1 = P(6, 0), D(6, 0); f.arrow(q0[0], 272, q1[0], 272, "red", 4, 11); f.t(q0[0] - 8, 272, "少し動く", 16.5, "red", True, "r"); spt(f, S)
    f.arrow(c.cx - 64, 304, c.cx + 64, 304, "slate", 2.6, 10, both=True); f.t(c.cx + 72, 304, "揺れ", 16, "slate", a="l"); F.append(f)


def f03():
    f = Fig("hsk03_nagare", 366, "重心と剛心のずれを、ねじれにくさ（弾力半径）で割ると偏心率です。", "X方向とY方向の地震力について、それぞれ計算します。")
    ps = f.panels(["① 重心", "② 剛心", "③ 偏心距離", "④ 弾力半径", "⑤ 偏心率"], "nnnnt", gap=22, size=20, divider=False); s = 11; c = calc(*BASE)
    for i, p in enumerate(ps):
        if i < 4: P = floor(f, p.cx - 6 * s, 184, s, BASE, walls=i in (1, 3)); G, S = P(6, 4), P(6, c["ys"])
        if i == 0: [f.circle(*P(1 + 2 * u, 1 + 2 * v), 3.2, "#f0b48c", None) for u in range(6) for v in range(4)]; gpt(f, G)
        if i == 1: spt(f, S)
        if i == 2: f.line(P(2.4, 4)[0], G[1], P(9, 4)[0], G[1], "orange", 1.6, "5 4"); f.line(P(2.4, 0)[0], S[1], P(9, 0)[0], S[1], "teal", 1.6, "5 4"); f.arrow(P(8, 0)[0], G[1], P(8, 0)[0], S[1], "red", 2.6, 8, both=True); f.t(P(9.3, 0)[0], (G[1] + S[1]) / 2, "e", 20, "red", True, "l"); gpt(f, G); spt(f, S)
        if i == 3: [f.arrow(S[0] + dx * 9, S[1] + dy * 9, S[0] + dx * L, S[1] + dy * L, "purple", 2.4, 8) for dx, dy, L in ((-1, 0, 6 * s - 4), (1, 0, 6 * s - 4), (0, -1, 6 * s - 3))]; spt(f, S)
        if i == 4: f.eq(p.cx, 138, "R_e=\\frac{e}{r_e}", 29, "red")
        f.t(p.cx, 216, ("重さの中心", "硬さの中心", "2つのずれ e", "ねじれにくさ r_e", "0.15 と比べる")[i], 17.5, "navy" if i < 4 else "teald", True)
        f.t(p.cx, 244, ("重さの位置から", "壁の硬さと位置から", "力と直角の向き", "壁の硬さと距離から", "ずれの大きさの割合")[i], 15, "slate")
        if i < 4: f.arrow(p.x1 - 3, 140, p.x1 + 25, 140, "slate", 3, 10)
    F.append(f)


def f04():
    f = Fig("hsk04_heimen", 456, "横の力に4枚の壁で抵抗する、12 m × 8 m の平面を例にします。", "壁の線が太いほど、硬い壁です。水平剛性は、計算しやすいように決めた値です。")
    a, b = f.panels(["例題の平面（上から見た図）", "水平剛性 30 kN/mm とは"], ["o", "n"], [1.62, 1]); s = 25; P = floor(f, a.x0 + 150, 322, s, BASE); L, R = P(0, 0)[0], P(12, 0)[0]
    f.dim(L, R, 86, "12 m", ext=P(0, 8)[1] - 10); f.vdim(R + 34, P(0, 8)[1], P(0, 0)[1], "8 m", ext=R + 10); G = P(6, 4); gpt(f, G, 8.5); f.t(G[0], G[1] + 25, "重心（6, 4）", 17.5, "#b24d0c", True)
    f.t(G[0], P(0, 8)[1] + 22, "10 kN/mm", 17, "navy", True); f.t(G[0], P(0, 0)[1] - 26, "30 kN/mm", 17, "navy", True); f.t(L + 14, G[1] - 6, "20 kN/mm", 17, "navy", True, "l"); f.t(R - 14, G[1] - 6, "20 kN/mm", 17, "navy", True, "r")
    x, y = a.x0 + 40, 322; f.arrow(x, y, x + 54, y, "slate", 2.8, 10); f.arrow(x, y, x, y - 54, "slate", 2.8, 10); f.t(x + 66, y, "X", 18, "slate", True); f.t(x, y - 67, "Y", 18, "slate", True); f.t(x + 34, y + 26, "左下の角が（0, 0）", 14.5, "slate")
    x, y, w, h, d = b.cx - 66, 296, 110, 168, 30; f.rect(x, y - h, w, h, "none", "slate", 1.6, dash="6 5"); f.poly([(x, y), (x + d, y - h), (x + d + w, y - h), (x + w, y)], STEEL, "navy", 2.4); f.hatch(x + w / 2, y + 1, w + 50)
    f.hload(x + d, y - h + 12, 50, "30 kN", size=18, gap=3); f.line(x + w, y - h, x + w, y - h - 22, "slate", 1.3); f.line(x + w + d, y - h, x + w + d, y - h - 22, "slate", 1.3); f.arrow(x + w, y - h - 15, x + w + d, y - h - 15, "red", 3, 9); f.t(x + w + d + 8, y - h - 15, "1 mm", 18, "red", True, "l")
    f.t(b.cx, 330, "1 mm ずらすのに 30 kN かかる硬さ", 16.5, "navy", True, maxw=b.w - 10); f.t(b.cx, 354, "（壁を横から見た図）", 15, "slate"); F.append(f)


def f05():
    f = Fig("hsk05_goushin", 430, "剛心は、硬さで重みを付けた平均の位置です。硬い壁のほうへ寄ります。", "硬さをおもりに見立てると、つり合う点が剛心になります。")
    a, b = f.panels(["X方向に効く2枚の壁を、おもりに見立てる", "平面図での剛心"], ["n", "t"], [1.5, 1]); s = 46; x0, y = a.x0 + 92, 196; X = lambda v: x0 + s * v
    f.line(X(0) - 44, y, X(8) + 34, y, "navy", 7, cap="round"); weight(f, X(0), y - 4, "30", 84, 64, size=22); weight(f, X(8), y - 4, "10", 50, 38, size=20); f.poly([(X(2), y + 4), (X(2) - 20, y + 42), (X(2) + 20, y + 42)], "#cfeae3", "teal", 2.4)
    f.t(X(2) + 28, y + 28, "つり合う点 ＝ 剛心", 17.5, "teald", True, "l"); f.t(X(0) - 2, 98, "下の壁（y ＝ 0）", 16, "navy", True); f.t(X(8) - 14, 126, "上の壁（y ＝ 8 m）", 16, "navy", True)
    f.dim(X(0), X(2), y + 66, "2.0 m", ext=y + 48); f.dim(X(2), X(8), y + 66, "6.0 m", ext=y + 48); f.eq(a.cx, 312, "y=\\frac{30×0+10×8}{30+10}=\\frac{80}{40}=2.0\\,m", 21, "teal")
    q = 21; P = floor(f, b.cx - 6 * q + 14, 296, q, BASE); S = P(6, 2); G = P(6, 4); f.t(P(6, 0)[0], 318, "30", 17.5, "navy", True); f.t(P(6, 0)[0], P(0, 8)[1] - 16, "10", 17.5, "navy", True)
    spt(f, S, 8.5); gpt(f, G); f.t(G[0] + 14, G[1], "重心", 16.5, "#b24d0c", True, "l"); f.t(S[0] + 15, S[1], "剛心（6, 2）", 17, "teald", True, "l"); f.vdim(P(4, 0)[0], S[1], P(0, 0)[1] - 7, "2.0 m", side="l", ext=S[0] - 10); F.append(f)


def f06():
    f = Fig("hsk06_kyori", 440, "X方向の地震力には、直角の向き（Y方向）のずれを使います。", "左の図のずれは 2.0 m、右の図のずれは 0 です。右の向きでは、床は回りません。")
    a, b = f.panels(["X方向（左右）の地震力", "Y方向（前後）の地震力"], ["r", "t"]); s = 18
    P = floor(f, a.x0 + 128, 282, s, BASE); G, S = P(6, 4), P(6, 2); xr = P(12, 0)[0]; f.arrow(G[0], G[1], xr + 34, G[1], "orange", 4.6); f.arrow(S[0], S[1], P(0, 0)[0] - 30, S[1], "teal", 4.6); f.t(xr + 38, G[1], "地震力", 16.5, "#b24d0c", True, "l"); f.t(P(0, 0)[0] - 34, S[1], "抵抗する力", 16.5, "teald", True, "r")
    f.line(G[0] + 10, S[1], P(9.6, 0)[0], S[1], "teal", 1.5, "5 4"); f.arrow(P(8.9, 0)[0], G[1] + 3, P(8.9, 0)[0], S[1], "red", 3, 9, both=True); f.t(P(9.4, 0)[0], (G[1] + S[1]) / 2 + 1, "e", 22, "red", True, "l"); spt(f, S); gpt(f, G); f.t(G[0], G[1] - 21, "重心", 16.5, "#b24d0c", True); f.t(S[0], S[1] + 20, "剛心", 16.5, "teald", True)
    f.t(a.cx, 338, "Y方向のずれ e ＝ 4.0 − 2.0 ＝ 2.0 m", 18, "red", True)
    P = floor(f, b.cx - 6 * s, 276, s, BASE); G, S = P(6, 4), P(6, 2); f.arrow(G[0], G[1], G[0], P(0, 8)[1] - 34, "orange", 4.6); f.arrow(S[0], S[1], S[0], P(0, 0)[1] + 36, "teal", 4.6); f.t(G[0] + 12, P(0, 8)[1] - 26, "地震力", 16.5, "#b24d0c", True, "l"); f.t(S[0] + 13, P(0, 0)[1] + 25, "抵抗する力", 16.5, "teald", True, "l")
    f.line(G[0], G[1], S[0], S[1], "slate", 1.6, "4 3"); spt(f, S); gpt(f, G); f.t(G[0] + 15, G[1], "重心", 16.5, "#b24d0c", True, "l"); f.t(S[0] + 15, S[1], "剛心", 16.5, "teald", True, "l"); f.t(b.cx, 338, "X方向のずれ e ＝ 6.0 − 6.0 ＝ 0", 18, "teald", True); F.append(f)


def f07():
    f = Fig("hsk07_nejiri", 430, "ねじり剛性は「硬さ × 剛心からの距離の2乗」の合計です。", "剛心から遠い壁ほど、ねじれを止める働きが大きくなります。力と直角の向きの壁も数えます。")
    a, b = f.panels(["剛心から、それぞれの壁までの距離", "壁ごとの値（単位は kN/mm・m^2）"], ["n", "t"], [1, 1.12]); s = 25; P = floor(f, a.cx - 6 * s, 300, s, BASE); S = P(6, 2)
    for q, lab, dx, dy, al in ((P(0, 2), "6 m", 0, -16, "m"), (P(12, 2), "6 m", 0, -16, "m"), (P(6, 8), "6 m", 10, 0, "l"), (P(6, 0), "2 m", 10, 2, "l")):
        L = math.hypot(q[0] - S[0], q[1] - S[1]); ux, uy = (q[0] - S[0]) / L, (q[1] - S[1]) / L; t = 8; f.arrow(S[0] + ux * 9, S[1] + uy * 9, q[0] - ux * t, q[1] - uy * t, "purple", 3, 10); f.t((S[0] + q[0]) / 2 + dx, (S[1] + q[1]) / 2 + dy + (-5 if lab == "2 m" else 0), lab, 18, "purple", True, al)
    spt(f, S, 8.5); f.t(S[0] - 13, S[1] + 21, "剛心", 16.5, "teald", True, "r"); f.t(P(6, 0)[0], 323, "30", 18, "navy", True); f.t(P(6, 8)[0], P(0, 8)[1] - 16, "10", 18, "navy", True); f.t(P(0, 0)[0] - 13, P(0, 4)[1], "20", 18, "navy", True, "r"); f.t(P(12, 0)[0] + 13, P(0, 4)[1], "20", 18, "navy", True, "l")
    x0 = b.x0 + 176; k = 0.29
    for i, (n, q, v) in enumerate((("下の壁", "30 × 2^2", 120), ("上の壁", "10 × 6^2", 360), ("左の壁", "20 × 6^2", 720), ("右の壁", "20 × 6^2", 720))):
        y = 94 + i * 50; f.t(b.x0 + 8, y, n, 17, "navy", True, "l"); f.t(x0 - 12, y, q, 18, "purple", True, "r"); f.rect(x0, y - 15, v * k, 30, F_N, "purple", 2); f.t(x0 + v * k + 10, y, f"{v}", 18.5, "purple", True, "l")
    f.line(x0, 72, x0, 264, "navy", 2.2); f.t(b.cx, 306, "合計 ＝ 120 ＋ 360 ＋ 720 ＋ 720 ＝ 1,920", 19.5, "teald", True, maxw=b.w - 6); F.append(f)


def f08():
    f = Fig("hsk08_hankei", 470, "弾力半径は、ねじれにくさを長さに直した値です。", "左右の図は、X方向の硬さの合計も、ねじり剛性も同じです。右の図の距離が、弾力半径です。"); c = calc(*BASE); r = c["rx"]
    a, b = f.panels(["もとの4枚の壁", "X方向の硬さ 40 を、同じ距離に置き直す"], ["n", "t"], [1, 1.2]); s = 15.5; Y = 208; P = floor(f, a.cx - 6 * s, Y + 2 * s + 10, s, BASE); S = P(6, 2); spt(f, S); f.t(S[0] + 14, S[1] - 1, "剛心", 16.5, "teald", True, "l")
    f.t(P(6, 0)[0], P(0, 0)[1] + 20, "30", 17, "navy", True); f.t(P(6, 0)[0], P(0, 8)[1] - 14, "10", 17, "navy", True); f.t(P(0, 0)[0] - 10, P(0, 4)[1], "20", 17, "navy", True, "r"); f.t(P(12, 0)[0] + 10, P(0, 4)[1], "20", 17, "navy", True, "l")
    f.t(a.cx, 310, "X方向の硬さの合計 30 ＋ 10 ＝ 40", 16.5, "navy", True, maxw=a.w - 8); f.t(a.cx, 342, "ねじり剛性 1,920", 18.5, "purple", True)
    x = b.x0 + 132; y0 = 190; R = r * s; f.line(x, y0 - R, x, y0 + R, "slate", 1.4, "5 4"); t = th(20, s)
    for d in (-1, 1): f.rect(x - 50, y0 + d * R - t / 2, 100, t, "navy"); f.arrow(x, y0 + d * 10, x, y0 + d * (R - 5), "purple", 3, 10); f.t(x + 12, y0 + d * R * 0.52, "約6.93 m", 17.5, "purple", True, "l"); f.t(x - 62, y0 + d * R, "20", 17, "navy", True, "r")
    spt(f, (x, y0)); f.t(x - 16, y0, "剛心", 16.5, "teald", True, "r"); f.t(x, 326, "40 × 6.93^2 ≒ 1,920", 17, "purple", True)
    f.t(b.x1 - 118, 130, "弾力半径 r_e", 18, "purple", True); f.eq(b.x1 - 118, 186, "r_e=\\sqrt{\\frac{1920}{40}}", 22, "purple"); f.eq(b.x1 - 118, 246, "=\\sqrt{48}≒6.93\\,m", 20, "purple"); F.append(f)


def f09():
    f = Fig("hsk09_kijun", 420, "例題のX方向は約0.29で、ルート2の上限 0.15 を超えます。", "0.15 以下は、許容応力度等計算（ルート2）の決まりです（建築基準法施行令第82条の6）。"); c = calc(*BASE)
    a, b = f.panels(["ずれを、弾力半径で割る", "0.15 と比べる"], ["n", "r"], [1, 1.12]); k = 46; x0 = a.x0 + 60
    f.t(x0, 92, "偏心距離 e ＝ 2.0 m", 17, "red", True, "l"); f.rect(x0, 108, 2.0 * k, 28, F_M, "red", 2.2); f.rect(x0, 158, c["rx"] * k, 28, F_N, "purple", 2.2); f.line(x0 + 2 * k, 136, x0 + 2 * k, 186, "red", 1.6, "5 4"); f.t(x0, 204, "弾力半径 r_e ＝ 約6.93 m", 17, "purple", True, "l")
    f.eq(a.cx, 278, "R_e=\\frac{2.0}{6.93}≒0.29", 25, "red")
    X = lambda v: b.x0 + 40 + v * 940; y = 196; f.rect(X(0), y - 34, 0.15 * 940, 34, "#d8efe9"); f.rect(X(0.15), y - 34, 0.25 * 940, 34, "#fbe3dc"); f.line(X(0), y, X(0.4), y, "navy", 3)
    for v in (0, 0.1, 0.2, 0.3, 0.4): f.line(X(v), y, X(v), y + 8, "navy", 2); f.t(X(v), y + 23, "0" if v == 0 else f"{v:g}", 16, "slate")
    f.line(X(0.15), y - 62, X(0.15), y + 40, "red", 2.6); f.t(X(0.15), y + 54, "上限 0.15", 17.5, "red", True)
    f.arrow(X(c["Rx"]), y - 78, X(c["Rx"]), y - 5, "red", 4, 12); f.t(X(c["Rx"]), y - 94, "X方向 約0.29", 18, "red", True); f.arrow(X(0), y - 78, X(0), y - 5, "teal", 4, 12); f.t(X(0) - 26, y - 94, "Y方向 0", 18, "teald", True, "l")
    f.t(X(0.075), y - 17, "0.15 以下", 16, "teald", True); f.t(X(0.225), y - 17, "超える", 16, "red", True)
    f.t(b.cx, 296, "大きいほど、ねじれの影響が大きい", 17, "navy", True); F.append(f)


def pair(name, h, main, sub, heads, cases, notes, tones, old=None):
    """前と後の2つの平面を比べる図"""
    f = Fig(name, h, main, sub); ps = f.panels(heads, tones); s = 19
    for p, case, nt, tn in zip(ps, cases, notes, tones):
        c = calc(*case); P = floor(f, p.cx - 6 * s - 24, 280, s, case); G, S = P(6, 4), P(6, c["ys"]); x1 = P(9.6, 0)[0]
        f.t(P(6, 0)[0], 304, f"{case[0][0][1]}", 18, "navy", True); f.t(P(6, 0)[0], P(0, 8)[1] - 17, f"{case[0][1][1]}", 18, "navy", True); xl, xr = P(case[1][0][0], 0)[0], P(case[1][1][0], 0)[0]
        f.t(xl - 12, P(0, 5.3)[1], "20", 18, "navy", True, "r"); f.t(xr + 12, P(0, 5.3)[1], "20", 18, "navy", True, "l"); X = P(12, 0)[0] + 56
        f.line(G[0] + 10, G[1], X + 8, G[1], "orange", 1.5, "5 4"); f.line(S[0] + 10, S[1], X + 8, S[1], "teal", 1.5, "5 4"); gpt(f, G); spt(f, S); f.t(G[0] - 14, G[1] - 2, "重心", 16.5, "#b24d0c", True, "r"); f.t(S[0] - 14, S[1] + (4 if c["ey"] > 1.2 else 10), "剛心", 16.5, "teald", True, "r")
        if c["ey"] > 1.2: f.arrow(X, G[1] + 1, X, S[1] - 1, "red", 3, 9, both=True); f.t(X + 8, (G[1] + S[1]) / 2, f"{c['ey']:.1f} m", 17.5, "red", True, "l")
        else: f.line(X, G[1], X, S[1], "red", 3); f.arrow(X, G[1] - 26, X, G[1] - 1, "red", 2.6, 8); f.arrow(X, S[1] + 26, X, S[1] + 1, "red", 2.6, 8); f.t(X + 8, G[1] - 18, f"{c['ey']:.1f} m", 17.5, "red", True, "l")
        f.t(p.cx, 336, nt[0], 16.5, "slate", maxw=p.w - 8); f.t(p.cx, 366, nt[1], 20, "teald" if tn == "t" else "red", True)
        if old and p is ps[1]: q = P(6, old); f.rect(q[0] - 7, q[1] - 7, 14, 14, "none", "teal", 1.6, dash="3 3")
    F.append(f)


def f10(): pair("hsk10_kataku", 474, "硬さの小さい側の壁を硬くすると、剛心が重心に近づきます。", "破線の四角は、もとの剛心です。上の壁を 10 から 20 kN/mm にすると、偏心率が 0.15 を下回ります。", ["もとの平面", "上の壁を 2倍の硬さにする"], [BASE, FIX1], [("弾力半径 約6.93 m", "偏心率 約0.29"), ("弾力半径 約6.65 m", "偏心率 約0.12")], ["r", "t"], old=2.0)
def f11(): pair("hsk11_gaishuu", 474, "同じ壁でも、剛心から離して置くほど、ねじれにくくなります。", "左右の壁を内側へ寄せると、ずれは同じでも、弾力半径が短くなり、偏心率が大きくなります。", ["左右の壁を外周に置く", "左右の壁を 3 m ずつ内側に寄せる"], [BASE, INNER], [("ねじり剛性 1,920　弾力半径 約6.93 m", "偏心率 約0.29"), ("ねじり剛性 840　弾力半径 約4.58 m", "偏心率 約0.44")], ["n", "r"])


def f12():
    f = Fig("hsk12_machigai", 440, "使うのは、力と直角の向きのずれ、壁の硬さ、4枚すべての壁です。", "例題の、X方向の地震力の場合です。")
    a, b, c = f.panels(["力と同じ向きのずれを使う", "壁の長さで剛心を求める", "直角の向きの壁を忘れる"], ["r", "r", "r"], size=19); s = 12.5; y0 = 194
    for p in (a, b, c):
        P = floor(f, p.cx - 6 * s, y0, s, BASE, faint=("wy",) if p is c else ()); G, S = P(6, 4), P(6, 2)
        if p is a: f.arrow(G[0], G[1], P(12, 0)[0] + 26, G[1], "orange", 4, 11); f.t(P(12, 0)[0] + 8, G[1] - 18, "地震力", 15, "#b24d0c", True, "l"); f.arrow(P(3.8, 0)[0], G[1], P(3.8, 0)[0], S[1], "red", 2.4, 8, both=True); f.line(P(3, 0)[0], G[1], G[0], G[1], "orange", 1.4, "4 3"); f.line(P(3, 0)[0], S[1], S[0], S[1], "teal", 1.4, "4 3"); f.t(P(3.0, 0)[0], (G[1] + S[1]) / 2, "e", 18, "red", True, "r")
        if p is b: f.t(P(6, 0)[0], P(0, 8)[1] + 17, "硬さ 10", 15.5, "navy", True); f.t(P(6, 0)[0], y0 + 20, "硬さ 30（長さは同じ）", 15.5, "navy", True)
        if p is c: f.t(P(12, 0)[0] + 10, G[1] - 10, "忘れ", 15, "slate", a="l"); f.t(P(12, 0)[0] + 10, G[1] + 10, "やすい", 15, "slate", a="l")
        gpt(f, G, 6.5); spt(f, S, 6.5)
    for p, ng, ng2, ok, ok2 in ((a, "X方向のずれ 0 を使う", "→ 偏心率 0", "Y方向のずれ 2.0 m を使う", "→ 偏心率 約0.29"), (b, "長さで平均 → y ＝ 4.0 m", "（ずれが 0 に見える）", "硬さで平均 → y ＝ 2.0 m", "（ずれは 2.0 m）"), (c, "X方向の壁だけ → 480", "→ 偏心率 約0.58", "4枚すべて → 1,920", "→ 偏心率 約0.29")):
        f.rect(p.x0 + 4, 230, p.w - 8, 56, "#fdf1ee", None); f.rect(p.x0 + 4, 292, p.w - 8, 56, "#e9f6f2", None); f.cross(p.x0 + 24, 258, 7.5); f.check(p.x0 + 24, 320, 9.5)
        f.t(p.x0 + 44, 246, ng, 16.5, "red", True, "l", maxw=p.w - 52); f.t(p.x0 + 44, 270, ng2, 16, "red", False, "l"); f.t(p.x0 + 44, 308, ok, 16.5, "teald", True, "l", maxw=p.w - 52); f.t(p.x0 + 44, 332, ok2, 16, "teald", False, "l")
    F.append(f)


def f13():
    f = Fig("hsk13_mondai", 392); f.panels("練習問題：X方向の地震力に対する偏心率を求めよう", ["o"], bottom=392); s = 21; P = floor(f, 190, 336, s, QUIZ, 10, 10); G = P(5, 5); gpt(f, G, 8.5); f.t(G[0], G[1] + 24, "重心（5, 5）", 17.5, "#b24d0c", True)
    f.dim(P(0, 0)[0], P(10, 0)[0], 92, "10 m", ext=P(0, 10)[1] - 10); f.vdim(P(0, 0)[0] - 44, P(0, 10)[1], P(0, 0)[1], "10 m", side="l", ext=P(0, 0)[0] - 12); f.t(G[0], P(0, 10)[1] + 20, "10 kN/mm", 17, "navy", True); f.t(G[0], P(0, 0)[1] - 25, "40 kN/mm", 17, "navy", True)
    f.t(P(0, 0)[0] + 14, P(0, 6.7)[1], "25", 17, "navy", True, "l"); f.t(P(10, 0)[0] - 14, P(0, 6.7)[1], "25", 17, "navy", True, "r"); f.arrow(P(10, 0)[0] + 24, G[1], P(10, 0)[0] + 92, G[1], "orange", 5); f.t(P(10, 0)[0] + 58, G[1] - 22, "地震力", 17.5, "#b24d0c", True)
    x = 556
    for i, q in enumerate(("（1）剛心の y は何 m？", "（2）偏心距離 e は何 m？", "（3）ねじり剛性はいくつ？", "（4）弾力半径 r_e は何 m？", "（5）偏心率はいくつ？")): f.t(x, 130 + i * 42, q, 19.5, "navy", True, "l")
    f.t(x, 346, "左右の壁は 25 kN/mm ずつです", 16, "slate", a="l"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
