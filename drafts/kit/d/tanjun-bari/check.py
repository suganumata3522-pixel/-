# -*- coding: utf-8 -*-
"""単純梁 — 本文・図に出る数値の照合（手計算の式／骨組解析）"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from mech import Beam
n = 0


def ok(name, a, b, tol=1e-4):
    global n
    n += 1; good = abs(a - b) <= tol * max(1, abs(b)); print(f"{'OK ' if good else '★NG'} {name}: {a:.6g} / {b:.6g}"); assert good, name


def beam(L, loads, EI=1.0): return Beam(L, [(0, "pin"), (L, "roller")], loads, EI=EI).solve()
def mx(b, kind="M"): return max(abs(v) for v in getattr(b, kind))
def defl(b): return max(abs(v) for v in b.v)


# 例題1（図5〜7）
b = beam(6, [("P", 2, 30)])
ok("R_B = 30×2/6", b.react[6][1], 30 * 2 / 6); ok("R_B = 10", b.react[6][1], 10); ok("R_A = 20", b.react[0][1], 20); ok("横の反力 0", b.react[0][0], 0)
for x in (0.5, 1, 1.7): ok(f"左 Q=20 x={x}", b.at("Q", x), 20); ok(f"左 M=20x x={x}", b.at("M", x), 20 * x)
for x in (2.5, 4, 5.5): ok(f"右 Q=-10 x={x}", b.at("Q", x), 20 - 30); ok(f"右 M=20x-30(x-2) x={x}", b.at("M", x), 20 * x - 30 * (x - 2)); ok(f"右 M=60-10x x={x}", b.at("M", x), 60 - 10 * x)
ok("段差 30", b.at("Q", 2, "l") - b.at("Q", 2, "r"), 30); ok("最大M 40", mx(b), 40); ok("位置 2m", b.at("M", 2), 20 * 2); ok("Pab/L", 30 * 2 * 4 / 6, 40)
# 例題2（図8）
w = beam(6, [("w", 0, 6, 10)])
ok("合計 60", 10 * 6, 60); ok("反力 A 30", w.react[0][1], 30); ok("反力 B 30", w.react[6][1], 30)
for x in (0, 1, 2, 3, 4.5): ok(f"Q=30-10x x={x}", w.at("Q", x), 30 - 10 * x); ok(f"M=30x-5x2 x={x}", w.at("M", x), 30 * x - 5 * x**2)
ok("反力分 90", 30 * 3, 90); ok("左半分の荷重 30", 10 * 3, 30); ok("荷重分 45", 30 * 1.5, 45); ok("最大M 45", mx(w), 90 - 45); ok("wL2/8", 10 * 6**2 / 8, 45)
# 公式（図9・図12・表）。EI=1
for name, bm, M, D in (("中央集中", beam(6, [("P", 3, 30)]), 30 * 6 / 4, 30 * 6**3 / 48), ("等分布", w, 10 * 6**2 / 8, 5 * 10 * 6**4 / 384)): ok(name + " M", mx(bm), M); ok(name + " たわみ", defl(bm), D, 1e-3)
ok("R_A=Pb/L", b.react[0][1], 30 * 4 / 6); ok("R_B=Pa/L", b.react[6][1], 30 * 2 / 6); ok("a=b=L/2 で PL/4", 30 * 3 * 3 / 6, 30 * 6 / 4)
# 荷重の集まり方（図10）
c = beam(6, [("P", 3, 60)]); e = beam(6, [("P", 0.5, 60)])
ok("中央60kN M 90", mx(c), 90); ok("60×6÷4", 60 * 6 / 4, 90); ok("2倍", mx(c) / mx(w), 2); ok("中央 最大Q 30", mx(c, "Q"), 30)
ok("支点から0.5m 反力 55", e.react[0][1], 55); ok("最大Q 55", mx(e, "Q"), 55); ok("最大M 27.5", mx(e), 27.5)
# スパン（図11）：w と EI が同じ
w9, w12 = beam(9, [("w", 0, 9, 10)]), beam(12, [("w", 0, 12, 10)])
ok("1.5L M 2.25倍", mx(w9) / mx(w), 2.25); ok("1.5L たわみ 約5.1倍", round(defl(w9) / defl(w), 1), 5.1); ok("2L M 4倍", mx(w12) / mx(w), 4); ok("2L たわみ 16倍", defl(w12) / defl(w), 16, 1e-3)
# たわみの例題
d = 5 * 10 * 6000**4 / (384 * 205000 * 7210e4); ok("たわみ 11.4mm", round(d, 1), 11.4)
ok("解析のたわみ", defl(beam(6000, [("w", 0, 6000, 10)], EI=205000 * 7210e4)), d, 1e-3); ok("約1/525", abs(6000 / d - 525) < 3, True)
# 重ね合わせ（図13）
s = beam(6, [("w", 0, 6, 10), ("P", 2, 30)])
ok("等分布 2mで40", w.at("M", 2), 40); ok("合計 80", s.at("M", 2), 80); ok("最大も80（85ではない）", mx(s), 80); ok("最大値どうしの和", 40 + 45, 85)
# 練習問題（図15・16）
q = beam(8, [("P", 3, 24)])
ok("R_B 9", q.react[8][1], 24 * 3 / 8); ok(" =9", q.react[8][1], 9); ok("R_A 15", q.react[0][1], 15); ok("Q 左 15", q.at("Q", 1), 15); ok("Q 右 -9", q.at("Q", 6), -9)
ok("最大M 45", mx(q), 15 * 3); ok("右から", 9 * 5, 45); ok("公式", 24 * 3 * 5 / 8, 45)
print(f"== 照合 {n}件 すべて一致")
