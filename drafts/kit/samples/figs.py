# -*- coding: utf-8 -*-
"""作図部品の見本帳。コードと sheet_*.png を見比べて使う"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
from kf import *
from mech import Beam, Frame, val, extreme
F = []


def s1():
    """静定の門形ラーメン：荷重・反力・M図（引張側に自動で描く）・変形"""
    f = Fig("s1_rahmen", 430, "M図は、部材の引張側に描きます。", "FrameView.diag が計算結果から自動で引張側に描きます。")
    a, b, c = f.panels(["荷重と反力", "M図", "変形"], ["n", "t", "n"])
    fr = Frame().node("A", 0, 0).node("C", 0, 4).node("D", 6, 4).node("B", 6, 0).member("AC", "A", "C").member("CD", "C", "D").member("DB", "D", "B").support("A", "pin").support("B", "roller").nodal("C", fx=12); r = fr.solve()
    v = f.frame(fr, a.x0 + 112, 236, 26); v.members().supports(); v.loads({"C": "12 kN"}, 36); v.reacts(r, {"A": ("12 kN", "8 kN"), "B": (None, "8 kN")}, 28)
    v = f.frame(fr, b.x0 + 60, 236, 26); v.diag(r, "M", 0.9); v.members(5).supports(s=0.8); x, y = v.tip(r, "AC", 4, "M", 0.9, "l"); f.t(x + 4, y + 40, "48 kN・m", 17, "red", True, "l")
    v = f.frame(fr, c.x0 + 60, 236, 26); v.members(5, "#b7c3cf").supports(s=0.8); m = max(abs(q[0]) for q in r.disp_node.values()); v.defl(r, 34 / m); F.append(f)


def s2():
    """3ヒンジラーメン（中間ヒンジ hinge_j=True）と等分布荷重"""
    f = Fig("s2_3hinge", 420, "ヒンジの位置で、曲げモーメントは 0 です。")
    a, b = f.panels(["荷重", "M図"], ["n", "t"])
    fr = Frame().node("A", 0, 0).node("C", 0, 4).node("E", 3, 4).node("D", 6, 4).node("B", 6, 0).member("AC", "A", "C").member("CE", "C", "E", hinge_j=True).member("ED", "E", "D").member("DB", "D", "B").support("A", "pin").support("B", "pin").udl("CE", 10).udl("ED", 10); r = fr.solve()
    v = f.frame(fr, a.x0 + 120, 262, 36); f.udl(*[v.pt(n)[0] for n in "CD"], v.pt("C")[1] - 4, 28, "10 kN/m"); v.members().supports(); v.reacts(r, {"A": ("11.25", "30 kN"), "B": ("11.25", "30 kN")}, 26)
    v = f.frame(fr, b.x0 + 120, 262, 36); v.diag(r, "M", 0.8); v.members(5).supports(s=0.8); x, y = v.tip(r, "AC", 4, "M", 0.8, "l"); f.t(x - 6, y + 20, "45 kN・m", 17, "red", True, "r"); F.append(f)


def s3():
    """断面と応力度分布"""
    f = Fig("s3_ouryokudo", 380, "長方形断面では、中央の最大値が平均の1.5倍になります。")
    a, b, c = f.panels(["断面", "曲げ応力度 σ", "せん断応力度 τ"])
    y0, y1 = 96, 280; ym = (y0 + y1) / 2; f.rect(a.cx - 40, y0, 80, y1 - y0, CONC, "slate", 2.2); f.line(a.cx - 64, ym, a.cx + 64, ym, "red", 1.6, "8 5"); f.t(a.cx + 70, ym, "中立軸", 16, "red", a="l"); f.vdim(a.cx - 62, y0, y1, "h", side="l"); f.dim(a.cx - 40, a.cx + 40, 298, "b")
    x = b.cx; f.poly([(x, y0), (x - 62, y0), (x, ym)], "#e6def2", "purple", 2.2); f.poly([(x, y1), (x + 62, y1), (x, ym)], F_T, "teal", 2.2); f.line(x, y0, x, y1, "navy", 2.6); f.t(x - 74, y0 + 14, "圧縮", 17, "purple", True, "r"); f.t(x + 74, y1 - 14, "引張", 17, "teald", True, "l")
    x = c.cx - 50; pts = [(x + 100 * (1 - (2 * t - 1) ** 2), y0 + (y1 - y0) * t) for t in [i / 40 for i in range(41)]]; f.poly([(x, y0)] + pts + [(x, y1)], F_Q, "blue", 2.4); f.line(x, y0, x, y1, "navy", 2.6); f.arrow(x, ym, x + 98, ym, "blue", 2.4, 9); f.eq(x + 112, ym, "\\tau_{max}", 19, "blue", "l"); f.t(c.cx, 300, "上下の端は 0", 16, "slate"); F.append(f)


def s4():
    """モールの応力円（座標軸・円・角度）"""
    f = Fig("s4_mohr", 420, "円の右端と左端が、主応力です。")
    f.panels("モールの応力円"); ox, oy, s = 250, 218, 3.0; X = lambda v: ox + v * s; Y = lambda v: oy + v * s
    f.arrow(ox - 60, oy, X(125), oy, "slate", 2, 10); f.arrow(ox, oy + 130, ox, oy - 140, "slate", 2, 10); f.eq(X(125) + 18, oy, "\\sigma", 20, "slate"); f.eq(ox - 18, oy - 134, "\\tau", 20, "slate")
    f.circle(X(50), oy, 50 * s * 0.8, "none", "teal", 3); f.circle(X(50), oy, 4, "navy", None); f.line(X(74), Y(-32), X(74), oy, "slate", 1.4, "5 4"); f.line(X(74), Y(-32), ox, Y(-32), "slate", 1.4, "5 4"); f.t(X(50), oy + 24, "中心", 16, "slate"); f.line(X(50), oy, X(74), Y(-32), "red", 2.6); f.circle(X(74), Y(-32), 5, "red", None); f.t(X(74) + 14, Y(-32) - 6, "(80, 40)", 17, "red", True, "l"); f.eq(X(90) + 10, oy + 24, "\\sigma_1", 19, "teal", "l"); f.eq(X(10) - 8, oy + 24, "\\sigma_2", 19, "teal", "r"); F.append(f)


def s5():
    """塑性ヒンジと崩壊機構・×○・手順表"""
    f = Fig("s5_houkai", 340, "塑性ヒンジが必要な数だけできると、骨組は崩壊します。")
    a, b = f.panels(["両端固定梁", "崩壊の形"], ["n", "r"])
    bm = Beam(6, [(0, "fix"), (6, "fix")], [("P", 3, 30, "P_u")]).solve(); f.beam_load(bm, a.x0 + 60, a.x1 - 60, 156)
    X0, X1, y = b.x0 + 60, b.x1 - 60, 140; f.support("fix", X0, y, "l"); f.support("fix", X1, y, "r"); f.mem((X0, y), (b.cx, y + 52)); f.mem((b.cx, y + 52), (X1, y)); f.line(X0, y, X1, y, "slate", 1.4, "6 5")
    for p in ((X0, y), (b.cx, y + 52), (X1, y)): f.phinge(*p)
    f.load(b.cx, y + 44, 44, "P_u"); f.t(b.cx, y + 78, "塑性ヒンジ", 17, "red", True); f.t(X0 + 58, y + 36, "θ", 19, "red", True); F.append(f)


def s6():
    """手順の表（文字主体。1草案に1枚まで）"""
    f = Fig("s6_tejun", 355); f.steps(("解く手順", "計算と確認のポイント"), [("反力を求める", "全体のつり合いを使う（ΣX＝0、ΣY＝0、ΣM＝0）"), ("切って考える", "知りたい位置で切り、片側だけのつり合いを見る"), ("図にする", "Q図は＋を上に、M図は引張側に描く"), ("最大値を拾う", "Q が 0 になる位置を探す"), ("検算する", "反対側から計算して同じ値になるか確かめる")]); F.append(f)


for fn in (s1, s2, s3, s4, s5, s6): fn()
if __name__ == "__main__": render(F, os.path.join(HERE, "fig"))
