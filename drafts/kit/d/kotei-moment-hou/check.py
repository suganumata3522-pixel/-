# -*- coding: utf-8 -*-
"""固定モーメント法 — 本文・図に出る数値の照合（手計算の手順／骨組解析）"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from mech import Beam, Frame, val, extreme
n = 0


def ok(name, a, b, tol=1e-4):
    global n
    n += 1; good = abs(a - b) <= tol * max(1, abs(b)); print(f"{'OK ' if good else '★NG'} {name}: {a:.6g} / {b:.6g}"); assert good, name


# ── 公式：固定端モーメント
b = Beam(6, [(0, "fix"), (6, "fix")], [("w", 0, 6, 20)]).solve(); ok("wL2/12", b.at("M", 0), -20 * 36 / 12); ok(" =60", b.at("M", 6), -60); ok(" 中央 30", b.at("M", 3), 30)
b = Beam(6, [(0, "fix"), (6, "fix")], [("P", 3, 40)]).solve(); ok("PL/8", b.at("M", 0), -40 * 6 / 8)
# ── 単純梁の端の回転 ML/3EI と ML/6EI、他端固定 4EI/L・到達1/2（図3・図5）
b = Beam(6, [(0, "pin"), (6, "roller")], [("M", 0, -60)]).solve(); ok("ML/3EI", -b.th[0], 60 * 6 / 3); ok("ML/6EI（反対向き）", b.th[-1], 60 * 6 / 6)
b = Beam(6, [(0, "pin"), (6, "fix")], [("M", 0, -60)]).solve(); ok("θ=ML/4EI", -b.th[0], 60 * 6 / 4); ok("加えた端は下側 60", b.at("M", 0), 60); ok("反対の端は上側 30", b.at("M", 6), -30); ok("1/3−1/12=1/4", 1 / 3 - 1 / 12, 1 / 4); ok("M=0 は 2/3", b.at("M", 4), 0)
t = [Beam(L, [(0, "pin"), (L, "fix")], [("M", 0, -M)]).solve().th[0] for L, M in ((6, 20), (3, 40))]; ok("図3 同じθ", t[0], t[1])
# ── 図4：6m と 3m の節点に 60
b = Beam(9, [(0, "fix"), (6, "roller"), (9, "fix")], [("M", 6, -60)]).solve(); K1, K2 = 1 / 6, 1 / 3
ok("k=2", K2 / K1, 2); ok("左 20（上）", b.at("M", 6, "l"), -60 * K1 / (K1 + K2)); ok("右 40（下）", b.at("M", 6, "r"), 60 * K2 / (K1 + K2)); ok(" 20", -b.at("M", 6, "l"), 20); ok(" 40", b.at("M", 6, "r"), 40); ok("到達 10", b.at("M", 0), 10); ok("到達 20", b.at("M", 9), -20)
# 図2 分配率
for k, m in ((1, .25), (2, .5), (1, .25)): ok("図2 分配率", k / 4, m)
# 図6 符号と引張側（＋＝時計回り＝mechでは負のモーメント荷重）
b = Beam(6, [(0, "pin"), (6, "roller")], [("M", 0, -40), ("M", 6, -40)]).solve(); ok("左端＋→下側", b.at("M", 0), 40); ok("右端＋→上側", b.at("M", 6), -40)
# ── 例題1：計算表
fem = [-60, 60, 0, 0]; u = fem[1] + fem[2]; dist = [0, -u / 2, -u / 2, 0]; car = [dist[1] / 2, 0, 0, dist[2] / 2]; tot = [a + b + c for a, b, c in zip(fem, dist, car)]
for v, w in zip(tot, (-75, 30, -30, -15)): ok("表の合計", v, w)
ok("到達 −15", car[0], -15)
b = Beam(12, [(0, "fix"), (6, "roller"), (12, "fix")], [("w", 0, 6, 20)]).solve()
ok("A 上75", b.at("M", 0), tot[0]); ok("B 上30（右端は符号が逆）", b.at("M", 6), -tot[1]); ok("B 右側", b.at("M", 6), tot[2]); ok("C 下15", b.at("M", 12), -tot[3])
ok("R_A 67.5", b.react[0][1], 20 * 6 / 2 + (75 - 30) / 6); ok(" 7.5", (75 - 30) / 6, 7.5); ok("x=3.375", 67.5 / 20, 3.375); ok("最大 38.9", b.peak("M")[0][0], 67.5 * 3.375 - 20 * 3.375**2 / 2 - 75); ok("38.9", round(b.peak("M")[0][0], 1), 38.9); ok("113.9", round(67.5 * 3.375 - 20 * 3.375**2 / 2, 1), 113.9); ok(" 位置", b.peak("M")[0][1], 3.375)
# Cがピンの場合（0.75倍）
c = Beam(12, [(0, "fix"), (6, "roller"), (12, "roller")], [("w", 0, 6, 20)]).solve(); ma = 1 / 1.75; ok("3/4", 3 / 4, .75); ok("Cピン BA分配 34.3", round(60 * ma, 1), 34.3); ok("Cピン BC分配 25.7", round(60 * .75 * ma, 1), 25.7); ok("Cピン 解析B", c.at("M", 6), -60 * .75 * ma); ok("Cピン 解析A", c.at("M", 0), -(60 + 30 * ma)); ok("Cピン C=0", c.at("M", 12), 0)


# ── 例題2：門形ラーメン
def portal(Ic=1.0):
    f = Frame().node("A", 0, 0).node("B", 0, 4).node("C", 8, 4).node("D", 8, 0).member("AB", "A", "B", EI=Ic, EA=1e8).member("BC", "B", "C", EA=1e8).member("CD", "C", "D", EI=Ic, EA=1e8).support("A", "fix").support("D", "fix").udl("BC", 24); return f.solve()


r = portal(); ok("固定端 128", 24 * 64 / 12, 128); ok("剛比 0.5", (1 / 8) / (1 / 4), .5); ok("有効剛比", .5 / 2, .25); ok("柱 0.8", 1 / 1.25, .8); ok("梁 0.2", .25 / 1.25, .2)
ok("柱頭 102.4", -val(r, "AB", "M", 4), 128 * .8); ok("梁端 102.4", -val(r, "BC", "M", 0), 128 - 128 * .2); ok("分配 25.6", 128 * .2, 25.6); ok("柱脚 51.2（内側）", val(r, "AB", "M", 0), 102.4 / 2); ok("中央 89.6", val(r, "BC", "M", 4), 24 * 64 / 8 - 102.4); ok("192", 102.4 + 89.6, 192); ok("対称 C", val(r, "BC", "M", 8), val(r, "BC", "M", 0)); ok("柱脚D（外側＝右、内側が引張）", val(r, "CD", "M", 4), val(r, "AB", "M", 0)); ok("横に動かない", abs(r.disp_node["B"][0]) < 1e-4, True)
ok("BとCは逆回り", r.disp_node["B"][2], -r.disp_node["C"][2]); ok("Bは時計回り", r.disp_node["B"][2] < 0, True); ok("4−2=2", 4 - 4 / 2, 2)
r2 = portal(2.0); ok("柱2倍 113.8", round(128 * 2 / 2.25, 1), 113.8); ok("柱2倍 解析", -val(r2, "AB", "M", 4), 128 * 2 / 2.25); ok("柱2倍 中央 78.2", round(val(r2, "BC", "M", 4), 1), 78.2)
# ── くり返し（図12・表）
uB, uC, cB, bB = -128.0, 128.0, 0, -128.0; hist = []
for i in range(4):
    dcB, dbB = -uB * 2 / 3, -uB / 3; dbC = -uC / 3; cB += dcB; bB += dbB; hist.append((abs(uB), dcB, dbB, dbC / 2, cB, bB)); bB += dbC / 2; uB, uC = dbC / 2, dbB / 2
for i, w in enumerate((128, 21.3, 3.6, 0.6)): ok(f"残り {i}回後", round(hist[i][0], 1), w)
for i, w in enumerate((85.3, 99.6, 101.9)): ok(f"柱頭 {i + 1}回後", round(hist[i][4], 1), w)
for i, w in enumerate(((85.33, 42.67, -21.33), (14.22, 7.11, -3.56), (2.37, 1.19, -0.59))):
    for k in range(3): ok(f"表 {i + 1}回目", round(hist[i][1 + k], 2), w[k])
ok("3回で止めたとき 柱＋梁＝0", hist[2][4] + hist[2][5], 0); ok("比 1/6", hist[1][0] / hist[0][0], 1 / 6); ok("99.5%", round(hist[2][4] / 102.4 * 100, 1), 99.5); ok("83%", round(hist[0][4] / 102.4 * 100), 83)
ok("柱脚 51.0", round(hist[2][4] / 2, 1), 51.0)
# BとCを1つずつゆるめても同じ値に近づく
u = [-128.0, 128.0]; col = [0.0, 0.0]
for i in range(20): j = i % 2; col[j] += -u[j] * 2 / 3; u[1 - j] += -u[j] / 3 / 2; u[j] = 0
ok("1つずつゆるめる 102.4", col[0], 102.4); ok(" C側", col[1], -102.4)
# 取り違えた分配率でも合計は0／Bまわりのつり合い／一端固定・他端ピン
ok("−40と−20でも0", (60 - 40) + (0 - 20), 0); ok("Bまわり", 67.5 * 6 - 20 * 6 * 3 - 75 + 30, 0)
b = Beam(6, [(0, "fix"), (6, "roller")], [("w", 0, 6, 20)]).solve(); ok("wL2/8", b.at("M", 0), -20 * 36 / 8)
b = Beam(6, [(0, "fix"), (6, "roller")], [("P", 3, 40)]).solve(); ok("3PL/16", b.at("M", 0), -3 * 40 * 6 / 16)
# ── 間違えやすい点・練習問題
ok("120", 60 + 30 + 30, 120); ok("1.25", 1 / 4 + 1 / 2 + 1 / 2, 1.25)
import figs
fr, q = figs.cross4(); ok("Σk 5", 1 + 1 + 2 + 1, 5)
ok("左 10（上）", val(q, "l", "M", 4), -50 * 1 / 5); ok("左 到達5（下）", val(q, "l", "M", 0), 5); ok("右 20（下）", val(q, "r", "M", 0), 50 * 2 / 5); ok("右 到達10（上）", val(q, "r", "M", 4), -10); ok("上 10", abs(val(q, "t", "M", 0)), 10); ok("上 5", abs(val(q, "t", "M", 4)), 5); ok("下 10", abs(val(q, "b", "M", 4)), 10); ok("下 5", abs(val(q, "b", "M", 0)), 5); ok("合計 50", 10 + 10 + 20 + 10, 50)
print(f"== 照合 {n}件 すべて一致")
