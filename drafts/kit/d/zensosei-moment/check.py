# -*- coding: utf-8 -*-
"""全塑性モーメント — 本文と図に出る数値の照合。公式（手計算）と、断面を細い帯に分けた数値積分の2通りで確かめる。
figs.py はここの関数を使って応力度分布や曲線を描く。"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np
from mech import Beam
SY = 235.0
_n = [0]


def eq(a, b, tol=1e-6, what=""):
    assert abs(a - b) <= tol * max(1.0, abs(b)), (what, a, b); _n[0] += 1


# ───────── 断面＝[(幅, 上端y, 下端y)]（y は上から下へ, mm） ─────────
def strips(parts, n=2000):
    y, dA = [], []
    for b, t, u in parts:
        e = np.linspace(t, u, n + 1); y.append((e[1:] + e[:-1]) / 2); dA.append(b * np.diff(e))
    return np.concatenate(y), np.concatenate(dA)


def area(p): return sum(b * (u - t) for b, t, u in p)
def centroid(p): return sum(b * (u - t) * (t + u) / 2 for b, t, u in p) / area(p)
def inertia(p, yc): return sum(b * (u - t) ** 3 / 12 + b * (u - t) * ((t + u) / 2 - yc) ** 2 for b, t, u in p)


def equal_area_axis(p):
    """面積を2等分する高さ（厳密）"""
    half, s = area(p) / 2, 0.0
    for b, t, u in sorted(p, key=lambda q: q[1]):
        a = b * (u - t)
        if s + a >= half - 1e-9: return t + (half - s) / b
        s += a


def zp_exact(p, y0=None):
    """塑性断面係数：上下それぞれの面積 × 中立軸から図心までの距離 の合計"""
    y0 = equal_area_axis(p) if y0 is None else y0; z = 0.0
    for b, t, u in p:
        for a, c in ((t, min(u, y0)), (max(t, y0), u)):
            if c > a: z += b * (c - a) * abs((a + c) / 2 - y0)
    return z


def ratio_stress(k, eta):
    """完全弾塑性の応力度/σy。k＝曲率/降伏曲率、eta＝中立軸からの距離/(縁までの距離)。引張＋"""
    return np.clip(k * eta, -1, 1)


def moment_curv(p, k, sy=1.0):
    """上下対称断面の曲げモーメント（帯で積分）。k＝曲率/降伏曲率"""
    y, dA = strips(p); yc = centroid(p); c = max(u for _, _, u in p) - yc
    return float(np.sum(dA * sy * ratio_stress(k, (y - yc) / c) * (y - yc)))


RECT = lambda b, h: [(b, 0, h)]
HSEC = [(150, 0, 9), (6.5, 9, 291), (150, 291, 300)]
TSEC = [(200, 0, 20), (20, 20, 220)]
m_rect = lambda k: k if k <= 1 else 1.5 - 0.5 / k ** 2      # M/My（長方形）
RHO = 0.3


def run():
    # 公式 Z=bh²/6, Zp=bh²/4（例題1・練習問題）
    for b, h, Z, Zp, My, Mp in ((100, 200, 666666.6667, 1000000, 156.6667, 235.0), (150, 300, 2250000, 3375000, 528.75, 793.125)):
        p = RECT(b, h); eq(b * h * h / 6, Z); eq(inertia(p, h / 2) / (h / 2), Z); eq(b * h * h / 4, Zp); eq(zp_exact(p), Zp)
        eq(Z * SY / 1e6, My); eq(Zp * SY / 1e6, Mp); eq(moment_curv(p, 1.0, SY) / 1e6, My, 1e-5); eq(moment_curv(p, 1e6, SY) / 1e6, Mp, 1e-5); eq(Zp / Z, 1.5)
        # 偶力で計算しても同じ（弾性：平均σy/2・腕2h/3、全塑性：σy・腕h/2）
        Ce, Cp = b * h / 2 * SY / 2 / 1e3, b * h / 2 * SY / 1e3; eq(Ce * (2 * h / 3) / 1e3, My); eq(Cp * (h / 2) / 1e3, Mp); eq(Cp / Ce, 2); eq((h / 2) / (2 * h / 3), 0.75); eq(2 * 0.75, 1.5)
        if b == 100: eq(Ce, 1175); eq(Cp, 2350); eq(round(2 * h / 3, 1), 133.3); assert round(My, 1) == 156.7; eq(666.7 * 235 / 1000, 156.7, 1e-3); eq(1000 * 235 / 1000, 235); eq(100 * 200 ** 2, 4e6)
        else: eq(Ce, 2643.75); eq(Cp, 5287.5); eq(2 * h / 3, 200); assert round(My) == 529 and round(Mp) == 793; eq(b * h ** 2, 13.5e6); assert round(Mp * (1 - 0.5 ** 2)) == 595; eq(2250 * 235 / 1000, 528.75); eq(3375 * 235 / 1000, 793.125); assert round(793 * 0.75) == 595
    # 4段階：公式と数値積分
    p = RECT(100, 200); My = moment_curv(p, 1.0)
    for k in (0.6, 1.0, 2.0, 5.0, 50): eq(moment_curv(p, k) / My, m_rect(k), 1e-4)
    eq(m_rect(0.6), 0.6); eq(m_rect(2), 1.375); assert round(m_rect(2) / 1.5, 2) == 0.92; eq(m_rect(5), 1.48); assert round(1.375, 1) == 1.4
    # ③（弾性が残る高さ h/2）を手計算で：中央の弾性部 b(h/2)²/6 ＋ 上下の帯 bh/4×3h/4
    Z_ = 100 * 200 ** 2 / 6; eq(100 * 100 ** 2 / 6 / Z_, 0.25); eq(100 * 50 * 150 / Z_, 1.125); eq(0.25 + 1.125, 1.375); eq(100 * 50, 100 * 200 / 4);
    # M図で M≧My の範囲（中央集中荷重の単純梁・長方形断面）＝スパンの 1/3
    eq(1 - (1 / 1.5), 1 / 3); eq((1 - 2 / 3) / 2, 1 / 6); eq(10 + 100, 110); eq(4000 * 110, 440000); eq(4000 * 235 / 1000, 940); eq(940 * 0.11, 103.4)
    eq(100 * 200 * 235 / 1000, 4700)
    # H-300×150×6.5×9（フィレット無視）
    zf, zw = 150 * 9 * 291, 6.5 * 282 ** 2 / 4; eq(zf, 392850); eq(zw, 129226.5); eq(zf + zw, 522076.5); eq(zp_exact(HSEC), 522076.5); eq(6.5 * 141 * 141, zw); eq(150 * 9, 1350); eq(6.5 * 141, 916.5); eq(300 - 9, 291); eq(300 - 18, 282)
    I = inertia(HSEC, 150); assert round(I / 1e4, -1) == 6930; Z = I / 150; assert round(Z / 1e3) == 462; assert round(522076.5 / Z, 2) == 1.13; assert round(522 / 462, 2) == 1.13; assert round(6930 / 15) == 462
    eq((150 * 300 ** 3 - 143.5 * 282 ** 3) / 12, I); eq(moment_curv(HSEC, 1e6), 522076.5, 1e-5); eq(moment_curv(HSEC, 1.0), Z, 1e-5)
    assert round(522076.5 * SY / 1e6) == 123 and round(522 * 235 / 1000) == 123 and round(481 * 235 / 1000) == 113
    import os; tb = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "kouzou-site", "articles", "h-danmenseinou.html"), encoding="utf-8").read(); assert "<td>H-300×150×6.5×9</td><td>36.7</td><td>46.8</td><td>7210</td><td>481</td>" in tb
    # 縁が降伏したときの応力度（絶対値）の断面平均 ÷σy ＝ Zp/(c×A)
    eq(1e6 / (100 * 20000), 0.5); assert round(522076.5 / (150 * 4533), 2) == 0.77
    assert round(392850 / 522076.5, 2) == 0.75; assert round(235 - 156.7, 1) == 78.3; eq(150 * 150 * 235, 5287500); eq(65 - 20, 45)
    # 断面二次モーメントの途中式・全面積・弱軸まわり（帯の積分でも確かめる）
    eq(150 * 300 ** 3 / 12, 337500000); eq(143.5 * 282 ** 3 / 12, 268174809); assert round(I, -3) == 69325000; eq(1350 * 2 + 6.5 * 282, 4533)
    zy, iy = 2 * 9 * 150 ** 2 / 4 + 282 * 6.5 ** 2 / 4, 2 * 9 * 150 ** 3 / 12 + 282 * 6.5 ** 3 / 12; ze = iy / 75; assert round(zy / 1e3, 1) == 104.2 and round(ze / 1e3, 1) == 67.6 and round(zy / ze, 2) == 1.54 and round(104.2 / 67.6, 2) == 1.54
    WEAK = [(18, 0, 71.75), (300, 71.75, 78.25), (18, 78.25, 150)]; eq(zp_exact(WEAK), zy); eq(moment_curv(WEAK, 1.0), ze, 1e-5); eq(moment_curv(WEAK, 1e6), zy, 1e-4)
    # 面積あたりの Zp の比較
    eq(area(RECT(100, 200)), 20000); eq(area(HSEC), 4533); eq(1e6 / 20000, 50); assert round(522076.5 / 4533) == 115; assert round(115 / 50, 1) == 2.3; assert round(20000 / 4533, 1) == 4.4
    assert abs(4533 / 20000 - 0.227) < 1e-3 and abs(522 / 1000 - 0.522) < 1e-9
    # T形
    eq(area(TSEC), 8000); eq(centroid(TSEC), 65); eq((4000 * 10 + 4000 * 120) / 8000, 65); eq(equal_area_axis(TSEC), 20); eq(zp_exact(TSEC), 440000); eq(4000 * 10 + 4000 * 100, 440000); eq(220 - 65, 155)
    def yn_t(k):   # 縁の降伏曲率の k 倍のとき、軸力0になる中立軸（T形）
        y, dA = strips(TSEC); lo, hi = 0.0, 220.0
        for _ in range(60):
            m = (lo + hi) / 2; lo, hi = (m, hi) if float(np.sum(dA * np.clip(k * (y - m) / 155, -1, 1))) > 0 else (lo, m)
        return m
    eq(yn_t(0.5), 65, 1e-4); eq(yn_t(1.0), 65, 1e-4); assert 65 > yn_t(1.5) > yn_t(3) > yn_t(10) > 20 - 1e-6; eq(yn_t(1e5), 20, 1e-2)
    eq(440 * 235 / 1000, 103.4)
    y, dA = strips(TSEC); f = lambda y0: float(np.sum(dA * np.sign(y - y0))); eq(f(20), 0, 1e-6); eq(abs(f(65)) / 1000, 1.8, 1e-3); eq(float(np.sum(dA * np.abs(y - 20))), 440000, 1e-6)   # 図心を軸にすると 圧縮4900・引張3100 で合わない
    eq(4000 + 20 * 45, 4900); eq(20 * 155, 3100); eq(4900 + 3100, 8000)
    # 軸力と曲げ（長方形）
    y, dA = strips(RECT(1, 1), 20000)
    for r, m in ((0, 1), (0.3, 0.91), (0.5, 0.75), (0.6, 0.64), (1.0, 0)):
        s = np.where(y < 0.5 + r / 2, -1.0, 1.0); eq(-float(np.sum(dA * s)), r, 1e-4); eq(float(np.sum(dA * s * (y - 0.5))) / 0.25, m, 1e-4); eq(1 - r * r, m, 1e-9); a = (1 - r) / 2; eq(a * (1 - a) / 0.25, m, 1e-9)
    eq((1 - 0.3) / 2, 0.35); eq(1 - 0.35, 0.65); eq(0.35 * 0.65, 0.2275); eq(0.2275 / 0.25, 0.91)
    # 図1の単純梁の M図（中央で最大 PL/4）
    b = Beam(6, [(0, "pin"), (6, "roller")], [("P", 3, 40, "P")]).solve(); eq(b.at("M", 3.0), 60)
    print(f"照合 {_n[0]} 件  すべて一致")


if __name__ == "__main__": run()
