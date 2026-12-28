# -*- coding: utf-8 -*-
"""水平剛性 — 本文と図の数値の照合（公式・ソルバー・別解の2通り以上）"""
import numpy as np, sympy as sp
from models import *
n = 0


def ok(name, a, b, tol=1e-3):
    global n; n += 1
    assert abs(a - b) <= tol * max(1, abs(b)), f"★NG {name}: {a} != {b}"; print(f"  OK  {name:<44} {a:.6g}")


# 1. 柱1本の水平剛性：公式とソルバー
for h in (2.0, 3.0, 4.0, 6.0):
    _, r = column(h, "fix"); ok(f"両端固定 h={h} K=12EI/h^3", 90 / r.disp_node["B"][0], 12 * EI / h**3)
    _, r = column(h, "pin"); ok(f"片方ピン h={h} K=3EI/h^3", 90 / r.disp_node["B"][0], 3 * EI / h**3)
_, r = column(4, "fix", top_rot=True); ok("片持ち δ=Ph^3/3EI", r.disp_node["B"][0], 90 * 64 / (3 * EI))
Q, h, E_I = sp.symbols("Q h EI", positive=True)
d = 2 * Q * (h / 2)**3 / (3 * E_I); assert sp.simplify(d - Q * h**3 / (12 * E_I)) == 0 and sp.simplify(Q / d - 12 * E_I / h**3) == 0; print("  OK  片持ち2本 → Qh^3/12EI（文字式）")
_, r = column(4, "fix"); ok("両端固定：中央の変位は上端の半分", -val(r, "AB", "v", 2), r.disp_node["B"][0] / 2); ok("両端固定：中央の M", val(r, "AB", "M", 2), 0)
ok("12 と 3 の比", 12 / 3, 4)
ok("6000 kN/m = 6 kN/mm", 6000 / 1000, 6)
# 2. 例題1
f, r = row([(4, "fix"), (4, "fix"), (4, "pin")], 90); K = [12 * EI / 64, 12 * EI / 64, 3 * EI / 64]
for a, b in zip(K, (6000, 6000, 1500)): ok("例題1 K", a, b)
ok("例題1 ΣK", sum(K), 13500)
for k, q in enumerate((40, 40, 10)): ok(f"例題1 柱{k+1} 負担", shear(r, f"c{k}"), q); ok(" 比例配分", 90 * K[k] / sum(K), q); ok(" K×δ", K[k] * 90 / sum(K), q)
dl = r.disp_node["t0"][0]; ok("例題1 δ(mm)", dl * 1000, 6.6667); ok(" 右端も同じ", r.disp_node["t2"][0], dl); ok(" h/δ", 4 / dl, 600); assert round(dl * 1000, 1) == 6.7
ok("力の合計", 40 + 40 + 10, 90); ok("12乗数", 12 * 32000 / 64, 6000); ok("4^3", 4**3, 64); ok("384000/64", 384000 / 64, 6000); ok("96000/64", 96000 / 64, 1500)
for k, (m0, m4) in enumerate(((80, 80), (80, 80), (0, 40))):
    ok(f"柱{k+1} 柱脚M", abs(val(r, f"c{k}", "M", 0)), m0); ok(f"柱{k+1} 柱頭M", abs(val(r, f"c{k}", "M", 4, "l")), m4)
ok("柱1 中央M", val(r, "c0", "M", 2), 0); ok("40×4/2", 40 * 4 / 2, 80); ok("10×4", 10 * 4, 40)
assert val(r, "c0", "M", 0) * val(r, "c0", "M", 4, "l") < 0; assert val(r, "c0", "M", 0) < 0  # 柱脚は左側(力の来る側)引張、柱頭は右側引張
w = 90 / (3 * 6000) * 1000; ok("例題1 柱3も12で計算(誤) 負担", 90 / 3, 30); ok(" 動き(mm)", w, 5)
# 3. 例題2（短い柱）と練習問題
f, r = row([(4, "fix"), (2, "fix")], 90); ok("例題2 4m", shear(r, "c0"), 10); ok("例題2 2m", shear(r, "c1"), 80); ok(" K比", (12 * EI / 8) / (12 * EI / 64), 8)
ok("K(2m)", 12 * EI / 8, 48000); ok("ΣK", 6000 + 48000, 54000); ok("δ(mm)", r.disp_node["t0"][0] * 1000, 90 / 54000 * 1000); assert round(90 / 54, 1) == 1.7
ok("M 4m", abs(val(r, "c0", "M", 0)), 20); ok("M 2m", abs(val(r, "c1", "M", 0)), 80); ok("20", 10 * 4 / 2, 20); ok("80", 80 * 2 / 2, 80)
f, r = row([(3, "fix"), (6, "fix")], 60); ok("練習 3m", shear(r, "c0"), 60 * 8 / 9); ok("練習 6m", shear(r, "c1"), 60 / 9); assert round(480 / 9, 1) == 53.3 and round(60 / 9, 1) == 6.7
ok("練習 K比", 6**3 / 3**3, 8); ok("練習 合計", 53.3 + 6.7, 60); ok("練習 M 3m", abs(val(r, "c0", "M", 0)), 80); ok("練習 M 6m", abs(val(r, "c1", "M", 0)), 20); assert abs(53.3 * 1.5 - 80) < .1 and abs(6.7 * 3 - 20) < .15
ok("216/27", 216 / 27, 8); ok("3の逆比 h^2 なら", 90 * 1 / 5, 18); ok(" h^2 なら短い柱", 90 * 4 / 5, 72)
# せん断変形も含めた倍率：600mm角、形状係数1.2、E/G=2.4、3m→1.5m（δ/Q＝h^3/12EI＋κh/GA を EI で割った形）
fl = lambda h, k=1.2, a=0.6: h**3 / 12 + k * 2.4 * (a**4 / 12) / a**2 * h
ok("せん断変形込みの倍率（8倍より小さい）", fl(3) / fl(1.5), 6.106); ok(" 曲げだけなら8倍", fl(3, 0) / fl(1.5, 0), 8); assert 1 < fl(3) / fl(1.5) < 8
# 4. 断面
ok("正方形 I の比", (2**4 / 12) / (1 / 12), 16); ok("面積の比", 2**2, 4); ok("85kN 断面積の比で(誤)", 85 / 5, 17); ok(" 大", 85 * 4 / 5, 68); ok("85kN I の比で(正)", 85 / 17, 5); ok(" 大", 85 * 16 / 17, 80)
x = np.linspace(-1, 1, 200001); num = np.trapezoid(2 * x**2, x); ok("一辺2 の I を数値積分", num, 2**4 / 12)
# 5. 梁も変形する門形（h=4, L=6, 柱脚固定, 梁の I＝柱の I の1.5倍）
f, r = row([(4, "fix"), (4, "fix")], 90, beam=1.5 * EI); K_ = 90 / r.disp_node["t0"][0]; f2, r2 = row([(4, "fix"), (4, "fix")], 90); K0 = 90 / r2.disp_node["t0"][0]
ok("かたい梁 K", K0, 12000); ok("梁も変形 K", K_, 8400); ok(" 比", K_ / K0, 0.7); ok(" たわみ角法の解 (6k+1)/(6k+4), k=1", 7 / 10, K_ / K0); ok(" 変位の比 約1.4", r.disp_node["t0"][0] / r2.disp_node["t0"][0], 1 / 0.7); assert abs(r.disp_node["t0"][2]) > 100 * abs(r2.disp_node["t0"][2])
# 6. 2層
f, r = two_story(); u1, u2 = r.disp_node["n10"][0] * 1000, r.disp_node["n20"][0] * 1000; ok("1階の層間変位", u1, 5); ok("2階の層間変位", u2 - u1, 6); ok("屋根の変位", u2, 11)
U = np.linalg.solve(np.array([[30000., -10000], [-10000, 10000]]), [40, 60]) * 1000; ok("ばね2本の解 1", U[0], 5); ok("ばね2本の解 2", U[1], 11)
ok("1階のせん断力", shear(r, "c10") + shear(r, "c11"), 100); ok("2階のせん断力", shear(r, "c20") + shear(r, "c21"), 60); ok("100/20000", 100 / 20000 * 1000, 5); ok("60/10000", 60 / 10000 * 1000, 6)
print(f"== {n}項目 すべて一致")
