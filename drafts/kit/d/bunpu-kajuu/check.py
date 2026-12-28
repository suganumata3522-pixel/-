# -*- coding: utf-8 -*-
"""分布荷重と置き換え — 本文と図に出る数値の照合"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np, sympy as sp
from mech import Beam, Frame, val
S = [(0, "pin"), (6, "roller")]; n = 0


def ok(name, a, b, tol=1e-3):
    global n; n += 1; print("%-44s %11.4f  %11.4f" % (name, a, b)); assert abs(a - b) <= tol * max(1, abs(b)), name


def area(fn, a, b):
    """分布の面積と、左端からの図心（数値積分）"""
    x = np.linspace(a, b, 20001); y = np.array([fn(v) for v in x]); A = np.trapezoid(y, x) if hasattr(np, "trapezoid") else np.trapz(y, x)
    X = (np.trapezoid(x * y, x) if hasattr(np, "trapezoid") else np.trapz(x * y, x)) / A; return A, X


# 単位の流れ（図2）: 5 kN/m2 × 2 m = 10 kN/m、× 6 m = 60 kN
ok("線の荷重", 5 * 2, 10); ok("合計", 10 * 6, 60)
# 1 m ごとの帯で確かめる（置き換えてよい理由）
ok("帯のモーメントの和", sum(10 * (k + .5) for k in range(6)), 180); ok("合力のモーメント", 60 * 3, 180)

# 三角形の図心：3つに分ける説明 4d = (L/2+d/2) + d/2 + 2(L/4)
L, d, w0, x = sp.symbols("L d w0 x", positive=True)
s = sp.solve(sp.Eq(4 * d, (L / 2 + d / 2) + d / 2 + 2 * L / 4), d)[0]; assert sp.simplify(s - L / 3) == 0
assert sp.simplify(L - sp.integrate(w0 * x / L * x, (x, 0, L)) / sp.integrate(w0 * x / L, (x, 0, L)) - L / 3) == 0
assert sp.integrate(w0 * x / L, (x, 0, L)) == w0 * L / 2
ok("小三角形の面積比(左)", .5 * .5 * .5 / .5, .25); ok("長方形の面積比", .5 * .5 / .5, .5)

# 例題1 三角形分布
A, X = area(lambda v: 2 * v, 0, 6); ok("例1 W", A, 36); ok("例1 位置", X, 4); ok("例1 右から", 6 - X, 2)
b = Beam(6, S, [("tri", 0, 6, 0, 12)]).solve(); r = Beam(6, S, [("P", 4, 36)]).solve()
ok("例1 RA", b.react[0][1], 12); ok("例1 RB", b.react[6][1], 24); ok(" 置換RA", r.react[0][1], 12); ok(" 置換RB", 36 * 4 / 6, 24)
ok("公式 RA=w0L/6", 12 * 6 / 6, 12); ok("公式 RB=w0L/3", 12 * 6 / 3, 24)
x0 = math.sqrt(12); ok("例1 Q=0", x0, 3.46, 2e-3); (M, xm), _ = b.peak(); ok("例1 M", M, 12 * x0 - x0**3 / 3); ok("例1 M=27.7", M, 27.7); ok("例1 xm", xm, x0)
ok("公式 M", 12 * 36 / (9 * math.sqrt(3)), M); ok("公式 x", 6 / math.sqrt(3), xm); ok("8×3.46", 8 * x0, 27.7); ok("12xm=41.57", 12 * x0, 41.57); ok("xm^3/3=13.86", x0**3 / 3, 13.86); ok("41.57-13.86=27.71", 41.57 - 13.86, 27.71)
for v in (1, 2, 3, 5): ok(f" Q({v})", b.at("Q", v), 12 - v**2); ok(f" M({v})", b.at("M", v), 12 * v - v**3 / 3)
ok("例1 中央 M", b.at("M", 3), 27); ok("例1 右端Q", b.at("Q", 6), -24); ok("置き換えたときのM", r.peak()[0][0], 48)

# 例題2 台形
A, X = area(lambda v: 6 + v, 0, 6); ok("例2 W", A, 54); ok("例2 図心", X, (36 * 3 + 18 * 4) / 54)
ok("例2 図心=3.33", X, 3.33, 2e-3); ok("例2 四角", 6 * 6, 36); ok("例2 三角", (12 - 6) * 6 / 2, 18)
b2 = Beam(6, S, [("tri", 0, 6, 6, 12)]).solve(); ok("例2 RA", b2.react[0][1], 24); ok("例2 RB", b2.react[6][1], 30); ok(" 手計算RB", (36 * 3 + 18 * 4) / 6, 30); ok(" 36*3+18*4", 36 * 3 + 18 * 4, 180)
ok(" 別々 RA", 18 + 6, 24); ok(" 別々 RB", 18 + 12, 30)

# 置き換えの可否
w = Beam(6, S, [("w", 0, 6, 10)]).solve(); p = Beam(6, S, [("P", 3, 60)]).solve()
ok("w RA", w.react[0][1], 30); ok("P RA", p.react[0][1], 30); ok("w M", w.peak()[0][0], 45); ok("P M", p.peak()[0][0], 90); ok("wL2/8", 10 * 36 / 8, 45); ok("PL/4", 60 * 6 / 4, 90)
ok("切断 正", w.at("M", 2), 40); ok(" 手計算", 30 * 2 - 20 * 1, 40); ok("切断 誤", p.at("M", 2), 60)
ok("切断 Q 正", w.at("Q", 2), 10); ok("切断 Q 誤", p.at("Q", 2), 30)

# 例題3 一部だけの等分布
c = Beam(6, S, [("w", 0, 3, 12)]).solve(); q = Beam(6, S, [("P", 1.5, 36)]).solve()
ok("例3 RA", c.react[0][1], 27); ok("例3 RB", c.react[6][1], 9); ok(" 36*1.5/6", 36 * 1.5 / 6, 9); (M, xm), _ = c.peak(); ok("例3 xm", xm, 2.25); ok("例3 M", M, 30.375); ok("例3 手計算", 27 * 2.25 - 27 * 1.125, 30.375); ok(" 12*2.25", 12 * 2.25, 27)
ok(" 27*2.25=60.75", 27 * 2.25, 60.75); ok("例3 丸め", 30.375, 30.4); ok("例3 M(3)", c.at("M", 3), 27); ok("例3 9*3", 9 * 3, 27); ok("例3 置換 M", q.peak()[0][0], 40.5)
for v in (3, 4, 5): ok(f" 範囲外は一致 {v}", c.at("M", v), q.at("M", v)); ok(f" Qも一致 {v}", c.at("Q", v), q.at("Q", v))

# 例題4 モーメント荷重（時計回り 24 → solver は反時計＋なので −24）
m = Beam(6, S, [("M", 3, -24)]).solve(); ok("例4 RA(下向き)", m.react[0][1], -4); ok("例4 RB(上向き)", m.react[6][1], 4)
ok("例4 M左", m.at("M", 3, "l"), -12); ok("例4 M右", m.at("M", 3, "r"), 12); ok("例4 段差", m.at("M", 3, "r") - m.at("M", 3, "l"), 24); ok("例4 Q", m.at("Q", 1), -4)
ok("例4 左は上へ", float(np.sign(np.interp(1.5, m.x, m.v))), 1); ok("例4 右は下へ", float(np.sign(np.interp(4.5, m.x, m.v))), -1)
m2 = Beam(6, S, [("M", 1.5, -24)]).solve(); ok("位置を変えても反力は同じ", m2.react[6][1], 4)

# 練習問題 土圧を受ける壁
fr = Frame().node("A", 0, 0).node("B", 0, 3).member("k", "A", "B").support("A", "fix").udl("k", 30, 0, 3, w2=0, direction="right"); rr = fr.solve()
A, X = area(lambda z: 10 * z, 0, 3); ok("練 合力", A, 45); ok("練 底から", 3 - X, 1); ok("練 水平反力", rr.react["A"][0], -45); ok("練 付け根M", abs(rr.react["A"][2]), 45); ok(" 45*1", 45 * 1, 45); ok(" 30*1", 30 * 1, 30)
ok("練 半分の深さ", abs(val(rr, "k", "M", 1.5)), 5.625); ok(" 手計算", 15 * 1.5 / 2 * 1.5 / 3, 5.625); ok(" 11.25", 15 * 1.5 / 2, 11.25); ok(" 1/8", 45 / 8, 5.625); ok(" 深さ1.5mの強さ", 30 / 3 * 1.5, 15); ok("例2 図心の割り算", 180 / 54, 3.33, 2e-3)
ok("3.464の3乗/3", 3.464**3 / 3, 13.86); ok("12×3.464", 12 * 3.464, 41.57); ok("27×1.5", 27 * 1.5, 40.5); ok("帯の距離の和", .5 + 1.5 + 2.5 + 3.5 + 4.5 + 5.5, 18)
ok("36×4", 36 * 4 / 6, 24); ok("36×1.5", 36 * 1.5, 54); ok("24÷6", 24 / 6, 4); ok("-12+24", -4 * 3 + 24, 12); ok("108+72", 36 * 3 + 18 * 4, 108 + 72)
# 図6 右端からの距離（L=1）
ok("① L/2+d/2", 1 - 1 / 3, 1 / 2 + 1 / 6); ok("② L/4", 1 - .75, .25); ok("③ d/2", 1 - 5 / 6, 1 / 6)
# 置き換えの条件：不静定では反力が変わる／離れた荷重を全部1本にすると中央の M が変わる
S1 = [(0, "fix"), (6, "roller")]; ok("不静定 分布の反力", Beam(6, S1, [("w", 0, 6, 10)]).solve().react[6][1], 22.5); ok("不静定 置換の反力", Beam(6, S1, [("P", 3, 60)]).solve().react[6][1], 18.75)
S2 = [(0, "fix")]; ok("片持ち 固定端M", Beam(6, S2, [("w", 0, 6, 10)]).solve().at("M", 0), Beam(6, S2, [("P", 3, 60)]).solve().at("M", 0))
two = Beam(6, S, [("w", 0, 2, 12), ("w", 4, 6, 12)]).solve(); tp = Beam(6, S, [("P", 1, 24), ("P", 5, 24)]).solve()
ok("2か所 中央M", two.at("M", 3), 24); ok("2か所 別々に置換", tp.at("M", 3), 24); ok("2か所 全部1本", Beam(6, S, [("P", 3, 48)]).solve().peak()[0][0], 72)
print("すべて一致", n, "件")
