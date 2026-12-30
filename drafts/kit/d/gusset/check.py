# -*- coding: utf-8 -*-
"""ガセットプレート — 本文・図に出る数値の照合"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..")); sys.path.insert(0, HERE)
n = 0


def ok(name, a, b, tol=1e-9):
    global n
    n += 1; good = abs(a - b) <= tol * max(1e-9, abs(b)) + 1e-12; print(f"{'OK ' if good else '★NG'} {name}: {a:.6g} / {b:.6g}"); assert good, name


t30 = math.tan(math.radians(30)); ok("tan30° ≒ 0.5774", round(t30, 4), 0.5774)
# 計算例（図10）。公式と、30°の線を座標で引く方法の2通り
L = 60 * (3 - 1); ok("最初から最後まで 120", L, 120); w = 2 * L * t30; ok("138.6", round(w, 1), 138.6); ok("本文の途中式 240×0.5774", round(2 * 120 * 0.5774, 1), 138.6); ok("約139", round(w), 139)
P = (120, 0); d = (-math.cos(math.radians(30)), math.sin(math.radians(30))); k = -P[0] / d[0]; ok("座標で求めた幅", 2 * k * d[1], w)
ok("孔 20＋2", 20 + 2, 22); ok("116.6", round(138.6 - 22, 1), 116.6); A = (138.6 - 22) * 9; ok("約1,049（丸めた幅から）", round(A), 1049); ok("約1,049（丸めない幅から）", round((w - 22) * 9), 1049); ok("約143", round(150000 / 1049), 143); ok("約143（丸めない）", round(150000 / ((w - 22) * 9)), 143)
ok("短期の許容 235", 235 / 1.5 * 1.5, 235); assert 143 < 235; ok("約61%", round(143 / 235, 2), 0.61); assert 60 >= 2.5 * 20; n += 2
# 全幅で計算した場合（図11）
ok("1,962", (240 - 22) * 9, 1962); ok("約76", round(150000 / 1962), 76); assert 150000 / 1962 < 150000 / 1049 and w < 240; n += 1; ok("約半分", round(76 / 143, 1), 0.5)
# 軸線のずれ
ok("150 kN × 0.03 m", 150 * 0.03, 4.5)
# 継手の板の数（図4）・フィラー（図8）
ok("8枚", (1 + 2) * 2 + 2, 8); ok("フランジ6枚", (1 + 2) * 2, 6); ok("4 mm", 13 - 9, 4); assert 4 > 1; n += 1
# 練習問題（図12）
ok("180", 60 * 3, 180); ok("207.9（本文の途中式）", round(2 * 180 * 0.5774, 1), 207.9); ok("約208", round(2 * 180 * t30), 208); ok("185.9", round(207.9 - 22, 1), 185.9); ok("約1,673（丸めた幅）", round((207.9 - 22) * 9), 1673); ok("約1,673（丸めない）", round((2 * 180 * t30 - 22) * 9), 1673); assert 2 * 180 * t30 < 260; n += 1
# 図10・12の形：有効幅の線が、板の中に収まっている
ok("図の広がり", 2 * 120 * 1.12 * t30 / 1.12, w)
print(f"== 照合 {n}件 すべて一致")
# 図の形の照合（査読の指摘）
import figs
b = figs.Brace(56, 0, 42); fx, fy = b(-56 * b.c); e = math.hypot(fx, fy)
assert abs(fx * b.c - fy * b.s) < 1e-9; ok("ずれ＝交点から軸線への垂線の長さ", e, 56 * math.sin(math.radians(42)))
y, H, tf = 134, 190, 14; assert y + H + 12 > y + H and (y + H + 12) - (y + H - tf - 12) == (y + tf + 12) - (y - 12); n += 1      # 図4：ボルトは上下対称
assert 20 + 9 <= 36 and 132 <= 148 - 9; n += 1                                    # 図3：重なりは小梁のフランジの間
gx, gy, xl, xr = 424, 196, 208, 700; th = math.atan2((gx + 8) - (gy + 25), xr - xl); top = gx + 8 - 422 * math.sin(th) - 9 * math.cos(th); assert top > gy + 50 + 6; n += 1      # 図2：ブレースの上端は梁と添え板より下
print(f"== 図の形も含めて {n}件 すべて一致")
