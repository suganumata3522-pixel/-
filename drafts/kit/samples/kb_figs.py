# -*- coding: utf-8 -*-
"""kb.py（建物・寸法・身近な物の部品）の見本"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
from kf import *; from kb import *; from mech import Frame
F = []
f = Fig("k1_plan", 420, "通り芯の交点に柱を置き、スパンは通り芯の間隔で表します。"); a, b = f.panels(["平面図（plan）", "断面図（断面＋レベル記号）"], ["n", "n"]); F.append(f)
P = plan(f, a.x0 + 96, a.y0 + 208, [0, 6, 12], [0, 6], 25, ["X1", "X2", "X3"], ["Y1", "Y2"]); f.dim(P(0, 0)[0], P(6, 0)[0], a.y0 + 22, "6 m", ext=P(0, 6)[1] - 12); f.dim(P(6, 0)[0], P(12, 0)[0], a.y0 + 22, "6 m", ext=P(0, 6)[1] - 12)
ground(f, b.x0 + 8, b.x0 + 300, b.y1 - 74 + 25 * 0.9); P = frame_section(f, b.x0 + 60, b.y1 - 74, [7.2], [3.6, 3.2], 25, gl=0.9); X = P(7.45, 0)[0]; level(f, X, P(0, 0)[1], "1FL", 74); level(f, X, P(0, 3.6)[1], "2FL", 74); level(f, X, P(0, -0.9)[1], "GL", 128, c="slate")
f = Fig("k2_mono", 380, "体積が同じでも、材料によって重さが違います。"); a, b, c = f.panels(["立体（box・cube）", "水槽と分銅", "家と人"], ["n", "n", "n"]); F.append(f)
cx, cy, dx, dy = box(f, a.x0 + 50, a.y1 - 56, 110, 110, 70); f.t(cx, cy, "1 m^3", 20, "navy", True); f.dim(a.x0 + 50, a.x0 + 160, a.y1 - 34, "1 m"); box(f, a.x0 + 215, a.y1 - 70, 24, 40, 60, STEEL)
tank(f, b.x0 + 34, b.y1 - 40, 110, 120, 0.75, "水"); weight(f, b.x0 + 215, b.y1 - 40, "50 kg", hang=60)
ground(f, c.x0 + 10, c.x1 - 10, c.y1 - 30); house(f, c.x0 + 40, c.y1 - 31, 150, 80, 50); person(f, c.x0 + 235, c.y1 - 32, 78)
f = Fig("k3_slope", 370, "4寸勾配は、水平に10進むと4上がる傾きです。"); a, b, c = f.panels(["勾配（slope）", "角度（angle）", "ものさし（ruler）"], ["t", "n", "n"]); F.append(f)
slope(f, a.x0 + 40, a.y1 - 62, 200, 80, "10", "4"); x, y = b.x0 + 60, b.y1 - 50; f.line(x, y, x + 180, y, "navy", 3); f.line(x, y, x + 160, y - 92.4, "navy", 3); angle(f, x, y, 60, 0, 30, "30°", lr=84); right_angle(f, x + 180, y, sx=-1)
ruler(f, c.x0 + 30, c.y0 + 60, 220, 4, ["0", "1", "2", "3", "4"], sub=5); spring(f, c.x0 + 60, c.y0 + 108, c.x0 + 60, c.y0 + 184); weight(f, c.x0 + 60, c.y0 + 224, "P", 50, 38); balance(f, c.x0 + 190, c.y0 + 140, 62, 8)
f = Fig("k4_truss", 390, "色の意味は、凡例で必ず示します。"); a, b = f.panels(["トラスの軸力（truss）", "グラフ（axes）"], ["n", "n"]); F.append(f)
nd = {"A": (0, 0), "B": (2, 0), "C": (4, 0), "D": (6, 0), "E": (8, 0), "b": (2, 2), "c": (4, 2), "d": (6, 2)}; mm = [("A", "B"), ("B", "C"), ("C", "D"), ("D", "E"), ("b", "c"), ("c", "d"), ("A", "b"), ("E", "d"), ("B", "b"), ("D", "d"), ("C", "c"), ("b", "C"), ("d", "C")]
N = [15, 15, 15, 15, -20, -20, -21.2, -21.2, 10, 10, 0, 7.1, 7.1]; P = truss(f, nd, mm, a.x0 + 60, a.y0 + 150, 42, N); f.support("pin", *P("A")); f.support("roller", *P("E")); [f.load(*P(k), 34, "10 kN" if k == "C" else None, gap=2) for k in ()]
legend(f, a.x0 + 60, a.y1 - 26, [(TENS, "引張", 4.5), (COMP, "圧縮", 8), (ZERO, "0", 3, "7 5")])
P = axes(f, b.x0 + 80, b.y1 - 46, 300, 170, "ひずみ度 ε", "応力度 σ", (0, 4), (0, 300), yt=[(235, "235")]); f.curve([P(0, 0), P(1, 235), P(4, 235)], "red", 3.4); f.t(*[u + v for u, v in zip(P(0.62, 90), (34, 0))], "傾き＝E", 17, "navy", True, "l")
sys.exit(1 if render(F, os.path.join(HERE, "kb_fig")) else 0)
