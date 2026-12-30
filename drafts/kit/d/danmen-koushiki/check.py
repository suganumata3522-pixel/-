# -*- coding: utf-8 -*-
"""断面性能の公式一覧 — 公式を、薄い帯に切って足し合わせる計算（別の求め方）と照合する"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sec
n = 0


def ok(name, a, b, tol=2e-4):
    global n
    n += 1; good = abs(a - b) <= tol * max(1e-9, abs(b)); print(f"{'OK ' if good else '★NG'} {name}: {a:.7g} / {b:.7g}"); assert good, name


def rd(name, v, shown, unit):
    """v を unit の位で四捨五入すると shown になる"""
    global n
    n += 1; good = abs(v - shown) <= unit / 2 + 1e-9; print(f"{'OK ' if good else '★NG'} {name}: {v:.7g} → {shown}"); assert good, name


def strips(w, H, N=40000):
    """高さ方向に N 枚の帯に切る。w(y)=下から y の位置の幅 → (A, 図心の高さ, I, Z上, Z下)"""
    dy = H / N; ys = [(i + .5) * dy for i in range(N)]; ws = [w(y) for y in ys]; A = sum(ws) * dy; g = sum(a * y for a, y in zip(ws, ys)) * dy / A
    I = sum(a * (y - g) ** 2 for a, y in zip(ws, ys)) * dy + sum(ws) * dy ** 3 / 12; return A, g, I, I / (H - g), I / g


b, h, D, d = 70, 130, 120, 90      # 公式の照合は、例題と違う一般の値で行う
A, g, I, Zt, Zb = strips(lambda y: b, h); ok("長方形 I", I, b * h ** 3 / 12); ok("長方形 Z", Zt, b * h ** 2 / 6); ok("sec.rect", sec.rect(b, h)[1], I)
A, g, I, Zt, Zb = strips(lambda y: b, b); ok("正方形 I", I, b ** 4 / 12); ok("正方形 Z", Zt, b ** 3 / 6)
c = lambda R: (lambda y: 2 * math.sqrt(max(0, R * R - (y - R) ** 2)))
A, g, I, Zt, Zb = strips(c(D / 2), D); ok("円 A", A, math.pi * D * D / 4); ok("円 I", I, math.pi * D ** 4 / 64); ok("円 Z", Zt, math.pi * D ** 3 / 32)
pw = lambda y: c(D / 2)(y) - (2 * math.sqrt(max(0, (d / 2) ** 2 - (y - D / 2) ** 2))); A, g, I, Zt, Zb = strips(pw, D); ok("パイプ A", A, math.pi * (D ** 2 - d ** 2) / 4); ok("パイプ I", I, math.pi * (D ** 4 - d ** 4) / 64); ok("パイプ Z", Zt, math.pi * (D ** 4 - d ** 4) / 32 / D)
A, g, I, Zt, Zb = strips(lambda y: b * (1 - y / h), h); ok("三角形 A", A, b * h / 2); ok("三角形 図心", g, h / 3); ok("三角形 I", I, b * h ** 3 / 36); ok("三角形 Z上", Zt, b * h ** 2 / 24); ok("三角形 Z下", Zb, b * h ** 2 / 12)
bx = lambda y: 200 if y < 20 or y > 280 else 40; A, g, I, Zt, Zb = strips(bx, 300); ok("箱形 I", I, (200 * 300 ** 3 - 160 * 260 ** 3) / 12); ok("箱形 Z", Zt, (200 * 300 ** 3 - 160 * 260 ** 3) / 1800)
hh = lambda y: 100 if y < 8 or y > 192 else 5.5; A, g, I, Zt, Zb = strips(hh, 200); ok("H形 I", I, (100 * 200 ** 3 - 94.5 * 184 ** 3) / 12); ok("H形 A", A, 100 * 200 - 94.5 * 184)
# 比べる表（高さ200）
R, C, P, T = sec.rect(100, 200), sec.circ(200), sec.pipe(200, 180), sec.tri(100, 200)
for nm, v, s, u in (("長方形 A", R[0] / 100, 200, 1), ("I", R[1] / 1e4, 6667, 1), ("Z", R[2] / 1e3, 667, 1), ("円 A", C[0] / 100, 314, 1), ("I", C[1] / 1e4, 7854, 1), ("Z", C[2] / 1e3, 785, 1), ("パイプ A", P[0] / 100, 59.7, .1), ("I", P[1] / 1e4, 2701, 1), ("Z", P[2] / 1e3, 270, 1), ("三角 A", T[0] / 100, 100, 1), ("I", T[1] / 1e4, 2222, 1), ("Z上", T[2] / 1e3, 167, 1), ("Z下", T[3] / 1e3, 333, 1)): rd(nm, v, s, u)
rd("パイプ/円 A %", P[0] / C[0] * 100, 19, 1); rd("パイプ/円 I %", P[1] / C[1] * 100, 34, 1); rd("長方形/円 I %", R[1] / C[1] * 100, 85, 1); rd("長方形/円 A %", R[0] / C[0] * 100, 64, 1); rd("三角/円 A %", T[0] / C[0] * 100, 32, 1); rd("三角/円 I %", T[1] / C[1] * 100, 28, 1)
# 10等分した帯の割合
sh = [((.5 - i / 10) ** 3 - (.4 - i / 10) ** 3) * 4 * 100 for i in range(5)]
for v, s in zip(sh, (24.4, 14.8, 7.6, 2.8, .4)): rd("帯の割合", v, s, .1)
rd("外側2枚", sh[0] * 2, 49, 1); rd("真ん中2枚", sh[4] * 2, 1, 1)
# H形・箱形
rd("H200", (100 * 200 ** 3 - 94.5 * 184 ** 3) / 12 / 1e4, 1761, 1); rd("mm4", (100 * 200 ** 3 - 94.5 * 184 ** 3) / 12, 17610000, 10000); c4 = lambda r: 0.8584 * r * r / 4; Iy = lambda r: 4 * (0.2146 * r * r) * (92 - 0.2234 * r) ** 2; rd("r=11", (17605000 + Iy(11)) / 1e4, 1844, 8); rd("r=8", (17605000 + Iy(8)) / 1e4, 1806, 8); rd("表との差 %", (1840 / 1761 - 1) * 100, 4, 1.1)
rd("外 Z", 200 * 300 ** 2 / 6 / 1e3, 3000, 1); rd("内 Z", 160 * 260 ** 2 / 6 / 1e3, 1803, 1); ok("Zの引き算", 3000 - 1803, 1197); rd("外 I", 200 * 300 ** 3 / 12 / 1e4, 45000, 1); rd("内 I", 160 * 260 ** 3 / 12 / 1e4, 23435, 1); rd("正しい Z", (45000 - 23435) / 15, 1438, 1)
# 向き・45度
rd("横使い I", 200 * 100 ** 3 / 12 / 1e4, 1667, 1); rd("横使い Z", 200 * 100 ** 2 / 6 / 1e3, 333, 1); ok("4倍", (100 * 200 ** 3) / (200 * 100 ** 3), 4)
q = 100 * math.sqrt(2); A, g, I, Zt, Zb = strips(lambda y: 2 * (q / 2 - abs(y - q / 2)), q); rd("45度 I", I / 1e4, 833, 1); rd("45度 Z", Zt / 1e3, 118, 1); rd("0度 I", 100 ** 4 / 12 / 1e4, 833, 1); rd("0度 Z", 100 ** 3 / 6 / 1e3, 167, 1); rd("縁 71mm", q / 2, 71, 1); rd("0.71倍", 118 / 167, .71, .01); rd("833/7.07", 833 / 7.07, 118, 1); rd("1.41倍", q / 100, 1.41, .01)
# 単位・T形・L形・練習
ok("cm4", 10 ** 4, 10000); ok("cm3", 10 ** 3, 1000); rd("6667cm4", R[1] / 1e7, 6.667, .001); ok("T 図心", sec.built([(160, 40, 180), (40, 160, 80)])[1], 130); rd("L 図心", sec.built([(40, 160, 80), (120, 40, 20)])[1], 54, 1); ok("半径を入れると", (.5) ** 4, 1 / 16)
rd("丸鋼 I", math.pi * 10 ** 4 / 64, 491, 1); rd("丸鋼 Z", math.pi * 10 ** 3 / 32, 98.2, .1); rd("491÷5", 491 / 5, 98.2, .1); ok("長方形 I", 15 * 30 ** 3 / 12, 33750); ok("長方形 Z", 15 * 30 ** 2 / 6, 2250); ok("底辺まわり", 70 * 130 ** 3 / 36 + 70 * 130 / 2 * (130 / 3) ** 2, 70 * 130 ** 3 / 12)
print(f"== {n} 項目すべて一致")
