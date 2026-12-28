# -*- coding: utf-8 -*-
"""組合せ応力度と断面の核 — 本文・図に出る数値の照合（公式／断面を細かく分けた数値計算／骨組解析）"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np, sympy as sp
from mech import Frame, val
n = 0


def ok(name, a, b, tol=1e-4):
    global n
    n += 1; good = abs(a - b) <= tol * max(1, abs(b)); print(f"{'OK ' if good else '★NG'} {name}: {a:.6g} / {b:.6g}"); assert good, name


def fiber(N, eh, eb, b, h, shape="rect", m=400):
    """断面を細かく分け、N と2方向のモーメントにつり合う平面分布 σ=c0+c1x+c2y を解く（引張＋）。公式の Z を使わない別解"""
    x = (np.arange(m) + .5) / m * h - h / 2; y = (np.arange(m) + .5) / m * b - b / 2; X, Y = np.meshgrid(x, y); dA = np.full(X.shape, (h / m) * (b / m))
    if shape == "circle": dA = dA * (X ** 2 + Y ** 2 <= (h / 2) ** 2)
    G = np.array([[(dA * p * q).sum() for q in (1 + 0 * X, X, Y)] for p in (1 + 0 * X, X, Y)]); c = np.linalg.solve(G, [-N, -N * eh, -N * eb]); return lambda px, py=0: c @ [1, px, py]


# 骨組（図2）：スパン6m・高さ4m・柱脚固定・20kN/m
fr = Frame().node("A", 0, 0).node("C", 0, 4).node("D", 6, 4).node("B", 6, 0).member("AC", "A", "C").member("CD", "C", "D").member("DB", "D", "B").support("A", "fix").support("B", "fix").udl("CD", 20); r = fr.solve()
ok("柱の軸力 60（圧縮）", val(r, "AC", "N", 3.9), -20 * 6 / 2, 1e-3); ok("柱頭 M 45", abs(val(r, "AC", "M", 4)), 45, 1e-3); ok("公式 wL2/6(k+2)", 20 * 36 / (6 * (4 / 6 + 2)), 45)
ok("柱頭と柱脚で曲げの向きが逆", np.sign(val(r, "AC", "M", 4) * val(r, "AC", "M", 0)), -1)

V = (45 + abs(val(r, "AC", "M", 0))) / 4; ok("柱脚 M 22.5", abs(val(r, "AC", "M", 0)), 22.5, 1e-3); ok("柱のせん断力", abs(val(r, "AC", "Q", 2)), V, 1e-3)

# 例題1（図6・7）
b, h, N = 300, 600, 900e3; A = b * h; Z = b * h ** 2 / 6
ok("A", A, 180000); ok("Z", Z, 18000000); ok("Z=I/(h/2)", (b * h ** 3 / 12) / (h / 2), Z); ok("N/A", N / A, 5); ok("M 90kNm=90e6", 90 * 1000 * 1000, 90e6); ok("M/Z", 90e6 / Z, 5); ok("e=M/N", 90e6 / 900e3, 100); ok("e=h/6", h / 6, 100); ok("90/900 m", 90 / 900, 0.1)
# e を変える（図8・表）
for e, M, mz, L, R in ((50, 45, 2.5, -2.5, -7.5), (100, 90, 5, 0, -10), (150, 135, 7.5, 2.5, -12.5)):
    ok(f"e={e} M", 900 * e / 1000, M); ok(f"e={e} M/Z", M * 1e6 / Z, mz); ok(f"e={e} 左", -5 + mz, L); ok(f"e={e} 右", -5 - mz, R)
    s = fiber(N, e, 0, b, h); ok(f"e={e} 左(分割計算)", s(-h / 2), L, 1e-3); ok(f"e={e} 右(分割計算)", s(h / 2), R, 1e-3)
ok("e=150 で 0 の位置は左端から 100", 600 * 2.5 / (2.5 + 12.5), 100); ok("同(分割計算)", fiber(N, 150, 0, b, h)(-h / 2 + 100), 0, 1e-3)
# 核（図9・10・11）
B, H, De = sp.symbols("B H D", positive=True)
assert sp.simplify((B * H ** 2 / 6) / (B * H) - H / 6) == 0; assert sp.simplify((sp.pi * De ** 3 / 32) / (sp.pi * De ** 2 / 4) - De / 8) == 0; assert sp.simplify(B * H / (B * H ** 2 / 6) - 6 / H) == 0; n += 3
ok("円の核の直径 D/4", 2 / 8, 1 / 4); s = fiber(1, 600 / 8, 0, 600, 600, "circle"); ok("円 e=D/8 で端が0", s(-300) / s(0), 0, 2e-3)
for nm, u, v, ans in (("P1", 1, 0, 0), ("P2", .5, .5, 0), ("P3", 1, 1, 1)):
    ok(nm + " 角の合計", -1 + u + v, ans); s = fiber(N, u * h / 6, v * b / 6, b, h); ok(nm + " 分割計算", s(-h / 2, -b / 2) / (N / A), ans, 1e-3)
s = fiber(N, 0, b / 6, b, h); ok("b方向 b/6=50 で端が0", s(0, -b / 2) / 5, 0, 1e-3); ok("b/6", b / 6, 50)
for nm, u, v in (("h/6", 1, 0), ("辺の中点", .5, .5)): ok(f"境目({nm})の最大圧縮は平均の2倍", fiber(N, u * h / 6, v * b / 6, b, h)(h / 2, b / 2) / (-N / A), 2, 1e-3)
# 地盤（図13）：e=h/4、N/A を 1 とする
ok("右端 -2.5", -1 - 6 / 4, -2.5); ok("左端 +0.5", -1 + 6 / 4, 0.5); c = 3 * (0.5 - 0.25); ok("接地の長さ 0.75h", c, 0.75); mx = 2 / c; ok("約2.67倍", round(mx, 2), 2.67); ok("三角形の面積=N", mx * c / 2, 1); ok("三角形の重心=荷重位置", 0.5 - c / 3, 0.25)
ok("圧縮が始まる位置（図13左）", 0.5 / 3, 1 / 6)
ok("e=0.4h で約6.7倍", round(2 / (3 * (0.5 - 0.4)), 1), 6.7)
# 石積み（図12）e=幅/8 の圧力の比 1:7
ok("石積み 比", (1 + 6 / 8) / (1 - 6 / 8), 63 / 9)
# 間違い例（図14）
ok("M/Z=6e/h×N/A（e=150）", 6 * 150 / 600 * 5, 7.5); ok("Z の向き違い", 600 * 300 ** 2 / 6, 9000000); ok("半分", 9000000 / Z, 0.5)
# スポンジ（図1）e=h/12 の比 0.5:1.5
ok("少しずれ 小", 1 - 6 / 12, 0.5); ok("少しずれ 大", 1 + 6 / 12, 1.5)
# 練習問題（図15・16）
N2, a = 800e3, 400; ok("A", a * a, 160000); ok("N/A", N2 / a ** 2, 5); ok("M", 800 * 0.05, 40); Z2 = a ** 3 / 6; ok("Z 約10.67e6", round(Z2 / 1e6, 2), 10.67); ok("M/Z", 40e6 / Z2, 3.75); ok("丸めたZでも", round(40e6 / 10.67e6, 2), 3.75); ok("右", -5 - 3.75, -8.75); ok("左", -5 + 3.75, -1.25)
s = fiber(N2, 50, 0, a, a); ok("右(分割計算)", s(200), -8.75, 1e-3); ok("左(分割計算)", s(-200), -1.25, 1e-3); ok("h/6 約66.7", round(400 / 6, 1), 66.7)
print(f"== 照合 {n}件 すべて一致")
