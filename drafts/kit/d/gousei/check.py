# -*- coding: utf-8 -*-
"""剛性 — 本文・図に出る数値の照合（公式と、梁の解析の2通り）"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from mech import Beam
n = 0


def ok(name, a, b, tol=1e-6):
    global n
    n += 1; good = abs(a - b) <= tol * max(1, abs(b)); print(f"{'OK ' if good else '★NG'} {name}: {a:.6g} / {b:.6g}"); assert good, name


def rd(name, v, shown, unit):
    """v を unit の位で四捨五入すると shown になる"""
    global n
    n += 1; good = abs(v - shown) <= unit / 2 + 1e-9; print(f"{'OK ' if good else '★NG'} {name}: {v:.6g} → {shown}"); assert good, name


ES, EG = 205000, 7000
ok("A の剛性", 60 / 1, 60); ok("ばねA", 10 / 2, 5); ok("ばねB", 10 / 5, 2)
rd("H300 EI (10^13)", ES * 7.21e7 / 1e13, 1.48, .01); rd("H300 EI kN・m2", ES * 7.21e7 / 1e9, 14800, 100); ok("1 kN・m2", 1000 * 1000 ** 2, 1e9)
I1, I2 = 120 * 240 ** 3 / 12, 240 * 120 ** 3 / 12
ok("I 立て", I1, 138.24e6); ok("I 寝かせ", I2, 34.56e6); ok("4倍", I1 / I2, 4); rd("EI 立て", EG * I1 / 1e9, 968, 1); rd("EI 寝かせ", EG * I2 / 1e9, 242, 1)
for I, s in ((I1, 6.9), (I2, 27.6)):
    rd("δ 公式", 5000 * 4000 ** 3 / (48 * EG * I), s, .1); b = Beam(4, [(0, "pin"), (4, "roller")], [("P", 2, 5)], EI=EG * I / 1e9).solve(); rd("δ 解析", max(abs(v) for v in b.v) * 1000, s, .1)
rd("E の比", ES / EG, 29, 1); ok("I スギ cm4", I1 / 1e4, 13824); rd("I の比", 13824 / 1840, 7.5, .1); rd("EI H200", ES * 1840e4 / 1e9, 3770, 10); rd("3.9倍", ES * 1840e4 / (EG * I1), 3.9, .1); rd("29÷7.5", ES / EG / (13824 / 1840), 3.9, .1)
A = math.pi * 100; rd("A", A, 314, 1); rd("EA kN", ES * 314 / 1000, 64400, 100); rd("EA/L", ES * A / 4000 / 1000, 16.1, .1); rd("64400/4000", 64400 / 4000, 16.1, .1); rd("8m", ES * A / 8000 / 1000, 8.1, .1); ok("EA N", ES * 314, 64370000); rd("9.68e11", EG * I1 / 1e11, 9.68, .01); rd("3.77e12", ES * 1.84e7 / 1e12, 3.77, .01); ok("C の面積", 40 * 2 / 2 + 40 * 10, 440); rd("2m", ES * A / 2000 / 1000, 32.2, .1)
for L, s in ((2, .5), (4, 1.0), (8, 2.0)): rd(f"伸び {L}m", 16.1 / (ES * A / (L * 1000) / 1000), s, .1)
k = [1 / 4 ** 3, 1 / 4 ** 3, 1 / 2 ** 3]; ok("8倍", k[2] / k[0], 8)
for i, s in enumerate((10, 10, 80)): ok(f"柱{i + 1}", 100 * k[i] / sum(k), s)
rd("鋼板 EI", ES * 100 * 6 ** 3 / 12 / 1e9, .37, .01); rd("スギ板 EI", EG * 100 * 30 ** 3 / 12 / 1e9, 1.58, .01); ok("高さ2倍", (2 ** 3) / 1, 8); ok("剛性2倍のたわみ", 1 / 2, .5)
print(f"== {n} 項目すべて一致")
