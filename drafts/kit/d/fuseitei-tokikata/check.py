# -*- coding: utf-8 -*-
"""不静定構造の解き方 — 本文と図の数値をすべて照合する（公式とソルバーの2通り）"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import sympy as sp
from mech import Beam, Frame, val, extreme, report
n = 0


def eq(name, *vals, tol=1e-3):
    global n
    for v in vals[1:]: assert abs(v - vals[0]) <= tol * max(1, abs(vals[0])), (name, vals)
    n += 1; print("OK", name, *[f"{float(v):.4f}" for v in vals])


# 1. 余力法（文字式）
w, L, R, EI = sp.symbols("w L R EI", positive=True)
d1 = 5 * w * (2 * L) ** 4 / (384 * EI); d2 = R * (2 * L) ** 3 / (48 * EI)
assert sp.simplify(d1 - 5 * w * L ** 4 / (24 * EI)) == 0 and sp.simplify(d2 - R * L ** 3 / (6 * EI)) == 0
assert sp.simplify(d1 - 80 * w * L ** 4 / (384 * EI)) == 0 and sp.simplify(d2 - 8 * R * L ** 3 / (48 * EI)) == 0
Rb = sp.solve(d1 - d2, R)[0]; assert sp.simplify(Rb - 5 * w * L / 4) == 0
Ra = (2 * w * L - Rb) / 2; assert sp.simplify(Ra - 3 * w * L / 8) == 0
x = sp.symbols("x"); M = Ra * x - w * x ** 2 / 2; xm = sp.solve(sp.diff(M, x), x)[0]
assert sp.simplify(xm - 3 * L / 8) == 0 and sp.simplify(M.subs(x, xm) - 9 * w * L ** 2 / 128) == 0
assert sp.simplify(M.subs(x, L / 2) - w * L ** 2 / 16) == 0 and sp.simplify(M.subs(x, L) + w * L ** 2 / 8) == 0

# 2. 例題1
W, l = 20, 6
b = Beam(12, [(0, "pin"), (6, "roller"), (12, "roller")], [("w", 0, 12, 20)]).solve(); report(b)
eq("R_B", b.react[6][1], 5 * W * l / 4, 1.25 * 120, 150); eq("R_A", b.react[0][1], 3 * W * l / 8, (240 - 150) / 2, 45); eq("R_C", b.react[12][1], 45)
eq("合計", 45 + 150 + 45, 20 * 12, 240)
eq("M_B", b.at("M", 6), -W * l ** 2 / 8, 45 * 6 - 20 * 6 * 3, 270 - 360, -90)
eq("最大", b.peak()[0][0], 9 * W * l ** 2 / 128, 45 * 2.25 - 20 * 2.25 ** 2 / 2, 101.25 - 50.625, 50.625)
eq("位置", min(b.peak()[0][1], 12 - b.peak()[0][1]), 3 * l / 8, 45 / 20, 2.25)
eq("中央", b.at("M", 3), W * l ** 2 / 16, 45 * 3 - 20 * 3 * 1.5, 135 - 90, 45)
eq("Q", b.at("Q", 0), 45); eq("Q_B左", b.at("Q", 6, "l"), 45 - 120, -75); eq("Q_B右", b.at("Q", 6, "r"), 75); eq("Q_C", b.at("Q", 12, "l"), -45)

# 3. 余力法の3段（EI=1）
s = Beam(12, [(0, "pin"), (12, "roller")], [("w", 0, 12, 20)]).solve(); u = Beam(12, [(0, "pin"), (12, "roller")], [("P", 6, -150)]).solve()
eq("δ1", -s.at("v", 6), 5 * 20 * 12 ** 4 / 384, 5400); eq("δ2", u.at("v", 6), 150 * 12 ** 3 / 48, 5400)
for xx in (1, 2.25, 3, 5, 8): eq(f"重ね合わせ x={xx}", s.at("v", xx) + u.at("v", xx), b.at("v", xx)); eq(" M", s.at("M", xx) + u.at("M", xx), b.at("M", xx))
eq("中央360-450", s.at("M", 6) + u.at("M", 6), 360 - 450, -90); eq("①の最大曲げ", s.at("M", 6), 20 * 12 ** 2 / 8, 360)
r38 = 5400 / -min(b.v); print("  ①/③のたわみ比", r38); assert 38 < r38 < 39

# 4. R_B を変えてもつり合いは成り立つ
for RB, RA in ((100, 70), (150, 45), (200, 20)):
    q = Beam(12, [(0, "pin"), (12, "roller")], [("w", 0, 12, 20), ("P", 6, -RB)]).solve(); eq(f"R_B={RB} の R_A", q.react[0][1], RA, q.react[12][1]); eq(" 合計", 2 * RA + RB, 240); print("   Bのたわみ", q.at("v", 6))
    assert (q.at("v", 6) < -1 if RB < 150 else q.at("v", 6) > 1 if RB > 150 else abs(q.at("v", 6)) < 1e-3)

# 5. 単純梁2本との比較
s1 = Beam(6, [(0, "pin"), (6, "roller")], [("w", 0, 6, 20)]).solve(); eq("単純梁", s1.at("M", 3), 20 * 36 / 8, 90); eq("単純梁のBの反力 60+60", 2 * s1.react[6][1], 120)
rt = min(b.v) / min(s1.v); print("  たわみ比", rt); assert 0.40 < rt < 0.43

# 5b. 片方のスパンだけに載る場合
b1 = Beam(12, [(0, "pin"), (6, "roller"), (12, "roller")], [("w", 0, 6, 20)]).solve(); eq("片側載荷 R_A", b1.react[0][1], 60 - 45 / 6, 52.5); eq("片側載荷 最大", b1.peak()[0][0], 52.5 ** 2 / 40, 68.90625)

# 6. 門形：柱のかたさを変える（h=3, L=6）
for k, mc, mm in ((1 / 3, 30, 60), (3, 54, 36)):
    for kind in ("pin", "roller"):
        f = Frame().node("A", 0, 0).node("C", 0, 3).node("D", 6, 3).node("B", 6, 0).member("AC", "A", "C", EI=k).member("CD", "C", "D").member("DB", "D", "B", EI=k).support("A", "pin").support("B", kind).udl("CD", 20); r = f.solve()
        if kind == "pin": kk = (1 / k) * 3 / 6; eq(f"柱{k:.2f} 隅角", -val(r, "CD", "M", 0), 20 * 36 / (4 * (2 * kk + 3)), mc); eq(" 中央", val(r, "CD", "M", 3), 90 - mc, mm)
        else: eq(f"柱{k:.2f} 静定 隅角", val(r, "CD", "M", 0), 0); eq(" 中央", val(r, "CD", "M", 3), 90)

# 7. 両端固定と一端固定
ff = Beam(6, [(0, "fix"), (6, "fix")], [("w", 0, 6, 20)]).solve(); fr = Beam(6, [(0, "fix"), (6, "roller")], [("w", 0, 6, 20)]).solve()
eq("両端固定 端", ff.at("M", 0), -20 * 36 / 12, -60); eq("両端固定 中央", ff.at("M", 3), 20 * 36 / 24, 30)
eq("一端固定 端", fr.at("M", 0), -20 * 36 / 8, -90); eq("一端固定 最大", fr.peak()[0][0], 50.625)

# 8. 支点沈下（Bだけ δ 下がる）: M_B = 3EIδ/L^2（下側引張）
P = 48 * 1.0 / 12 ** 3; st = Beam(12, [(0, "pin"), (12, "roller")], [("P", 6, P)]).solve(); eq("沈下1あたり", -st.at("v", 6), 1); eq("M_B", st.at("M", 6), 3 * 1 / 6 ** 2, tol=1e-6)

# 9. 固定モーメント法
A3 = [(0, "fix"), (6, "roller"), (12, "fix")]
e2 = Beam(12, A3, [("w", 0, 6, 20)]).solve(); g1 = Beam(12, [(0, "fix"), (6, "fix"), (12, "fix")], [("w", 0, 6, 20)]).solve(); g2 = Beam(12, A3, [("M", 6, 60)]).solve()
g = lambda B: (B.at("M", 0), B.at("M", 6, "l"), B.at("M", 6, "r"), B.at("M", 12))
for nm, B, v in (("① 固定", g1, (-60, -60, 0, 0)), ("② ゆるめる", g2, (-15, 30, -30, 15)), ("合計", e2, (-75, -30, -30, 15))):
    for a, c in zip(g(B), v): eq(nm, a, c)
assert g2.at("th", 6) > 0          # B は反時計回りに回る
eq("① 中央", g1.at("M", 3), 30); eq("② 中央", g2.at("M", 3), 7.5); eq("合計 中央", e2.at("M", 3), 37.5)
for xx in (1, 3, 5, 7, 10): eq(f" 足し算 x={xx}", g1.at("M", xx) + g2.at("M", xx), e2.at("M", xx))
eq("剛度が同じなら半分", 60 * (1 / 6) / (1 / 6 + 1 / 6), 30); eq("到達", 30 / 2, 15); report(e2)

# 10. 入力ミス：支点Bを忘れる
eq("忘れた場合", s.at("M", 6) / 90, 4)

# 11. 練習問題
Rr = sp.solve(w * L ** 4 / (8 * EI) - R * L ** 3 / (3 * EI), R)[0]; assert sp.simplify(Rr - 3 * w * L / 8) == 0 and sp.simplify(w * L ** 2 / 2 - Rr * L - w * L ** 2 / 8) == 0
pq = Beam(5, [(0, "fix"), (5, "roller")], [("w", 0, 5, 16)]).solve(); report(pq)
eq("R", pq.react[5][1], 3 * 16 * 5 / 8, 30); eq("固定端の反力", pq.react[0][1], 80 - 30, 50); eq("M", pq.at("M", 0), -16 * 25 / 8, -(16 * 5 * 2.5 - 30 * 5), -(200 - 150), -50)
eq("最大", pq.peak()[0][0], 30 * 1.875 - 16 * 1.875 ** 2 / 2, 9 * 16 * 25 / 128, 28.125); eq("位置", 5 - pq.peak()[0][1], 30 / 16, 1.875)
cc = Beam(5, [(0, "fix")], [("w", 0, 5, 16)]).solve(); cr = Beam(5, [(0, "fix")], [("P", 5, -30)]).solve(); eq("片持ち δ", -cc.at("v", 5), 16 * 5 ** 4 / 8, 1250); eq("片持ち R", cr.at("v", 5), 30 * 125 / 3, 1250)
eq("例題2 反力の合計", sum(v[1] for v in e2.react.values()), 120)
print(f"== 全 {n} 項目 一致")
