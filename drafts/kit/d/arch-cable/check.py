# -*- coding: utf-8 -*-
"""本文・図に出る数値の照合。公式とソルバー（または別の切り方）の2通りで確かめる。"""
from arch import *
n = 0
def eq(name, a, b, tol=1e-3):
    global n; n += 1; ok = abs(a - b) <= tol * max(1, abs(b)); print(("  OK  " if ok else " ★NG "), f"{name}: {a:.5g} / {b:.5g}"); assert ok, name

L, w = 40, 10
b = Beam(L, [(0, "pin"), (L, "roller")], [("w", 0, L, w)]).solve()
eq("単純梁 M=wL²/8", b.peak()[0][0], 2000); eq("公式", w * L**2 / 8, 2000); eq("単純梁 反力", b.react[0][1], 200)
eq("x=10m の単純梁M", b.at("M", 10), 1500); eq("手計算 200×10−100×5", 200 * 10 - 100 * 5, 1500)

for f, H, N in ((8, 250, 320), (4, 500, 539)):
    r, xs, M = arch(L, para(L, f), w); RA, RB = r.react[0], r.react[80]
    eq(f"f={f} H(ソルバー)", RA[0], H); eq("  右端は左向き", RB[0], -H); eq("  V", RA[1], 200); eq("  H公式", w * L**2 / (8 * f), H); eq("  頂部のつり合い", (200 * 20 - 200 * 10) / f, H)
    eq("  放物線の曲げ(節点)", max(map(abs, M)), 0, 1e-2)
    fine = max(abs(v) for m in r.info.values() for v in m["M"]); print("      部材途中まで含む最大", round(fine, 3), "kN・m（折れ線近似の分 w dx²/8）"); assert fine < 0.4
    eq("  支点の軸力 約", math.hypot(H, 200), N, 1.1e-3); eq("  ソルバーの軸力", -r.info[0]["N"][0], N, 5e-3)
    eq("  頂部の軸力", -r.info[39]["N"][-1], H, 1e-2); eq("  支点の勾配 4f/L = V/H", 4 * f / L, 200 / H)
eq("4000=2000+8H", 2000 + 8 * 250, 200 * 20)
eq("アーチの高さ x=10", para(L, 8)(10), 6); eq("H×y=1500", 250 * 6, 1500); eq("x=10 のM", 1500 - 250 * 6, 0)

# 荷重だけ（ローラー）と H だけの重ね合わせ
r1, xs, M1 = arch(L, para(L, 8), w, crown=False, sup=("pin", "roller")); r2, _, M2 = arch(L, para(L, 8), 0, crown=False, sup=("pin", "roller"), fxB=-250)
eq("荷重だけ 中央", M1[40], 2000); eq("荷重だけ x=10", M1[20], 1500); eq("Hだけ 中央", M2[40], -2000); eq("Hだけ x=10", M2[20], -1500)
eq("ローラーの水平移動は外向き", 1.0 if r1.disp_node[80][0] > 0 else 0, 1); eq("荷重だけの水平反力", r1.react[0][0], 0, 1e-4)
r3, _, _ = arch(L, para(L, 8), 0, crown=False, sup=("pin", "roller"), fxB=1); eq("支点が開くと頂部は下がる", 1.0 if r3.disp_node[40][1] < 0 else 0, 1)
r4, _, M4 = arch(L, para(L, 8), w, crown=False, EA=1e5, EI=1e4); print("      2ヒンジ・縮みを考慮: H=%.2f 中央M=%.2f" % (r4.react[0][0], M4[40])); assert r4.react[0][0] < 250 and M4[40] > 0

# 片側だけの荷重
r, xs, Mh = arch(L, para(L, 8), w, 0)
eq("片側 VA", r.react[0][1], 150); eq("片側 VB", r.react[80][1], 50); eq("片側 H", r.react[0][0], 125); eq("片側 H 公式 wL²/16f", w * L * L / 16 / 8, 125)
eq("片側 最大", max(Mh), 250); eq("  位置", xs[Mh.index(max(Mh))], 10); eq("片側 最小", min(Mh), -250); eq("  位置", xs[Mh.index(min(Mh))], 30)
eq("手計算 左 150×10−100×5−125×6", 150 * 10 - 100 * 5 - 125 * 6, 250); eq("手計算 右 50×10−125×6", 50 * 10 - 125 * 6, -250); eq("250/2000", 250 / 2000, 1 / 8)

# 円弧
c = circ(L, 8); eq("円の半径", (20**2 + 8**2) / 16, 29); eq("円弧の頂部", c(20), 8); eq("円弧の端", c(0), 0)
r, xs, Mc = arch(L, c, w); eq("円弧 H", r.react[0][0], 250)
hand = min(200 * x - 5 * x * x - 250 * c(x) for x in [i / 100 for i in range(4001)]); eq("円弧 最大(外側引張) ソルバー/手", min(Mc), hand, 5e-3); eq("円弧 約80", -min(Mc), 80, 5e-3)
i = Mc.index(min(Mc)); print("      位置 x=", xs[i], " ずれ", max(c(x) - para(L, 8)(x) for x in xs)); eq("ずれ 約0.32m", max(c(x) - para(L, 8)(x) for x in xs), 0.32, 5e-3); eq("80/2000=4%", 80 / 2000, 0.04); eq("250×0.32=80", 250 * .32, 80)
assert max(Mc) < 1e-3 * 2000     # 円弧はどこでも外側引張

# ケーブル
for s, H in ((8, 250), (4, 500), (2, 1000)): eq(f"サグ{s}m H", w * L * L / 8 / s, H)
r, _, Mk = arch(L, lambda x: -para(L, 8)(x), w); eq("上下逆さのケーブル H（外向き）", r.react[0][0], -250); eq("  軸力は引張", r.info[0]["N"][0], 320, 5e-3); eq("  曲げ0", max(map(abs, Mk)), 0, 1e-2)
eq("サグ8mの最大張力", math.hypot(250, 200), 320, 1.1e-3)
d, a = catenary(L, 4); df = max(abs(d(x / 10) - para(L, 4)(x / 10)) for x in range(401)); eq("懸垂線と放物線の差(サグ4m) 約1cm", df * 100, 1.3, .1); print("      差 %.4f m" % df)
two = Beam(L, [(0, "pin"), (L, "roller")], [("P", 12, 1), ("P", 28, 1)]).solve(); eq("集中2点の間は水平", two.at("M", 12), two.at("M", 28))

# 練習問題
r, xs, M = arch(20, para(20, 5), 6); eq("練習 H", r.react[0][0], 60); eq("練習 V", r.react[0][1], 60); eq("公式 6×20²/(8×5)", 6 * 400 / 40, 60); eq("単純梁M", 6 * 400 / 8, 300); eq("頂部 60×10−60×5=300", 60 * 10 - 60 * 5, 300)
eq("練習 N 約84.9", math.hypot(60, 60), 84.9, 1e-3); eq("曲げ0", max(map(abs, M)), 0, 1e-2)
r, xs, M = arch(20, para(20, 2.5), 6); eq("f=2.5 H", r.react[0][0], 120); eq("f=2.5 N 約134", math.hypot(120, 60), 134, 2e-3)
eq("片側の荷重合計", w * 20, 200); eq("片側 VB つり合い", 200 * 10 / 40, 50); eq("片側 H 右半分", 50 * 20 / 8, 125)
eq("250²+200²", 250**2 + 200**2, 102500); eq("500²+200²", 500**2 + 200**2, 290000); eq("60²+60²", 2 * 60**2, 7200)
xm = max((i / 100 for i in range(2001)), key=lambda x: circ(40, 8)(x) - para(40, 8)(x)); assert 5 <= xm < 5.5; eq("円弧のずれ 5m位置", circ(40, 8)(5) - para(40, 8)(5), 0.32, 5e-3)
eq("サグ/スパン 1/10", 4 / 40, 0.1); eq("例題の支点の勾配 V/H", 60 / 60, 4 * 5 / 20)
# 支点の軸力＝合力になるのは、荷重と形が合うときだけ（左半分載荷では一致しない）
r, xs, M = arch(L, para(L, 8), w, 0); q = math.atan(4 * 8 / L); eq("片側 合力", math.hypot(125, 150), 195.3); eq("片側 支点の軸力", 125 * math.cos(q) + 150 * math.sin(q), 191.3); eq("片側 支点のせん断力", 150 * math.cos(q) - 125 * math.sin(q), 39.0, 2e-3); eq("  ソルバーの軸力", -r.info[0]["N"][0], 191.3, 1e-2)
for LL, ww in ((40, 10), (20, 6), (33, 7)): eq("文字式 wL²/8", ww * LL / 2 * LL / 2 - ww * LL / 2 * LL / 4, ww * LL**2 / 8)
try: arch(L, para(L, 8), w, sup=("pin", "roller")); stable = 1
except Exception as e: stable = 0; print("      頂部ピン＋ローラー:", e)
eq("頂部ピンを残してローラーにすると不安定", stable, 0)
print("== 照合", n, "件すべて一致")
