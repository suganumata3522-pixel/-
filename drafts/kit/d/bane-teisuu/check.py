# -*- coding: utf-8 -*-
"""ばね定数 — 本文・図に出る数値の照合"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from mech import Frame, Beam, val
import figs
n = 0; E = 205000; I1, I2 = 1.84e7, 7.21e7


def ok(name, a, b, tol=1e-6):
    global n
    n += 1; good = abs(a - b) <= tol * max(1e-9, abs(b)) + 1e-9; print(f"{'OK ' if good else '★NG'} {name}: {a:.6g} / {b:.6g}"); assert good, name


def rnd(name, a, b, k): ok(name, round(a, k), b)      # 丸めた値の照合（k=小数の桁）


def bars(nodes, mems, sup, load):
    """別の求め方：ばねを、両端ピンの棒（EA/L＝ばね定数）に置き換えて剛性マトリクス法で解く。単位 N, mm"""
    fr = Frame(); [fr.node(k, *v) for k, v in nodes.items()]
    for m, (i, j, k, hinge) in mems.items(): L = math.dist(nodes[i], nodes[j]); fr.member(m, i, j, EI=1e11 if not hinge else 1e8, EA=k * L, hinge_i=hinge, hinge_j=hinge)
    for a, kw in sup.items(): fr.support(a, **kw)
    for a, kw in load.items(): fr.nodal(a, **kw)
    return fr, fr.solve()


# 定義・グラフ・単位（図1〜3）
ok("1000÷5", 1000 / 5, 200); ok("200×5＝1000", 200 * 5, 1000); ok("500 N/mm は 2 mm", 1000 / 500, 2); ok("傾き", (720 - 520) / (3.6 - 2.6), 200)
ok("1 N/mm ＝ 1000 N/m", 1 / 1e-3, 1000); ok("1 N/mm ＝ 1 kN/m", (1 / 1000) / 1e-3, 1); ok("200 N/mm ＝ 0.2 kN/mm", 200 / 1000, 0.2); ok("200 N/mm → N/m", 200 * 1000, 200000); ok("200,000 N ＝ 200 kN", 200000 / 1000, 200); ok("1 kN/mm ＝ 100万 N/m", 1000 * 1000, 1e6)
# 並列（図4）：棒の 0.6 の位置に 10 kN。棒は傾かず 20 mm 下がる
ok("k", 200 + 300, 500); ok("伸び", 10000 / 500, 20); ok("力 200側", 200 * 20, 4000); ok("力 300側", 300 * 20, 6000); ok("合計", 4000 + 6000, 10000); ok("比 2:3", 4000 / 6000, 2 / 3); ok("傾かない位置", 4000 * 0.6, 6000 * 0.4)
fr, r = bars({"A": (0, 1000), "B": (1000, 1000), "a": (0, 0), "p": (600, 0), "b": (1000, 0)}, {"s1": ("a", "A", 200, True), "s2": ("b", "B", 300, True), "g1": ("a", "p", 1e4, False), "g2": ("p", "b", 1e4, False)}, {"A": dict(kind="pin"), "B": dict(kind="pin"), "a": dict(kind="rollerx")}, {"p": dict(fy=-10000)})
ok("解析 4 kN", val(r, "s1", "N", 500), 4000, 1e-4); ok("解析 6 kN", val(r, "s2", "N", 500), 6000, 1e-4); ok("解析 左の沈み 20 mm", -r.info["g1"]["v"][0], 20, 1e-3); ok("解析 右の沈み 20 mm", -r.info["g2"]["v"][-1], 20, 1e-3)
# 直列（図5）
ok("5/600", 1 / 200 + 1 / 300, 5 / 600); ok("1/120", 5 / 600, 1 / 120); ok("k", 1 / (1 / 200 + 1 / 300), 120); ok("上 50", 10000 / 200, 50); rnd("下 33.3", 10000 / 300, 33.3, 1); rnd("合計 83.3", 10000 / 200 + 10000 / 300, 83.3, 1); rnd("120から", 10000 / 120, 83.3, 1); assert 120 < 200 < 300 < 500; n += 1
fr, r = bars({"A": (0, 0), "j": (100, 0), "b": (200, 0)}, {"s1": ("A", "j", 200, False), "s2": ("j", "b", 300, False)}, {"A": dict(kind="fix")}, {"b": dict(fx=10000)}); ok("解析 直列の節点 50 mm", r.info["s1"]["ux"][-1], 50, 1e-4); rnd("解析 直列の端 83.3 mm", r.info["s2"]["ux"][-1], 83.3, 1); ok("解析 力 上", val(r, "s1", "N", 50), 10000, 1e-4); ok("解析 力 下", val(r, "s2", "N", 50), 10000, 1e-4)
# 物の両側のばね（図6左）
fr, r = bars({"A": (0, 0), "m": (100, 0), "B": (200, 0)}, {"s1": ("A", "m", 200, False), "s2": ("m", "B", 300, False)}, {"A": dict(kind="fix"), "B": dict(kind="fix")}, {"m": dict(fx=10000)}); ok("解析 両側のばね 20 mm", r.info["s1"]["ux"][-1], 20, 1e-4); ok("左 引張 4 kN", val(r, "s1", "N", 50), 4000, 1e-4); ok("右 圧縮 6 kN", val(r, "s2", "N", 50), -6000, 1e-4)
# 建物（図7）：1層は3本の柱頭が同じだけ動く／2層で屋根だけを押すと、1階と2階のせん断力は同じ
r = figs.floor1().solve(); u = [abs(r.info[f"c{i}"]["v"][-1]) for i in range(3)]; ok("柱頭の動き 中/左", u[1], u[0], 1e-3); ok("柱頭の動き 右/左", u[2], u[0], 1e-3); q = [abs(val(r, f"c{i}", "Q", 1)) for i in range(3)]; ok("硬さ2倍の柱が2倍の力", q[1] / q[0], 2, 1e-3)
r = figs.floor2().solve(); Q1, Q2 = (abs(val(r, a + s, "Q", 1)) + abs(val(r, b + s, "Q", 1)) for a, b, s in (("L", "R", "a"), ("L", "R", "b"))); ok("1階の力", Q1, 1, 1e-4); ok("2階の力", Q2, 1, 1e-4); d1, d2 = abs(r.info["La"]["v"][-1]), abs(r.info["Lb"]["v"][-1]); ok("動きは1階＋2階（同じ硬さなら2倍）", d2, 2 * d1, 1e-3)
# 棒（図8）
ok("A", 100 * 9, 900); ok("EA/L", E * 900 / 3000, 61500); ok("半分の長さ", E * 900 / 1500, 123000); ok("2倍の断面積", E * 1800 / 3000, 123000); fr = Frame().node("A", 0, 0).node("B", 3000, 0).member("m", "A", "B", EI=1e9, EA=E * 900).support("A", "fix").nodal("B", fx=61500); ok("解析：61.5 kN で 1 mm", fr.solve().info["m"]["ux"][-1], 1, 1e-6)
for F in (30000, 90000): ok("k＝F÷x は力によらない", F / (F * 3000 / (E * 900)), 61500)
# 梁（図9）：公式と骨組解析
for nm, bm, c, L, I, k, dl, kd in (("片持ち", figs.cantilever(), 3, 2000, I1, 1.41, 7.1, 1), ("単純", figs.simple(), 48, 6000, I2, 3.28, 3.0, 1), ("両端固定", figs.fixed(), 192, 6000, I2, 13.1, 0.76, 2)):
    K = c * E * I / L**3 / 1000; d = max(-t for t in bm.v) * 1000; rnd(f"{nm} k（kN/mm）", K, k, 1 if k > 10 else 2); ok(f"{nm} 解析のたわみから", 10 / d, K, 1e-4); rnd(f"{nm} たわみ", d, dl, kd); ok("  P L^3/(c EI)", 10000 * L**3 / (c * E * I), d, 1e-4)
ok("片持ち（途中式）", 3 * 205000 * 1.84e7, 1.1316e13); ok("2000^3", 2000**3, 8e9); rnd("約 1410 N/mm", 1.1316e13 / 8e9, 1410, -1); ok("192/48", 192 / 48, 4); ok("L が2倍で 1/8", (1 / 2**3), 0.125); ok("1840 cm4", 1840 * 1e4, 1.84e7); ok("7210 cm4", 7210 * 1e4, 7.21e7)
rnd("約 3280 N/mm", 48 * E * I2 / 6000**3, 3280, -1)
# 固有周期（図10）：公式と、運動方程式の時間積分
def period(m, k):
    """m x''＝−k x を RK4 で解き、1往復の時間を測る"""
    w2 = k / m; h = 2 * math.pi / math.sqrt(w2) / 4000 * 1.07; x, v, t, z = 1.0, 0.0, 0.0, []; f = lambda x, v: (v, -w2 * x)
    while len(z) < 3:
        a = f(x, v); b = f(x + h / 2 * a[0], v + h / 2 * a[1]); c = f(x + h / 2 * b[0], v + h / 2 * b[1]); d = f(x + h * c[0], v + h * c[1]); X = x + h / 6 * (a[0] + 2 * b[0] + 2 * c[0] + d[0]); v += h / 6 * (a[1] + 2 * b[1] + 2 * c[1] + d[1])
        if x * X < 0: z.append(t + h * x / (x - X))
        x = X; t += h
    return z[2] - z[0]
T = lambda m, k: 2 * math.pi * math.sqrt(m / k)
ok("20 t", 20 * 1000, 20000); ok("20 kN/mm → N/m", 20 * 1000 * 1000, 2e7); ok("m/k", 20000 / 2e7, 0.001); rnd("√0.001", math.sqrt(0.001), 0.0316, 4); rnd("T", T(20000, 2e7), 0.20, 2); rnd("  3.14で", 2 * 3.14 * 0.0316, 0.20, 2); ok("時間積分", period(20000, 2e7), T(20000, 2e7), 1e-5); rnd("k が 1/4", T(20000, 5e6), 0.40, 2); ok("ちょうど2倍", T(20000, 5e6) / T(20000, 2e7), 2)
# 例題（図11）
ok("1.41 kN/mm → N/m", 1.41 * 1e6, 1410000); rnd("500/1410000", 500 / 1410000, 0.0003546, 7); rnd("ルート", math.sqrt(500 / 1410000), 0.01883, 5); rnd("T", T(500, 1410000), 0.118, 3); rnd("  3.14で", 2 * 3.14 * 0.01883, 0.118, 3); rnd("f", 1 / T(500, 1410000), 8.5, 1); rnd("  0.118から", 1 / 0.118, 8.5, 1); K = 3 * E * I1 / 2000**3 * 1000; rnd("丸めない k でも 8.5", 1 / T(500, K), 8.5, 1); rnd("丸めない k でも 0.118", T(500, K), 0.118, 3); ok("時間積分", period(500, K), T(500, K), 1e-5)
sg = 500 * 9.8 * 2000 / (I1 / 100); print("   例題の曲げ応力度（弾性の範囲か）", round(sg, 1), "N/mm2"); assert sg < 235 / 1.5; n += 1
# 間違い（図12）・練習問題（図13）
ok("半分に切ると2倍", 1 / (1 / 400 + 1 / 400), 200); rnd("√1000 ≒ 32", math.sqrt(1000), 32, 0); ok("2.5 kN", 2.5 * 1000 / 5, 500); ok("直列", 1 / (2 / 400), 200); ok("並列", 400 + 400, 800)
print(f"== 照合 {n}件 すべて一致")
