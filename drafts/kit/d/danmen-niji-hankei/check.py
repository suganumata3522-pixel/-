# -*- coding: utf-8 -*-
"""断面二次半径 — 本文・図に出る数値の照合（公式／数値積分／骨組解析）"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np, sympy as sp
from mech import Frame, val
n = 0


def ok(name, a, b, tol=1e-6):
    global n
    n += 1; good = abs(a - b) <= tol * max(1, abs(b)); print(f"{'OK ' if good else '★NG'} {name}: {a:.6g} / {b:.6g}"); assert good, name


def rd(name, a, shown, d=0): ok(name + "（丸め）", round(a, d), shown, 1e-9)
def strips(width, h, N=200000):
    """高さ h を N 枚に切って A, I を数値積分。width(y)=軸から y の位置の幅"""
    y = (np.arange(N) + 0.5) / N * h - h / 2; w = np.vectorize(width)(y) if N < 1 else width(y); t = h / N; return float((w * t).sum()), float((w * t * y * y).sum())


rect = lambda b, h: strips(lambda y: np.full_like(y, b), h)
R = lambda AI: math.sqrt(AI[1] / AI[0])
# 図1 積み木（1個の面積1、自分の I=1/12）
for r_, sh in ((0.5, 0.58), (2.5, 2.52)): i = math.sqrt(8 * (1 / 12 + r_**2) / 8); rd(f"積み木 {r_}", i, sh, 2)
ok("積み木 近い側＝4×2の長方形", math.sqrt(1 / 12 + 0.25), 2 / math.sqrt(12))
ok("積み木 I 近い", 8 * (1 / 12 + .25), 8 / 3); ok("積み木 I 遠い", 8 * (1 / 12 + 6.25), 50 + 2 / 3)
# 公式（sympy と数値積分）
b, h, D, d, y = sp.symbols("b h D d y", positive=True)
assert sp.simplify(sp.integrate(b * y**2, (y, -h / 2, h / 2)) / (b * h) - h**2 / 12) == 0
assert sp.simplify((sp.pi * d**4 / 64) / (sp.pi * d**2 / 4) - d**2 / 16) == 0
assert sp.simplify((sp.pi * (D**4 - d**4) / 64) / (sp.pi * (D**2 - d**2) / 4) - (D**2 + d**2) / 16) == 0; n += 3
rd("1/√12", 1 / math.sqrt(12), 0.289, 3); ok("円 数値積分", R(strips(lambda y: 2 * np.sqrt(np.maximum(0, 2500 - y * y)), 100)), 25, 1e-4)
ok("円管 数値積分", R(strips(lambda y: 2 * np.sqrt(np.maximum(0, 2500 - y * y)) - 2 * np.sqrt(np.maximum(0, 1600 - y * y)), 100)), math.sqrt(100**2 + 80**2) / 4, 1e-4)
# 図2・図5 長方形
a1 = rect(60, 240); ok("A 60×240", a1[0], 14400); ok("I", a1[1], 60 * 240**3 / 12); ok("I=6912cm4", 60 * 240**3 / 12 / 1e4, 6912); rd("i 69.3", R(a1), 69.3, 1); ok("I=A i^2", 14400 * (240 / math.sqrt(12))**2, 60 * 240**3 / 12); ok("i^2=4800", 240**2 / 12, 4800)
ok("距離の単純平均 60", float(np.abs((np.arange(100000) + .5) / 100000 * 240 - 120).mean()), 60)
g = [(60 * 120**3 / 12, 7200), (120 * 120**3 / 12, 14400), (60 * 240**3 / 12, 14400)]
ok("I 864", g[0][0] / 1e4, 864); ok("A 72", g[0][1] / 100, 72); ok("幅2倍 I", g[1][0] / g[0][0], 2); ok("幅2倍 A", g[1][1] / g[0][1], 2); ok("高さ2倍 I", g[2][0] / g[0][0], 8); ok("高さ2倍 A", g[2][1] / g[0][1], 2)
for (I, A), s in zip(g, (34.6, 34.6, 69.3)): rd("図5 i", math.sqrt(I / A), s, 1)
# 図6・表 同じ断面積 14400
tb = strips(lambda y: np.where(np.abs(y) > 80, 200.0, 40.0), 200)
ok("鋼管 A", tb[0], 14400); ok("鋼管 A 式", 200**2 - 160**2, 14400); ok("鋼管 I", tb[1], (200**4 - 160**4) / 12, 1e-5); ok("鋼管 I 7872cm4", (200**4 - 160**4) / 12 / 1e4, 7872); ok("I/A の分子", 7872e4, 78720000)
for nm, I, i, l in (("正方形", 1728, 34.6, 86.6), ("強軸", 6912, 69.3, 43.3), ("弱軸", 432, 17.3, 173.2), ("鋼管", 7872, 73.9, 40.6)):
    q = math.sqrt(I * 1e4 / 14400); rd(nm + " i", q, i, 1); rd(nm + " λ", 3000 / q, l, 1)
ok("正方形 I", 120**4 / 12 / 1e4, 1728); ok("弱軸 I", 240 * 60**3 / 12 / 1e4, 432); rd("強弱4倍", 69.282 / 17.3205, 4, 2)
iq, it = 120 / math.sqrt(12), math.sqrt(7872e4 / 14400); rd("鋼管/正方形 約2.1倍", it / iq, 2.1, 1)
rd("図8 41", 3000 / it, 41); rd("図8 81", 6000 / it, 81); rd("図8 87", 3000 / iq, 87); rd("図8 表示の割り算", 6000 / 73.9, 81); rd("同", 3000 / 73.9, 41); rd("同", 3000 / 34.6, 87)
# H-300×150×6.5×9（断面性能表の A, I。フィレットなしの概算とも比較）
A, Ix, Iy = 46.8, 7210, 508; ix, iy = math.sqrt(Ix / A), math.sqrt(Iy / A)
Ah = 2 * 15 * .9 + 28.2 * .65; Ixh = (15 * 30**3 - (15 - .65) * 28.2**3) / 12; Iyh = (2 * .9 * 15**3 + 28.2 * .65**3) / 12
assert abs(Ah / A - 1) < .04 and abs(Ixh / Ix - 1) < .06 and abs(Iyh / Iy - 1) < .01; n += 1
rd("Ix/A", Ix / A, 154.06, 2); rd("Iy/A", Iy / A, 10.85, 2)
rd("ix cm", ix, 12.4, 1); rd("iy cm", iy, 3.29, 2); rd("ix mm", ix * 10, 124); rd("iy mm", iy * 10, 32.9, 1); rd("約3.8倍", ix / iy, 3.8, 1)
lx, ly = 3000 / ix / 10, 3000 / iy / 10; rd("λ強", lx, 24); rd("λ弱", ly, 91); rd("λ強 表示", 3000 / 124, 24); rd("λ弱 表示", 3000 / 32.9, 91); rd("半分 46", ly / 2, 46); rd("1500 表示", 1500 / 32.9, 46)
rd("cm混在 912", 3000 / 3.29, 912)
# オイラー
E = 205000; S = lambda l: math.pi**2 * E / l**2
rd("λ120", S(120), 140.5, 1); rd("λ240", S(240), 35.1, 1); ok("1/4", S(240) / S(120), .25); ok("半分で4倍", S(ly / 2) / S(ly), 4)
Nk = math.pi**2 * E * 508e4 / 3000**2; rd("Nk 1142kN", Nk / 1e3, 1142); rd("σ 244", Nk / 4680, 244); ok("荷重/断面積 と λ の式", Nk / 4680, S(ly)); rd("π²E", S(ly), 244); rd("1142000/4680", 1142000 / 4680, 244); rd("強弱の比 14", S(lx) / S(ly), 14); ok("I の比と同じ", S(lx) / S(ly), 7210 / 508); assert ly < 120; n += 1
rd("中央支えの計算値 976", S(ly / 2), 976); assert S(ly) > 235 and S(lx) > 235 * 10; n += 2   # 降伏点235を超える
hs = lambda H, B, tw, tf: math.sqrt((B * H**3 - (B - tw) * (H - 2 * tf)**3) / (2 * tf * B**3 + (H - 2 * tf) * tw**3))   # ix/iy（丸みなしの概算）
rd("幅広H-200×200×8×12 の ix/iy", hs(200, 200, 8, 12), 1.7, 1); assert hs(200, 200, 8, 12) < hs(300, 150, 6.5, 9); n += 1
# 座屈荷重を固有値でも確認（差分法。両端ピンと中央支え）
N = 400; dx = 3000 / N; K = (2 * np.eye(N - 1) - np.eye(N - 1, k=1) - np.eye(N - 1, k=-1)) / dx**2; ev = np.sort(np.linalg.eigvalsh(K)); ok("差分法 1次", E * 508e4 * ev[0], Nk, 1e-3); ok("差分法 2次＝4倍（中央が動かない形）", ev[1] / ev[0], 4, 1e-3)
# 図13 中実120角 と □120×120×6
I2, A2 = (120**4 - 108**4) / 12, 120**2 - 108**2; rd("I 594", I2 / 1e4, 594); ok("A 2736", A2, 2736); rd("i 46.6", math.sqrt(I2 / A2), 46.6, 1); rd("荷重の比 約2.9", 1728e4 / I2, 2.9, 1); rd("面積の比 約5.3", 14400 / A2, 5.3, 1); rd("応力度の比 約1.8", (I2 / A2) / (120**2 / 12), 1.8, 1)
# 図12 トラスの圧縮・引張、ブレース
fr = Frame()
for k, (x, yy) in dict(a=(0, 0), b=(2, 0), c=(4, 0), t=(1, 1.2), u=(3, 1.2)).items(): fr.node(k, x, yy)
for m in ("ab", "bc", "tb", "ub", "at", "tu", "uc"): fr.member(m, *m, hinge_i=(m not in ("ab",)), hinge_j=(m not in ("tu", "uc", "ub")))
fr.support("a", "pin").support("c", "roller").nodal("b", fy=-10); r = fr.solve()
for m, sg in dict(ab=1, bc=1, tb=1, ub=1, at=-1, tu=-1, uc=-1).items(): v = val(r, m, "N", .5); assert v * sg > 0, (m, v); n += 1
bx = Frame()
for k, p in dict(a=(0, 0), c=(0, 3), d=(3, 3), e=(3, 0)).items(): bx.node(k, *p)
for m, hi, hj in (("ac", 0, 0), ("cd", 1, 0), ("de", 1, 0), ("ad", 1, 1), ("ce", 1, 1)): bx.member(m, *m, hinge_i=bool(hi), hinge_j=bool(hj))
bx.support("a", "pin").support("e", "pin").nodal("c", fx=10); r = bx.solve(); assert val(r, "ad", "N", 1) > 0 > val(r, "ce", "N", 1); n += 1
# 練習問題
q = 150 / math.sqrt(12); rd("i 43.3", q, 43.3, 1); ok("I/A", 150**4 / 12 / 150**2, 1875); rd("λ 69.3", 3000 / q, 69.3, 1); rd("表示の割り算", 3000 / 43.3, 69.3, 1); rd("34.6", 1500 / q, 34.6, 1); rd("表示", 1500 / 43.3, 34.6, 1); ok("I 4218.75cm4", 150**4 / 12, 42187500); ok("A 22500", 150**2, 22500)
print(f"== 照合 {n}件 すべて一致")
