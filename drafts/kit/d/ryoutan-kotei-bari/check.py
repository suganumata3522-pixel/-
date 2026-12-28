# -*- coding: utf-8 -*-
"""両端固定梁 — 本文・図に出る数値と公式の照合（公式／ソルバー／記号計算）"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import sympy as sp
from mech import Beam, Frame, val, extreme
n = 0


def ok(name, a, b, tol=1e-4):
    global n
    n += 1; good = abs(a - b) <= tol * max(1, abs(b)); print(f"{'OK ' if good else '★NG'} {name}: {a:.6g} / {b:.6g}"); assert good, name


PR, FX, FR = [(0, "pin"), (6, "roller")], [(0, "fix"), (6, "fix")], [(0, "fix"), (6, "roller")]
w, L, P = 20, 6, 40
s = Beam(6, PR, [("w", 0, 6, w)]).solve(); f = Beam(6, FX, [("w", 0, 6, w)]).solve()
# 等分布：曲げ
ok("単純梁 中央 wL2/8=90", s.at("M", 3), w * L**2 / 8); ok(" =90", w * L**2 / 8, 90)
ok("両端固定 端 wL2/12=60", -f.at("M", 0), w * L**2 / 12); ok(" 右端", -f.at("M", 6), 60)
ok("両端固定 中央 wL2/24=30", f.at("M", 3), w * L**2 / 24); ok(" =30", f.at("M", 3), 30)
for x in (0, 1, 2, 3, 4.5): ok(f"持ち上げは60で一定 x={x}", s.at("M", x) - f.at("M", x), 60)
ok("端と中央の差=90", f.at("M", 3) - f.at("M", 0), 90)
ok("手計算 中央で切る", 60 * 3 - 60 * 1.5 - 60, 30)
# せん断・反力
ok("反力 60 (固定)", f.react[0][1], 60); ok("反力 60 (単純)", s.react[0][1], 60); ok("合計120", w * L, 120)
for x in (0, 1.5, 3, 5): ok(f"Q は同じ x={x}", s.at("Q", x), f.at("Q", x))
ok("固定端の反力モーメント 左=反時計", f.react[0][2], 60); ok("右=時計", f.react[6][2], -60)
# 回転角（EI=1）
m = Beam(6, PR, [("M", 0, 60), ("M", 6, -60)]).solve()
ok("端の回転 wL3/24EI", -s.th[0], w * L**3 / 24); ok("端モーメントの回転 ML/2EI", m.th[0], 60 * L / 2); ok("足して0", s.th[0] + m.th[0], 0)
ok("端モーメントのM図は一定 -60", m.at("M", 2.2), -60)
ok("例題の回転 180/EI", 20 * 216 / 24, 180); ok("  60*6/2", 60 * 6 / 2, 180)
# 面積（モールの定理）
ok("放物線の面積 2/3*L*wL2/8 = wL3/12", 2 / 3 * L * 90, w * L**3 / 12); ok("半分", w * L**3 / 12 / 2, w * L**3 / 24); ok("ならした高さ 90*2/3=60", 90 * 2 / 3, 60)
ok("三角形 PL2/8", 0.5 * L * P * L / 4, P * L**2 / 8)
# 記号計算（微分方程式）
W, l, X, EI, PP = sp.symbols("w L x EI P", positive=True); a, b, c, d = sp.symbols("a b c d")
v = W * X**4 / (24 * EI) + a * X**3 + b * X**2 + c * X + d   # 下向き＋
def bc(k):
    e = [v.subs(X, 0), v.subs(X, l)]
    e += {"ff": [v.diff(X).subs(X, 0), v.diff(X).subs(X, l)], "fr": [v.diff(X).subs(X, 0), v.diff(X, 2).subs(X, l)], "ss": [v.diff(X, 2).subs(X, 0), v.diff(X, 2).subs(X, l)]}[k]
    return sp.expand(v.subs(sp.solve(e, [a, b, c, d])))
ff, fr, ss = bc("ff"), bc("fr"), bc("ss"); M = lambda u: sp.expand(-EI * u.diff(X, 2))
z = lambda name, e: (globals().__setitem__("n", n + 1), print("OK  記号:", name) if sp.simplify(e) == 0 else (_ for _ in ()).throw(AssertionError(name)))
z("端 -wL2/12", M(ff).subs(X, 0) + W * l**2 / 12); z("中央 wL2/24", M(ff).subs(X, l / 2) - W * l**2 / 24); z("たわみ wL4/384EI", ff.subs(X, l / 2) - W * l**4 / 384 / EI); z("単純 5wL4/384EI", ss.subs(X, l / 2) - 5 * W * l**4 / 384 / EI)
z("単純 端の回転", ss.diff(X).subs(X, 0) - W * l**3 / 24 / EI)
z("M(x)=wLx/2-wx2/2-wL2/12", M(ff) - (W * l * X / 2 - W * X**2 / 2 - W * l**2 / 12))
z("変曲点 x2-Lx+L2/6=0", M(ff) + W / 2 * (X**2 - l * X + l**2 / 6)); z("解 L/2(1-1/√3)", M(ff).subs(X, l / 2 * (1 - 1 / sp.sqrt(3)))); z("√3/6 の形", l / 2 * (1 - 1 / sp.sqrt(3)) - l * (3 - sp.sqrt(3)) / 6)
z("一端固定 固定端", M(fr).subs(X, 0) + W * l**2 / 8); z("一端固定 5L/8で9wL2/128", M(fr).subs(X, 5 * l / 8) - 9 * W * l**2 / 128); z("極値", M(fr).diff(X).subs(X, 5 * l / 8)); z("一端固定 中央 wL2/16", M(fr).subs(X, l / 2) - W * l**2 / 16); z("固定端Q 5wL/8", M(fr).diff(X).subs(X, 0) - 5 * W * l / 8); z("ローラーQ -3wL/8", M(fr).diff(X).subs(X, l) + 3 * W * l / 8)
z("たわみ 5-4=1", 5 * W * l**4 / 384 - (W * l**2 / 12) * l**2 / 8 - W * l**4 / 384); z("端Mのたわみ 4/384", (W * l**2 / 12) * l**2 / 8 - 4 * W * l**4 / 384); z("P: 1/48-1/64=1/192", PP * l**3 / 48 - (PP * l / 8) * l**2 / 8 - PP * l**3 / 192)
z("P: 端の回転 PL2/16=ML/2 → PL/8", PP * l**2 / 16 - (PP * l / 8) * l / 2)
# 一端固定：片端だけにMを加えたときの回転 ML/3EI、反対の端は ML/6EI
o = Beam(6, PR, [("M", 0, 90)]).solve(); ok("片端M ML/3EI", o.th[0], 90 * 6 / 3); ok("反対端 ML/6EI", o.th[-1], -90 * 6 / 6); ok("90*6/3=180=wL3/24", 90 * 6 / 3, 180); ok("5+4: 1/3+1/6=1/2", 1 / 3 + 1 / 6, 0.5)
ok("一端固定の計算 (120*3-90)/6", (120 * 3 - 90) / 6, 45); ok("2.25での M", 45 * 2.25 - 20 * 2.25**2 / 2, 50.625)
# たわみ
ok("固定/単純 = 1/5", min(f.v) / min(s.v), 0.2); ok("固定 wL4/384", -min(f.v), w * L**4 / 384); ok("端Mによる持ち上げ ML2/8", max(m.v), 60 * 36 / 8)
E, I = 205000, 7210e4
ok("断面 I=7210cm4 の実たわみ 固定 約4.6mm", round(20 * 6000**4 / (384 * E * I), 1), 4.6); ok("単純 約22.8mm", round(5 * 20 * 6000**4 / (384 * E * I), 1), 22.8)
# 変曲点
xi = L / 2 * (1 - 1 / math.sqrt(3)); ok("0.211L", round(xi / L, 3), 0.211); ok("1.27m", round(xi, 2), 1.27); ok("ソルバーで M=0", f.at("M", xi) , 0, 0.1); ok("中間 3.46m", round(6 - 2 * xi, 2), 3.46); ok("手計算 60*1.268-10*1.268^2-60", 60 * xi - 10 * xi**2 - 60, 0)
# 集中荷重
sp1 = Beam(6, PR, [("P", 3, P)]).solve(); fp = Beam(6, FX, [("P", 3, P)]).solve()
ok("単純 PL/4=60", sp1.at("M", 3), P * L / 4); ok("=60", P * L / 4, 60); ok("固定 端 PL/8=30", -fp.at("M", 0), P * L / 8); ok("固定 中央 30", fp.at("M", 3), 30); ok("たわみ 1/4", min(fp.v) / min(sp1.v), 0.25); ok("PL3/192", -min(fp.v), P * L**3 / 192); ok("PL3/48", -min(sp1.v), P * L**3 / 48); ok("変曲点は L/4", fp.at("M", 1.5), 0); ok("反力20", fp.react[0][1], 20)
# 一端固定・他端ローラー
r = Beam(6, FR, [("w", 0, 6, w)]).solve(); (mx, xm), _ = r.peak()
ok("固定端 90", -r.at("M", 0), w * L**2 / 8); ok("正の最大 50.625", mx, 9 * w * L**2 / 128); ok(" 約50.6", round(mx, 1), 50.6); ok("位置 ローラーから2.25", 6 - xm, 3 * L / 8); ok("反力 75", r.react[0][1], 5 * w * L / 8); ok("=75", r.react[0][1], 75); ok("反力 45", r.react[6][1], 45); ok("中央 45", r.at("M", 3), 45); ok("手計算 45*2.25/2", 45 * 2.25 / 2, 50.625); ok("45/20", 45 / 20, 2.25); ok("手計算 固定端 45*6-120*3", 45 * 6 - 120 * 3, -90)
c2 = Beam(12, [(0, "roller"), (6, "pin"), (12, "roller")], [("w", 0, 12, w)]).solve(); ok("2スパン連続の中央支点=90", -c2.at("M", 6), 90)
# 柱つき（固定度）：柱の EI/h が梁の EI/L の半分
def portal(k, h=3.0):
    fr_ = Frame().node("A", 0, 0).node("C", 0, h).node("D", 6, h).node("B", 6, 0).member("AC", "A", "C", EI=k * h / 6).member("CD", "C", "D", EI=1).member("DB", "D", "B", EI=k * h / 6).support("A", "fix").support("B", "fix").udl("CD", w); return fr_, fr_.solve()
for k, e, cc in ((0.5, 30, 60), (2, 48, 42)):
    _, q = portal(k); ok(f"柱/梁={k} 端", -val(q, "CD", "M", 0), e, 1e-3); ok(" 中央", val(q, "CD", "M", 3), cc, 1e-3); ok(" 公式 60*2k/(2k+1)", 60 * 2 * k / (2 * k + 1), e)
_, q = portal(1e5); ok("柱が非常にかたい→60", -val(q, "CD", "M", 0), 60, 2e-3); _, q = portal(1e-6); ok("やわらかい→0", abs(val(q, "CD", "M", 0)), 0, 1e-3)
ok("半分の固定度なら中央は2倍", 60 / 30, 2)
ok("図13 中央のたわみ（÷両端固定）=3", -val(portal(0.5)[1], "CD", "v", 3) / -min(f.v), 3, 1e-2); ok("約13.7mm", round((5 * 20 * 6000**4 / 384 - 30e6 * 6000**2 / 8) / (E * I), 1), 13.7)
# 3スパン連続梁（外側は回転自由）：真ん中のスパンの端は両端固定の60を超える
c3 = Beam(18, [(0, "pin"), (6, "roller"), (12, "roller"), (18, "roller")], [("w", 0, 18, w)]).solve(); ok("3スパン 端 wL2/10=72", -c3.at("M", 6), w * L**2 / 10); ok("=72", w * L**2 / 10, 72); ok("右の端も72", -c3.at("M", 12), 72); ok("3スパン 中央18", c3.at("M", 9), 18)
# 左右の端が違うとき：両端の平均＋中央＝wL2/8
ok("一端固定 (90+0)/2+45", -(r.at("M", 0) + r.at("M", 6)) / 2 + r.at("M", 3), 90); ok("図15右下 (90+30)/2+30", (90 + 30) / 2 + 30, 90); ok("図15右下の中央 30", f.at("M", 3) - 30 + 10 * 3, 30)
# モールの定理
ok("長方形荷重の中央の曲げ", 60 * 6**2 / 8, max(m.v)); ok("三角形の3分の2", 90 * 6 / 2 * 2 / 3, o.th[0])
# 支点沈下：右が沈む。左端は 60+30、右端は 60-30、中央は 30 のまま（6EIδ/L^2=30 の例）
z("沈下 6EIδ/L2", (lambda D: M(sp.expand((3 * D / l**2) * X**2 - (2 * D / l**3) * X**3)).subs(X, 0) + 6 * EI * D / l**2)(sp.Symbol("D")))
# 練習問題
q1 = Beam(10, [(0, "fix"), (10, "fix")], [("w", 0, 10, 12)]).solve(); ok("練習 端100", -q1.at("M", 0), 12 * 100 / 12); ok("=100", -q1.at("M", 0), 100); ok("中央50", q1.at("M", 5), 50); ok("せん断60", q1.at("Q", 0), 60); ok("単純なら150", 12 * 100 / 8, 150); ok("検算 60*5-60*2.5-100", 60 * 5 - 60 * 2.5 - 100, 50); ok("変曲点 約2.11", round(0.21132 * 10, 2), 2.11)
print(f"== {n} 件すべて一致")
