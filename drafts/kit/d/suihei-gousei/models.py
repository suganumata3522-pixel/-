# -*- coding: utf-8 -*-
"""水平剛性 — 図と照合で共通に使う解析モデル（kN, m）"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from mech import Frame, val
EI = 32000.0; BIG_I = 1e9; BIG_A = 1e10


def column(h=4.0, base="fix", top_rot=False, Q=90.0, ei=EI, i="A", j="B"):
    """柱1本。上端は水平に動く。top_rot=False なら上端は回転しない（かたい梁に剛接）"""
    f = Frame().node("A", 0, 0).node("B", 0, h).member("AB", "A", "B", EI=ei, EA=BIG_A).support("A", base)
    if not top_rot: f.support("B", "fix", ux=0, uy=0, rz=1)
    f.nodal("B", fx=Q); return f, f.solve()


def row(cols, P, L=6.0, beam=BIG_I, top=None):
    """1層の骨組。cols=[(高さ, 'fix'|'pin'), …]。柱頭の高さは最も高い柱にそろえる"""
    H = top or max(h for h, _ in cols); f = Frame()
    for k, (h, b) in enumerate(cols): f.node("b%d" % k, k * L, H - h).node("t%d" % k, k * L, H).support("b%d" % k, b)
    for k in range(len(cols)): f.member("c%d" % k, "b%d" % k, "t%d" % k, EI=EI, EA=BIG_A)
    for k in range(len(cols) - 1): f.member("g%d" % k, "t%d" % k, "t%d" % (k + 1), EI=beam, EA=BIG_A)
    f.nodal("t0", fx=P); return f, f.solve()


def two_story(K1=20000.0, K2=10000.0, P1=40.0, P2=60.0, h=4.0, L=6.0):
    """2層1スパン。各階の柱2本で K＝2×12EI/h³ になるように柱の EI を決める"""
    f = Frame(); e1, e2 = K1 * h**3 / 24, K2 * h**3 / 24
    for lv in range(3):
        for k in range(2): f.node("n%d%d" % (lv, k), k * L, lv * h)
    for k in range(2):
        f.support("n0%d" % k, "fix"); f.member("c1%d" % k, "n0%d" % k, "n1%d" % k, EI=e1, EA=BIG_A); f.member("c2%d" % k, "n1%d" % k, "n2%d" % k, EI=e2, EA=BIG_A)
    for lv in (1, 2): f.member("g%d" % lv, "n%d0" % lv, "n%d1" % lv, EI=BIG_I, EA=BIG_A)
    f.nodal("n10", fx=P1).nodal("n20", fx=P2); return f, f.solve()


shear = lambda r, m: abs(val(r, m, "Q", 0.5))
