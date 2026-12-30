# -*- coding: utf-8 -*-
"""高力ボルトの種類 — 本文・図に出る数値の照合"""
import sys, os, math
n = 0


def ok(name, a, b, tol=1e-9):
    global n
    n += 1; good = abs(a - b) <= tol * max(1, abs(b)); print(f"{'OK ' if good else '★NG'} {name}: {a:.6g} / {b:.6g}"); assert good, name


def sig(v, k=3): return round(v, k - 1 - int(math.floor(math.log10(abs(v)))))      # 有効数字 k 桁


# 早見表2：軸断面積、許容せん断力（施行令第92条の2：長期 0.3To・0.6To、短期 1.5倍。To＝500 N/mm2）
T = {16: (201, 117, 30.2, 60.3, 45.2, 90.5), 20: (314, 182, 47.1, 94.2, 70.7, 141), 22: (380, 226, 57.0, 114, 85.5, 171), 24: (452, 262, 67.9, 136, 102, 204)}
for d, (A, N, l1, l2, s1, s2) in T.items():
    a = math.pi * d**2 / 4; ok(f"M{d} 軸断面積", round(a), A); q = 500 * a / 1000
    for nm, k, v in (("長期1面", 0.3, l1), ("長期2面", 0.6, l2), ("短期1面", 0.45, s1), ("短期2面", 0.9, s2)): ok(f"  {nm}", sig(k * q), v)
    # 別の見方：標準ボルト張力 N の 1/1.1 を設計上の張力とし、すべり係数 0.45・安全率 1.5 とした値と近い（式の確認。本文には書かない）
    assert abs(0.45 * N / 1.1 / 1.5 / (0.3 * q) - 1) < 0.09, d; n += 1
ok("M20 の途中式 47,100 N", 0.3 * 500 * 314, 47100); ok("kN", 47100 / 1000, 47.1); ok("2面は2倍", 47.1 * 2, 94.2); ok("短期 1.5倍", 94.2 * 1.5, 141.3); ok("有効3桁", sig(141.3), 141); ok("0.3×2", 0.3 * 2, 0.6)
ok("基準張力 500×314 = 157 kN", 500 * 314 / 1000, 157); assert 157 < T[20][1]; n += 1
# F10T の読み（10 tf/cm2 → N/mm2）
v = 10 * 9.80665 * 1000 / 100; ok("10 tf/cm2 = 980.665 N/mm2", v, 980.665); ok("約1,000", round(v, -2), 1000)
# F8T の比（告示第2466号）
ok("400/500", 400 / 500, 0.8); ok("8本 → 10本", 8 / 0.8, 10)
# 長さの選び方
def pick(t, add): L = t + add; r = L % 10; return L - r + (0 if r <= 2 else 5 if r <= 7 else 10)
TOR, HEX = {16: 25, 20: 30, 22: 35, 24: 40}, {16: 30, 20: 35, 22: 40, 24: 45}
for d in TOR: ok(f"M{d} JIS形は 5 mm 長い", HEX[d] - TOR[d], 5)
ok("締付け長さ", 12 + 13 + 12, 37); ok("37+30", 37 + TOR[20], 67); ok("65", pick(37, TOR[20]), 65); ok("37+35", 37 + HEX[20], 72); ok("70", pick(37, HEX[20]), 70)
for v in range(60, 76): e = min((abs(v - m), m) for m in range(60, 80, 5))[1]; assert pick(v, 0) == e; n += 1      # 2捨3入・7捨8入は「いちばん近い5の倍数」と同じ
for v, m in ((62, 60), (63, 65), (67, 65), (68, 70)): ok(f"{v}→{m}", pick(v, 0), m)
# 図10の先端の位置（部品の比率 1.4d）が 65 mm になる
ok("図10の先端", 37 + 1.4 * 20, 65)
# 本数の計算例
assert 3.5 < 500 / 141 < 3.6; ok("3.5→4本", math.ceil(500 / 141), 4); ok("別の値でも4本", math.ceil(500 / (0.9 * 500 * math.pi * 100 / 1000)), 4); ok("4本で 564", 141 * 4, 564); ok("3本では 423", 141 * 3, 423); assert 423 < 500 <= 564; n += 2
# 練習問題
ok("(1)", 50 + TOR[22], 85); ok("(1) 丸め", pick(50, TOR[22]), 85); ok("(2)", 141 * 4, 564)
# 図と本文の一致（図のソースにある文字）
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs.py"), encoding="utf-8").read()
for w in ("12+13+12=37", "37+30=67", "141 kN", "564 kN", "3,000 m^2 以下", "9 m 以下", "13 m 以下", "400 ÷ 500 ＝ 0.8 倍", "10 tf"): assert w in src, w; n += 1
doc = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "doc.py"), encoding="utf-8").read()
for w in ("500 × 314 ＝ 157,000 N ＝ 157 kN", "標準ボルト張力 182 kN", "第92条の2第2項", "溶融亜鉛めっきをした鉄骨（雨のかかる屋外など）", "頭の下とナットの下に座金"): assert w in doc, w; n += 1
for w in ("雨のかかる屋外の鉄骨",): assert w not in doc + src, w; n += 1
print(f"== 照合 {n}件 すべて一致")
