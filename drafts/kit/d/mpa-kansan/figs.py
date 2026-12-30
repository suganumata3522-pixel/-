# -*- coding: utf-8 -*-
"""MPaとN/mm²の換算 — 図版（数値はすべて式から計算して描く）"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from kb import *
G = 9.80665
F = []


def slab_box(f, x, y, w, h, d, **k):
    """厚みの薄い板。戻り値=上の面の中心 (x, y)"""
    _, _, dx, dy = box(f, x, y, w, h, d, **k); return x + w / 2 + dx / 2, y - h - dy / 2, dx, dy


def tile(f, cx, cy, s, sub=None, w=150, h=56, tone="n"):
    fl, st, tx = {"n": (HEAD_N, "slate", "navy"), "t": (HEAD_T, "teal", "teald"), "g": ("#f6f8fa", "#c3ced9", "#6d7f92"), "o": ("#fdf2e9", "orange", "#b24d0c")}[tone]
    f.rect(cx - w / 2, cy - h / 2, w, h, fl, st, 2, rx=8)
    if sub: f.t(cx, cy - 11, s, 20, tx, True, maxw=w - 10); f.t(cx, cy + 15, sub, 15, tx, maxw=w - 8)
    else: f.t(cx, cy, s, 18, tx, tone != "g", maxw=w - 10)


def f01():
    f = Fig("mpk01_kaidan", 462, "MPa と N/mm² は、同じ段にある「呼び方違い」の単位です。", "段が1つ上がるごとに、単位の大きさは1,000倍になります。")
    p = f.panels(["力 ÷ 面積の単位は、1,000倍ずつの階段"])[0]; base, rise, w = p.y1 - 6, 50, 216
    names = [("Pa", "N/m²", "紙1枚：約0.6"), ("kPa", "kN/m²", "立つ人：約15"), ("MPa", "N/mm²", "コンクリート：24 など"), ("GPa", "kN/mm²", "鋼のヤング係数：205")]
    for i, (a, b, c) in enumerate(names):
        x, top = 38 + i * w, base - 94 - i * rise; hi = i == 2
        f.rect(x, top, w, base - top, HEAD_T if hi else HEAD_N, "teal" if hi else "slate", 3 if hi else 1.8)
        f.t(x + w / 2, top + 25, f"{a} ＝ {b}", 22, "teald" if hi else "navy", True); f.t(x + w / 2, top + 58, c, 15, "slate", maxw=w - 12)
        if i < 3: f.arrow(x + w - 14, top - 5, x + w - 14, top - rise + 6, "orange", 3.6, 11); f.t(x + w - 28, top - 25, f"1,000 {a} ＝ 1 {names[i + 1][0]}", 16, "#b24d0c", True, "r")
    f.t(38, 96, "k（キロ）＝ 1,000倍", 17, "navy", a="l"); f.t(38, 124, "M（メガ）＝ 100万倍", 17, "teald", True, a="l"); f.t(38, 152, "G（ギガ）＝ 10億倍", 17, "navy", a="l"); F.append(f)


def f02():
    f = Fig("mpk02_menseki", 432, "圧力・応力度・強度は、どれも「力 ÷ 面積」なので単位が同じです。", "同じ MPa や N/mm² で書けますが、力の生じる場所と意味は違います。")
    a, b, c = f.panels(["圧力", "応力度", "強度"])
    y = 256
    f.hatch(a.cx, y, 210); f.rect(a.cx - 46, y - 66, 92, 66, CONC, "navy", 2.2); f.t(a.cx, y - 33, "荷物", 17, "navy", True); f.load(a.cx, y - 66, 40, "重さ")
    f.line(a.cx - 46, y, a.cx + 46, y, "red", 5); f.leader(a.cx + 82, y - 34, a.cx + 40, y - 1, "red"); f.t(a.cx + 86, y - 46, "触れる面", 15.5, "red", True)
    f.t(a.cx, 292, "外から面を押す力", 18, "navy", True); f.t(a.cx, 319, "重さ ÷ 触れる面積", 16, "slate")
    X = b.cx - 46; tx, ty, dx, dy = slab_box(f, X, y, 74, 84, 44); f.hatch(b.cx - 8, y, 130)
    f.poly([(X, y - 84), (X + dx, y - 84 - dy), (X + 74 + dx, y - 84 - dy), (X + 74, y - 84)], "#f3ddd6", "red", 2.2)
    for k in (-26, 0, 26): f.arrow(tx + k, ty - 42, tx + k, ty + 1, "orange", 3.2, 10)
    f.t(b.cx + 4, ty - 58, "柱の中の力", 17.5, "#b24d0c", True); f.leader(X - 26, y - 62, X + 14, y - 91, "red"); f.t(X - 34, y - 48, "切り口", 15.5, "red", True)
    f.t(b.cx, 292, "材料の中に生じる力", 18, "navy", True); f.t(b.cx, 319, "軸方向の力 ÷ 切り口の面積", 16, "slate")
    x, w, h = c.cx, 62, 100; f.rect(x - 62, y - h - 14, 124, 12, STEEL, "navy", 1.8); f.rect(x - w / 2, y - h, w, h, CONC, "navy", 2.2); f.hatch(x, y, 150)
    f.curve([(x - 20, y - h + 6), (x - 8, y - 68), (x - 14, y - 52), (x + 6, y - 28), (x + 2, y - 8)], "red", 2.8); f.curve([(x - 8, y - 68), (x + 8, y - 56), (x + 20, y - 34)], "red", 2.4)
    f.load(x, y - h - 14, 38, "最大の力"); f.t(x + 82, y - 52, "壊れる", 16, "red", True)
    f.t(c.cx, 292, "材料が耐えられる限度", 18, "navy", True); f.t(c.cx, 319, "最大の力 ÷ 断面積", 16, "slate"); F.append(f)


def f03():
    f = Fig("mpk03_pa", 402, "1 Pa は、1 m² の面に 1 N の力がかかるときの圧力です。", "とても小さい単位なので、建物では k（キロ）や M（メガ）を付けて使います。")
    a, b = f.panels(["1 Pa の大きさ", "コピー用紙を1枚置いたとき"], ["t", "n"])
    X, Y = a.x0 + 88, 262; tx, ty, dx, dy = slab_box(f, X, Y, 200, 9, 130); 
    f.load(tx, ty, 62, "1 N"); f.dim(X, X + 200, 286, "1 m"); f.t(X + 200 + dx / 2 + 28, Y - dy / 2 + 8, "1 m", 16, "slate"); f.t(tx, ty + 26, "面積 1 m²", 17, "navy", True)
    X, Y = b.x0 + 84, 238; tx, ty, dx, dy = slab_box(f, X, Y, 190, 12, 130, fill=WOOD, c="#8a6a3a")
    for xx in (X + 10, X + 178): f.line(xx, Y, xx, Y + 34, "#8a6a3a", 5)
    f.poly([(X + 66, ty + 26), (X + 98, ty + 1), (X + 182, ty + 1), (X + 150, ty + 26)], "white", "navy", 1.8); f.load(X + 124, ty + 14, 50, "紙の重さ")
    f.t(X + 172, 100, "1 m² あたり 64 g の紙", 16.5, "slate", a="l"); f.t(b.cx, 296, "1 m² に約 0.63 N → 約 0.6 Pa", 20, "teald", True)
    F.append(f)


def f04():
    f = Fig("mpk04_hyakuman", 456, "1 m² に100万 N（1 MPa）を100万 mm² で分けると、1 mm² に 1 N です。", "1 m² ＝ 100マス × 1万 mm² ＝ 100万 mm²。M（メガ）は100万倍の意味です。")
    a, b, c = f.panels(["1 m² を100マスに分ける", "1マス ＝ 1万 mm²", "1 mm² に 1 N"], ["n", "n", "t"])
    S = 180; X, Y = a.cx - S / 2 + 14, 100; f.rect(X, Y, S, S, CONC, None)
    for i in range(11): f.line(X + i * 18, Y, X + i * 18, Y + S, "slate", 1.2); f.line(X, Y + i * 18, X + S, Y + i * 18, "slate", 1.2)
    f.rect(X, Y, S, S, "none", "navy", 2.6); f.rect(X + S - 18, Y + 72, 18, 18, "#f6c9a8", "orange", 2.2); f.dim(X, X + S, 306, "1 m ＝ 1,000 mm", ext=286); f.t(X - 22, Y + S / 2, "1 m", 16, "slate"); f.t(a.cx, 336, "全体に 100万 N", 17.5, "#b24d0c", True)
    s = 150; X2, Y2 = b.cx - s / 2 + 10, 116; f.rect(X2, Y2, s, s, "#fbe9dc", "orange", 2.6); f.rect(X2 + s - 9, Y2 + 70, 9, 9, "red", None)
    f.line(X + S, Y + 72, X2 - 3, Y2, "orange", 1.3, "5 4"); f.line(X + S, Y + 90, X2 - 3, Y2 + s, "orange", 1.3, "5 4")
    f.dim(X2, X2 + s, 306, "100 mm", ext=272); f.t(X2 + s / 2 - 8, Y2 + 42, "100 × 100", 17, "navy", True); f.t(X2 + s / 2 - 8, Y2 + 112, "＝ 10,000 mm²", 17, "navy", True); f.t(b.cx, 336, "1マスに 1万 N", 17.5, "#b24d0c", True)
    X3, Y3 = c.cx - 62, 268; tx, ty, dx, dy = slab_box(f, X3, Y3, 96, 10, 62, fill="#f3ddd6", c="red"); f.load(tx, ty, 56, "1 N"); f.dim(X3, X3 + 96, 306, "1 mm", ext=274); f.t(X3 + 96 + dx / 2 + 34, Y3 - dy / 2 + 6, "1 mm", 16, "slate")
    f.line(X2 + s, Y2 + 70, X3 - 6, Y3 - 14, "red", 1.3, "5 4"); f.t(c.cx, 336, "1 N/mm² ＝ 1 MPa", 19, "teald", True); F.append(f)


def f05():
    f = Fig("mpk05_senbai", 428, "1 N/mm² を 1 m² 分集めると 1,000 kN。だから 1,000 kN/m² です。", "面積で100万倍になり、N を kN に直すと1,000分の1。差し引き1,000倍です。")
    ps = f.panels(["1 mm² に 1 N", "1 m² 分を集める", "N を kN に直す"], ["n", "n", "t"], gap=40, divider=False); Y = 252
    X = ps[0].cx - 22; tx, ty, _, _ = slab_box(f, X, Y, 30, 8, 20, fill="#f3ddd6", c="red"); f.arrow(tx, ty - 44, tx, ty - 3, "orange", 3, 9); f.t(tx, ty - 60, "1 N", 18, "orange", True)
    f.t(ps[0].cx, 286, "面積 1 mm²", 17, "slate"); f.t(ps[0].cx, 318, "1 N/mm²", 20, "navy", True)
    X = ps[1].cx - 106; tx, ty, dx, dy = slab_box(f, X, Y, 150, 8, 82)
    for j in range(3):
        for i in range(5): px, py = X + 22 + i * 27 + dx * (j + 0.5) / 3, Y - 8 - dy * (j + 0.5) / 3; f.arrow(px, py - 28, px, py, "orange", 2.2, 7)
    f.t(tx, ty - 74, "合計 1,000,000 N", 18, "orange", True); f.t(ps[1].cx, 286, "面積 1 m² ＝ 100万 mm²", 17, "slate"); f.t(ps[1].cx, 318, "1,000,000 N/m²", 20, "navy", True)
    X = ps[2].cx - 106; tx, ty, dx, dy = slab_box(f, X, Y, 150, 8, 82); f.arrow(tx, ty - 58, tx, ty - 2, "orange", 9, 22); f.t(tx, ty - 74, "合計 1,000 kN", 18, "orange", True); f.t(ps[2].cx, 286, "面積 1 m²", 17, "slate"); f.t(ps[2].cx, 318, "1,000 kN/m²", 20, "teald", True)
    for p, q in ((ps[0], ps[1]), (ps[1], ps[2])): m = (p.x1 + q.x0) / 2; f.arrow(m - 17, 200, m + 17, 200, "slate", 4, 13)
    F.append(f)


def f06():
    f = Fig("mpk06_kgf", 424, "1 kgf/cm² は 0.0981 N/mm²。「10で割る」と約2 % 大きく出ます。", "正しく直すときは 0.0981 を掛けます。")
    a, b = f.panels(["N と mm² に直す", "昔の強度を直すと"], ["n", "t"], [1, 1.15])
    X, Y, s = a.x0 + 60, 118, 12
    f.rect(X, Y, 10 * s, 10 * s, CONC, None)
    for i in range(11): f.line(X + i * s, Y, X + i * s, Y + 10 * s, "slate", 1); f.line(X, Y + i * s, X + 10 * s, Y + i * s, "slate", 1)
    f.rect(X, Y, 10 * s, 10 * s, "none", "navy", 2.4); f.dim(X, X + 10 * s, 262, "1 cm ＝ 10 mm", ext=244, size=15); f.t(X + 5 * s, 96, "1 cm² ＝ 100 mm²", 17, "navy", True)
    weight(f, a.x1 - 100, 184, "1 kgf", 84, 54); f.line(a.x1 - 150, 185, a.x1 - 50, 185, "slate", 2); f.t(a.x1 - 100, 210, "1 kgf ≒ 9.81 N", 17, "#b24d0c", True)
    f.eq(a.cx, 322, "\\frac{9.81\\,N}{100\\,mm²} = 0.0981\\,N/mm²", 20)
    x0, k = b.x0 + 16, 12.6                        # k = px /(N/mm²)
    for i, v in enumerate((210, 240)):
        y = 108 + i * 120; f.t(x0, y - 16, f"{v} kgf/cm²", 18.5, "navy", True, "l")
        for j, (val, nm, fl, st) in enumerate(((v / 10, "10で割る", "#eef1f4", "#8a99a8"), (v * G / 100, "正しい換算", HEAD_T, "teal"))):
            yy = y + 4 + j * 38; f.rect(x0, yy, val * k, 31, fl, st, 2); f.t(x0 + 10, yy + 15.5, nm, 16, "slate" if j == 0 else "teald", j == 1, "l"); f.t(x0 + val * k + 9, yy + 15.5, f"{val:.1f} N/mm²" if j == 0 else f"約{val:.1f} N/mm²", 17, "slate" if j == 0 else "teald", True, "l")
    F.append(f)


def f07():
    f = Fig("mpk07_tatemono", 520, "材料の強さは N/mm²、床や地面の広い面にかかる力は kN/m² で表します。", "小さな面で考えるものは mm²、広い面で考えるものは m² を使うと、桁が読みやすくなります。")
    p = f.panels(["建物のどこで、どの単位を使うか"])[0]; s = 27; ox, oy = 352, 356
    P = frame_section(f, ox, oy, [8.6], [3.6, 3.6], s, gl=0.3, slab=0.26, col=0.7, beam=0.8); gy = P(0, -0.3)[1]; ground(f, 250, ox - 10, gy); ground(f, P(8.6, 0)[0] + 10, 690, gy)
    x0, x1 = P(0.5, 0)[0], P(8.1, 0)[0]; f.udl(x0, x1, P(0, 3.6)[1] - 1, 26)
    tank(f, P(5.4, 0)[0], P(0, 7.2)[1] - 2, 62, 46, 0.78)
    for xx in (0, 8.6):
        for d in (-18, 0, 18): f.arrow(P(xx, 0)[0] + d, P(0, -1.6)[1] + 32, P(xx, 0)[0] + d, P(0, -1.6)[1] + 4, "teal", 2.8, 9)
    L, R = 226, 712
    def lab(x, y, h, u, a, c): f.t(x, y, h, 17, "navy", True, a); f.t(x, y + 27, u, 20, c, True, a)
    lab(L, 196, "床に載る荷重", "kN/m²", "r", "#b24d0c"); f.leader(L + 8, 208, P(1.2, 0)[0], P(0, 3.6)[1] - 22, "orange")
    lab(L, 290, "柱の応力度・強度", "N/mm²（MPa）", "r", "red"); f.leader(L + 8, 302, P(0, 0)[0], P(0, 1.5)[1], "red")
    lab(L, 386, "地面が支える力", "kN/m²（地耐力）", "r", "teald"); f.leader(L + 8, 400, P(0, 0)[0] - 26, P(0, -1.6)[1] + 20, "teal")
    lab(R, 112, "水槽や配管の水圧", "kPa・MPa", "l", "blue"); f.leader(R - 8, 124, P(5.4, 0)[0] + 56, P(0, 7.2)[1] - 20, "blue")
    lab(R, 232, "鋼やコンクリートの", "", "l", "navy"); f.t(R, 256, "ヤング係数", 17, "navy", True, "l"); f.t(R, 284, "N/mm²・GPa", 20, "purple", True, "l"); f.leader(R - 8, 256, P(8.6, 0)[0], P(0, 2.2)[1], "purple"); F.append(f)


def f08():
    N, A = 2160e3, 600 * 600; v = N / A
    f = Fig("mpk08_hashira", 440, f"600 mm 角の柱に 2,160 kN なら、応力度は {v:.1f} N/mm² ＝ {v:.1f} MPa です。", "割り算の前に、力は N、面積は mm² にそろえます。")
    a, b = f.panels(["柱の切り口に力がかかる", "単位をそろえて割る"], ["n", "t"])
    X, Y = a.cx - 78, 326; tx, ty, dx, dy = slab_box(f, X, Y, 116, 104, 76); f.poly([(X, Y - 104), (X + dx, Y - 104 - dy), (X + 116 + dx, Y - 104 - dy), (X + 116, Y - 104)], "#f3ddd6", "red", 2.4)
    f.load(tx, ty, 56, "2,160 kN", w=6); f.dim(X, X + 116, Y - 78, "600 mm", size=15.5); f.t(X + 116 + dx / 2 + 74, Y - 104 - dy / 2 + 2, "600 mm", 16, "slate"); f.t(X - 46, Y - 126, "切り口", 17, "red", True)
    f.t(X + 58, Y - 30, "柱", 18, "navy", True)
    for i, (h, l, r) in enumerate((("力", "2,160 kN × 1,000", "2,160,000 N"), ("面積", "600 mm × 600 mm", "360,000 mm²"))):
        y = 92 + i * 74; f.rect(b.x0 + 8, y - 17, 54, 34, HEAD_N, "slate", 1.4, rx=5); f.t(b.x0 + 35, y, h, 17, "navy", True); f.t(b.x0 + 78, y, l, 18, "slate", a="l"); f.t(b.x0 + 78, y + 30, "＝ " + r, 20, "navy", True, "l")
    f.line(b.x0 + 12, 226, b.x1 - 12, 226, "line", 1.4); f.eq(b.cx, 278, "\\frac{2,160,000\\,N}{360,000\\,mm²} = 6.0\\,N/mm²", 21, "teald"); f.t(b.cx, 334, "＝ 6.0 MPa（数値はそのまま）", 17.5, "teald", True); F.append(f)


def f09():
    q = 900 / 9
    f = Fig("mpk09_kiso", 440, f"900 kN を 9 m² の底面で分けると、1 m² に {q:.0f} kN ずつです。", f"{q:.0f} kN/m² ＝ 100 kPa ＝ 0.1 N/mm² ＝ 約{900 / 9 / G:.1f} tf/m² です。")
    a, b = f.panels(["横から見た基礎", "底面を上から見る（1マス 1 m²）"], ["n", "t"])
    w = 270; X, Y = a.cx - w / 2, 236; ground(f, a.x0 + 8, a.cx - 24, 164); ground(f, a.cx + 24, a.x1 - 8, 164); f.rect(a.cx - 22, 134, 44, Y - 34 - 134, CONC, "navy", 2.2); f.rect(X, Y - 34, w, 34, CONC, "navy", 2.4)
    f.load(a.cx, 134, 40, "900 kN", w=6)
    for i in range(10): xx = X + 9 + i * (w - 18) / 9; f.arrow(xx, Y + 40, xx, Y + 5, "teal", 3, 10)
    f.t(a.cx, Y + 60, "地面が押し返す力", 17, "teald", True); f.dim(X, X + w, 336, "3 m")
    s = 68; X, Y = b.cx - 1.5 * s + 12, 92
    for i in range(3):
        for j in range(3): f.rect(X + i * s, Y + j * s, s, s, HEAD_T, "teal", 1.8); f.t(X + (i + .5) * s, Y + (j + .5) * s, "100 kN", 17, "teald", True)
    f.rect(X, Y, 3 * s, 3 * s, "none", "navy", 2.8); f.dim(X, X + 3 * s, 318, "3 m", ext=302); f.vdim(X - 22, Y, Y + 3 * s, "3 m", side="l", ext=X - 6); F.append(f)


def f10():
    W_ = 60 * G; p1, p2 = W_ / 100, W_ / 40000
    f = Fig("mpk10_kakato", 456, "同じ体重でも、触れる面積が 400分の1 になると、圧力は400倍です。", "体重 60 kg の人が床を押す力は、どちらも約588 N。面積は同じ縮尺で描いています。")
    a, b = f.panels(["かかとの 1 cm² に集まる", "両足の靴底 400 cm² に広がる"], ["r", "t"])
    k = 9                                       # 9 px = 1 cm（左右共通）
    for p, side, c, big, sml in ((a, 1, "red", f"約{p1:.1f} N/mm²", "588 N ÷ 100 mm²"), (b, 20, "teald", f"約{p2 * 1000:.0f} kN/m²", "588 N ÷ 40,000 mm²")):
        person(f, p.x0 + 90, 268, 142); f.hatch(p.x0 + 90, 270, 130); f.t(p.x0 + 90, 98, "約588 N", 17, "#b24d0c", True)
        cx, cy = p.x0 + 300, 178; f.rect(cx - side * k / 2, cy - side * k / 2, side * k, side * k, "red" if side == 1 else HEAD_T, "red" if side == 1 else "teal", 1.8 if side == 1 else 2.4)
        if side == 1: f.leader(cx + 34, cy - 34, cx + 2, cy - 2, "red"); f.t(cx + 36, cy - 48, "1 cm × 1 cm", 17, "red", True)
        else: f.t(cx, cy - 12, "20 cm × 20 cm", 17, "teald", True); f.t(cx, cy + 14, "の正方形と同じ", 16, "slate")
        f.t(p.cx, 310, big, 23, c, True); f.t(p.cx, 344, sml if side == 1 else sml + "（約0.015 N/mm²）", 16.5, "slate")
    F.append(f)


def f11():
    f = Fig("mpk11_suiatsu", 472, "大気圧は約0.101 MPa、深さ 10 m の水圧は約0.098 MPa です。", "10 m 分の水の重さは、頭の上にある空気全体の重さとほぼ同じ圧力になります。")
    a, b = f.panels(["大気圧（空気の重さ）", "水圧（水の重さ）"], ["n", "n"])
    cx = a.cx - 20; f.rect(cx - 50, 80, 100, 168, "#eef5fb", None)
    for yy in (80,): f.line(cx - 50, yy, cx - 50, 248, "blue", 1.6, "6 5"); f.line(cx + 50, yy, cx + 50, 248, "blue", 1.6, "6 5")
    f.t(cx, 106, "上空までの", 16, "blue", True); f.t(cx, 130, "空気", 16, "blue", True)
    for d in (-32, -11, 11, 32): f.arrow(cx + d, 200, cx + d, 244, "blue", 3, 10)
    ground(f, a.x0 + 40, a.x1 - 60, 250); f.t(cx + 62, 176, "地面 1 m² に", 16, "slate", a="l"); f.t(cx + 62, 202, "約101,000 N", 18, "navy", True, "l", maxw=a.x1 - cx - 66)
    f.t(a.cx, 304, "101,325 Pa", 20, "navy", True); f.t(a.cx, 336, "＝ 約1,013 hPa ＝ 約0.101 MPa", 18, "teald", True); f.t(a.cx, 366, "標準大気圧の値。h（ヘクト）は100倍", 15, "slate")
    x, top, H, w = b.x0 + 84, 92, 180, 110; tank(f, x, top + H, w, H + 14, H / (H + 14)); f.vdim(x - 22, top, top + H, "10 m", side="l", ext=x - 5)
    g = x + w + 34; sc = 100 / 0.0980665; q = lambda d: 1000 * G * d / 1e6
    f.poly([(g, top), (g + q(10) * sc, top + H), (g, top + H)], WATER, "blue", 2.2)
    for d in (2.5, 5, 7.5, 10): yy = top + H * d / 10; f.arrow(g + q(d) * sc, yy, g + 2, yy, "blue", 2.4, 8)
    f.t(g + 4, top - 10, "水圧 0", 15.5, "blue", True, "l"); f.t(g + q(5) * sc + 10, top + H / 2 - 4, f"5 m：約{q(5):.3f} MPa", 16, "blue", True, "l"); f.t(g + q(10) * sc + 10, top + H - 10, f"約{q(10):.3f}", 17, "blue", True, "l"); f.t(g + q(10) * sc + 10, top + H + 12, "MPa", 16, "blue", True, "l")
    f.t(b.cx, 320, "深さ 1 m ごとに約9.8 kPa 増える", 18, "teald", True); f.t(b.cx, 350, "水面にかかる大気圧は含まない値", 15, "slate"); F.append(f)


def f12():
    f = Fig("mpk12_machigai", 452, "mm と m、N と kN を確かめます。")
    a, b, c = f.panels(["kN/mm² と kN/m²", "N/cm² と N/mm²", "m と mm"])
    for p in (a, b, c): f.cross(p.x0 + 16, 86, 7); f.check(p.x0 + 16, 238, 9); f.line(p.x0 + 4, 214, p.x1 - 4, 214, "line", 1.3)
    f.t(a.x0 + 36, 86, "m を見落とす", 17, "red", True, "l"); f.t(a.cx - 66, 140, "kN/mm²", 21, "navy", True); f.t(a.cx + 66, 140, "kN/m²", 21, "navy", True); f.t(a.cx, 140, "≠", 24, "red", True)
    f.line(a.cx - 108, 158, a.cx - 24, 158, "red", 2.6); f.line(a.cx + 34, 158, a.cx + 98, 158, "red", 2.6); f.t(a.cx, 188, "100万倍違う", 17.5, "red", True)
    f.t(a.x0 + 36, 238, "N/mm² に直す", 17, "teald", True, "l")
    for i, (l, r) in enumerate((("1 kN/mm²", "1,000 N/mm²"), ("1 kN/m²", "0.001 N/mm²"))): y = 288 + i * 58; f.rect(a.x0 + 6, y - 21, a.w - 12, 42, HEAD_T, "teal", 1.4, rx=6); f.t(a.x0 + 104, y, l, 17.5, "navy", True, "r"); f.t(a.x0 + 118, y, "＝ " + r, 17.5, "teald", True, "l")
    f.t(b.x0 + 36, 86, "10分の1と思う", 17, "red", True, "l"); f.line(b.cx - 74, 150, b.cx + 74, 150, "navy", 3)
    for i in range(11): f.line(b.cx - 74 + i * 14.8, 150, b.cx - 74 + i * 14.8, 142 if i % 10 else 130, "slate", 1.5)
    f.t(b.cx, 182, "1 cm ＝ 10 mm は長さ", 16.5, "red", True)
    f.t(b.x0 + 36, 238, "面積では100分の1", 17, "teald", True, "l"); X, Y, s = b.cx - 45, 260, 8.4; e = 10 * s; f.rect(X, Y, e, e, HEAD_T, None)
    for i in range(11): f.line(X + i * s, Y, X + i * s, Y + e, "teal", 1); f.line(X, Y + i * s, X + e, Y + i * s, "teal", 1)
    f.rect(X, Y, e, e, "none", "teal", 2.2); f.rect(X, Y, s, s, "orange", None); f.t(X - 10, Y + 6, "1 mm²", 15.5, "#b24d0c", True, "r"); f.t(X + e + 10, Y + e / 2, "1 cm²", 15.5, "teald", True, "l"); f.t(b.cx, 368, "1 N/cm² ＝ 0.01 N/mm²", 17.5, "teald", True)
    def sq(y, l2, col, res): f.rect(c.x0 + 74, y, 62, 62, CONC, col, 2.4); f.t(c.x0 + 105, y + 77, "600 mm", 16, col, True); f.t(c.x0 + 66, y + 31, l2, 16, col, True, "r"); f.t(c.x0 + 152, y + 31, res, 18, col, True, "l")
    f.t(c.x0 + 36, 86, "混ぜる", 17, "red", True, "l"); sq(108, "0.6 m", "red", "600 × 0.6")
    f.t(c.x0 + 36, 238, "先にそろえる", 17, "teald", True, "l"); sq(258, "600 mm", "teald", "600 × 600"); f.t(c.cx, 368, "＝ 360,000 mm²", 17.5, "teald", True); F.append(f)


def f13():
    f = Fig("mpk13_kaitou", 408, "答えは（1）200 kN/m²、（2）36 N/mm² と約367 kgf/cm² です。", "4つの単位の位置を覚えておくと、どの数を掛けるかを矢印で確かめられます。")
    ps = f.panels(["（1）0.2 N/mm² を kN/m² に", "（2）36 MPa を kgf/cm² に"], ["t", "t"])
    for i, p in enumerate(ps):
        xl, xr, yt, yb = p.x0 + 84, p.x1 - 84, 112, 268
        tile(f, xl, yt, ["0.2 N/mm²", "36 N/mm²"][i], ["＝ 0.2 MPa", "＝ 36 MPa"][i], tone="o"); tile(f, xr, yt, *(("200 kN/m²", "＝ 200 kPa") if i == 0 else ("kN/m²",)), tone="tg"[i]); tile(f, xl, yb, *(("約367", "kgf/cm²") if i else ("kgf/cm²",)), tone="gt"[i]); tile(f, xr, yb, "tf/m²", tone="g")
        def ar(x1, y1, x2, y2, on): f.arrow(x1, y1, x2, y2, "orange" if on else "#b4c1cd", 5 if on else 3, 14 if on else 10)
        ar(xl + 82, yt, xr - 82, yt, i == 0); ar(xl, yt + 34, xl, yb - 34, i == 1); ar(xl + 82, yb, xr - 82, yb, 0); ar(xr, yt + 34, xr, yb - 34, 0); g = "#6d7f92"
        f.t(p.cx, yt - 21, "× 1,000", 19 if i == 0 else 16, "#b24d0c" if i == 0 else g, i == 0); f.t(xl + 16, (yt + yb) / 2, "× 10.2", 19 if i else 16, "#b24d0c" if i else g, i == 1, "l"); f.t(p.cx, yb - 19, "× 10", 16, g); f.t(xr - 14, (yt + yb) / 2, "× 0.102", 16, g, a="r")
    F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
