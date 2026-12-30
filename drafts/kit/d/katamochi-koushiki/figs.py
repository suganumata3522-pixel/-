# -*- coding: utf-8 -*-
"""片持ち梁の公式 — 図版"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from kb import person
from mech import Beam
F = []
EI = 205000 * 1840e4                      # N・mm²（H-200×100×5.5×8）
EIm = EI * 1e-9                           # kN・m²（N・mm² → kN・m²）


def cb(L, loads, ei=1.0): return Beam(L, [(0, "fix")], loads, EI=ei).solve()     # 左が固定端、右が自由端


def f01():
    f = Fig("ktk01_erabu", 640, "載っている荷重の形を見つけて、対応する公式を選びます。", "赤い図は曲げモーメント図（M図）です。下向きの荷重なら、付け根の M が最大になります。")
    f.bottom = 554
    hs = [["先端に集中荷重", "途中に集中荷重", "等分布荷重"], ["三角形（付け根で最大）", "三角形（先端で最大）", "先端にモーメント荷重"]]
    bs = [[cb(2, [("P", 2, 6, "P")]), cb(2, [("P", 1.1, 6, "P")]), cb(2, [("w", 0, 2, 6, "w")])],
          [cb(2, [("tri", 0, 2, 6, 0, "w_0")]), cb(2, [("tri", 0, 2, 0, 6, "w_0")]), cb(2, [("M", 2, -6)])]]
    es = [[("PL", "直線"), ("Pa", "直線、荷重の先は 0"), ("\\frac{wL^2}{2}", "放物線")], [("\\frac{w_0L^2}{6}", "3次の曲線"), ("\\frac{w_0L^2}{3}", "3次の曲線"), ("M_0", "どこでも同じ")]]
    for r in (0, 1):
        y0 = r * 282; ps = f.panels(hs[r], ["n"] * 3, y=y0, bottom=y0 + 270, size=19, hh=44)
        for i, p in enumerate(ps):
            b = bs[r][i]; X0, X1 = p.x0 + 46, p.x1 - 46; y = y0 + 122; f.beam_load(b, X0, X1, y, P_len=34, w_h=28, sup_s=0.8)
            if r == 0 and i == 1: f.dim(X0, X0 + (X1 - X0) * 0.55, y + 20, "a", size=16)
            if r == 1 and i == 2: f.t(X1, y - 38, "M_0", 18, "orange", True)
            f.beam_diag(b, X0, X1, y0 + 214, 40, "M", labels=None, name=False)
            e, s = es[r][i]; f.eq(p.x0 + 46, y0 + 243, e, 20, "red", "l"); f.t(p.x1 - 20, y0 + 243, s, 16, "slate", a="r")
    F.append(f)


def f02():
    f = Fig("ktk02_hanryoku", 440, "固定端は、縦・横・回転の3つの動きを1か所で止めます。", "緑の矢印が反力です。真下に押す荷重だけなら、横の反力 H は 0 になります。")
    a, b, c = f.panels(["身近な例：バルコニー", "真下に押す荷重", "斜めの荷重"], ["n", "t", "t"], [1, 1.02, 1.08])
    # バルコニーの断面
    y = 232; xw = a.x0 + 70; f.rect(xw, 92, 24, 236, CONC2, "navy", 2); f.rect(a.x0 + 12, y, 58, 17, CONC, "navy", 2); f.rect(xw + 24, y, 160, 17, CONC, "navy", 2)
    f.line(xw + 180, y, xw + 180, y - 44, "slate", 3); person(f, xw + 140, y, 78); f.t(a.x0 + 34, y - 20, "室内", 16, "slate")
    f.leader(xw + 74, 296, xw + 25, y + 18, "teal"); f.t(xw + 78, 302, "付け根＝固定端", 17, "teald", True, a="l"); f.t(xw + 165, y + 36, "先端＝自由端", 17, "teald", True)
    y = 196
    for p, sl in ((b, 0), (c, 1)):
        X0, X1 = p.x0 + 98, p.x1 - 46; f.beam(X0, X1, y); f.support("fix", X0, y, side="l")
        f.react(X0, y + 31, "V ＝ 6 kN", 34); f.moment(X0 - 34, y - 56, 19, cw=False, c="teal"); f.t(X0 - 88, y - 92, "モーメント反力 12 kN・m", 16.5, "teald", True, a="l")
        f.dim(X0, X1, 316, "2 m", ext=304 if sl else 304)
        if sl:
            q = 9.5; f.arrow(X1 - 8 * q, y - 6 * q - 4, X1 - 3, y - 7, "orange", 4.6); f.arrow(X1 - 8 * q, y - 6 * q - 4, X1, y - 6 * q - 4, "slate", 2, 9, "5 4"); f.arrow(X1, y - 6 * q - 4, X1, y - 8, "slate", 2, 9, "5 4")
            f.t(X1 - 52, y - 24, "10 kN", 17, "orange", True, a="r"); f.t(X1 - 34, y - 6 * q - 16, "横 8 kN", 15.5, "slate"); f.t(X1 + 6, y - 34, "縦", 15.5, "slate", a="l"); f.t(X1 + 6, y - 15, "6 kN", 15.5, "slate", a="l")
            f.arrow(X0 - 14, y, X0 - 58, y, "teal", 4.2, 12); f.t(X0 - 38, y + 22, "H ＝", 16.5, "teal", True); f.t(X0 - 38, y + 42, "8 kN", 16.5, "teal", True)
        else: f.load(X1, y - 3, 44, "6 kN")
    F.append(f)


def f03():
    f = Fig("ktk03_kiru", 424, "先端側を取り出せば、反力を求めなくても M がわかります。", "切る位置を付け根（x ＝ 0）に近づけるほど、腕の長さ L − x が伸びて M は大きくなります。")
    a, b = f.panels(["付け根から x のところで切る", "先端側だけを取り出す"], ["n", "t"])
    y = 158; X0, X1 = a.x0 + 62, a.x1 - 52; X = lambda v: X0 + (X1 - X0) * v
    f.load(X1, y - 3, 46, "P"); f.beam(X0, X1, y); f.support("fix", X0, y, side="l"); f.line(X(.42), 104, X(.42), 204, "red", 2.6, "7 5"); f.t(X(.42), 90, "ここで切る", 17, "red", True)
    f.dim(X0, X(.42), 230, "x", ext=214); f.dim(X(.42), X1, 230, "L − x", ext=214); f.dim(X0, X1, 262, "L", ext=240)
    f.t(X0, 300, "固定端", 17, "teald", True); f.t(X1, 300, "自由端", 17, "teald", True)
    X1 = b.x1 - 66; Xc = X1 - (a.x1 - 52 - a.x0 - 62) * .58
    f.load(X1, y - 3, 46, "P"); f.beam(Xc, X1, y); f.line(Xc - 2, y - 30, Xc - 2, y + 30, "red", 2.4, "6 4"); f.arrow(Xc - 16, y + 28, Xc - 16, y - 24, "blue", 4.2, 12); f.t(Xc - 16, y + 44, "Q", 20, "blue", True)
    f.moment(Xc - 58, y, 23, cw=False, c="red"); f.t(Xc - 98, y, "M", 20, "red", True); f.t((Xc + X1) / 2, y - 22, "上側が引っ張られる", 15.5, "red"); f.dim(Xc, X1, 230, "腕の長さ L − x", ext=214)
    f.eq(b.cx, 270, "Q = P", 21, "blue"); f.eq(b.cx, 308, "M = P \\times (L - x)", 21, "red"); F.append(f)


def f04():
    f = Fig("ktk04_naze", 428, "分布荷重の M は「荷重の合計 × 付け根から重心までの距離」です。", "太い矢印は、薄い分布荷重を1本にまとめた力（合力）です。三角形の重心は、大きい側に寄ります。")
    ps = f.panels(["等分布荷重", "三角形（付け根で最大）", "三角形（先端で最大）"], ["n"] * 3, size=20)
    for p, (h1, h2, g, tot, arm, e1, e2) in zip(ps, ((40, 40, 1 / 2, "wL", "L/2", "M = wL \\times \\frac{L}{2}", "= \\frac{wL^2}{2}"), (52, 0, 1 / 3, "w_0L/2", "L/3", "M = \\frac{w_0L}{2} \\times \\frac{L}{3}", "= \\frac{w_0L^2}{6}"), (0, 52, 2 / 3, "w_0L/2", "2L/3", "M = \\frac{w_0L}{2} \\times \\frac{2L}{3}", "= \\frac{w_0L^2}{3}"))):
        X0, X1 = p.x0 + 44, p.x1 - 34; y = 176; X = lambda v: X0 + (X1 - X0) * v; f.udl(X0, X1, y - 3.5, h1, c="#e3b894", h2=h2, w=1.8); f.beam(X0, X1, y); f.support("fix", X0, y, side="l", s=0.9)
        f.load(X(g), y - 3, 66, "合計 " + tot, w=6); f.dim(X0, X(g), 224, arm, ext=212); f.dim(X0, X1, 252, "L", ext=234)
        f.eq(p.cx - 36, 300, e1, 20, "navy"); f.eq(p.cx + 92, 300, e2, 20, "red")
    F.append(f)


def two(f, bs, heads, tones, qs, ms, dims, qlab, mlab, notes):
    ps = f.panels(heads, tones)
    for p, b, ql, ml, nt in zip(ps, bs, qlab, mlab, notes):
        X0, X1 = p.x0 + 84, p.x1 - 50; r = f.beam_load(b, X0, X1, 136, P_len=40, w_h=30); f.dim(X0, X1, 190, dims, ext=178)
        f.beam_diag(b, X0, X1, 284, 1, "Q", labels=ql, scale=qs); f.beam_diag(b, X0, X1, 398, 1, "M", labels=ml, scale=ms); f.t(p.cx + 16, 306, nt[0], 16, "blue"); f.t(p.cx + 16, 420, nt[1], 16, "red")


def f05():
    f = Fig("ktk05_rei12", 520, "付け根の M はどちらも 12 kN・m ですが、Q と M図の形が違います。", "Q図は＋を上に、M図は引っ張られる側（上側）に描いています。")
    two(f, [cb(2, [("P", 2, 6, "6 kN")]), cb(2, [("w", 0, 2, 6, "6 kN/m")])], ["例題1　先端に 6 kN", "例題2　等分布 6 kN/m"], ["n", "t"], 5, 5.2, "2 m",
        [[(0, "6 kN", 12, -14)], [(0, "12 kN", 14, -10)]], [[(0, "12 kN・m", 14, -6)], [(0, "12 kN・m", 14, -6)]], [("Q はどこでも 6 kN", "M図は直線"), ("Q は先端で 0", "M図は放物線")]); F.append(f)


def f06():
    f = Fig("ktk06_kasane", 486, "荷重が2つなら、別々に求めて同じ位置どうしで足します。", "付け根の M は 8 ＋ 6 ＝ 14 kN・m、付け根の Q は 4 ＋ 6 ＝ 10 kN です。")
    ps = f.panels(["先端の 4 kN だけ", "途中の 6 kN だけ", "両方いっしょ"], ["n", "n", "t"], gap=40, divider=False)
    bs = [cb(2, [("P", 2, 4, "4 kN")]), cb(2, [("P", 1, 6, "6 kN")]), cb(2, [("P", 2, 4, "4 kN"), ("P", 1, 6, "6 kN")])]
    ql = [[(0, "4 kN", 12, -14)], [(0, "6 kN", 12, -14)], [(0, "10 kN", 12, -14), (1.55, "4 kN", 0, -14)]]
    ml = [[(0, "8 kN・m", 14, -8)], [(0, "6 kN・m", 14, -8)], [(0, "14 kN・m", 14, -8), (1, "4 kN・m", 34, -6)]]
    for k, (p, b) in enumerate(zip(ps, bs)):
        X0, X1 = p.x0 + 50, p.x1 - 24; X = lambda v: X0 + (X1 - X0) * v / 2; f.beam_load(b, X0, X1, 134, P_len=38, sup_s=0.85)
        if k: f.dim(X0, X(1), 176, "1 m", ext=164)
        if k != 1: f.dim(X0, X(2), 200 if k else 176, "2 m", ext=(188 if k else 164))
        f.beam_diag(b, X0, X1, 278, 1, "Q", labels=ql[k], scale=4.4, name=False, signs=False); f.beam_diag(b, X0, X1, 382, 1, "M", labels=ml[k], scale=4.2, name=False); f.t(X0 - 8, 278, "Q図", 16.5, "blue", True, a="r"); f.t(X0 - 8, 382, "M図", 16.5, "red", True, a="r")
    for i, s in ((0, "＋"), (1, "＝")): f.t((ps[i].x1 + ps[i + 1].x0) / 2, 134, s, 28, "navy", True)
    F.append(f)


def f07():
    f = Fig("ktk07_tawami", 446, "付け根の M が同じ 12 kN・m でも、先端のたわみは同じになりません。", "H-200×100×5.5×8、長さ 2 m の場合。たわみ δ と傾き θ は、見やすいように大きく描いています。")
    ps = f.panels(["例題1　先端に 6 kN", "例題2　等分布 6 kN/m"]); sc = 15.0
    for p, b, e, r, k in zip(ps, (cb(2, [("P", 2, 6, "6 kN")], EIm), cb(2, [("w", 0, 2, 6, "6 kN/m")], EIm)), ("\\delta = \\frac{PL^3}{3EI}", "\\delta = \\frac{wL^4}{8EI}"), ("約 4.2 mm", "約 3.2 mm"), (2 / 3, 3 / 4)):
        X0, X1 = p.x0 + 64, p.x1 - 84; y = 150; d = -b.at("v", 2) * 1000; f.beam_load(b, X0, X1, y, P_len=40, w_h=32); f.beam_defl(b, X0, X1, y + 3, d * sc)
        xt = X1 - (X1 - X0) * k; f.line(xt, y + 3, X1, y + 3 + d * sc, "slate", 1.8, "4 4"); th = math.degrees(math.atan2(d * sc, X1 - xt)); n = 12; R = 74
        f.curve([(xt + R * math.cos(math.radians(th * i / n)), y + 3 + R * math.sin(math.radians(th * i / n))) for i in range(n + 1)], "slate", 2); f.t(xt + 66, y + 47, "θ", 19, "slate", True); hm = math.radians(th / 2); f.leader(xt + 68, y + 36, xt + R * math.cos(hm), y + 3 + R * math.sin(hm))
        f.vdim(X1 + 16, y + 3, y + 3 + d * sc, "δ", "orange", 20, ext=X1 + 3); f.t(X0 + 4, y + 66, "破線：たわみ曲線", 15.5, "orange", a="l"); f.t(X0 + 4, y + 90, "点線：先端の傾き", 15.5, "slate", a="l")
        f.eq(p.cx - 66, 310, e, 22); f.t(p.cx + 82, 310, r, 22, "orange", True)
    F.append(f)


def f08():
    f = Fig("ktk08_tochuu", 510, "荷重より先は曲がらず、傾いたまままっすぐ下がります。", "先端のたわみ 約1.33 mm ＝ 荷重の位置の 約0.53 mm ＋ 傾きで下がる 約0.80 mm")
    f.panels("途中（付け根から 1 m）に 6 kN が載るとき", ["n"])
    b = cb(2, [("P", 1, 6, "6 kN")], EIm); X0, X1 = 170, 690; r = f.beam_load(b, X0, X1, 134, P_len=40); X = r["X"]; f.dim(X0, X(1), 182, "a ＝ 1 m", ext=170); f.dim(X(1), X1, 182, "L − a ＝ 1 m", ext=170)
    f.line(X(1), 194, X(1), 416, "slate", 1.3, "5 5"); f.beam_diag(b, X0, X1, 256, 36, "M", labels=[(0, "6 kN・m", 14, -6)]); f.t(X(1.5), 236, "曲げ M ＝ 0", 17, "red", True)
    y, sc = 318, 66; Y = lambda x: y - b.at("v", x) * 1000 * sc; f.t(X0 - 16, y, "たわみ", 18, "orange", True, a="r"); f.line(X0, y, X1, y, "navy", 2)
    pts = [(X(x), Y(x)) for x in [i / 40 for i in range(41)]]; f.curve(pts, "orange", 4); f.line(X(1), Y(1), X(2), Y(2), "teal", 4); f.circle(X(1), Y(1), 5, "navy", None)
    f.t(X(.45), y + 40, "ここは曲がる", 17, "orange", True); f.t(X(1) + 14, y + 90, "ここはまっすぐ", 17, "teald", True, a="l")
    f.line(X(1), Y(1), X1 + 12, Y(1), "slate", 1.3, "4 4"); f.vdim(X1 + 16, y, Y(1), "約0.53 mm", size=16.5, ext=X1 + 3); f.vdim(X1 + 16, Y(1), Y(2), "約0.80 mm", size=16.5, ext=X1 + 3); f.t(X1 + 25, Y(2) + 2, "θ ×（L − a）", 16, "teald", a="l"); F.append(f)


def f09():
    f = Fig("ktk09_nagasa", 408, "長さが1.5倍になると、曲げよりたわみのほうが大きく増えます。", "荷重（P または w）と断面が同じとき。1倍は、どちらも長さ L のときの値です。")
    for p, fl, c, vs in zip(f.panels(["付け根の曲げモーメント", "先端のたわみ"]), (F_M, "#fbe3cf"), ("red", "orange"), ((1.5, 1.5 ** 2), (1.5 ** 3, 1.5 ** 4))):
        base = 276; f.line(p.x0 + 30, base, p.x1 - 30, base, "slate", 2)
        for i, (v, s, lb, nt) in enumerate(((1, "1倍", "長さ L", ""), (vs[0], "1.5倍" if c == "red" else "約3.4倍", "長さ 1.5L", "先端に集中荷重"), (vs[1], "約2.3倍" if c == "red" else "約5.1倍", "長さ 1.5L", "等分布荷重"))):
            h = v * 32; x = p.x0 + 88 + i * 142; f.rect(x - 32, base - h, 64, h, fl if i else HEAD_N, c if i else "slate", 2); f.t(x, base - h - 15, s, 18, c if i else "navy", True); f.t(x, base + 17, lb, 16, "navy", True); f.t(x, base + 38, nt, 15.5, "slate")
    F.append(f)


def f10():
    f = Fig("ktk10_tanjun", 486, "同じ荷重 w・長さ L・断面なら、片持ち梁の M は4倍、たわみは9.6倍です。", "左右の図は、曲げモーメントもたわみも同じ縮尺で描いています。")
    ps = f.panels(["片持ち梁", "単純梁"], ["r", "t"]); w = 6
    for p, b, m, dl, k in zip(ps, (cb(2, [("w", 0, 2, w, "w")]), Beam(2, [(0, "pin"), (2, "roller")], [("w", 0, 2, w, "w")]).solve()), ("\\frac{wL^2}{2}", "\\frac{wL^2}{8}"), ("\\frac{wL^4}{8EI}", "\\frac{5wL^4}{384EI}"), (0, 1)):
        X0, X1 = p.x0 + 92, p.x1 - 74; f.beam_load(b, X0, X1, 124, w_h=28); f.t(X0 - 14, 250, "M図", 18, "red", True, a="r"); f.beam_diag(b, X0, X1, 250, 1, "M", labels=None, name=False, scale=68 / 12)
        f.t(X0 - 14, 312, "たわみ", 18, "orange", True, a="r"); f.line(X0, 312, X1, 312, "slate", 1.4); d = max(-v for v in b.v); f.beam_defl(b, X0, X1, 312, d * 70 / 12)
        if k: f.eq(p.cx + 9, 218, "M = " + m, 20, "red"); f.eq(p.cx + 9, 356, "\\delta = " + dl, 20, "orange")
        else: f.eq(X0 + 136, 192, "M = " + m, 20, "red", "l"); f.eq(X0 + 18, 368, "\\delta = " + dl, 20, "orange", "l")
    F.append(f)


def f11():
    f = Fig("ktk11_tsukene", 424, "付け根が少しでも回ると、先端の下がりは「回転角 × 長さ」だけ増えます。", "例題1の梁が仮に 1/1000（rad）回るとすると、下がりは約4.2 mm から約6.2 mm になります。")
    a, b = f.panels(["公式の前提：付け根は回らない", "実際：付け根もわずかに回る"], ["n", "r"]); bm = cb(2, [("P", 2, 6, "6 kN")], EIm); sc = 15; d = -bm.at("v", 2) * 1000
    for p, ph in ((a, 0), (b, 2.0)):
        X0, X1 = p.x0 + 62, p.x1 - 108; y = 156; X = lambda v: X0 + (X1 - X0) * v / 2
        f.load(X1, y - 3, 40, "6 kN"); f.beam(X0, X1, y, 6, "navy" if not ph else "#b4c1cd"); f.support("fix", X0, y, side="l")
        if ph: f.line(X0, y, X1, y + ph * sc, "slate", 2, "4 4"); f.t(X(1.3), y + 12 + 26 * 1.3 / 2 - 28, "", 15)
        f.curve([(X(x), y + 3 * (not ph) + (-v * 1000 + ph * x / 2) * sc) for x, v in zip(bm.x, bm.v)], "orange", 3.2, "8 6")
        if ph:
            f.vdim(X1 + 14, y, y + ph * sc, "2.0 mm", size=16, ext=X1 + 3); f.vdim(X1 + 14, y + ph * sc, y + (ph + d) * sc, "約4.2 mm", "orange", 16, ext=X1 + 3)
            f.moment(X0, y, 44, cw=True, c="red", span=54, start=-62); f.t(X0 + 58, y - 38, "少し回る", 16, "red", True, a="l"); f.t(p.cx, 296, "0.001 × 2,000 mm ＝ 2.0 mm 増える", 17.5, "red", True)
        else: f.vdim(X1 + 14, y + 3, y + 3 + d * sc, "約4.2 mm", "orange", 16, ext=X1 + 3); f.t(p.cx, 296, "曲がりの分だけ下がる", 17.5, "navy", True)
        f.t(X0 + 4, y + 74, "破線：下がったあとの形", 15.5, "orange", a="l")
        if ph: f.t(X0 + 4, y + 98, "点線：付け根の回転の分", 15.5, "slate", a="l")
    F.append(f)


def f12():
    f = Fig("ktk12_machigai", 470, "M図の側・腕の長さ・単位の3つを、計算の最後に見直します。")
    ps = f.panels(["M図を描く側", "途中の荷重の腕の長さ", "たわみの単位"]); b = cb(2, [("P", 2, 6)]); c = cb(2, [("P", 1, 6)])
    for p in ps: f.cross(p.x0 + 18, 86, 7); f.check(p.x0 + 18, 252, 9); f.line(p.x0 + 6, 228, p.x1 - 6, 228, "line", 1.3)
    p = ps[0]; X0, X1 = p.x0 + 56, p.x1 - 40; f.load(X1, 118, 28); f.beam(X0, X1, 122, 5); f.support("fix", X0, 122, side="l", s=.8); f.poly([(X0, 122), (X0, 164), (X1, 122)], F_M, "red", 2.4); f.beam(X0, X1, 122, 5); f.t(p.cx, 204, "下側に描いてしまう", 16, "slate")
    y = 322; f.beam_diag(b, X0, X1, y, 42, "M", labels=None, name=False); f.beam(X0, X1, y, 5); f.support("fix", X0, y, side="l", s=.8); f.load(X1, y - 4, 28); f.t(p.cx, 384, "引っ張られる上側に描く", 16.5, "teald", True)
    p = ps[1]; X0, X1 = p.x0 + 56, p.x1 - 40
    for y, ok in ((134, 0), (306, 1)):
        xm = (X0 + X1) / 2; f.load(xm, y - 3, 30, "6 kN", size=16.5); f.beam(X0, X1, y, 5); f.support("fix", X0, y, side="l", s=.8); f.dim(X0, xm if ok else X1, y + 34, "1 m" if ok else "2 m", c="teal" if ok else "red", ext=y + 24); f.t(p.cx, y + (78 if ok else 70), "6 × 1 ＝ 6 kN・m" if ok else "6 × 2 ＝ 12 と計算する", 16.5 if ok else 16, "teald" if ok else "slate", ok == 1)
    p = ps[2]; f.t(p.cx, 116, "kN・m・cm^4 のまま代入", 16, "red", True); f.eq(p.cx, 160, "\\frac{6 \\times 2^3}{3 \\times 205000 \\times 1840}", 20, "navy"); f.t(p.cx, 204, "単位が混ざり、mm にならない", 16, "slate")
    f.t(p.cx + 10, 276, "N と mm にそろえて代入", 16, "teald", True); f.eq(p.cx, 326, "\\frac{6000 \\times 2000^3}{3 \\times 205000 \\times 1840 \\times 10^4}", 20, "navy"); f.t(p.cx, 384, "約 4.2 mm になる", 16.5, "teald", True); F.append(f)


def f13():
    f = Fig("ktk13_kaitou", 520, "（1）は M ＝ 12 kN・m、Q ＝ 8 kN。（2）は M ＝ 9 kN・m、Q ＝ 12 kN です。", "どちらも付け根の値です。M図は上側に描きます。")
    two(f, [cb(1.5, [("P", 1.5, 8, "8 kN")]), cb(1.5, [("w", 0, 1.5, 8, "8 kN/m")])], ["解答（1）先端に 8 kN", "解答（2）等分布 8 kN/m"], ["t", "t"], 5, 5.2, "1.5 m",
        [[(0, "8 kN", 12, -14)], [(0, "12 kN", 14, -10)]], [[(0, "12 kN・m", 14, -6)], [(0, "9 kN・m", 14, -6)]], [("Q は一定", "8 × 1.5 ＝ 12"), ("8 × 1.5 ＝ 12", "12 × 0.75 ＝ 9")]); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
