# -*- coding: utf-8 -*-
"""柱の種類 — 本文・図に出る数値の照合"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from mech import Frame, Beam, val
import figs
n = 0


def ok(name, a, b, tol=1e-6):
    global n
    n += 1; good = abs(a - b) <= tol * max(1e-9, abs(b)) + 1e-9; print(f"{'OK ' if good else '★NG'} {name}: {a:.6g} / {b:.6g}"); assert good, name


def trib(xs, ys, i, j):
    """負担面積：隣の柱との中間まで"""
    e = lambda v, k: ((v[k + 1] - v[k]) / 2 if k + 1 < len(v) else 0) + ((v[k] - v[k - 1]) / 2 if k else 0); return e(xs, i) * e(ys, j)


# 負担面積（図3）と本数・梁の本数（図2）
xs = [0, 6, 12]; A = {(i, j): trib(xs, xs, i, j) for i in range(3) for j in range(3)}; ok("中柱", A[1, 1], 36); ok("側柱", A[0, 1], 18); ok("隅柱", A[0, 0], 9); ok("全部の合計", sum(A.values()), 144); ok("手計算", 36 + 18 * 4 + 9 * 4, 12 * 12)
K = [figs.kind(i, j) for i in range(3) for j in range(3)]; ok("隅柱の本数", K.count(figs.SU), 4); ok("側柱の本数", K.count(figs.GA), 4); ok("中柱の本数", K.count(figs.NA), 1)
nb = lambda i, j: (i > 0) + (i < 2) + (j > 0) + (j < 2); ok("梁 中柱4", nb(1, 1), 4); ok("梁 側柱3", nb(0, 1), 3); ok("梁 隅柱2", nb(0, 0), 2)
for a, N in ((36, 288), (18, 144), (9, 72)): ok(f"{a}×8", a * 8, N)
ok("半分", 18 / 36, 0.5); ok("4分の1", 9 / 36, 0.25)
# 練習問題（図12）
ok("48 m2", trib([0, 8, 16], [0, 6, 12], 1, 1), 48); ok("1つ分", 48 * 10, 480); ok("3つ分", 48 * 10 * 3, 1440); ok("隅柱なら 12 m2", trib([0, 8, 16], [0, 6, 12], 0, 0), 12); ok(" 中柱の4分の1", 12 / 48, 0.25)
# 図1：下の階ほど、また中央ほど圧縮が大きい。反力の合計＝荷重の合計
r = figs.multi(2, 2, 6, 3.5, w=20).solve(); N = lambda i, j: -val(r, f"c{i}{j}", "N", 1); assert N(0, 0) > N(0, 1) > 0 and N(1, 0) > N(1, 1) > 0 and N(1, 0) > N(0, 0); n += 3; ok("合計 480", sum(N(i, 0) for i in range(3)), 20 * 12 * 2, 1e-6)
r = figs.multi(2, 2, 6, 3.5, lat=(10, 14)).solve(); assert r.info["c01"]["v"][-1] < 0; n += 1; ok("水平の反力", -sum(r.react[f"n{i}0"][0] for i in range(3)), 24, 1e-6)
# 図4：左＝引張、右＝圧縮、中央≒0、転倒のつり合い
r = figs.multi(2, 3, 6, 3.5, lat=(10, 20, 30)).solve(); T = [val(r, f"c{i}0", "N", 1) for i in range(3)]; print("   1階の柱の軸力", [round(t, 2) for t in T]); assert T[0] > 0 > T[2] and abs(T[1]) < 0.02 * T[0]; n += 2; ok("左右で同じ大きさ", T[0], -T[2], 1e-2)
Mo = 10 * 3.5 + 20 * 7 + 30 * 10.5; mb = sum(abs(r.react[f"n{i}0"][2]) for i in range(3)); ok("転倒のつり合い", T[0] * 12 + T[1] * 6 + mb, Mo, 1e-4)
# 図7：門形ラーメン。公式と解析の2通り
P, h, L = 90, 4, 6; k = (2 / L) / (1 / h); ok("k", k, 4 / 3); base = P * h / 2 * (3 * k + 1) / (6 * k + 1); top = P * h / 2 * 3 * k / (6 * k + 1); ok("柱脚 100", base, 100); ok("柱頭 80", top, 80)
r = figs.portal().solve()
for m in ("AB", "DC"): ok(m + " 柱脚", abs(val(r, m, "M", 0)), 100, 1e-4); ok(m + " 柱頭", abs(val(r, m, "M", 4, "l")), 80, 1e-4); assert val(r, m, "M", 0) * val(r, m, "M", 4, "l") < 0; n += 1
ok("柱1本のせん断", (100 + 80) / 4, 45); ok("2本で 90", 45 * 2, 90)
# 図8：断面係数
Z1, Z2 = 600 * 800**2 / 6, 800 * 600**2 / 6; ok("左右", Z1, 64e6); ok("前後", Z2, 48e6); ok("約1.33倍", round(Z1 / Z2, 2), 1.33); ok("同じ断面積", 600 * 800, 800 * 600)
# 図9：柱型の出
ok("500", 700 - 200, 500)
# 図6：風を受ける間柱（単純梁）。中央で最大
b = Beam(4, [(0, "pin"), (4, "roller")], [("w", 0, 4, 1)]).solve(); ok("中央のたわみ", -min(b.v), 5 * 4**4 / 384, 1e-4)
print(f"== 照合 {n}件 すべて一致")
