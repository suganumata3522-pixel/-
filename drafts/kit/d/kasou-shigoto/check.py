# -*- coding: utf-8 -*-
"""仮想仕事法 — 本文・図の数値と公式の照合（sympy の積分／骨組解析／早見図の3通り）"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import sympy as sp
from mech import Beam, Frame, val
n = 0


def ok(name, a, b, tol=1e-4):
    global n
    n += 1; a, b = float(a), float(b); good = abs(a - b) <= tol * max(1e-9, abs(b)) + 2e-6; print(f"{'OK ' if good else '★NG'} {name}: {a:.6g} / {b:.6g}"); assert good, name


def same(name, a, b):
    global n
    n += 1; good = sp.simplify(a - b) == 0; print(f"{'OK ' if good else '★NG'} {name}: {sp.simplify(a)}"); assert good, name


x, L, a, b, P, w, EI = sp.symbols("x L a b P w EI", positive=True); I = lambda f, lo=0, hi=L: sp.integrate(sp.expand(f), (x, lo, hi))
# ばねと棒（図2）
ok("ばねの力 20", 10 * 2 / 1, 20); ok("伸び 10mm", 20 / 2000 * 1000, 10); ok("仮のばねの力 3", 1 * 3 / 1, 3); ok("先端 30mm", 3 * 10, 10 * 3 / 1); ok("仕事 30", 1 * 30, 3 * 10); ok("10kNの点 20mm", 10 * 2 / 1, 20); ok("本物どうしの仕事 100", 10 * 20 / 2, 20 * 10 / 2)
# 早見図（図6・7）
T, RV, PA, Q = x / L, 1 - x / L, 4 * x / L * (1 - x / L), (x / L)**2
same("長方形×三角形", I(a * b * T), a * b * L / 2); same("三角形 同じ", I(a * T * b * T), a * b * L / 3); same("三角形 反対", I(a * T * b * RV), a * b * L / 6)
same("放物線×三角形", I(a * PA * b * T), a * b * L / 3); same("放物線×中央山", 2 * I(a * PA * b * 2 * T, 0, L / 2), sp.Rational(5, 12) * a * b * L); same("端が高い放物線×三角形", I(a * Q * b * T), a * b * L / 4)
same("端が高い放物線×三角形 反対", I(a * Q * b * RV), a * b * L / 12); c = sp.Symbol("c", positive=True); same("台形＝長方形＋三角形", I((c + (a - c) * T) * b * T), c * b * L / 2 + (a - c) * b * L / 3)
same("放物線×長方形", I(a * PA * b), 2 * a * b * L / 3); same("端が高い放物線×長方形", I(a * Q * b), a * b * L / 3)
same("中央 a/2×b/2", (a * T * b * T).subs(x, L / 2), a * b / 4); same("重心の値で 1/3", (a * L / 2) * (2 * b / 3), a * b * L / 3)
# 例題1（図8）
same("片持ち PL3/3EI", I(P * x * x) / EI, P * L**3 / (3 * EI)); same("早見図 a=PL b=L", (P * L) * L * L / 3, P * L**3 / 3)
B = Beam(3, [(0, "fix")], [("P", 3, 10)]).solve(); ok("ソルバー 90/EI", -B.at("v", 3), 10 * 3**3 / 3); ok("固定端 -PL", B.at("M", 0), -30)
same("符号を逆にしても同じ", (-P * x) * (-x), P * x * x)
EIn = 205000 * 7210e4; ok("EI 1.478e13", EIn, 1.478e13, 1e-3); ok("6.09mm", 10000 * 3000**3 / (3 * EIn), 6.09, 1e-3); ok("分子 2.7e14", 10000 * 3000**3, 2.7e14)
# 例題2（図9）
M, m = w * L * x / 2 - w * x**2 / 2, x / 2
same("M×m", M * m, w * L * x**2 / 4 - w * x**3 / 4); same("左半分", I(M * m, 0, L / 2), w * L**4 / 96 - w * L**4 / 256); same("通分", w * L**4 / 96 - w * L**4 / 256, 5 * w * L**4 / 768); same("2倍", 2 * I(M * m, 0, L / 2) / EI, 5 * w * L**4 / (384 * EI))
same("早見図", sp.Rational(5, 12) * (w * L**2 / 8) * (L / 4) * L, 5 * w * L**4 / 384); ok("768=96×8=256×3", 96 * 8, 256 * 3)
B = Beam(6, [(0, "pin"), (6, "roller")], [("w", 0, 6, 10)]).solve(); ok("ソルバー", -B.at("v", 3), 5 * 10 * 6**4 / 384); ok("中央 45", B.at("M", 3), 45)
B = Beam(6, [(0, "pin"), (6, "roller")], [("P", 3, 1)]).solve(); ok("m 中央 L/4", B.at("M", 3), 6 / 4); ok("仮の反力 1/2", B.react[0][1], .5)


# 例題3（図10・11）
def rahmen(P, E1=1.0, E2=1.0):
    f = Frame().node("A", 0, 0).node("C", 0, 4).node("D", 6, 4).node("B", 6, 0).member("AC", "A", "C", EI=E1, EA=1e7 * E1).member("CD", "C", "D", EI=E2, EA=1e7 * E2).member("DB", "D", "B", EI=E1, EA=1e7 * E1)
    r = f.support("A", "pin").support("B", "roller").nodal("C", fx=P).solve(); return r


r = rahmen(12); s = rahmen(1)
ok("HA", r.react["A"][0], -12); ok("VA", r.react["A"][1], -8); ok("VB", r.react["B"][1], 12 * 4 / 6); ok("仮 VB 2/3", s.react["B"][1], 4 / 6); ok("仮 VA", s.react["A"][1], -2 / 3); ok("仮 HA", s.react["A"][0], -1)
ok("柱頭 48", val(r, "AC", "M", 4, "l"), 48); ok("梁C端 48", val(r, "CD", "M", 0), 48); ok("梁D端 0", val(r, "CD", "M", 6, "l"), 0); ok("右柱 0", val(r, "DB", "M", 2), 0); ok("m 柱頭 4", val(s, "AC", "M", 4, "l"), 4); ok("m 梁 4", val(s, "CD", "M", 0), 4); ok("8×6=48", 8 * 6, 48); ok("2/3×6=4", 2 / 3 * 6, 4)
ok("柱 256", 48 * 4 * 4 / 3, 256); ok("梁 384", 48 * 4 * 6 / 3, 384); ok("合計 640", r.disp_node["C"][0], 256 + 384, 1e-3); ok("20mm", 640 / 32000 * 1000, 20); ok("1/200", 4000 / 20, 200)
same("柱の積分", sp.integrate(12 * x * x, (x, 0, 4)), sp.Integer(256)); same("梁の積分", sp.integrate(8 * x * sp.Rational(2, 3) * x, (x, 0, 6)), sp.Integer(384))
ok("柱の割合 40%", 256 / 640, .4); ok("梁の割合 60%", 384 / 640, .6)
ok("梁2倍 448", rahmen(12, 1, 2).disp_node["C"][0], 256 + 192, 1e-3); ok("梁2倍 14mm", 448 / 32000 * 1000, 14); ok("柱2倍 512", rahmen(12, 2, 1).disp_node["C"][0], 128 + 384, 1e-3); ok("柱2倍 16mm", 512 / 32000 * 1000, 16)
# たわみ角（図12）
same("PL2/2EI", I(P * x * 1) / EI, P * L**2 / (2 * EI)); B = Beam(3, [(0, "fix")], [("P", 3, 10)]).solve(); ok("ソルバー 角度", -B.at("th", 3), 10 * 9 / 2)
B = Beam(3, [(0, "fix")], [("M", 3, -1)]).solve(); ok("m 一定・上側引張", B.at("M", 1), -1)
ok("角度 約0.00304", 10000 * 3000**2 / (2 * EIn), 0.00304, 2e-3)


# トラス（図13）
def truss(fx=0, fy=0, at="C"):
    f = Frame().node("A", 0, 0).node("B", 6, 0).node("C", 3, 4)
    for q, i, j in (("AC", "A", "C"), ("CB", "C", "B"), ("AB", "A", "B")): f.member(q, i, j, EA=1.0, hinge_i=True, hinge_j=True)
    return f.support("A", "pin").support("B", "roller").nodal(at, fx=fx, fy=fy).solve()


r = truss(fy=-80); s = truss(fy=-1); h = truss(fx=1, at="B"); LL = dict(AC=5, CB=5, AB=6); N = {k: val(r, k, "N", 0) for k in LL}; nn = {k: val(s, k, "N", 0) for k in LL}; hh = {k: val(h, k, "N", 0) for k in LL}
ok("斜材の長さ 5", (3**2 + 4**2)**.5, 5); ok("N 斜材", N["AC"], -50); ok("N 斜材右", N["CB"], -50); ok("N 下弦", N["AB"], 30); ok("n 斜材", nn["AC"], -.625); ok("n 下弦", nn["AB"], .375); ok("40÷0.8", 40 / .8, 50); ok("50×3/5", 50 * .6, 30); ok("比 1/80", 50 / 80, .625); ok("比 30/80", 30 / 80, .375)
ok("NnL 斜材", 50 * .625 * 5, 156.25); ok("NnL 下弦", 30 * .375 * 6, 67.5); ok("合計 380", 156.25 * 2 + 67.5, 380); ok("ソルバー 380", -r.disp_node["C"][1], 380, 1e-3); ok("1.9mm", 380 / 200000 * 1000, 1.9)
ok("B点の横 n=1", hh["AB"], 1); ok("斜材 0", hh["AC"], 0); ok("Bに1 Aの横反力", h.react["A"][0], -1); ok("Bに1 Aの縦反力", h.react["A"][1], 0); ok("B点の横 180", r.disp_node["B"][0], 30 * 1 * 6, 1e-3); ok("0.9mm", 180 / 200000 * 1000, .9)
# 符号の例（図14）：張り出し先端に P → スパン中央は上がる
B = Beam(6, [(0, "pin"), (4, "roller")], [("P", 6, 10)]).solve(); assert B.at("v", 2) > 0 and B.at("M", 2) < 0; V = Beam(6, [(0, "pin"), (4, "roller")], [("P", 2, 1)]).solve(); assert V.at("M", 2) > 0
# 向きの例（図14左）：C点に縦の力 1 → 真下の柱がそのまま受け、M はすべて 0
f = Frame().node("A", 0, 0).node("C", 0, 4).node("D", 6, 4).node("B", 6, 0).member("AC", "A", "C").member("CD", "C", "D").member("DB", "D", "B").support("A", "pin").support("B", "roller").nodal("C", fy=-1).solve(); [ok("縦の1ではM=0 " + k, val(f, k, "M", 2), 0) for k in ("AC", "CD", "DB")]
# 練習問題（図15・16）
same("M=wx2/2", w * x * x / 2, w * x**2 / 2); same("wL4/8EI", I(w * x**2 / 2 * x) / EI, w * L**4 / (8 * EI)); same("早見図", (w * L**2 / 2) * L * L / 4, w * L**4 / 8); same("wL3/6EI", I(w * x**2 / 2) / EI, w * L**3 / (6 * EI)); same("早見図 角度", (w * L**2 / 2) * 1 * L / 3, w * L**3 / 6)
B = Beam(3, [(0, "fix")], [("w", 0, 3, 10)]).solve(); ok("ソルバー", -B.at("v", 3), 10 * 81 / 8); ok("ソルバー角度", -B.at("th", 3), 10 * 27 / 6)
print("== 照合", n, "件 すべて一致")
