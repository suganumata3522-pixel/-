# -*- coding: utf-8 -*-
"""モールの定理 — 本文と図の数値・公式の照合（公式 / 骨組解析 / 仮の梁の解析 / 積分 の突き合わせ）"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import sympy as sp
from mech import Beam
n = 0


def ok(name, a, b, tol=1e-6):
    global n
    a, b = float(a), float(b); assert abs(a - b) <= tol * max(1e-12, abs(b)) + 1e-12, (name, a, b); n += 1; print(f"  OK  {name:<44}{a:>16.7g}{b:>16.7g}")


def eq(name, a, b):
    global n
    assert sp.simplify(a - b) == 0, (name, a, b); n += 1; print(f"  OK  {name:<44} {sp.simplify(a)}")


def conj(b, sup, hinges=(), N=96):
    """実際の梁 b の M/EI を下向き＋の荷重として載せた仮の梁"""
    xs = sorted({b.L * i / N for i in range(N + 1)} | {float(x) for x, _ in b.supports} | {float(l[1]) for l in b.loads if l[0] == "P"})
    return Beam(b.L, sup, [("tri", p, q, b.at("M", p, "r") / b.EI, b.at("M", q, "l") / b.EI) for p, q in zip(xs, xs[1:]) if q - p > 1e-9], hinges=hinges).solve()


def same(name, b, c, tol=2e-3):
    """全長にわたり Q仮＝θ（時計回り＋）、M仮＝δ（下向き＋）"""
    global n
    tm, vm = max(map(abs, b.th)), max(map(abs, b.v))
    for i in range(41):
        x = b.L * i / 40
        assert abs(c.at("Q", x, "l" if i == 40 else "r") + b.at("th", x, "l" if i == 40 else "r")) < tol * tm, (name, "θ", x)
        assert abs(c.at("M", x, "l" if i == 40 else "r") + b.at("v", x)) < tol * vm, (name, "δ", x)
    n += 1; print("  OK  全長で一致（θ・δ）", name)


P, L, E_, I_, w, x = sp.symbols("P L E I w x", positive=True); EI = E_ * I_; R = sp.Rational
L0, P0, w0 = 6.0, 30.0, 10.0
print("— モールの定理そのもの：実際の梁の θ・δ と、仮の梁の Q・M を全長で比較")
b1 = Beam(L0, [(0, "pin"), (L0, "roller")], [("P", 3, P0)]).solve(); c1 = conj(b1, [(0, "pin"), (L0, "roller")]); same("単純梁・中央集中", b1, c1)
b2 = Beam(L0, [(0, "fix")], [("P", L0, P0)]).solve(); c2 = conj(b2, [(L0, "fix")]); same("片持ち梁・先端集中（固定端と自由端を入れ替え）", b2, c2)
b3 = Beam(L0, [(0, "fix")], [("w", 0, L0, w0)]).solve(); c3 = conj(b3, [(L0, "fix")]); same("片持ち梁・等分布", b3, c3)
b4 = Beam(L0, [(0, "pin"), (L0, "roller")], [("w", 0, L0, w0)]).solve(); c4 = conj(b4, [(0, "pin"), (L0, "roller")]); same("単純梁・等分布", b4, c4)
b5 = Beam(9, [(0, "pin"), (6, "roller")], [("P", 9, P0)]).solve(); c5 = conj(b5, [(0, "pin"), (9, "fix")], [6]); same("張り出し梁（中間支点→ヒンジ、自由端→固定端）", b5, c5)
b6 = Beam(9, [(0, "fix"), (9, "roller")], [("P", 6, P0)], hinges=[4]).solve(); c6 = conj(b6, [(4, "roller"), (9, "pin")]); same("中間ヒンジ→中間支点、固定端→自由端", b6, c6)

print("— 例題1 単純梁の中央に P")
Mm = P * L / 4; half = R(1, 2) * (L / 2) * Mm / EI
eq("M図の最大 PL/4", P / 2 * L / 2, Mm); eq("半分の面積 PL^2/16EI", half, P * L**2 / (16 * EI)); eq("積分でも", sp.integrate(P * x / 2 / EI, (x, 0, L / 2)), half)
eq("前半の項 PL^3/32EI", half * L / 2, P * L**3 / (32 * EI)); eq("後半の項 PL^3/96EI", half * L / 6, P * L**3 / (96 * EI))
eq("引き算 PL^3/48EI", half * L / 2 - half * L / 6, P * L**3 / (48 * EI)); eq("図心は中央から L/6", (L / 2) / 3, L / 6)
ok("θ_A ソルバー", -b1.at("th", 0), P0 * L0**2 / 16); ok("δ ソルバー", -b1.at("v", 3), P0 * L0**3 / 48); ok("仮の梁の反力 A", c1.react[0][1], P0 * L0**2 / 16); ok("仮の梁の反力 B", c1.react[6][1], P0 * L0**2 / 16); ok("θ_B は逆向き", -b1.at("th", 6, "l"), -P0 * L0**2 / 16); assert abs(b1.at("th", 3)) < 1e-9 * P0 * L0**2

print("— 数値例（N, mm）")
Pn, Ln, E, I = 30000, 6000, 205000, 7210e4; ei = E * I; th = Pn * Ln**2 / (16 * ei); de = Pn * Ln**3 / (48 * ei)
ok("EI (N・mm2) 1.478e13", ei, 1.478e13, 1e-4); ok("θ 0.00457", th, 0.00457, 1e-3); ok("1/219", 1 / th, 219, 5e-4); ok("δ 9.13mm", de, 9.13, 6e-4); ok("L/δ 約657", Ln / de, 657, 1e-3)
ok("kN・m 単位でも同じ δ(m)", 30 * 6**3 / (48 * 2.05e8 * 7.21e-5), de / 1000); ok("Mmax 45 kN・m", 30 * 6 / 4, 45); ok("kNのまま代入 0.00913mm", 30 * Ln**3 / (48 * ei), 0.00913, 6e-4)
bb = Beam(Ln, [(0, "pin"), (Ln, "roller")], [("P", 3000, Pn)], EI=ei).solve(); ok("ソルバー δ", -bb.at("v", 3000), de, 1e-5); ok("ソルバー θ", -bb.at("th", 0), th, 1e-5)
ok("度に直すと 約0.26度", th * 180 / float(sp.pi), 0.26, 1e-2)
ih = (150 * 300**3 - (150 - 6.5) * (300 - 18)**3) / 12e4; print(f"      H-300×150×6.5×9 のフィレットなし I = {ih:.0f} cm4（表の 7210 cm4 はフィレット込み）"); assert 0.98 * 6900 < ih < 7210

print("— 例題2 片持ち梁の先端に P")
A2 = R(1, 2) * L * P * L / EI; eq("面積＝θ PL^2/2EI", A2, P * L**2 / (2 * EI)); eq("δ PL^3/3EI", A2 * R(2, 3) * L, P * L**3 / (3 * EI))
ok("θ_B ソルバー", -b2.at("th", 6, "l"), P0 * 36 / 2); ok("δ_B ソルバー", -b2.at("v", 6), P0 * 216 / 3); ok("仮の梁 Q(B)", c2.at("Q", 6, "l"), P0 * 36 / 2); ok("仮の梁 M(B) は＋（下側引張）", c2.at("M", 6, "l"), P0 * 216 / 3); assert b2.at("M", 0) < 0
print("— 例題3 片持ち梁に w（先端から x）")
m = w * x**2 / 2; A3 = sp.integrate(m, (x, 0, L)); G = sp.integrate(m * x, (x, 0, L))
eq("放物線の面積 wL^3/6", A3, w * L**3 / 6); eq("長方形の1/3", A3, w * L**2 / 2 * L / 3); eq("∫M x dx = wL^4/8", G, w * L**4 / 8); eq("図心 3L/4", G / A3, 3 * L / 4); eq("δ wL^4/8EI", A3 * R(3, 4) * L / EI, w * L**4 / (8 * EI))
ok("θ_B ソルバー", -b3.at("th", 6, "l"), w0 * 216 / 6); ok("δ_B ソルバー", -b3.at("v", 6), w0 * 1296 / 8)
hh = sp.symbols("hh", positive=True); yy = hh * (x / L)**2; gy = sp.integrate(yy**2 / 2, (x, 0, L)) / sp.integrate(yy, (x, 0, L)); eq("図11 重心の高さ 3h/10", gy, 3 * hh / 10); assert R(3, 10) < R(3, 4)**2   # 曲線（9h/16）の内側
print("— 公式どうしの関係"); eq("(P/2)(L/2)^3/3EI", (P / 2) * (L / 2)**3 / (3 * EI), P * L**3 / (48 * EI))
bh = Beam(3, [(0, "fix")], [("P", 3, -P0 / 2)]).solve(); ok("半分の片持ち梁（上向き）", bh.at("v", 3), P0 * 216 / 48)
print("— 両端固定梁：端の角度を 0 に戻す M0"); M0 = sp.symbols("M0", positive=True); s = sp.solve(sp.Eq(M0 * L / (2 * EI), P * L**2 / (16 * EI)), M0)[0]; eq("M0 = PL/8", s, P * L / 8)
bf = Beam(6, [(0, "fix"), (6, "fix")], [("P", 3, P0)]).solve(); ok("ソルバー 端部M", -bf.at("M", 0), P0 * 6 / 8)
bm = Beam(6, [(0, "pin"), (6, "roller")], [("M", 0, -45), ("M", 6, 45)]).solve(); assert abs(bm.react[0][1]) < 1e-9 and abs(bm.react[6][1]) < 1e-9; ok("M0 だけ：M は一定の大きさ", abs(bm.at("M", 3)), 45); ok("M0 だけ：端の傾き M0L/2", abs(bm.at("th", 0)), 45 * 6 / 2)
print("— 練習問題 単純梁に w")
mm = w * L * x / 2 - w * x**2 / 2; A4 = sp.integrate(mm, (x, 0, L / 2)); cg = L / 2 - sp.integrate(mm * x, (x, 0, L / 2)) / A4
eq("半分の面積 wL^3/24", A4, w * L**3 / 24); eq("長方形の 2/3", A4, R(2, 3) * w * L**2 / 8 * L / 2); eq("図心は中央から 3L/16", cg, 3 * L / 16); eq("腕の差 5L/16", L / 2 - cg, 5 * L / 16); eq("支点からは 5/8", (L / 2 - cg) / (L / 2), R(5, 8)); eq("δ 5wL^4/384EI", A4 / EI * (L / 2 - 3 * L / 16), 5 * w * L**4 / (384 * EI))
ok("θ_A ソルバー", -b4.at("th", 0), w0 * 216 / 24); ok("δ ソルバー", -b4.at("v", 3), 5 * w0 * 1296 / 384)
t4, d4 = 10 * Ln**3 / (24 * ei), 5 * 10 * Ln**4 / (384 * ei); ok("θ 0.00609", t4, 0.00609, 1e-3); ok("1/164", 1 / t4, 164, 2e-3); ok("δ 11.4mm", d4, 11.4, 2e-3)
print("— 本文の補足"); ok("1 rad ＝ 約57.3度", 180 / float(sp.pi), 57.3, 1e-3); eq("腕を L/3 と間違えると δ は半分", A2 * L / 3, P * L**3 / (3 * EI) / 2)
b = sp.symbols("b", positive=True); g = (1 * b / 2 - R(1, 3) * 3 * b / 4) / R(2, 3); eq("引き算で求めた重心 3b/8", g, 3 * b / 8); eq("b=L/2 で 3L/16", g.subs(b, L / 2), 3 * L / 16)
eq("M0 の長方形の半分の面積", sp.integrate(M0 / EI, (x, 0, L / 2)), M0 * L / (2 * EI)); eq("x^2 の積分", sp.integrate(x**2, (x, 0, L)), L**3 / 3)
print(f"すべて一致：{n} 項目")
