# -*- coding: utf-8 -*-
"""高力ボルトの孔径とピッチ — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *; from ks import *
F = []; TF = "#cfeae3"; BAD = "#f6cfc6"      # 良い所・悪い所の塗り


class Fig(Fig):
    """数式の = と × の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("×", "\\,×\\,").replace("=", "\\,=\\,"), *a, **k)


def strip(f, x0, x1, y0, y1, fill=STEEL, cutl=False, cutr=True, sw=2.2):
    """正面から見た板。cutl・cutr=True の側は破断線（板がまだ続く）"""
    f.rect(x0, y0, x1 - x0, y1 - y0, fill, None); f.line(x0, y0, x1, y0, "navy", sw); f.line(x0, y1, x1, y1, "navy", sw)
    for x, c in ((x0, cutl), (x1, cutr)): zig(f, x, y0, y1, "navy", sw) if c else f.line(x, y0 - sw / 2, x, y1 + sw / 2, "navy", sw)


def holes(f, xs, ys, r, c="navy", sw=2): [f.circle(x, y, r, "white", c, sw) for x in xs for y in ys]


def f01():
    f = Fig("blh01_yougo", 478, "力の方向に測る「ピッチ・はしあき」と、直角に測る「ゲージ・へりあき」に分かれます。", "どれも孔の中心から測ります。はしあきとへりあきの短いほうが、縁端距離（端までの最短）です。")
    p, = f.panels("引っ張られる板の、孔の配置（正面から見た図）", ["n"]); x0, x1, y0, y1 = 210, 700, 148, 322; xs = (300, 420, 540); ys = (194, 276)
    strip(f, x0, x1, y0, y1); holes(f, xs, ys, 17); f.arrow(x1 + 16, 235, x1 + 84, 235, "orange", 6, 16); f.t(x1 + 92, 235, "力の方向", 18, "#b24d0c", True, "l")
    for x in xs: f.line(x, 104, x, y1 + 8, "slate", 1.1, CHAIN)
    for y in ys: f.line(x0 - 60, y, x1 - 30, y, "slate", 1.1, CHAIN)
    f.arrow(300, 112, 420, 112, "blue", 2.4, 10, both=True); f.t(360, 92, "ピッチ", 19, "blue", True); f.arrow(420, 112, 540, 112, "blue", 2.4, 10, both=True); f.t(480, 92, "ピッチ", 19, "blue", True)
    f.line(x0, 104, x0, y0, "slate", 1.1); f.arrow(x0, 112, 300, 112, "teal", 2.4, 10, both=True); f.t(255, 92, "はしあき", 19, "teald", True)
    X = 160; f.arrow(X, 194, X, 276, "purple", 2.4, 10, both=True); f.t(X - 12, 235, "ゲージ", 19, "purple", True, "r")
    f.line(X - 10, y0, x0, y0, "slate", 1.1); f.line(X - 10, y1, x0, y1, "slate", 1.1); f.arrow(X, y0, X, 194, "red", 2.4, 10, both=True); f.t(X - 12, 171, "へりあき", 19, "red", True, "r"); f.arrow(X, 276, X, y1, "red", 2.4, 10, both=True); f.t(X - 12, 299, "へりあき", 19, "red", True, "r")
    f.line(552, 288, 600, 352, "slate", 1.6); f.t(604, 360, "孔径＝孔の直径", 17.5, "navy", True, "l"); f.t(256, 360, "左の端は、板が終わる所", 16, "slate"); F.append(f)


def f02():
    f = Fig("blh02_anakei", 452, "孔をボルトより少し大きくするのは、板のわずかなずれを受け入れるためです。", "孔とずれは大きく描いています。中央と右の色の線は、座金が板に触れる所です。")
    ps = f.panels(["ボルトと同じ径の孔", "径 ＋ 2 mm の孔", "大きすぎる孔"], ["r", "t", "r"]); d, h, y = 44, 40, 172
    for i, p in enumerate(ps):
        x = p.cx; g = (0, 14, 34)[i]; s = 5; w = 112
        for k in (0, 1): X = x + (s if k else -s); yy = y + k * h; f.rect(X - w, yy, 2 * w, h, (STEEL, PL)[k], "navy", 2.2); f.rect(X - (d + g) / 2, yy + 1, d + g, h - 2, "white"); [f.line(X + q * (d + g) / 2, yy, X + q * (d + g) / 2, yy + h, "navy", 1.8) for q in (-1, 1)]
        if i == 0:
            f.rect(x - s - d / 2, 98, d, y + h - 100, "#dbe3ec", "navy", 2); f.path(f"M {x - s - 36} 98 Q {x - s - 36} 74 {x - s} 74 Q {x - s + 36} 74 {x - s + 36} 98 Z", "navy", 2, BOLT); f.line(x - s - d / 2 - 1, y + h, x - s - d / 2 + 11, y + h, "red", 7); f.line(x - s - d / 2 - 6, y + h + 8, x - 56, y + 2 * h + 22, "red", 1.7); f.t(x - 60, y + 2 * h + 34, "角に当たる", 17, "red", True, "m")
        else:
            bolt(f, x, y, y + 2 * h, d, "tor"); c = "teal" if i == 1 else "red"
            for u, v in ((x - d, x + s - (d + g) / 2), (x + s + (d + g) / 2, x + d)):      # 座金の幅のうち、孔の外で板に触れる範囲
                if v - u > 1: f.line(u, y + 2 * h - 1, v, y + 2 * h - 1, c, 6)
        f.t(x, 344, ("板がずれると入らない", "ずれても通せる", "触れる面が減り、ずれも大きい")[i], 17, ("red", "teald", "red")[i], True)
    f.t(ps[1].x1 - 52, y - 40, "すき間", 16, "slate"); f.line(ps[1].x1 - 60, y - 28, ps[1].cx + d / 2 + 4, y + 16, "slate", 1.5); F.append(f)


def f03():
    f = Fig("blh03_koware", 440, "間隔や端までの距離が足りないと、ボルトより先に板が壊れることがあります。", "板を右へ引くと、ボルトが孔の左側の板を押します。赤い所が壊れる所です。")
    ps = f.panels(["① 孔の間が裂ける", "② 板の端が抜ける", "③ 孔の横で切れる"], ["r", "r", "r"]); r = 17
    for i, p in enumerate(ps):
        x0, x1, y0, y1 = p.x0 + 40, p.x1 - 74, 112, 236; ym = 174; f.arrow(x1 + 14, ym, x1 + 62, ym, "orange", 5.5, 14)
        if i == 0:
            strip(f, x0, x1, y0, y1); a, b = x0 + 74, x0 + 132; f.rect(a, ym - r, b - a, 2 * r, BAD); [f.line(a, ym + q * r, b, ym + q * r, "red", 3.4) for q in (-1, 1)]; holes(f, (a, b), (ym,), r); f.arrow(a, 262, b, 262, "slate", 1.8, 8, both=True); f.t((a + b) / 2, 282, "ピッチが狭い", 17, "slate", True)
        if i == 1:
            strip(f, x0, x1, y0, y1); a = x0 + 36; k = 22; f.rect(x0 - 3, ym - r, 40, 2 * r, "white"); f.rect(x0 - k, ym - r, a - x0, 2 * r, BAD, "red", 2.4); f.line(x0, ym - r, a, ym - r, "red", 3.4); f.line(x0, ym + r, a, ym + r, "red", 3.4); f.circle(a, ym, r, "white", "navy", 2); f.rect(x0 - k + 1, ym - r + 1, 12, 2 * r - 2, BAD); f.arrow(x0, 262, a, 262, "slate", 1.8, 7, both=True); f.t(x0 + 62, 282, "はしあきが小さい", 17, "slate", True)
        if i == 2:
            strip(f, x0, x1, y0, y1); a, yy = x0 + 92, y0 + 30; f.circle(a, yy, r, "white", "navy", 2); f.path(f"M {a - 1} {y0} L {a + 4} {y0 + 4} L {a - 3} {y0 + 8} L {a + 1} {yy - r}", "red", 4.4); f.path(f"M {a} {yy + r} l 6 14 l -9 15 l 8 15 l -6 14 l 3 16", "red", 3.4, dash="7 5"); f.arrow(x0 - 16, y0, x0 - 16, yy, "slate", 1.8, 7, both=True); f.line(x0 - 24, yy, a - r - 2, yy, "slate", 1.1); f.t(p.cx - 16, 282, "へりあきが小さい", 17, "slate", True)
        f.t(p.cx, 326, ("となりの孔まで裂ける", "孔から端までが抜け落ちる", "細い所から切れ始める")[i], 17, "red", True)
    F.append(f)


def f04():
    f = Fig("blh04_lench", 420, "ピッチが狭すぎると、となりのボルトがじゃまで、レンチをかけられません。", "締める道具には幅があります。使うレンチの大きさも、間隔を決める条件になります。")
    a, b = f.panels(["ピッチが狭い", "ピッチが十分ある"], ["r", "t"])
    for p, g in ((a, 58), (b, 118)):
        x = p.cx; y = 232; f.rect(p.x0 + 40, y, p.w - 80, 24, STEEL, "navy", 2.2); f.rect(p.x0 + 40, y + 24, p.w - 80, 24, PL, "navy", 2.2); xs = (x - g / 2, x + g / 2)
        for X in xs: bolt(f, X, y + 48, y, 26, "tor", sw=1.8)
        X = xs[0]; hh = 40; bad = g < 100; c = "red" if bad else "teal"
        f.path(f"M {X - hh} {y - 7} V {y - 58} H {X - 26} V {y - 112} H {X + 26} V {y - 58} H {X + hh} V {y - 7}", c, 4.5); f.t(X, y - 84, "レンチ", 15.5, "red" if bad else "teald", True)
        if bad: f.circle(X + hh - 4, y - 16, 15, "none", "red", 3); f.line(X + hh + 9, y - 26, X + hh + 60, y - 66, "red", 1.7); f.t(X + hh + 64, y - 76, "ぶつかる", 18, "red", True, "l")
        else: f.t(X + hh + 52, y - 74, "すき間がある", 17, "teald", True, "l"); f.line(X + hh + 48, y - 66, X + hh + 10, y - 30, "teal", 1.6)
        f.dim(*xs, 308, "ピッチ", ext=286)
    F.append(f)


def f05():
    f = Fig("blh05_kirikuchi", 474, "荒れた切り口は割れの起点になりやすいので、端までの距離を長くとります。", "M20 の最小縁端距離です（平成12年建設省告示第1464号）。同じ縮尺で描いています。")
    ps = f.panels(["せん断縁・手動ガス切断縁", "自動ガス切断縁・のこ引き縁など"], ["r", "t"]); s = 3.6; y0, y1 = 100, 262
    for i, (p, e) in enumerate(zip(ps, (34, 26))):
        xe = p.cx + 92; xh = xe - e * s; x0 = p.x0 + 50; ym = (y0 + y1) / 2; f.rect(x0, y0, xe - x0 - (7 if not i else 0), y1 - y0, STEEL, None); f.line(x0, y0, xe - 1, y0, "navy", 2.2); f.line(x0, y1, xe - 1, y1, "navy", 2.2); zig(f, x0, y0, y1, "navy", 2.2)
        if i == 0:
            n = 18; pts = [(xe - (0 if k % 2 else 5 + 3 * ((k * 7) % 3)), y0 + (y1 - y0) * k / n) for k in range(n + 1)]; f.poly([(xe - 14, y0)] + pts + [(xe - 14, y1)], STEEL); f.curve(pts, "red", 3); f.path(f"M {pts[5][0]} {pts[5][1]} l -13 4 l -9 -3", "red", 2.4); f.path(f"M {pts[13][0]} {pts[13][1]} l -12 -3 l -10 4", "red", 2.4)
            f.line(xe + 4, pts[5][1], xe + 26, pts[5][1] - 14, "red", 1.6); f.t(xe + 30, pts[5][1] - 20, "荒れた端", 17, "red", True, "l"); f.t(xe + 30, pts[13][1] + 6, "細かい割れ", 16, "red", a="l"); f.line(xe + 26, pts[13][1] + 4, xe - 8, pts[13][1] - 1, "red", 1.6)
        else: f.line(xe, y0 - 1, xe, y1 + 1, "teal", 3.6); f.t(xe + 14, ym - 30, "なめらかな端", 17, "teald", True, "l")
        f.circle(xh, ym, 11 * s, "white", "navy", 2.2); f.circle(xh, ym, 2.4, "navy", None); f.t(xh, ym - 18, "孔径 22", 15.5, "slate"); f.line(xh, ym + 4, xh, 306, "slate", 1.1, "4 4"); f.line(xe, y1 + 2, xe, 306, "slate", 1.1, "4 4")
        f.arrow(xh, 298, xe, 298, "red" if not i else "teal", 2.6, 10, both=True); f.t((xh + xe) / 2, 322, f"{e} mm 以上", 21, "red" if not i else "teald", True)
        f.t(p.cx, 362, ("刃で押し切る、手で炎をあてて切る", "機械で動かして切る、削って仕上げる")[i], 16, "slate")
    F.append(f)


def f06():
    f = Fig("blh06_sunpou", 430, "最小値ちょうどではなく、少し余裕のある切りのよい寸法がよく使われます。", "右は目安です。寸法は mm、左右とも同じ縮尺で描いています。")
    a, b = f.panels(["M20 の最小値（せん断縁）", "M20 でよく使う寸法の例"], ["n", "t"]); s = 2.3
    for p, e, pt, c in ((a, 34, 50, "slate"), (b, 40, 60, "teal")):
        L = (e + 2 * pt) * s; x0 = p.cx - (L + 50) / 2; x1 = x0 + L + 50; y0, y1 = 104, 228; ym = 166; xs = [x0 + (e + k * pt) * s for k in range(3)]; strip(f, x0, x1, y0, y1); holes(f, xs, (ym,), 11 * s); [f.circle(x, ym, 2.4, "navy", None) for x in xs]
        for x in [x0] + xs: f.line(x, ym + (0 if x == x0 else 4), x, 272, "slate", 1.1, "4 4")
        for u, v, t in ((x0, xs[0], e), (xs[0], xs[1], pt), (xs[1], xs[2], pt)): f.arrow(u, 264, v, 264, c, 2.2, 9, both=True); f.t((u + v) / 2, 286, str(t), 20, "navy" if c == "slate" else "teald", True)
        f.t((x0 + xs[0]) / 2, 310, "縁端", 16, "slate"); f.t((xs[0] + xs[2]) / 2, 310, "ピッチ", 16, "slate")
    F.append(f)


def f07():
    f = Fig("blh07_yuukou", 506, "孔の列がそろった板では、力に直角に切った線の上にある孔だけを引きます。", "M20 の孔径 22 mm を引きます。右の切り口は、板厚を大きく描いています。")
    ps = f.panels(["幅100・厚さ9 に1列", "幅200・厚さ12 に2列"], ["n", "n"]); s = 0.86
    for i, (p, W_, t, n) in enumerate(zip(ps, (100, 200), (9, 12), (1, 2))):
        h = W_ * s; ym = 178; x0, x1 = p.x0 + 66, p.x0 + 268; y0, y1 = ym - h / 2, ym + h / 2; strip(f, x0, x1, y0, y1); ys = [ym] if n == 1 else [ym - 50 * s, ym + 50 * s]; xs = [x0 + 34, x0 + 86, x0 + 138]; holes(f, xs, ys, 11 * s)
        f.line(xs[2], y0 - 16, xs[2], y1 + 16, "red", 3, "9 5"); f.t(xs[2], y1 + 30, "ここで切る", 16.5, "red", True); f.arrow(x1 + 10, ym, x1 + 46, ym, "orange", 5, 13); f.vdim(p.x0 + 50, y0, y1, "", ext=x0 - 4); f.t(p.x0 + 42, ym, str(W_), 17, "slate", a="r")
        X = p.x0 + 354; T = t * 2.6; f.rect(X, y0, T, h, TF, "teal", 2.2)
        for y in ys: f.rect(X - 2, y - 11 * s, T + 4, 22 * s, "white"); f.line(X, y - 11 * s, X + T, y - 11 * s, "teal", 2.2); f.line(X, y + 11 * s, X + T, y + 11 * s, "teal", 2.2); f.t(X + T + 10, y, "孔 22", 16.5, "red", True, "l")
        f.t(X + T / 2, y1 + 30, f"厚さ {t}", 16.5, "slate"); f.t(X + T / 2, 78, "切り口", 16.5, "teald", True)
        f.eq(p.cx, 340, ("(100-22)×9=702\\,mm^2", "(200-22×2)×12=1872\\,mm^2")[i], 22, "teal"); f.t(p.cx, 380, ("孔を引かないと 100 × 9 ＝ 900", "孔を引かないと 200 × 12 ＝ 2400")[i], 16.5, "slate")
    F.append(f)


def f08():
    f = Fig("blh08_chidori", 424, "孔をずらす千鳥配置なら、1本の線が横切る孔を減らせます。", "孔の間をジグザグに結ぶ線（灰色の破線）でも切れないか、あわせて確かめます。")
    a, b = f.panels(["並列配置", "千鳥配置"], ["n", "t"]); y0, y1 = 104, 244; ys = (146, 202)
    for p, k in ((a, 0), (b, 1)):
        x0, x1 = p.x0 + 60, p.x1 - 84; strip(f, x0, x1, y0, y1); f.arrow(x1 + 14, 174, x1 + 60, 174, "orange", 5.5, 14); st = 84; X = [x0 + 44 + st * i for i in range(3)]; dx = st / 2 if k else 0
        if k: f.poly([(X[1], y0), (X[1], ys[0]), (X[1] + dx, ys[1]), (X[1] + dx, y1)], "none", "slate", 2.2, closed=False, dash="6 5")
        holes(f, X, (ys[0],), 15); holes(f, [x + dx for x in X], (ys[1],), 15); c = "red" if not k else "teal"; xc = X[2]
        f.line(xc, y0 - 14, xc, y1 + 14, c, 3.2, "9 5"); f.t(xc, y1 + 30, ("孔2つを横切る", "孔1つを横切る")[k], 18, "red" if not k else "teald", True); f.t(p.cx, 316, ("同じ線の上に孔が並ぶ", "列ごとに、孔の位置を半分ずらす")[k], 16.5, "slate")
    F.append(f)


def f09():
    f = Fig("blh09_soeita", 470, "片側 200 mm の2倍に、すき間 10 mm を足して、添え板の長さは 410 mm です。", "M20 を力の方向に3本、ピッチ 60、縁端 40 とした例です。寸法は mm です。")
    f.panels("添え板（濃い板）で2つの部材をつなぐ継手", ["n"]); s = 1.9; cx = 470; L = 410 * s; x0, x1 = cx - L / 2, cx + L / 2; y0, y1 = 150, 226; g = 5 * s
    for q in (-1, 1): xa = cx + q * g; xb = cx + q * (L / 2 + 34); f.rect(min(xa, xb), y0 + 6, abs(xb - xa), y1 - y0 - 12, STEEL, None); [f.line(xa, y, xb, y, "navy", 2) for y in (y0 + 6, y1 - 6)]; zig(f, xb, y0 + 6, y1 - 6, "navy", 2)
    f.rect(x0, y0, L, y1 - y0, PL, "navy", 2.4); [f.line(cx + q * g, y0, cx + q * g, y1, "slate", 1.8, "5 4") for q in (-1, 1)]
    xs = []
    for q in (-1, 1): xs += [cx + q * (5 + 40 + 60 * k) * s for k in range(3)]
    bolts(f, sorted(xs), (188,), 13, "tor"); pts = sorted([x0, x1, cx - g, cx + g] + xs); f.t(cx, 80, "部材のすき間 10", 16, "slate"); f.line(cx, 90, cx, y0 + 12, "slate", 1.4)
    for x in pts: f.line(x, 108, x, y0 - 4, "slate", 1, op=0.7)
    for u, v in zip(pts, pts[1:]):
        w = round((v - u) / s)
        if w > 10: f.arrow(u, 116, v, 116, "blue" if w == 60 else "teal", 1.8, 8, both=True); f.t((u + v) / 2, 134, str(w), 17, "blue" if w == 60 else "teald", True)
    for u, v, t in ((x0, cx - g, "200"), (cx + g, x1, "200")): f.dim(u, v, 252, t, ext=y1 + 6, size=18, c="navy")
    f.t(cx, 252, "10", 16, "navy", True); f.arrow(x0, 290, x1, 290, "red", 2.4, 10, both=True); f.line(x0, y1 + 6, x0, 296, "red", 1.1); f.line(x1, y1 + 6, x1, 296, "red", 1.1); f.rect(cx - 62, 278, 124, 24, "white"); f.t(cx, 290, "410 mm", 21, "red", True)
    f.eq(240, 346, "40+60×2+40=200", 21, "navy"); f.eq(690, 346, "200×2+10=410", 21, "red"); f.t(240, 374, "片側", 16, "slate"); f.t(690, 374, "全体", 16, "slate"); F.append(f)


def f10():
    f = Fig("blh10_hikaku", 446, "孔に足す寸法は、ボルトの種類で変わります。", "国土交通省「公共建築工事標準仕様書（令和7年版）」7章の値です。同じ縮尺で描いています。")
    ps = f.panels(["普通ボルト M16", "高力ボルト M20", "アンカーボルト M20"], ["n", "t", "n"]); s = 5.6; y = 158
    for p, d, h, a in zip(ps, (16, 20, 20), (16.5, 22, 25), ("0.5", "2", "5")):
        f.rect(p.cx - 96, y - 84, 192, 168, STEEL, "navy", 2.2); f.circle(p.cx, y, h * s / 2, "white", "navy", 2.2); f.circle(p.cx, y, d * s / 2, BOLT, "navy", 1.8); f.t(p.cx, y, f"軸 {d}", 18, "navy", True)
        f.t(p.cx, 268, f"径 ＋ {a} mm", 17.5, "slate"); f.t(p.cx, 302, f"孔径 {h:g} mm", 22, "teald" if d == 20 and h == 22 else "navy", True)
    f.t(ps[0].cx, 336, "母屋・胴縁は ＋1.0 mm", 16.5, "#b24d0c", True)
    F.append(f)


def f11():
    f = Fig("blh11_neji", 440, "同じ「ピッチ」でも、ねじ山の間隔と、ボルトどうしの間隔は別の寸法です。", "どちらも M20 の例です。ねじのピッチは並目（ふつうのねじ）の値です。")
    a, b = f.panels(["ねじのピッチ（ねじ山の間隔）", "ボルトのピッチ（孔の中心の間隔）"], ["o", "t"]); x, y0 = a.cx - 96, 150; s = 26; pt = 2.5 * s; n = 3; dp = 34
    top = [(x, y0)]
    for i in range(n): top += [(x + pt * (i + 0.5), y0 - dp), (x + pt * (i + 1), y0)]
    f.poly(top + [(x + pt * n, y0 + 104), (x, y0 + 104)], "#dbe3ec", "navy", 2.4); f.rect(x - 60, y0 + 0, 60, 104, "#dbe3ec", None); f.line(x - 60, y0, x, y0, "navy", 2.4); f.line(x - 60, y0 + 104, x, y0 + 104, "navy", 2.4); f.line(x, y0 + 1, x, y0 + 103, "#dbe3ec", 4); zig(f, x - 60, y0, y0 + 104)
    for i in (0, 1): f.line(x + pt * (i + 0.5), y0 - dp - 2, x + pt * (i + 0.5), 98, "slate", 1.2, "4 4")
    f.arrow(x + pt * 0.5, 104, x + pt * 1.5, 104, "orange", 2.4, 9, both=True); f.t(x + pt, 84, "2.5 mm", 20, "#b24d0c", True); f.t(a.cx - 30, y0 + 124, "ボルトの軸（拡大）", 16.5, "navy"); f.t(x + pt * 3 + 12, y0 - 22, "ねじ山", 16.5, "slate", a="l"); f.t(a.cx, 304, "ナットを1回転させると 2.5 mm 進む", 16.5, "slate")
    s = 2.3; x0 = b.cx - 160; strip(f, x0, x0 + 300, 126, 240); X = (x0 + 92, x0 + 92 + 60 * s); holes(f, X, (183,), 11 * s); [f.line(q, 183, q, 98, "slate", 1.2, "4 4") for q in X]; f.arrow(X[0], 104, X[1], 104, "teal", 2.4, 9, both=True); f.t(sum(X) / 2, 84, "60 mm", 20, "teald", True); f.t(b.cx, 304, "最小値は、径の 2.5 倍で 50 mm", 16.5, "slate"); f.t(b.cx, 330, "60 は、よく使う寸法の例", 16, "slate"); f.t(a.cx, 330, "ねじの溝は大きく描いています", 15.5, "slate"); F.append(f)


def f12():
    f = Fig("blh12_machigai", 500, "引くのは孔径、間隔と端は別の寸法、合わない孔は広げずに板を替えます。", "上が誤り、下が正しいやり方です。左は、幅100・厚さ9 の板の例です。")
    ps = f.panels(["断面から引く寸法", "ピッチと縁端", "孔が合わないとき"], ["n", "n", "n"]); ym = 240
    for p in ps: f.line(p.x0 + 10, ym, p.x1 - 10, ym, "line", 1.5); f.cross(p.x0 + 20, 86, 9); f.check(p.x0 + 20, ym + 26)
    p = ps[0]
    for y, r, c, t1, q in ((86, 17, "red", "ボルト径 20 を引く", "(100-20)×9=720"), (ym + 26, 19, "teal", "孔径 22 を引く", "(100-22)×9=702")):
        f.t(p.cx + 12, y, t1, 17, "red" if c == "red" else "teald", True); strip(f, p.cx - 90, p.cx + 78, y + 22, y + 88); holes(f, (p.cx - 10,), (y + 55,), 19); f.circle(p.cx - 10, y + 55, 16.5, BOLT, "navy", 1.4); f.line(p.cx - 10, y + 16, p.cx - 10, y + 94, c, 2.6, "7 4"); f.eq(p.cx, y + 118, q, 18.5, c)
    p = ps[1]
    for y, c, t1, u, v, t2 in ((86, "red", "端を 40、間隔も 40 にする", 40, 40, "M20 の間隔は 50 以上いる"), (ym + 26, "teal", "端を 40、間隔を 60 にする", 40, 60, "50 以上なので、足りる")):
        s = 1.35; f.t(p.cx + 12, y, t1, 16.5, "red" if c == "red" else "teald", True); x0 = p.cx - 100; strip(f, x0, x0 + 196, y + 20, y + 76); X = (x0 + u * s, x0 + (u + v) * s); holes(f, X, (y + 48,), 11 * s)
        f.arrow(x0, y + 90, X[0], y + 90, "slate", 1.6, 7, both=True); f.arrow(X[0], y + 90, X[1], y + 90, c, 2, 8, both=True); f.t(x0 + u * s / 2, y + 105, str(u), 15.5, "slate"); f.t(sum(X) / 2, y + 105, str(v), 16, c, True); f.t(p.cx, y + 130, t2, 16, "red" if c == "red" else "teald")
    p = ps[2]
    for y, c, t1, t2 in ((86, "red", "ガスの炎で孔を広げる", "孔が大きくなり、荒れる"), (ym + 26, "teal", "添え板などを取り替える", "孔の合う板を作り直す")):
        f.t(p.cx + 12, y, t1, 16.5, "red" if c == "red" else "teald", True); x = p.cx
        if c == "red":
            f.rect(x - 100, y + 22, 200, 68, PL, "navy", 2.2); pts = [(x - 20 + (22 + (7 if k % 2 else 0) + (5 if k % 3 == 0 else 0)) * math.cos(2 * math.pi * k / 18), y + 56 + (20 + (6 if k % 2 else 0)) * math.sin(2 * math.pi * k / 18)) for k in range(18)]; f.poly(pts, "white", "red", 2.4); f.circle(x - 20, y + 56, 15, "none", "slate", 1.6, "4 3"); f.path(f"M {x + 18} {y + 50} q 12 -12 34 -10 q -10 8 -4 18 q -16 4 -30 -8 Z", "#b24d0c", 1.6, "#f6b26b"); f.line(x + 50, y + 48, x + 84, y + 40, "slate", 6, cap="round")
        else:
            f.rect(x - 106, y + 22, 82, 62, "#e9edf1", "slate", 1.8, dash="6 4"); holes(f, (x - 74, x - 46), (y + 53,), 9, "slate", 1.6); f.arrow(x - 14, y + 53, x + 14, y + 53, "teal", 4, 12); f.rect(x + 24, y + 22, 82, 62, TF, "teal", 2.4); holes(f, (x + 50, x + 82), (y + 53,), 9, "teal", 2)
        f.t(p.cx, y + 118, t2, 16, "red" if c == "red" else "teald")
    F.append(f)


def f13():
    f = Fig("blh13_mondai", 410, "（1）は孔径と最小ピッチ、（2）は孔を引いた断面積を求めましょう。", "どちらも M22 の高力ボルトです。孔径は、上限の値を使います。")
    a, b = f.panels(["（1）M22 の孔径と最小ピッチ", "（2）幅150・厚さ12 の板に1列"], ["n", "n"]); s = 2.5; x0 = a.cx - 178; strip(f, x0, x0 + 330, 124, 244); X = (x0 + 92, x0 + 92 + 55 * s); y = 184
    holes(f, X, (y,), 12 * s); [f.circle(q, y, 2.4, "navy", None) for q in X]; [f.line(q, y - 4, q, 98, "slate", 1.1, "4 4") for q in X]; f.arrow(X[0], 106, X[1], 106, "red", 2.4, 9, both=True); f.t(sum(X) / 2, 86, "最小は？", 18, "red", True); f.line(X[1] + 20, y + 22, X[1] + 50, 276, "red", 1.6); f.t(X[1] + 54, 288, "孔径は？", 18, "red", True, "m")
    x0, x1 = b.x0 + 78, b.x1 - 96; h = 150 * 0.95; ym = 184; y0, y1 = ym - h / 2, ym + h / 2; strip(f, x0, x1, y0, y1); xs = [x0 + 46 + 62 * k for k in range(3)]; holes(f, xs, (ym,), 12 * 0.95); f.line(xs[2], y0 - 14, xs[2], y1 + 14, "red", 3, "9 5"); f.t(xs[2], y1 + 32, "切り口の断面積は？", 18, "red", True); f.vdim(x0 - 16, y0, y1, "150", side="l", ext=x0 - 4, size=18); f.arrow(x1 + 14, ym, x1 + 66, ym, "orange", 5.5, 14); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
