# -*- coding: utf-8 -*-
"""細長比 — 本文・図に出る数値の照合（λ から求める式と、オイラーの座屈荷重からの2通り）"""
import math
E = 205000; n = 0


def ok(name, a, b, tol=1e-6):
    global n
    n += 1; good = abs(a - b) <= tol * max(1, abs(b)); print(f"{'OK ' if good else '★NG'} {name}: {a:.6g} / {b:.6g}"); assert good, name


def rd(name, v, shown, unit):
    """v を unit の位で四捨五入すると shown になる"""
    global n
    n += 1; good = abs(v - shown) <= unit / 2 + 1e-9; print(f"{'OK ' if good else '★NG'} {name}: {v:.6g} → {shown}"); assert good, name


r12 = math.sqrt(12); rd("√12", r12, 3.464, .001)
rd("割りばし i", 5 / r12, 1.44, .01); rd("割りばし λ", 200 / (5 / r12), 139, 1); ok("丸太 i", 200 / 4, 50); ok("丸太 λ", 2000 / 50, 40); ok("円の i=D/4", math.sqrt((math.pi * 200 ** 4 / 64) / (math.pi * 200 ** 2 / 4)), 50)
A, Ix, Iy = 63.5, 4720, 1600; ix, iy = math.sqrt(Ix / A), math.sqrt(Iy / A)
rd("ix", ix, 8.62, .01); rd("iy", iy, 5.02, .01); rd("λx", 400 / ix, 46, 1); rd("λy", 400 / iy, 80, 1); rd("途中支え", 200 / iy, 40, 1); rd("λ200 の長さ m", 200 * iy / 100, 10, 1); rd("自由端 λ", 800 / iy, 159, 1); rd("単位違い", 4 / 5.02, .8, .1)
for d, i, l in ((90, 26.0, 104), (105, 30.3, 89), (120, 34.6, 78)): rd(f"{d}角 i", d / r12, i, .1); rd(f"{d}角 λ", 2700 / (d / r12), l, 1); rd(f"{d}角 √(I/A)", math.sqrt((d ** 4 / 12) / d ** 2), i, .1)
rd("105角 λ150 の長さ", 150 * 105 / r12 / 1000, 4.5, .1)
s = lambda l: math.pi ** 2 * E / l ** 2
for l, v in ((80, 316), (120, 141), (200, 51), (150, 90)): rd(f"σcr λ{l}", s(l), v, 1)
i = 50.0; L = 120 * i; ok("Pcr/A と一致", math.pi ** 2 * E * (6350 * i * i) / L ** 2 / 6350, s(120)); ok("2倍で1/4", s(200) / s(100), .25)
rd("増幅 λ80", 1 / (1 - 40 / s(80)), 1.1, .1); rd("増幅 λ200", 1 / (1 - 40 / s(200)), 4.8, .1)
for F, v in ((235, 120), (325, 102)): rd(f"Λ F{F}", math.pi * math.sqrt(E / (.6 * F)), v, 1); ok("Λ で 0.6F", s(math.pi * math.sqrt(E / (.6 * F))), .6 * F)
ok("0.6F", .6 * 235, 141); rd("平鋼 i", 6 / r12, 1.73, .01); rd("平鋼 λ", 3000 / (6 / r12), 1700, 100); rd("3000÷1.73", 3000 / 1.73, 1700, 100)
rd("問1", 105 / 3.464, 30.3, .1); rd("問2", 3000 / 30.3, 99, 1); ok("150以下", float(3000 / 30.3 <= 150), 1.0); ok("λ40 は降伏が先", float(s(40) > 325), 1.0)
print(f"== {n} 項目すべて一致")
