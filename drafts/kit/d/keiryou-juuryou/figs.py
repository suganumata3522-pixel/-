# -*- coding: utf-8 -*-
"""軽量鉄骨造と重量鉄骨造の違い — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *; from ks import *
F = []
WC = "#b24d0c"
# 軽量＝緑、重量＝紺（記事を通して同じ）
LT, LF, HV, HF = "#0b7f6b", "#d3ebe4", "#1b4f8a", "#cfdcec"


class Fig(Fig):
    """数式の記号の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("×", "\\,×\\,").replace("=", "\\,=\\,").replace("≒", "\\,≒\\,").replace("÷", "\\,÷\\,"), *a, **k)


def sup(f, x0, x1, y):
    for x in (x0, x1): f.poly([(x, y), (x - 11, y + 18), (x + 11, y + 18)], "white", "green", 2.4)


def phone(f, x, yb, s): f.rect(x, yb - 150 * s, 72 * s, 150 * s, "#5b6b7d", "navy", 1.6, rx=7); f.rect(x + 4, yb - 150 * s + 9, 72 * s - 8, 150 * s - 20, "#e7eef5", None, rx=2)


def cwall(f, x, y, w, h, n, c, sw):      # 壁の中のブレース（×）
    f.line(x, y, x + w, y + h, c, sw); f.line(x, y + h, x + w, y, c, sw)


def f01():
    f = Fig("kjt01_toha", 490, "軽量鉄骨造は薄い鋼材、重量鉄骨造は厚い鋼材で骨組みをつくります。", "柱を上から見た切り口の例です。左右とも、同じ縮尺で描いています。")
    a, b = f.panels(["軽量鉄骨造", "重量鉄骨造"], ["t", "n"]); s = .74; yb = 312
    for p, H, t, c, fl, cx, s1 in ((a, 80, 3.2, LT, LF, a.cx - 40, "薄い鋼材を使う"), (b, 250, 9, HV, HF, b.cx - 44, "厚い鋼材を使う")):
        w = H * s; boxsec(f, cx, yb - w / 2, w, w, max(t * s, 2.4), 6 if H > 100 else 3, fill=c, c=c, sw=1); phone(f, p.x1 - 92, yb, s); f.t(p.x1 - 92 + 36 * s, yb + 20, "スマホ", 15.5, "slate"); f.dim(cx - w / 2, cx + w / 2, yb + 24, f"{H} mm", c, 17); f.t(p.cx - 20, 380, s1, 19, c, True)
        tx = cx - w / 2; f.t(p.x0 + 20, 110, f"厚さ {t:g} mm", 19, c, True, "l"); f.leader(p.x0 + 78, 122, tx + max(t * s, 2.4) / 2, yb - w * .62, c)
    F.append(f)


def f02():
    f = Fig("kjt02_sakaime", 500, "「6 mm」は呼び方の目安です。税や告示では、別の厚さで区切ります。", "ちょうど 6 mm をどちらに入れるかは、資料によって違います。")
    f.panels("鋼材の板の厚さと、区切り方", ["n"], divider=False); x0, s = 192, 49.5; X = lambda v: x0 + v * s
    for v in range(0, 15, 2): f.line(X(v), 363, X(v), 372, "navy", 2); f.t(X(v), 388, f"{v}" + (" mm" if v == 14 else ""), 16, "slate")
    f.line(X(0), 372, X(14), 372, "navy", 2)
    def row(y, name, segs):
        f.t(x0 - 14, y, name, 16.5, "navy", True, "r")
        for u, v, s1, fl, c, sz in segs: f.rect(X(u) + 1, y - 21, (v - u) * s - 2, 42, fl, c, 1.6, rx=3); s1 and f.t((X(u) + X(v)) / 2, y, s1, sz, c, True)
    row(112, "ふだんの呼び方", [(0, 6, "軽量鉄骨", LF, LT, 19), (6, 14, "重量鉄骨", HF, HV, 19)])
    row(176, "税の耐用年数", [(0, 3, "3 mm 以下", "#f6ead6", "#8a5a1e", 16.5), (3, 4, "", "#ecd2a8", "#8a5a1e", 15), (4, 14, "4 mm を超える", "#e0b878", "#6d4414", 16.5)])
    row(240, "国の告示", [(.4, 2.3, "", "#e6dcf3", "#6b4aa0", 15)]); f.t(X(2.3) + 12, 240, "薄板軽量形鋼造（0.4 mm 以上 2.3 mm 未満）", 16.5, "#6b4aa0", True, "l")
    f.t(x0 - 14, 306, "鋼材の例", 16.5, "navy", True, "r")
    for v, s1, c, dy in ((2.3, "C形鋼 2.3", LT, 1), (3.2, "細い角の柱 3.2", LT, -1), (9, "太い角の柱 9", HV, 1), (13, "H形鋼のフランジ 13", HV, 1)): f.circle(X(v), 306, 7.5, c, "white", 2); f.t(X(v) + (0 if dy > 0 else 16), 306 + 26 * dy, s1, 16, c, True, "m" if dy > 0 else "l")
    f.t(X(3.5), 176, "3〜4", 14.5, "#6d4414", True); F.append(f)


def f03():
    f = Fig("kjt03_honegumi", 500, "軽量はブレースで、重量は太い柱と梁で、横の力に耐えるのが一般的です。", "地震や強い風の力を、横の矢印で表しました。どちらの骨組みにも、例外があります。")
    a, b = f.panels(["軽量鉄骨造：ブレースで支える", "重量鉄骨造：柱と梁で支える"], ["t", "n"]); yb, h = 348, 104
    x0, n, w = a.x0 + 82, 5, 62; X = [x0 + i * w for i in range(n + 1)]
    for i in (0, 4):
        for k in (0, 1): cwall(f, X[i], yb - (k + 1) * h, w, h, 1, "#c0392b", 2.6)
    [f.line(x, yb, x, yb - 2 * h, LT, 4.2) for x in X]; [f.line(X[0] - 2, yb - k * h, X[-1] + 2, yb - k * h, LT, 4.6) for k in (1, 2)]; f.line(a.x0 + 46, yb, a.x1 - 20, yb, "slate", 2.4); [f.arrow(a.x0 + 18, yb - k * h, X[0] - 8, yb - k * h, "orange", 5.5, 14) for k in (1, 2)]
    f.t(a.cx + 20, 112, "ブレース（斜めの材）が引っ張る", 17, "red", True); f.leader(a.cx - 40, 123, X[0] + w * .78, yb - 2 * h + h * .22, "red"); f.t(a.cx + 20, 376, "細い柱を、短い間隔で並べる", 17.5, LT, True)
    x0, w = b.x0 + 88, 148; X = [x0 + i * w for i in range(3)]
    for k in (1, 2): f.rect(X[0] - 8, yb - k * h - 8, 2 * w + 16, 16, HF, HV, 2)
    for x in X: f.rect(x - 11, yb - 2 * h - 8, 22, 2 * h + 8, HF, HV, 2.2)
    for x in X:
        for k in (1, 2): f.rect(x - 11, yb - k * h - 8, 22, 16, HV, HV, 1)
    f.line(b.x0 + 46, yb, b.x1 - 20, yb, "slate", 2.4); [f.arrow(b.x0 + 18, yb - k * h, X[0] - 16, yb - k * h, "orange", 5.5, 14) for k in (1, 2)]; f.t(b.cx + 10, 112, "つなぎ目を、しっかり固める", 17, HV, True); f.leader(b.cx + 10, 123, X[1], yb - 2 * h - 6, HV); f.t(b.cx + 20, 376, "太い柱を、長い間隔で立てる", 17.5, HV, True); F.append(f)


def f04():
    f = Fig("kjt04_madori", 520, "重量鉄骨造は、柱の間が広く、仕切りの壁を動かしやすくなります。", "同じ大きさの建物を、上から見た図です。壁と柱の位置は、説明のための例です。")
    a, b = f.panels(["軽量鉄骨造", "重量鉄骨造"], ["t", "n"]); s = 37; yt = 134; BW, BH = 10 * s, 6 * s
    x0 = a.cx - BW / 2; f.rect(x0, yt, BW, BH, "#f8fbfa", "#9fb3c6", 5); f.line(x0 + 6 * s, yt, x0 + 6 * s, yt + BH, "#9fb3c6", 5); f.line(x0, yt + 3 * s, x0 + 6 * s, yt + 3 * s, "#9fb3c6", 5)
    for p, q in (((0, 0), (2, 0)), ((8, 0), (10, 0)), ((0, 6), (2, 6)), ((8, 6), (10, 6)), ((0, 1), (0, 3)), ((10, 2), (10, 4)), ((6, 4), (6, 6)), ((2, 3), (4, 3))): f.line(x0 + p[0] * s, yt + p[1] * s, x0 + q[0] * s, yt + q[1] * s, "#c0392b", 8)
    pts = {(x, y) for x in range(0, 11, 2) for y in (0, 6)} | {(x, y) for x in (0, 10) for y in (2, 4)} | {(x, 3) for x in (0, 2, 4, 6)} | {(6, 2), (6, 4)}
    [f.rect(x0 + x * s - 5, yt + y * s - 5, 10, 10, LT, "white", 1) for x, y in sorted(pts)]; f.t(a.cx, 106, "赤い壁：ブレース入り。動かせない", 17, "red", True); f.t(a.cx, 384, "細い柱が、壁の中にたくさんある", 17, LT, True)
    x0 = b.cx - BW / 2; f.rect(x0, yt, BW, BH, "#f6f9fc", "#9fb3c6", 5); f.line(x0 + 5 * s, yt + 8, x0 + 5 * s, yt + BH - 8, "slate", 3, "9 6"); f.line(x0 + 4, yt + 3 * s, x0 + 5 * s, yt + 3 * s, "slate", 3, "9 6")
    for x in (0, 5, 10):
        for y in (0, 6): f.rect(x0 + x * s - 12, yt + y * s - 12, 24, 24, HV, "white", 1.4)
    f.t(b.cx, 106, "点線の壁：ただの仕切り。動かしやすい", 17, "slate", True); f.t(b.cx, 384, "太い柱が、少しだけある", 17, HV, True); f.dim(x0, x0 + 5 * s, 376 - 384 + 404 + 6, "5 m", HV, 16.5) if 0 else None; f.arrow(x0 + 6.6 * s, yt + 4.2 * s, x0 + 5.3 * s, yt + 4.2 * s, "orange", 4, 12); f.arrow(x0 + 3.4 * s, yt + 4.2 * s, x0 + 4.7 * s, yt + 4.2 * s, "orange", 4, 12); F.append(f)


def f05():
    f = Fig("kjt05_tsukurikata", 470, "薄い鋼材は常温で曲げてつくり、H形鋼は熱いうちに延ばしてつくります。", "つくり方の代表例です。形は、切り口で描いています。")
    a, b = f.panels(["軽量形鋼（C形鋼など）", "重量鉄骨のH形鋼"], ["t", "n"]); y = 222
    xs = [a.x0 + 76, a.cx + 4, a.x1 - 70]; f.rect(xs[0] - 50, y - 3, 100, 6, LT, None); w, h, t = 76, 38, 6
    f.poly([(xs[1] - w / 2, y - h / 2), (xs[1] - w / 2, y + h / 2), (xs[1] + w / 2, y + h / 2), (xs[1] + w / 2, y - h / 2)], "none", LT, t, closed=False); f.poly([(xs[2] - w / 2 + 18, y - h / 2), (xs[2] - w / 2, y - h / 2), (xs[2] - w / 2, y + h / 2), (xs[2] + w / 2, y + h / 2), (xs[2] + w / 2, y - h / 2), (xs[2] + w / 2 - 18, y - h / 2)], "none", LT, t, closed=False)
    f.arrow(xs[0] + 58, y, xs[1] - w / 2 - 12, y, "orange", 5, 14); f.arrow(xs[1] + w / 2 + 12, y, xs[2] - w / 2 - 12, y, "orange", 5, 14); [f.t(x, 296, s1, 17, "navy", True) for x, s1 in zip(xs, ("薄い板", "両側を曲げる", "ふちを折る"))]
    f.circle(xs[1], y - 8, 20, "#e3e9ef", "slate", 2); f.circle(xs[1], y + 42, 18, "#e3e9ef", "slate", 2)
    f.t(a.cx, 118, "常温のまま、少しずつ曲げる", 18, LT, True); f.t(a.cx, 346, "薄い板でも、形の力で強くなる", 17, "navy")
    xs = [b.x0 + 70, b.cx, b.x1 - 76]; f.rect(xs[0] - 36, y - 34, 72, 68, "#e8622a", "#b0301a", 2, rx=5); [f.line(xs[0] + d, y - 42, xs[0] + d + 5, y - 58, "red", 2.4) for d in (-22, 0, 22)]
    f.rect(xs[1] - 50, y - 13, 100, 26, "#ef8a4a", "#b0301a", 1.6); f.circle(xs[1], y - 40, 26, "#e3e9ef", "slate", 2.2); f.circle(xs[1], y + 40, 26, "#e3e9ef", "slate", 2.2); f.hsec(xs[2], y, 92, 72, 8, 11, HF, HV)
    f.arrow(xs[0] + 42, y, xs[1] - 56, y, "orange", 5, 14); f.arrow(xs[1] + 56, y, xs[2] - 44, y, "orange", 5, 14); [f.t(x, 308, s1, 17, "navy", True) for x, s1 in zip(xs, ("鋼のかたまり", "ローラーで延ばす", "H形にする"))]; f.t(b.cx, 118, "赤くなるまで熱して、延ばす", 18, "red", True); f.t(b.cx, 346, "厚い板を、ひと続きでつくれる", 17, "navy"); F.append(f)


def f06():
    f = Fig("kjt06_hari_danmen", 510, "重さは約 5.5 倍ですが、曲げに耐える力は約 11 倍になります。", "梁の切り口の例です。同じ縮尺で、どちらも長い期間の荷重に対する値です。")
    a, b = f.panels(["軽量鉄骨の梁の例", "重量鉄骨の梁の例"], ["t", "n"]); s = .55; yb = 356
    for p, H, B, tw, tf, c, fl, w1, m1 in ((a, 200, 100, 3.2, 4.5, LT, LF, "11.9 kg/m", "16.3 kN·m"), (b, 400, 200, 8, 13, HV, HF, "66.0 kg/m", "186 kN·m")):
        cx = p.x0 + 132; h, w = H * s, B * s; f.hsec(cx, yb - h / 2, h, w, max(tw * s, 2), max(tf * s, 2.7), c, c); f.vdim(cx - w / 2 - 20, yb - h, yb, f"{H}", c, 16.5, "l"); f.dim(cx - w / 2, cx + w / 2, yb + 20, f"{B}", c, 16.5); f.t(p.x0 + 20, 100, f"H-{H}×{B}×{tw:g}×{tf:g}", 18, c, True, "l")
        x = p.x1 - 108; f.t(x, 186, "1 m の重さ", 16.5, "slate"); f.t(x, 212, w1, 22, c, True); f.t(x, 278, "曲げに耐える力", 16.5, "slate"); f.t(x, 304, m1, 22, c, True); f.line(x - 84, 246, x + 84, 246, "#c6d0da", 1.4)
    F.append(f)


def f07():
    f = Fig("kjt07_nagasa", 480, "この例では、軽量の梁は 3.6 m、重量の梁は 11.4 m まで届きます。", "1 m あたり 10 kN の重さをのせて、折れず、下がりすぎない長さです。縮尺は同じです。")
    f.panels("梁が届く長さ", ["n"], divider=False); x0, s = 120, 62; X = lambda v: x0 + v * s
    for L, H, y, c, fl, nm in ((3.6, 200, 152, LT, LF, "軽量 H-200×100×3.2×4.5"), (11.4, 400, 306, HV, HF, "重量 H-400×200×8×13")):
        h = H / 1000 * s; n = round(L / .6); [f.arrow(X(L * i / n), y - 34, X(L * i / n), y - 3, "orange", 2.8, 8) for i in range(n + 1)]; f.rect(X(0), y, L * s, h, fl, c, 2.2); sup(f, X(0), X(L), y + h); f.dim(X(0), X(L), y + h + 38, f"{L:g} m", c, 20)
        f.t(X(L) + 24 if L < 6 else X(L) - 2, y + 4 if L < 6 else y - 56, nm, 18, c, True, "l" if L < 6 else "r")
    F.append(f)


def f08():
    f = Fig("kjt08_kyokubu", 490, "薄い板は、柱の全体が曲がる前に、板だけが波うつことがあります。", "上から押したときの様子です。曲がりは、大きく描いています。")
    a, b, c = f.panels(["薄い板", "厚い板", "薄い板を強くする形"], ["r", "n", "t"]); yt, yb = 138, 322
    bu = lambda t: 15 * math.exp(-((t - .5) / .085) ** 2) - 6 * math.exp(-((t - .31) / .07) ** 2) - 6 * math.exp(-((t - .69) / .07) ** 2)
    T = [i / 60 for i in range(61)]; l, r = [(a.cx - 32 - bu(t), yt + (yb - yt) * t) for t in T], [(a.cx + 32 + bu(t), yt + (yb - yt) * t) for t in T]; f.poly(l + r[::-1], LF, LT, 3); ym = (yt + yb) / 2
    for d, w_, k in ((-16, 34, 7), (0, 42, 11), (16, 34, 7)): f.curve([(a.cx + w_ * (u - .5) * 2, ym + d + k * 4 * (u - .5) ** 2 - k / 2) for u in (i / 16 for i in range(17))], LT, 2)
    f.rect(a.cx - 42, yt - 8, 84, 8, "slate", None); f.rect(a.cx - 42, yb, 84, 8, "slate", None); f.arrow(a.cx, yt - 50, a.cx, yt - 12, "orange", 7, 17); f.t(a.cx, 364, "板だけが波うつ（局部座屈）", 17, "red", True); f.leader(a.x1 - 42, 176, a.cx + 42, ym - 4, "red"); f.t(a.x1 - 42, 164, "ふくらむ", 16.5, "red", True)
    bow = lambda x: [(x + 22 * math.sin(math.pi * t), yt + (yb - yt) * t) for t in (i / 40 for i in range(41))]; f.poly(bow(b.cx - 30) + bow(b.cx + 30)[::-1], HF, HV, 3.4); f.curve(bow(b.cx - 21), HV, 1.6); f.curve(bow(b.cx + 21), HV, 1.6); f.rect(b.cx - 42, yt - 8, 84, 8, "slate", None); f.rect(b.cx - 42, yb, 84, 8, "slate", None); f.arrow(b.cx, yt - 50, b.cx, yt - 12, "orange", 7, 17); f.t(b.cx, 364, "柱の全体が曲がる（座屈）", 17.5, HV, True)
    for cx, lip, col, s1 in ((c.x0 + 76, 0, "red", "ふちが弱い"), (c.x1 - 76, 1, LT, "ふちを折る")):
        H, B = 128, 62; y0 = 170; P = [(cx + B / 2, y0), (cx - B / 2, y0), (cx - B / 2, y0 + H), (cx + B / 2, y0 + H)]; lip and (P.insert(0, (cx + B / 2, y0 + 24)), P.append((cx + B / 2, y0 + H - 24))); f.poly(P, "none", LT, 5.5, closed=False); f.t(cx, 326, s1, 17, col, True)
        if not lip: f.curve([(cx - B / 2 + 4, y0 - 2), (cx, y0 - 5), (cx + B / 2 + 4, y0 - 18)], "red", 2.4, "5 4")
    f.arrow(c.cx - 16, 234, c.cx + 18, 234, "orange", 5, 14); f.t(c.cx, 364, "折ったふちをリップという", 17, "navy", True); F.append(f)


def f09():
    f = Fig("kjt09_sabi", 480, "同じ 1 mm のさびでも、薄い板ほど、残りが少なくなります。", "板の切り口を、同じ縮尺で大きくした図です。片面だけがさびた場合です。")
    a, b = f.panels(["厚さ 3.2 mm の板", "厚さ 13 mm の板"], ["t", "n"]); k = 15.5; yb = 330
    for p, t, c, fl, q in ((a, 3.2, LT, LF, "約 31％ 減る"), (b, 13, HV, HF, "約 8％ 減る")):
        x0, w = p.x0 + 56, 196; f.rect(x0, yb - (t - 1) * k, w, (t - 1) * k, fl, c, 2); top = yb - t * k; f.poly([(x0, yb - (t - 1) * k), (x0, top + 3)] + [(x0 + w * i / 14, top + (4 if i % 2 else 0)) for i in range(1, 14)] + [(x0 + w, top + 3), (x0 + w, yb - (t - 1) * k)], "#a5522d", "#7a3517", 1.6)
        f.vdim(x0 - 16, top, yb, f"{t:g}", c, 16.5, "l"); f.t(x0 + w + 16, top + k / 2, "さび 1 mm", 17, "#7a3517", True, "l"); f.t(x0 + w / 2, yb - (t - 1) * k / 2, "残る板", 17, c, True); f.t(p.cx, 368, q, 20, "red" if t < 5 else HV, True)
    F.append(f)


def f10():
    f = Fig("kjt10_taiyou", 490, "税の計算で使う年数は、骨組みの厚さで、3つに分かれます。", "減価償却資産の耐用年数等に関する省令の値です。建物の寿命を示す年数ではありません。")
    a, b = f.panels(["住宅用", "事務所用"], ["n", "n"], divider=False); yb, k = 342, 5.9
    for p, vs in ((a, (19, 27, 34)), (b, (22, 30, 38))):
        for g in (10, 20, 30): f.line(p.x0 + 52, yb - g * k, p.x0 + 60, yb - g * k, "navy", 2); f.t(p.x0 + 44, yb - g * k, f"{g}", 15, "slate", a="r")
        for i, (v, s1) in enumerate(zip(vs, ("3 mm 以下", "3〜4 mm", "4 mm 超"))):
            x = p.x0 + 112 + i * 126; h = v * k; f.path(f"M {x - 38} {yb} L {x - 38} {yb - h + 4} Q {x - 38} {yb - h} {x - 34} {yb - h} L {x + 34} {yb - h} Q {x + 38} {yb - h} {x + 38} {yb - h + 4} L {x + 38} {yb} Z", "none", 0, "#3b78b8"); f.t(x, yb - h - 16, f"{v}年", 20, "navy", True); f.t(x, yb + 21, s1, 16.5, "navy", True)
        f.line(p.x0 + 52, yb, p.x1 - 20, yb, "navy", 2); f.line(p.x0 + 52, yb, p.x0 + 52, 112, "navy", 2); f.t(p.x0 + 40, 104, "年", 15, "slate")
    f.t(470, 388, "骨組みの材料の、板の厚さ", 16.5, "slate"); F.append(f)


def f11():
    f = Fig("kjt11_miwakekata", 510, "図面では、柱の記号の、最後の数字を見ます。板の厚さが分かります。", "室内では、部屋の隅に太い柱が出ているかどうかが、手がかりになります。")
    a, b = f.panels(["図面の記号で見分ける", "部屋の中で見分ける"], ["o", "o"]); 
    for y, sym, last, c, s1 in ((150, "□-80×80×", "3.2", LT, "薄いので、軽量"), (282, "□-250×250×", "9", HV, "厚いので、重量")):
        f.rect(a.x0 + 24, y - 40, a.w - 48, 104, "white", "#9fb3c6", 1.8, rx=4); f.t(a.x0 + 44, y - 8, "柱", 18, "slate", a="l"); xs = a.x0 + 88; f.t(xs, y - 8, sym, 24, "navy", True, "l"); wd = sum(24 * (.56 if ch.isascii() or ch == "×" else 1.0) for ch in sym); xe = xs + wd + 34; f.rect(xe - 4, y - 28, 24 * .56 * len(last) + 18, 40, "#fff3d6", "orange", 2.4, rx=6); f.t(xe + 5, y - 8, last, 24, "red", True, "l"); f.t(a.x0 + 44, y + 36, s1, 18, c, True, "l")
    f.t(a.cx, 372, "最後の数字 ＝ 板の厚さ（mm）", 17, "red", True)
    for x0, w, c, s1, s2 in ((b.x0 + 22, 0, LT, "隅に出っぱりがない", "軽量に多い"), (b.cx + 12, 1, HV, "隅に太い柱が出る", "重量に多い")):
        W_, yt, yb = 192, 116, 318; f.rect(x0, yt, W_, yb - yt, "#f4efe4", "#9fb3c6", 2); f.poly([(x0, yb), (x0 + W_, yb), (x0 + W_ - 46, yb - 40), (x0 + 46, yb - 40)], "#dcc9a6", "#8a6a3a", 1.4); f.rect(x0 + 46, yt + 30, W_ - 92, yb - yt - 70, "#fbf8f1", "#9fb3c6", 1.6); f.line(x0, yt, x0 + 46, yt + 30, "#9fb3c6", 1.6); f.line(x0 + W_, yt, x0 + W_ - 46, yt + 30, "#9fb3c6", 1.6); f.rect(x0 + 92, yt + 56, 40, 48, GLASS, "navy", 1.6)
        if w: f.poly([(x0 + 74, yt + 21), (x0 + 82, yt + 30), (x0 + 82, yb - 40), (x0 + 74, yb - 28)], "#a9b9ca", "navy", 1.8); f.rect(x0 + 32, yt + 21, 42, yb - yt - 49, HF, "navy", 2.2)
        f.t(x0 + W_ / 2, 342, s1, 16.5, c, True); f.t(x0 + W_ / 2, 370, s2, 17.5, c, True)
    F.append(f)


def f12():
    f = Fig("kjt12_youto", 480, "小さな住まいは軽量、高い建物や広い建物は重量が、多く使われます。", "建物の大きさ・使い方・費用で決めます。例外もたくさんあります。")
    a, b, c = f.panels(["2階建ての住宅・アパート", "3階建て以上のビル・店舗", "広い倉庫・工場"], ["t", "n", "n"], size=18); yb = 318; [ground(f, p.x0 + 12, p.x1 - 12, yb) for p in (a, b, c)]
    x0, w = a.cx - 92, 184; f.rect(x0, yb - 120, w, 120, "#f7f3ea", LT, 2.6); f.poly([(x0 - 14, yb - 120), (a.cx, yb - 172), (x0 + w + 14, yb - 120)], "#9fb3c6", LT, 2.6); f.line(x0, yb - 60, x0 + w, yb - 60, LT, 2); [f.rect(x0 + 16 + i * 44, yb - 104, 24, 28, GLASS, "navy", 1.4) for i in range(4)]; [f.rect(x0 + 16 + i * 88, yb - 46, 24, 46, "#d9b98a", "navy", 1.4) for i in range(2)]; [f.rect(x0 + 60 + i * 88, yb - 44, 24, 26, GLASS, "navy", 1.4) for i in range(2)]
    x0, w, n, h = b.cx - 76, 152, 5, 42
    for k in range(n): f.rect(x0, yb - (k + 1) * h, w, h, "#f2f6fa", HV, 2.4); [f.rect(x0 + 10 + i * 46, yb - (k + 1) * h + 9, 38, 22 if k else 33, GLASS, "navy", 1.2) for i in range(3)]
    x0, w = c.cx - 116, 232; f.poly([(x0, yb), (x0, yb - 92), (c.cx, yb - 128), (x0 + w, yb - 92), (x0 + w, yb)], "#f2f6fa", HV, 3.4); f.rect(c.cx - 44, yb - 66, 88, 66, "#c9d5e2", "navy", 1.8); [f.line(c.cx - 44, yb - 66 + i * 13, c.cx + 44, yb - 66 + i * 13, "navy", 1) for i in range(1, 5)]
    for p, s1, s2, col in ((a, "軽量が多い", "柱の間隔が短くてよい", LT), (b, "重量が多い", "大きな重さを支える", HV), (c, "重量が多い", "柱のない広い場所をつくる", HV)): f.t(p.cx, 350, s1, 19, col, True); f.t(p.cx, 376, s2, 16, "slate")
    F.append(f)


def f13():
    f = Fig("kjt13_mondai", 420, None); a, b = f.panels(["問1　軽量？ 重量？", "問2　1 mm さびると、何％減る？"], ["o", "o"]); s = .5
    for i, (nm, sym, H) in enumerate((("ア", "□-75×75×3.2", 75), ("イ", "□-200×200×9", 200), ("ウ", "H-400×200×8×13", 400))):
        y = 126 + i * 100; f.t(a.x0 + 34, y, nm, 23, "red", True); cx = a.x0 + 104; (boxsec(f, cx, y, H * .24, H * .24, 2 if H < 100 else 3.4, 2, fill="navy", c="navy", sw=1) if H < 300 else f.hsec(cx, y, 96, 48, 3, 4, "navy", "navy")); f.t(a.x0 + 170, y, sym, 20, "navy", True, "l")
    for x, t, s1 in ((b.x0 + 74, 2, "エ：厚さ 2 mm"), (b.cx + 46, 10, "オ：厚さ 10 mm")): k = 17; yb = 320; w = 138; f.rect(x, yb - (t - 1) * k, w, (t - 1) * k, "#dbe4ee", "navy", 2); f.rect(x, yb - t * k, w, k, "#a5522d", "#7a3517", 1.6); f.vdim(x - 14, yb - t * k, yb, f"{t}", "navy", 16.5, "l"); f.t(x + w / 2, 346, s1, 17, "navy", True)
    f.t(b.cx, 384, "茶色の部分：さびて減った 1 mm", 16.5, "#7a3517", True); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
