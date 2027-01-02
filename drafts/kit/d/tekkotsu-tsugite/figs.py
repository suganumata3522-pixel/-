# -*- coding: utf-8 -*-
"""鉄骨の継手と仕口 — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *; from ks import *
from mech import Beam
F = []
WC, SP, GP, DIA = "#b24d0c", "#cfe0f3", "#a5dccf", "#aebfd0"


class Fig(Fig):
    """数式の記号の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("×", "\\,×\\,").replace("=", "\\,=\\,").replace("≒", "\\,≒\\,").replace("÷", "\\,÷\\,"), *a, **k)


def tg(f, x, y, r=8.5): f.circle(x, y, r, "white", "orange", 4)      # 継手の印
def sg(f, x, y, s=19): f.rect(x - s / 2, y - s / 2, s, s, "blue", "white", 1.8)      # 仕口の印


def splice(f, g, y, H, tf=9, w=52, gap=6, web=True, n=3, out=True):
    """梁継手を横から見た図。g=継ぎ目の中心、w=添え板の片側の長さ"""
    p = [12 + (w - 22) * i / (n - 1) for i in range(n)]
    for yy, s in ((y, -1), (y + H, 1)):
        if out: f.rect(g - w, yy - (7 if s < 0 else 0), 2 * w, 7, SP, "blue", 1.8)
        f.rect(g - w, yy + (tf if s < 0 else -tf - 7), 2 * w, 7, SP, "blue", 1.8)
        for q in (-1, 1):
            for k in p: a, b = (yy - 13, yy + tf + 13) if s < 0 else (yy - tf - 13, yy + 13); f.line(g + q * k, a, g + q * k, b, "navy", 4.4)
    if web: f.rect(g - w * .62, y + tf + 18, w * 1.24, H - 2 * tf - 36, SP, "blue", 1.8); bolts(f, [g - w * .36, g + w * .36], [y + tf + 30 + (H - 2 * tf - 60) * i / 2 for i in range(3)], 4.6, "dot")


def f01():
    f = Fig("tkt01_toha", 480, "継手は、同じ向きに延ばす所。仕口は、向きの違う部材が交わる所です。", "どちらも「部材をつなぐ所」ですが、力の伝わり方と、つくり方が違います。")
    a, b = f.panels(["鉄骨の骨組で見る、継手と仕口", "ちがい"], ["n", "n"], [1.55, 1]); X = [a.x0 + 92, a.x0 + 272, a.x0 + 452]; G, F2, RF = 350, 232, 114
    for x in X: f.line(x, G, x, RF, "navy", 9)
    for y in (F2, RF): f.line(X[0], y, X[2], y, "navy", 7)
    f.line(X[0] - 40, G + 3, X[2] + 40, G + 3, "slate", 2.2); [f.rect(x - 17, G + 3, 34, 13, CONC, "navy", 1.6) for x in X]
    for y in (F2, RF):
        for x in X: sg(f, x, y)
        for i in (0, 1): tg(f, X[i] + 42, y); tg(f, X[i + 1] - 42, y)
    for x in X: tg(f, x, F2 - 38)
    f.t((X[0] + X[1]) / 2, RF - 26, "梁の継手", 17, WC, True); f.leader((X[0] + X[1]) / 2 - 20, RF - 15, X[0] + 48, RF - 7, WC); f.t((X[1] + X[2]) / 2 + 2, 176, "柱の継手", 17, WC, True); f.leader((X[1] + X[2]) / 2 - 34, 182, X[1] + 10, F2 - 38, WC); f.t((X[0] + X[1]) / 2, 292, "仕口", 18, "blue", True); f.leader((X[0] + X[1]) / 2 - 20, 284, X[0] + 10, F2 + 10, "blue")
    x = b.cx; tg(f, b.x0 + 54, 96); f.t(b.x0 + 74, 96, "継手（つぎて）", 19, WC, True, "l"); [f.rect(*q, STEEL, "navy", 2) for q in ((x - 130, 126, 124, 24), (x + 6, 126, 124, 24))]; f.rect(x - 40, 119, 80, 7, SP, "blue", 1.8); f.rect(x - 40, 150, 80, 7, SP, "blue", 1.8); [f.line(x + d, 113, x + d, 163, "navy", 4) for d in (-28, -14, 14, 28)]; f.t(x, 186, "まっすぐ延ばす", 17.5, "navy", True)
    sg(f, b.x0 + 54, 236); f.t(b.x0 + 74, 236, "仕口（しぐち）", 19, "blue", True, "l"); f.rect(x - 20, 262, 40, 104, COLF, "navy", 2.2); [f.rect(*q, STEEL, "navy", 2) for q in ((x - 122, 290, 102, 28), (x + 20, 290, 102, 28))]; f.t(x + 86, 354, "角度をつけて", 16.5, "navy", True); f.t(x + 86, 376, "交わる", 16.5, "navy", True); F.append(f)


def f02():
    f = Fig("tkt02_naze", 480, "継手があるのは、長い部材を、運べる大きさに分けるためです。", "道路を走る車の長さは、荷物を含めて、原則 12 m までです（車両制限令 第3条）。")
    a, b = f.panels(["工場から運ぶ", "現場でつなぐ"], ["n", "t"]); x0, x1, y = a.x0 + 46, a.x1 - 36, 288
    f.rect(x0, y - 12, x1 - x0 - 84, 12, "#5b6b7c", "navy", 1.8); f.poly([(x1 - 76, y), (x1 - 76, y - 84), (x1 - 26, y - 84), (x1, y - 42), (x1, y)], "#e6a15c", "navy", 2.2); f.poly([(x1 - 36, y - 74), (x1 - 28, y - 74), (x1 - 9, y - 42), (x1 - 36, y - 42)], "white", "navy", 1.6)
    for xx in (x0 + 36, x0 + 72, x1 - 124, x1 - 34): f.circle(xx, y + 7, 15, "#4a5868", "navy", 2); f.circle(xx, y + 7, 5, "white", None)
    for i, (l, c) in enumerate(((0, STEEL), (0, "#dfe6ee"), (26, STEEL))): yy = y - 36 - i * 30; f.rect(x0 + 6 + l, yy, x1 - x0 - 106 - 2 * l, 22, c, "navy", 1.8); [f.line(x0 + 6 + l, yy + d, x1 - 100 - l, yy + d, "navy", 1.2) for d in (4, 18)]
    f.line(a.x0 + 16, y + 22, a.x1 - 14, y + 22, "slate", 2); f.dim(x0, x1, y + 48, "12 m まで", "red", 18); f.t(a.cx - 30, 146, "工場でつくった柱や梁", 17, "navy", True); f.t(a.cx, 376, "長すぎると、道路を運べない", 17, "red", True)
    X0, X1 = b.x0 + 44, b.x1 - 44; yb = 232; [colside(f, x, 152, 338, 24) for x in (X0, X1)]; u = (X1 - X0 - 24) / 12; L0, R0 = X0 + 12, X1 - 12
    f.rect(L0, yb, u, 24, "#f0c9a8", "navy", 2); f.rect(R0 - u, yb, u, 24, "#f0c9a8", "navy", 2); f.rect(L0 + u + 4, 168, 10 * u - 8, 24, STEEL, "navy", 2); cx = b.cx; f.line(cx, 92, cx, 112, "slate", 3); f.poly([(cx - 8, 112), (cx + 8, 112), (cx + 5, 124), (cx - 5, 124)], "slate"); [f.line(cx, 124, cx + s * 86, 168, "slate", 2.2) for s in (-1, 1)]; f.t(cx + 18, 108, "クレーンでつる", 16, "slate", a="l")
    for s in (-1, 1): f.arrow(cx + s * 96, 198, cx + s * 96, 228, "teal", 4.4, 12)
    f.dim(L0 + u, R0 - u, yb + 54, "10 m", "navy", 17); [f.line(xx, yb + 26, xx, yb + 60, "navy", 1.2) for xx in (L0 + u, R0 - u)]; f.t(L0 + 8, yb - 16, "1 m", 16.5, WC, True, "l"); f.t(R0 - 8, yb - 16, "1 m", 16.5, WC, True, "r"); f.t(b.cx, 376, "柱の間が 12 m の梁を、3つに分けた例", 17, "teald", True); F.append(f)


def f03():
    f = Fig("tkt03_buhin", 520, "梁の継手は、フランジとウェブを、それぞれ添え板ではさんでボルトで留めます。", "添え板は、スプライスプレートともいいます。「梁」の上下の厚い板がフランジ、間の板がウェブです。")
    a, b = f.panels(["横から見た図", "切り口"], ["n", "t"], [1.6, 1]); y, H, tf, g = 168, 176, 13, a.cx; hside(f, a.x0 + 20, g - 4, y, H, tf, cutl=True); hside(f, g + 4, a.x1 - 20, y, H, tf, cutr=True); splice(f, g, y, H, tf, 92, n=4)
    f.t(g, 96, "外側の添え板", 17.5, "blue", True); f.leader(g - 10, 107, g - 24, y - 6, "blue"); f.t(g + 176, 222, "内側の添え板", 17.5, "blue", True); f.leader(g + 132, 214, g + 84, y + tf + 5, "blue"); f.t(g - 190, 256, "ウェブの添え板", 17, "blue", True); f.leader(g - 132, 256, g - 52, 256, "blue"); f.t(g - 178, 96, "高力ボルト", 17.5, "navy", True); f.leader(g - 148, 107, g - 80, y - 9); f.t(g, 396, "継ぎ目（少しすき間をあける）", 16.5, "slate"); f.leader(g, 385, g, y + H + 9); f.t(a.x0 + 62, 300, "梁", 18, "navy", True); f.t(a.x1 - 62, 300, "梁", 18, "navy", True)
    cx, cy, B, tw, yt = b.cx, 256, 168, 12, 168; f.hsec(cx, cy, H, B, tw, tf)
    for s in (-1, 1):
        yy = cy + s * H / 2; f.rect(cx - B / 2, yy - 8 if s < 0 else yy, B, 8, SP, "blue", 1.8)
        for q in (-1, 1):
            xi = cx + q * 48; yi = yy + tf if s < 0 else yy - tf - 8; f.rect(xi - 33, yi, 66, 8, SP, "blue", 1.8); top, bot = (yy - 8, yy + tf + 8) if s < 0 else (yy - tf - 8, yy + 8)
            for k in (-16, 18): x = xi + k; f.line(x, top - 7, x, bot + 11, "navy", 4); f.rect(x - 8, top - 8, 16, 8, BOLT, "navy", 1.4); f.rect(x - 8, bot, 16, 8, BOLT, "navy", 1.4)
    for q in (-1, 1): f.rect(cx + q * (tw / 2 + 4) - 4, cy - 48, 8, 96, SP, "blue", 1.8)
    for k in (-32, 0, 32): f.line(cx - 24, cy + k, cx + 24, cy + k, "navy", 4); [f.rect(cx + q * 18 - 4, cy + k - 8, 8, 16, BOLT, "navy", 1.4) for q in (-1, 1)]
    f.t(b.cx, 96, "外側 1 枚", 16.5, "blue", True); f.leader(b.cx, 107, b.cx, yt - 9, "blue"); f.t(b.x1 - 52, 232, "内側 2 枚", 16.5, "blue", True); f.leader(b.x1 - 62, 221, cx + 60, yt + tf + 7, "blue"); f.t(b.cx, 396, "両側から、しっかりはさむ", 17, "teald", True); F.append(f)


def f04():
    f = Fig("tkt04_nagare", 460, "力は、左の梁から添え板へ移り、継ぎ目を渡って、右の梁へ戻ります。", "引っ張られる側のフランジを、横から拡大した図です。ボルトは、板どうしを強く押し付けています。")
    f.panels("継ぎ目のまわりの力の流れ", ["n"], divider=False); g, y, t, w = 470, 196, 44, 236; f.rect(70, y, g - 76, t, STEEL, "navy", 2.2); f.rect(g + 6, y, 870 - g - 6 + 0, t, STEEL, "navy", 2.2); [f.rect(g - w, yy, 2 * w, 26, SP, "blue", 2.2) for yy in (y - 26, y + t)]
    xs = (48, 118, 188)
    for q in (-1, 1):
        for k in xs: x = g + q * k; f.rect(x - 7, y - 46, 14, t + 92, "#dbe3ec", "navy", 1.5); f.rect(x - 17, y - 44, 34, 18, BOLT, "navy", 1.6); f.rect(x - 17, y + t + 26, 34, 18, BOLT, "navy", 1.6)
    for k, W_ in ((188, 7), (118, 7), (48, 7)):
        for s in (-1, 1): ym, ye = y + t / 2 + s * 7, y + t / 2 + s * 35; pts = [(70 + 26, ym), (g - k - 30, ym), (g - k - 8, ym + s * 6), (g - k + 10, ye), (g, ye)]; f.curve(pts + [(2 * g - x, v) for x, v in reversed(pts[:-1])], "orange", 2.6)
    f.arrow(66, y + t / 2, 18, y + t / 2, "orange", 6, 17); f.arrow(874, y + t / 2, 922, y + t / 2, "orange", 6, 17); f.t(150, 118, "左の梁の力", 18, WC, True); f.leader(150, 130, 158, y + 10, WC); f.t(790, 118, "右の梁の力", 18, WC, True); f.leader(790, 130, 782, y + 10, WC); f.t(g, 104, "外側の添え板に、力の半分", 17.5, "blue", True); f.leader(g, 115, g, y - 17, "blue"); f.t(g, 336, "内側の添え板に、力の半分", 17.5, "blue", True); f.leader(g, 325, g, y + t + 16, "blue"); f.t(200, 336, "梁のフランジ", 17, "navy", True); f.leader(200, 325, 196, y + t - 6); F.append(f)


def joint(f, xc, y, B, H, tf, xe, x_sp=None, up=66, dn=66):
    """柱（角形鋼管）と通しダイアフラム、梁の一部"""
    colside(f, xc, y - up, y + H + dn, B); xr = xc + B / 2; e, dt = 12, tf + 6; face = xr + e
    [f.rect(xc - B / 2 - e, yy - dt / 2, B + 2 * e, dt, DIA, "navy", 2) for yy in (y + tf / 2, y + H - tf / 2)]; return xr, face


def weldv(f, face, yy, tf, c="#f2a65a", ec=WC): f.poly([(face, yy - tf / 2 - 4), (face + 13, yy - tf / 2 - 4), (face + 5, yy + tf / 2 + 2), (face, yy + tf / 2 + 2)], c, ec, 1.8)


def f05():
    f = Fig("tkt05_bracket", 530, "ブラケット工法は現場でボルト、ノンブラケット工法は現場で溶接します。", "ブラケットは、柱から出した短い梁のことです。どちらも、角形鋼管の柱に通しダイアフラムを使う例です。")
    a, b = f.panels(["ブラケット工法", "ノンブラケット工法"], ["t", "o"]); y, H, tf, B = 176, 136, 12, 74
    for p, k in ((a, 0), (b, 1)):
        xc = p.x0 + 76; xr, face = joint(f, xc, y, B, H, tf, 0); xe = p.x1 - 18
        if k == 0: g = face + 158; f.rect(face, y, g - 4 - face, H, "#f6ddc8", None); [f.line(face, y + d, g - 4, y + d, "navy", 2.2) for d in (0, tf, H - tf, H)]; f.line(g - 4, y, g - 4, y + H, "navy", 2.2); hside(f, g + 4, xe, y, H, tf, cutr=True); splice(f, g, y, H, tf, 54, n=3)
        else: hside(f, face + 2, xe, y, H, tf, cutr=True); plate(f, xr, y + tf + 18, 62, H - 2 * tf - 36, GP, "teald", 1.8); bolts(f, [xr + 46], [y + tf + 30 + i * 25 for i in range(3)], 4.8, "dot")
        [weldv(f, face, yy, tf) for yy in (y + tf / 2, y + H - tf / 2)]; f.t(xc, 246, "柱", 18, "navy", True)
    f.t(a.x0 + 176, 96, "工場で溶接", 17.5, WC, True); f.leader(a.x0 + 156, 107, a.x0 + 134, y - 4, WC); f.t(a.x0 + 316, 130, "現場でボルト", 17.5, "blue", True); f.leader(a.x0 + 304, 141, a.x0 + 292, y - 12, "blue"); x0 = a.x0 + 76 + B / 2; f.dim(x0, a.x0 + 76 + B / 2 + 12 + 158, 352, "ブラケット", WC, 17); f.t(a.cx, 400, "柱に枝が付いた形で運ぶ", 17.5, "navy", True); f.t(a.cx, 426, "現場の溶接が少ない", 16.5, "teald", True)
    f.t(b.x0 + 186, 96, "フランジは現場で溶接", 17.5, WC, True); f.leader(b.x0 + 156, 107, b.x0 + 134, y - 4, WC); f.t(b.x0 + 272, 352, "ウェブは現場でボルト", 17.5, "blue", True); f.leader(b.x0 + 230, 341, b.x0 + 160, y + H - tf - 26, "blue"); f.t(b.cx, 400, "柱と梁を、まっすぐな形で運ぶ", 17.5, "navy", True); f.t(b.cx, 426, "現場の溶接と検査が要る", 16.5, "red", True); F.append(f)


def f06():
    f = Fig("tkt06_ichi", 520, "継手は、曲げの大きい梁の端から、少し離した所に置きます。", "長さ 8 m、両端を固定した梁の例です。赤い図の高さが、曲げの大きさを表します。")
    a, b = f.panels(["ふだんの重さ（30 kN/m）", "地震の力"], ["n", "o"]); q = Beam(8, [(0, "fix"), (8, "fix")], [("w", 0, 8, 30)]).solve()
    for p, k in ((a, 0), (b, 1)):
        x0, x1 = p.x0 + 58, p.x1 - 58; s = (x1 - x0) / 8; yb, y0 = 138, 296; [f.rect(x - (22 if x == x0 else 0), yb - 32, 22, 62, COLF, "navy", 2) for x in (x0, x1)]; f.rect(x0, yb - 11, x1 - x0, 22, STEEL, "navy", 2); [(f.rect(x0 + v * s - 9, yb - 16, 18, 32, SP, "blue", 2)) for v in (1, 7)]; f.line(x0, y0, x1, y0, "navy", 3)
        M = (lambda x: float(q.at("M", x))) if k == 0 else (lambda x: 200 * (x - 4) / 4); sc = .46; pts = [(x0 + 8 * s * i / 80, y0 + M(8 * i / 80) * sc) for i in range(81)]; f.poly([(x0, y0)] + pts + [(x1, y0)], "#f9d9d3", None); f.curve(pts, "red", 2.8)
        for v in (1, 7): f.line(x0 + v * s, yb + 18, x0 + v * s, y0 + M(v) * sc, "blue", 2, "5 4")
        if k == 0: f.udl(x0, x1, yb - 14, 22, None, w=2); f.t(x0 + 6, y0 - 160 * sc - 14, "160", 17.5, "red", True); f.t(x1 - 6, y0 - 160 * sc - 14, "160", 17.5, "red", True); f.t(x0 + s + 12, y0 - 55 * sc - 8, "55", 17.5, "blue", True, "l"); f.t(x1 - s - 12, y0 - 55 * sc - 8, "55", 17.5, "blue", True, "r"); f.t(p.cx, y0 + 80 * sc + 18, "80 kN·m", 17, "red", True)
        else: f.t(x0 - 8, y0 - 200 * sc + 6, "200", 17.5, "red", True, "r"); f.t(x1 + 8, y0 + 200 * sc - 6, "200", 17.5, "red", True, "l"); f.t(x0 + s + 12, y0 - 150 * sc - 4, "150", 17.5, "blue", True, "l"); f.t(x1 - s - 12, y0 + 150 * sc + 6, "150", 17.5, "blue", True, "r"); f.hload(x0 - 26, yb, 30, None)
        f.t(p.cx, 410, ("端から 1 m で、曲げは約3分の1", "端から 1 m で、曲げは4分の3")[k], 17.5, "blue", True)
    f.t(a.cx + 4, 188, "継手は、端から 1 m の所", 16.5, "blue", True); f.leader(a.cx - 62, 177, a.x0 + 58 + 43 + 8, yb + 10, "blue"); F.append(f)


def f07():
    f = Fig("tkt07_filler", 440, "厚さが違うときは、フィラープレートで、すき間を埋めます。", "すき間が 1 mm を超えるときに入れます（公共建築工事標準仕様書 7章4節）。")
    a, b = f.panels(["そのまま締めた場合", "フィラーを入れた場合"], ["r", "t"])
    for p, k in ((a, 0), (b, 1)):
        g, y, t1, t2 = p.cx, 220, 40, 26; f.rect(p.x0 + 22, y, g - 5 - p.x0 - 22, t1, STEEL, "navy", 2); f.rect(g + 5, y, p.x1 - 22 - g - 5, t2, STEEL, "navy", 2); f.rect(g - 130, y - 22, 260, 22, SP, "blue", 2)
        f.rect(g - 130, y + t1, 260, 22, SP, "blue", 2)
        if k: f.rect(g + 8, y + t2, 122, t1 - t2, "#f4d58a", "orange", 2)
        else: f.rect(g + 6, y + t2 + 1, 124, t1 - t2 - 2, "white", "red", 1.8, dash="5 4")
        for d in (-96, -46, 46, 96): x = g + d; f.rect(x - 5, y - 36, 10, t1 + 72, "#dbe3ec", "navy", 1.4); f.rect(x - 14, y - 36, 28, 14, BOLT, "navy", 1.5); f.rect(x - 14, y + t1 + 22, 28, 14, BOLT, "navy", 1.5)
        f.t(p.x0 + 62, 148, "厚い梁", 17, "navy", True); f.t(p.x1 - 62, 148, "薄い梁", 17, "navy", True); f.leader(p.x0 + 62, 159, p.x0 + 54, y + 12); f.leader(p.x1 - 62, 159, p.x1 - 50, y + 10)
        f.t(g + 76, 326, ("すき間", "フィラープレート")[k], 17.5, ("red", WC)[k], True); f.leader(g + 72, 315, g + 70, y + t2 + 8, ("red", WC)[k])
    f.t(a.cx, 116, "ボルトの押す力が、すき間で逃げる", 17, "red", True); f.t(b.cx, 116, "板がぴったり密着し、力が伝わる", 17, "teald", True); F.append(f)


def cbox(f, x, y0, y1, w=92, top=False, bot=False):
    f.rect(x - w / 2, y0, w, y1 - y0, COLF, None); [f.line(x + s * w / 2, y0, x + s * w / 2, y1, "navy", 2.6) for s in (-1, 1)]
    for yy, c in ((y0, top), (y1, bot)):
        if c: f.poly([(x - w / 2 - 7, yy), (x - 12, yy), (x - 5, yy - 7), (x + 5, yy + 7), (x + 12, yy), (x + w / 2 + 7, yy)], "none", "navy", 2.2, closed=False)
        else: f.line(x - w / 2, yy, x + w / 2, yy, "navy", 2.6)


def f08():
    f = Fig("tkt08_hashira", 480, "柱の継手は、ピースで仮に留めてから溶接し、最後にピースを切り取ります。", "エレクションピースは、組み立てる間だけ使う、仮の板です。")
    ps = f.panels(["① 仮に留める", "② 溶接する", "③ 仕上げる"], ["n", "o", "t"]); yj = 232
    for k, p in enumerate(ps):
        x = p.cx - (18 if k < 2 else 0); up = 0; cbox(f, x, 92, yj - 5 - up, top=True); cbox(f, x, yj + 5, 352, bot=True)
        if k < 2:
            for s in (-1, 1):
                xx = x + s * 46; [f.rect(xx if s > 0 else xx - 24, yy, 24, 44, GP, "teald", 1.8) for yy in (yj - 54, yj + 10)]; f.rect(xx + (6 if s > 0 else -20), yj - 46, 14, 92, SP, "blue", 1.8); bolts(f, [xx + s * 13], [yj - 32, yj + 32], 5, "dot")
        if k == 0: f.t(x + 122, 158, "ピース", 17.5, "teald", True); f.leader(x + 112, 169, x + 66, yj - 40, "teal"); f.t(x + 122, 300, "ボルト", 17, "blue", True); f.leader(x + 110, 290, x + 63, yj + 34, "blue"); f.t(x, 148, "上の柱", 17, "navy", True); f.t(x, 318, "下の柱", 17, "navy", True)
        if k: f.rect(x - 46, yj - 6, 92, 12, "#f2a65a", WC, 2)
        if k == 1: f.t(x + 122, 158, "現場溶接", 17.5, WC, True); f.leader(x + 104, 169, x + 30, yj - 4, WC)
        if k == 2: [f.line(x + s * 48, yy, x + s * 48, yy + 40, "teal", 4, "4 4") for s in (-1, 1) for yy in (yj - 52, yj + 12)]; f.t(x + 88, 168, "外した跡", 16.5, "teald", True); f.leader(x + 78, 179, x + 50, yj - 36, "teal")
        f.t(p.cx, 384, ("高力ボルトで、全数を締める", "まわりを、全部溶接する", "ピースを取り、検査する")[k], 16.5, "navy", True)
    F.append(f)


def f09():
    f = Fig("tkt09_hashira_ichi", 520, "柱の継手は、床から 1 m 前後の、作業しやすい高さに置くことが多いです。", "高さは目安です。右の数字は、柱の端の曲げを 100 とした大きさです。")
    a, b = f.panels(["床に立って作業できる高さ", "地震のときの、柱の曲げ"], ["t", "n"]); y0, s = 380, 66; x = a.cx - 30
    f.rect(a.x0 + 30, y0, a.w - 60, 18, CONC, "navy", 2); f.rect(a.x0 + 30, y0 - 4 * s, a.w - 60, 14, CONC, "navy", 2); cbox(f, x, y0 - 4 * s + 14, y0, 46); f.rect(x - 26, y0 - s - 5, 52, 10, "#f2a65a", WC, 2); person(f, x + 92, y0, 1.7 * s); f.vdim(x - 62, y0 - s, y0, "約1 m", "blue", 18, "l"); f.t(x + 96, y0 - 3 * s + 6, "柱の継手", 17.5, WC, True); f.leader(x + 72, y0 - 3 * s + 17, x + 22, y0 - s - 7, WC)
    x = b.cx - 20; f.line(x, y0, x, y0 - 4 * s, "navy", 8); [f.rect(x - 92, yy, 184, 14, CONC, "navy", 1.8) for yy in (y0, y0 - 4 * s - 14)]; k = .92; f.poly([(x, y0), (x + 100 * k, y0), (x - 100 * k, y0 - 4 * s), (x, y0 - 4 * s)], "#f9d9d3", None); f.line(x + 100 * k, y0, x - 100 * k, y0 - 4 * s, "red", 2.8); f.line(x, y0, x, y0 - 4 * s, "navy", 7); f.line(x - 20, y0 - s, x + 92, y0 - s, "blue", 2, "5 4"); tg(f, x, y0 - s); f.t(x + 100 * k + 12, y0 - 12, "100", 18, "red", True, "l"); f.t(x + 100, y0 - s, "50", 18, "blue", True, "l"); f.t(x - 100 * k - 10, y0 - 4 * s + 12, "100", 18, "red", True, "r"); f.t(x + 104, y0 - 2 * s - 8, "真ん中は 0", 16.5, "navy"); f.leader(x + 62, y0 - 2 * s - 6, x + 5, y0 - 2 * s); F.append(f)


def f10():
    f = Fig("tkt10_shiguchi", 480, "仕口には、柱と大梁、大梁と小梁、ブレースの端などがあります。", "柱の脚も部材が交わる所ですが、ふつうは「柱脚」と呼び、仕口と分けて設計します。")
    ps = f.panels(["柱と大梁", "大梁と小梁", "ブレースの端", "柱脚（別に扱う）"], ["t", "t", "t", "n"], size=20, gap=16); y = 214
    p = ps[0]; xc = p.cx - 44; xr, face = joint(f, xc, y - 50, 50, 100, 9, 0, up=42, dn=42); hside(f, face, p.x1 - 10, y - 50, 100, 9, cutr=True); [weldv(f, face, yy, 9) for yy in (y - 45.5, y + 45.5)]
    p = ps[1]; f.hsec(p.cx - 42, y, 120, 76, 8, 10); x0 = p.cx - 38; f.poly([(x0, y - 50), (x0 + 74, y - 50), (x0 + 74, y + 34), (x0, y + 34)], GP, "teald", 1.8); xs = p.cx + 8; f.rect(xs, y - 42, p.x1 - 12 - xs, 72, STEEL, None, op=.9); [f.line(xs, yy, p.x1 - 12, yy, "navy", 2) for yy in (y - 42, y - 34, y + 22, y + 30)]; f.line(xs, y - 42, xs, y + 30, "navy", 2); zig(f, p.x1 - 12, y - 42, y + 30); bolts(f, [xs + 16], [y - 20, y - 2, y + 14], 4.4, "dot")
    p = ps[2]; xc = p.cx - 60; f.rect(xc - 16, 116, 32, 200, COLF, "navy", 2.2); f.rect(xc + 16, 116, 130, 30, STEEL, "navy", 2); f.poly([(xc + 16, 146), (xc + 92, 146), (xc + 92, 176), (xc + 52, 222), (xc + 16, 222)], GP, "teald", 2); a = math.radians(52); u = (math.cos(a), math.sin(a)); c0 = (xc + 52, 172); w = 8; P = lambda q, v: (c0[0] + u[0] * q - u[1] * v, c0[1] + u[1] * q + u[0] * v); f.poly([P(-6, -w), P(140, -w), P(140, w), P(-6, w)], STEEL, "navy", 2); [f.circle(*P(q, 0), 4, BOLT, "navy", 1.4) for q in (6, 22, 38)]
    p = ps[3]; x = p.cx; f.rect(x - 26, 110, 52, 138, COLF, "navy", 2.2); f.rect(x - 62, 248, 124, 14, GP, "teald", 2); f.rect(x - 62, 262, 124, 8, "#eee6d6", "navy", 1.4); f.rect(x - 78, 270, 156, 56, CONC, "navy", 2); [anchor(f, x + s * 46, 248, 316, 7, "plate", 1, 8) for s in (-1, 1)]
    for p, t1, t2 in zip(ps, ("ダイアフラムと溶接", "ガセットとボルト", "ガセットとボルト", "ベースプレートと"), ("で、曲げも伝える", "で、せん断力を伝える", "で、軸力を伝える", "アンカーボルト")): f.t(p.cx, 350, t1, 16.5, "navy", True); f.t(p.cx, 374, t2, 16.5, "navy")
    F.append(f)


def f11():
    f = Fig("tkt11_rei", 500, "フランジの力を、ボルト1本の力で割ると、必要な本数が分かります。", "H-400×200×8×13 の梁の継手を、真上と横から見た図です。長さの縮尺は、正確ではありません。")
    a, b = f.panels(["真上から見た上フランジ", "横から見た図"], ["n", "t"], [1, 1.1]); g, y = a.cx, 232; f.rect(a.x0 + 18, y - 62, g - 4 - a.x0 - 18, 124, STEEL, "navy", 2); f.rect(g + 4, y - 62, a.x1 - 18 - g - 4, 124, STEEL, "navy", 2); f.rect(g - 92, y - 62, 184, 124, SP, "blue", 2.2); f.line(g, y - 62, g, y + 62, "navy", 1.6, "5 4"); bolts(f, [g - 68, g - 30, g + 30, g + 68], [y - 36, y + 36], 9, "hex"); f.t(g, 112, "外側の添え板 200×9", 17, "blue", True); f.leader(g, 123, g, y - 56, "blue"); f.t(a.cx, 336, "継ぎ目の片側に 4 本（M20）", 17.5, "navy", True); f.t(a.cx, 366, "内側にも、添え板 80×9 を2枚", 16.5, "blue")
    g, y, H, tf = b.cx - 8, 150, 150, 12; hside(f, b.x0 + 66, g - 4, y, H, tf, cutl=True); hside(f, g + 4, b.x1 - 66, y, H, tf, cutr=True); splice(f, g, y, H, tf, 70, n=2); f.arrow(b.x0 + 62, y + 6, b.x0 + 14, y + 6, "teal", 5.5, 15); f.arrow(b.x1 - 62, y + 6, b.x1 - 14, y + 6, "teal", 5.5, 15); f.arrow(b.x0 + 14, y + H - 6, b.x0 + 62, y + H - 6, "purple", 5.5, 15); f.arrow(b.x1 - 14, y + H - 6, b.x1 - 62, y + H - 6, "purple", 5.5, 15)
    f.t(b.x0 + 58, y - 20, "引張 310 kN", 17, "teald", True); f.t(b.x0 + 58, y + H + 24, "圧縮 310 kN", 17, "purple", True); f.vdim(b.x0 + 86, y + 6, y + H - 6, "387 mm", "navy", 16, "r"); f.eq(b.cx, 352, r"120÷0.387≒310\,kN", 21, "navy"); f.eq(b.cx, 388, r"310÷141≒2.2", 21, "navy"); F.append(f)


def f12():
    f = Fig("tkt12_machigai", 560, "添え板は両側に、継手は小梁とずらして、ボルトは溶接より先に締めます。", "上の段が間違えやすい例、下の段が正しい例です。")
    ps = f.panels(["添え板が片側だけ", "小梁とぶつかる", "溶接を先にする"], ["r", "r", "r"], size=19.5)
    for p in ps: f.rect(p.x0 + 4, 64, p.w - 8, 196, "#fdf1ed", None); f.rect(p.x0 + 4, 268, p.w - 8, 200, "#e9f6f1", None); f.cross(p.x0 + 24, 86); f.check(p.x0 + 24, 292)
    for ok, yy in ((0, 156), (1, 362)):
        col = "teald" if ok else "red"; p = ps[0]; g = p.cx; f.rect(g - 118, yy, 114, 24, STEEL, "navy", 2); f.rect(g + 4, yy, 114, 24, STEEL, "navy", 2); f.rect(g - 72, yy - 14, 144, 14, SP, "blue", 2); f.rect(g - 72, yy + 24, 144, 14, SP, "blue", 2) if ok else None
        for d in (-52, -24, 24, 52): b = yy + (38 if ok else 24); f.rect(g + d - 4, yy - 24, 8, b - yy + 34, "#dbe3ec", "navy", 1.3); f.rect(g + d - 10, yy - 24, 20, 10, BOLT, "navy", 1.4); f.rect(g + d - 10, b, 20, 10, BOLT, "navy", 1.4)
        f.t(g, yy + 74, "ボルトが受ける面は1つ" if not ok else "面が2つになり、力も2倍", 16.5, col, True)
        p = ps[1]; x0, x1 = p.x0 + 26, p.x1 - 26; y = yy - 36; hside(f, x0, x1, y, 82, 8, cutl=True, cutr=True); g = p.cx - (44 if ok else 0); f.line(g, y, g, y + 82, "navy", 2); splice(f, g, y, 82, 8, 34, n=2, web=False); f.rect(g - 24, y + 20, 48, 42, SP, "blue", 1.8); f.hsec(p.cx + (62 if ok else 0), y + 41, 58, 40, 6, 7, "#f0c9a8", WC); f.t(p.cx, yy + 74, "添え板が、小梁に当たる" if not ok else "小梁の位置から、ずらす", 16.5, col, True)
        p = ps[2]; xc = p.x0 + 74; y = yy - 48; xr, face = joint(f, xc, y, 44, 92, 9, 0, up=16, dn=14); hside(f, face + 2, p.x1 - 20, y, 92, 9, cutr=True); plate(f, xr, y + 22, 50, 48, GP, "teald", 1.8); bolts(f, [xr + 36], [y + 34, y + 58], 4.6, "dot"); [weldv(f, face, q, 9) for q in (y + 4.5, y + 87.5)]; n1, n2 = ("①", "②") if not ok else ("②", "①"); f.t(face + 30, y - 16, n1 + " 溶接", 16.5, WC, True, "l"); f.t(face + 58, y + 47, n2 + " ボルト", 16.5, "blue", True, "l"); f.t(p.cx, yy + 76, "熱で板がゆがむ" if not ok else "締めてから、溶接する", 16.5, col, True)
    F.append(f)


def f13():
    f = Fig("tkt13_mondai", 410, None); a, b = f.panels(["問1　ア〜エは、何という所？", "問2　ボルトは何本？"], ["o", "o"], [1.25, 1]); X = [a.x0 + 90, a.x0 + 290, a.x0 + 450]; G, F2, RF = 336, 226, 116; [f.line(x, G, x, RF, "navy", 9) for x in X[:2]]; f.line(X[0], RF, X[1] + 120, RF, "navy", 7); f.line(X[0], F2, X[1] + 120, F2, "navy", 7); f.line(X[0] - 36, G + 3, X[1] + 130, G + 3, "slate", 2.2); zig(f, X[1] + 120, RF - 14, RF + 14); zig(f, X[1] + 120, F2 - 14, F2 + 14)
    for x, y, n, dx, dy in ((X[0] + 50, RF, "ア", 0, -26), (X[1], F2, "イ", 26, 28), (X[0], F2 - 40, "ウ", -30, 0), (X[0], G, "エ", -32, -12)): f.circle(x, y, 9, "white", "red", 3.6); f.t(x + dx, y + dy, n, 21, "red", True)
    f.t(b.cx, 92, "梁の継手にかかる曲げ", 16.5, "slate"); f.t(b.cx, 118, "200 kN·m（短期）", 19, "navy", True); f.hsec(b.cx - 64, 226, 150, 62, 6, 9); f.vdim(b.cx - 18, 155.5, 296.5, "484 mm", "navy", 16.5, "r"); f.t(b.cx + 62, 178, "H-500×200", 16.5, "navy", a="m"); f.t(b.cx, 334, "ボルト M22（F10T）・2面摩擦", 17, "navy", True); f.t(b.cx, 362, "1本あたり 171 kN（短期）", 17, "navy", True); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
