# -*- coding: utf-8 -*-
"""GL・FL・SL — 本文・図に出る数値の照合。1つの値を、別の順番の足し引きでも確かめる"""
import sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import figs as G
n = 0


def ok(name, a, b, tol=1e-6):
    global n
    n += 1; good = abs(a - b) <= tol * max(1e-9, abs(b)) + 1e-12; print(f"{'OK ' if good else '★NG'} {name}: {a:g} / {b:g}"); assert good, name


# 標準の例（図1・2・6）
FL1, FL2 = G.GF, G.GF + G.KAI; SL2 = FL2 - G.SHI
ok("1FL=GL+300", FL1, 300); ok("2FL=GL+3,300", FL2, 3300); ok("2SL=2FL-60", SL2 - FL2, -60); ok("下地45+床材15", 45 + 15, G.SHI)
ok("階高の内訳", G.SHI + G.SLAB + G.FUT + G.CH, G.KAI); ok("天井から上 600", G.SHI + G.SLAB + G.FUT, 600); ok("600+2,400", 600 + G.CH, 3000)
ok("天井の高さ（下から）", FL1 + G.CH, 2700); ok("天井の高さ（上から）", FL2 - 600, 2700); assert 300 < G.FUT, "梁 H-300 が天井ふところに入る"
# スラブの段差（図4）
ok("段差100", 160 - 60, 100); ok("SLの差（FLをそろえる）", (0 - 60) - (0 - 160), 100)
# 天端（図5）：鉄骨の梁
ok("梁天端 SL-150", -150, 0 - 150)
# 天井高（図7）：傾いた天井の平均を、面積÷幅でも確かめる
ok("平均2.3", (2.0 + 2.6) / 2, 2.3); N = 20000; ok("面積÷幅", sum(2.0 + 0.6 * (i + 0.5) / N for i in range(N)) / N, 2.3, 1e-6); assert 2.3 >= 2.1 and 2.4 >= 2.1 and 2.0 < 2.1
# 計算の階高（図8）：式と、梁の中心の高さの引き算
u, d = G.SHI + G.BM_D / 2, G.SHI + G.FG_D / 2; ok("2FL→2階の梁の中心", u, 310); ok("1FL→基礎梁の中心", d, 560); ok("計算の階高", G.KAI + d - u, 3250); ok("中心の高さの差", (FL2 - u) - (FL1 - d), 3250)
ok("上下の階で仕上げと梁せいが同じなら図面と同じ", (2 * G.KAI - u) - (G.KAI - u), G.KAI)
# 地盤面（図9）：長方形 6×8 m の外周に沿った地面の高さの平均（一方向に0→1.2 m の一様な傾き）
import math
per = []; L, B, M = 6.0, 8.0, 4000
for i in range(M): t = (i + 0.5) / M; per += [(1.2 * t, L / M), (1.2 * t, L / M), (0.0, B / M), (1.2, B / M)]
ok("外周の平均 0.6", sum(h * w for h, w in per) / sum(w for _, w in per), 0.6, 1e-6); ok("真ん中", (0 + 1.2) / 2, 0.6); assert 1.2 <= 3
# BM（図10）
ok("KBM+450", 100 + 350, 450); ok("1FL-KBM を上から", 450 - 350, 100)
# 例題（図11）：GL から順にと、階高の中だけで
F2 = G.R0 + G.RK; S2 = F2 - G.RS_; B2 = S2 - G.RD; C1 = G.R0 + G.RCH
for nm, a, b in (("2FL", F2, 4000), ("2SL", S2, 3900), ("梁下端", B2, 3200), ("天井", C1, 2900), ("すき間", B2 - C1, 300), ("すき間（階高から引く）", G.RK - G.RS_ - G.RD - G.RCH, 300)): ok("例題 " + nm, a, b)
# 練習問題（図13）
ok("2FL=GL+3,600", G.Q1 + G.QK, 3600); ok("2SL=GL+3,520", G.Q1 + G.QK - G.QS, 3520); ok("別の順番", G.Q1 + (G.QK - G.QS), 3520)


# 本文と図に書いた「式 ＝ 数」を、すべて計算し直す
def exprs(path):
    s = open(path, encoding="utf-8").read(); s = "\n".join(re.findall(r'"((?:[^"\\]|\\.)*)"', s))
    for a, b in (("＋", "+"), ("−", "-"), ("×", "*"), ("÷", "/"), ("＝", "="), (",", ""), ("\\\\times", "*"), ("**", ""), ("（", "("), ("）", ")")): s = s.replace(a, b)
    for m in re.finditer(r"(?<![A-Za-z\d.])((?:\d+(?:\.\d+)?\s*[-+*/]\s*)+\d+(?:\.\d+)?)\s*=\s*(\d+(?:\.\d+)?)", s): yield m.group(1), float(m.group(2))


for f in ("doc.py", "figs.py"):
    for e, v in exprs(os.path.join(HERE, f)): ok(f"{f} の式 {e.strip()}", eval(e), v, 1e-9)
print(f"== 照合 {n}件 すべて一致")
