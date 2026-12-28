# -*- coding: utf-8 -*-
"""アーチとケーブルの計算（check.py と figs.py で共用）。座標は m、kN。"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from mech import Beam, Frame, val, extreme


def para(L, f): return lambda x: 4 * f * x * (L - x) / L ** 2          # 放物線
def circ(L, f):                                                           # 円弧
    R = (L * L / 4 + f * f) / (2 * f); return lambda x: math.sqrt(R * R - (x - L / 2) ** 2) - (R - f)


def arch(L, y, wl, wr=None, n=80, crown=True, sup=("pin", "pin"), fxB=0.0, EA=1e9, EI=1e4):
    """折れ線で近似したアーチを解く。w は水平距離1mあたり（左半分 wl・右半分 wr）。戻り値 (結果, 節点x, 節点のM)"""
    wr = wl if wr is None else wr; fr = Frame(); xs = [L * i / n for i in range(n + 1)]
    for i, x in enumerate(xs): fr.node(i, x, y(x))
    for i in range(n):
        fr.member(i, i, i + 1, EI=EI, EA=EA, hinge_j=(crown and i == n // 2 - 1))
        l = math.hypot(xs[i + 1] - xs[i], y(xs[i + 1]) - y(xs[i])); w = wl if i < n // 2 else wr
        if w: fr.udl(i, w * (xs[i + 1] - xs[i]) / l)                      # 部材長さあたりに直す
    fr.support(0, sup[0]).support(n, sup[1])
    if fxB: fr.nodal(n, fx=fxB)
    r = fr.solve(nseg=2); M = [val(r, 0, "M", 0)] + [val(r, i, "M", r.info[i]["L"], "l") for i in range(n)]
    return r, xs, M


def catenary(L, f):
    """サグ f の懸垂線（つり下げ深さ d(x)）と母数 a"""
    lo, hi = L / 50, L * 1e4
    for _ in range(200):
        a = (lo + hi) / 2
        if a * (math.cosh(L / 2 / a) - 1) > f: lo = a
        else: hi = a
    return lambda x: f - a * (math.cosh((x - L / 2) / a) - 1), a


def length(d, L, n=2000):
    p = [d(L * i / n) for i in range(n + 1)]; return sum(math.hypot(L / n, b - a) for a, b in zip(p, p[1:]))
