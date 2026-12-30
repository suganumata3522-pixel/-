# -*- coding: utf-8 -*-
"""梁間方向と桁行方向 — 本文・図に出る数値と向きの照合"""
import sys, os, re, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import figs as G
from mech import Frame
n = 0


def ok(name, a, b, tol=1e-6):
    global n
    n += 1; good = abs(a - b) <= tol * max(1e-9, abs(b)) + 1e-12; print(f"{'OK ' if good else '★NG'} {name}: {a:g} / {b:g}"); assert good, name


def true(name, c):
    global n
    n += 1; print(f"{'OK ' if c else '★NG'} {name}"); assert c, name


# 梁の長さと曲げモーメント（図3の節）：公式 wL²/8 と、解析の両方で比を見る
r1 = (8 / 6) ** 2; ok("(8/6)^2 約1.78", round(r1, 2), 1.78); ok("約1.8倍", round(r1, 1), 1.8)
mx = [10 * L_ ** 2 / 8 for L_ in (6, 8)]; ok("wL²/8 の比", mx[1] / mx[0], r1)


def ss(L_, w=10.0):                       # 単純梁を骨組解析で解いた中央のM
    f = Frame().node("A", 0, 0).node("C", L_ / 2, 0).node("B", L_, 0); f.member("a", "A", "C", EI=1.0).member("b", "C", "B", EI=1.0); f.support("A", "pin").support("B", "roller"); f.udl("a", w).udl("b", w); r = f.solve(); return max(abs(v) for v in r.info["a"]["M"])


ok("解析 6 m", ss(6), 10 * 36 / 8, 1e-3); ok("解析 8 m", ss(8), 10 * 64 / 8, 1e-3); ok("解析の比", ss(8) / ss(6), r1, 1e-3)
# 風を受ける面（図7・図10）
ok("梁間方向の風 36", G.WL * G.WH, 36); ok("桁行方向の風 18", G.WB * G.WH, 18); ok("2倍", G.WL * G.WH / (G.WB * G.WH), 2); E = G.EX; ok("例題 30", E["L"] * E["h"], 30); ok("例題 18", E["B"] * E["h"], 18)
# 面内と面外（図8の節）：下を固定した棒とみた断面二次モーメントと、たわみの比
Iin, Iout = 150 * 3000 ** 3 / 12, 3000 * 150 ** 3 / 12; ok("400倍", Iin / Iout, 400); ok("(3000/150)^2", (3000 / 150) ** 2, 400)


def tip(EI):
    f = Frame().node("A", 0, 0).node("B", 0, 3).member("m", "A", "B", EI=EI).support("A", "fix"); f.nodal("B", fx=1.0); return abs(f.solve().info["m"]["v"][-1])


ok("曲げだけのたわみの比（解析）", tip(1.0) / tip(400.0), 400, 1e-3)
# 効く壁：力に平行な壁だけを数える（図6・図10・図12）
Vs = sum(v - u for _, _, u, v in E["V"]); Hs = sum(v - u for _, _, u, v in E["Hz"]); ok("例題 梁間に効く壁 8 m", Vs, 8); ok("2×4", 2 * 4, Vs); ok("例題 桁行に効く壁 4 m", Hs, 4); ok("2×2", 2 * 2, Hs)
true("図6：壁は左右・上下に対称", sorted((8 - x, u, v) for x, u, v in G.VW) == sorted((x, u, v) for x, u, v in G.VW) and sorted((5 - y, u, v) for y, u, v in G.HW) == sorted((y, u, v) for y, u, v in G.HW))
# 投影（図1・2・5・7・8）：平行投影の3軸の長さが、cos・sin の関係を満たす
v = G.V3(None, 0, 0, 1.0); ax = [v(1, 0, 0), v(0, 1, 0), v(0, 0, 1)]; ok("投影軸の2乗和＝2（正投影の条件）", sum(a * a + b * b for a, b in ax), 2.0); true("x は右奥・y は左奥・z は上", ax[0][0] > 0 > ax[0][1] and ax[1][0] < 0 and ax[1][1] < 0 and abs(ax[2][0]) < 1e-9 and ax[2][1] < 0)
# 練習問題（図12）：小屋梁は X 方向 9 m、棟木は Y 方向 6 m
s = open(os.path.join(HERE, "figs.py"), encoding="utf-8").read(); true("練習の寸法 9×6", "W, D = 9, 6" in s); true("梁間9 ＞ 桁行6（長いほうが梁間）", 9 > 6)


def exprs(path):
    s = open(path, encoding="utf-8").read(); s = "\n".join(re.findall(r'"((?:[^"\\]|\\.)*)"', s))
    for a, b in (("＋", "+"), ("−", "-"), ("×", "*"), ("÷", "/"), ("＝", "="), (",", ""), (r"\times", "*"), ("**", ""), ("（", "("), ("）", ")")): s = s.replace(a, b)
    for m in re.finditer(r"(?<![A-Za-z\d.\-])((?:\d+(?:\.\d+)?\s*[-+*/]\s*)+\d+(?:\.\d+)?)\s*=\s*(\d+(?:\.\d+)?)", s): yield m.group(1), float(m.group(2))


for f in ("doc.py", "figs.py"):
    for e, w in exprs(os.path.join(HERE, f)): ok(f"{f} の式 {e.strip()}", eval(e), w, 1e-9)
print(f"== 照合 {n}件 すべて一致")
