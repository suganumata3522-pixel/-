# -*- coding: utf-8 -*-
"""構造計算の記号 — 本文・図に出る数値と式の照合"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from mech import Beam, Frame, val
n = 0


def ok(name, a, b, tol=1e-6):
    global n
    n += 1; good = abs(a - b) <= tol * max(1e-9, abs(b)) + 1e-12; print(f"{'OK ' if good else '★NG'} {name}: {a:.6g} / {b:.6g}"); assert good, name


# 断面の表（幅100×高さ200の長方形）。公式と、細かい帯に分けた足し算の2通り
b, h = 100.0, 200.0; m = 20000; dy = h / m; ys = [-h / 2 + dy * (i + 0.5) for i in range(m)]
A = sum(b * dy for _ in ys); I = sum(b * dy * y * y for y in ys); S = sum(b * dy * y for y in ys if y > 0); Zp = sum(b * dy * abs(y) for y in ys); Z = I / (h / 2); i = math.sqrt(I / A)
ok("A", A, 20000); ok("S（半分の断面）", S, 500000); ok("I=bh³/12", I, b * h**3 / 12, 1e-6); ok("I 約6,667万", round(I / 1e4), 6667); ok("Z=bh²/6", Z, b * h**2 / 6, 1e-6); ok("Z 約667,000", round(Z, -3), 667000); ok("i=h/√12", i, h / math.sqrt(12), 1e-6); ok("i 約57.7", round(i, 1), 57.7); ok("Zp=bh²/4", Zp, 1000000); ok("Zp/Z=1.5（MpとMyの比）", Zp / Z, 1.5, 1e-6)
# 例題: σ=M/Z
M = 4e6; ok("4 kN・m = 4,000,000 N・mm", 4 * 1000 * 1000, M); ok("σ=6.0", M / Z, 6.0, 1e-6); ok("丸めたZでも6.0", round(M / 667000, 1), 6.0); ok("換算を忘れると100万分の1", (4 / Z) * 1e6, 6.0, 1e-6)
ok("曲げ応力度を足し合わせるとM", sum(6.0 * y / 100 * b * dy * y for y in ys), M, 1e-6)
# 式の読み方: δ=5wL⁴/384EI、λ=Lk/i
bm = Beam(6, [(0, "pin"), (6, "roller")], [("w", 0, 6, 10)]).solve(); ok("δの式", -min(bm.v), 5 * 10 * 6**4 / 384, 1e-6); ok("1 kN/m = 1 N/mm", 1000 / 1000, 1.0)
ok("単位 N/mm・mm⁴÷(N/mm²・mm⁴)=mm の指数", -1 + 4 - (-2 + 4), 1); ok("単位 N・mm÷mm³ の mm の指数", 1 - 3, -2)
# 図2: 斜めの荷重のとき、左の水平反力は左向き、鉛直反力はどちらも上向き
f = Frame().node("A", 0, 0).node("P", 7, 0).node("B", 10, 0).member("a", "A", "P").member("b", "P", "B").support("A", "pin").support("B", "roller").udl("a", 10, 0, 4.2); f.nodal("P", fx=20 * math.cos(math.radians(62)), fy=-20 * math.sin(math.radians(62))); r = f.solve()
assert r.react["A"][0] < 0 and r.react["A"][1] > 0 and r.react["B"][1] > 0 and val(r, "a", "M", 4) > 0; n += 4
# 図8・図11・練習問題
ok("ΣP", 20 + 30 + 25, 75); ok("60 kN", 60 * 1000, 60000); ok("20 N/mm²", 60000 / 3000, 20); ok("0.02", 60 / 3000, 0.02); ok("3000 mm² に 100 N/mm² → 300 kN", 100 * 3000 / 1000, 300)
# 1 cm² あたりに直した感覚（本文）: 100 N/mm² は 1 cm² で 10 kN
ok("100 N/mm² × 100 mm² = 10 kN", 100 * 100 / 1000, 10); ok("10 kN ≒ 1 t の重さ", round(10000 / 9.8 / 1000, 0), 1)
print(f"== 照合 {n}件 すべて一致")
