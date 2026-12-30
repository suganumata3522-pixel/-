# -*- coding: utf-8 -*-
"""GL・FL・SL — 図版。高さは mm から縮尺で計算して描く（S は px/mm）"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *
F = []


class Fig(Fig):
    """数式の = と × の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("×", "\\,×\\,").replace("=", "\\,=\\,"), *a, **k)


# 色の約束：GL=灰青 FL=緑 SL=オレンジ ／ 天端=緑 下端=青 ／ 仕上げ=木の色 コンクリート=灰
cGL, cFL, cSL, cBT = "slate", "teal", "orange", "blue"; ORD = "#b24d0c"
FIN, SLB, MORT = "#f0dcb2", CONC2, "#e9e0d2"
# 標準の例の寸法〔mm〕（本文・check.py と共通）
GF, KAI, SHI, SLAB, FUT, CH, BM_D, FG_D = 300, 3000, 60, 200, 340, 2400, 500, 1000


def wave(f, x, y0, y1, c="slate", a=6, o=7):
    """材がまだ続いていることを示す省略線（縦）"""
    m = (y0 + y1) / 2; f.curve([(x, y0 - o), (x, m - 9), (x - a, m - 4), (x + a, m + 4), (x, m + 9), (x, y1 + o)], c, 1.5)


def band(f, x0, x1, y0, y1, fill, c="navy", sw=1.8):
    """左右へ続いている材（上下の線だけを描く）"""
    f.rect(x0, y0, x1 - x0, y1 - y0, fill); f.line(x0, y0, x1, y0, c, sw); f.line(x0, y1, x1, y1, c, sw)


def mark(f, x, y, label, c="teal", side="r", size=16.5):
    """面の上に直接置く高さの印。▽の先が (x,y)"""
    f.poly([(x, y - 1), (x - 7, y - 13), (x + 7, y - 13)], "white", c, 1.8, join="miter"); f.t(x + (13 if side == "r" else -13), y - 12, label, size, c, True, "l" if side == "r" else "r")


def vtiny(f, x, y1, y2, label=None, c="slate", side="r", size=16, L=17, dy=0):
    """せまいすき間の寸法。外側から矢印ではさむ"""
    f.arrow(x, y1 - L, x, y1, c, 1.6, 8); f.arrow(x, y2 + L, x, y2, c, 1.6, 8); f.line(x, y1, x, y2, c, 1.6)
    if label: f.t(x + (10 if side == "r" else -10), (y1 + y2) / 2 + dy, label, size, c, True, "l" if side == "r" else "r")


def f01():
    f = Fig("gfl01_toha", 524, "GL は地面、FL は仕上がった床の面、SL はスラブの上面の高さです。", "階高は床から上の階の床まで、CH（天井高）は床から天井まで。床の仕上げは厚めに描いています。")
    a, b = f.panels(["建物を縦に切って、横から見た図（断面図）", "丸の所を拡大"], ["n", "t"], [1.7, 1])
    s = 0.044; ox, yG = 152, 366; X = lambda m: ox + s * m; Y = lambda h: yG - s * h; sp = 6000; c = 250; SL1 = GF - SHI; FL2 = GF + KAI; SL2 = FL2 - SHI; RS = FL2 + KAI
    f.rect(88, yG, 356, 66, SOIL); [f.rect(X(x - 750), Y(SL1 - FG_D), 1500 * s, 400 * s, SLB, "navy", 1.6) for x in (0, sp)]; f.rect(X(-c), Y(SL1), s * (sp + 2 * c), s * FG_D, CONC, "navy", 1.6)
    for y0, y1 in ((SL1, SL2 - BM_D), (SL2, RS - BM_D)): [f.rect(X(x - c), Y(y1), 2 * c * s, s * (y1 - y0), SLB, "navy", 1.6) for x in (0, sp)]
    for t in (SL2, RS): f.rect(X(-c), Y(t), s * (sp + 2 * c), s * BM_D, CONC, "navy", 1.6); f.rect(X(-c), Y(t), s * (sp + 2 * c), s * SLAB, SLB, "navy", 1.6)
    f.rect(X(-c), Y(SL1), s * (sp + 2 * c), s * SLAB, SLB, "navy", 1.6)
    for t in (GF, FL2): f.rect(X(c), Y(t), s * (sp - 2 * c), 5, FIN, ORD, 1); f.line(X(c), Y(t + CH), X(sp - c), Y(t + CH), "slate", 1.6)
    f.line(88, yG, X(-c), yG, "slate", 3); f.line(X(sp + c), yG, 444, yG, "slate", 3); level(f, 88, yG, "GL", 42, "l", cGL)
    for h, n in ((GF, "1FL"), (FL2, "2FL")): level(f, X(sp + c) + 2, Y(h), n, 98, "r", cFL)
    f.vdim(466, Y(FL2), Y(GF), "階高"); f.vdim(222, Y(GF + CH), Y(GF), "CH（天井高）"); person(f, 366, Y(GF) - 1, 1700 * s); person(f, 208, Y(FL2) - 1, 1700 * s)
    f.t(190, Y(GF + 1250), "1階", 16, "slate"); f.t(292, Y(FL2 + 1900), "2階", 16, "slate"); f.circle(300, Y(FL2) + 3, 15, "none", "teal", 2.6); f.line(300, Y(FL2) - 12, 300, Y(FL2) - 26, "teal", 1.8); f.t(302, Y(FL2) - 37, "右で拡大", 15.5, "teald", True)
    k = 0.5; y = 168; x0, x1 = b.x0 + 40, b.x0 + 210; band(f, x0, x1, y + SHI * k, y + (SHI + SLAB) * k, SLB); band(f, x0, x1, y, y + SHI * k, FIN); wave(f, x0, y, y + 130); wave(f, x1, y, y + 130)
    level(f, x1 + 6, y, "2FL", 66, "r", cFL); level(f, x1 + 6, y + SHI * k, "2SL", 66, "r", cSL); f.t((x0 + x1) / 2, y + 68, "スラブ", 18, "navy", True); f.t((x0 + x1) / 2, y + 94, "コンクリートの床の板", 15, "slate")
    f.leader(x0 + 85, y - 42, x0 + 85, y + 15); f.t(x0 + 85, y - 54, "床の仕上げ（下地と床材）", 16.5, ORD, True); f.t(b.cx, 344, "2FL ＝ 仕上がった床の面", 17, "teald", True); f.t(b.cx, 374, "2SL ＝ スラブの上面", 17, ORD, True); F.append(f)


def f02():
    f = Fig("gfl02_kakikata", 444, "高さは「基準の面 ± 差」で書きます。単位は mm です。", "左と中央は、床のまわりを拡大した図です。右は、階の高さ全体を縮めて描いています。")
    a, b, c = f.panels(["＋ は、基準より上", "− は、基準より下", "基準で数字が変わる"], ["n", "n", "t"]); k = 0.4
    yG = 276; yF = yG - GF * k; x = a.x0 + 150; f.t(a.cx, 90, "1FL ＝ GL＋300", 21, "navy", True)
    f.rect(a.x0 + 10, yG, 140, 52, SOIL); band(f, x, x + 126, yF + (SHI + SLAB) * k, yG + 52, CONC); f.rect(x, yG + 50, 126, 6, "white"); band(f, x, x + 126, yF + SHI * k, yF + (SHI + SLAB) * k, SLB); band(f, x, x + 126, yF, yF + SHI * k, FIN); f.line(x, yF, x, yG + 50, "navy", 1.8); wave(f, x + 126, yF, yG + 42)
    f.line(a.x0 + 10, yG, x, yG, "slate", 3); mark(f, a.x0 + 26, yG, "GL", cGL); mark(f, x + 34, yF, "1FL", cFL); f.vdim(a.x0 + 122, yF, yG, "300", side="l", ext=x - 3); f.t(a.cx, 346, "地面より 300 mm 上", 16.5, "teald", True)
    y = 166; x0, x1 = b.x0 + 20, b.x0 + 170; f.t(b.cx, 90, "2SL ＝ 2FL−60", 21, "navy", True); band(f, x0, x1, y + SHI * k, y + (SHI + SLAB) * k, SLB); band(f, x0, x1, y, y + SHI * k, FIN); wave(f, x0, y, y + 104); wave(f, x1, y, y + 104)
    f.line(x1 + 8, y, x1 + 72, y, cFL, 1.6); f.line(x1 + 8, y + SHI * k, x1 + 72, y + SHI * k, cSL, 1.6); mark(f, x0 + 40, y, "2FL", cFL); vtiny(f, x1 + 24, y, y + SHI * k, "60"); f.t(x1 + 79, y + SHI * k + 1, "2SL", 16.5, ORD, True, "l")
    f.t((x0 + x1) / 2, y + 64, "スラブ", 17, "navy", True); f.t(b.cx, 346, "2階の床より 60 mm 下", 16.5, ORD, True)
    k = 0.054; yG = 336; Y = lambda h: yG - h * k; f.t(c.cx, 86, "2FL ＝ 1FL＋3,000", 19, "navy", True); f.t(c.cx + 0, 114, "2FL ＝ GL＋3,300", 19, "navy", True); xl = c.x0 + 74; f.rect(c.x0 + 10, yG, c.w - 20, 14, SOIL); f.line(c.x0 + 10, yG, c.x1 - 10, yG, "slate", 3)
    for h in (GF, GF + KAI): f.rect(xl, Y(h - SHI), 82, SLAB * k, SLB, "navy", 1.6); f.rect(xl, Y(h) - 1, 82, 4.5, FIN, ORD, 1)
    for u in (6, 66): f.rect(xl + u, Y(GF + KAI - SHI - SLAB), 10, (KAI - SLAB) * k, SLB, "navy", 1.6)
    f.t(xl - 12, Y(GF + KAI), "2FL", 16.5, cFL, True, "r"); f.t(xl - 12, Y(GF) - 6, "1FL", 16.5, cFL, True, "r"); f.t(xl + 131, Y(0) - 13, "GL", 16.5, cGL, True)
    f.vdim(xl + 98, Y(GF + KAI), Y(GF), "3,000", ext=xl + 85); f.vdim(xl + 164, Y(GF + KAI), Y(0), "3,300", ext=xl + 85); F.append(f)


def f03():
    f = Fig("gfl03_shiage", 420, "FL と SL の差は、スラブの上に載る「床の仕上げ」の厚さです。", "厚さの割合は実際の比で描いています。下地45 mm、床材15 mm の例です。")
    a, b = f.panels(["① スラブをつくったとき", "② 床を仕上げたとき"], ["n", "t"]); k = 0.55; ys = 190
    for p in (a, b):
        x0, x1 = p.x0 + 44, p.x0 + 300; band(f, x0, x1, ys, ys + SLAB * k, SLB); f.t((x0 + x1) / 2, ys + 58, "スラブ 200 mm", 17, "navy", True)
        if p is b: band(f, x0, x1, ys - 45 * k, ys, MORT, sw=1.4); band(f, x0, x1, ys - 60 * k, ys - 45 * k, FIN, sw=1.4)
        wave(f, x0, ys - (60 * k if p is b else 0), ys + 110); wave(f, x1, ys - (60 * k if p is b else 0), ys + 110); level(f, x1 + 6, ys, "SL", 88, "r", cSL)
    x = a.x0 + 150; f.poly([(x - 44, ys - 2), (x + 44, ys - 2), (x + 30, ys - 9), (x - 30, ys - 9)], "#cbd6e2", "navy", 1.8); f.path(f"M {x} {ys - 9} V {ys - 26} H {x + 34}", "navy", 3); f.rect(x + 14, ys - 33, 40, 13, "#c79a55", "navy", 1.6, rx=5)
    f.t(x + 22, ys - 66, "コンクリートの表面をならす", 16.5, "slate"); f.t(a.cx, 326, "SL は、骨組をつくるときの基準", 17, ORD, True)
    x0, x1 = b.x0 + 44, b.x0 + 300; level(f, x1 + 6, ys - 60 * k, "FL", 88, "r", cFL); f.leader(x0 + 60, ys - 74, x0 + 60, ys - 52 * k); f.t(x0 + 60, ys - 86, "床材 15", 16.5, ORD, True); f.leader(x0 + 168, ys - 74, x0 + 168, ys - 22 * k); f.t(x0 + 168, ys - 86, "下地 45", 16.5, ORD, True)
    f.vdim(x1 + 34, ys - 60 * k, ys, "60"); f.t(b.cx, 326, "FL は、人が歩く面の高さ", 17, "teald", True); F.append(f)


def f04():
    f = Fig("gfl04_dansa", 436, "FL をそろえるには、仕上げが厚い部屋のスラブを下げておきます。", "SL の差は 160 − 60 ＝ 100 mm。仕上げの厚さは、説明のための例です。")
    f.panels("居室と浴室で、床の高さ（FL）をそろえる", ["n"]); k = 0.42; y = 164; xL, xM, xR = 150, 470, 790; d1, d2 = SHI * k, 160 * k; t = SLAB * k
    f.rect(xL, y, xM - xL, d1, FIN); f.rect(xM, y, xR - xM, d2, MORT); f.rect(xM, y, xR - xM, 9, "#cfe3ee", "navy", 1.2)
    f.poly([(xL, y + d1), (xM, y + d1), (xM, y + d2), (xR, y + d2), (xR, y + d2 + t), (xM - t, y + d2 + t), (xM - t, y + d1 + t), (xL, y + d1 + t)], SLB); f.curve([(xL, y + d1), (xM, y + d1), (xM, y + d2), (xR, y + d2)], "orange", 3.4); f.curve([(xL, y + d1 + t), (xM - t, y + d1 + t), (xM - t, y + d2 + t), (xR, y + d2 + t)], "navy", 1.8)
    f.rect(xM - 21, 78, 42, y - 78, "#f4f7fa", "navy", 1.8); f.line(xL, y, xR, y, "teal", 3.4); wave(f, xL, y, y + d1 + t); wave(f, xR, y, y + d2 + t)
    f.t(300, 108, "居室", 19, "navy", True); f.t(640, 108, "浴室", 19, "navy", True); f.t(xM + 28, 90, "壁", 15.5, "slate", a="l")
    for s, x, q in (("l", xL - 6, d1), ("r", xR + 6, d2)): level(f, x, y, "FL", 78, s, cFL); level(f, x, y + q, "SL", 78, s, cSL)
    f.vdim(250, y, y + d1, "仕上げ 60"); f.vdim(600, y + 9, y + d2, "仕上げ 160"); f.line(xM - 66, y + d2, xM - 2, y + d2, "slate", 1.2, "4 3"); f.vdim(xM - 58, y + d1, y + d2, "段差 100", side="l", c="red"); f.t(640, y + d2 + 46, "スラブを下げる", 17, "navy", True); f.t(270, y + d1 + 42, "スラブ", 17, "navy", True); F.append(f)


def f05():
    f = Fig("gfl05_tenba", 452, "天端（てんば）は物のいちばん上の面、下端（したば）はいちばん下の面です。", "緑の線が天端、青の線が下端です。3つとも同じ縮尺で描いています。")
    a, b, c = f.panels(["鉄筋コンクリートの梁", "鉄骨の梁", "木造の家の基礎"], ["n", "n", "n"]); k = 0.24
    hi = lambda x0, x1, y, col: f.line(x0, y, x1, y, col, 6)
    X, y = a.cx, 124; w, D, t = 400 * k, 700 * k, SLAB * k; f.poly([(X - 128, y), (X + 128, y), (X + 128, y + t), (X + w / 2, y + t), (X + w / 2, y + D), (X - w / 2, y + D), (X - w / 2, y + t), (X - 128, y + t)], SLB, "navy", 2); f.rect(X - w / 2 + 9, y + 10, w - 18, D - 20, "none", "slate", 1.6)
    for i in range(4): f.circle(X - 32 + 64 * i / 3, y + 17, 5, "navy", None)
    for i in range(3): f.circle(X - 32 + 32 * i, y + D - 17, 5, "navy", None)
    hi(X - w / 2, X + w / 2, y, "teal"); hi(X - w / 2, X + w / 2, y + D, "blue"); f.t(X, y - 22, "梁天端 ＝ SL", 18, "teald", True); f.t(X, y + D + 24, "梁下端", 18, "blue", True)
    f.leader(X - 74, y + 84, X - 32, y + 18); f.t(X - 78, y + 92, "上端筋", 16.5, "navy", True, "r"); f.leader(X - 74, y + D - 28, X - 33, y + D - 17); f.t(X - 78, y + D - 28, "下端筋", 16.5, "navy", True, "r")
    X, y0 = b.cx, 124; t = 150 * k; y = y0 + t; D = 400 * k; band(f, X - 124, X + 124, y0, y, SLB); wave(f, X - 124, y0, y); wave(f, X + 124, y0, y); xb = X - 62; f.hsec(xb, y + D / 2, D, 200 * k, 8 * k + 1, 13 * k + 1); hi(xb - 24, xb + 24, y, "teal"); hi(xb - 24, xb + 24, y + D, "blue")
    f.t(X, y0 - 22, "スラブの上面 ＝ SL", 17.5, ORD, True); f.vdim(X + 40, y0, y, "150"); f.t(xb + 34, y + 20, "梁天端 ＝ SL−150", 17, "teald", True, "l", maxw=146); f.t(xb, y + D + 24, "梁下端", 18, "blue", True)
    X, yG = c.cx - 34, 230; f.rect(c.x0 + 10, yG, c.w - 20, 116, SOIL); f.rect(X - 225 * k, yG + 250 * k, 450 * k, 150 * k, SLB, "navy", 1.8); f.rect(X - 75 * k, yG - 400 * k, 150 * k, 650 * k, SLB, "navy", 1.8); f.line(c.x0 + 10, yG, X - 75 * k, yG, "slate", 3); f.line(X + 75 * k, yG, c.x1 - 10, yG, "slate", 3)
    f.rect(X - 60 * k, yG - 520 * k, 120 * k, 120 * k, WOOD, "navy", 1.8); hi(X - 75 * k, X + 75 * k, yG - 400 * k, "teal"); hi(X - 225 * k, X + 225 * k, yG + 400 * k, "blue"); f.t(X + 30, yG - 400 * k, "基礎天端", 18, "teald", True, "l"); f.t(X + 66, yG + 400 * k, "基礎下端", 18, "blue", True, "l"); f.t(X - 24, yG - 460 * k, "土台（木材）", 16, "slate", a="r"); mark(f, c.x1 - 56, yG, "GL", cGL); F.append(f)


def f06():
    f = Fig("gfl06_uchiwake", 482, "階高 3,000 mm の中に、天井高・天井ふところ・スラブ・仕上げが入ります。", "梁や配管は、天井とスラブのあいだの「天井ふところ」に納めます。寸法は実際の比で描いています。")
    a, b = f.panels(["階高と天井高の取り方", "天井から上の 600 mm を拡大"], ["n", "t"], [1, 1.18]); k = 0.09; y1 = 354; Y = lambda h: y1 - h * k; x0, x1 = a.x0 + 118, a.x0 + 292
    for h in (0, KAI): band(f, x0, x1, Y(h - SHI), Y(h - SHI - SLAB), SLB, sw=1.5); f.rect(x0, Y(h), x1 - x0, SHI * k, FIN, ORD, 1)
    f.line(x0, Y(CH), x1, Y(CH), "slate", 2.4); person(f, x0 + 116, Y(0) - 1, 1700 * k); f.hsec(x0 + 34, Y(CH + FUT) + 150 * k, 300 * k, 150 * k, 1.6, 2, sw=1.4)
    f.vdim(x0 - 22, Y(KAI), Y(0), "", ext=x0 - 3); f.t(x0 - 34, Y(1660), "階高", 18, "teald", True, "r"); f.t(x0 - 34, Y(1390), "3,000", 17, "teald", True, "r"); f.vdim(x1 + 24, Y(CH), Y(0), "", ext=x1 + 3); f.t(x1 + 34, Y(1360), "天井高", 18, "navy", True, "l"); f.t(x1 + 34, Y(1090), "CH 2,400", 17, "navy", True, "l"); f.vdim(x1 + 24, Y(KAI), Y(CH), "600", ext=x1 + 3)
    mark(f, x0 + 18, Y(0), "1FL", cFL); mark(f, x0 + 18, Y(KAI), "2FL", cFL); f.t(x0 + 60, Y(CH) + 14, "天井", 15.5, "slate")
    q = 0.36; y = 104; x0, x1 = b.x0 + 18, b.x0 + 300; ya, yb, yc = y + SHI * q, y + (SHI + SLAB) * q, y + (SHI + SLAB + FUT) * q; band(f, x0, x1, ya, yb, SLB); f.rect(x0, y, x1 - x0, SHI * q, FIN, ORD, 1.2); f.rect(x0, yc, x1 - x0, 5, "#ffffff", "slate", 1.6)
    f.hsec(x0 + 74, yb + 150 * q, 300 * q, 150 * q, 6.5 * q + 1, 9 * q + 1); f.circle(x0 + 206, yb + 60, 75 * q, "#eaf1f6", "slate", 2); f.t(x0 + 206, yb + 60, "配管", 15.5, "slate"); f.t(x0 + 110, yb + 82, "梁", 17, "navy", True, "l"); f.t(x0 + 140, (ya + yb) / 2, "スラブ", 17, "navy", True); f.t(x1 - 6, yc - 12, "天井", 15.5, "slate", a="r")
    X = x1 + 26
    for p0, p1, s1, s2, col in ((y, ya, "仕上げ 60", None, ORD), (ya, yb, "スラブ 200", None, "navy"), (yb, yc, "天井ふところ", "340", "navy")):
        f.vdim(X, p0, p1, "", ext=x1 + 4); f.t(X + 12, (p0 + p1) / 2 - (12 if s2 else 0), s1, 17, col, True, "l"); s2 and f.t(X + 12, (p0 + p1) / 2 + 13, s2, 17, col, True, "l")
    f.t(b.cx, yc + 32, "60 ＋ 200 ＋ 340 ＋ 2,400 ＝ 3,000", 20, "teald", True); F.append(f)


def f07():
    f = Fig("gfl07_ch", 422, "居室の天井高は 2.1 m 以上。部屋の中で高さが違うときは、平均で確かめます。", "建築基準法施行令第21条による決まりです。赤の破線が 2.1 m の高さです。")
    a, b = f.panels(["天井が平らな部屋", "天井が傾いた部屋"], ["n", "n"]); k = 85; y = 312; Y = lambda m: y - m * k
    x0, x1 = a.x0 + 108, a.x0 + 330; f.rect(x0, Y(2.4), x1 - x0, 2.4 * k, "#f7fafc"); f.line(x0, y, x1, y, "navy", 5); f.line(x0, Y(2.4), x1, Y(2.4), "navy", 4); f.line(x0, y, x0, Y(2.4), "navy", 3); f.line(x1, y, x1, Y(2.4), "navy", 3); f.line(x0, Y(2.1), x1 + 16, Y(2.1), "red", 2.2, "8 5"); f.t(x1 + 22, Y(2.1), "2.1 m", 17, "red", True, "l")
    f.vdim(x0 - 24, Y(2.4), y, "", ext=x0 - 3); f.t(x0 - 36, Y(1.35), "CH", 17, "navy", True, "r"); f.t(x0 - 36, Y(1.05), "2.4 m", 17, "navy", True, "r"); person(f, x0 + 150, y - 3, 1.7 * k); f.t(x0 + 70, Y(1.2), "2.4 ＞ 2.1", 18, "teald", True)
    x0, x1 = b.x0 + 92, b.x0 + 352; m = (x0 + x1) / 2; f.poly([(x0, y), (x0, Y(2.0)), (x1, Y(2.6)), (x1, y)], "#f7fafc"); f.line(x0, y, x1, y, "navy", 5); f.line(x0, Y(2.0), x1, Y(2.6), "navy", 4); f.line(x0, y, x0, Y(2.0), "navy", 3); f.line(x1, y, x1, Y(2.6), "navy", 3)
    f.line(x0, Y(2.1), x1, Y(2.1), "red", 2.2, "8 5"); f.vdim(x0 - 22, Y(2.0), y, "2.0 m", side="l", ext=x0 - 3, size=17); f.vdim(x1 + 22, Y(2.6), y, "2.6 m", ext=x1 + 3, size=17)
    f.arrow(m, y - 4, m, Y(2.3) + 3, "teal", 2.6, 10, both=True); f.t(m + 12, Y(1.42), "平均", 18, "teald", True, "l"); f.t(m + 12, Y(1.1), "2.3 m", 19, "teald", True, "l"); person(f, x0 + 60, y - 3, 1.7 * k); F.append(f)


def f08():
    f = Fig("gfl08_keisan", 478, "計算の階高は、梁の中心から中心で取ることがよくあります。", "図面の階高は 3,000 mm、計算では 3,250 mm になる例です。右の丸は、線と線が交わる点です。")
    a, b = f.panels(["図面の階高：床から床", "計算の階高：梁の中心から中心"], ["n", "t"]); k = 0.072; y1 = 308; Y = lambda h: y1 - h * k; W0 = 230; cw = 500 * k / 2; s1, s2 = -SHI, KAI - SHI; c1, c2 = s1 - FG_D / 2, s2 - BM_D / 2
    for p in (a, b):
        g = p is b; x0 = p.x0 + (84 if g else 60); x1 = x0 + W0; o = 0.42 if g else 1; ln = "#9fb3c6" if g else "navy"
        f.rect(x0 - 40, Y(-GF), W0 + 80, 58, SOIL, op=o); f.rect(x0 - cw, Y(s1), W0 + 2 * cw, FG_D * k, CONC, ln, 1.6); [f.rect(x - cw, Y(s2 - BM_D), 2 * cw, (s2 - BM_D - s1) * k, SLB if not g else "#eef2f5", ln, 1.6) for x in (x0, x1)]; f.rect(x0 - cw, Y(s2), W0 + 2 * cw, BM_D * k, CONC, ln, 1.6)
        for h in (0, KAI): f.rect(x0 + (cw if not h else -cw), Y(h), W0 + (-2 * cw if not h else 2 * cw), SHI * k, FIN, "#d9c79a" if g else ORD, 1)
        if not g:
            for h, n in ((0, "1FL"), (KAI, "2FL")): level(f, x1 + cw + 4, Y(h), n, 82, "r", cFL)
            f.vdim(x1 + cw + 26, Y(KAI), Y(0), "", c="teal"); f.t(x1 + cw + 36, Y(1640), "階高", 17, "teald", True, "l"); f.t(x1 + cw + 36, Y(1300), "3,000", 17, "teald", True, "l")
            for h, n in ((c2, "2階の梁の中心"), (c1, "基礎梁の中心")): f.line(x0 - cw - 14, Y(h), x1 + cw + 6, Y(h), "red", 1.8, CHAIN)
            f.t((x0 + x1) / 2, Y(c2) + 32, "2階の梁の中心", 16, "red", True); f.t((x0 + x1) / 2, Y(c1) - 58, "基礎梁の中心", 16, "red", True); f.line((x0 + x1) / 2, Y(c1) - 47, (x0 + x1) / 2, Y(c1) - 2, "red", 1.4)
        else:
            for u, v in (((x0, Y(c1)), (x0, Y(c2))), ((x1, Y(c1)), (x1, Y(c2))), ((x0, Y(c2)), (x1, Y(c2))), ((x0, Y(c1)), (x1, Y(c1)))): f.mem(u, v, 6)
            [f.node(x, Y(h), 6.5) for x in (x0, x1) for h in (c1, c2)]; f.vdim(x1 + cw + 26, Y(c2), Y(c1), "", c="red", ext=x1 + 10); f.t(x1 + cw + 38, Y(1500), "3,250", 19, "red", True, "l"); f.t((x0 + x1) / 2, Y(1640), "部材の中心を", 16, "navy", True); f.t((x0 + x1) / 2, Y(1300), "線で表す", 16, "navy", True)
    F.append(f)


def f09():
    f = Fig("gfl09_gl", 432, "設計GL は計画で決めた高さ、地盤面は周囲の地面の平均の高さです。", "右は、長方形の建物で、地面が一方向に同じ傾きで下がっている例です。")
    a, b = f.panels(["設計GL：計画した地面の高さ", "地盤面：周囲の地面の平均"], ["n", "t"]); s = 36
    yD = 270; xs = [(16, 0.55), (96, 0.45), (170, 0.2), (222, 0.0), (276, -0.22), (330, -0.42), (366, -0.5)]; ex = [(x, yD + s * v) for x, v in xs]
    f.poly(ex + [(366, 340), (16, 340)], SOIL); L = [p for p in ex if p[0] <= 222]; R = [p for p in ex if p[0] >= 222]
    f.poly([(16, yD)] + [(222, yD)] + L[::-1], "#cfeae3"); f.poly([(222, yD), (366, yD)] + R[::-1], "#f6d9cf"); house(f, 118, yD - 1, 5.0 * s, 2.7 * s, 1.5 * s, over=12)
    f.line(16, yD, 366, yD, "teal", 3.4); f.curve(ex, "#8a6a3a", 2.6, "7 5"); level(f, 366, yD, "設計GL", 26, "r", cFL)
    f.t(58, 314, "盛る", 17, "teald", True); f.t(340, 232, "削る", 17, "red", True); f.t(212, 320, "破線：いまの地面", 16.5, "#6d5227", True)
    x0, x1 = b.x0 + 110, b.x0 + 110 + 6 * s; lo = 304; hi = lo - 1.2 * s; mid = lo - 0.6 * s; f.rect(x0, lo - 5.2 * s, 6 * s, 5.2 * s, "#f7f3ea", "navy", 2.2)
    for i in range(3):
        for j in range(2): f.rect(x0 + 22 + 66 * i, lo - 4.7 * s + 78 * j, 40, 34, GLASS, "navy", 1.6)
    f.poly([(b.x0 + 14, lo), (x0, lo), (x1, hi), (b.x1 - 78, hi), (b.x1 - 78, 344), (b.x0 + 14, 344)], SOIL); f.curve([(b.x0 + 14, lo), (x0, lo), (x1, hi), (b.x1 - 78, hi)], "slate", 3); f.line(b.x0 + 76, mid, b.x1 - 74, mid, "teal", 3, "9 5")
    f.vdim(x0 - 22, mid, lo, "0.6 m", side="l", c="teald"); f.line(x1 + 6, lo, b.x1 - 58, lo, "slate", 1.2, "4 3"); f.line(b.x1 - 78, hi, b.x1 - 58, hi, "slate", 1.2); f.vdim(b.x1 - 66, hi, lo, "1.2 m"); f.t((x0 + x1) / 2 + 6, 326, "地盤面 ＝ 平均の高さ（緑の破線）", 16.5, "teald", True); F.append(f)


def f10():
    f = Fig("gfl10_bm", 440, "動かない点を ±0 と決めれば、そこから GL や FL を測れます。", "KBM は工事のあいだだけ使う仮の基準。1FL ＝ KBM＋100＋350 ＝ KBM＋450 です。")
    f.panels("KBM から GL、GL から 1FL へたどる", ["n"]); k = 0.4; y0 = 292; Y = lambda h: y0 - h * k; xb = 520; xe = 742
    f.poly([(20, Y(-110)), (128, Y(-110)), (128, Y(0)), (172, Y(0)), (330, Y(100)), (xb, Y(100)), (xb, 350), (20, 350)], SOIL); f.rect(20, Y(-110), 108, 350 - Y(-110), "#d9dee3"); f.line(20, Y(-110), 128, Y(-110), "slate", 2.4); f.rect(128, Y(0), 44, 350 - Y(0), CONC2, "navy", 2); f.curve([(172, Y(0)), (330, Y(100)), (xb, Y(100))], "slate", 3); f.t(72, Y(-110) - 14, "道路", 16, "slate")
    band(f, xb, xe, Y(450 - SHI - SLAB), 350, CONC); f.rect(xb, 348, xe - xb, 5, "white"); band(f, xb, xe, Y(450 - SHI), Y(450 - SHI - SLAB), SLB); band(f, xb, xe, Y(450), Y(450 - SHI), FIN); f.line(xb, Y(450), xb, 346, "navy", 1.8); wave(f, xe, Y(450), 338)
    f.line(150, y0, 900, y0, "red", 2, "8 5"); f.poly([(150, y0 - 1), (142, y0 - 15), (158, y0 - 15)], "red", "red", 1.6); f.t(150, y0 - 60, "KBM ±0", 19, "red", True); f.t(150, y0 - 34, "動かない縁石の上", 15.5, "slate"); mark(f, 352, Y(100), "GL ＝ KBM＋100", cGL, size=17); mark(f, xb + 24, Y(450), "1FL ＝ GL＋350", cFL, size=17)
    f.line(xb - 2, Y(100), 812, Y(100), "slate", 1.3, "4 3"); f.vdim(796, Y(100), y0, "100", size=17); f.vdim(796, Y(450), Y(100), "350", size=17); f.line(xe + 6, Y(450), 890, Y(450), "teal", 1.3); f.vdim(876, Y(450), y0, "450", size=17, c="red"); f.t((xb + xe) / 2, Y(450 - SHI - SLAB / 2), "1階の床", 17, "navy", True); F.append(f)


R0, RK, RS_, RD, RCH = 200, 3800, 100, 700, 2700       # 例題：1FL, 階高, 仕上げ, 梁せい, CH


def f11():
    f = Fig("gfl11_reidai", 486, "高さをすべて GL からの数字にそろえると、すき間 300 mm が求まります。", "左の図の薄いオレンジの帯が、梁の下端と天井のすき間です。")
    a, b = f.panels(["事務所の1階の断面", "GL から順に足し引きする"], ["n", "t"], [1.08, 1]); k = 0.069; yG = 376; Y = lambda h: yG - h * k; x0, x1 = a.x0 + 104, a.x0 + 312; F2 = R0 + RK; S2 = F2 - RS_; B2 = S2 - RD; C1 = R0 + RCH
    f.rect(x0 - 40, yG, x1 - x0 + 80, 16, SOIL); f.line(x0 - 40, yG, x1 + 40, yG, "slate", 2.6); band(f, x0, x1, Y(R0 - RS_), Y(R0 - RS_ - SLAB), SLB, sw=1.4); f.rect(x0, Y(R0), x1 - x0, RS_ * k, FIN, ORD, 1)
    xc = (x0 + x1) / 2; bw = 400 * k / 2; f.poly([(x0, Y(S2)), (x1, Y(S2)), (x1, Y(S2 - SLAB)), (xc + bw, Y(S2 - SLAB)), (xc + bw, Y(B2)), (xc - bw, Y(B2)), (xc - bw, Y(S2 - SLAB)), (x0, Y(S2 - SLAB))], SLB, "navy", 1.8); f.rect(x0, Y(F2), x1 - x0, RS_ * k, FIN, ORD, 1); f.line(x0, Y(C1), x1, Y(C1), "navy", 3); f.rect(x0, Y(B2), x1 - x0, Y(C1) - Y(B2) - 1.5, "#fbe3d2"); f.line(xc - bw, Y(B2), xc + bw, Y(B2), "blue", 4)
    person(f, x0 + 44, Y(R0) - 1, 1700 * k); f.vdim(xc + 12, Y(C1) + 2, Y(R0), "CH 2,700"); f.t(xc + bw + 10, Y(B2 + 270), "梁 700", 16, "navy", True, "l")
    level(f, x1 + 4, Y(F2), "2FL", 58, "r", cFL); level(f, x1 + 4, Y(R0), "1FL", 58, "r", cFL); level(f, x1 + 4, Y(B2), "梁下端", 58, "r", cBT); level(f, x0 - 4, Y(S2), "2SL", 44, "l", cSL); level(f, x0 - 4, Y(C1), "天井", 44, "l", "navy"); level(f, x0 - 42, yG, "GL", 20, "l", cGL)
    f.vdim(x1 + 22, Y(F2), Y(R0), ""); f.t(x1 + 32, Y(1950), "階高 3,800", 16, "slate", a="l")
    rows = (("2FL", "200 ＋ 3,800", "4,000", "teald"), ("2SL", "4,000 − 100", "3,900", ORD), ("梁下端", "3,900 − 700", "3,200", "blue"), ("天井", "200 ＋ 2,700", "2,900", "navy")); X = b.x0
    for i, (n, q, v, col) in enumerate(rows): y = 96 + i * 52; f.t(X + 14, y, n, 18, col, True, "l"); f.t(X + 232, y, q + " ＝", 18, "navy", a="r"); f.t(X + 240, y, "GL＋" + v, 19, col, True, "l"); f.line(X + 10, y + 26, b.x1 - 10, y + 26, "line", 1.2)
    f.rect(X + 10, 312, b.w - 20, 72, "#fdefe3"); f.t(b.cx, 333, "梁の下端 − 天井", 16.5, ORD, True); f.t(b.cx, 363, "3,200 − 2,900 ＝ 300 mm", 20, ORD, True); F.append(f)


def f12():
    f = Fig("gfl12_machigai", 470, "どの面を指すか、どこから測るかをそろえると、食い違いを防げます。", "左は鉄筋コンクリートの梁で、床の仕上げが 60 mm の例です。")
    a, b, c = f.panels(["梁天端を FL にそろえる", "階高と天井高を混同する", "測る地面が場所で違う"], ["r", "r", "r"], size=19); k = 0.16
    for X, ok in ((a.x0 + 76, 0), (a.x0 + 218, 1)):
        y = 116; ys = y + (SHI * k if ok else 0); w = 300 * k / 2; q = 56; f.poly([(X - q, ys), (X + q, ys), (X + q, ys + 32), (X + w, ys + 32), (X + w, ys + 80), (X - w, ys + 80), (X - w, ys + 32), (X - q, ys + 32)], SLB, "navy", 1.8); f.line(X - w, ys, X + w, ys, "teal" if ok else "red", 5)
        if ok: f.rect(X - q, y, 2 * q, SHI * k - 2, FIN, ORD, 1)
        else: f.rect(X - q, y - SHI * k, 2 * q, SHI * k - 2, "none", "red", 1.4, dash="4 3"); f.t(X, y - 26, "仕上げがはみ出す", 14.5, "red", True)
        f.line(X - q - 6, y, X + q + 6, y, "teal", 1.6, "6 4"); ok and f.t(X, y - 13, "FL", 16, "teald", True)
        (f.check if ok else f.cross)(X, ys + 103, 9 if ok else 8)
    s = 0.036; y = 214; Y = lambda h: y - h * s; x0, x1 = b.x0 + 96, b.x0 + 202
    for h in (0, KAI): f.rect(x0, Y(h - SHI), x1 - x0, SLAB * s, SLB, "navy", 1.5); f.rect(x0, Y(h) - 1, x1 - x0, 4, FIN, ORD, 1)
    f.line(x0, Y(CH), x1, Y(CH), "slate", 2.2); f.t((x0 + x1) / 2, Y(CH) + 14, "天井", 15, "slate"); f.vdim(x0 - 18, Y(CH), Y(0), "", c="red", ext=x0 - 2); f.vdim(x1 + 18, Y(KAI), Y(0), "", c="teal", ext=x1 + 2); f.cross(x0 - 42, Y(1300), 8); f.check(x1 + 46, Y(1450), 10); person(f, (x0 + x1) / 2, Y(0) - 1, 1700 * s)
    for X, ok in ((c.x0 + 12, 0), (c.x0 + 160, 1)):
        w = 124; g = lambda x: 214 - 34 * (x / w); f.rect(X + 22, 100, 80, 214 - 100, "#f7f3ea", "navy", 1.8); f.line(X + 22, 146, X + 102, 146, "navy", 3); f.poly([(X, g(0)), (X + w, g(w)), (X + w, 226), (X, 226)], SOIL); f.line(X, g(0), X + w, g(w), "slate", 2.8)
        if ok: f.line(X, 198, X + w, 198, "teal", 2.4, "7 4"); [f.arrow(X + u, 197, X + u, 149, "teal", 2.2, 8, both=True) for u in (36, 88)]
        else: [f.arrow(X + u, g(u) - 1, X + u, 149, "red", 2.2, 8, both=True) for u in (36, 88)]
        (f.check if ok else f.cross)(X + 62, 80, 9 if ok else 8)
    for p, ng, good in ((a, "梁天端 ＝ FL", "梁天端 ＝ SL（FL−60）"), (b, "階高 ＝ 床から天井", "階高 ＝ 床から上の床"), (c, "すぐ下の地面から測る", "1つの GL から測る")):
        f.rect(p.x0 + 6, 252, p.w - 12, 52, "#fdf1ee"); f.rect(p.x0 + 6, 314, p.w - 12, 52, "#e9f6f2"); f.cross(p.x0 + 32, 278, 8); f.check(p.x0 + 32, 340, 10); f.t(p.x0 + 56, 278, ng, 18, "red", True, "l", maxw=p.w - 72); f.t(p.x0 + 56, 340, good, 18, "teald", True, "l", maxw=p.w - 72)
    F.append(f)


Q1, QK, QS = 400, 3200, 80


def f13():
    f = Fig("gfl13_mondai", 372); f.panels("練習問題：2SL は、GL から何 mm 上にあるか", ["o"], bottom=372); k = 0.062; yG = 338; Y = lambda h: yG - h * k; x0, x1 = 190, 430; F2 = Q1 + QK
    f.rect(x0 - 70, yG, x1 - x0 + 140, 18, SOIL); f.line(x0 - 70, yG, x1 + 70, yG, "slate", 3); f.rect(x0, Y(Q1 - QS), x1 - x0, (Q1 - QS) * k, CONC, "navy", 1.6); f.rect(x0, Y(Q1), x1 - x0, QS * k, FIN, ORD, 1)
    for x in (x0, x1 - 30): f.rect(x, Y(F2 - QS - SLAB), 30, (KAI + 0) * 0 + Y(Q1) - Y(F2 - QS - SLAB), SLB, "navy", 1.6)
    f.rect(x0, Y(F2 - QS), x1 - x0, SLAB * k, SLB, "navy", 1.6); f.rect(x0, Y(F2), x1 - x0, QS * k, FIN, ORD, 1); person(f, 306, Y(Q1) - 1, 1700 * k); level(f, x0 - 68, yG, "GL", 40, "l", cGL)
    level(f, x1 + 4, Y(F2), "2FL", 72, "r", cFL); level(f, x1 + 4, Y(Q1), "1FL ＝ GL＋400", 72, "r", cFL); f.vdim(x1 + 34, Y(F2), Y(Q1), "階高 3,200", size=17); f.line(x0 - 4, Y(F2 - QS), x0 - 40, Y(F2 - QS), "orange", 1.8); f.t(x0 - 48, Y(F2 - QS) + 1, "2SL", 17, ORD, True, "r")
    X = 650; f.t(X, 112, "2階の床の仕上げ：80 mm", 18, "navy", True, "l"); f.t(X, 160, "（1）2FL ＝ GL＋？", 20, "teald", True, "l"); f.t(X, 206, "（2）2SL ＝ GL＋？", 20, ORD, True, "l"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
