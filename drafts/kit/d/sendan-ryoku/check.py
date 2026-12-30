# -*- coding: utf-8 -*-
"""せん断力 — 本文・図に出る数値の照合（手計算の式／骨組解析）"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import sympy as sp
from mech import Beam
n = 0


def ok(name, a, b, tol=1e-4):
    global n
    n += 1; good = abs(a - b) <= tol * max(1, abs(b)); print(f"{'OK ' if good else '★NG'} {name}: {float(a):.6g} / {float(b):.6g}"); assert good, name


def sb(L, loads): return Beam(L, [(0, "pin"), (L, "roller")], loads).solve()
def area(b, x0, x1, N=4000):
    """Q図の面積（数値積分）"""
    h = (x1 - x0) / N; return sum(b.at("Q", x0 + (i + 0.5) * h) for i in range(N)) * h
def mx(b, k): return max(abs(v) for v in getattr(b, k))


# Q と τ（図2・図11）
ok("切り口の面積", 100 * 250, 25000); ok("25 kN = 25000 N", 25 * 1000, 25000); ok("平均 τ", 25 * 1000 / (100 * 250), 1.0); ok("長方形の最大 τ", 1.5 * 25000 / 25000, 1.5)
# 例題1（図4〜7）
b = sb(8, [("P", 3, 40)])
ok("R_B=40×3/8", b.react[8][1], 40 * 3 / 8); ok("R_B 15", b.react[8][1], 15); ok("R_A 25", b.react[0][1], 40 - 15)
for x in (0.5, 1.5, 2.9): ok(f"左 Q x={x}", b.at("Q", x), 25)
for x in (3.1, 5.4, 7.5): ok(f"右 Q x={x}", b.at("Q", x), 25 - 40); ok(f"右側から x={x}", 0 - 15, b.at("Q", x))
ok("段差 40", b.at("Q", 3, "l") - b.at("Q", 3, "r"), 40); ok("25+15", 25 + 15, 40)
ok("面積 ＋75", area(b, 0, 3), 25 * 3); ok("面積 −75", area(b, 3, 8), -15 * 5); ok("M(3)=75", b.at("M", 3), 75); ok("最大M", mx(b, "M"), 75); ok("端 M=0", b.at("M", 8), 0); ok("右端の M", 75 - 75, 0)
for x in (0, 1, 2): ok(f"1mごとに25 x={x}", b.at("M", x + 1) - b.at("M", x), 25)
for x in (3, 4, 5, 6, 7): ok(f"荷重より右は1mごとに−15 x={x}", b.at("M", x + 1) - b.at("M", x), -15)
# 例題2
w = sb(6, [("w", 0, 6, 10)])
ok("合計 60", 10 * 6, 60); ok("R_A 30", w.react[0][1], 30); ok("R_B 30", w.react[6][1], 30)
for x in (0, 1, 2, 3, 4, 6): ok(f"Q=30-10x x={x}", w.at("Q", x, "l" if x == 6 else "r"), 30 - 10 * x)
ok("三角形の面積", 3 * 30 / 2, 45); ok("面積", area(w, 0, 3), 45); ok("中央の M", w.at("M", 3), 45); ok("wL2/8", 10 * 36 / 8, 45); ok("右半分の面積", area(w, 3, 6), -45)
# ΔM/Δx=Q：分布荷重があっても、Δx を縮めると Q に近づく
for dx, tol in ((0.1, 0.05), (0.01, 0.005)): ok(f"ΔM/Δx dx={dx}", ((30 * (1 + dx) - 5 * (1 + dx) ** 2) - (30 - 5)) / dx, 20, tol)
x, ww, L, bb, h = sp.symbols("x w L b h", positive=True); M = ww * L * x / 2 - ww * x**2 / 2
assert sp.simplify(sp.diff(M, x) - (ww * L / 2 - ww * x)) == 0; n += 1; print("OK  dM/dx=Q（等分布・記号計算）")
# 最大の位置（図8）
p = Beam(6, [(0, "pin"), (6, "roller")], [("P", 2, 30)]).solve(); ok("集中荷重の位置で最大", mx(p, "M"), p.at("M", 2))
c = Beam(4, [(0, "fix")], [("P", 4, 10)]).solve(); ok("片持ち 固定端の M", c.at("M", 0), -10 * 4); ok("固定端で最大", mx(c, "M"), 40)
for v in (0.1, 2, 3.9): ok(f"片持ち Q 一定 x={v}", c.at("Q", v), 10)
# 早見表の公式
ok("中央集中 P/2", mx(sb(6, [("P", 3, 30)]), "Q"), 15); ok("等分布 wL/2", mx(w, "Q"), 10 * 6 / 2); ok("Pb/L", b.react[0][1], 40 * 5 / 8); ok("Pa/L", b.react[8][1], 40 * 3 / 8)
ok("片持ち先端 P", mx(c, "Q"), 10); ok("片持ち等分布 wL", mx(Beam(4, [(0, "fix")], [("w", 0, 4, 10)]).solve(), "Q"), 40)
# 片持ち梁の符号：固定端 −PL から Q の面積だけ増えて先端で 0（図8・本文）
ok("片持ち −PL＋P×L", c.at("M", 0) + area(c, 0, 4), 0); ok("片持ち 先端の M", c.at("M", 4), 0)
cw = Beam(4, [(0, "fix")], [("w", 0, 4, 10)]).solve(); ok("等分布の片持ち 先端の Q", cw.at("Q", 4, "l"), 0); ok("先端の M", cw.at("M", 4), 0); ok("固定端 wL2/2", cw.at("M", 0), -10 * 4**2 / 2); ok("固定端で最大", mx(cw, "M"), 80)
# L/h（図9）
sig = (ww * L**2 / 8) / (bb * h**2 / 6); tau = sp.Rational(3, 2) * (ww * L / 2) / (bb * h)
assert sp.simplify(sig - 3 * ww * L**2 / (4 * bb * h**2)) == 0 and sp.simplify(tau - 3 * ww * L / (4 * bb * h)) == 0 and sp.simplify(sig / tau - L / h) == 0; n += 3; print("OK  σ/τ=L/h（記号計算）")
z = sp.symbols("z"); S = sp.integrate(bb * z, (z, 0, h / 2)); assert sp.simplify(S / (bb * h**3 / 12 * bb) * bb * h - sp.Rational(3, 2)) == 0; n += 1; print("OK  長方形の最大は平均の1.5倍")
ok("6000/240", 6000 / 240, 25); ok("3000/600", 3000 / 600, 5)
# 練習問題（図12・13）
q = sb(6, [("P", 2, 24)])
ok("R_B 8", q.react[6][1], 24 * 2 / 6); ok("=8", q.react[6][1], 8); ok("R_A 16", q.react[0][1], 16); ok("Q 左", q.at("Q", 1), 16); ok("Q 右", q.at("Q", 4), -8); ok("段差 24", 16 + 8, 24)
ok("M 32", q.at("M", 2), 32); ok("面積", area(q, 0, 2), 16 * 2); ok("右の面積", area(q, 2, 6), -8 * 4); ok("右から", 8 * 4, 32)
print(f"== 照合 {n}件 すべて一致")
