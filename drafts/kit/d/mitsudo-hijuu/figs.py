# -*- coding: utf-8 -*-
"""密度と比重 — 図版。数値は vals.py と check.py にそろえる"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from kb import *
from vals import *
F = []
ALU, ICE = "#e6eaee", "#eef7fc"
M = {k: v for k, v, _ in MAT}


def scale(f, cx, y, label, w=112, c="slate"):
    """はかり。(cx,y)=台の上面の中央。戻り値=下端の y"""
    f.rect(cx - w / 2, y, w, 7, "slate"); f.poly([(cx - w * 0.36, y + 7), (cx + w * 0.36, y + 7), (cx + w * 0.46, y + 50), (cx - w * 0.46, y + 50)], "#eef3f8", c, 2)
    f.rect(cx - w * 0.33, y + 14, w * 0.66, 28, "white", c, 1.4); f.t(cx, y + 28, label, 17, "orange", True, maxw=w * 0.62); return y + 50


def grid(f, x, y, s, n=10, c="#8fa3b5"):
    """手前の面（左下 x,y、一辺 s）に n×n のます目"""
    for i in range(1, n): f.line(x + s * i / n, y - s, x + s * i / n, y, c, 0.9); f.line(x, y - s * i / n, x + s, y - s * i / n, c, 0.9)


def f01():
    f = Fig("mth01_toha", 388, "密度は「1 cm^3 の質量」、比重は「水の何倍か」を表します。", "どちらも同じ体積どうしで比べています。密度には単位があり、比重には単位がありません。")
    a, b = f.panels(["密度：1 cm^3 あたりの質量", "比重：同じ体積の水の何倍か"], ["n", "t"], [0.8, 1.2]); F.append(f)
    s = 84; x, y = a.cx - s / 2 - 24, 190; box(f, x, y, s, s, 44, STEEL); f.t(x + s / 2, y - s / 2, "鋼", 21, "navy", True); f.dim(x, x + s, y + 20, "1 cm"); f.vdim(x - 14, y - s, y, "1 cm", side="l")
    f.t(a.cx, 254, "質量 7.85 g", 18, "orange", True); f.t(a.cx, 284, "密度 7.85 g/cm^3", 21, "navy", True)
    y = 160; x = b.x0 + 26; s = 40; f.rect(x, y - s, s, s, STEEL, "navy", 2); f.t(x + s / 2, y - s / 2, "鋼", 18, "navy", True); f.t(x + s / 2, y + 22, "7.85 g", 16, "orange", True)
    f.t(x + s + 28, y - s / 2, "＝", 24, "navy", True); X = x + s + 56; q = 36; g = 6
    for i in range(8):
        w = q if i < 7 else q * 0.85; xx = X + i * (q + g); f.rect(xx, y - q - 2, w, q, WATER, "blue", 1.8); f.t(xx + w / 2, y - q / 2 - 2, "水", 15, "blue", True)
    f.t(X + 8 * (q + g) / 2, y + 22, "1 cm^3 で 1 g の水が 7.85 個分", 16, "blue", True)
    f.t(b.cx, 232, "7.85 g ÷ 1 g ＝ 7.85", 19, "navy"); f.t(b.cx, 280, "比重 7.85（単位なし）", 21, "teald", True)


def f02():
    f = Fig("mth02_onaji", 340, "同じ 10 cm 角でも、材料によって質量は大きく違います。", "体積はどれも 1,000 cm^3（1 L）。水より小さいのはスギだけで、鋼はスギの約21倍です。")
    ps = f.panels(["スギ", "水", "コンクリート", "アルミ", "鋼"], ["n", "t", "n", "n", "n"], gap=16, size=19); F.append(f)
    for p, (k, fl) in zip(ps, (("スギ", WOOD), ("水", WATER), ("コンクリート", CONC), ("アルミ", ALU), ("鋼材", STEEL))):
        s = 74; x, y = p.cx - s / 2 - 14, 188; box(f, x, y, s, s, 36, fl); v = M[k] * 0.1**3; lb = {"スギ": "約0.38 kg", "水": "1 kg", "コンクリート": "約2.3 kg", "アルミ": "約2.7 kg", "鋼材": "7.85 kg"}[k]
        assert ("%g" % round(v, 3)) in lb; f.t(x + s / 2, y - s / 2, "10 cm 角", 15.5, "ink"); scale(f, x + s / 2 + 8, y, lb, 122)


def f03():
    f = Fig("mth03_shiki", 404, "覚える式は1つだけ。わからないものに合わせて形を変えます。", "例はアルミ 4 cm^3 です。赤い「?」が、求めたい値です。")
    ps = f.panels(["密度を求める", "質量を求める", "体積を求める"], ["t", "n", "n"]); F.append(f); q = 46; y = 142
    for k, p in enumerate(ps):
        X = p.cx - 2 * q
        for i in range(4): f.rect(X + i * q, y - q, q, q, ALU, "navy", 1.8); f.t(X + (i + .5) * q, y - q / 2, "?" if k == 0 else "2.7 g", 15 if k else 19, "red" if k == 0 else "ink", k == 0)
        if k < 2: f.dim(X, X + 4 * q, y + 20, "体積 4 cm^3", size=15.5)
        else: f.dim(X, X + 4 * q, y + 20, "体積 ?", c="red", size=15.5)
        f.t(p.cx, y + 54, "質量 ?" if k == 1 else "質量 10.8 g", 18, "red" if k == 1 else "orange", True)
        f.t(p.cx, y + 98, ("密度 ＝ 質量 ÷ 体積", "質量 ＝ 密度 × 体積", "体積 ＝ 質量 ÷ 密度")[k], 19.5, "navy", True, maxw=p.w - 6)
        f.t(p.cx, y + 130, ("10.8 ÷ 4", "2.7 × 4", "10.8 ÷ 2.7")[k], 17.5, "slate"); f.t(p.cx, y + 158, ("＝ 2.7 g/cm^3", "＝ 10.8 g", "＝ 4 cm^3")[k], 19, "teald", True)


def f04():
    f = Fig("mth04_hijuu", 396, "物の密度を水の密度で割ると、どちらの単位でも比重は同じ値です。", "割る数と割られる数の単位が同じなので、単位は消えます。")
    ps = f.panels(["1 cm^3 どうしで比べる", "1 m^3 どうしで比べる"], ["n", "n"]); F.append(f)
    for k, p in enumerate(ps):
        u = ("g/cm^3", "kg/m^3")[k]; s = 84; y = 184; X = (p.x0 + 62, p.x0 + 268)
        for x, nm, m, v, fl, c in ((X[0], "鋼", ("7.85 g", "7,850 kg")[k], ("7.85", "7,850")[k], STEEL, "navy"), (X[1], "水", ("1 g", "1,000 kg")[k], ("1", "1,000")[k], WATER, "blue")):
            box(f, x, y, s, s, 40, fl); f.t(x + s / 2, y - s / 2 - 16, nm, 20, c, True); f.t(x + s / 2, y - s / 2 + 14, m, 16.5, "orange", True); f.t(x + s / 2 + 8, y + 26, f"{v} {u}", 18, c, True)
        f.t((X[0] + s + 31 + X[1]) / 2, y - 44, "÷", 30, "navy", True)
        f.t(p.cx, 246, ("7.85 ÷ 1", "7,850 ÷ 1,000")[k], 19, "slate"); f.t(p.cx, 284, "比重 7.85", 25, "teald", True)


def f05():
    f = Fig("mth05_kansan", 456, "1 g/cm^3 は 1 kg/L、1 t/m^3 と同じで、1,000 kg/m^3 です。", "1 m^3 は100万 cm^3 なので、1 g の100万倍で 1,000 kg になります。")
    a, b, c = f.panels(["1 cm^3 の水", "1 L の水", "1 m^3 の水"], ["n", "n", "t"], [0.8, 0.95, 1.15]); F.append(f); Y = 254
    s = 26; x = a.cx - 18; box(f, x, Y, s, s, 13, WATER); f.dim(x, x + s, Y + 16, "1 cm")
    s = 78; x = b.cx - 52; box(f, x, Y, s, s, 38, WATER); grid(f, x, Y, s); f.dim(x, x + s, Y + 16, "10 cm")
    s = 122; x = c.cx - 90; box(f, x, Y, s, s, 60, WATER); grid(f, x, Y, s); f.dim(x, x + s, Y + 16, "100 cm")
    f.t(b.cx, 106, "10 × 10 × 10 ＝ 1,000 cm^3", 16.5, "ink", True); f.t(c.cx, 74, "100 × 100 × 100 ＝ 100万 cm^3", 16.5, "ink", True)
    for x0, p in ((a.x1 + 12, a), (b.x1 + 12, b)): f.arrow(x0 - 26, 196, x0 + 26, 196, "teal", 3.6, 12); f.t(x0, 174, "1,000倍", 16, "teald", True, halo=True)
    for p, m1, d1 in ((a, "質量 1 g", "1 g/cm^3"), (b, "質量 1 kg", "1 kg/L"), (c, "質量 1,000 kg ＝ 1 t", "1,000 kg/m^3 ＝ 1 t/m^3")): f.t(p.cx, 314, m1, 17, "orange", True); f.t(p.cx, 348, d1, 19.5, "navy", True, maxw=p.w - 8)


def f06():
    f = Fig("mth06_ichiran", 478, "木材と氷は水より密度が小さく、ほかの材料は水より大きい値です。", "木材は、自然に乾いた状態（気乾状態）の目安です。"); F.append(f)
    f.panels(["主な材料の密度（kg/m^3）"], ["n"]); X0, S = 330, 540 / 8000; y0, dy = 86, 29.5
    xw = X0 + 1000 * S; f.line(xw, y0 - 14, xw, y0 + dy * 9 + 14, "blue", 1.8, "6 5")
    col = {"スギ": WOOD, "ヒノキ": WOOD, "ベイマツ": WOOD, "氷": "#b9dcef", "水": "#7fb6de"}
    for i, (k, v, ab) in enumerate(MAT):
        y = y0 + dy * i; f.t(212 + (8 if k[-1] == "）" else 0), y, k, 17, "ink", v == 1000, "r"); f.t(312, y, f"{ab}{v:,}", 17, "blue" if v == 1000 else "navy", True, "r"); f.rect(X0, y - 10, v * S, 20, col.get(k, "#8fa6bd"), "navy", 1.2)
    f.line(X0, y0 - 16, X0, y0 + dy * 9 + 16, "slate", 2); f.t(xw + 12, y0 + dy * 1, "青い点線：水の密度 1,000（比重 1）", 16.5, "blue", True, "l")


def f07():
    f = Fig("mth07_mizu", 436, "水の密度は約 4 ℃ で最も大きく、ふつうの計算では 1,000 kg/m^3 で足ります。", "20 ℃ では約 998 kg/m^3。1,000 との差は約 0.2 % です。")
    a, b = f.panels(["縦軸を拡大して見ると", "縦軸を 0 から書くと"], ["n", "n"]); F.append(f); ts = [i * 0.5 for i in range(61)]
    for p in (a, b): f.t(p.x0 + 76 + 165, p.y1 - 20, "水温（℃）", 16.5, "slate", True)
    P = axes(f, a.x0 + 76, a.y1 - 62, 330, 178, "", "密度（kg/m^3）", (0, 30), (995, 1001), xt=[(0, "0"), (4, "4"), (10, "10"), (20, "20"), (30, "30")], yt=[(996, "996"), (998, "998"), (1000, "1,000")])
    f.line(*P(0, 1000), *P(30, 1000), "slate", 1.2, "5 5"); f.curve([P(t, rho_w(t)) for t in ts], "blue", 3.6)
    q = P(4, rho_w(4)); f.line(q[0], q[1], q[0], P(0, 995)[1], "red", 1.5, "4 4"); f.circle(*q, 5.5, "red", "white", 1.6); f.t(q[0] + 8, q[1] - 24, "約 4 ℃ で最大", 16.5, "red", True, "l")
    q = P(20, rho_w(20)); f.circle(*q, 5.5, "navy", "white", 1.6); f.t(q[0] - 12, q[1] + 18, "20 ℃ で約 998", 16.5, "navy", True, "r")
    P = axes(f, b.x0 + 76, b.y1 - 62, 330, 178, "", "密度（kg/m^3）", (0, 30), (0, 1100), xt=[(0, "0"), (10, "10"), (20, "20"), (30, "30")], yt=[(0, "0"), (500, "500"), (1000, "1,000")])
    f.curve([P(t, rho_w(t)) for t in ts], "blue", 3.6); f.t(P(15, 0)[0], P(0, 700)[1], "0〜30 ℃ では、ほぼ水平", 17, "blue", True)


def f08():
    f = Fig("mth08_ukushizumi", 440, "比重が1より小さい物は水に浮き、1より大きい物は沈みます。", "同じ体積の水より質量が小さければ浮きます。中まで詰まった物を真水に入れた場合です。")
    a, b = f.panels(["比重の違う物を水に入れると", "氷 1 m^3（917 kg）が浮くとき"], ["n", "t"], [1.35, 1]); F.append(f)
    X, Y, W1, H1 = a.x0 + 12, 334, a.w - 24, 210; lv = 0.84; ys = Y - H1 * lv; tank(f, X, Y, W1, H1, lv); f.t(X + W1 - 10, ys - 14, "水面", 15.5, "blue", True, "r")
    w, h = 92, 50
    for i, (k, r, fl) in enumerate((("スギ", .38, WOOD), ("氷", .917, ICE))):
        x = X + 30 + i * 128; sub = h * r; f.rect(x, ys + sub - h, w, h, fl, "navy", 2); f.line(X, ys, x, ys, "blue", 2); f.t(x + w / 2, ys + sub + 24, f"{k} {'%.2f' % r}", 17, "teald", True); f.t(x + w / 2, ys + sub + 48, "浮く", 16, "teald")
        f.line(x, ys, x + w, ys, "blue", 1.6, "4 4")
    for i, (k, r, fl) in enumerate((("アルミ", 2.7, ALU), ("鋼", 7.85, STEEL))):
        x = X + 268 + i * 116; f.rect(x, Y - h - 2, w, h, fl, "navy", 2); f.t(x + w / 2, Y - h - 46, f"{k} {r:g}", 17, "red", True); f.t(x + w / 2, Y - h - 22, "沈む", 16, "red")
    w, h = 150, 156; ys = 128; f.rect(b.x0 + 8, ys, b.w - 16, 334 - ys, WATER); x = b.x0 + 50; r = .917; yt = ys + h * r - h; f.rect(x, yt, w, h, ICE, "navy", 2.2); f.line(b.x0 + 8, ys, x, ys, "blue", 2); f.line(x + w, ys, b.x1 - 8, ys, "blue", 2); f.line(x, ys, x + w, ys, "blue", 1.6, "4 4")
    f.t(x + w / 2, ys + 46, "氷", 21, "navy", True); f.t(x + w / 2, ys + 74, "全体で 1 m^3", 15.5, "ink"); f.leader(x + w + 24, 94, x + w - 14, (yt + ys) / 2); f.t(x + w + 30, 92, "水面の上 約8 %", 16.5, "teald", True, "l")
    f.vdim(x + w + 14, ys, yt + h, "", "slate"); f.lines(x + w + 26, ys + 50, ["水面の下", "約92 %"], 16.5, "navy", True, "l"); f.lines(b.cx, ys + h + 8, ["押しのけた水 0.917 m^3 も 917 kg", "氷と同じ質量になる所で止まる"], 15.5, "blue", lh=1.55)


def f09():
    f = Fig("mth09_kasa", 398, "すき間も体積に数えると、1 cm^3 あたりの質量は小さくなります。", "砂や断熱材のようにすき間のある材料では、どちらの密度かを確かめます。")
    a, b, c = f.panels(["粒だけの密度", "容器に入れた砂", "かさ密度を計算すると"], ["n", "n", "t"], [0.85, 1.05, 1.2]); F.append(f); SAND = "#e3cfa3"
    s = 104; x, y = a.cx - s / 2, 218; f.rect(x, y - s, s, s, SAND, "navy", 2.2); f.t(a.cx, y - s / 2, "すき間なし", 16.5, "ink", True); f.dim(x, x + s, y + 20, "1 cm^3"); f.t(a.cx, 276, "密度 2.6 g/cm^3", 20, "navy", True)
    s = 132; n = 6; q = s / n; r = q * math.sqrt(0.6 / math.pi); x, y = b.cx - s / 2, 228; f.rect(x, y - s, s, s, "white", "navy", 2.2)          # 円の面積の合計 ＝ 全体の60%
    for i in range(n):
        for j in range(n): f.circle(x + (i + .5) * q, y - (j + .5) * q, round(r, 2), SAND, "#8a6d2f", 1.2)
    f.dim(x, x + s, y + 20, "全体で 1 cm^3"); f.t(b.cx, 276, "粒 60 %、すき間 40 %", 17, "navy", True)
    X, Yb, w, h = c.x0 + 30, 250, 74, 150; f.rect(X, Yb - h * .6, w, h * .6, SAND, "navy", 2); f.rect(X, Yb - h, w, h * .4, "white", "navy", 2, dash="6 4"); f.t(X + w + 14, Yb - h * .8, "すき間 0.4 cm^3 → 0 g", 16, "slate", a="l"); f.t(X + w + 14, Yb - h * .42, "粒 0.6 cm^3", 16, "ink", True, "l"); f.t(X + w + 14, Yb - h * .24, "2.6 × 0.6 ＝ 1.56 g", 17, "orange", True, "l")
    f.t(c.cx, 284, "かさ密度 1.56 g/cm^3", 21, "teald", True)


def f10():
    f = Fig("mth10_reidai", 420, "体積から質量は掛け算、質量から体積は割り算で求めます。", "m なら kg/m^3、cm なら g/cm^3 の密度を使います。")
    a, b, c = f.panels(["鋼板の質量", "水槽の水", "鋼の体積"], ["n", "n", "n"]); F.append(f)
    x, y = a.x0 + 20, 172; w, dx, dy, th = 160, 74, 62, 8
    f.poly([(x, y), (x + dx, y - dy), (x + w + dx, y - dy), (x + w, y)], STEEL, "navy", 2); f.rect(x, y, w, th, CONC2, "navy", 1.8); f.poly([(x + w, y), (x + w + dx, y - dy), (x + w + dx, y - dy + th), (x + w, y + th)], "#aebccb", "navy", 1.8)
    f.dim(x, x + w, y + 26, "1 m"); f.t(x + 8, y - 40, "1 m", 16, "slate"); f.leader(x + w + 44, y + 18, x + w + 2, y + 5); f.t(x + w + 46, y + 32, "9 mm", 16, "slate"); f.t(x + (w + dx) / 2, y - dy / 2, "鋼", 19, "navy", True)
    f.t(a.cx, 244, "1 × 1 × 0.009 ＝ 0.009 m^3", 17, "ink"); f.t(a.cx, 274, "7,850 × 0.009 ＝ 70.65", 17, "ink"); f.t(a.cx, 308, "約 71 kg", 22, "teald", True)
    x, y, w, h, dx, dy = b.x0 + 46, 184, 160, 40, 62, 48
    f.poly([(x, y - h), (x + dx, y - h - dy), (x + w + dx, y - h - dy), (x + w, y - h)], WATER, "blue", 2); f.rect(x, y - h, w, h, WATER, "navy", 2.4); f.poly([(x + w, y), (x + w + dx, y - dy), (x + w + dx, y - h - dy), (x + w, y - h)], "#b9d5ea", "navy", 2.4); f.t(x + w / 2, y - h / 2, "水", 18, "blue", True)
    f.dim(x, x + w, y + 20, "2 m"); f.vdim(x - 12, y - h, y, "", side="l"); f.t(x - 30, y - h - 14, "0.5 m", 16, "slate", a="m"); f.t(x + w + 44, y - 8, "1 m", 16, "slate", a="l")
    f.t(b.cx, 244, "2 × 1 × 0.5 ＝ 1 m^3", 17, "ink"); f.t(b.cx, 274, "1,000 × 1 ＝ 1,000 kg", 17, "ink"); f.t(b.cx, 308, "1,000 kg（約 9.8 kN）", 20, "teald", True)
    s = 62; x = c.cx - s / 2 - 10; box(f, x, 150, s, 60, 26, STEEL); f.t(x + s / 2, 120, "鋼", 19, "navy", True); scale(f, x + s / 2 + 5, 150, "15.7 kg", 124)
    f.t(c.cx, 244, "15.7 kg ＝ 15,700 g", 17, "ink"); f.t(c.cx, 274, "15,700 ÷ 7.85 ＝ 2,000", 17, "ink"); f.t(c.cx, 308, "2,000 cm^3", 22, "teald", True)


def f11():
    f = Fig("mth11_juuryou", 400, "単位体積重量は、密度に重力加速度 9.8 m/s^2 を掛けた「力」です。", "N（ニュートン）は力の単位です。1,000 N ＝ 1 kN なので、最後に 1,000 で割ります。")
    a, b = f.panels(["密度：1 m^3 の質量", "単位体積重量：1 m^3 にはたらく重力"], ["n", "t"]); F.append(f); s = 98
    x, y = a.cx - s / 2 - 22, 198; cx, cy, *_ = box(f, x, y, s, s, 52, STEEL); f.t(cx, cy, "7,850 kg", 18, "navy", True); f.t(a.cx, 226, "鋼 1 m^3", 16.5, "slate"); f.t(a.cx, 284, "7,850 kg/m^3", 23, "navy", True)
    x = b.x0 + 60; y = 198; cx, cy, *_ = box(f, x, y, s, s, 52, STEEL); f.circle(cx, cy, 5, "orange", None); f.arrow(cx, cy, cx, y + 52, "orange", 5, 15); f.t(cx + 14, y + 34, "約 77 kN", 19, "orange", True, "l")
    f.lines(b.x0 + 246, 132, ["7,850 × 9.8", "＝ 76,930 N", "＝ 約 77 kN"], 18.5, "ink", a="l", lh=1.7); f.t(b.cx, 284, "約 77 kN/m^3", 23, "teald", True)


def f12():
    f = Fig("mth12_machigai", 418, "単位の有無、cm^3 と m^3 の桁、質量と力の区別を確かめます。")
    ps = f.panels(["比重に単位を付ける", "cm^3 と m^3 の桁", "質量と力を混同する"], ["o", "o", "o"]); F.append(f)
    for p in ps: f.rect(p.x0 + 4, 72, p.w - 8, 126, "#fdf3f0", None); f.rect(p.x0 + 4, 210, p.w - 8, 140, "#eef8f5", None); f.cross(p.x0 + 24, 92, 8); f.check(p.x0 + 24, 232, 10)
    p = ps[0]; f.t(p.cx, 122, "鋼の比重は 7.85 g/cm^3", 18, "red", True); f.t(p.cx, 160, "比重は比なので、単位は付かない", 15.5, "slate"); f.t(p.cx + 8, 252, "比重 7.85", 20, "teald", True); f.t(p.cx + 8, 290, "密度 7.85 g/cm^3", 20, "teald", True); f.t(p.cx, 326, "数値は同じでも、書き方が違う", 15.5, "slate")
    p = ps[1]; s = 58; x = p.x0 + 50; box(f, x, 168, s, s, 26, WATER); f.t(x + s + 30, 124, "1 m^3 ＝ 100 cm^3", 17.5, "red", True, "l"); f.t(x + s + 30, 154, "長さと同じ100倍", 15.5, "slate", a="l")
    box(f, x, 322, s, s, 26, WATER); grid(f, x, 322, s); f.t(x + s + 30, 250, "100 × 100 × 100", 17, "ink", a="l"); f.t(x + s + 30, 280, "＝ 100万 cm^3", 18.5, "teald", True, "l"); f.lines(x + s + 30, 308, ["縦・横・高さの3回分"], 15.5, "slate", a="l")
    p = ps[2]; f.t(p.cx + 10, 122, "100 kg だから荷重も 100 N", 17, "red", True); f.t(p.cx, 160, "kg は質量、N は力の単位", 15.5, "slate")
    x = p.x0 + 90; weight(f, x, 272, "100 kg", 76, 46); f.arrow(x, 276, x, 318, "orange", 4.6, 13); f.t(x, 334, "980 N", 17, "orange", True); f.t(x + 60, 262, "100 × 9.8", 17, "ink", a="l"); f.t(x + 60, 292, "＝ 980 N", 18.5, "teald", True, "l"); f.t(x + 60, 320, "＝ 0.98 kN", 18.5, "teald", True, "l")


def f13():
    f = Fig("mth13_mondai", 312); a, b = f.panels(["問1：スギの柱の質量は？", "問2：この金属の密度と比重は？"], ["o", "o"], [1.15, 1], bottom=312); F.append(f)
    x, y, s, L = a.x0 + 86, 236, 44, 330; dx, dy = L * math.cos(math.radians(18)), L * math.sin(math.radians(18))
    f.poly([(x, y - s), (x + dx, y - s - dy), (x + s + dx, y - s - dy), (x + s, y - s)], WOOD, "navy", 2); f.poly([(x + s, y), (x + s + dx, y - dy), (x + s + dx, y - s - dy), (x + s, y - s)], "#dcc497", "navy", 2); f.rect(x, y - s, s, s, "#f3e6cc", "navy", 2)
    f.dim(x, x + s, y + 18, "105 mm"); f.t(x - 40, y - s / 2, "105 mm", 16, "slate"); ox, oy = 9, 20; f.arrow(x + s + ox, y + oy, x + s + dx + ox, y - dy + oy, "slate", 1.6, 8, both=True); f.t(x + s + dx / 2 + 34, y - dy / 2 + 38, "長さ 3 m", 17, "slate"); f.t(a.x0 + 130, 92, "スギの密度 380 kg/m^3", 17, "navy", True)
    s = 70; x = b.x0 + 62; box(f, x, 196, s, 62, 30, ALU); f.t(x + s / 2, 165, "？", 24, "red", True); scale(f, x + s / 2 + 6, 196, "540 g", 122)
    f.t(x + 146, 150, "体積 200 cm^3", 19, "navy", True, "l"); f.t(x + 146, 190, "質量 540 g", 19, "navy", True, "l")


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
