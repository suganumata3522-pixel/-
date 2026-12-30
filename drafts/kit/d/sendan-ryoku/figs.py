# -*- coding: utf-8 -*-
"""せん断力 — 図版"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from kb import *
from mech import Beam
SS = lambda L: [(0, "pin"), (L, "roller")]
B1 = Beam(8, SS(8), [("P", 3, 40, "40 kN")]).solve()          # 例題1
B2 = Beam(6, SS(6), [("w", 0, 6, 10, "w = 10 kN/m")]).solve() # 例題2
B3 = Beam(6, SS(6), [("P", 2, 24, "24 kN")]).solve()          # 練習問題
BC = Beam(4, [(0, "fix")], [("P", 4, 10, "P")]).solve()       # 片持ち梁（先端に集中荷重）
F = []


def pair(f, cx, y, w, h, d, up_left=True, fill=CONC, arrows=True, L=44):
    """切り口でずれた2つの部分。up_left=True で左が上・右が下。戻り値=左右の部分の上端y"""
    s = 1 if up_left else -1; yl, yr = y - h / 2 - d * s, y - h / 2 + d * s
    f.rect(cx - w, yl, w - 1.5, h, fill, "navy", 2); f.rect(cx + 1.5, yr, w - 1.5, h, fill, "navy", 2)
    if arrows:
        xa, xb = cx - w * 0.5, cx + w * 0.5
        if up_left: f.arrow(xa, yl + h + 8 + L, xa, yl + h + 8, "blue", 4.4); f.arrow(xb, yr - 8 - L, xb, yr - 8, "blue", 4.4)
        else: f.arrow(xa, yl - 8 - L, xa, yl - 8, "blue", 4.4); f.arrow(xb, yr + h + 8 + L, xb, yr + h + 8, "blue", 4.4)
    return yl, yr


def element(f, cx, cy, s, plus=True, c="blue", rot=True):
    """小さな四角。plus=True で左の面が上向き・右の面が下向き（時計回り）"""
    h = s / 2; f.rect(cx - h, cy - h, s, s, CONC, "navy", 2.2); k = 1 if plus else -1
    f.arrow(cx - h - 11, cy + h * k, cx - h - 11, cy - h * k, c, 4.2, 12); f.arrow(cx + h + 11, cy - h * k, cx + h + 11, cy + h * k, c, 4.2, 12)
    if rot: f.moment(cx, cy, s * 0.27, cw=plus, c="orange", w=3.2)


def f01():
    f = Fig("sdr01_toha", 404, "せん断力とは、切り口をはさみのようにずらそうとする一対の力です。", "力の向きは、部材の長さ方向の中心線（材軸）と直角です。")
    a, b, c = f.panels(["はさみで紙を切る", "切れる所を拡大すると", "梁の切り口でも同じ"], ["n", "n", "t"])
    # はさみ（横から見る）
    px, py = a.x0 + 168, 186; f.rect(a.x0 + 14, py - 2.5, 112, 5, "#fff8e6", "#8a6a3a", 1.4)
    f.poly([(px + 6, py - 9), (px + 6, py + 5), (px - 104, py - 38), (px - 100, py - 45)], STEEL, "navy", 1.8); f.poly([(px + 6, py + 9), (px + 6, py - 5), (px - 104, py + 38), (px - 100, py + 45)], STEEL, "navy", 1.8)
    for s in (-1, 1): f.line(px + 4, py, px + 58, py + s * 24, "navy", 7, cap="round"); f.ellipse(px + 86, py + s * 34, 30, 19, "none", "navy", 6)
    f.circle(px, py, 5, "white", "navy", 2)
    f.arrow(px - 74, py - 88, px - 74, py - 44, "blue", 4.4); f.arrow(px - 74, py + 88, px - 74, py + 44, "blue", 4.4)
    f.t(a.x0 + 26, py + 20, "紙", 16, "#8a6a3a", True); f.t(a.cx, 298, "2枚の刃が、上下から押す", 16, "slate", maxw=a.w - 8)
    # 拡大
    x, y = b.cx, 186
    f.rect(b.x0 + 20, y - 17, x - b.x0 - 21, 18, "#fff8e6", "#8a6a3a", 1.8); f.rect(x + 1, y - 1, b.x1 - 21 - x, 18, "#fff8e6", "#8a6a3a", 1.8)
    f.poly([(x + 1, y - 2), (x + 1, y - 60), (x + 34, y - 60), (x + 34, y - 18)], STEEL, "navy", 2); f.poly([(x - 1, y + 2), (x - 1, y + 60), (x - 34, y + 60), (x - 34, y + 18)], STEEL, "navy", 2)
    f.arrow(x + 54, y - 58, x + 54, y - 8, "blue", 4.4); f.arrow(x - 54, y + 58, x - 54, y + 8, "blue", 4.4); f.t(x + 68, y - 42, "刃が押す", 16, "blue", True, "l"); f.t(x - 68, y + 44, "刃が押す", 16, "blue", True, "r")
    f.t(b.cx, 298, "紙の左右が、上下にずれて切れる", 16, "slate", maxw=b.w - 8)
    # 梁
    pair(f, c.cx, y, 92, 44, 11, True, L=38); f.line(c.x0 + 6, y, c.x1 - 6, y, "red", 1.8, "9 4 2 4"); f.t(c.x1 - 24, y - 15, "材軸", 15.5, "red", True)
    f.t(c.cx - 58, y + 58, "上へ", 16, "blue", True, "r"); f.t(c.cx + 60, y - 58, "下へ", 16, "blue", True, "l")
    f.t(c.cx, 298, "切り口の左右が、逆向きにずれようとする", 16, "slate", maxw=c.w - 4); f.t(c.cx, 92, "矢印は、ずれようとする向き", 15, "slate"); F.append(f)


def f02():
    f = Fig("sdr02_chigai", 440, "Q は切り口全体の力、τ（タウ）は1 mm^2 あたりの力です。", "τ は切り口の平均の値です。単位を見れば、どちらの話か見分けられます。")
    a, b = f.panels(["せん断力 Q〔kN〕", "せん断応力度 τ〔N/mm^2〕"], ["n", "t"])
    w, h, y0 = 76, 190, 92
    x0 = a.cx - 70; f.rect(x0, y0, w, h, CONC, "navy", 2.4); f.arrow(x0 + w / 2, y0 + 44, x0 + w / 2, y0 + h - 40, "blue", 9, 24)
    f.vdim(x0 - 16, y0, y0 + h, "250 mm", side="l", ext=x0 - 4); f.dim(x0, x0 + w, y0 + h + 18, "100 mm", ext=y0 + h + 4)
    f.t(x0 + w + 18, y0 + 70, "切り口全体で", 17, "slate", a="l"); f.t(x0 + w + 18, y0 + 102, "Q ＝ 25 kN", 21, "blue", True, "l")
    x0 = b.x0 + 34; f.rect(x0, y0, w, h, CONC, "navy", 2.4)
    for i in range(3):
        for j in range(6): X, Y = x0 + 15 + i * 23, y0 + 10 + j * 30; f.arrow(X, Y, X, Y + 20, "blue", 2.4, 8)
    q = 58; X, Y = x0 + w + 62, y0 + 12; f.rect(X, Y, q, q, F_Q, "blue", 2.2); f.arrow(X + q / 2, Y + 10, X + q / 2, Y + q - 8, "blue", 4.4, 12)
    f.rect(x0 + 32, y0 + 38, 12, 12, "none", "red", 1.8); f.line(x0 + 44, y0 + 38, X - 2, Y, "red", 1.2, "4 3"); f.line(x0 + 44, y0 + 50, X - 2, Y + q, "red", 1.2, "4 3")
    f.t(X + q + 14, Y + 14, "1 mm 角あたり", 16.5, "slate", a="l"); f.t(X + q + 14, Y + 44, "平均 1 N", 20, "blue", True, "l")
    f.eq(X - 26, y0 + 122, "\\tau = \\frac{Q}{A} = \\frac{25000}{100 \\times 250}", 20, "navy", "l"); f.eq(X - 26, y0 + 178, "\\tau = 1.0\\,N/mm^2", 20, "blue", "l"); F.append(f)


def f03():
    f = Fig("sdr03_fugou", 432, "左の面が上向き、右の面が下向きなら、せん断力は＋です。", "どちらの面の力も、小さな四角を時計回りに回そうとします。逆の組なら−です。")
    for p, plus in zip(f.panels(["＋（プラス）のせん断力", "−（マイナス）のせん断力"], ["t", "n"]), (True, False)):
        x1, x2, y = p.x0 + 100, p.x0 + 322, 180; f.t(x1, 84, "小さな四角で見ると", 16, "slate"); f.t(x2, 84, "切り口の左右で見ると", 16, "slate"); element(f, x1, y, 84, plus)
        f.t(x1, 268, "時計回り" if plus else "反時計回り", 18, "orange", True); f.t(x1, 298, "左の面は上、右の面は下" if plus else "左の面は下、右の面は上", 15, "slate")
        pair(f, x2, y, 82, 46, 10, plus, L=34)
        f.t(x2, 268, "左が上へ、右が下へ" if plus else "左が下へ、右が上へ", 18, "blue", True); f.t(x1, 326, "矢印は、面に働く力", 15, "slate"); f.t(x2, 298, "矢印は、ずれようとする向き", 15, "slate")
    F.append(f)


def f04():
    f = Fig("sdr04_kiru", 536, "梁を仮に切り、片側にある縦の力を足し引きすると、せん断力になります。", "図の Q は＋の向きで描いています。切り口の曲げモーメントは、図では省いています。")
    for k, (p, xc) in enumerate(zip(f.panels(["荷重より左で切る", "荷重より右で切る"], ["n", "t"]), (1.5, 5.4))):
        X0, X1, y = p.x0 + 52, p.x1 - 52, 156; r = f.beam_load(B1, X0, X1, y, react="num", P_len=34, react_L=24); X = r["X"]
        f.t(X0 - 24, y, "A", 18, "navy", True); f.t(X1 + 24, y, "B", 18, "navy", True); f.line(X(xc), y - 42, X(xc), y + 52, "red", 2.4, "7 5"); f.t(X(xc), y - 55, "切る", 16, "red", True); f.dim(X(0), X(3), y + 104, "3 m", ext=y + 96); f.dim(X(3), X(8), y + 104, "5 m", ext=y + 96)
        y = 352; f.t(p.x0 + 8, y - 54, "左側だけ", 16, "slate", a="l"); f.beam(X0, X(xc), y); f.react(X0, y - 1, "25 kN", 30)
        if k: f.load(X(3), y - 3, 34, "40 kN")
        f.line(X(xc) + 1, y - 24, X(xc) + 1, y + 24, "red", 2.2, "6 4"); f.arrow(X(xc) + 16, y - 20, X(xc) + 16, y + 28, "blue", 4.6); f.t(X(xc) + 34, y + 6, "Q", 20, "blue", True); f.t(X(xc) + 48, y + 7, "切り口に働く力", 15, "blue", a="l")
        f.eq(p.cx + 20, y + 78, "Q = 25\\,kN" if not k else "Q = 25 - 40 = -15\\,kN", 21, "blue")
    F.append(f)


def f05():
    f = Fig("sdr05_yomikata", 476, "せん断力図（Q図）の形は、荷重の種類で決まります。", "この記事では、Q図の＋を上に描きます。")
    a, b = f.panels(["集中荷重：水平な線と段差", "等分布荷重：斜めの直線"], ["n", "n"])
    X0, X1 = a.x0 + 62, a.x1 - 46; r = f.beam_load(B1, X0, X1, 144, P_len=36); X = r["X"]; g = f.beam_diag(B1, X0, X1, 268, 1, "Q", scale=1.9, labels=[(0, "25 kN", 34, -15), (8, "−15 kN", -32, 16)]); Y = g["Y"]
    f.vdim(X(3) + 22, Y(25), Y(-15), "", "red", 17); f.line(X(3) + 2, Y(25), X(3) + 28, Y(25), "red", 1.2); f.t(X(3) + 34, Y(13), "段差 40 kN", 17, "red", True, "l")
    f.t(a.cx, 364, "荷重がない区間は水平、荷重の位置で段差", 16, "slate", maxw=a.w - 6)
    X0, X1 = b.x0 + 62, b.x1 - 46; r = f.beam_load(B2, X0, X1, 144, w_h=30); X = r["X"]; g = f.beam_diag(B2, X0, X1, 268, 1, "Q", scale=1.9, labels=[(0, "30 kN", 18, -12), (6, "−30 kN", -20, 14)]); Y = g["Y"]
    f.line(X(1), Y(20), X(2), Y(20), "red", 2); f.line(X(2), Y(20), X(2), Y(10), "red", 2); f.t(X(1.9), Y(20) - 13, "1 m 進むと", 15.5, "red", True, "l"); f.t(X(2) + 34, Y(15) + 1, "10 kN 下がる", 15.5, "red", True, "l")
    f.t(b.cx, 364, "傾きは w と同じ（1 m あたり 10 kN）", 16, "slate", maxw=b.w - 6); F.append(f)


def f06():
    f = Fig("sdr06_menseki", 568, "Q図の面積が、その区間で増えた曲げモーメントになります。", "＋の面積だけ増え、−の面積だけ減ります。面積の単位は、kN × m ＝ kN・m です。")
    a, b = f.panels(["例題1：集中荷重", "例題2：等分布荷重"], ["n", "n"])
    for p, bm, xm in ((a, B1, 3), (b, B2, 3)):
        X0, X1 = p.x0 + 62, p.x1 - 40; r = f.beam_load(bm, X0, X1, 128, P_len=30, w_h=26); X = r["X"]
        f.dim(X(0), X(3), 184, "3 m", ext=174); f.dim(X(3), X(bm.L), 184, f"{bm.L - 3:g} m", ext=174)
        g = f.beam_diag(bm, X0, X1, 270, 1, "Q", scale=1.7, signs=False, labels=[(0, "25 kN", 28, -14), (8, "−15 kN", -28, 15)] if bm is B1 else [(0, "30 kN", 18, -12), (6, "−30 kN", -20, 14)]); Y = g["Y"]
        m = f.beam_diag(bm, X0, X1, 368, 1, "M", scale=0.95, labels=None); f.line(X(xm), 134, X(xm), 368, "slate", 1.2, "5 5")
        if bm is B1: f.t(X(1.5), Y(12.5), "面積 ＋75", 17, "blue", True); f.t(X(5.5), Y(-7.5), "面積 −75", 16, "blue", True); f.t(X(3), 368 + 75 * 0.95 + 18, "25 × 3 ＝ 75 kN・m", 17, "red", True)
        else: f.t(X(0.86), Y(9), "＋45", 17, "blue", True); f.t(X(5.14), Y(-9), "−45", 17, "blue", True); f.t(X(3), 368 + 45 * 0.95 + 18, "1/2 × 3 × 30 ＝ 45 kN・m", 17, "red", True)
    F.append(f)


def f07():
    f = Fig("sdr07_naze", 456, "せん断力がつくる回転の分だけ、曲げモーメントが増えます。", "だから、M図の傾き（1 m あたりの増え方）が Q の値になります。")
    a, b, c = f.panels(["① 短い区間を切り出す", "② 回転のつり合い", "③ M図では（例題1）"], ["n", "n", "t"], [1.12, 1, 1])
    x, y, w, h = a.cx, 186, 84, 92; f.rect(x - w / 2, y - h / 2, w, h, CONC, "navy", 2.4)
    f.arrow(x - w / 2 - 13, y + 32, x - w / 2 - 13, y - 32, "blue", 4.6); f.arrow(x + w / 2 + 13, y - 32, x + w / 2 + 13, y + 32, "blue", 4.6); f.t(x - w / 2 - 13, y - 50, "Q", 19, "blue", True); f.t(x + w / 2 + 13, y + 50, "Q", 19, "blue", True)
    f.moment(x - w / 2 - 54, y, 24, True, c="red"); f.moment(x + w / 2 + 54, y, 24, False, c="red"); f.t(x - w / 2 - 56, y + 46, "M", 19, "red", True); f.t(x + w / 2 + 56, y - 46, "M ＋ ΔM", 18, "red", True)
    f.dim(x - w / 2, x + w / 2, y + h / 2 + 24, "Δx", ext=y + h / 2 + 6); f.t(a.cx, 302, "時計回り：M と Q の組", 16, "slate"); f.t(a.cx, 328, "反時計回り：M ＋ ΔM", 16, "slate")
    f.t(b.cx, 96, "時計回り ＝ 反時計回り", 17, "slate"); f.eq(b.cx, 134, "M + Q \\times Δx = M + ΔM", 19); f.arrow(b.cx, 154, b.cx, 180, "slate", 3, 10)
    f.t(b.cx, 200, "両辺から M を引く", 16, "slate"); f.eq(b.cx, 232, "Q \\times Δx = ΔM", 20); f.arrow(b.cx, 252, b.cx, 278, "slate", 3, 10); f.t(b.cx, 298, "Δx で割る", 16, "slate"); f.eq(b.cx, 336, "\\frac{ΔM}{Δx} = Q", 22, "red")
    # 例題1の左側だけのM図（計算値）
    X0, X1 = c.x0 + 40, c.x1 - 74; X = lambda v: X0 + (X1 - X0) * v / 3; Y = lambda m: 126 + m * 2.3; xs = [0, 1, 2, 3]
    pts = [(X(v), Y(B1.at("M", v))) for v in xs]; f.poly([(X0, 126)] + pts + [(X1, 126)], F_M, None); f.curve(pts, "red", 2.8); f.line(X0, 126, X1, 126, "navy", 5); f.line(X1, 126, X1, Y(75), "red", 1.6)
    for v in xs: f.line(X(v), 118, X(v), 126, "slate", 1.4); f.t(X(v), 104, f"{v} m" if v else "A", 15.5, "slate")
    for v in (0, 1, 2): f.line(X(v + 1), Y(25 * v), X(v + 1), Y(25 * (v + 1)), "blue", 2.4, "5 3")
    for v in (0, 1): f.line(X(v + 1), Y(25 * (v + 1)), X(v + 2), Y(25 * (v + 1)), "slate", 1.2, "4 4")
    for v in (0, 1, 2): f.t(X1 + 12 if v == 2 else X(v + 1) + 10, Y(25 * v + (12 if v < 2 else 12.5)), "＋25", 16, "blue", True, "l")
    f.t(X1 + 10, Y(75), "75", 17, "red", True, "l"); f.t(c.cx, 328, "1 m ごとに 25 kN・m 増える", 16, "slate", maxw=c.w - 6); f.t(c.cx, 354, "Q ＝ 25 kN と同じ", 17, "blue", True); F.append(f)


def f08():
    f = Fig("sdr08_saidai", 476, "下向きの荷重を受ける単純梁では、Q の符号が変わる所で M が最大です。", "先端に荷重を受ける片持ち梁では Q の符号が変わらず、M の大きさは固定端で最大です。")
    L = 6; bs = [Beam(L, SS(L), [("P", 2, 30, "P")]).solve(), Beam(L, SS(L), [("w", 0, 6, 10, "w")]).solve(), BC]
    for i, (p, b, xm) in enumerate(zip(f.panels(["単純梁・集中荷重", "単純梁・等分布荷重", "片持ち梁・先端荷重"], ["n", "n", "o"]), bs, (2, 3, 0))):
        X0, X1 = p.x0 + 56, p.x1 - 30; r = f.beam_load(b, X0, X1, 128, P_len=30, w_h=26, sup_s=0.85); X = r["X"]; f.beam_diag(b, X0, X1, 222, 32, "Q", labels=None)
        ym = 294 if i < 2 else 330; f.beam_diag(b, X0, X1, ym, 40, "M", labels=None)
        if i < 2: f.line(X(xm), 133, X(xm), ym + 38, "slate", 1.2, "5 5"); f.circle(X(xm), ym + 40, 5, "red", None)
        else: f.circle(X(0), ym - 40, 5, "red", None); f.t(X(0) + 12, ym - 52, "−PL", 17, "red", True, "l"); f.t(X(b.L) + 14, ym, "0", 17, "red", True)
        f.t(p.cx, 370, ["荷重の位置で最大", "Q ＝ 0 の中央で最大", "大きさは固定端で最大"][i], 17.5, "red", True)
    F.append(f)


def f09():
    f = Fig("sdr09_hosonaga", 432, "短くて背の高い梁ほど、せん断の影響が大きくなります。", "長方形断面の単純梁に、等分布荷重が載る場合。倍率は L ÷ h で求められます。")
    k = 6000 / 310
    for p, L, h in zip(f.panels(["細長い梁（L ÷ h ＝ 25）", "短くて背の高い梁（L ÷ h ＝ 5）"], ["n", "o"]), (6000, 3000), (240, 600)):
        w, hh = L / k, h / k; y = 160; x0 = p.x1 - w - 16 if L == 6000 else p.cx - w / 2 + 30; f.rect(x0, y - hh, w, hh, WOOD, "#8a6a3a", 1.8)
        f.udl(x0, x0 + w, y - hh, 22, "w", size=17); f.support("pin", x0, y + 1, s=0.8); f.support("roller", x0 + w, y + 1, s=0.8); xd = x0 - 26; s = f"h ＝ {h} mm"
        if L == 3000: f.vdim(xd, y - hh, y, s, side="l", ext=x0 - 4)
        else:  # 高さが小さいので、寸法の矢印を外側から当てる
            for yy, k2 in ((y - hh, -1), (y, 1)): f.line(x0 - 4, yy, xd - 5, yy, "slate", 1.1, op=0.7); f.arrow(xd, yy + 17 * k2, xd, yy, "slate", 1.6, 8)
            f.t(xd - 9, y - hh / 2, s, 16, "slate", a="r")
        f.dim(x0, x0 + w, y + 50, f"L ＝ {L} mm", ext=y + 36)
        n = L / h; u = 10.6; bx = p.x0 + 84; f.t(p.x0 + 8, 240, "最大の応力度どうしを比べると", 15.5, "slate", a="l")
        f.t(bx - 8, 274, "曲げ", 16.5, "red", True, "r"); f.rect(bx, 262, n * u, 24, F_M, "red", 2); f.t(bx + n * u + 10, 274, f"{n:g}倍", 18, "red", True, "l")
        f.t(bx - 8, 316, "せん断", 16.5, "blue", True, "r"); f.rect(bx, 304, u, 24, F_Q, "blue", 2); f.t(bx + u + 10, 316, "1", 18, "blue", True, "l")
    F.append(f)


def f10():
    f = Fig("sdr10_tatemono", 398, "せん断力を受け止める部分は、材料と部位によって違います。", "梁では、せん断力が大きくなりやすい支点の近くや端の接合部をとくに確かめます。")
    ps = f.panels(["鉄筋コンクリート梁", "H形鋼の梁", "木の梁", "梁の端の接合部"], ["n"] * 4, gap=16, size=18.5); y0, y1 = 112, 214
    p = ps[0]; f.rect(p.x0 + 12, 84, 44, 158, CONC2, "navy", 2); f.rect(p.x0 + 56, y0, p.w - 64, y1 - y0, CONC, "navy", 2); f.line(p.x0 + 24, y0 + 14, p.x1 - 12, y0 + 14, "navy", 4); f.line(p.x0 + 24, y1 - 14, p.x1 - 12, y1 - 14, "navy", 4)
    for i in range(6): x = p.x0 + 72 + i * 24; f.line(x, y0 + 9, x, y1 - 9, "teal", 3.4)
    f.poly([(p.x0 + 64, y1 - 4), (p.x0 + 84, y1 - 28), (p.x0 + 104, y1 - 44), (p.x0 + 128, y0 + 22), (p.x0 + 144, y0 + 4)], "none", "red", 2.6, closed=False)
    p = ps[1]; H, B = 130, 88; f.hsec(p.cx, 163, H, B, 9, 13); f.rect(p.cx - 4.5, 163 - H / 2 + 13, 9, H - 26, "teal", None); f.leader(p.cx + 34, 163, p.cx + 6, 163, "teal"); f.t(p.cx + 40, 163, "ウェブ", 16.5, "teald", True, "l")
    p = ps[2]; f.rect(p.x0 + 14, y0 + 16, p.w - 22, 62, WOOD, "#8a6a3a", 2); f.rect(p.x0 + 20, y0 + 79, 44, 52, "#dfc79c", "#8a6a3a", 2)
    f.poly([(p.x0 + 14, y0 + 48), (p.x0 + 50, y0 + 46), (p.x0 + 84, y0 + 49), (p.x0 + 122, y0 + 47)], "none", "red", 3.2, closed=False); f.leader(p.cx + 34, y1 + 10, p.x0 + 100, y0 + 49, "red"); f.t(p.cx + 36, y1 + 24, "水平な割れ", 16, "red", True)
    p = ps[3]; x = p.cx - 8; f.rect(p.x0 + 16, 88, 34, 150, CONC2, "navy", 2); f.rect(p.x0 + 50, 122, 66, 84, "#c9d6e2", "slate", 2); f.rect(p.x0 + 74, 108, p.w - 82, 112, "none", "navy", 2.4); f.line(p.x0 + 74, 113, p.x1 - 8, 113, "navy", 9); f.line(p.x0 + 74, 215, p.x1 - 8, 215, "navy", 9)
    for y in (140, 164, 188): f.circle(p.x0 + 96, y, 6, "teal", None)
    f.arrow(p.x0 + 62, 262, p.x0 + 62, 226, "blue", 4.2, 12); f.arrow(p.x1 - 48, 140, p.x1 - 48, 188, "blue", 4.2, 12)
    for p, s, u in zip(ps, ("コンクリートとあばら筋", "ウェブ（縦の板）", "木の断面そのもの", "ボルト"), ("2つで分担して受け止める", "中央の板が受け持つ", "支点の近くの割れに注意", "板どうしのずれを防ぐ")):
        f.t(p.cx, 278, s, 18, "teald", True, maxw=p.w - 6); f.t(p.cx, 303, u, 15.5, "slate", maxw=p.w - 4)
    F.append(f)


def f11():
    f = Fig("sdr11_machigai", 470, "符号の向き・段差の読み方・単位の3つを、最後に見直します。")
    ps = f.panels(["符号の向き", "Q図の段差", "Q と τ の単位"])
    for p in ps: f.cross(p.x0 + 18, 86, 7); f.check(p.x0 + 18, 256, 9); f.line(p.x0 + 6, 234, p.x1 - 6, 234, "line", 1.3)
    p = ps[0]; element(f, p.cx, 138, 66, False); f.t(p.cx, 210, "反時計回りの組を＋とする", 16, "slate"); element(f, p.cx, 312, 66, True); f.t(p.cx, 384, "時計回りの組を＋とする", 16.5, "teald", True)
    p = ps[1]; X0, X1 = p.x0 + 44, p.x1 - 34
    for y, ok in ((146, 0), (318, 1)):
        g = f.beam_diag(B1, X0, X1, y, 1, "Q", labels=None, name=False, signs=False, scale=1.6); X, Y = g["X"], g["Y"]; c = "teal" if ok else "red"
        f.vdim(X(3) + 16, Y(25), Y(-15) if ok else Y(0), "", c); f.line(X(3) + 1, Y(25), X(3) + 22, Y(25), c, 1.2); f.t(X(3) + 28, Y(14), "段差 40 kN" if ok else "段差 25 kN", 16.5, "teald" if ok else "red", True, "l"); f.t(X(1.5), Y(12.5), "25", 16, "blue", True); f.t(X(6), Y(-7.5), "−15", 16, "blue", True)
    f.t(p.cx, 210, "上の部分だけを読む", 16, "slate"); f.t(p.cx, 384, "＋から−まで：25 ＋ 15 ＝ 40", 16.5, "teald", True, maxw=p.w - 4)
    p = ps[2]
    for y, ok in ((88, 0), (260, 1)):
        x = p.x0 + 48; f.rect(x, y, 42, 104, CONC, "navy", 2.2); f.arrow(x + 21, y + 20, x + 21, y + 86, "blue", 6, 17)
        if ok: f.t(x + 58, y + 18, "Q ＝ 25 kN", 17, "blue", True, "l"); f.t(x + 58, y + 50, "25000 ÷ 25000", 16, "slate", a="l"); f.t(x + 58, y + 82, "平均 τ ＝ 1.0 N/mm^2", 17, "teald", True, "l")
        else: f.t(x + 58, y + 34, "Q ＝ 25 kN を", 16.5, "slate", a="l"); f.t(x + 58, y + 64, "25 N/mm^2 とみる", 17, "red", True, "l")
    f.t(p.cx, 210, "力と応力度を同じに扱う", 16, "slate"); f.t(p.cx, 384, "面積で割って応力度にする", 16.5, "teald", True); F.append(f)


def f12():
    f = Fig("sdr12_mondai", 296); f.panels("練習問題：反力・Q図・最大の曲げモーメントを求めよう", ["o"], bottom=296)
    r = f.beam_load(B3, 210, 730, 142, react={0: "R_A", 6: "R_B"}, react_L=26, P_len=40); X = r["X"]; f.t(182, 142, "A", 19, "navy", True); f.t(758, 142, "B", 19, "navy", True); f.dim(X(0), X(2), 268, "2 m", ext=256); f.dim(X(2), X(6), 268, "4 m", ext=256); F.append(f)


def f13():
    f = Fig("sdr13_kaitou", 536, "Q は ＋16 kN と −8 kN、最大の曲げモーメントは 32 kN・m です。", "Q図の面積 16 × 2 ＝ 32 が、荷重の位置の曲げモーメントと一致します。")
    X0, X1 = 200, 740; r = f.beam_load(B3, X0, X1, 80, react="num", P_len=38, react_L=26); X = r["X"]; f.line(X(2), 92, X(2), 358, "slate", 1.3, "5 5")
    f.dim(X(0), X(2), 188, "2 m", ext=178); f.dim(X(2), X(6), 188, "4 m", ext=178)
    g = f.beam_diag(B3, X0, X1, 276, 42, "Q", signs=False, labels=[(0, "16 kN", 34, -16), (6, "−8 kN", -30, 16)]); f.beam_diag(B3, X0, X1, 358, 54, "M"); f.t(X0 - 22, 80, "A", 19, "navy", True); f.t(X1 + 22, 80, "B", 19, "navy", True)
    f.t(X(1), g["Y"](8), "面積 ＋32 kN・m", 17, "blue", True); f.t(X(4), g["Y"](-4), "面積 −32 kN・m", 15.5, "blue", True); f.t(X1 + 34, 276, "段差は 24 kN", 16, "blue", a="l"); f.t(X1 + 34, 368, "16 × 2 ＝ 32", 16, "red", a="l"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13):
    fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
