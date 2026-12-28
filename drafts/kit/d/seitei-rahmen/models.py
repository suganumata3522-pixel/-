# -*- coding: utf-8 -*-
"""静定ラーメン — 図と検算で共通に使う骨組（座標 m、荷重 kN）。部材は A→C→(E)→D→B の順なので M の＋は「内側が引張」"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from mech import Frame, val, extreme


def portal(L=6, h=4, left="pin", right="roller"):
    """門形（ヒンジなし）"""
    return Frame().node("A", 0, 0).node("C", 0, h).node("D", L, h).node("B", L, 0).member("AC", "A", "C").member("CD", "C", "D").member("DB", "D", "B").support("A", left).support("B", right)


def hinge3(L=6, h=4, rise=0):
    """両脚ピン＋梁の中央にヒンジ。rise>0 で山形"""
    return Frame().node("A", 0, 0).node("C", 0, h).node("E", L / 2, h + rise).node("D", L, h).node("B", L, 0).member("AC", "A", "C").member("CE", "C", "E", hinge_j=True).member("ED", "E", "D").member("DB", "D", "B").support("A", "pin").support("B", "pin")


def solved(fr): return fr, fr.solve()


EX1 = solved(portal().nodal("C", fx=12))                    # 例題1 水平力
EX2 = solved(portal().udl("CD", 10))                        # 例題2 等分布
EX3 = solved(hinge3().udl("CE", 10).udl("ED", 10))          # 例題3 3ヒンジ・等分布
EX4 = solved(hinge3().nodal("C", fx=12))                    # 3ヒンジ・水平力
PR1 = solved(Frame().node("A", 0, 0).node("B", 0, 3).node("C", 2, 3).member("AB", "A", "B").member("BC", "B", "C").support("A", "fix").nodal("C", fy=-10))   # 練習1 L形
PR2 = solved(hinge3(h=3).udl("CE", 10).udl("ED", 10))       # 練習2 高さ3mの3ヒンジ


def post(rigid, kind="fix"):
    """図1：両脚固定の門形。rigid=False は梁の両端がピン接合"""
    return solved(Frame().node("A", 0, 0).node("C", 0, 4).node("D", 6, 4).node("B", 6, 0).member("AC", "A", "C").member("CD", "C", "D", hinge_i=not rigid, hinge_j=not rigid).member("DB", "D", "B").support("A", kind).support("B", kind).udl("CD", 10))


_q = 10 * 3 / (3 ** 2 + 1.2 ** 2) ** 0.5                            # 水平投影 10 kN/m を部材の長さあたりに直す（合計 60 kN）
GABLE = solved(hinge3(h=3, rise=1.2).udl("CE", _q).udl("ED", _q))   # 図13 山形の3ヒンジ
PIN2 = solved(portal(right="pin").udl("CD", 10))                    # 両脚ピン（1次不静定）
FIX2 = post(True)                                                   # 両脚固定（3次不静定）
