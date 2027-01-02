# -*- coding: utf-8 -*-
"""胴縁 — 本文・図に出る数値の照合"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..")); sys.path.insert(0, HERE)
from mech import Beam
n = 0


def ok(name, a, b, tol=1e-9):
    global n
    n += 1; good = abs(a - b) <= tol * max(1e-9, abs(b)) + 1e-12; print(f"{'OK ' if good else '★NG'} {name}: {a:.6g} / {b:.6g}"); assert good, name


# C-100×50×20×2.3 の断面性能を、2通りで求める（①角の丸みを入れて細かく分けて足す ②角を直角とみて長方形で足す）
def lipc(H, B, C, t, ro=None, m=600):
    ro = 2 * t if ro is None else ro; rm = ro - t / 2; seg = []; h = H / 2; P = math.pi

    def line(x0, y0, x1, y1):
        L = math.hypot(x1 - x0, y1 - y0)
        for i in range(m): s = (i + .5) / m; seg.append((x0 + (x1 - x0) * s, y0 + (y1 - y0) * s, L / m * t))

    def arc(cx, cy, a0, a1):
        L = abs(a1 - a0) * rm
        for i in range(m): a = a0 + (a1 - a0) * (i + .5) / m; seg.append((cx + rm * math.cos(a), cy + rm * math.sin(a), L / m * t))
    line(t / 2, -h + ro, t / 2, h - ro)
    for s in (1, -1): arc(ro, s * (h - ro), P, P - s * P / 2); line(ro, s * (h - t / 2), B - ro, s * (h - t / 2)); arc(B - ro, s * (h - ro), s * P / 2, 0); line(B - t / 2, s * (h - ro), B - t / 2, s * (h - C))
    return sum(d for *_, d in seg), sum(y * y * d for _, y, d in seg)


A, I = lipc(100, 50, 20, 2.3); print(f"   A={A/100:.3f}cm2  I={I/1e4:.2f}cm4  Z={I/50/1e3:.2f}cm3  {A*7.85e-3:.3f}kg/m")
t = 2.3; I2 = t * 100**3 / 12 + 2 * ((50 - 2 * t) * t**3 / 12 + (50 - 2 * t) * t * (50 - t / 2)**2) + 2 * (t * 20**3 / 12 + t * 20 * (50 - 10)**2)
ok("直角とみた I は、丸みを入れた I より少し大きい（5%以内）", 1, 1 if I < I2 < I * 1.05 else 0); ok("I ≒ 81 cm4", round(I / 1e4), 81); ok("Z ≒ 16.1 cm3", round(I / 50 / 1e3, 1), 16.1); ok("約 4.1 kg/m", round(A * 7.85e-3, 1), 4.1)
Z, Ix, E = 16.1e3, 81e4, 205000


def case(p, b, L):
    w = p * b; bm = Beam(L, [(0, "pin"), (L, "roller")], [("w", 0, L, w)], EI=E * Ix * 1e-9).solve(); M, d = w * L * L / 8, 5 * w * (L * 1000)**4 / (384 * E * Ix)
    ok(f"  M を梁の計算で確認 p={p} b={b} L={L}", bm.peak()[0][0], M, 1e-6); ok("  たわみを梁の計算で確認", -min(bm.v) * 1000, d, 1e-4); return w, M, M * 1e6 / Z, d


w, M, s, d = case(1.0, 0.6, 4.0); ok("w 0.6", w, 0.6); ok("M 1.2", M, 1.2); ok("σ 約75", round(s), 75); ok("δ 約12", round(d), 12); ok("制限 13.3", round(4000 / 300, 1), 13.3); assert s < 235 and d < 4000 / 300; n += 1; ok("75 は 235 の約32%", round(75 / 235 * 100), 32)
ok("I を 80.6〜80.7 としても 12 mm", round(5 * .6 * 4000**4 / (384 * E * I)), 12)
w2, M2, s2, d2 = case(1.0, 0.9, 4.0); ok("w 0.9", w2, 0.9); ok("M 1.8", M2, 1.8); ok("σ 約112", round(s2), 112); ok("δ 約18", round(d2), 18); assert d2 > 4000 / 300; n += 1; ok("1.5倍", M2 / M, 1.5); ok("1.5倍", d2 / d, 1.5)
w3, M3, s3, d3 = case(1.0, 0.6, 2.0); ok("M 0.3", M3, 0.3); ok("σ 約19", round(s3), 19); ok("δ 約0.75", round(d3, 2), 0.75); ok("制限 6.7", round(2000 / 300, 1), 6.7); ok("M は 1/4", M3 / M, 0.25); ok("δ は 1/16", d3 / d, 1 / 16)
# 練習問題
w4, M4, s4, d4 = case(1.5, 0.6, 3.0); ok("w 0.9", w4, 0.9); ok("M 1.0125", M4, 1.0125); ok("σ 約63", round(s4), 63); assert s4 < 235; n += 1
# 単位の換算
ok("0.6 kN/m = 0.6 N/mm", 0.6 * 1000 / 1000, 0.6); ok("81 cm4 = 810,000 mm4", 81 * 1e4, 810000); ok("M12 の孔 13 mm", 12 + 1.0, 13)
print(f"== 照合 {n}件 すべて一致")
