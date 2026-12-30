# -*- coding: utf-8 -*-
"""勾配の計算 — 本文・図に出る数値の照合"""
import sys, os, math, re
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
n = 0


def ok(name, a, b, tol=1e-9):
    global n
    n += 1; good = abs(float(a) - float(b)) <= tol * max(1.0, abs(float(b))); print(f"{'OK ' if good else '★NG'} {name}: {float(a):.6g} / {float(b):.6g}"); assert good, name


def ang(s):
    """角度を、逆三角関数を使わず二分法（tan の値が勾配に一致する角度を探す）で求める"""
    a, b = 0.0, 89.9
    for _ in range(80): m = (a + b) / 2; a, b = (m, b) if math.tan(math.radians(m)) < s else (a, m)
    return a


# 換算表（分数, %, 角度, 桁, 1 m での高さ mm）
for fr, pc, dg, k, mm in ((Fr(1, 100), 1, 0.57, 2, 10), (Fr(1, 50), 2, 1.15, 2, 20), (Fr(1, 20), 5, 2.86, 2, 50), (Fr(1, 12), 8.3, 4.76, 2, 83), (Fr(1, 10), 10, 5.71, 2, 100), (Fr(1, 8), 12.5, 7.13, 2, 125), (Fr(1, 5), 20, 11.3, 1, 200), (Fr(3, 10), 30, 16.7, 1, 300), (Fr(2, 5), 40, 21.8, 1, 400), (Fr(1, 2), 50, 26.6, 1, 500), (Fr(3, 5), 60, 31.0, 1, 600), (Fr(1, 1), 100, 45, 1, 1000)):
    s = float(fr); ok(f"{fr} %", round(s * 100, 1), pc); ok(" 角度（二分法）", round(ang(s), k), dg); ok(" 角度（atan）", round(math.degrees(math.atan(s)), k), dg); ok(" 1m で mm", round(s * 1000), mm)
# 定義（図1）3:4:5
ok("斜め5", math.hypot(4, 3), 5); ok("0.75", Fr(3, 4), 0.75); ok("0.6", Fr(3, 5), 0.6); ok("途中 1.5/2", 1.5 / 2, 0.75)
# 4つの書き方（図2）
for h, r in ((1, 2), (50, 100), (5, 10)): ok(f"{h}/{r}", h / r, 0.5)
ok("5%→1/20", 1 / 0.05, 20)
# 角度（図3）
ok("tan30", round(math.sqrt(3) / 3, 3), 0.577); ok("30°→約58%", round(100 / math.sqrt(3)), 58); ok("16.699…", math.floor(ang(0.3) * 1000) / 1000, 16.699); ok("100%=45°", ang(1.0), 45); ok("60%は2倍にならない", round(ang(0.6), 1), 31.0); assert abs(2 * ang(0.3) - ang(0.6)) > 2; n += 1
ok("目安 5×0.57", 5 * 0.57, 2.85); ok("正しい値 2.86", round(ang(0.05), 2), 2.86); ok("10%の目安 5.7", 10 * 0.57, 5.7); assert abs(ang(0.10) - 5.7) < 0.02; n += 1
# 例題1（図6）
h = 3640 * Fr(4, 10); ok("0.4", Fr(4, 10), 0.4); ok("高さ", h, 1456); ok("2乗の和", 3640**2 + 1456**2, 15369536); ok("斜め", round(math.sqrt(15369536), -1), 3920); ok("cos で検算", round(3640 / math.cos(math.radians(ang(0.4))), -1), 3920); ok("比 1.077", round(3920 / 3640, 3), 1.077)
# 勾配伸び率（図7・表）
for k, v, m2 in ((3, 1.044, 104.4), (4, 1.077, 107.7), (5, 1.118, 111.8), (6, 1.166, 116.6), (10, 1.414, 141.4)): ok(f"{k}寸 伸び率", round(math.sqrt(1 + (k / 10) ** 2), 3), v); ok(" 1/cos", round(1 / math.cos(math.radians(ang(k / 10))), 3), v); ok(" 100m2", round(100 * math.hypot(1, k / 10), 1), m2)
ok("√1.16", 1 + 0.4**2, 1.16)
# 屋根の面積（図8）
ok("80", 10 * 8, 80); ok("86.16", 80 * 1.077, 86.16); ok("約86.2（丸め前）", round(80 * math.sqrt(1.16), 1), 86.2); ok("4.308", 4 * 1.077, 4.308); ok("43.08", 4.308 * 10, 43.08); ok("2面", 43.08 * 2, 86.16)
P = [(0, 0, 0), (4, 0, 1.6), (4, 10, 1.6)]; u, v = [[P[1][i] - P[0][i] for i in range(3)], [P[2][i] - P[1][i] for i in range(3)]]; c = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); ok("外積で求めた面積", round(2 * math.sqrt(sum(t * t for t in c)), 1), 86.2)
# 水勾配（図9）
ok("50mm", 5000 * Fr(1, 100), 50); ok("1/50 なら 100mm", 5000 * Fr(1, 50), 100); [ok(f"{i}m", 1000 * i * Fr(1, 100), 10 * i) for i in range(1, 6)]; ok("1/100 の斜めは 0.25mm しか長くない", round(5000 * math.sqrt(1.0001) - 5000, 2), 0.25, 1e-6)
# スロープ（図10）
ok("1/12 で 3600", 300 / Fr(1, 12), 3600); ok("1/8 で 2400", 300 / Fr(1, 8), 2400); ok("1.5倍", Fr(3600, 2400), 1.5); ok("約7.1°", round(ang(1 / 8), 1), 7.1); ok("約4.8°", round(ang(1 / 12), 1), 4.8); assert Fr(1, 12) < Fr(1, 8); n += 1
# 構造とのつながり：公開済み記事の式 μb=√cos(1.5β) で「3寸・4寸では減る量がわずか（1割未満）」「急なほど小さい」を確かめる
mu = [math.sqrt(math.cos(math.radians(1.5 * ang(k / 10)))) for k in (2, 3, 4, 10)]; print("  μb 2寸・3寸・4寸・10寸:", [round(x, 3) for x in mu]); assert mu == sorted(mu, reverse=True) and mu[2] > 0.9 and mu[3] < 0.7; n += 3
ok("屋根の重さ 538.5", 500 * 1.077, 538.5); ok("約539", round(500 * math.sqrt(1.16)), 539)
# 間違い（図12）
ok("1/10 なら 500mm", 5000 * Fr(1, 10), 500)
# 練習問題（図13）
ok("0.5/6=1/12", Fr(1, 2) / 6, Fr(1, 12)); ok("6÷0.5", 6 / 0.5, 12); ok("約8.3%", round(100 * 0.5 / 6, 1), 8.3); ok("1365", 4550 * Fr(3, 10), 1365); ok("斜め 4750", round(math.hypot(4550, 1365), -1), 4750); ok("伸び率で検算", round(4550 * 1.044, -1), 4750); ok("4550²+1365²", 4550**2 + 1365**2, 22565725)
# 図に描いた三角形の比が、表している勾配と一致するか
import figs
for nm, s, r, hh in figs.DRAWN: ok(f"図 {nm} の傾き", hh / r, s, 1e-9)
# 書き出した SVG の線からも角度を読み直す（図の名前, 線の色, 期待する勾配）
for nm, col, s in (("kbi01_toha", "#16365a", 0.75), ("kbi06_reidai", "#16365a", 0.4), ("kbi07_nobiritsu", "#16365a", 0.4), ("kbi03_kakudo", "#007b72", 0.3), ("kbi03_kakudo", "#bf3a22", math.tan(math.radians(30))), ("kbi10_slope", "#007b72", 1 / 12), ("kbi13_mondai", "#16365a", 1 / 12)):
    t = open(os.path.join(HERE, "fig", nm + ".svg"), encoding="utf-8").read(); L = [tuple(map(float, m.groups()[:4])) for m in re.finditer(r'<line x1="([\d.]+)" y1="([\d.]+)" x2="([\d.]+)" y2="([\d.]+)" stroke="' + col + '"', t)]
    q = [abs(y1 - y0) / abs(x1 - x0) for x0, y0, x1, y1 in L if abs(x1 - x0) > 60 and abs(y1 - y0) > 5]; assert any(abs(v - s) < 0.004 for v in q), (nm, s, q); n += 1
print(f"== 照合 {n}件 すべて一致")
