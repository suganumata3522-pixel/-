# -*- coding: utf-8 -*-
"""ヤング係数 — 図版（値はすべて式から計算して描く）"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from kb import *
from mech import Beam
F = []
ES, EU, EA, EB, EG = 205000, 193000, 70000, 10000, 7000                 # 鋼・ステンレス・アルミ・ベイマツ・スギ〔N/mm2〕
Ec = lambda Fc, g=23: 33500 * (g / 24) ** 2 * (Fc / 60) ** (1 / 3)      # コンクリート（γ＝23 kN/m3）
SIL, SUS = "#c3cbd3", "#b7c4d6"


def f01():
    f = Fig("yng01_ichiran", 456, "鋼材を1とすると、アルミは約1/3、コンクリートは約1/9、スギは約1/29です。", "コンクリートは Fc24（設計基準強度 24 N/mm^2）、木材は繊維の方向の目安の値です。")
    f.panels("材料ごとのヤング係数 E を比べる（単位：GPa）", ["n"])
    rows = [("鋼材", ES, STEEL), ("ステンレス", EU, SUS), ("アルミ", EA, SIL), ("コンクリート", Ec(24), CONC), ("ベイマツ", EB, WOOD), ("スギ", EG, WOOD)]
    x0, k = 190, 480 / 205; f.t(865, 78, "鋼材を1とすると", 15.5, "slate"); f.line(x0, 90, x0, 340, "slate", 2)
    f.line(x0, 340, x0 + 205 * k, 340, "slate", 1.4); [f.line(x0 + g * k, 336, x0 + g * k, 344, "slate", 1.4) for g in (0, 50, 100, 150, 200)]; [f.t(x0 + g * k, 356, str(g), 14.5, "slate") for g in (0, 50, 100, 150, 200)]
    for i, (n, E, col) in enumerate(rows):
        y = 112 + i * 42; g = E / 1000; f.rect(x0, y - 13, g * k, 26, col, "navy", 1.8); f.t(x0 - 14, y, n, 18, "navy", True, "r"); f.t(x0 + g * k + 12, y, ("" if i in (0, ) else "約") + (f"{g:.1f}" if i == 3 else f"{g:.0f}") + " GPa", 18, "teald", True, "l"); f.t(865, y, "1" if i == 0 else f"約{E / ES:.2f}", 17, "slate")
    F.append(f)


def f02():
    f = Fig("yng02_toha", 452, "ヤング係数 E が大きい材料ほど、同じ力で引いたときの伸びが小さくなります。", "グラフでは、直線の傾きが急なほど E が大きい材料です。左は、太さと長さが同じ棒の比較です。")
    a, b = f.panels(["同じ太さ・長さの棒を、同じ力で引く", "応力度とひずみ度のグラフ"], ["n", "t"])
    top = 122; L = 126
    for x, s, dl, col, c in ((a.x0 + 136, "E が大きい", 11, STEEL, "teald"), (a.x0 + 340, "E が小さい", 33, WOOD, "red")):
        f.t(x, 86, s, 18.5, c, True); f.line(x - 48, top, x + 48, top, "navy", 3)
        for i in range(7): f.line(x - 42 + i * 14, top - 2, x - 34 + i * 14, top - 11, "navy", 1.5)
        f.rect(x - 14, top, 28, L, col, "navy", 2); f.rect(x - 14, top + L, 28, dl, "#f6c9a6", "orange", 2); f.arrow(x, top + L + dl + 3, x, top + L + dl + 47, "orange", 4.4); f.t(x + 14, top + L + dl + 32, "P", 19, "orange", True, "l")
        f.line(x + 22, top + L, x + 60, top + L, "slate", 1.2); f.line(x + 22, top + L + dl, x + 60, top + L + dl, "slate", 1.2); f.t(x + 66, top + L + dl / 2, "伸び", 16.5, "slate", a="l")
    f.vdim(a.x0 + 100, top, top + L, "元の長さ", size=15.5, side="l")
    P = axes(f, b.x0 + 84, 326, 300, 206, "ひずみ度 ε", "応力度 σ", (0, 1), (0, 1)); k = 1 / 3
    f.curve([P(0, 0), P(0.3, 0.9)], "teal", 4); f.curve([P(0, 0), P(0.84, 0.84 * 3 * k)], "red", 4); s = 0.42
    f.line(*P(0, s), *P(s / (3 * k), s), "slate", 1.4, "5 5"); [f.line(*P(u, s), *P(u, 0), "slate", 1.4, "5 5") for u in (s / 3, s / (3 * k))]
    f.t(P(s / 3, 0)[0], P(0, 0)[1] + 16, "小", 16, "teald", True); f.t(P(s / (3 * k), 0)[0], P(0, 0)[1] + 16, "大", 16, "red", True); f.t(P(0, s)[0] - 8, P(0, s)[1], "同じ σ", 15.5, "slate", a="r"); f.t(P(0.36, 0)[0], P(0, 0.93)[1], "傾きが急 ＝ E が大きい", 17, "teald", True, "l"); f.t(P(0.62, 0)[0], P(0, 0.42)[1], "傾きがゆるい", 17, "red", True, "l"); f.t(P(0.62, 0)[0], P(0, 0.42)[1] + 25, "＝ E が小さい", 17, "red", True, "l")
    F.append(f)


def f03():
    f = Fig("yng03_namae", 452, "ヤング係数・ヤング率・縦弾性係数は、どれも同じ E を指します。", "「弾性係数」は、横弾性係数なども含む広い言葉です。点線は変形する前の形です。")
    f.rect(290, 8, 360, 40, "#eef3f8", "navy", 2, 6); f.t(470, 28, "弾性係数（変形しにくさを表す値の総称）", 17, "navy", True)
    for x in (229, 711): f.path(f"M 470 48 V 62 H {x} V 76", "slate", 2)
    a, b = f.panels(["ヤング係数 E ＝ ヤング率 ＝ 縦弾性係数", "横弾性係数 G（せん断弾性係数）"], ["t", "n"], y=76)
    y = 215; x0, x1 = a.cx - 100, a.cx + 100
    f.rect(x0 - 16, y - 29, x1 - x0 + 32, 58, F_T, "teal", 2.6); f.rect(x0, y - 34, x1 - x0, 68, "none", "slate", 1.8, dash="6 5")
    f.arrow(x0 - 22, y, x0 - 78, y, "orange", 4.4); f.arrow(x1 + 22, y, x1 + 78, y, "orange", 4.4); f.t(a.cx, y, "伸びる", 18, "teald", True); f.t(a.cx, 296, "引張・圧縮での伸び縮みのしにくさ", 18, "navy", True); f.t(a.cx, 326, "柱の縮み、梁のたわみの計算に使う", 16, "slate")
    s, d = 58, 20; cx = b.cx; f.poly([(cx - s, y + s - 14), (cx + s, y + s - 14), (cx + s + d, y - s + 6), (cx - s + d, y - s + 6)], F_Q, "blue", 2.6); f.poly([(cx - s, y + s - 14), (cx + s, y + s - 14), (cx + s, y - s + 6), (cx - s, y - s + 6)], "none", "slate", 1.8, dash="6 5")
    f.arrow(cx - s + d + 4, y - s - 6, cx + s + d - 4, y - s - 6, "orange", 4.2); f.arrow(cx + s - 4, y + s - 1, cx - s + 4, y + s - 1, "orange", 4.2); f.t(cx + 8, y - 4, "ずれる", 18, "blue", True)
    f.t(b.cx, 296, "ずれる変形のしにくさ", 18, "navy", True); f.t(b.cx, 326, "せん断力による変形の計算に使う", 16, "slate"); F.append(f)


def f04():
    f = Fig("yng04_tani", 430, "1 GPa は 1,000 N/mm^2 で、1 mm 四方に 1,000 N の力がかかる大きさです。", "ひずみ度は長さどうしの割り算で単位が消えるため、E の単位は応力度と同じになります。")
    a, b = f.panels(["1 GPa はどれくらいの大きさか", "E の単位が N/mm^2 になる理由"], ["n", "t"])
    for x, n, u, w, h in ((a.x0 + 110, "1 N", "1 N/mm^2", 46, 32), (a.x0 + 338, "1,000 N", "1,000 N/mm^2", 104, 76)):
        f.poly([(x - 34, 236), (x + 14, 236), (x + 34, 216), (x - 14, 216)], CONC2, "navy", 2); f.rect(x - 34, 236, 48, 14, CONC, "navy", 1.6); weight(f, x, 192 if w < 60 else 192, n, w, h, size=16.5); f.arrow(x, 196, x, 224, "orange", 3.6, 10)
        f.t(x - 10, 268, "1 mm 四方", 15.5, "slate"); f.t(x, 300, u, 19, "navy", True)
    f.t(a.x0 + 338, 326, "＝ 1 kN/mm^2 ＝ 1 GPa", 17, "teald", True); f.t(a.x0 + 224, 210, "×1,000", 18, "teald", True); f.arrow(a.x0 + 184, 232, a.x0 + 262, 232, "teal", 3.4, 11)
    x0 = b.x0 + 44; f.rect(x0, 96, 260, 24, STEEL, "navy", 2); f.rect(x0 + 260, 96, 34, 24, "#f6c9a6", "orange", 2); f.t(x0 + 303, 108, "伸び〔mm〕", 15.5, "#b24d0c", True, "l"); f.dim(x0, x0 + 260, 142, "元の長さ〔mm〕", ext=122)
    f.eq(b.cx, 200, "ε = \\frac{mm}{mm}", 20); f.t(b.cx + 74, 200, "→ 単位なし", 17, "red", True, "l")
    f.eq(b.cx, 284, "E = \\frac{σ}{ε} = \\frac{N/mm^2}{単位なし} = N/mm^2", 20, "teald"); F.append(f)


def f05():
    f = Fig("yng05_shiken", 456, "引張試験の直線部分で「応力度の増えた分 ÷ ひずみ度の増えた分」をとると E になります。", "この例では 123 ÷ 0.0006 ＝ 205,000 N/mm^2 です。左の図の伸びは、実際より大きく描いています。")
    a, b = f.panels(["試験片を引っ張って測る", "グラフの直線の傾きを読む"], ["n", "t"], [0.86, 1])
    x = a.x0 + 168; f.poly([(x - 30, 128), (x + 30, 128), (x + 30, 158), (x + 13, 172), (x + 13, 272), (x + 30, 286), (x + 30, 316), (x - 30, 316), (x - 30, 286), (x - 13, 272), (x - 13, 172), (x - 30, 158)], STEEL, "navy", 2.4)
    f.arrow(x, 122, x, 84, "orange", 4.6); f.arrow(x, 322, x, 360, "orange", 4.6); f.t(x + 16, 98, "力 P", 18, "orange", True, "l")
    m0, m1, m2 = 180, 242, 262                                         # 上の印・下の印（引く前）・下の印（引いたあと）
    f.rect(x - 12, m1, 24, m2 - m1, "#f6c9a6", None)
    for y in (m0, m1): f.line(x - 13, y, x + 13, y, "red", 2.4)
    f.line(x - 13, m2, x + 13, m2, "red", 2.4, "5 4")
    for y in (m0, m1, m2): f.line(x - 20, y, x - 58, y, "slate", 1.2)
    f.arrow(x - 50, m0, x - 50, m1, "slate", 1.8, 8, both=True); f.lines(x - 64, 199, ["印の間の", "元の長さ"], 16, "slate", True, "r"); f.t(x - 64, (m1 + m2) / 2, "伸び", 17, "red", True, "r")
    f.leader(x + 60, 208, x + 4, 208); f.lines(x + 66, 196, ["ここの断面積 A", "で力を割る"], 16, "slate", False, "l")
    f.leader(x + 60, m2, x + 8, m2, "red"); f.t(x + 66, m2, "引いたあとの印の位置", 16, "red", False, "l")
    P = axes(f, b.x0 + 82, 330, 336, 214, "ひずみ度 ε", "応力度 σ〔N/mm^2〕", (0, 0.0012), (0, 205), xt=[(0.0002, "0.0002"), (0.0008, "0.0008")], yt=[(41, "41"), (164, "164")])
    p, q = (0.0002, 41), (0.0008, 164); f.poly([P(*p), P(q[0], p[1]), P(*q)], F_T, "teal", 2); f.curve([P(0, 0), P(0.00098, 0.00098 * ES)], "navy", 3.4); f.circle(*P(*p), 5.5, "red", None); f.circle(*P(*q), 5.5, "red", None)
    f.t(P(0.0005, 0)[0], P(0, 41)[1] + 14, "0.0006", 17, "teald", True); f.t(P(0.0008, 0)[0] + 10, P(0, 102)[1], "123", 17, "teald", True, "l"); f.t(P(0.0006, 0)[0], P(0, 78)[1], "傾き E", 17, "teald", True); F.append(f)


def f06():
    f = Fig("yng06_tsuyosa", 436, "鋼材は、強くしても直線の傾き E がほとんど変わりません。", "強さは「どこまで耐えるか」、E は「どれだけ変形するか」を表す、別々の性質です。")
    a, b = f.panels(["降伏点が違う2つの鋼材", "だから、たわみも変わらない"], ["n", "t"], [1.12, 1])
    P = axes(f, a.x0 + 88, 322, 340, 206, "ひずみ度 ε", "応力度 σ〔N/mm^2〕", (0, 0.0045), (0, 350), yt=[(235, "235"), (325, "325")])
    f.curve([P(0, 0), P(325 / ES, 325), P(0.0043, 325)], "red", 4); f.curve([P(235 / ES, 235), P(0.0043, 235)], "blue", 4); f.curve([P(0, 0), P(235 / ES, 235)], "blue", 4, dash="10 8")
    f.t(P(0.0031, 0)[0], P(0, 325)[1] + 18, "強い鋼（降伏点 325）", 16.5, "red", True); f.t(P(0.0031, 0)[0], P(0, 235)[1] + 18, "ふつうの鋼（降伏点 235）", 16.5, "blue", True); f.t(P(0.00098, 0)[0], P(0, 110)[1], "直線の部分は重なる", 17, "navy", True, "l"); f.t(P(0.00098, 0)[0], P(0, 110)[1] + 25, "傾き E ＝ 205,000 N/mm^{2}", 17, "teald", True, "l")
    for y, c, s in ((142, "blue", "ふつうの鋼"), (268, "red", "強い鋼")):
        bm = Beam(6, [(0, "pin"), (6, "roller")], [("P", 3, 20)]).solve(); X0, X1 = b.x0 + 112, b.x1 - 62; f.load((X0 + X1) / 2, y - 3, 30, "P", size=17); f.beam(X0, X1, y, 7, c); f.support("pin", X0, y + 3, s=0.85); f.support("roller", X1, y + 3, s=0.85); f.beam_defl(bm, X0, X1, y, 36); f.vdim((X0 + X1) / 2, y + 4, y + 35, "δ", "orange", 18); f.lines(X0 - 26, y - 34, [s], 16, c, True)
    f.t(b.cx, 336, "荷重・スパン・断面が同じなら、δ も同じ", 16, "slate"); F.append(f)


PF, D, LN = 40000, 20, 4000
DL = lambda E: PF * LN / (E * math.pi * D * D / 4)


def f07():
    f = Fig("yng07_reidai", 430, "同じ棒を同じ力で引いても、材料が違うと伸びは約2.5 mm から約73 mm まで変わります。", "計算上の比較です。スギやアルミの棒が、この力に耐えるという意味ではありません。")
    f.panels("直径 20 mm・長さ 4 m の棒を 40 kN で引く（伸びは14倍に拡大、太さは誇張）", ["n"]); x0, px = 206, 0.1; k = 14 * px
    f.dim(x0, x0 + LN * px, 86, "元の長さ 4 m", ext=96); X = x0 + LN * px; f.line(X, 96, X, 338, "slate", 1.3, "5 5")
    for i, (n, e, E, col) in enumerate((("鋼", "205,000 N/mm^2", ES, STEEL), ("アルミ", "約70,000 N/mm^2", EA, SIL), ("スギ", "約7,000 N/mm^2", EG, WOOD))):
        y = 134 + i * 80; dl = DL(E); f.line(x0, y - 26, x0, y + 26, "navy", 3)
        for j in range(4): f.line(x0 - 2, y - 20 + j * 14, x0 - 11, y - 12 + j * 14, "navy", 1.5)
        f.rect(x0, y - 11, LN * px, 22, col, "navy", 2); f.rect(X, y - 11, dl * k, 22, "#f6c9a6", "orange", 1.8); f.arrow(X + dl * k + 4, y, X + dl * k + 52, y, "orange", 4.4); f.t(X + dl * k + 28, y - 20, "40 kN", 15, "orange", True)
        f.t(x0 - 24, y - 11, n, 19, "navy", True, "r"); f.t(x0 - 24, y + 15, e, 15, "slate", a="r"); f.t(925, y, f"伸び 約{dl:.1f} mm" if i < 2 else f"伸び 約{dl:.0f} mm", 18, "red", True, "r")
    F.append(f)


def f08():
    f = Fig("yng08_mage", 456, "E が約1/3のアルミでも、I を約3倍にすれば、たわみは鋼とほぼ同じになります。", "たわみは E × I に反比例します。I は断面二次モーメント（断面の形で決まる曲がりにくさ）です。")
    ps = f.panels(["鋼の梁", "アルミ（同じ断面）", "アルミ（I を約3倍）"], ["n", "r", "t"]); r = ES / EA; hs = 46; bm = Beam(6, [(0, "pin"), (6, "roller")], [("P", 3, 20)]).solve()
    for p, E, I, col, c, s, d in zip(ps, (ES, EA, EA), (1, 1, r), (STEEL, SIL, SIL), ("navy", "red", "teald"), ("たわみ δ", "約2.9倍の δ", "δ とほぼ同じ"), ("E ＝ 205 GPa、I ＝ 1（基準）", "E ＝ 70 GPa、I ＝ 1", "E ＝ 70 GPa、I ＝ 約2.9")):
        X0, X1 = p.x0 + 40, p.x1 - 40; y = 136; dd = 20 * ES / E / I; h = hs * I ** (1 / 3); f.load(p.cx, y - 5, 36, "P"); f.beam(X0, X1, y, 7 * h / hs); f.support("pin", X0, y + 4, s=0.9); f.support("roller", X1, y + 4, s=0.9); f.beam_defl(bm, X0, X1, y, dd); f.t(p.cx, 218, s, 18.5, c, True)
        by = 318; f.rect(p.cx - 15, by - h, 30, h, col, "navy", 2.2); f.t(p.cx + 28, by - h / 2, "断面", 15.5, "slate", a="l"); f.t(p.cx, 344, d, 15.5, "slate")
        if I > 1: f.vdim(p.cx - 28, by - h, by, "高さ 約1.43倍", "teald", 15.5, "l")
    F.append(f)


def f09():
    f = Fig("yng09_concrete", 456, "コンクリートの E は、強度 Fc が上がるほど大きくなります。ただし、増え方はゆるやかです。", "グラフが曲線なので、原点と、圧縮強度の約1/3の点を結んだ傾きを E とします（左は模式図）。")
    a, b = f.panels(["傾きのとり方", "強度と E の増え方（Fc21 → Fc36）"], ["n", "t"])
    Fc = 24; x3 = 1 - math.sqrt(2 / 3); e0 = Fc / 3 / Ec(Fc) / x3; sg = lambda e: Fc * (2 * e / e0 - (e / e0) ** 2)
    P = axes(f, a.x0 + 66, 332, 330, 206, "ひずみ度 ε", "圧縮の応力度 σ", (0, 0.0022), (0, 26)); f.curve([P(e0 * 1.05 * i / 50, sg(e0 * 1.05 * i / 50)) for i in range(51)], "navy", 3.8); e3 = e0 * x3; f.curve([P(0, 0), P(0.00098, 0.00098 * Ec(Fc))], "red", 3, dash="9 6"); f.circle(*P(e3, sg(e3)), 6, "red", None)
    f.t(P(0.00098, 0)[0], P(0, 25)[1], "この傾きが E", 17.5, "red", True); f.leader(P(0.00048, 0)[0] + 24, P(0, 4.6)[1], *P(e3, sg(e3))); f.t(P(0.00048, 0)[0] + 30, P(0, 4.6)[1], "圧縮強度の約1/3の点", 16, "slate", a="l"); f.t(P(0.00126, 0)[0], P(0, 17)[1], "コンクリートの曲線", 16.5, "navy", True, "l")
    base = 318; f.line(b.x0 + 24, base, b.x1 - 24, base, "slate", 2); H = 104
    for cx, t, v0, v1, l0, l1, m, fl, c in ((b.x0 + 118, "強度 Fc〔N/mm^2〕", 21, 36, "21", "36", "約1.7倍", F_Q, "blue"), (b.x1 - 118, "E〔N/mm^2〕", Ec(21), Ec(36), "約21,700", "約25,900", "約1.2倍", F_T, "teald")):
        for x, v, l in ((cx - 47, v0, l0), (cx + 47, v1, l1)): h = H * v / v0; f.rect(x - 28, base - h, 56, h, fl, c, 2.2); f.t(x, base - h - 14, l, 16.5, c, True)
        f.t(cx, base + 20, t, 16.5, "navy", True); f.t(cx, 90, m, 20, c, True)
    F.append(f)


def f10():
    f = Fig("yng10_hi", 440, "鉄筋とコンクリートが同じだけ縮むとき、応力度は E の比の分だけ、鉄筋のほうが大きくなります。", "Fc24 のコンクリートなら約9倍です。この比を「ヤング係数比」といいます。")
    a, b = f.panels(["いっしょに縮む（ひずみ度は同じ）", "ひずみ度が 0.0003 のときの応力度"], ["n", "t"])
    x0, w, y0, y1 = a.x0 + 100, 130, 156, 326; d = 18; f.rect(x0, y0, w, y1 - y0, CONC, "navy", 2.2); [f.line(x0 + u, y0, x0 + u, y1, "red", 6) for u in (26, w - 26)]; f.rect(x0, y0 - d, w, d, "none", "slate", 1.6, dash="6 5")
    f.load(x0 + w / 2, y0 - d, 36, "圧縮する力"); ground(f, x0 - 30, x0 + w + 30, y1); f.line(x0 + w + 6, y0 - d, x0 + w + 32, y0 - d, "slate", 1.2); f.line(x0 + w + 6, y0, x0 + w + 32, y0, "slate", 1.2); f.t(x0 + w + 38, y0 - d / 2, "同じだけ縮む", 16.5, "navy", True, "l"); f.leader(x0 + w + 44, 214, x0 + w - 26, 214, "red"); f.t(x0 + w + 50, 214, "鉄筋", 17, "red", True, "l"); f.leader(x0 + w + 44, 268, x0 + w / 2, 268); f.t(x0 + w + 50, 268, "コンクリート", 17, "slate", True, "l")
    base = 296; e = 0.0003; ss, sc = ES * e, 22700 * e; k = 160 / ss; f.line(b.x0 + 50, base, b.x1 - 50, base, "slate", 2)
    for x, v, l, n, s, fl, c in ((b.cx - 96, ss, "61.5 N/mm^2", "鉄筋", "205,000 × 0.0003", F_M, "red"), (b.cx + 96, sc, "約6.8 N/mm^2", "コンクリート", "22,700 × 0.0003", CONC, "navy")): f.rect(x - 38, base - v * k, 76, v * k, fl, c, 2.2); f.t(x, base - v * k - 16, l, 18, c, True); f.t(x, base + 20, n, 17, "navy", True); f.t(x, base + 44, s, 15.5, "slate")
    f.t(b.cx + 96, 170, "約9倍の差", 20, "teald", True); F.append(f)


def f11():
    f = Fig("yng11_machigai", 452, "強さと E、単位の桁、材料の条件の3つを、計算の前に見直します。")
    ps = f.panels(["強いほど E も大きい？", "GPa と N/mm^2 の桁", "E の値は1つだけ？"])
    for p in ps: f.cross(p.x0 + 18, 86, 7); f.check(p.x0 + 18, 242, 9); f.line(p.x0 + 6, 222, p.x1 - 6, 222, "line", 1.3)
    p = ps[0]
    for oy, ok in ((200, 0), (372, 1)):
        ox = p.x0 + 66; f.arrow(ox, oy, ox + 176, oy, "slate", 2, 9); f.arrow(ox, oy, ox, oy - 106, "slate", 2, 9); f.t(ox + 190, oy, "ε", 16, "slate", True); f.t(ox - 14, oy - 100, "σ", 16, "slate", True); h1, h2 = 55, 55 * 325 / 235; s1 = 40; s2 = h2 / h1 * s1 if ok else 32
        f.curve([(ox, oy), (ox + s2, oy - h2), (ox + 164, oy - h2)], "red", 3.6); f.curve([(ox + (s1 if ok else 0), oy - (h1 if ok else 0)), (ox + (s1 if ok else 58), oy - h1), (ox + 164, oy - h1)], "blue", 3.6)
        if ok: f.curve([(ox, oy), (ox + s1, oy - h1)], "blue", 3.6, dash="8 6")
        f.t(ox + 128, oy - h2 - 14, "強い鋼", 15, "red", True); f.t(ox + 116, oy - 28, "傾きは同じ" if ok else "傾きが違う", 16, "teald" if ok else "red", True)
    p = ps[1]; f.t(p.cx + 8, 104, "205 GPa", 20, "navy", True); f.arrow(p.cx + 8, 120, p.cx + 8, 148, "red", 3, 10); f.t(p.cx + 8, 168, "205 N/mm^2", 20, "red", True); f.t(p.cx + 8, 198, "1/1,000 になってしまう", 16, "slate")
    f.t(p.cx + 8, 262, "205 GPa", 20, "navy", True); f.arrow(p.cx + 8, 278, p.cx + 8, 318, "teal", 3, 10); f.t(p.cx + 22, 298, "×1,000", 17, "teald", True, "l"); f.t(p.cx + 8, 338, "205,000 N/mm^2", 20, "teald", True); f.t(p.cx + 8, 368, "単位と数字を組で書く", 16, "slate")
    p = ps[2]; f.rect(p.cx - 34, 124, 68, 56, CONC, "navy", 2); f.t(p.cx, 108, "22.7 GPa", 17, "red", True); f.t(p.cx, 199, "いつもこの値で計算", 16, "slate")
    base = 354; f.line(p.x0 + 30, base, p.x1 - 20, base, "slate", 2)
    for i, Fc in enumerate((21, 24, 30, 36)): x = p.x0 + 74 + i * 58; h = Ec(Fc) / Ec(36) * 72; f.rect(x - 20, base - h, 40, h, F_T, "teal", 2); f.t(x, base + 17, f"Fc{Fc}", 15, "navy", True); f.t(x, base - h - 12, f"{Ec(Fc) / 1000:.1f}", 15.5, "teald", True)
    f.t(p.x0 + 164, 250, "Fc ごとに選ぶ〔GPa〕", 15.5, "slate"); F.append(f)


def f12():
    f = Fig("yng12_mondai", 330); a, b = f.panels(["（1）単位の換算", "（2）ひずみ度から応力度を求める"], ["o", "o"], bottom=330)
    x0 = a.x0 + 80; box(f, x0, 214, 230, 44, 60, SIL); f.t(x0 + 115, 192, "アルミ", 18, "navy", True); f.t(a.cx, 252, "E ＝ 70 GPa", 20, "navy", True); f.t(a.cx, 290, "何 N/mm^2 か？", 19, "red", True)
    x0, x1 = b.x0 + 116, b.x1 - 116; y = 172; f.rect(x0, y - 15, x1 - x0, 30, STEEL, "navy", 2.2); f.arrow(x0 - 6, y, x0 - 58, y, "orange", 4.4); f.arrow(x1 + 6, y, x1 + 58, y, "orange", 4.4); f.t(b.cx, y, "鋼材", 18, "navy", True); f.t(b.cx, 122, "E ＝ 205,000 N/mm^2", 18, "navy", True); f.t(b.cx, 252, "ひずみ度 ε ＝ 0.0005", 20, "navy", True); f.t(b.cx, 290, "応力度 σ は何 N/mm^2 か？", 19, "red", True); f.t(b.cx, 214, "引っ張られて、少し伸びている", 16, "slate"); F.append(f)


def f13():
    f = Fig("yng13_kaitou", 424, "（1）70,000 N/mm^2　（2）102.5 N/mm^2 です。", "（2）は、鋼材の直線の上で、ひずみ度 0.0005 のときの高さを読むことと同じです。")
    a, b = f.panels(["（1）1,000 倍する", "（2）直線の上で読む"], ["t", "t"])
    f.rect(a.x0 + 90, 104, 268, 50, "#eef3f8", "navy", 2, 6); f.t(a.x0 + 224, 129, "70 GPa", 22, "navy", True); f.arrow(a.x0 + 224, 162, a.x0 + 224, 226, "teal", 4.4); f.t(a.x0 + 240, 194, "×1,000", 20, "teald", True, "l"); f.rect(a.x0 + 90, 234, 268, 50, F_T, "teal", 2, 6); f.t(a.x0 + 224, 259, "70,000 N/mm^2", 22, "teald", True); f.t(a.x0 + 224, 312, "1 GPa ＝ 1,000 N/mm^2", 17, "slate")
    P = axes(f, b.x0 + 92, 304, 300, 180, "ひずみ度 ε", "応力度 σ〔N/mm^2〕", (0, 0.001), (0, 205), xt=[(0.0005, "0.0005")], yt=[(102.5, "102.5")]); f.curve([P(0, 0), P(0.00096, 0.00096 * ES)], "navy", 3.6); q = P(0.0005, 102.5); f.line(P(0, 0)[0], q[1], *q, "red", 2, "6 5"); f.line(*q, q[0], P(0, 0)[1], "red", 2, "6 5"); f.circle(*q, 6, "red", None); f.t(q[0] + 14, q[1] + 22, "205,000 × 0.0005", 16.5, "red", True, "l"); f.t(q[0] + 14, q[1] + 46, "＝ 102.5", 16.5, "red", True, "l"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
