# -*- coding: utf-8 -*-
"""剛接合とピン接合 — 本文・図に出る数値の照合"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..")); sys.path.insert(0, HERE)
from mech import Beam
import figs
n = 0


def ok(name, a, b, tol=1e-9):
    global n
    n += 1; good = abs(a - b) <= tol * max(1e-9, abs(b)) + 1e-12; print(f"{'OK ' if good else '★NG'} {name}: {a:.6g} / {b:.6g}"); assert good, name


# 図4：フランジの力と、ウェブのボルトの力
ok("フランジの中心間 387", 400 - 13, 387); ok("約258 kN", round(100 / 0.387), 258)
ok("フランジ 約99 N/mm2", round(100e6 / 387 / (200 * 13)), 99); ok("長期 156", int(235 / 1.5), 156)
ys = [-120, -40, 40, 120]; S = sum(y * y for y in ys); ok("Σy2 = 32,000", S, 32000); ok("外側 375 kN", 100e6 * 120 / S / 1000, 375); ok("内側 125 kN", 100e6 * 40 / S / 1000, 125)
ok("ボルトの力のつり合い（曲げ）", sum(100e6 * y / S * y for y in ys), 100e6); ok("ボルトの力のつり合い（水平）", sum(100e6 * y / S for y in ys) + 1, 1)
q = 0.3 * 500 * math.pi * 20**2 / 4 * 1.5 / 1000; ok("M20 1面・短期 70.7", round(q, 1), 70.7); ok("5倍を超える（375 / 70.7 ＝ 約5.3）", round(375 / 70.7, 1), 5.3)
# 図5：梁
EI = 205000 * 23700e4 * 1e-9
for L, w, a, b, c, d1, d2 in ((6, 20, 90, 60, 30, 6.9, 1.4), (8, 15, 120, 80, 40, None, None)):
    s = Beam(L, [(0, "pin"), (L, "roller")], [("w", 0, L, w)], EI=EI).solve(); x = Beam(L, [(0, "fix"), (L, "fix")], [("w", 0, L, w)], EI=EI).solve()
    ok(f"単純 wL2/8 L={L}", s.peak()[0][0], a, 1e-6); ok("固定 端 wL2/12", -x.at("M", 0), b, 1e-6); ok("固定 中央 wL2/24", x.at("M", L / 2), c, 1e-6); ok("式 8", w * L * L / 8, a); ok("式 12", w * L * L / 12, b); ok("式 24", w * L * L / 24, c)
    ok("中央は3分の1", x.at("M", L / 2) / s.peak()[0][0], 1 / 3, 1e-6); ok("たわみは5分の1", min(x.v) / min(s.v), 0.2, 1e-4)
    if d1: ok("約6.9 mm", round(-min(s.v) * 1000, 1), d1); ok("約1.4 mm", round(-min(x.v) * 1000, 1), d2)
# ずれによる曲げ
ok("60 kN × 0.06 m", 60 * 0.06, 3.6)
# 図1：剛接合の角は、柱と梁の傾きが同じ（直角のまま）、ピン接合の柱は曲がらない
for pin in (False, True):
    fr, r = figs.ell(pin); tb, tc = r.info["b1"]["th"][0], r.info["col"]["th"][-1]
    if pin: ok("ピン：柱は傾かない", tc + 1, 1, 1e-6); assert abs(tb) > 1; n += 1
    else: ok("剛：傾きが同じ", tb, tc, 1e-6)
# 図6：ブレース付きの骨組は、ほとんど動かない
import mech
fr, r = figs.portal("rigid"); fr2, r2 = figs.portal("brace"); ok("剛接合の骨組は柱頭に曲げが出る", abs(mech.val(r, "AC", "M", 3, "l")), 1.5, 1e-3); ok("ピンの骨組は柱頭の曲げが0", abs(mech.val(r2, "AC", "M", 3, "l")) + 1, 1, 1e-3)
print(f"== 照合 {n}件 すべて一致")
