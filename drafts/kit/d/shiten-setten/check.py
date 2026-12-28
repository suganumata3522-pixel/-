# -*- coding: utf-8 -*-
"""支点と節点 — 本文と図の数値をすべて照合する"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np
from mech import Beam, Frame, val, extreme
n = 0
def ok(name, a, b, tol=1e-3):
    global n; n += 1
    assert abs(a - b) <= tol * max(1, abs(b)), f"★NG {name}: {a} != {b}"; print(f"  OK  {name}: {a:.5g} = {b:.5g}")
w, L = 10, 6; W = [("w", 0, L, w)]
# ---- 1. 同じ梁・4つの支え方（ソルバー ⇔ 公式 ⇔ 手計算の途中式） ----
s = Beam(L, [(0, "pin"), (L, "roller")], W).solve()
ok("単純 反力", s.react[0][1], w * L / 2); ok("単純 反力=30", s.react[6][1], 30); ok("単純 中央M", s.at("M", 3), w * L**2 / 8); ok("単純 手計算 30×3−30×1.5", 30 * 3 - 30 * 1.5, 45); ok("端M", s.at("M", 0), 0)
c = Beam(L, [(0, "fix")], W).solve()
ok("片持 V", c.react[0][1], 60); ok("片持 M反力(左回り+)", c.react[0][2], 60 * 3); ok("片持 付け根M", c.at("M", 0), -w * L**2 / 2); ok("片持 H", c.react[0][0], 0)
f = Beam(L, [(0, "fix"), (L, "fix")], W).solve()
ok("両固 端", f.at("M", 0), -w * L**2 / 12); ok("両固 端=30", f.at("M", 6, "l"), -30); ok("両固 中央", f.at("M", 3), w * L**2 / 24); ok("両固 45−30", 45 - 30, f.at("M", 3)); ok("両固 反力M 左は左回り", f.react[0][2], 30); ok("両固 反力M 右は右回り", f.react[6][2], -30); ok("両固 V", f.react[0][1], 30)
p = Beam(L, [(0, "fix"), (L, "roller")], W).solve(); (mx, xm), _ = p.peak("M")
ok("一固 固定端", p.at("M", 0), -45); ok("一固 固定端 公式", w * L**2 / 8, 45); ok("一固 R_B", p.react[6][1], 3 * w * L / 8); ok("一固 R_B=22.5", p.react[6][1], 22.5); ok("一固 R_A", p.react[0][1], 37.5)
ok("一固 固定端 手計算 60×3−22.5×6", 60 * 3 - 22.5 * 6, 45); ok("一固 正の最大", mx, 9 * w * L**2 / 128); ok("一固 位置(ローラーから)", L - xm, 2.25); ok("一固 位置 22.5÷10", 22.5 / 10, 2.25)
ok("一固 22.5×2.25=50.625", 22.5 * 2.25, 50.625); ok("一固 10×2.25×1.125=25.3125", 22.5 * 1.125, 25.3125); ok("一固 正の最大=25.3", mx, 25.3, 1e-3)
ok("片持先端たわみ wL^4/8EI", -c.v[-1], w * L**4 / 8); ok("R_B L^3/3EI で打ち消す", 22.5 * L**3 / 3, w * L**4 / 8)
ok("180/45=4倍", 180 / 45, 4); ok("180/30=6倍", 180 / 30, 6)
# ---- 2. なぜ端にMが出るか：端の回転を打ち消す ----
e = Beam(L, [(0, "pin"), (L, "roller")], [("M", 0, 30), ("M", 6, -30)]).solve()
ok("単純梁の端の回転 wL^3/24EI", -s.th[0], w * L**3 / 24); ok("端モーメントの回転 ML/2EI", e.th[0], 30 * L / 2); ok("合計回転0", s.th[0] + e.th[0], 0); ok("端Mだけ 全長一定−30", e.at("M", 3), -30)
for x in (0, 1, 2, 3, 4.5): ok(f"重ね合わせ M x={x}", s.at("M", x) + e.at("M", x), f.at("M", x)); ok(f"重ね合わせ v x={x}", s.at("v", x) + e.at("v", x), f.at("v", x))
# ---- 3. 半固定：端に回転ばね K=2EI/L（張り出した短い材 K=3EI'/l で再現） ----
K = 2 / L; l = 1.0; fr = Frame().node("a", -l, 0).node("A", 0, 0).node("B", L, 0).node("b", L + l, 0).member("s1", "a", "A", EI=K * l / 3).member("m", "A", "B").member("s2", "B", "b", EI=K * l / 3)
fr.support("a", "roller").support("A", "pin").support("B", "roller").support("b", "roller").udl("m", w); r = fr.solve()
ok("ばね 端", val(r, "m", "M", 0), -15); ok("ばね 中央", val(r, "m", "M", 3), 30); ok("ばね 公式", 30 / (1 + 2 / (K * L)), 15)
q = Beam(L, [(0, "pin"), (L, "roller")], [("w", 0, L, w), ("M", 0, 15), ("M", 6, -15)]).solve(); ok("図の描き方の一致 端", q.at("M", 0), -15); ok("図 中央", q.at("M", 3), 30); ok("端+中央=45 (3通り)", (0 + 45) + (15 + 30) + (30 + 15), 135)
# ---- 4. 剛節点とピン節点（門形・柱脚固定・スパン6m・高さ4m・EI一定） ----
def portal(pin):
    g = Frame().node("A", 0, 0).node("C", 0, 4).node("D", 6, 4).node("B", 6, 0).member("AC", "A", "C").member("CD", "C", "D", hinge_i=pin, hinge_j=pin).member("DB", "D", "B").support("A", "fix").support("B", "fix").udl("CD", w); return g.solve()
R, P = portal(False), portal(True)
ok("剛 隅M", val(R, "CD", "M", 0), -22.5); ok("剛 隅M公式 wL²/(6(2+k))", w * 36 / (6 * (2 + 4 / 6)), 22.5); ok("剛 柱頭も同じ", abs(val(R, "AC", "M", 4, "l")), 22.5); ok("剛 中央", val(R, "CD", "M", 3), 22.5); ok("剛 柱脚", abs(val(R, "AC", "M", 0)), 11.25)
ok("ピン 端", val(P, "CD", "M", 0), 0); ok("ピン 中央", val(P, "CD", "M", 3), 45); ok("ピン 柱", max(abs(v) for v in P.info["AC"]["M"]), 0)
ok("剛 梁端と柱頭の回転が同じ", R.info["CD"]["th"][0], R.info["AC"]["th"][-1]); ok("ピン 柱頭は回らない", P.info["AC"]["th"][-1], 0); ok("ピン 梁端は回る", -P.info["CD"]["th"][0], 90); ok("剛 節点回転", -R.info["CD"]["th"][0], 22.5)
assert val(R, "AC", "M", 4, "l") < 0      # 柱頭は外側（左の柱の左側）が引張
# ---- 5. 反力の数と並び（つり合い行列の階数 3 なら動かない） ----
def rank(rs):  # (x, 向き) 向き: 'h','v','m'
    A = np.array([[1 if d == "h" else 0, 1 if d == "v" else 0, x if d == "v" else (1 if d == "m" else 0)] for x, d in rs], float); return np.linalg.matrix_rank(A)
for nm, rs, cnt, rk in (("ローラー2", [(0, "v"), (6, "v")], 2, 2), ("ピン1", [(0, "h"), (0, "v")], 2, 2), ("ピン+ローラー", [(0, "h"), (0, "v"), (6, "v")], 3, 3), ("固定", [(0, "h"), (0, "v"), (0, "m")], 3, 3), ("ピン+ピン", [(0, "h"), (0, "v"), (6, "h"), (6, "v")], 4, 3), ("固定+ローラー", [(0, "h"), (0, "v"), (0, "m"), (6, "v")], 4, 3), ("ローラー3=平行", [(0, "v"), (3, "v"), (6, "v")], 3, 2), ("ピン+横だけ=1点で交わる", [(0, "h"), (0, "v"), (6, "h")], 3, 2)):
    ok(nm + " 反力数", len(rs), cnt); ok(nm + " 階数", rank(rs), rk)
# ---- 6. 練習問題 ----
def quiz(ka, kb):
    g = Frame().node("A", 0, 0).node("B", 6, 0).member("m", "A", "B").support("A", ka).support("B", kb).pload("m", 3, 20).nodal("B", fx=10); return g.solve()
a, b = quiz("pin", "roller"), quiz("roller", "pin")
ok("練習 H_A", a.react["A"][0], -10); ok("練習 H_B", a.react["B"][0], 0); ok("練習 V_A", a.react["A"][1], 10); ok("練習 V_B", a.react["B"][1], 10); ok("練習 20×3÷6", 20 * 3 / 6, 10); ok("練習 N", val(a, "m", "N", 2), 10); ok("練習 M", val(a, "m", "M", 3), 30); ok("練習 20×6÷4", 20 * 6 / 4, 30)
ok("入替 H_A", b.react["A"][0], 0); ok("入替 H_B", b.react["B"][0], -10); ok("入替 V_A", b.react["A"][1], 10); ok("入替 V_B", b.react["B"][1], 10); ok("入替 N", val(b, "m", "N", 2), 0)
# ---- 7. 本文の途中式（例題2・よくある質問） ----
ok("例題2 先端の下がり 10×6^4÷8", 10 * 6**4 / 8, 1620); ok("例題2 1kNで戻る量 6^3÷3", 6**3 / 3, 72); ok("例題2 R_B", 1620 / 72, 22.5); ok("例題2 V_A", 60 - 22.5, 37.5); ok("例題2 V_A ソルバー", p.react[0][1], 37.5); ok("例題2 M_A ソルバー", p.react[0][2], 45)
p1 = Beam(L, [(0, "fix")], [("P", 6, -1)]).solve(); ok("例題2 先端を1で押し上げた変位", p1.v[-1], 72); ok("例題2 先端の下がり ソルバー", -c.v[-1], 1620)
ok("傾き 10×6^3÷24", 10 * 6**3 / 24, 90); ok("傾き 30×6÷2", 30 * 6 / 2, 90); ok("合力", 10 * 6, 60); ok("例題2 ローラー端のM", p.at("M", 6, "l"), 0)
# ---- 8. 言い切りの確認（せん断力・連続梁・節点の数・練習問題の式） ----
ok("例題2 固定端のせん断力は0でない", p.at("Q", 0), 37.5); ok("例題2 せん断力0の位置", p.at("Q", 6 - 2.25), 0); assert 45 > mx
ok("例題1 付け根のせん断力", c.at("Q", 0), 60)
t = Beam(12, [(0, "pin"), (6, "roller"), (12, "roller")], [("w", 0, 12, w)]).solve(); ok("2スパン連続梁 中間支点の曲げは0でない", t.at("M", 6), -45)
ok("剛 中央＝45−22.5", 45 - 22.5, val(R, "CD", "M", 3)); ok("両固 中央の公式", w * L**2 / 24, 15); ok("判別式 門形 n+s+r−2k", 3 + 2 + 6 - 2 * 4, 3); ok("練習 横 10−H_A", 10 + a.react["A"][0], 0); ok("練習 V_A×3", a.react["A"][1] * 3, 30)
print(f"== {n}項目すべて一致")
