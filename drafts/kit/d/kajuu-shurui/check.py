# -*- coding: utf-8 -*-
"""荷重の種類 — 本文・図に出る数値の照合"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from mech import Beam
import figs
n = 0


def ok(name, a, b, tol=1e-6):
    global n
    n += 1; good = abs(a - b) <= tol * max(1e-9, abs(b)) + 1e-12; print(f"{'OK ' if good else '★NG'} {name}: {a:.6g} / {b:.6g}"); assert good, name


def drop(h, d):
    """別の求め方: 重さのある物体が、ばねに落ちる運動を細かい時間で追い、最大のたわみを出す（長さ mm、時間 s）"""
    g = 9800.0; w2 = g / d; x, v, dt = 0.0, math.sqrt(2 * g * h), 1e-6      # k/m = g/d
    while True:
        a = g - w2 * x; v2 = v + a * dt / 2; x2 = x + v2 * dt; v = v2 + (g - w2 * x2) * dt / 2
        if v <= 0: return x2
        x = x2


# 衝撃荷重（図8・図9・例題）
for h, r, s in ((0, 1, 2.0), (10, 1, 4.3), (20, 1, 5.6)): m = figs.impact(h, 2); ok(f"倍率 h={h} 式と運動の計算", drop(h, 2) / 2, m, 1e-4); ok(f"倍率 h={h} の丸め", round(m, r), s)
x = 2 + math.sqrt(2**2 + 2 * 2 * 10); ok("2次方程式の解 x", x**2 - 2 * 2 * x - 2 * 2 * 10, 0, 1); ok("√44=6.63", round(math.sqrt(44), 2), 6.63); ok("たわみ 約8.6mm", round(x, 1), 8.6); ok("x/δ", x / 2, figs.impact(10, 2)); ok("√11=3.32", round(math.sqrt(11), 2), 3.32); ok("1+3.32", 1 + 3.32, 4.32); ok("1kN → 約4.3kN", round(1 * figs.impact(10, 2), 1), 4.3); ok("急に放す 4mm", 2 * figs.impact(0, 2), 4)
k, W, d = 5.0, 10.0, 2.0; X = d * figs.impact(10, d); ok("エネルギー W(h+x)=kx²/2（k=W/δ）", W * (10 + X), 0.5 * k * X * X)
# 時間の図（図3）: 急に載せたときの山は、減衰がなければ2倍。移動荷重の式は梁の計算と合う
ok("減衰なしの山", max(figs.sudden(i / 5000, 0) for i in range(5001)), 2, 1e-4); pk = max(figs.sudden(i / 5000) for i in range(5001)); assert 1.7 < pk < 2; n += 1
bm = lambda a: -Beam(1, [(0, "pin"), (1, "roller")], [("P", a, 1)]).solve().at("v", 0.5)
for a in (0.1, 0.25, 0.4, 0.7): ok(f"移動荷重 a={a}", bm(a) / bm(0.5), figs.moving(a), 1e-3)
# 荷重の形（図4）: たわみの形。時計回りのモーメントでは、左半分が上、右半分が下に動く
b = Beam(6, [(0, "pin"), (6, "roller")], [("M", 3, -10)]).solve(); assert b.at("v", 1.5) > 0 > b.at("v", 4.5); n += 1; b = Beam(6, [(0, "pin"), (6, "roller")], [("w", 0, 6, 10)]).solve(); assert min(b.v) < 0; n += 1
# 荷重と重量（図7）
ok("200 kg = 1.96 kN", 200 * 9.8 / 1000, 1.96); ok("約2 kN", round(1.96, 0), 2); b = Beam(4, [(0, "pin"), (4, "roller")], [("P", 2, 2)]).solve(); ok("梁1本の荷重", b.react[0][1], 1); ok("反対側", b.react[4][1], 1); ok("100 kg の荷物は約1 kN", round(100 * 9.8 / 1000, 0), 1)
# 組み合わせ（図5）: 令第82条の表（一般の場合）
T = {"常時": "G+P", "積雪時": "G+P+S", "暴風時": "G+P+W", "地震時": "G+P+K"}; assert T["常時"] == "G+P" and all(v.startswith("G+P") for v in T.values()) and len(T) == 4; n += 1
print(f"== 照合 {n}件 すべて一致")
