# -*- coding: utf-8 -*-
"""梁の種類 — 本文・図に出る数値の照合"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np
from mech import Frame, Beam, val
import figs
n = 0


def ok(name, a, b, tol=1e-6):
    global n
    n += 1; good = abs(a - b) <= tol * max(1e-9, abs(b)) + 1e-9; print(f"{'OK ' if good else '★NG'} {name}: {a:.6g} / {b:.6g}"); assert good, name


# 例題（図4・図5）：6 m × 6 m、床 5 kN/m2、小梁1本
q, L = 5, 6; wd = 1.5 + 1.5; w = q * wd; ok("受け持つ幅", wd, 3); ok("w", w, 15); ok("小梁の合計", w * L, 90); ok("R", w * L / 2, 45); ok("M 公式", w * L**2 / 8, 67.5)
b = Beam(6, [(0, "pin"), (6, "roller")], [("w", 0, 6, 15)]).solve(); ok("R ソルバー", b.react[0][1], 45); ok("M ソルバー", b.at("M", 3), 67.5); ok("両側", 45 + 45, 90)
ok("床全体", q * 6 * 6, 180); ok("外側の大梁が直接受ける", q * 1.5 * 6, 45); ok("合計の一致", 90 + 45 * 2, 180); ok("柱1本あたり", 180 / 4, 45); ok("柱1本：大梁2本から", 45 / 2 + 45 / 2, 45)
# 台形に分ける場合は、小梁の曲げが小さくなる
t = Beam(6, [(0, "pin"), (6, "roller")], [("tri", 0, 1.5, 0, 15), ("w", 1.5, 4.5, 15), ("tri", 4.5, 6, 15, 0)]).solve(); ok("台形の M", t.at("M", 3), 15 / 24 * (3 * 36 - 4 * 1.5**2), 1e-3); assert t.at("M", 3) < 67.5 and t.react[0][1] < 45; n += 2
ok("1 kN ≒ 102 kg", round(1000 / 9.80665), 102)


# 床板のたわみ（図6）：級数と差分法で比べる（四辺単純支持、q=D=1）
def fd(a, bb, h=0.1):
    nx, ny = round(a / h) - 1, round(bb / h) - 1; I = lambda i, j: i * ny + j; A = np.zeros((nx * ny, nx * ny))
    for i in range(nx):
        for j in range(ny):
            A[I(i, j), I(i, j)] = 4
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if 0 <= i + di < nx and 0 <= j + dj < ny: A[I(i, j), I(i + di, j + dj)] = -1
    m = np.linalg.solve(A, np.ones(nx * ny) * h * h); return np.linalg.solve(A, m * h * h)[I(nx // 2, ny // 2)]


d1, d2 = figs.plate(6, 6, 3, 3), figs.plate(3, 6, 1.5, 3); ok("6×6 差分法", d1, fd(6, 6, 0.2), 6e-3); ok("3×6 差分法", d2, fd(3, 6, 0.25), 2e-2); ok("教科書の係数 0.00406", d1 / 6**4, 0.00406, 2e-3); ok("教科書の係数 0.01013", d2 / 3**4, 0.01013, 2e-3)
print("   たわみの比", d1 / d2); assert 6.0 < d1 / d2 < 6.5; ok("約1/6", round(d1 / d2), 6)
# 支え方（図7）
B7 = {nm: b for nm, _, b in figs.b7()}; w7 = figs.W7; ok("単純 45", B7["単純梁"].at("M", 3), w7 * 36 / 8); ok("固定 端 30", -B7["両端固定梁"].at("M", 0), w7 * 36 / 12); ok("固定 中央 15", B7["両端固定梁"].at("M", 3), w7 * 36 / 24)
ok("片持ち 45", -B7["片持ち梁"].at("M", 0), w7 * 9 / 2); ok("連続 支点 45", -B7["連続梁"].at("M", 6), w7 * 36 / 8); ok("連続 最大 9wL2/128", B7["連続梁"].peak()[0][0], 9 * w7 * 36 / 128, 1e-4); ok("25.3", round(9 * w7 * 36 / 128, 1), 25.3); ok("最大の位置 3L/8", B7["連続梁"].peak()[0][1], 2.25, 1e-3) if B7["連続梁"].peak()[0][1] < 6 else ok("最大の位置", 12 - B7["連続梁"].peak()[0][1], 2.25, 1e-3)
assert B7["単純梁"].at("M", 3) > 0 > B7["両端固定梁"].at("M", 0) and B7["片持ち梁"].at("M", 0) < 0 and B7["連続梁"].at("M", 6) < 0; n += 3
# 骨組（図3）：右へ動き、大梁は下へたわむ
r = figs.frame3().solve(); J = r.info["BC"]; assert J["ux"][0] > 0 and min(J["v"]) < 0; ok("水平の反力", -(r.react["A"][0] + r.react["D"][0]), 26, 1e-4); ok("鉛直の反力", r.react["A"][1] + r.react["D"][1], 60, 1e-4)
# 順梁・逆梁（図9）
H, slab, D = 3.0, 0.2, 0.6; ok("順梁 窓の上端", H - D, 2.4); ok("逆梁 窓の上端", H - slab, 2.8); ok("立ち上がり", D - slab, 0.4); ok("窓の高さは同じ", (H - slab) - (D - slab), H - D)
# 間違い（図12）
ok("45を分布に直す", 45 / 6, 7.5); w1 = Beam(6, [(0, "pin"), (6, "roller")], [("w", 0, 6, 7.5)]).solve(); p1 = Beam(6, [(0, "pin"), (6, "roller")], [("P", 3, 45)]).solve(); ok("分布の曲げ", w1.at("M", 3), 7.5 * 36 / 8); ok(" 33.75", 7.5 * 36 / 8, 33.75); ok("集中の曲げ", p1.at("M", 3), 45 * 6 / 4); ok(" 67.5", 45 * 6 / 4, 67.5); ok("半分", 33.75 / 67.5, 0.5)
# 練習問題（図13）
ok("幅", 1.25 * 2, 2.5); ok("w", 6 * 2.5, 15); m = Beam(8, [(0, "pin"), (8, "roller")], [("w", 0, 8, 15)]).solve(); ok("R", m.react[0][1], 60); ok("M", m.at("M", 4), 120); ok("M 公式", 15 * 64 / 8, 120); ok("柱の間隔", 2.5 * 3, 7.5)
print(f"== 照合 {n}件 すべて一致")
