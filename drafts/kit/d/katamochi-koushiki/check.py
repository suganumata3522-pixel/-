# -*- coding: utf-8 -*-
"""片持ち梁の公式 — 表の公式と例題の照合（公式と、梁の解析の2通り）"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from mech import Beam
n = 0


def ok(name, a, b, tol=2e-3):
    global n
    n += 1; good = abs(a - b) <= tol * max(1e-9, abs(b)); print(f"{'OK ' if good else '★NG'} {name}: {a:.6g} / {b:.6g}"); assert good, name


def rd(name, v, shown, unit):
    """v を unit の位で四捨五入すると shown になる"""
    global n
    n += 1; good = abs(v - shown) <= unit / 2 + 1e-9; print(f"{'OK ' if good else '★NG'} {name}: {v:.6g} → {shown}"); assert good, name


def cb(L, loads, ei): return Beam(L, [(0, "fix")], loads, EI=ei).solve()


# 1. 表の公式を、一般の値（L=3, P=5, w=4, a=1.2, M0=7, EI=50）で解析と比べる
L, P, w, a, M0, EI = 3.0, 5.0, 4.0, 1.2, 7.0, 50.0
T = {"先端集中": ([("P", L, P)], P * L, P, P * L ** 3 / 3 / EI, P * L ** 2 / 2 / EI),
     "途中集中": ([("P", a, P)], P * a, P, P * a * a * (3 * L - a) / 6 / EI, P * a * a / 2 / EI),
     "等分布": ([("w", 0, L, w)], w * L * L / 2, w * L, w * L ** 4 / 8 / EI, w * L ** 3 / 6 / EI),
     "三角形（付け根最大）": ([("tri", 0, L, w, 0)], w * L * L / 6, w * L / 2, w * L ** 4 / 30 / EI, w * L ** 3 / 24 / EI),
     "三角形（先端最大）": ([("tri", 0, L, 0, w)], w * L * L / 3, w * L / 2, 11 * w * L ** 4 / 120 / EI, w * L ** 3 / 8 / EI)}
e = 1e-4
for k, (ld, M, Q, dl, th) in T.items():
    b = cb(L, ld, EI); ok(k + " M", abs(b.at("M", 0)), M); ok(k + " Q", abs(b.at("Q", 1e-6)), Q); ok(k + " δ", abs(b.at("v", L)), dl); h = .02; ok(k + " θ", abs(b.at("v", L) - b.at("v", L - h)) / h, th, 1e-2)
b = cb(L, [("M", L, -M0)], EI); ok("モーメント荷重 M", abs(b.at("M", 1.0)), M0); ok("モーメント荷重 δ", abs(b.at("v", L)), M0 * L * L / 2 / EI); ok("モーメント荷重 θ", abs(b.at("v", L) - b.at("v", L - .01)) / .01, M0 * L / EI, 2e-2)
# 2. 例題（長さ2 m、H-200×100×5.5×8）
E = 205000 * 1840e4 * 1e-9; b1 = cb(2, [("P", 2, 6)], E); b2 = cb(2, [("w", 0, 2, 6)], E); b3 = cb(2, [("P", 2, 4), ("P", 1, 6)], E); b4 = cb(2, [("P", 1, 6)], E)
ok("例1 M", abs(b1.at("M", 0)), 12); ok("例1 Q", abs(b1.at("Q", 1)), 6); ok("例2 M", abs(b2.at("M", 0)), 12); ok("例2 Q", abs(b2.at("Q", 1e-6)), 12); ok("例3 M", abs(b3.at("M", 0)), 14); ok("例3 Q 付け根", abs(b3.at("Q", .5)), 10); ok("例3 Q 先", abs(b3.at("Q", 1.5)), 4)
rd("例1 δ 解析", abs(b1.at("v", 2)) * 1000, 4.2, .1); rd("例1 δ 公式", 6000 * 2000 ** 3 / (3 * 205000 * 1840e4), 4.2, .1); rd("例2 δ 解析", abs(b2.at("v", 2)) * 1000, 3.2, .1); rd("例2 δ 公式", 6 * 2000 ** 4 / (8 * 205000 * 1840e4), 3.2, .1)
d1, d2 = abs(b4.at("v", 1)) * 1000, abs(b4.at("v", 2)) * 1000; rd("途中 荷重位置", d1, .53, .01); rd("途中 先端", d2, 1.33, .01); rd("途中 傾き分", d2 - d1, .80, .01); rd("傾き", 6000 * 1000 ** 2 / (2 * 205000 * 1840e4), .000795, .000001); ok("例3 折れ点", abs(b3.at("M", 1.0)), 4); rd("θ(L-a)", 6000 * 1000 ** 2 / (2 * 205000 * 1840e4) * 1000, .80, .01)
ok("横の反力 10 kN の斜め 8・6", (8 ** 2 + 6 ** 2) ** .5, 10)
# 3. 長さ・単純梁・付け根の回転
rd("1.5^2", 1.5 ** 2, 2.3, .1); rd("1.5^3", 1.5 ** 3, 3.4, .1); rd("1.5^4", 1.5 ** 4, 5.1, .1)
s = Beam(2, [(0, "pin"), (2, "roller")], [("w", 0, 2, 6)], EI=E).solve(); ok("M 4倍", abs(b2.at("M", 0)) / abs(s.at("M", 1)), 4); ok("δ 9.6倍", abs(b2.at("v", 2)) / abs(s.at("v", 1)), 9.6)
s = Beam(2, [(0, "pin"), (2, "roller")], [("P", 1, 6)], EI=E).solve(); ok("集中 M 4倍", 12 / abs(s.at("M", 1)), 4); ok("集中 δ 16倍", abs(b1.at("v", 2)) / abs(s.at("v", 1)), 16)
ok("回転", .001 * 2000, 2.0); rd("合計", 4.2 + 2.0, 6.2, .1)
# 4. 練習問題
q1 = cb(1.5, [("P", 1.5, 8)], 1); q2 = cb(1.5, [("w", 0, 1.5, 8)], 1); ok("問1 M", abs(q1.at("M", 0)), 12); ok("問1 Q", abs(q1.at("Q", .5)), 8); ok("問2 M", abs(q2.at("M", 0)), 9); ok("問2 Q", abs(q2.at("Q", 1e-6)), 12); ok("問2 別", 8 * 1.5 * .75, 9)
print(f"== {n} 項目すべて一致")
