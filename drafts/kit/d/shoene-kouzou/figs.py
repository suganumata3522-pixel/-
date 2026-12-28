# -*- coding: utf-8 -*-
"""省エネ化と構造 — 図版（接頭辞 sek）"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from mech import Beam
F = []
INS, INSL = "#ffe39a", "#c79500"        # 断熱材
PV, GLASS = "#2b5d8c", "#c3e2f0"        # 太陽光パネル・ガラス
GR, GRL = "#dfe5ea", "#93a3b2"

# ── 計算の前提（本文の例題と同じ値。check.py でも照合） ──
W2, W1, ADD, CO = 60.0, 90.0, 15.0, 0.2     # 屋根まわり／2階の床・壁まわり／増える重さ〔kN〕／Co
DX, DY, SOL = 10.0, 5.0, 0.26               # 平面 10m×5m、太陽光〔kN/m2〕
PS = SOL * DX * DY / 2                      # 南半分に載せた重さ 6.5kN
YG = (W2 * DY / 2 + PS * DY / 4) / (W2 + PS)     # 重心（南の端からの距離）


def insul(f, x, y, w, h, vert=None):
    """断熱材：黄色＋波線（vert=True で縦向き。省くと長い辺に沿う）"""
    hz = w >= h if vert is None else not vert
    f.rect(x, y, w, h, INS, INSL, 1.4)
    a, b = (w, h) if hz else (h, w); m = max(1, round(b / 26)); n = max(2, int(a / 14)); am = min(b / m * 0.3, 7)
    for k in range(m):
        o = b * (k + 0.5) / m; q = [(a * i / (n * 6), o + am * math.sin(math.pi * i / 3)) for i in range(n * 6 + 1)]
        f.curve([(x + u, y + v) if hz else (x + v, y + u) for u, v in q], INSL, 1.1)


def band(f, p, q, off0, off1, fill, c, sw=1.6):
    """線分 p→q の上側（画面で上）に、off0〜off1 だけ離した帯を描く"""
    dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy); nx, ny = dy / L, -dx / L
    if ny > 0: nx, ny = -nx, -ny
    P = lambda a, o: (a[0] + nx * o, a[1] + ny * o); f.poly([P(p, off0), P(q, off0), P(q, off1), P(p, off1)], fill, c, sw, join="miter"); return nx, ny


def lerp(p, q, t): return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)


def house(f, cx, yg, w, hs, rh, pv=False, thick=False, win=True, fill="white", ov=14, both=False):
    """2階建ての立面（模式）。yg=地面、hs=1層の高さ、rh=屋根の高さ。右の屋根面が南"""
    x0, x1 = cx - w / 2, cx + w / 2; ye = yg - 2 * hs
    f.rect(x0 - 5, yg - 8, w + 10, 8, CONC2, "navy", 1.8); f.hatch(cx, yg, w + 50)
    f.rect(x0, ye, w, 2 * hs - 8, fill, "navy", 2.4)
    if thick: insul(f, x0 - 10, ye, 10, 2 * hs - 8); insul(f, x1, ye, 10, 2 * hs - 8)
    f.line(x0, yg - hs, x1, yg - hs, "slate", 1.6)
    ap, l, r = (cx, ye - rh), (x0 - ov, ye + ov * rh / (w / 2)), (x1 + ov, ye + ov * rh / (w / 2))
    f.poly([l, ap, r, (x1, ye), (x0, ye)], CONC2, "navy", 2.4)
    if pv: band(f, lerp(ap, r, 0.16), lerp(ap, r, 0.86), 4, 11, PV, "navy", 1.4)
    if win:
        for yy in (ye + hs * 0.3, yg - hs + hs * 0.3): f.rect(cx - w * 0.3, yy, w * 0.22, hs * 0.42, GLASS, "slate", 1.6); f.rect(cx + w * 0.08, yy, w * 0.22, hs * 0.42, GLASS, "slate", 1.6)
    return dict(x0=x0, x1=x1, ye=ye, ap=ap, l=l, r=r, y2=yg - hs)


def f01():
    f = Fig("sek01_nagare", 440, "省エネの仕様は、重さを通して、壁・柱・梁・基礎に効きます。", "地震のとき建物に生じる横向きの力は、建物が重いほど大きくなります。")
    a, b, c = f.panels(["① 省エネの仕様", "② 重さと地震力が増える", "③ 支える部材に効く"], ["n", "o", "t"])
    h = house(f, a.cx, 292, 130, 62, 40, pv=True, thick=True)
    f.t(a.cx, 324, "太陽光・厚い断熱・複層ガラス", 16.5, "navy", True, maxw=a.w - 10); f.t(a.cx, 347, "熱の出入りを減らし、電気をつくる", 15, "slate", maxw=a.w - 8)
    h = house(f, b.cx + 24, 292, 130, 62, 40, pv=True, thick=True, win=False)
    f.arrow(b.cx + 24, 178, b.cx + 24, 262, "orange", 7, 19); f.t(b.cx + 36, 206, "重さ", 17, "orange", True, "l")
    f.arrow(b.x0 + 8, 196, b.x0 + 80, 196, "red", 7, 19); f.t(b.x0 + 42, 172, "地震力", 17, "red", True)
    f.t(b.cx, 324, "重い建物ほど、地震力が大きい", 16.5, "navy", True, maxw=b.w - 10); f.t(b.cx, 347, "地震力 ＝ 係数 × 支える重さ", 15, "slate")
    # 骨組
    x0, x1, yg, hs = c.cx - 62, c.cx + 62, 278, 58; ye = yg - 2 * hs
    f.rect(x0 - 12, yg, 24, 14, CONC2, "navy", 1.8); f.rect(x1 - 12, yg, 24, 14, CONC2, "navy", 1.8); f.rect(x0 + 12, yg + 3, x1 - x0 - 24, 11, CONC, "navy", 1.6); f.hatch(c.cx, yg + 14, 190)
    f.rect(x0, ye, 42, hs, F_T, "teal", 1.6); f.rect(x0, yg - hs, 42, hs, F_T, "teal", 1.6)
    for y in (ye, yg - hs): f.beam(x0 - 3, x1 + 3, y, 7)
    for x in (x0, x0 + 42, x1): f.line(x, ye, x, yg, "navy", 6)
    f.poly([(x0, ye), (c.cx, ye - 40), (x1, ye)], "none", "navy", 4)
    f.t(x0 + 21, yg - hs / 2, "壁", 18, "teald", True); f.t(x1 + 14, yg - hs / 2 + 4, "柱", 18, "navy", True, "l"); f.t(x1 + 14, yg - hs - 4, "梁", 18, "navy", True, "l"); f.t(x0 - 22, yg + 2, "基礎", 17, "navy", True, "r")
    f.t(c.cx, 324, "壁の量だけの話ではない", 16.5, "navy", True); f.t(c.cx, 347, "重さは最後に基礎と地盤へ届く", 15, "slate"); F.append(f)


def f02():
    """家の断面図"""
    f = Fig("sek02_omosa", 560, "重くなるのは、屋根・天井・外壁・窓の4か所です。", "屋根と天井は建物の高い位置、外壁は1階と2階の両方に関係します。")
    p = f.panels(["省エネの仕様で重くなるところ（家の断面図）"], ["n"])[0]
    xl, xr, yg, hs = 330, 610, 446, 122; ye = yg - 14 - 2 * hs; t = 12; cx = 470; rh = 74; ov = 34; k = rh / (cx - xl)
    f.hatch(cx, yg, 420)
    for x in (xl, xr): f.rect(x - 15, yg - 14, 30, 24, CONC2, "navy", 1.8)
    f.rect(xl + 15, yg - 14, xr - xl - 30, 10, CONC, "navy", 1.6)
    ap, l, r = (cx, ye - rh), (xl - ov, ye + ov * k), (xr + ov, ye + ov * k)
    # 柱（壁の構造部分）と付加断熱・外装
    y1, yb = yg - 14 - hs, yg - 14
    for s, x in ((-1, xl), (1, xr)):
        for (u, v) in ((ye, y1), (y1, yb)):
            wn = (u + 34, u + 88) if s > 0 else None
            for (m, n) in ([(u, wn[0]), (wn[1], v)] if wn else [(u, v)]):
                f.rect(x - t / 2, m, t, n - m, WOOD, "navy", 1.6); insul(f, x + (t / 2 if s > 0 else -t / 2 - 13), m, 13, n - m); X = x + (t / 2 + 13 if s > 0 else -t / 2 - 13 - 4); f.rect(X, m, 4, n - m, "#8c98a4", None)
            if wn:
                for j in range(3): f.rect(x - 2 + j * 7, wn[0], 3.4, wn[1] - wn[0], "#5fa9cc", "slate", 0.8)
    f.rect(xl + t / 2, y1 - 8, xr - xl - t, 12, WOOD, "navy", 1.8); f.rect(xl - t / 2, ye - 6, xr - xl + t, 9, WOOD, "navy", 1.8)
    f.poly([(xl + 16, ye - 7), (xl + 46, ye - 25), (xr - 46, ye - 25), (xr - 16, ye - 7)], INS, INSL, 1.4); n = 84
    f.curve([(xl + 44 + (xr - xl - 88) * i / n, ye - 16 + 5 * math.sin(math.pi * i / 3)) for i in range(n + 1)], INSL, 1.1)
    cl = math.hypot(1, k) * 9; f.poly([l, ap, r, (r[0], r[1] - cl), (cx, ap[1] - cl), (l[0], l[1] - cl)], "#a9b6c2", "navy", 1.8)
    A, B = lerp(ap, r, 0.12), lerp(ap, r, 0.84); nx, ny = band(f, A, B, 17, 25, PV, "navy")
    for q in (0.24, 0.5, 0.74): c0 = lerp(ap, r, q); f.line(c0[0] + nx * 9, c0[1] + ny * 9, c0[0] + nx * 17, c0[1] + ny * 17, "navy", 3)
    # ラベル
    q = lerp(ap, r, 0.55); f.leader(690, 122, q[0] + nx * 21, q[1] + ny * 21); f.t(696, 112, "太陽光パネルと架台", 19, "navy", True, "l"); f.t(696, 138, "屋根の上に、板のように載る", 15.5, "slate", a="l")
    f.leader(690, 272, xr + 8, ye + 60); f.t(696, 262, "複層・三層ガラスの窓", 19, "navy", True, "l"); f.t(696, 288, "ガラスの枚数だけ重くなる", 15.5, "slate", a="l")
    f.leader(250, 152, xl + 66, ye - 16); f.t(244, 142, "屋根・天井の断熱材", 19, "navy", True, "r"); f.t(244, 168, "厚くした分だけ増える", 15.5, "slate", a="r")
    f.leader(250, 272, xl - t / 2 - 7, ye + 62); f.t(244, 262, "外壁の付加断熱", 19, "navy", True, "r"); f.t(244, 288, "柱の外側に断熱材を足す", 15.5, "slate", a="r")
    f.t(cx, ye + 58, "2階", 18, "slate"); f.t(cx, y1 + 58, "1階", 18, "slate"); f.t(xl - 112, yg - 44, "北", 18, "slate", True); f.t(xr + 112, yg - 44, "南", 18, "slate", True); F.append(f)


def stack(f, cx, yg, w, hs, rh, top, mid, cut=True, lab=True):
    """2階建てを、受け持つ範囲で塗り分ける。橙=屋根まわり、青=2階の床・壁まわり、灰=省く部分"""
    x0, x1 = cx - w / 2, cx + w / 2; ye = yg - 2 * hs; m2, m1 = yg - 1.5 * hs, yg - 0.5 * hs; ov = 16; k = rh / (w / 2)
    f.hatch(cx, yg, w + 60); f.poly([(x0 - ov, ye + ov * k), (cx, ye - rh), (x1 + ov, ye + ov * k), (x1, ye), (x1, m2), (x0, m2), (x0, ye)], "#fbe3cf", "navy", 2.4)
    f.rect(x0, m2, w, m1 - m2, F_Q, "navy", 2.4); f.rect(x0, m1, w, yg - m1, "#eef1f4", "navy", 2.4); f.line(x0, yg - hs, x1, yg - hs, "navy", 4); f.line(x0, ye, x1, ye, "navy", 2)
    f.t(cx, ye - rh * 0.3, top, 20, "orange", True)
    f.t(cx, yg - hs + 23, mid, 20, "blue", True)
    return x0, x1, ye, m2, m1


def f03():
    f = Fig("sek03_tsumiageru", 470, "下の階の壁ほど、上に載る重さを多く受け持ちます。", "「受け持つ重さ」は、地震力を計算するときに数える重さです。地震力は係数 0.2 での概算です。")
    a, b = f.panels(["重さを、階の途中で分ける", "それぞれの壁が受け持つ重さ"], ["n", "t"], [1, 1.12])
    x0, x1, ye, m2, m1 = stack(f, a.cx - 62, 350, 190, 92, 56, "60 kN", "90 kN")
    f.line(x1, m2, x1 + 26, m2, "slate", 1.4, "5 4"); f.line(x1, m1, x1 + 26, m1, "slate", 1.4, "5 4")
    f.lines(x1 + 30, ye - 8, ["屋根まわり", "（2階の壁の上半分", "まで）"], 15.5, "slate", a="l"); f.lines(x1 + 30, 350 - 92 - 16, ["2階の床・壁まわり", "（1階の壁の上半分", "まで）"], 15.5, "slate", a="l"); f.t(x1 + 30, 330, "計算では省く", 15.5, "slate", a="l")
    # 右：ブロック
    xc, yb, w, hh = b.x0 + 238, 352, 118, 86; f.hatch(xc, yb, 190)
    for i, (y, lab, col, q, h) in enumerate([(yb, "1階の壁", "teal", W2 + W1, hh), (yb - hh - 28, "2階の壁", "teal", W2, hh)]):
        f.rect(xc - w / 2, y - h, w, h, F_T, col, 2); f.t(xc, y - h / 2 - 12, lab, 17, "teald", True); f.t(xc, y - h / 2 + 14, f"{q:.0f} kN", 20, "teald", True)
        f.t(xc + 72, y - h / 2 - 12, "地震力", 15.5, "slate", a="l"); f.t(xc + 72, y - h / 2 + 12, f"0.2 × {q:.0f} ＝ {CO * q:.0f} kN", 17, "red", True, "l", maxw=b.x1 - xc - 74)
    f.rect(xc - 78, yb - hh - 28, 156, 28, F_Q, "blue", 2); f.t(xc, yb - hh - 14, "＋ 90 kN", 18, "blue", True)
    yt = yb - 2 * hh - 28; f.rect(xc - 78, yt - 28, 156, 28, "#fbe3cf", "orange", 2); f.t(xc, yt - 14, "60 kN", 18, "orange", True)
    f.arrow(b.x0 + 96, yt - 14, b.x0 + 96, yb - 4, "slate", 3, 12); f.t(b.x0 + 86, yb - 118, "積み重なる", 15.5, "slate", a="r", maxw=88); F.append(f)


def bars(f, p, y0, rows, scale, xl=118, bh=30):
    """横棒グラフ。rows=[(階, 前, 後, 結論)]"""
    x0 = p.x0 + xl
    for i, (nm, v0, v1, res) in enumerate(rows):
        y = y0 + i * 124; f.t(p.x0 + 22, y + 34, nm, 18, "navy", True, "l")
        for j, (v, col) in enumerate(((v0, "#9fb1c2"), (v1, ORANGE))):
            yy = y + j * (bh + 8); f.rect(x0, yy, v0 * scale, bh, "#9fb1c2")
            if j: f.rect(x0 + v0 * scale, yy, (v1 - v0) * scale, bh, ORANGE)
            f.t(x0 + v * scale + 10, yy + bh / 2, f"{v:.0f} kN", 17, "navy", True, "l")
            f.t(x0 + 8, yy + bh / 2, "はじめ" if j == 0 else "重くした後", 15, "navy", a="l")
        f.t(x0 + 618, y + 34, res, 21, "red", True)
        mx, mg, mh, mw = x0 + 730, y + 78, 26, 44; f.hatch(mx, mg, 62); two = i == 0
        f.rect(mx - mw / 2, mg - mh, mw, mh, "#eef1f4" if two else F_T, "navy", 1.6); f.rect(mx - mw / 2, mg - 2 * mh, mw, mh, F_T if two else "#fbe3cf", "navy", 1.6)
        f.poly([(mx - mw / 2 - 6, mg - 2 * mh), (mx, mg - 2 * mh - 20), (mx + mw / 2 + 6, mg - 2 * mh)], "#fbe3cf", "navy", 1.6)
    f.line(x0, y0 - 10, x0, y0 + 124 * len(rows) - 46, "navy", 2)


def f04():
    f = Fig("sek04_zouka", 420, "同じ 15 kN でも、上の階ほど大きな割合で効きます。", "もともとの重さが小さい2階のほうが、増えた割合は大きくなります。")
    p = f.panels(["屋根が 15 kN 重くなったとき、壁が受け持つ重さ"], ["n"])[0]
    bars(f, p, 96, [("2階の壁", W2, W2 + ADD, "25％増"), ("1階の壁", W2 + W1, W2 + W1 + ADD, "10％増")], 2.6)
    f.rect(560, 306, 20, 14, ORANGE); f.t(588, 313, "増えた 15 kN", 16, "slate", a="l"); F.append(f)


def f05():
    f = Fig("sek05_tentou", 470, "高さが2倍になると、建物を倒そうとするモーメントも2倍です。", "モーメントは「力 × 腕の長さ」。ここでは、同じ重さなら地震力も同じとしました。")
    a, b = f.panels(["重さが2階の床にある（高さ3m）", "重さが屋根にある（高さ6m）"], ["n", "r"])
    for p, H in ((a, 3), (b, 6)):
        s = 34; yg = 324; cx = p.cx - 30; w = 110; x0, x1 = cx - w / 2, cx + w / 2; y = yg - H * s
        f.hatch(cx, yg, 200)
        for x in (x0, x1): f.line(x, yg - 6 * s, x, yg, "#b7c3cf", 5)
        for h in (3, 6): f.line(x0, yg - h * s, x1, yg - h * s, "#b7c3cf", 6)
        f.rect(cx - 42, y - 34, 84, 32, "#fbe3cf", "orange", 2.2); f.t(cx, y - 18, "15 kN", 17, "orange", True)
        f.hload(x0, y, 62, None, "red"); f.t(x0 - 40, y - 44, "地震力", 15.5, "red"); f.t(x0 - 40, y - 21, "3 kN", 18, "red", True)
        f.vdim(x1 + 46, y, yg, f"{H} m", ext=x1 + 10); f.circle(x1, yg, 5, "red", None); f.t(x1 + 72, yg + 1, "O点", 17, "red", True, "l"); f.line(x1 + 6, yg, x1 + 68, yg, "red", 1.2, "4 3")
        f.t(p.cx, 364, f"O点まわり：3 kN × {H} m ＝ {3 * H} kN・m", 19, "red", True)
    F.append(f)


def f06():
    f = Fig("sek06_hari", 452, "屋根が重くなると、梁の曲げモーメントもふだんから大きくなります。", "屋根の重さを 1.0 kN/m^2（仮）とし、太陽光の 0.26 kN/m^2 を足した比較です。")
    a, b = f.panels(["はじめ", "太陽光を載せた後"], ["n", "o"]); r = []
    for p, w, lb in ((a, 2.0, "2.0 kN/m"), (b, 2.0 + SOL * 2, "2.52 kN/m")):
        bm = Beam(4, [(0, "pin"), (4, "roller")], [("w", 0, 4, w, lb)]).solve(); x0, x1 = p.x0 + 88, p.x1 - 88
        g = f.beam_load(bm, x0, x1, 164, w_h=30 * w / 2.0); f.dim(x0, x1, 226, "4 m"); f.beam_diag(bm, x0, x1, 264, 0, "M", scale=11, labels=[(2, f"{w * 16 / 8:.2f}".rstrip("0").rstrip(".") + " kN・m", 0, 19)])
    f.t(a.cx, 82, "屋根の重さ", 15.5, "slate"); f.t(b.cx, 78, "屋根の重さ ＋ 太陽光", 15.5, "slate"); f.t(b.x1 - 52, 300, "26％増", 20, "red", True); F.append(f)


def compass(f, x, y):
    f.arrow(x, y + 20, x, y - 16, "slate", 2.4, 10); f.t(x, y - 28, "北", 15.5, "slate", True)


def f07():
    f = Fig("sek07_henshin", 458, "片側だけ重くすると、重心がずれて、建物がねじれやすくなります。", "右の図は、動きと、重心と剛心の離れを大げさに描いています。")
    a, b = f.panels(["南の屋根だけに太陽光（上から見た図）", "東西方向に揺れると、南側が大きく動く"], ["n", "r"], [1.08, 1])
    s = 30; x0, y0 = a.x0 + 92, 118; w, h = DX * s, DY * s; ys = lambda d: y0 + h - d * s
    f.rect(x0, y0, w, h, "white", "navy", 3); f.line(x0, y0 + h / 2, x0 + w, y0 + h / 2, "slate", 1.4, "6 4"); cx = x0 + w / 2
    for i in range(5): f.rect(x0 + 10 + i * 57, y0 + h / 2 + 24, 52, 43, PV, "white", 1.4)
    f.circle(cx, ys(DY / 2), 6, GRL, None); f.circle(cx, ys(YG), 6, "red", "white", 1.2)
    zx, zy, zs = x0 + w + 42, y0 + 62, 150; f.line(cx + 8, ys(2.44), zx - 34, zy + 6, "slate", 1.3); f.circle(zx, zy, 35, "white", "slate", 1.8)
    d = (DY / 2 - YG) * zs; f.circle(zx - 12, zy - d / 2, 6, GRL, None); f.circle(zx - 12, zy + d / 2, 6, "red", None); f.t(zx + 9, zy - d / 2 - 1, "前", 15.5, "slate", True); f.t(zx + 9, zy + d / 2 + 1, "後", 15.5, "red", True); f.t(zx, zy - 50, "拡大", 15.5, "slate")
    f.t(cx - 74, y0 + 40, "棟（屋根の頂上）", 15, "slate"); f.leader(cx - 74, y0 + 50, cx - 74, y0 + h / 2, "slate")
    f.vdim(x0 - 20, y0, y0 + h, "5 m", side="l", ext=x0 - 4); f.dim(x0, x0 + w, y0 + h + 24, "10 m", ext=y0 + h + 4)
    f.t(a.cx, 326, "重心は南へ約 12 cm 動く", 19, "red", True); f.t(a.cx, 352, "前＝載せる前の重心、後＝載せた後の重心", 15.5, "slate"); compass(f, a.x0 + 30, 122)
    # ねじれ（反時計回り 6°。全体が右へ動き、剛心を中心に回る。剛心・重心の印も動いた後の位置）
    bx, by, bw, bh = b.x0 + 86, 128, 250, 125; kx, ky = bx + bw / 2, by + bh / 2; gx, gy = kx, ky + 30
    f.rect(bx, by, bw, bh, "none", GRL, 2, dash="7 5"); th = math.radians(-6); sh = 20
    R = lambda x, y: (kx + sh + (x - kx) * math.cos(th) - (y - ky) * math.sin(th), ky + (x - kx) * math.sin(th) + (y - ky) * math.cos(th))
    f.poly([R(bx, by), R(bx + bw, by), R(bx + bw, by + bh), R(bx, by + bh)], "#fae9e4", "red", 2.6, op=0.75)
    (kx, ky), (gx, gy) = R(kx, ky), R(gx, gy)
    f.rect(kx - 6, ky - 6, 12, 12, TEAL, None); f.t(kx, ky - 24, "剛心", 17, "teald", True); f.circle(gx, gy, 6.5, "red", None); f.t(gx - 14, gy + 2, "重心", 17, "red", True, "r")
    f.arrow(gx + 10, gy, gx + 88, gy, "red", 5, 14); f.t(gx + 60, gy - 20, "地震力", 16, "red", True)
    f.moment(kx - 78, ky - 4, 17, cw=False, c="orange", w=3.2)
    f.t(b.cx, 326, "剛心を中心に回ろうとする", 19, "red", True); f.t(b.cx, 352, "破線＝動く前、赤い四角と印＝動いた後", 15.5, "slate"); F.append(f)


def plan(f, p, south, north, y0=112, s=30):
    """平面（10m×5m）。south/north=東西方向に効く壁の長さの合計〔m〕。左右の端に半分ずつ置く。戻り値=剛心の位置（南から）"""
    x0 = p.cx - DX * s / 2; w, h = DX * s, DY * s
    f.rect(x0, y0, w, h, "white", None)
    f.rect(x0, y0 + h / 2 + 10, w, h / 2 - 16, "#d5e2ef", None)
    for yy, L in ((y0, north), (y0 + h, south)):
        for xa, xb in ((x0, x0 + w),):
            f.rect(xa, yy - 5, w, 10, GLASS, "slate", 1.2); f.line(xa, yy, xb, yy, "slate", 1)
        for xa in (x0, x0 + w - L * s / 2): f.rect(xa, yy - 6, L * s / 2, 12, TEAL, "teald", 1)
    for xx in (x0, x0 + w): f.rect(xx - 6, y0 - 6, 12, h + 12, "#7f93a6", None)
    yk = (north * DY) / (south + north); return x0, w, h, yk, (lambda d: y0 + h - d * s)


def f08():
    f = Fig("sek08_mado", 470, "南の窓と南の屋根の重さが重なると、重心と剛心は離れやすくなります。", "剛心は、長さあたりのかたさが同じ壁を、南北の外壁だけに置いたとした計算です。")
    a, b = f.panels(["南と北の壁が同じ長さ", "南に大きな窓を集めた場合"], ["t", "r"], divider=False); f.line(470, 70, 470, 350, "line", 1.6)
    for p, so, no in ((a, 4, 4), (b, 2, 6)):
        x0, w, h, yk, Y = plan(f, p, so, no); cx = p.cx
        f.t(cx, 94, f"北の壁　合計 {no} m", 16, "teald", True); f.t(cx, 283, f"南の壁　合計 {so} m", 16, "teald", True)
        f.line(x0 + 6, Y(DY / 2), x0 + w - 6, Y(DY / 2), "slate", 1.3, "6 4"); f.t(x0 + 32, Y(DY / 2) - 13, "中央", 15, "slate")
        f.rect(cx - 6, Y(yk) - 6, 12, 12, TEAL, "white", 1); f.circle(cx, Y(YG), 6, "red", "white", 1.2)
        lx = cx + 62; f.leader(lx, Y(yk) - (13 if so == 4 else 0), cx + 5, Y(yk), "teal"); f.t(lx + 5, Y(yk) - (13 if so == 4 else 0), "剛心", 17, "teald", True, "l"); f.leader(lx, Y(YG) + 18, cx + 4, Y(YG) + 1, "red"); f.t(lx + 5, Y(YG) + 18, "重心", 17, "red", True, "l")
        d = yk - YG
        if so == 2: f.vdim(cx - 26, Y(yk), Y(YG), f"{d:.2f} m", side="l", c="red")
        f.t(p.cx, 316, "剛心と重心はほぼ重なる" if so == 4 else "窓を集めると、剛心が北へ動く", 19, "teald" if so == 4 else "red", True); f.t(p.cx, 344, f"重心は太陽光で {DY / 2 - YG:.2f} m 南" if so == 4 else f"離れは約 {d:.2f} m", 16, "slate")
    lx = 250; f.rect(lx, 366, 26, 10, TEAL); f.t(lx + 34, 371, "東西の揺れに効く壁", 15, "slate", a="l"); f.rect(lx + 206, 366, 26, 10, GLASS, "slate", 1); f.t(lx + 240, 371, "窓", 15, "slate", a="l"); f.rect(lx + 290, 366, 26, 10, "#d5e2ef"); f.t(lx + 324, 371, "太陽光を載せた側", 15, "slate", a="l"); F.append(f)


def f09():
    """壁を水平に切った断面。上=室外、下=室内"""
    f = Fig("sek09_dannetsu", 474, "付加断熱では、外装材が柱から離れた位置に付きます。", "壁を水平に切って、上から見た図です。上が室外、下が室内です。")
    a, b = f.panels(["充填断熱：柱の間に入れる", "付加断熱：柱の外側にも張る"], ["n", "o"]); base = 342
    for p, ext in ((a, 0), (b, 56)):
        x0, x1 = p.x0 + 34, p.x0 + 276; y = base; L = []
        def lay(h, fill, c, nm, ins=False):
            nonlocal y
            y -= h
            if ins: insul(f, x0, y, x1 - x0, h)
            else: f.rect(x0, y, x1 - x0, h, fill, c, 1.5)
            L.append((nm, y + h / 2))
        lay(10, "#e8ecef", "slate", "石こうボード"); y -= 76
        for i, (xa, xb) in enumerate(((x0 + 34, x0 + 128), (x0 + 158, x0 + 248))): insul(f, xa if i else x0 + 38, y, (x1 - xa) if i else 90, 76)
        for xa, ww in ((x0, 38), (x0 + 128, 30)):
            f.rect(xa, y, ww, 76, WOOD, "navy", 2.2)
            f.line(xa + 4, y + 72, xa + ww - 4, y + 4, "navy", 1.1); f.line(xa + 4, y + 4, xa + ww - 4, y + 72, "navy", 1.1) if ww == 38 else None
        ycol = y; L.append(("柱と柱の間の断熱材", y + 38)); lay(9, "#d9b77a", "navy", "構造用の面材")
        if ext: lay(ext, INS, INSL, "付加断熱材", True)
        y -= 17
        for xa in (x0 + 4, x0 + 128, x0 + 206): f.rect(xa, y, 28, 17, WOOD, "navy", 1.4)
        L.append(("通気層と胴縁", y + 8.5)); lay(13, "#8c98a4", "navy", "外装材")
        for nm, yy in L:
            tgt = x1 - 3 if nm != "通気層と胴縁" else x1 - 20
            ly = yy + {"外装材": -9, "通気層と胴縁": 3, "構造用の面材": (3 if ext else 11), "石こうボード": 4}.get(nm, 0)
            if not ext and nm == "通気層と胴縁": ly = yy + 1
            f.leader(x1 + 14, ly, tgt, yy); f.t(x1 + 19, ly, nm, 16, "orange" if nm == "付加断熱材" else "navy", nm == "付加断熱材", "l", maxw=p.x1 - x1 - 20)
        f.t(x0 + 18, base + 14, "柱", 16, "navy", True); f.t(x0 + 143, base + 14, "間柱", 16, "navy", True)
        yo = y; f.t(x0 + 124, yo - 58, "室外", 17, "slate", True)
        f.t(x0 + 124, base + 38, "室内", 17, "slate", True)
        # 柱の外面から外装材まで
        xd = x0 - 9; f.arrow(xd, yo + 13, xd, ycol, "red", 2, 8, both=True)
        f.t(x0 - 14, yo - 22, "柱から外装材まで", 16, "red", True, "l"); f.line(xd, yo - 11, xd, yo + 6, "red", 1.4)
    F.append(f)


def f10():
    f = Fig("sek10_bisu", 560, "柱から離れるほど、胴縁を留める長いビスは下がりやすくなります。", "W はビス1本が受け持つ、外装材と下地の重さ。L は柱の面から胴縁・外装材までの距離。")
    a, b = f.panels(["外側の断熱材が薄い", "断熱材が厚く、柱から2倍離れる"], ["n", "r"]); u = 96
    for p, n in ((a, 1), (b, 2)):
        x0 = p.x0 + 120; yt = 104; hh = 134
        f.rect(x0 - 62, yt, 62, hh, WOOD, "navy", 2.2); f.t(x0 - 31, yt + 24, "柱", 18, "navy", True)
        insul(f, x0, yt, n * u - 22, hh, vert=True); f.rect(x0 + n * u - 22, yt, 18, hh, WOOD, "navy", 1.4); f.rect(x0 + n * u - 4, yt, 14, hh, "#8c98a4", "navy", 1.8)
        ym = yt + 74; f.line(x0 - 46, ym, x0 + n * u - 6, ym, "navy", 4.5); f.poly([(x0 - 46, ym - 2.5), (x0 - 56, ym), (x0 - 46, ym + 2.5)], "navy"); f.rect(x0 + n * u - 9, ym - 8, 5, 16, "navy")
        f.t(x0 + n * u + 22, yt + 24, "外装材", 16.5, "navy", True, "l"); f.leader(x0 + n * u + 22, yt + 58, x0 + n * u - 13, yt + 52); f.t(x0 + n * u + 26, yt + 58, "胴縁", 16.5, "navy", True, "l"); f.leader(x0 + n * u + 22, ym + 30, x0 + n * u - 7, ym + 5); f.t(x0 + n * u + 26, ym + 32, "長いビス", 16.5, "navy", True, "l"); f.t(x0 + (n * u - 22) / 2, yt - 16, "断熱材", 16, "#7a5a00", True)
        # モデル
        bm = Beam(n, [(0, "fix")], [("P", n, 1.0)]).solve(); yb = 330; f.support("fix", x0, yb, "l", 0.8); f.beam(x0, x0 + n * u, yb, 5, "#b7c3cf")
        sc = 5.5 / (1 / 3); f.curve([(x0 + v * u, yb + abs(d) * sc) for v, d in zip(bm.x, bm.v)], "orange", 3.4, "8 5")
        f.load(x0 + n * u, yb, 34, "W", size=18); f.dim(x0, x0 + n * u, 398, "L" if n == 1 else "2L")
        dm = max(abs(v) for v in bm.v); f.arrow(x0 + n * u + 14, yb, x0 + n * u + 14, yb + dm * sc, "red", 2, 7, both=True) if n == 2 else None
        f.t(x0 + n * u + (24 if n == 2 else 16), yb + (22 if n == 2 else 4), "下がり 8倍" if n == 2 else "下がり 1", 17, "red", True, "l")
        f.t(p.cx, 442, "付け根の曲げモーメント　W × L" if n == 1 else "付け根の曲げモーメント　W × 2L（2倍）", 18, "navy" if n == 1 else "red", True, maxw=p.w - 10)
    F.append(f)


def f11():
    f = Fig("sek11_kaze", 470, "軽いパネルは、風で吹き上げられないように留めます。", "重さを大きく見積もると危険側です。実際のパネルの重さを使います（1.0 kN は仮の値）。")
    a, b, c = f.panels(["屋根をなでる風", "1m^{2}で差し引くと", "力の伝わる道"], ["n", "o", "t"], [1.35, 1, 0.95])
    # 屋根
    ap, l, r = (a.cx - 24, 214), (a.x0 + 24, 288), (a.x1 - 60, 288); f.poly([l, ap, r], "#eef1f4", "navy", 2.6); f.poly([l, ap, r, (r[0], r[1] - 9), (ap[0], ap[1] - 9), (l[0], l[1] - 9)], "#a9b6c2", "navy", 1.8)
    f.rect(l[0] + 20, 288, r[0] - l[0] - 40, 50, "white", "navy", 2.2)
    nx, ny = band(f, lerp(ap, r, 0.1), lerp(ap, r, 0.84), 16, 24, PV, "navy")
    for q in (0.2, 0.47, 0.74): c0 = lerp(ap, r, q); f.line(c0[0] + nx * 8, c0[1] + ny * 8, c0[0] + nx * 16, c0[1] + ny * 16, "navy", 3); f.arrow(c0[0] + nx * 27, c0[1] + ny * 27, c0[0] + nx * 74, c0[1] + ny * 74, "red", 4.6, 13)
    f.t(r[0] - 6, 132, "吹き上げる力", 17, "red", True)
    f.path(f"M {a.x0 + 10} 214 C {a.x0 + 70} 206 {ap[0] - 60} 150 {ap[0] - 4} 146", "blue", 3); f.arrow(ap[0] - 8, 146.5, ap[0] + 10, 145, "blue", 3, 12); f.t(a.x0 + 44, 186, "風", 19, "blue", True)
    f.t(a.cx, 362, "風下の屋根面は、外へ引っ張られる", 16.5, "navy", True, maxw=a.w - 6)
    # 差し引き
    y = 228; f.rect(b.cx - 62, y - 7, 124, 14, PV, "navy", 1.6); s = 84
    f.arrow(b.cx - 34, y - 10, b.cx - 34, y - 10 - 1.0 * s, "red", 6, 16); f.t(b.cx - 34, y - 112, "1.0 kN", 17, "red", True)
    f.arrow(b.cx + 34, y + 10, b.cx + 34, y + 10 + 0.26 * s, "orange", 6, 14); f.t(b.cx + 34, y + 48, "重さ 0.26 kN", 16.5, "orange", True); f.t(b.cx - 26, y - 60, "吹き上げ", 15.5, "red", a="l")
    f.t(b.cx, 312, "1.0 − 0.26 ＝ 0.74 kN", 18, "navy", True, maxw=b.w - 6); f.t(b.cx, 340, "上向きに残る分を、", 15.5, "slate"); f.t(b.cx, 362, "留め付けで受ける", 15.5, "slate")
    # 道
    nm = ["パネル", "金具・架台", "垂木", "母屋・桁", "柱"]
    for i, n in enumerate(nm):
        yy = 90 + i * 55; f.rect(c.cx - 66, yy - 18, 132, 36, "#d5e2ef" if i == 0 else (GR if i == 1 else WOOD), "navy", 1.8); f.t(c.cx, yy, n, 17, "navy", True)
        if i: f.arrow(c.cx, yy - 36, c.cx, yy - 19, "teal", 4, 11)
    f.t(c.cx, 362, "1か所でも弱いと外れる", 16, "teald", True, maxw=c.w - 4); F.append(f)


def f12():
    f = Fig("sek12_atokara", 450, "あとから載せる重さは、設計のときに見込まれていないことがあります。", "載せる前に、4つの場所を上から順に確かめます。")
    a, b = f.panels(["もとの建物に、重さが加わる", "載せる前に確かめること"], ["o", "t"], [1, 1.1])
    h = house(f, a.cx - 6, 338, 190, 82, 54, pv=True, win=False, ov=18); f.arrow(a.cx + 112, 98, a.cx + 62, 146, "orange", 6, 17); f.t(a.cx + 118, 84, "あとから増える重さ", 16.5, "orange", True, maxw=180)
    num = lambda x, y, n: (f.circle(x, y, 15, TEAL, "white", 2), f.t(x, y, n, 17, "white", True))
    for yy in (256 - 82 + 12, 256 + 12): f.rect(h["x0"] + 24, yy, 44, 58, F_T, "teal", 1.8); f.rect(h["x1"] - 68, yy, 44, 58, F_T, "teal", 1.8)
    q = lerp(h["ap"], h["l"], 0.55); num(a.cx - 6, h["ye"] - 21, 2); num(h["x0"] + 46, 297, 3); (f.leader(h["x0"] - 28, 306, h["x0"] + 6, 334), num(h["x0"] - 40, 298, 4))
    f.rect(a.x0 + 14, 104, 66, 48, "white", "navy", 2); [f.line(a.x0 + 22, 118 + i * 11, a.x0 + 70, 118 + i * 11, "slate", 1.4) for i in range(3)]; num(a.x0 + 24, 174, 1); f.t(a.x0 + 62, 174, "図面", 15.5, "slate")
    for i, (k, v) in enumerate([("図面・計算書", "屋根をどんな重さで計算したか"), ("屋根の下地と梁・柱", "太さと傷み、強さとたわみ、風への留め付け"), ("壁の量と配置", "重くなっても足りるか、偏らないか"), ("基礎・地盤", "基礎のひび割れ、増えた重さを支えられるか")]):
        y = 100 + i * 68; num(b.x0 + 30, y + 14, i + 1); f.t(b.x0 + 60, y + 2, k, 19, "navy", True, "l"); f.t(b.x0 + 60, y + 29, v, 16, "slate", a="l", maxw=b.w - 64)
        if i < 3: f.line(b.x0 + 14, y + 48, b.x1 - 6, y + 48, "line", 1.2)
    F.append(f)


def f13():
    f = Fig("sek13_susume", 434, "仕様を決めてから重さを拾い、変えたら拾い直します。")
    f.steps(("進める順番", "すること"), [("省エネの仕様を決める", "断熱の位置と厚さ、窓、太陽光の範囲を決める"), ("重さを拾う", "製品の資料で、付属品まで含めた重さを確かめる"), ("壁の量と配置を決める", "地震力に足りるか、重心と剛心が離れすぎないか"), ("柱・梁・基礎を決める", "ふだんの重さと、風の吹き上げも確かめる"), ("変更したら拾い直す", "仕様が変わったら 2 に戻る")]); F.append(f)


def f14():
    f = Fig("sek14_machigai", 566, "重さは、「どこまで・どこに・何を含めて」の3つを確かめます。")
    ps = f.panels(["重さが効く部材", "重さの位置", "拾う範囲"], ["n", "n", "n"]); f.line(0, 286, W, 286, "line", 1.4)
    for p in ps: f.cross(p.x0 + 18, 92, 8); f.check(p.x0 + 18, 312, 10)
    a, b, c = ps
    def frame(cx, yg, al):
        x0, x1, hs = cx - 56, cx + 56, 50; ye = yg - 2 * hs; g = "#c3ccd5"
        f.rect(x0 - 12, yg, x1 - x0 + 24, 13, CONC2 if al else "#f1f3f5", TEAL if al else g, 2.4)
        for y in (ye, yg - hs): f.rect(x0, y, 40, hs, F_T, "teal", 2)
        for y in (ye, yg - hs): f.beam(x0 - 3, x1 + 3, y, 6, "teal" if al else g)
        for x in (x0, x1): f.line(x, ye, x, yg, "teal" if al else g, 6)
    f.t(a.cx + 12, 92, "壁の量だけを見直す", 17, "red", True); frame(a.cx, 226, False); f.t(a.cx, 262, "灰色の柱・梁・基礎を忘れている", 15.5, "slate")
    f.t(a.cx + 12, 312, "柱・梁・基礎も見直す", 17, "teald", True); frame(a.cx, 446, True); f.t(a.cx, 482, "重さは基礎まで伝わる", 15.5, "slate")
    s = 19
    for y0, ok in ((122, False), (342, True)):
        x0 = b.cx - 95; w, h = DX * s, DY * s; f.rect(x0, y0, w, h, "white", "navy", 2.4); f.rect(x0 + 6, y0 + h / 2 + 14, w - 12, h / 2 - 20, PV); yy = y0 + h / 2 + (0 if not ok else 0)
        f.circle(b.cx, y0 + h - DY / 2 * s, 5.5, "red" if not ok else GRL, None)
        if ok: f.arrow(b.cx, y0 + h / 2, b.cx, y0 + h / 2 + 13, "red", 3, 8)
        f.t(b.cx + 14, y0 + h / 2 - 16, "重心は中央のまま" if not ok else "重心が南へずれる", 15.5, "red" if not ok else "teald", True)
    f.t(b.cx + 12, 92, "南だけ載せても同じ", 17, "red", True); f.t(b.cx, 262, "合計の重さしか見ていない", 15.5, "slate"); f.t(b.cx + 12, 312, "重心と剛心の離れを見る", 17, "teald", True); f.t(b.cx, 482, "偏りが大きければ壁の配置で直す", 15.5, "slate", maxw=b.w)
    for y0, ok in ((118, False), (338, True)):
        x0 = c.cx - 82; cl = lambda col: col if ok else "#eceff2"; lc = "navy" if ok else "#c3ccd5"
        f.rect(x0, y0, 36, 108, "#f3ead6", "#c3ccd5", 1.6); insul(f, x0 + 36, y0, 48, 108)
        f.rect(x0 + 84, y0 + 0, 18, 108, cl(WOOD), lc, 1.8); f.rect(x0 + 102, y0, 14, 108, cl("#8c98a4"), lc, 1.8); f.t(x0 + 18, y0 + 54, "柱", 15, "slate")
        if ok:
            f.leader(x0 + 126, y0 + 30, x0 + 93, y0 + 30); f.t(x0 + 130, y0 + 30, "胴縁", 15, "navy", True, "l"); f.leader(x0 + 126, y0 + 72, x0 + 109, y0 + 72); f.t(x0 + 130, y0 + 72, "外装材", 15, "navy", True, "l")
    f.t(c.cx + 12, 92, "断熱材だけを拾う", 17, "red", True); f.t(c.cx, 262, "灰色の胴縁・外装材を忘れている", 15.5, "slate"); f.t(c.cx + 12, 312, "下地・外装まで拾う", 17, "teald", True); f.t(c.cx, 482, "付加断熱は一式の重さで考える", 15.5, "slate", maxw=c.w); F.append(f)


def f15():
    f = Fig("sek15_mondai", 356); p = f.panels(["練習問題：屋根が 30 kN 重くなると、地震力は何倍になる？"], ["o"], bottom=356)[0]
    x0, x1, ye, m2, m1 = stack(f, 470, 326, 200, 84, 58, "60 kN", "90 kN")
    f.arrow(600, 104, 532, 132, "orange", 6, 17); f.t(610, 100, "＋ 30 kN", 21, "orange", True, "l")
    f.leader(286, m2 + 20 - 30, x0 + 10, m2 - 10); f.t(280, m2 - 10, "2階の壁が受け持つ重さは？", 17, "teald", True, "r"); f.leader(286, m1 - 10, x0 + 10, m1 - 10); f.t(280, m1 - 10, "1階の壁が受け持つ重さは？", 17, "teald", True, "r")
    f.t(610, 300, "灰色の部分は、計算では省く", 15.5, "slate", a="l"); F.append(f)


def f16():
    f = Fig("sek16_kaitou", 420, "2階の地震力は 1.5 倍、1階の地震力は 1.2 倍になります。", "係数はどちらも 0.2 なので、地震力の倍率は、受け持つ重さの倍率と同じです。")
    p = f.panels(["解答：壁が受け持つ重さ"], ["t"])[0]
    bars(f, p, 96, [("2階の壁", W2, W2 + 30, "1.5倍"), ("1階の壁", W2 + W1, W2 + W1 + 30, "1.2倍")], 2.6)
    f.rect(560, 306, 20, 14, ORANGE); f.t(588, 313, "増えた 30 kN", 16, "slate", a="l"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13, f14, f15, f16): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
