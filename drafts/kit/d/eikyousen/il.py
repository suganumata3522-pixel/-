# -*- coding: utf-8 -*-
"""影響線の計算。大きさ1の荷重を実際に動かし、そのつどソルバーで解いて値を拾う（図と check.py の両方で使う）"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from functools import lru_cache
from mech import Beam
SUP = lambda L: [(0, "pin"), (L, "roller")]


@lru_cache(None)
def eta(kind, x, L=8.0, c=2.0, side="r"):
    """荷重1が x にあるときの値。kind: RA / RB / M（c点） / Q（c点。side は c のすぐ左 l・すぐ右 r）。梁の外なら 0"""
    if x < -1e-9 or x > L + 1e-9: return 0.0
    b = Beam(L, SUP(L), [("P", x, 1.0)]).solve()
    if kind == "RA": return float(b.react[0.0][1])
    if kind == "RB": return float(b.react[float(L)][1])
    return b.at(kind, c, side)


def il(kind, L=8.0, c=2.0, n=33):
    """影響線の点列 [(荷重の位置, 値)]。Q は c で段差にするため、c のすぐ左とすぐ右に荷重を置いた値を並べる"""
    xs = [L * i / (n - 1) for i in range(n)]
    if kind != "Q": return [(x, eta(kind, x, L, c)) for x in xs]
    # 荷重が c に載ったとき: 荷重の右で切る(side r) = 荷重は切り口の左側 / 荷重の左で切る(side l) = 荷重は切り口の右側
    return [(x, eta("Q", x, L, c)) for x in xs if x < c - 1e-9] + [(c, eta("Q", c, L, c, "r")), (c, eta("Q", c, L, c, "l"))] + [(x, eta("Q", x, L, c)) for x in xs if x > c + 1e-9]


def area(p):
    return sum((b[0] - a[0]) * (a[1] + b[1]) / 2 for a, b in zip(p, p[1:]))


def Mc(loads, c=2.0, L=8.0):
    """複数の荷重 [(位置, 大きさ)] を同時に載せて直接解いた C点の M（梁の外の荷重は除く）"""
    ld = [("P", x, P) for x, P in loads if -1e-9 <= x <= L + 1e-9]
    return Beam(L, SUP(L), ld).solve().at("M", c) if ld else 0.0
