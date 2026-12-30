# -*- coding: utf-8 -*-
"""構造形式 — 本文・図に出る数値の照合（公式と骨組解析の2通り）"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np, figs
from mech import Frame, Beam, val
n = 0


def ok(name, a, b, tol=1e-6):
    global n
    n += 1; good = abs(a - b) <= tol * max(1.0, abs(b)); print(f"{'OK ' if good else '★NG'} {name}: {a:.6g} / {b:.6g}"); assert good, name


def yes(name, c):
    global n
    n += 1; print(("OK  " if c else "★NG ") + name); assert c, name


# 1. 図3：角もピンのままだと不安定、3つの方法なら安定
f = Frame().node("A", 0, 0).node("B", 0, 3.5).node("C", 6, 3.5).node("D", 6, 0); [f.member(a + b, a, b, 1, 1e4, True, True) for a, b in (("A", "B"), ("B", "C"), ("D", "C"))]; f.support("A", "pin").support("D", "pin"); f.nodal("B", fx=1)
try: r = f.solve(); bad = r.cond > 1e12 or max(abs(r.U)) > 1e6
except Exception: bad = True
yes("ピンでつなぐだけの骨組は不安定", bad)
for k in ("rahmen", "tie", "brace"): r, d = figs.drift(k); yes(f"{k} は安定（変形 {d * 1000:.2f} mm）", 0 < d < 0.05)
r, _ = figs.drift("tie"); yes("右へ押すと、左下から右上への斜材は引張", val(r, "AC", "N", 0.01) > 0); ok("斜材1本の軸力 ＝ P÷cosθ", val(r, "AC", "N", 0.01), 100 / (6 / math.hypot(6, 3.5)), 2e-2)
# 図3の壁：上→・下←・左↓・右↑ で回転がつり合う（単位長さあたり同じ大きさ）
w, h, q = 6, 3.5, 1.0; M = lambda x, y, fx, fy: x * fy - y * fx; tot = M(w / 2, h, q * w, 0) + M(w / 2, 0, -q * w, 0) + M(0, h / 2, 0, -q * h) + M(w, h / 2, 0, q * h); ok("壁のせん断の向き：回転の合計 0", tot, 0)
# 2. 図4・例題：50 mm 角、1 m の棒
b, L, sg = 50, 1000, 200; A = b * b; Z = b * b ** 2 / 6; ok("断面積", A, 2500); ok("断面係数 約20833", round(Z), 20833); ok("N 500 kN", sg * A / 1000, 500); Mm = sg * Z; ok("M 4.17 kN・m", round(Mm / 1e6, 2), 4.17); P = Mm / L; ok("P 約4.17 kN", round(P / 1000, 2), 4.17); ok("P 約4.2", round(P / 1000, 1), 4.2); ok("比 120", sg * A / P, 120); ok("比 ＝ 6L÷h", 6 * L / b, 120)
bm = Beam(1.0, [(0, "fix")], [("P", 1.0, P / 1000, "")]).solve(); ok("片持ちの根元の曲げ（解析）", -bm.at("M", 0), Mm / 1e6, 1e-5); y = (np.arange(100000) + 0.5) / 100000 * b - b / 2; ok("縁の応力度 200（積分）", Mm / (np.sum(y * y) * b * b / 100000) * (b / 2), 200, 1e-4); ok("長方形断面の平均は縁の半分", np.mean(np.abs(y)) / (b / 2), 0.5, 1e-6)
# 3. 図5・図6：ラーメンとブレース（同じ柱・梁・横の力）
rr, dr = figs.drift("rahmen"); rb, db = figs.drift("brace"); ok("変形の比 約9", round(dr / db), 9); print(f"   ラーメン {dr * 1000:.2f} mm ／ ブレース {db * 1000:.2f} mm"); EI, h, l = 1.2e5, 3.5, 6.0; ok("ラーメンの変形（公式 Hh³/12EI × (2＋l/h)… 足元ピン、軸変形を除く）", dr, 100 * h ** 3 / (12 * EI) * (2 + l / h), 2e-2)
c = 6 / math.hypot(6, 3.5); yes("ブレースは一方が引張、もう一方が圧縮", val(rb, "AC", "N", 0.01) > 0 > val(rb, "BD", "N", 0.01)); ok("ブレース2本の水平成分の合計 ＝ 100", (val(rb, "AC", "N", 0.01) - val(rb, "BD", "N", 0.01)) * c, 100, 2e-2)
yes("左の柱は内側（右）、右の柱は外側（右）が引張", val(rr, "AB", "M", 3.4) > 0 and val(rr, "DC", "M", 3.4) > 0); yes("梁は左端の下側、右端の上側が引張", val(rr, "BC", "M", 0.01) > 0 > val(rr, "BC", "M", 5.99))
# 4. 図8：硬さの比で力が分かれる
k1, k2 = 1, 4; d = 100 / (k1 + k2); ok("ラーメン 20", k1 * d, 20); ok("壁 80", k2 * d, 80); ok("図の値", figs.KW / figs.KR, 4); ok("合計", figs.KW + figs.KR, 100)
# 5. 図9：トラスの色、アーチとケーブルの水平反力の向き
fr = Frame(); [fr.node(k, *v) for k, v in figs.TN.items()]; [fr.member(str(i), a, b, hinge_i=True, hinge_j=True) for i, (a, b) in enumerate(figs.TM)]; fr.support("B0", "pin").support("B6", "roller"); [fr.nodal(f"T{i}", fy=-10) for i in range(1, 6)]; r = fr.solve(nseg=2); yes("トラス：節点法＝骨組解析", max(abs(val(r, str(i), "N", 0.01) - v) for i, v in enumerate(figs.TV)) < 1e-4); yes("上弦は圧縮、下弦は引張か0", all(v < 0 for v in figs.TV[6:12]) and all(v >= 0 for v in figs.TV[:6]))
def curve(sgn):
    """放物線を40本の直線でつなぎ、水平1 m あたり同じ荷重をかける（両端ピン）"""
    L, h, N = 40.0, 8.0, 40; g = Frame(); [g.node(f"n{i}", L * i / N, sgn * figs.para_y(i / N, h)) for i in range(N + 1)]; [g.member(f"m{i}", f"n{i}", f"n{i+1}", EI=2e5, EA=1e9) for i in range(N)]; g.support("n0", "pin").support(f"n{N}", "pin"); [g.nodal(f"n{i}", fy=-10 * L / N) for i in range(1, N)]; return g.solve(nseg=2), L, h, N
for nm, sg_ in (("アーチ", 1), ("ケーブルの形", -1)):
    r, L, h, N = curve(sg_); H = 10 * L ** 2 / (8 * h); ax = [val(r, f"m{i}", "N", 0.01) for i in range(N)]; ok(f"{nm}：水平反力 wL²/8f", abs(r.react["n0"][0]), H, 1e-2); yes(f"{nm}：全長が{'圧縮' if sg_ > 0 else '引張'}", all(sg_ * v < 0 for v in ax)); yes(f"{nm}：左の支点の反力は{'内（右）' if sg_ > 0 else '外（左）'}向き", sg_ * r.react["n0"][0] > 0); yes(f"{nm}：曲げはほぼ0", max(abs(val(r, f"m{i}", "M", 0.01)) for i in range(N)) < 0.02 * 10 * L ** 2 / 8)
# 6. 図10：折った紙。厚さ 0.1 mm、山の高さ 10 mm
t, Hh, s = 0.1, 10.0, 200.0; I0 = s * t ** 3 / 12; z = (np.arange(200000) + 0.5) / 200000 * Hh - Hh / 2; I1 = np.mean(z * z) * s * t; ok("折った紙 ÷ 平らな紙（断面二次モーメント）", I1 / I0, 10000, 1e-4); ok("(高さ÷厚さ)の2乗", (Hh / t) ** 2, 10000); ok("比 100", Hh / t, 100)
print(f"== 照合 {n}件 すべて一致")
