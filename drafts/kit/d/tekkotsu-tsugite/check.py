# -*- coding: utf-8 -*-
"""鉄骨の継手と仕口 — 数値の照合（図・本文とは別に計算する）"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from mech import Beam, Frame, val
n = 0


def ok(name, a, b, tol=1e-9):
    global n; n += 1
    assert abs(a - b) <= tol, f"不一致 {name}: {a} と {b}"; print(f"  一致 {name}: {a:.5g}")


q = Beam(8, [(0, "fix"), (8, "fix")], [("w", 0, 8, 30)]).solve()
ok("固定梁 端の曲げ", abs(float(q.at("M", 0))), 30 * 64 / 12, .5); ok("固定梁 1 m の曲げ", abs(float(q.at("M", 1))), 55, .5); ok("固定梁 中央", abs(float(q.at("M", 4))), 80, .5); ok("1 m と端の比 約1/3", 55 / 160, 1 / 3, .02)
# 地震：門形の骨組に水平力をかけ、梁の曲げが直線で、端から1 m が 3/4 になること
fr = Frame(); fr.node("A", 0, 0).node("C", 0, 4).node("D", 8, 4).node("B", 8, 0); [fr.member(*m, EI=9.7e3, EA=1.3e6) for m in (("c1", "A", "C"), ("b", "C", "D"), ("c2", "D", "B"))]; fr.support("A", "fix").support("B", "fix").nodal("C", fx=50).nodal("D", fx=50); r = fr.solve()
ok("地震 1 m の曲げ／端の曲げ", float(val(r, "b", "M", 1, "l")) / float(val(r, "b", "M", 0, "r")), .75, 1e-3)
ok("柱の継手 床から1 m（階高4 m・真ん中が0）", 100 * (2 - 1) / 2, 50)
ok("12 m の梁を3つに", 1 + 10 + 1, 12)
# 設計例
H, B, tw, tf = 400, 200, 8, 13; j = H - tf; ok("フランジの中心間", j, 387); Ff = 120e6 / j; ok("フランジの力 kN", Ff / 1e3, 310, .5)
A20, A22 = math.pi * 20 ** 2 / 4, math.pi * 22 ** 2 / 4; q20 = .3 * 500 * A20; q22 = .3 * 500 * A22; ok("M20 1面 長期 kN", q20 / 1e3, 47.1, .05); ok("M20 2面 短期 kN", q20 * 3 / 1e3, 141, .5); ok("M22 1面 長期 kN", q22 / 1e3, 57.0, .05); ok("M22 2面 短期 kN", q22 * 3 / 1e3, 171, .5)
ok("本数の比", Ff / (q20 * 3), 2.2, .05); nb = math.ceil(Ff / (q20 * 3)); ok("必要本数", nb, 3); ok("2列にそろえる", 2 * math.ceil(nb / 2), 4)
ao, ai, an = (200 - 2 * 22) * 9, 2 * (80 - 22) * 9, (200 - 2 * 22) * 13; ok("外側の添え板", ao, 1404); ok("内側の添え板", ai, 1044); ok("添え板の合計", ao + ai, 2448); ok("フランジの有効断面", an, 2028); assert ao + ai > an
ok("内側の添え板の応力度", Ff / 2 / ai, 148, .6); ok("外側の添え板の応力度", Ff / 2 / ao, 110, .6); assert Ff / 2 / ai < 235
ok("フランジの上限 kN", 235 * an / 1e3, 477, .5); ok("全強の比", 235 * an / (q20 * 3), 3.4, .05); ok("全強の本数", math.ceil(235 * an / (q20 * 3)), 4)
ok("ウェブ 90 kN の比", 90e3 / (q20 * 3), .64, .005)
# 決まり
mis = lambda t: 1.5 if t <= 15 else min(t / 10, 3); ok("食い違い 12 mm", mis(12), 1.5); ok("食い違い 19 mm", mis(19), 1.9); ok("食い違い 32 mm", mis(32), 3)
tmp = lambda m, k=3: max(math.ceil(m / k), 2); ok("仮ボルト 12本の群", tmp(12), 4); ok("仮ボルト 4本の群", tmp(4), 2); ok("混用 6本の群", tmp(6, 2), 3)
# 練習問題
F2 = 200e6 / (500 - 16); ok("問2 フランジの力 kN", F2 / 1e3, 413, .5); ok("問2 本数の比", F2 / (q22 * 3), 2.4, .05); ok("問2 本数", 2 * math.ceil(math.ceil(F2 / (q22 * 3)) / 2), 4)
print(f"== 照合 {n}件 すべて一致")
