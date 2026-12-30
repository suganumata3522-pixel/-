# -*- coding: utf-8 -*-
"""トラスの種類 — 本文・図に出る数値の照合（節点法の連立方程式／骨組解析／切断法の手計算）"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np, figs
from mech import Frame, Beam, val
n = 0


def ok(name, a, b, tol=1e-6):
    global n
    n += 1; good = abs(a - b) <= tol * max(1.0, abs(b)); print(f"{'OK ' if good else '★NG'} {name}: {a:.6g} / {b:.6g}"); assert good, name


def yes(name, c):
    global n
    n += 1; print(("OK  " if c else "★NG ") + name); assert c, name


def frame(nd, mm, load, pin, rol):
    """別の求め方：両端ピンの部材を並べた骨組を、剛性法で解く"""
    fr = Frame(); [fr.node(k, *v) for k, v in nd.items()]; [fr.member(str(i), a, b, hinge_i=True, hinge_j=True) for i, (a, b) in enumerate(mm)]; fr.support(pin, "pin").support(rol, "roller"); [fr.nodal(k, fx=v[0], fy=v[1]) for k, v in load.items()]
    r = fr.solve(nseg=2); return [val(r, str(i), "N", 0.01) for i in range(len(mm))], r


def both(tag, nd, mm, load, pin, rol, N=None):
    a, R = figs.solve(nd, mm, load, pin, rol); b, r = frame(nd, mm, load, pin, rol); yes(f"{tag}：節点法＝骨組解析（{len(mm)}本）", max(abs(x - y) for x, y in zip(a, b)) < 1e-4)
    if N is not None: yes(f"{tag}：図の値と同じ", max(abs(x - y) for x, y in zip(a, N)) < 1e-9)
    return a, R


r2 = math.sqrt(2)
# 1. プラットとハウ（図4・表）
for tag, nd, mm, N, dia, ver, top, bot in (("プラット", figs.PN, figs.PM, figs.PV, [25 * r2, 15 * r2, 5 * r2], [-25, -25, -15, -10], [-25, -40, -45], [0, 25, 40]), ("ハウ", figs.HN, figs.HM, figs.HV, [-25 * r2, -15 * r2, -5 * r2], [0, 15, 5, 0], [0, -25, -40], [25, 40, 45])):
    a, R = both(tag, nd, mm, figs.L5, "B0", "B6", N); ok(tag + " 反力", R[1], 25); ok(tag + " 反力の合計", R[1] + R[2], 50)
    for g, i0, v in (("斜材", 19, dia), ("垂直材", 12, ver), ("上弦材", 6, top), ("下弦材", 0, bot)):
        for i, x in enumerate(v): ok(f"{tag} {g}{i + 1}", a[i0 + i], x, 1e-9)
    for g, i0, k in (("斜材", 19, 6), ("垂直材", 12, 7), ("上弦材", 6, 6), ("下弦材", 0, 6)): yes(f"{tag} {g} 左右対称", all(abs(a[i0 + i] - a[i0 + k - 1 - i]) < 1e-9 for i in range(k)))
    ok(tag + " 弦材の最大 45", max(abs(x) for x in a[:12]), 45)
yes("斜材の大きさは同じで符号が逆", all(abs(figs.PV[19 + i] + figs.HV[19 + i]) < 1e-9 for i in range(6)))
for v, s in ((25, 35.4), (15, 21.2), (5, 7.1)): ok(f"{v}×√2 → {s}", round(v * r2, 1), s)
# 単純梁に置きかえた曲げモーメントとせん断力（切断法）
b = Beam(12, [(0, "pin"), (12, "roller")], [("P", 2 * i, 10, "") for i in range(1, 6)]).solve()
for x, M in ((2, 50), (4, 80), (6, 90)): ok(f"M({x}m)", b.at("M", x), M, 1e-5); ok(f" 弦材 {M / 2:g}", M / 2, {50: 25, 80: 40, 90: 45}[M])
ok("手計算 90", 25 * 6 - 10 * 4 - 10 * 2, 90); [ok(f"区画{i + 1}のせん断力", b.at("Q", 1 + 2 * i), q, 1e-5) for i, q in enumerate((25, 15, 5))]
# 高さと弦材の力（図10）
for h, v in ((1.5, 60), (2, 45), (3, 30)):
    nd, mm = figs.para(6, 2, h, "P"); a, _ = both(f"高さ{h}", nd, mm, figs.L5, "B0", "B6"); ok(f"高さ{h} 中央の上弦材", -a[8], v); ok(" 90÷高さ", 90 / h, v)
ok("2m→3m で 2/3", 30 / 45, 2 / 3); ok("45度の斜材 約2.8 m", round(2 * r2, 1), 2.8); ok("長さ√2倍で座屈の力は半分", (1 / r2) ** 2, 0.5)
# 2. なぜ（図6）：左が上、右が下へずれたときの対角線の長さ
a_, d_ = figs.QA, figs.QD; L0 = math.hypot(a_, a_); yes("下がる向きの対角線は伸びる", math.hypot(a_, a_ + d_) > L0); yes("上がる向きの対角線は縮む", math.hypot(a_, a_ - d_) < L0)
# 四角い区画に斜材を1本入れた骨組：左を固定し、右の節点を下へ押す（せん断 V=10）
sq = {"BL": (0, 0), "TL": (0, 2), "BR": (2, 0), "TR": (2, 2)}
for nm, dg, sg in (("下がる", ("TL", "BR"), 1), ("上がる", ("BL", "TR"), -1)):
    fr = Frame(); [fr.node(k, *v) for k, v in sq.items()]; ms = [("BL", "BR"), ("TL", "TR"), ("BR", "TR"), dg]; [fr.member(str(i), p, q, hinge_i=True, hinge_j=True) for i, (p, q) in enumerate(ms)]; fr.support("BL", "pin").support("TL", "pin"); fr.nodal("TR", fy=-10); r = fr.solve(nseg=2); ok(f"1区画・{nm}向き", val(r, "3", "N", 0.1), sg * 10 * r2, 1e-4)
# 荷重が片側に偏ると、中央付近の斜材は逆になる
a, _ = both("右寄りの荷重だけ", figs.PN, figs.PM, {"T5": (0, -10)}, "B0", "B6"); print("   プラット・右端近くだけに荷重：斜材", [round(x, 2) for x in a[19:]]); yes("右半分の内側2本が圧縮に変わる", a[22] < 0 and a[23] < 0 and a[24] > 0 and all(x > 0 for x in a[19:22]))
# 上向きの荷重（図12）
nd, mm = figs.para(4, 2, 2.2, "P"); up, _ = both("上向き", nd, mm, figs.DN(["T1", "T2", "T3"], -10), "B0", "B4"); dn, _ = figs.solve(nd, mm, figs.DN(["T1", "T2", "T3"], 10), "B0", "B4"); yes("上向きで符号がすべて逆", all(abs(x + y) < 1e-9 for x, y in zip(up, dn))); yes("斜材は圧縮へ", all(x < 0 for x in up[13:17]) and all(x > 0 for x in dn[13:17]))
# 3. 力が 0 の部材
a, _ = both("ハウ・下の中央に吊る", figs.HN, figs.HM, {"B3": (0, -10)}, "B0", "B6"); ok("中央の垂直材 引張10", a[15], 10); a, _ = both("ハウ・端の上に載せる", figs.HN, figs.HM, {"T0": (0, -10)}, "B0", "B6"); ok("端の垂直材 圧縮10", a[12], -10)
a, _ = both("プラット・横の力", figs.PN, figs.PM, {"T3": (10, 0)}, "B0", "B6"); yes("下弦材の端も 0 でなくなる", abs(a[0]) > 1)
# 4. ワーレン（図8）
a, R = both("ワーレン", figs.WN, figs.WM, figs.DN(["T1", "T2", "T3", "T4"]), "B0", "B4", figs.WV); ok("反力20", R[1], 20)
for i, v in enumerate((15, 30, 30, 15, -22.5, -30, -22.5, -25, 12.5, -12.5, 0, 0, -12.5, 12.5, -25)): ok(f"ワーレン {i}", a[i], v)
ok("斜材の長さ 2.5 m", math.hypot(1.5, 2), 2.5); ok("20÷0.8", 20 / 0.8, 25); ok("10÷0.8", 10 / 0.8, 12.5); ok("上下の比 0.8", 2 / 2.5, 0.8); ok("中央の区画のせん断力", 20 - 10 - 10, 0)
# 図1の略図（4区画・3区画）：色の向き
for kd, sg in (("P", 1), ("H", -1)): nd, mm = figs.para(4, 2, 2, kd); a, _ = both("図1 " + kd, nd, mm, figs.DN(["T1", "T2", "T3"]), "B0", "B4"); yes("図1の斜材", all(sg * x > 0 for x in a[13:17]))
nd, mm = figs.warren(3, 8 / 3, 2); a, _ = both("図1 ワーレン", nd, mm, figs.DN(["T1", "T2", "T3"]), "B0", "B3"); yes("端から 圧縮・引張・圧縮", [x > 0 for x in a[5:]] == [False, True, False, False, True, False])
# 5. キングポスト（図9）
a, R = both("キングポスト", figs.KN, figs.KM, {"C": (0, -10), "M": (0, -4)}, "A", "B", figs.KV); L = math.hypot(3, 1.5); ok("合掌の長さ 約3.35", round(L, 2), 3.35); ok("反力7", R[1], 7); ok("合掌 7×L÷1.5", -a[2], 7 * L / 1.5); ok("合掌 約15.7", round(-a[2], 1), 15.7); ok("7×3.354÷1.5 ≒ 15.7", round(7 * 3.354 / 1.5, 1), 15.7); ok("陸梁", a[0], 7 * 3 / 1.5); ok("陸梁14", a[0], 14); ok("真束4", a[4], 4); ok("棟の上下 10＋4＝7×2", 2 * -a[2] * 1.5 / L, 14)
a, _ = both("天井の荷重なし", figs.KN, figs.KM, {"C": (0, -10)}, "A", "B"); ok("真束 0", a[4], 0)
nd = dict(figs.KN); nd.update({"D": (1.5, .75), "E": (4.5, .75)}); mm = [("A", "M"), ("M", "B"), ("A", "D"), ("D", "C"), ("C", "E"), ("E", "B"), ("M", "C"), ("M", "D"), ("M", "E")]; a, _ = both("方づえつき", nd, mm, {"C": (0, -10), "D": (0, -10), "E": (0, -10), "M": (0, -4)}, "A", "B"); print("   方づえつき：真束", round(a[6], 2), "方づえ", round(a[7], 2)); yes("方づえは圧縮、真束の引張は増える", a[7] < 0 and a[8] < 0 and a[6] > 4)
# 6. 立体トラス（図11）
N, R = figs.smodel(); nt, nb = len(figs.ST), len(figs.SB); yes("上の格子はすべて圧縮", max(N[:nt]) < 0); yes("下の格子はすべて引張", min(N[nt:nt + nb]) > 0); ok("反力の合計", sum(v[2] for v in R.values()), (figs.SX - 1) * (figs.SY - 1), 1e-6)
sx = sum(v[2] for k, v in R.items() if k[1] in (0, figs.SX) and k[2] not in (0, figs.SY)); sy = sum(v[2] for k, v in R.items() if k[2] in (0, figs.SY) and k[1] not in (0, figs.SX)); yes(f"2方向に流れる（長い方向 {sx:.2f}、短い方向 {sy:.2f}）", sx > 0 and sy > sx)
# 7. 練習問題（図13）
a, R = both("練習", figs.QN, figs.QM, figs.DN(["T1", "T2", "T3"], 30), "B0", "B4", figs.QV); ok("反力45", R[1], 45); ok("M=120", 45 * 4 - 30 * 2, 120); ok("120÷1.5", 120 / 1.5, 80); ok("下弦材 A 引張80", a[1], 80); yes("斜材はすべて圧縮", all(x < 0 for x in a[13:17]))
print(f"== 照合 {n}件 すべて一致")
