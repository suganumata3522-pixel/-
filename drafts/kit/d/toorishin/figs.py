# -*- coding: utf-8 -*-
"""通り芯 — 図版。寸法は mm から縮尺（k = px/mm）で計算して描く"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *
F = []; ORD = "#b24d0c"; CTR = "10 4 2 4"
# 色の約束：通り芯=緑の一点鎖線  柱芯=オレンジ  壁芯=青
cT, cC, cW = "teal", "orange", "blue"; COLF, WALL = CONC2, "#e6ebf0"
L, COL, WT = 6000, 600, 150; DZ = (COL - WT) / 2          # 芯々、柱の一辺、壁の厚さ、柱芯と壁芯のずれ


def wave(f, x, y0, y1, c="slate", a=6, o=7):
    """材がまだ続いていることを示す省略線（縦）"""
    m = (y0 + y1) / 2; f.curve([(x, y0 - o), (x, m - 9), (x - a, m - 4), (x + a, m + 4), (x, m + 9), (x, y1 + o)], c, 1.5)


def waveh(f, x0, x1, y, c="slate", a=6, o=7):
    """省略線（横）"""
    m = (x0 + x1) / 2; f.curve([(x0 - o, y), (m - 9, y), (m - 4, y - a), (m + 4, y + a), (m + 9, y), (x1 + o, y)], c, 1.5)


def grid(f, x, y0, y1, s=None, r=17):
    """通り芯（縦の一点鎖線）と、下の丸い符号"""
    f.line(x, y0, x, y1, "teal", 2, CHAIN); s and bubble(f, x, y1 + r, s, r)


def f01():
    f = Fig("trs01_toha", 462, "通り芯は、柱や壁の位置を決めるために引く基準線です。", "柱や壁の面の位置は、この線からの寸法で示します。灰色の帯は、梁や壁の位置です。")
    f.panels("平面図（建物を水平に切って、上から見た図）", ["n"]); s = 32; ox, oy = 172, 290
    P = plan(f, ox, oy, [0, 6, 12], [0, 5], s, ["X1", "X2", "X3"], ["Y1", "Y2"]); y = 92
    for a, b in ((0, 6), (6, 12)): f.dim(P(a, 0)[0], P(b, 0)[0], y, "6,000", ext=P(0, 5)[1] - 14)
    f.vdim(P(1.1, 0)[0], P(0, 5)[1] + 3, P(0, 0)[1] - 3, "5,000"); x3, y2, y1 = P(12, 0)[0], P(0, 5)[1], P(0, 0)[1]
    for (yy, h, n, tgt) in ((128, "通り芯", "一点鎖線で描く", (x3 + 12, y2)), (222, "柱", "通り芯の交点のそばに置く", (x3 + 7, y1 - 7)), (316, "通り符号", "線の名前。丸の中に書く", (x3 + 16, y1 + 51))):
        f.leader(648, yy, *tgt); f.t(656, yy, h, 20, "teald" if h != "柱" else "navy", True, "l"); f.t(656, yy + 27, n, 16.5, "slate", a="l")
    F.append(f)


def f02():
    f = Fig("trs02_fugou", 486, "符号が同じなら、図面の種類が変わっても、同じ線・同じ柱を指します。", "軸組図は、1つの通りで建物を縦に切り、横から見た図です。オレンジが同じ柱です。")
    a, b = f.panels(["平面図", "Y1通りの軸組図"], ["n", "t"]); s = 22; ox, oy = a.x0 + 96, 276; P = lambda x, y: (ox + s * x, oy - s * y)
    f.rect(P(6, 0)[0] - 13, P(0, 5)[1] - 30, 26, 5 * s + 58, "#fdefe3"); f.rect(P(0, 0)[0] - 26, oy - 13, 12 * s + 52, 26, "#e0f1eb"); plan(f, ox, oy, [0, 6, 12], [0, 5], s, ["X1", "X2", "X3"], ["Y1", "Y2"], ext=38)
    x2 = P(6, 0)[0]; f.rect(x2 - 8, oy - 8, 16, 16, "orange", "#8c3c08", 2); f.t(x2, P(0, 5)[1] - 46, "X2通り", 18, ORD, True); f.t(P(12, 0)[0] + 32, oy, "Y1通り", 18, "teald", True, "l"); f.line(x2 + 7, oy + 9, x2 + 20, oy + 22, "slate", 1.5); f.t(x2 + 24, oy + 29, "X2・Y1 の柱", 16.5, ORD, True, "l")
    ox, oy = b.x0 + 84, 262; h = (3.5, 3.2); P = frame_section(f, ox, oy, [6, 6], h, s, col=0.6, gl=0.3)
    f.line(b.x0 + 14, P(0, -0.3)[1], P(-0.9, 0)[0], P(0, -0.3)[1], "slate", 2.4); f.line(P(12.9, 0)[0], P(0, -0.3)[1], b.x1 - 14, P(0, -0.3)[1], "slate", 2.4)
    for y0, y1 in ((0, 3.5 - 0.6), (3.5, 6.7 - 0.6)): f.rect(P(5.7, 0)[0], P(0, y1)[1], 0.6 * s, (y1 - y0) * s, "orange", "#8c3c08", 1.8)
    for i, x in enumerate((0, 6, 12)): f.line(P(x, 0)[0], 98, P(x, 0)[0], 314, "teal", 1.6, CHAIN); bubble(f, P(x, 0)[0], 331, f"X{i + 1}")
    f.leader(P(6.3, 0)[0] + 44, P(0, 1.7)[1], P(6.2, 0)[0], P(0, 1.7)[1]); f.t(P(6.3, 0)[0] + 50, P(0, 1.7)[1], "同じ柱", 17, ORD, True, "l"); f.t(P(3, 0)[0], P(0, 1.7)[1], "1階", 15.5, "slate"); f.t(P(3, 0)[0], P(0, 5.0)[1], "2階", 15.5, "slate"); f.t(a.x0 + 228, 382, "Y1通りで切った図が、右の軸組図", 16.5, "slate"); F.append(f)


def f03():
    f = Fig("trs03_sanshin", 436, "通り芯は決めて引く線、柱芯と壁芯は、柱や壁そのものの中心です。", "柱は 600 mm 角、壁は厚さ 150 mm の例です。壁は、柱より大きく拡大しています。")
    a, b, c = f.panels(["通り芯：位置の基準線", "柱芯：柱の中心", "壁芯：壁の中心"], ["t", "n", "n"]); cx, cy = a.cx + 22, 172
    f.line(cx, 78, cx, 262, "teal", 2.6, CHAIN); bubble(f, cx, 279, "X1"); f.line(60, cy, a.x1 - 14, cy, "teal", 2.6, CHAIN); bubble(f, 43, cy, "Y1"); f.t(a.cx, 326, "建物全体で、先に決める", 17, "teald", True)
    k = 0.23; w = COL * k; cx, cy = b.cx, 172; f.rect(cx - w / 2, cy - w / 2, w, w, COLF, "navy", 2.4); f.line(cx, 78, cx, 262, "orange", 2.4, CTR); f.line(cx - 94, cy, cx + 94, cy, "orange", 2.4, CTR); y = 278; f.line(cx, 262, cx, y + 5, "slate", 1)
    for u, v in ((cx - w / 2, cx), (cx, cx + w / 2)): f.dim(u, v, y, "300")
    [f.line(cx + s * w / 2, cy + w / 2 + 3, cx + s * w / 2, y + 5, "slate", 1.1) for s in (-1, 1)]; f.t(b.cx, 326, "柱の断面の真ん中", 17, ORD, True)
    k = 0.5; w = WT * k; cx = c.cx; f.rect(cx - w / 2, 84, w, 168, WALL); [f.line(cx + s * w / 2, 84, cx + s * w / 2, 252, "navy", 2.4) for s in (-1, 1)]; waveh(f, cx - w / 2, cx + w / 2, 84); waveh(f, cx - w / 2, cx + w / 2, 252); f.line(cx, 76, cx, 262, "blue", 2.4, CTR)
    for s in (-1, 1): f.line(cx + s * w / 2, 262, cx + s * w / 2, y + 5, "slate", 1.1); f.arrow(cx, y, cx + s * w / 2, y, "slate", 1.6, 8, both=True); f.t(cx + s * (w / 2 + 24), y, "75", 16, "slate")
    f.line(cx, 262, cx, y + 5, "slate", 1); f.t(c.cx, 326, "壁の厚さの真ん中", 17, "blue", True); F.append(f)


def f04():
    f = Fig("trs04_zure", 484, "外側の面をそろえると、柱芯は壁芯より 225 mm 内側になります。", "柱 600 mm 角、壁 150 mm の例。(600 − 150) ÷ 2 ＝ 225 です。どちらも上から見た図です。")
    a, b = f.panels(["壁が柱の真ん中にある", "柱と壁の、外側の面をそろえる"], ["n", "t"]); k = 0.32; w, t = COL * k, WT * k; cy = 208
    cx = a.cx; f.rect(cx - t / 2, 80, t, 262, WALL); [f.line(cx + s * t / 2, 80, cx + s * t / 2, 342, "navy", 1.8) for s in (-1, 1)]; waveh(f, cx - t / 2, cx + t / 2, 80); waveh(f, cx - t / 2, cx + t / 2, 342); f.rect(cx - w / 2, cy - w / 2, w, w, COLF, "navy", 2.4)
    f.line(cx - 1.6, 72, cx - 1.6, 352, "orange", 2.4, CTR); f.line(cx + 1.6, 72, cx + 1.6, 352, "blue", 2.4, CTR); f.t(cx + 38, 88, "柱芯 ＝ 壁芯", 18, "navy", True, "l"); f.t(cx - 60, cy, "柱 600", 18, "navy", True); f.t(cx + 38, 328, "壁 150", 17, "navy", True, "l"); f.t(a.cx, 376, "ずれは 0", 18, "navy", True)
    x0 = b.x0 + 116; f.rect(x0, 80, t, 262, WALL); [f.line(x, 80, x, 342, "navy", 1.8) for x in (x0, x0 + t)]; waveh(f, x0, x0 + t, 80); waveh(f, x0, x0 + t, 342); f.rect(x0, cy - w / 2, w, w, COLF, "navy", 2.4); f.line(x0, 72, x0, 352, "teal", 4.6)
    xw, xc = x0 + t / 2, x0 + w / 2; f.line(xw, 72, xw, 352, "blue", 2.4, CTR); f.line(xc, 72, xc, 316, "orange", 2.4, CTR); f.t(xw + 36, 330, "壁芯", 17, "blue", True, "l"); f.t(xc + 8, 88, "柱芯", 17, ORD, True, "l"); f.dim(xw, xc, 232, "225", c="red", size=17)
    f.t(x0 - 16, cy - 14, "外側", 17, "teald", True, "r"); f.t(x0 - 16, cy + 12, "の面", 17, "teald", True, "r"); f.t(x0 - 60, 328, "外", 18, "slate"); f.t(x0 + w + 54, cy, "室内", 18, "slate"); f.dim(x0, x0 + w, 374, "600", ext=348); F.append(f)


def f05():
    f = Fig("trs05_sunpou", 452, "芯々は中心から中心、内法は内側から内側、外法は外側から外側です。", "同じ 6,000 mm の芯々でも、柱の内法は 5,400 mm、壁の内法は 5,850 mm と変わります。")
    a, b = f.panels(["柱 600 mm 角のとき", "壁の厚さ 150 mm のとき"], ["n", "n"]); k = 0.058
    for p, t, v in ((a, COL, ("5,400", "6,600")), (b, WT, ("5,850", "6,150"))):
        xa, xb = p.cx - L * k / 2, p.cx + L * k / 2; h = t * k / 2; yt = 288 if p is a else 266; yb = yt + 2 * h if p is a else 346
        for x in (xa, xb):
            f.rect(x - h, yt, 2 * h, yb - yt, COLF, "navy", 2 if p is a else 1.6); f.line(x, 92, x, yb + 10, "teal", 1.6, CHAIN)
        f.dim(xa - h, xb + h, 104, "外法 " + v[1], c="#b24d0c", size=18, ext=yt - 3); f.dim(xa, xb, 164, "芯々 6,000", c="teald", size=18, ext=yt - 3); f.dim(xa + h, xb - h, 224, "内法 " + v[0], c="blue", size=18, ext=yt - 3); f.t(p.cx, (yt + yb) / 2, "柱と柱のあいだ" if p is a else "壁と壁のあいだ", 17, "slate")
    F.append(f)


def f06():
    f = Fig("trs06_hanbun", 434, "内法で引くのは、左右の壁の内側半分ずつ。合わせて壁1枚分です。", "壁の厚さが左右とも 150 mm の例です。壁の部分を拡大し、部屋の中央は省略しています。")
    f.panels("壁の厚さ 150 mm、芯々 6,000 mm の部屋を上から見る", ["n"]); k = 0.5; t = WT * k; xl, xr = 170, 770; y0, y1 = 112, 256
    f.rect(xl + t / 2, y0, xr - xl - t, y1 - y0, "#f7fafc"); f.rect(455, y0 - 2, 30, y1 - y0 + 4, "white"); wave(f, 455, y0, y1); wave(f, 485, y0, y1)
    for x, s in ((xl, 1), (xr, -1)):
        f.rect(x - t / 2, y0, t, y1 - y0, WALL); f.rect(min(x, x + s * t / 2), y0, t / 2, y1 - y0, "#f6cfc4"); [f.line(x + u * t / 2, y0, x + u * t / 2, y1, "navy", 2.2) for u in (-1, 1)]; waveh(f, x - t / 2, x + t / 2, y0); waveh(f, x - t / 2, x + t / 2, y1); f.line(x, 82, x, 284, "blue", 2.2, CTR)
        f.arrow(x, 280, x + s * t / 2, 280, "red", 1.8, 8, both=True); f.line(x + s * t / 2, y1 + 9, x + s * t / 2, 286, "red", 1.2); f.t(x + s * (t / 2 + 22), 280, "75", 17.5, "red", True); f.t(x - s * (t / 2 + 14), 184, "壁", 17, "navy", True, "r" if s > 0 else "l")
    f.dim(xl, xr, 92, "芯々 6,000", c="teald", size=18); f.dim(xl + t / 2, xr - t / 2, 160, "内法 5,850", c="blue", size=18); f.t(470, 318, "6,000 − 75 − 75 ＝ 5,850", 22, "navy", True); F.append(f)


def f07():
    f = Fig("trs07_menseki", 452, "壁の中心で測るか、内側の面で測るかで、同じ部屋の面積が変わります。", "壁の厚さ 150 mm の例。5.85 × 3.85 ＝ 22.5225 なので、約 22.5 m^2。約 6 % 小さくなります。")
    a, b = f.panels(["壁芯で測る（建築基準法の床面積）", "内法で測る（分譲マンションの登記）"], ["t", "o"]); s = 48; W_, D_ = 6 * s, 4 * s; t = 0.15 * s
    for p, inn in ((a, 0), (b, 1)):
        cx, cy = p.cx + 16, 192; x0, x1, y0, y1 = cx - W_ / 2, cx + W_ / 2, cy - D_ / 2, cy + D_ / 2; h = t / 2; f.rect(x0 - h, y0 - h, W_ + t, D_ + t, "#c3ced9", "navy", 1.6); f.rect(x0 + h, y0 + h, W_ - t, D_ - t, "#fdefe3" if inn else "#d8efe9", "navy", 1.6)
        if not inn: [f.rect(*q, "#8fd0c3") for q in ((x0, y0, W_, h), (x0, y1 - h, W_, h), (x0, y0, h, D_), (x1 - h, y0, h, D_))]
        i = h if inn else 0; col = "#b24d0c" if inn else "teald"; f.dim(x0 + i, x1 - i, y1 + 34, "5.85 m" if inn else "6.0 m", c=col, size=17.5, ext=y1 - i); f.vdim(x0 - 30, y0 + i, y1 - i, "3.85 m" if inn else "4.0 m", side="l", c=col, size=17.5, ext=x0 + i)
        f.t(cx, cy - 16, "約 22.5 m^2" if inn else "24.0 m^2", 28, col, True); f.t(cx, cy + 24, "壁の内側の面まで" if inn else "壁の中心の線まで", 17, "navy")
    F.append(f)


def f08():
    f = Fig("trs08_keisan", 478, "計算では、柱芯の間をスパンとし、芯のずれも考えに入れます。", "右は、柱 600 mm 角・梁の幅 400 mm の例。梁の中心は、柱芯から 100 mm ずれています。")
    a, b = f.panels(["スパンは、柱芯から柱芯まで", "ずれて付いた梁は、柱をねじる"], ["n", "r"]); k = 0.052; x1 = a.cx - L * k / 2; x2 = a.cx + L * k / 2; h = COL * k / 2; yb = 320; yt = 140
    for x in (x1, x2): f.rect(x - h, yt - h, 2 * h, yb - yt + h, "#e6ebf0", "#9fb3c6", 1.6)
    f.rect(x1 - h, yt - h, x2 - x1 + 2 * h, 2 * h, "#e6ebf0", "#9fb3c6", 1.6)
    for x, n in ((x1, "X1"), (x2, "X2")): f.line(x, 98, x, 366, "teal", 1.8, CHAIN); bubble(f, x, 82, n, 16)
    f.mem((x1, yt), (x2, yt), 6); f.mem((x1, yt), (x1, yb - 2), 6); f.mem((x2, yt), (x2, yb - 2), 6); [f.node(x, yt, 6.5) for x in (x1, x2)]; [f.hatch(x, yb, 60) for x in (x1, x2)]
    f.dim(x1, x2, 356, "スパン 6,000", c="teald", size=18); f.t(a.cx, 206, "柱と梁を、中心を通る", 17, "navy", True); f.t(a.cx, 234, "線に置き換える", 17, "navy", True)
    k = 0.27; w, bw = COL * k, 400 * k; cx, cy = b.x0 + 150, 216; x0, y0 = cx - w / 2, cy - w / 2; yb0 = cy + w / 2 - bw; ym = yb0 + bw / 2; f.rect(cx + w / 2, yb0, b.x1 - 20 - cx - w / 2, bw, WALL, "navy", 2); wave(f, b.x1 - 20, yb0, yb0 + bw); f.rect(x0, y0, w, w, COLF, "navy", 2.4)
    f.line(cx, y0 - 22, cx, y0 + w + 16, "orange", 2, CTR); f.line(x0 - 22, cy, cx + w / 2 + 34, cy, "orange", 2, CTR); f.line(cx - 34, ym, b.x1 - 8, ym, "blue", 2, CTR); f.circle(cx, cy, 5, "orange", None)
    f.arrow(b.x1 - 34, ym, cx + w / 2 + 42, ym, "navy", 5.5, 15); f.t(b.x1 - 92, yb0 + bw + 22, "地震の横の力", 17, "navy", True); f.moment(cx, cy, 50, True, None, "red", 4.4, span=230, start=-205); f.t(cx - 40, y0 - 20, "柱芯", 17, ORD, True, "r")
    f.t(b.x1 - 66, yb0 - 16, "梁芯", 17, "blue", True); f.line(b.x1 - 66, yb0 - 5, b.x1 - 66, ym - 9, "blue", 1.3); f.vdim(cx + w / 2 + 24, cy, ym, "", c="red"); f.t(cx + w / 2 + 34, cy - 14, "100", 17, "red", True, "l"); f.t(cx, y0 + w + 38, "柱がねじられる", 18, "red", True); F.append(f)


def f09():
    f = Fig("trs09_kimekata", 492, "通り芯の置き方は建物ごとに決め、階が変わっても動かさないのが基本です。", "柱の太さが階で変わると、柱芯は動きます。右は、外側の面をそろえた 800 mm と 600 mm の柱です。")
    a, b, c = f.panels(["柱芯に合わせる", "外側の面から決まった距離", "上の階で柱が細くなっても"], ["n", "n", "t"], size=20); k = 0.2; w = COL * k
    cx, cy = a.cx, 176; f.rect(cx - w / 2, cy - w / 2, w, w, COLF, "navy", 2.4); grid(f, cx, 80, 296, "X1"); f.t(cx, 352, "計算のスパンと", 16.5, "navy", True); f.t(cx, 376, "そろえやすい", 16.5, "navy", True); f.t(cx + w / 2 + 12, cy, "柱", 17, "navy", True, "l")
    x0 = b.cx - 66; t = WT * k; f.rect(x0, 84, t, 184, WALL); [f.line(x, 84, x, 268, "navy", 1.8) for x in (x0, x0 + t)]; waveh(f, x0, x0 + t, 84); waveh(f, x0, x0 + t, 268); f.rect(x0, cy - w / 2, w, w, COLF, "navy", 2.4); f.line(x0, 76, x0, 278, "navy", 4); xg = x0 + 100 * k; grid(f, xg, 80, 296, "X1")
    f.line(x0, 278, x0, 290, "slate", 1.2); f.arrow(x0 - 18, 286, x0, 286, "slate", 1.6, 8); f.arrow(xg + 18, 286, xg, 286, "slate", 1.6, 8); f.t(x0 - 24, 286, "100", 16.5, "slate", a="r"); f.t(x0 - 12, cy - 12, "外側", 16.5, "slate", a="r"); f.t(x0 - 12, cy + 12, "の面", 16.5, "slate", a="r"); f.t(b.cx, 352, "外壁の位置が", 16.5, "navy", True); f.t(b.cx, 376, "決めやすい", 16.5, "navy", True)
    k = 0.115; x0 = c.x0 + 92; w1, w2 = 800 * k, 600 * k; ym = 188; f.rect(x0, ym + 26, w1, 86, COLF, "navy", 2); f.rect(x0, 84, w2, ym - 84, COLF, "navy", 2); f.rect(x0, ym, 172, 28, CONC, "navy", 2); f.rect(x0 - 3, 306, w1 + 6, 8, "white"); f.rect(x0 - 3, 80, w2 + 6, 6, "white"); waveh(f, x0, x0 + w1, 308); waveh(f, x0, x0 + w2, 86)
    xg = x0 + 100 * k; f.line(xg, 74, xg, 326, "teal", 2.4, CHAIN); bubble(f, xg, 343, "X1"); f.line(x0 + w2 / 2, 92, x0 + w2 / 2, ym - 2, "orange", 2.6, "7 4"); f.line(x0 + w1 / 2, ym + 30, x0 + w1 / 2, 300, "orange", 2.6, "7 4")
    f.t(x0 + w2 + 12, 128, "2階 600", 16.5, "navy", True, "l"); f.t(x0 + w1 + 10, 258, "1階 800", 16.5, "navy", True, "l"); f.t(x0 - 12, 128, "通り芯は", 16, "teald", True, "r"); f.t(x0 - 12, 152, "同じ位置", 16, "teald", True, "r"); f.leader(x0 + w1 / 2 + 36, 330, x0 + w1 / 2, 290); f.t(x0 + w1 / 2 + 42, 340, "柱芯は動く", 16.5, ORD, True, "l"); F.append(f)


def f10():
    f = Fig("trs10_nigezumi", 462, "通り芯の上には柱や壁が立つので、1 m 離した線を床に引いて使います。", "壁芯が通り芯と同じで、壁の厚さが 150 mm なら、線から壁の面まで 1,000 − 75 ＝ 925 mm です。")
    a, b = f.panels(["上から見た図", "横から見た図"], ["n", "t"]); k = 0.108; yg = 142; yn = yg + 1000 * k; w, t = COL * k, WT * k
    f.rect(44, yg - t / 2, a.x1 - 60, t, WALL, "navy", 1.6); [f.rect(x - w / 2, yg - w / 2, w, w, COLF, "navy", 2) for x in (110, 380)]; f.line(40, yg, a.x1 - 10, yg, "teal", 2, CHAIN); bubble(f, 23, yg, "Y1", 16); f.line(44, yn, a.x1 - 14, yn, "red", 3)
    f.t(245, 88, "通り芯 Y1（柱と壁の下）", 17, "teald", True); f.vdim(196, yg, yn, "1,000", side="l", size=17); f.vdim(262, yg + t / 2, yn, "925", size=17, c="blue"); f.t(245, yn + 24, "逃げ墨（床に引いた線）", 18, "red", True); f.t(245, yn + 62, "ここから測って、壁や柱の位置を確かめる", 16, "slate", maxw=a.w - 20);
    k = 0.094; yf = 330; xg = b.x0 + 128; t = WT * k; f.rect(b.x0 + 24, yf, b.w - 48, 200 * k, COLF, "navy", 1.8); f.rect(xg - t / 2, yf - 2400 * k, t, 2400 * k, WALL, "navy", 1.8); f.line(xg, 82, xg, yf + 8, "teal", 2, CHAIN); xn = xg + 1000 * k; f.line(xn, yf - 9, xn, yf + 3, "red", 5); f.dim(xg, xn, 292, "1,000", size=16.5, ext=yf - 4); person(f, xn + 118, yf - 1, 1700 * k)
    f.t(xg - 14, 200, "壁", 17, "navy", True, "r"); f.t(xg + 14, 88, "通り芯", 17, "teald", True, "l"); f.leader(xn + 26, 254, xn + 1, yf - 8); f.t(xn + 14, 240, "逃げ墨", 17, "red", True, "l"); F.append(f)


def f11():
    f = Fig("trs11_reidai", 488, "通り芯の間隔 6,000 mm に対して、柱芯のスパンは 5,550 mm です。", "通り芯を壁芯に合わせ、柱 600 mm 角と壁 150 mm の外側の面をそろえた例です。")
    f.panels("柱と外壁を、上から見る（通り芯 ＝ 壁芯）", ["n"]); k = 0.104; X1 = 158; X2 = X1 + L * k; w, t, z = COL * k, WT * k, DZ * k; yc = 214
    for X, s, n in ((X1, 1, "X1"), (X2, -1, "X2")):
        xo = X - s * t / 2; f.rect(X - t / 2, 172, t, 138, WALL, "navy", 1.6); f.rect(min(xo, xo + s * w), yc - w / 2, w, w, COLF, "navy", 2.2); f.line(X, 84, X, 338, "teal", 2, CHAIN); bubble(f, X, 355, n); xc = X + s * z; f.line(xc, 126, xc, yc + w / 2 + 14, "orange", 2.4, CTR); f.circle(xc, yc, 4.5, "orange", None)
        f.arrow(X, 138, xc, 138, "red", 1.8, 8, both=True); f.t(X - s * 12, 138, "225", 17.5, "red", True, "r" if s > 0 else "l"); f.t(X - s * 22, 290, "壁 150", 16.5, "navy", True, "r" if s > 0 else "l"); f.t(X + s * (w - t / 2 + 12), yc - 14, "柱 600 角", 16.5, "navy", True, "l" if s > 0 else "r")
    xa, xb = X1 + z, X2 - z; f.dim(X1, X2, 98, "通り芯の間隔 6,000", c="teald", size=18); f.dim(xa, xb, 138, "柱芯のスパン 5,550", c="#b24d0c", size=18); ia, ib = X1 - t / 2 + w, X2 + t / 2 - w; f.dim(ia, ib, 268, "柱の内法 4,950", c="blue", size=18, ext=yc + w / 2 + 3); f.t((X1 + X2) / 2, 330, "室内", 17, "slate"); f.t(X1 - 92, yc, "外", 17, "slate"); f.t(X2 + 92, yc, "外", 17, "slate"); F.append(f)


def f12():
    f = Fig("trs12_machigai", 482, "どの線からどの線までの寸法かを、測る前に確かめます。", "左は柱と外壁の外側の面をそろえた例、中央は柱 600 mm 角、右は壁 150 mm の例です。")
    a, b, c = f.panels(["通り芯 ＝ 柱芯と思い込む", "内法を芯々として使う", "壁の厚さを全部引く"], ["r", "r", "r"], size=19); k = 0.165; w, t, z = COL * k, WT * k, DZ * k
    x0 = a.cx - 40; cy = 144; f.rect(x0, 78, t, 132, WALL, "navy", 1.6); f.rect(x0, cy - w / 2, w, w, COLF, "navy", 2.2); xg = x0 + t / 2; xc = x0 + w / 2; f.line(xg, 70, xg, 214, "teal", 2, CHAIN); f.line(xc, 76, xc, 206, "orange", 2.2, CTR); bubble(f, xg, 228, "X1", 14, size=14); f.arrow(xg, 158, xc, 158, "red", 1.8, 8, both=True); f.t(xc + 10, 158, "ずれ", 16, "red", True, "l"); f.t(xc + 8, 84, "柱芯", 16, ORD, True, "l"); f.t(x0 - 10, 96, "通り芯", 16, "teald", True, "r")
    s = 0.036; X1, X2 = b.cx - L * s / 2, b.cx + L * s / 2; h = COL * s / 2; [(f.rect(x - h, 164, 2 * h, 2 * h, COLF, "navy", 2), f.line(x, 84, x, 200, "teal", 1.6, CHAIN)) for x in (X1, X2)]; f.dim(X1, X2, 98, "6,000", c="teald", size=17); f.dim(X1 + h, X2 - h, 140, "5,400", c="red", size=17, ext=162); f.t(b.cx, 216, "柱と柱の、内側の寸法", 15.5, "slate")
    X1, X2 = c.cx - 104, c.cx + 104; h = 20
    for x, u in ((X1, 1), (X2, -1)): f.rect(x - h, 118, 2 * h, 78, WALL, "navy", 1.8); f.rect(min(x, x + u * h), 119, h, 76, "#f6cfc4"); f.line(x, 84, x, 206, "blue", 1.8, CTR); f.line(x + u * h, 118, x + u * h, 196, "navy", 1.8)
    f.dim(X1, X2, 96, "6,000", c="teald", size=17); f.dim(X1 + h, X2 - h, 158, "内法", c="blue", size=17); f.t(c.cx, 220, "赤い所だけを引く", 15.5, "red", True)
    for p, ng, good in ((a, "柱の中心を通り芯とみなす", "ずれの寸法を図面で見る"), (b, "スパン ＝ 5,400", "スパン ＝ 5,400＋600"), (c, "6,000−150−150", "6,000−75−75")):
        f.rect(p.x0 + 6, 264, p.w - 12, 52, "#fdf1ee"); f.rect(p.x0 + 6, 326, p.w - 12, 52, "#e9f6f2"); f.cross(p.x0 + 32, 290, 8); f.check(p.x0 + 32, 352, 10); f.t(p.x0 + 56, 290, ng, 18, "red", True, "l", maxw=p.w - 72); f.t(p.x0 + 56, 352, good, 18, "teald", True, "l", maxw=p.w - 72)
    F.append(f)


QL, QC, QW = 7200, 700, 200


def f13():
    f = Fig("trs13_mondai", 392); f.panels("練習問題：柱と柱、壁と壁の内法を求めよう", ["o"], bottom=392); k = 0.054; X1, X2 = 118, 118 + QL * k; Y2, Y1 = 142, 142 + 3000 * k; h, t = QC * k / 2, QW * k / 2
    f.rect(X1 - t, Y2 - t, X2 - X1 + 2 * t, Y1 - Y2 + 2 * t, "#c3ced9", "navy", 1.6); f.rect(X1 + t, Y2 + t, X2 - X1 - 2 * t, Y1 - Y2 - 2 * t, "#f7fafc", "navy", 1.6); [f.rect(x - h, y - h, 2 * h, 2 * h, COLF, "navy", 2) for x in (X1, X2) for y in (Y2, Y1)]
    for x, n in ((X1, "X1"), (X2, "X2")): f.line(x, 84, x, 340, "teal", 1.8, CHAIN); bubble(f, x, 357, n)
    f.dim(X1, X2, 98, "芯々 7,200", c="teald", size=18); f.dim(X1 + h, X2 - h, Y2 + 32, "（1）柱の内法 ？", c="#b24d0c", size=17); f.dim(X1 + t, X2 - t, Y2 + 82, "（2）壁の内法 ？", c="blue", size=17); X = 580
    for y, s in ((142, "柱：700 mm 角"), (178, "壁：厚さ 200 mm")): f.t(X, y, s, 19, "navy", True, "l")
    f.t(X, 230, "柱も壁も、中心が", 17, "slate", a="l"); f.t(X, 256, "通り芯に合っています", 17, "slate", a="l"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
