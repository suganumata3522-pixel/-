# -*- coding: utf-8 -*-
"""静定ラーメン — 本文・図に出る数値の照合（手計算の式 ⇔ 骨組解析）"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from models import *
n = 0


def ok(name, got, want, tol=1e-4):
    global n; n += 1
    assert abs(got - want) <= tol * max(1, abs(want)), f"★NG {name}: {got} != {want}"
    print(f"  OK  {name}: {want:g}")


L, h, P, w = 6, 4, 12, 10
# ── 例題1 門形（ピン＋ローラー）水平力12 ──
f, r = EX1
VB = P * h / L; ok("例1 V_B＝12×4÷6（上向き）", r.react["B"][1], VB); ok("  ＝8", VB, 8); ok("例1 V_A（下向き）", r.react["A"][1], -8); ok("例1 H_A（左向き）", r.react["A"][0], -12); ok("例1 ローラーの水平反力", r.react["B"][0], 0)
for y in (0, 1, 2, 4): ok(f"例1 柱 M＝12y (y={y})", val(r, "AC", "M", y, "l"), 12 * y)
for x in (0, 1.5, 3, 6): ok(f"例1 梁 M＝8(6−x) (x={x})", val(r, "CD", "M", x, "r"), 8 * (6 - x)); assert abs(8 * (6 - x) - (12 * 4 - 8 * x)) < 1e-9
ok("例1 梁の中央 M", val(r, "CD", "M", 3), 24); ok("例1 右柱の M（最大）", max(map(abs, r.info["DB"]["M"])), 0)
ok("例1 Q 左柱", val(r, "AC", "Q", 2), 12); ok("例1 Q 梁", val(r, "CD", "Q", 3), -8); ok("例1 Q 右柱", val(r, "DB", "Q", 2), 0)
ok("例1 N 左柱（引張）", val(r, "AC", "N", 2), 8); ok("例1 N 梁", val(r, "CD", "N", 3), 0); ok("例1 N 右柱（圧縮）", val(r, "DB", "N", 2), -8)
# ── 例題2 等分布 ──
f, r = EX2
ok("例2 合計荷重", w * L, 60); ok("例2 V_A", r.react["A"][1], w * L / 2); ok("例2 V_B", r.react["B"][1], 30); ok("例2 H_A", r.react["A"][0], 0)
ok("例2 梁中央 wL^2/8", extreme(r, "CD", "M")[0], w * L ** 2 / 8); ok("例2 切って計算 30×3−30×1.5", 30 * 3 - 30 * 1.5, 45); ok("例2 位置", extreme(r, "CD", "M")[1], 3)
ok("例2 柱の M", max(map(abs, r.info["AC"]["M"] + r.info["DB"]["M"])), 0); ok("例2 柱の N", val(r, "AC", "N", 2), -30); ok("例2 柱の N(右)", val(r, "DB", "N", 2), -30); ok("例2 柱の Q", val(r, "AC", "Q", 2), 0); ok("例2 梁の N", val(r, "CD", "N", 2), 0); ok("例2 梁左端の Q", val(r, "CD", "Q", 0), 30)
assert r.disp_node["B"][0] > 0; assert val(r, "CD", "th", 0) < 0 < val(r, "CD", "th", 6); n += 1; print("  OK  例2 右脚（ローラー）は外側（右）へ開く")
# ── 例題3 3ヒンジ 等分布 ──
f, r = EX3
H = (30 * 3 - 10 * 3 * 1.5) / 4; ok("例3 H＝(90−45)÷4", H, 11.25); ok("例3 V_A", r.react["A"][1], 30); ok("例3 V_B", r.react["B"][1], 30); ok("例3 H_A（右＝内向き）", r.react["A"][0], H); ok("例3 H_B（左＝内向き）", r.react["B"][0], -H); ok("例3 H＝wL^2/(8h)", w * L ** 2 / (8 * h), H)
ok("例3 左柱頭 M（外側引張）", val(r, "AC", "M", 4, "l"), -45); ok("例3 梁左端 M", val(r, "CE", "M", 0), -45); ok("例3 右柱頭 M", val(r, "DB", "M", 0), -45); ok("例3 ヒンジ M", val(r, "CE", "M", 3, "l"), 0)
for x in (0, 1, 2, 3): ok(f"例3 梁 M＝30x−5x^2−45 (x={x})", val(r, "CE", "M", x, "l"), 30 * x - 5 * x * x - 45)
ok("例3 Q 梁左端", val(r, "CE", "Q", 0), 30); ok("例3 Q 梁右端", val(r, "ED", "Q", 3, "l"), -30); ok("例3 Q 左柱", val(r, "AC", "Q", 2), -11.25); ok("例3 Q 右柱", val(r, "DB", "Q", 2), 11.25)
ok("例3 N 柱", val(r, "AC", "N", 2), -30); ok("例3 N 梁", val(r, "CE", "N", 1), -11.25); ok("例3 ヒンジを渡る鉛直力", val(r, "CE", "Q", 3, "l"), 0)
# ── 3ヒンジ 水平力 ──
f, r = EX4
ok("例4 V_B", r.react["B"][1], 12 * 4 / 6); ok("例4 V_A", r.react["A"][1], -8); ok("例4 H_B＝8×3÷4", r.react["B"][0], -8 * 3 / 4); ok("例4 H_A＝12−6", r.react["A"][0], -6)
ok("例4 左柱頭 M（内側）", val(r, "AC", "M", 4, "l"), 24); ok("例4 梁左端", val(r, "CE", "M", 0), 24); ok("例4 ヒンジ", val(r, "CE", "M", 3, "l"), 0); ok("例4 梁右端（外側）", val(r, "ED", "M", 3, "l"), -24); ok("例4 右柱頭（外側）", val(r, "DB", "M", 0), -24); ok("例4 半減", val(EX1[1], "AC", "M", 4, "l") / 2, 24)
for a in (2, 3, 4):   # ヒンジが中央からずれると分け方が変わる（中央 a＝3 のときだけ半分ずつ）
    fa = Frame().node("A", 0, 0).node("C", 0, 4).node("E", a, 4).node("D", 6, 4).node("B", 6, 0).member("AC", "A", "C").member("CE", "C", "E", hinge_j=True).member("ED", "E", "D").member("DB", "D", "B").support("A", "pin").support("B", "pin").nodal("C", fx=12); ra = fa.solve()
    ok(f"例4 ヒンジ位置 a={a} の H_A＝12a/6", -ra.react["A"][0], 12 * a / 6); ok(f"例4 ヒンジ位置 a={a} の H_B", -ra.react["B"][0], 12 * (6 - a) / 6)
# ── 練習1 L形 ──
f, r = PR1
ok("練1 V", r.react["A"][1], 10); ok("練1 H", r.react["A"][0], 0); ok("練1 固定端 M（反時計回り）", r.react["A"][2], 20); ok("練1 梁の付け根（上側＝外側引張）", val(r, "BC", "M", 0), -10 * 2); ok("練1 先端", val(r, "BC", "M", 2, "l"), 0)
for y in (0, 1.5, 3): ok(f"練1 柱 M 一定 (y={y})", val(r, "AB", "M", y, "l"), -20)
ok("練1 柱 N", val(r, "AB", "N", 1), -10); ok("練1 柱 Q", val(r, "AB", "Q", 1), 0); ok("練1 梁 Q", val(r, "BC", "Q", 1), 10); ok("練1 梁 N", val(r, "BC", "N", 1), 0)
# ── 練習2 高さ3mの3ヒンジ ──
f, r = PR2
ok("練2 H＝45÷3", r.react["A"][0], (90 - 45) / 3); ok("  ＝15", r.react["A"][0], 15); ok("練2 隅角部", val(r, "AC", "M", 3, "l"), -45); ok("練2 V", r.react["A"][1], 30)
# ── 不静定次数（反力＋3×部材＋剛節 の代わりに、反力数−つり合い式3−ヒンジ条件）──
for nm, re, hg, want in (("ピン＋ローラー", 3, 0, 0), ("3ヒンジ", 4, 1, 0), ("両脚ピン", 4, 0, 1), ("両脚固定", 6, 0, 3)): ok(f"余り {nm}", re - 3 - hg, want)
for nm, (f, r) in (("山形", GABLE), ("両脚ピン", PIN2), ("両脚固定", FIX2)): ok(f"図13 {nm} の荷重の合計", r.react["A"][1] + r.react["B"][1], 60)
# ── 引張側（図14・図1・図13 の形）──
assert val(FIX2[1], "AC", "M", 4, "l") < 0 < val(FIX2[1], "AC", "M", 0); assert val(PIN2[1], "AC", "M", 4, "l") < 0; assert val(GABLE[1], "AC", "M", 3, "l") < 0 and abs(val(GABLE[1], "CE", "M", 3 * 0 + GABLE[1].info["CE"]["L"], "l")) < 1e-6
assert max(map(abs, post(False)[1].info["AC"]["M"])) < 1e-6; n += 2
# 角のつり合い：すべての例題の2部材の角で M が等しい（＋＝内側引張どうし・−＝外側引張どうし）
for nm, (f, r) in dict(EX1=EX1, EX2=EX2, EX3=EX3, EX4=EX4, PR1=PR1, PR2=PR2).items():
    ms = list(f.members)
    for a, b in zip(ms, ms[1:]): ok(f"角 {nm} {a}-{b}", val(r, a, "M", r.info[a]["L"], "l"), val(r, b, "M", 0))
print(f"すべて一致：{n}項目")
