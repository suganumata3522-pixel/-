# -*- coding: utf-8 -*-
"""鉛直と垂直の違い — 本文・図に出る数値と向きの照合"""
import sys, os, math, re
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
n = 0


def ok(name, a, b, tol=1e-9):
    global n
    n += 1; good = abs(float(a) - float(b)) <= tol * max(1.0, abs(float(b))); print(f"{'OK ' if good else '★NG'} {name}: {float(a):.6g} / {float(b):.6g}"); assert good, name


def between(u, v): return math.degrees(math.acos(np.dot(u, v) / np.linalg.norm(u) / np.linalg.norm(v)))


up = np.array([0.0, 1.0]); D = lambda a: np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]); N = lambda a: np.array([-math.sin(math.radians(a)), math.cos(math.radians(a))])   # 面の向き・面に垂直な向き
# 図1・図3：垂直は相手と90°。傾き t の面に垂直な線と鉛直の間の角は t
for t in (0, 14, 30, 45): ok(f"面 {t}° と垂直な線", between(D(t), N(t)), 90, 1e-6); ok(f"鉛直とのずれ {t}°", between(N(t), up) if t else 0, t, 1e-6)
ok("水平と鉛直", between(D(0), up), 90)
# 図5・練習問題(2)：内積で分けた値と、三角比で求めた値
for P, a, b in ((10, 8.66, 5.0), (20, 17.3, 10.0)):
    f = np.array([0, -P]); k = 2 if P == 10 else 1; ok(f"{P}kN 屋根に垂直（内積）", round(abs(np.dot(f, N(30))), k), a); ok(" 三角比", round(P * math.cos(math.radians(30)), k), a); ok(" 屋根に沿う（内積）", abs(np.dot(f, D(30))), b); ok(" 三角比", P * math.sin(math.radians(30)), b); ok(" 足し合わせると元の力", np.linalg.norm(np.dot(f, N(30)) * N(30) + np.dot(f, D(30)) * D(30) - f), 0)
ok("√(8.66²+5²)", round(math.sqrt(8.66**2 + 5**2), 2), 10.0); ok("cos30=0.866", round(math.sqrt(3) / 2, 3), 0.866); ok("sin30=0.5", math.sin(math.radians(30)), 0.5); ok("10×0.866", 10 * 0.866, 8.66); ok("17.32", round(20 * 0.866, 2), 17.32); ok("√(17.3²+10²)=約20", round(math.hypot(17.3, 10)), 20)
# 図6：水平に投影した長さ
L = 6 * math.cos(math.radians(30)); ok("5.196", round(L, 3), 5.196); ok("約5.2", round(L, 1), 5.2); ok("高さ3mから三平方", math.sqrt(6**2 - 3**2), L); ok("6×0.866", 6 * 0.866, 5.196); ok("奥行10mの水平投影", round(L * 10), 52); ok("斜めの面積", 6 * 10, 60); ok("約1.15倍", round(6 / L, 2), 1.15); ok("60÷52も約1.15", round(60 / 52, 2), 1.15)
# 図10：梁
import figs
r = figs.BM.react; ok("R 左 10kN", r[0.0][1], 10, 1e-6); ok("R 右 10kN", r[6.0][1], 10, 1e-6); ok("つり合い 10+10-20", r[0.0][1] + r[6.0][1] - 20, 0, 1e-6)
# 図11：柱の傾き
ok("3mm", 53 - 50, 3); ok("1/1000", 3 / 3000, 1 / 1000); ok("角度は約0.057°", round(math.degrees(math.atan(0.001)), 3), 0.057)
# 図に描いた線の向き
for nm, w, dx, dy, a in figs.DRAWN:
    if w == "糸": assert dx == 0; n += 1; continue
    q = math.degrees(math.atan2(dy, dx)) % 360; ok(f"図 {nm} {w}", min(abs(q - a), 360 - abs(q - a)), 0, 1e-6)
# 図5の3本の矢印の長さの比（書き出した SVG から読む）
t = open(os.path.join(HERE, "fig", "ens05_bunkai.svg"), encoding="utf-8").read(); T = {}
for c, w in (("#d35f14", "10"), ("#7152a0", "8.66"), ("#007b72", "5")):
    m = re.search(r'<line x1="([\d.]+)" y1="([\d.]+)" x2="([\d.]+)" y2="([\d.]+)" stroke="' + c + '" stroke-width="5.4"', t); x0, y0, x1, y1 = map(float, m.groups()); T[w] = math.hypot(x1 - x0, y1 - y0) + 12      # 12 = 矢じりの分（15×0.8）
ok("矢印の長さ 8.66/10", T["8.66"] / T["10"], 0.866, 0.002); ok("矢印の長さ 5/10", T["5"] / T["10"], 0.5, 0.002)
# 図2：容器を傾けても水の量（面積）は同じ（面積公式で確認）
W, H = 176, 128; m = 0.6 * H; k = math.tan(math.radians(15)); ok("水の面積", W * ((m + k * W / 2) + (m - k * W / 2)) / 2, W * m); assert 0 < m - k * W / 2 and m + k * W / 2 < H; n += 1
print(f"== 照合 {n}件 すべて一致")
