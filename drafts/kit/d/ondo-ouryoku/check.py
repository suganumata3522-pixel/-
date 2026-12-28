# -*- coding: utf-8 -*-
"""温度応力 — 本文・図に出る数値の照合（手計算の式／骨組解析／単位換算）"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from mech import Frame, val
import figs
n = 0


def ok(name, a, b, tol=1e-4):
    global n
    n += 1; good = abs(a - b) <= tol * max(1, abs(b)); print(f"{'OK ' if good else '★NG'} {name}: {a:.6g} / {b:.6g}"); assert good, name


E, AS, AC, EC = 205000, 1.2e-5, 1.0e-5, 23000
# 伸びる量（図3・4・7）
ok("1 m・1 ℃で 0.012 mm", AS * 1 * 1000, 0.012); ok("α×ΔT", AS * 30, 3.6e-4); ok("例題1 21.6 mm", AS * 30 * 60000, 21.6); ok("10 m で 3.6 mm", AS * 30 * 10000, 3.6)
ok("鉄筋 1 m 30℃ 0.36", AS * 30 * 1000, 0.36); ok("コンクリート 1 m 30℃ 0.30", AC * 30 * 1000, 0.30); ok("ステンレス 1 m 30℃ 0.51", 1.7e-5 * 30 * 1000, 0.51)
ok("expansion-joint の記事の例 100 m 30℃ 30 mm", AC * 30 * 100000, 30)
# 応力度（図5〜8）
s = E * AS * 30; ok("205000×1.2e-5", E * AS, 2.46); ok("σ=73.8", s, 73.8); ok("N=73.8×4680", 73.8 * 4680, 345384); ok("約345 kN", 345.384, 345, 2e-3); ok("約35トン", 345.384 / 9.80665, 35, 1e-2)
A = 2 * 150 * 9 + (300 - 18) * 6.5 + (4 - 3.141592653589793) * 13 ** 2; ok("H-300×150 の A 46.8 cm²", A / 100, 46.8, 1e-3)
for L in (10, 60):      # 別の求め方：両端固定の棒を解析（伸ばす節点力の置き換え）
    EA = E * 1e-3 * 4680; P = EA * AS * 30; fr = Frame().node("a", 0, 0).node("m", L / 2, 0).node("b", L, 0).member("1", "a", "m", EA=EA).member("2", "m", "b", EA=EA).support("a", "fix").support("b", "fix").nodal("a", fx=-P).nodal("b", fx=P); r = fr.solve()
    N = val(r, "1", "N", L / 4) - P; ok(f"解析 L={L} m の軸力（圧縮）", N, -345.384); ok(f"解析 L={L} m の σ", N * 1000 / 4680, -73.8)
ok("夏 +15℃", E * AS * (35 - 20), 36.9); ok("冬 -20℃", E * AS * (20 - 0), 49.2)
# 60 m の建物（図9）
r = figs.tatemono()
for i, d in enumerate((-10.8, -7.2, -3.6, 0, 3.6, 7.2, 10.8)): ok(f"柱{i + 1}の頭の動き", r.disp_node[f"t{i}"][0] * 1000, d, 1e-3)
ok("ΔL/2", 21.6 / 2, 10.8); ok("α×ΔT×30 m", AS * 30 * 30000, 10.8)
# 端の柱（図10）
I = 20200e4; K = 12 * E * I / 4000 ** 3; Q = K * 10.8; ok("K N/mm", K, 7764.4, 1e-3); ok("Q=83.9 kN", Q / 1000, 83.9, 1e-3); ok("分子 12EIδ", 12 * E * I * 10.8, 5.3667e15, 1e-3); ok("分母 h³", 4000 ** 3, 6.4e10)
ok("M=Qh/2 83.9×4/2", 83.9 * 4 / 2, 167.8); ok("M 約168", Q / 1000 * 4 / 2, 168, 3e-3)
I0 = (300 * 300 ** 3 - 290 * 270 ** 3) / 12 + 4 * (0.2146 * 13 ** 2) * (135 - 0.2234 * 13) ** 2; ok("H-300×300 の Ix", I0 / 1e4, 20200, 5e-3)
fr = Frame().node("B", 0, 0).node("T", 0, 4).member("c", "B", "T", EI=E * I * 1e-9).support("B", "fix").support("T", "fix", ux=False).nodal("T", fx=Q / 1000); r = fr.solve()
ok("解析 δ", r.disp_node["T"][0] * 1000, 10.8); ok("解析 柱脚 |M|", abs(val(r, "c", "M", 0)), Q / 1000 * 2); ok("解析 柱頭 |M|", abs(val(r, "c", "M", 4)), Q / 1000 * 2); ok("解析 中央 M=0", val(r, "c", "M", 2), 0)
# 継ぎ目で30 m に分ける
ok("30 m の端 5.4 mm", AS * 30 * 15000, 5.4); ok("30 m の端の柱 約42 kN", K * 5.4 / 1000, 42, 3e-3)
# 本文「実際の力はこれより小さい」：梁の軸剛性・曲げ剛性を入れた骨組で確かめる
EA = E * 1e-3 * 4680; EIb = E * 7210e4 * 1e-9; fr = Frame()
for i in range(7): fr.node(f"b{i}", 10 * i, 0).node(f"t{i}", 10 * i, 4).member(f"c{i}", f"b{i}", f"t{i}", EI=E * I * 1e-9, EA=E * 1e-3 * 11850).support(f"b{i}", "fix")
for i in range(6): fr.member(f"g{i}", f"t{i}", f"t{i + 1}", EI=EIb, EA=EA)
P = EA * AS * 30; fr.nodal("t0", fx=-P).nodal("t6", fx=P); r = fr.solve(); d = r.disp_node["t6"][0] * 1000; q = abs(val(r, "c6", "Q", 2)); print(f"    実際に近い骨組：端の動き {d:.2f} mm、端の柱のせん断力 {q:.1f} kN"); ok('骨組 端の動き 約9.4 mm', d, 9.4, 5e-3); ok('骨組 端の柱 約27 kN', q, 27, 2e-2)
Ng = [abs(val(r, f"g{i}", "N", 5) - P) for i in range(3)]; Qc = [abs(val(r, f"c{i}", "Q", 2)) for i in range(3)]; print("    梁の圧縮力", Ng, "柱", Qc)
for a, b, nm in zip(Ng, (27, 49, 60), ("端", "2つめ", "中央寄り")): ok(f"梁の圧縮力 {nm}", a, b, 2e-2)
for a, b, nm in zip(Qc, (27, 23, 11), ("端", "2本め", "3本め")): ok(f"柱が押し返す力 {nm}", a, b, 4e-2)
for i in range(3): ok(f"梁の圧縮力＝柱の力の合計 {i + 1}", Ng[i], sum(Qc[:i + 1]), 1e-3)
ok("梁の圧縮の符号", 1.0 if val(r, "g2", "N", 5) - P < 0 else 0.0, 1.0)
print(f"    回転しない場合の Q（δ=9.4）{K * d / 1000:.1f} kN"); ok("動きの減りは1割ほど", 1 - d / 10.8, 0.13, 1e-2); ok("Q は約1/3", q / 83.9, 1 / 3, 2e-2); ok("α×ΔT 0.0002", AC * 20, 2e-4)
# 静定・不静定（図11）：静定なら応力0
r = Frame().node("a", 0, 0).node("b", 6, 0).member("1", "a", "b", EA=1000).support("a", "pin").support("b", "roller").nodal("a", fx=-1000 * AS * 30).nodal("b", fx=1000 * AS * 30).solve(); ok("単純梁の軸力 0", val(r, "1", "N", 3) - 1000 * AS * 30, 0)
# 上下の温度差（図12）幅1 m
k = AC * 20 / 200; Is = 1000 * 200 ** 3 / 12; M = EC * Is * k; ok("曲率 1e-6 /mm", k, 1e-6); ok("反り kL²/8", k * 6000 ** 2 / 8, 4.5); ok("I", Is, 6.6667e8, 1e-3); ok("M 15.3 kN・m", M / 1e6, 15.3, 3e-3); ok("σ=M/Z 2.3", M / (1000 * 200 ** 2 / 6), 2.3); ok("σ=Eα×10", EC * AC * 10, 2.3)
fr = Frame().node("a", 0, 0).node("b", 6, 0).member("1", "a", "b", EI=EC * Is * 1e-9).support("a", "pin").support("b", "roller").nodal("a", m=M / 1e6).nodal("b", m=-M / 1e6); r = fr.solve(); ok("解析 中央が上へ 4.5 mm", max(r.info["1"]["v"]) * 1000, 4.5)
# 端を平らに戻すモーメントは下側引張（＋）
ok("戻すモーメントの符号（下側引張）", -val(r, "1", "M", 3), M / 1e6)
# 練習問題（図15・16）
ok("8 mm", AC * 20 * 40000, 8); ok("23000×1e-5", EC * AC, 0.23); ok("4.6 N/mm²", EC * AC * 20, 4.6)
print(f"== {n}項目すべて一致")
