# -*- coding: utf-8 -*-
"""胴縁 — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *; from ks import *
from mech import Beam
F = []
WC = "#b24d0c"
GR, WL, WLC, MB = "#a5dccf", "#ead7c4", "#7a5a40", "#d8c9ec"      # 胴縁（緑）・外壁材（茶）・間柱（紫）は、全部の図で同じ色
EI = 205000 * 81e4 * 1e-9        # kN・m2（I＝81 cm4）
W0, L0, Z0 = 0.6, 4.0, 16.1


class Fig(Fig):
    """数式の = と × の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("×", "\\,×\\,").replace("=", "\\,=\\,").replace("≒", "\\,≒\\,"), *a, **k)


def cee(f, x, y, H, B, c_, t, o="r", fill=GR, c="teald", sw=2.0):
    """リップ溝形鋼の断面。(x,y)=囲む長方形の左上。o=開いた側（r 右, d 下, u 上, l 左）"""
    p = [(0, 0), (B, 0), (B, c_), (B - t, c_), (B - t, t), (t, t), (t, H - t), (B - t, H - t), (B - t, H - c_), (B, H - c_), (B, H), (0, H)]
    g = dict(r=lambda u, v: (x + u, y + v), l=lambda u, v: (x + B - u, y + v), d=lambda u, v: (x + v, y + u), u=lambda u, v: (x + v, y + B - u))[o]; f.poly([g(*q) for q in p], fill, c, sw, join="miter")


def cut(f, x, y, w, h, fill, c, ends, sw=2.2, z=5):
    """端が続く板。ends に含む側（t b l r）だけを破断線にする"""
    f.rect(x, y, w, h, fill, None)
    for k, a in dict(t=(x, y, x + w, y), b=(x, y + h, x + w, y + h), l=(x, y, x, y + h), r=(x + w, y, x + w, y + h)).items():
        if k not in ends: f.line(*a, c, sw, cap="square")
    for k in ends: zigh(f, x, x + w, y if k == "t" else y + h, c, sw, z) if k in "tb" else zig(f, x if k == "l" else x + w, y, y + h, c, sw, z)


def f01():
    f = Fig("dbc01_toha", 452, "胴縁は、外壁材などの仕上げ材を留めるための、細長い下地です。", "障子の桟に紙を貼るように、胴縁に外壁材を留めます。")
    a, b = f.panels(["障子：桟に紙を貼る", "壁：胴縁に外壁材を留める"], ["n", "t"]); x0, x1, y0, y1 = 118, 348, 84, 322
    f.rect(x0, y0, x1 - x0, y1 - y0, "#fbf3e2", "#7a5a40", 7); pap = [(x0 + 4, y0 + 4), (x0 + 142, y0 + 4), (x0 + 130, y0 + 62), (x0 + 146, y0 + 122), (x0 + 128, y0 + 180), (x0 + 142, y1 - 4), (x0 + 4, y1 - 4)]
    for k in range(1, 4): f.line(x0 + (x1 - x0) * k / 4, y0 + 4, x0 + (x1 - x0) * k / 4, y1 - 4, "#a98355", 4)
    for k in range(1, 6): f.line(x0 + 4, y0 + (y1 - y0) * k / 6, x1 - 4, y0 + (y1 - y0) * k / 6, "#a98355", 4)
    f.poly(pap, "#ffffff", "slate", 1.6, op=0.86); f.t(x0 + 86, y0 + 99, "紙", 20, "navy", True); f.t(a.x1 - 14, 124, "桟（さん）", 17.5, "navy", True, "r"); f.leader(a.x1 - 60, 138, x0 + 200, y0 + 79)
    X0, X1, Y0, Y1 = b.x0 + 46, b.x1 - 62, 84, 330; f.line(b.x0 + 14, Y1, b.x1 - 14, Y1, "slate", 2.4)
    for x in (X0, X1): f.rect(x, Y0, 24, Y1 - Y0, STEEL, "navy", 2.2)
    for k in range(5): f.rect(X0 + 24, 104 + k * 50, X1 - X0 - 24, 13, GR, "teald", 2)
    cw = 150; f.rect(X0 + 12, Y0 + 6, cw, Y1 - Y0 - 14, WL, None); [f.line(X0 + 12 + q, Y0 + 6, X0 + 12 + q, Y1 - 8, "#b99a80", 1.5) for q in range(15, cw, 15)]; f.poly([(X0 + 12 + cw, Y0 + 6), (X0 + 12, Y0 + 6), (X0 + 12, Y1 - 8), (X0 + 12 + cw, Y1 - 8)], "none", WLC, 2.2, closed=False); zig(f, X0 + 12 + cw, Y0 + 6, Y1 - 8, WLC, 2.2)
    f.t(X0 + 88, 192, "外壁材", 19, WLC, True, halo=True); f.t(X1 + 12, 70, "柱", 17.5, "navy", True); f.t(X0 + 12, 70, "柱", 17.5, "navy", True); f.t(X0 + 260, 185, "胴縁", 19, "teald", True); f.leader(X0 + 260, 197, X0 + 250, 211, "teald"); F.append(f)


def f02():
    f = Fig("dbc02_ichi", 486, "胴縁は壁の外側に並び、柱から柱へ架け渡します。", "鉄骨の倉庫の例です。屋根で同じ役目をするのが、母屋（もや）です。")
    a, b = f.panels(["横から見た骨組（外壁材は省略）", "切り口"], ["n", "t"], [1.08, 1]); xs = [a.x0 + 40 + k * 128 for k in range(4)]; yt, yb = 128, 340
    f.line(a.x0 + 10, yb, a.x1 - 10, yb, "slate", 2.4)
    f.line(xs[0], yb, xs[1], yt + 12, "slate", 3.4); f.line(xs[0], yt + 12, xs[1], yb, "slate", 3.4); f.rect((xs[2] + xs[3]) / 2 - 6, yt, 12, yb - yt, MB, "purple", 2)
    for k in range(5): f.rect(xs[0], yt + 26 + k * 40, xs[-1] - xs[0], 9, GR, "teald", 1.8)
    f.rect(xs[0] - 9, yt - 14, xs[-1] - xs[0] + 18, 16, STEEL, "navy", 2.2); [f.rect(x - 8, yt - 14, 16, yb - yt + 14, STEEL, "navy", 2.2) for x in xs]
    f.t(a.x0 + 34, 88, "柱", 17.5, "navy", True); f.leader(xs[0], 98, xs[0], yt - 4); f.t(xs[0] + 84, 88, "梁", 17.5, "navy", True); f.leader(xs[0] + 84, 98, xs[0] + 84, yt - 7); f.t(xs[1] + 64, 88, "胴縁", 18, "teald", True); f.leader(xs[1] + 64, 99, xs[1] + 64, yt + 30, "teald"); f.t(a.x1 - 34, 88, "間柱", 17.5, "purple", True); f.leader(a.x1 - 46, 99, (xs[2] + xs[3]) / 2 + 3, yt + 54, "purple"); f.t((xs[0] + xs[1]) / 2, 366, "ブレース", 17, "slate", True); f.leader((xs[0] + xs[1]) / 2, 355, xs[0] + 34, yb - 56)
    xl, xr, ye, yr, c = b.x0 + 92, b.x1 - 66, 176, 126, (b.x0 + 92 + b.x1 - 66) / 2; f.line(b.x0 + 10, yb, b.x1 - 10, yb, "slate", 2.4)
    for x in (xl, xr): f.rect(x - 9, ye - 4, 18, yb - ye + 4, STEEL, "navy", 2.2)
    f.poly([(xl - 9, ye - 10), (c, yr), (xr + 9, ye - 10), (xr + 9, ye + 12), (c, yr + 22), (xl - 9, ye + 12)], STEEL, "navy", 2.2); th = math.atan2(ye - 10 - yr, c - xl + 9)
    for s, xe in ((1, xl - 9), (-1, xr + 9)):
        for k in range(4):
            u = 12 + k * 40; x, y = xe + s * u * math.cos(th), ye - 10 - u * math.sin(th); f.poly([(x - s * 1, y), (x + s * 9, y - 2.6), (x + s * 9 - s * 3, y - 17), (x - s * 4, y - 14.4)], GR, "teald", 1.6)
        for k in range(4): cee(f, xe - 15 if s > 0 else xe, ye + 26 + k * 36, 15, 11, 3.6, 2.2, "d", sw=1.3)
        f.line(xe - s * 18, ye + 2, xe - s * 18, yb - 6, WLC, 4.5)
    d = 18; f.curve([(xl - 9 - 24, ye - 10 - d + 7), (c, yr - d), (xr + 9 + 24, ye - 10 - d + 7)], WLC, 4.5)
    f.t(c, 84, "屋根材", 17, WLC, True); f.leader(c, 95, c - 8, yr - d + 1, WLC); f.t(b.x1 - 46, 94, "母屋", 18, "teald", True); f.leader(b.x1 - 50, 106, xr - 24, ye - 28, "teald"); f.t(b.x0 + 32, 210, "外壁材", 17, WLC, True); f.leader(b.x0 + 46, 221, xl - 28, 250, WLC); f.t(c, 262, "胴縁", 18, "teald", True); f.leader(c - 20, 262, xl - 11, 244, "teald"); f.leader(c + 20, 262, xr + 11, 244, "teald"); f.t(c, 194, "梁", 17.5, "navy", True); f.leader(c, 183, c, yr + 15); f.t(c, 312, "柱", 17.5, "navy", True); f.leader(c - 12, 312, xl + 4, 306); f.leader(c + 12, 312, xr - 4, 306); F.append(f)


def f03():
    f = Fig("dbc03_tateyoko", 482, "横に渡すのが横胴縁、縦に立てるのが縦胴縁です。", "となり合う胴縁の、中心から中心までの間隔をピッチといいます。")
    a, b = f.panels(["横胴縁：柱や間柱に留める", "縦胴縁：上下の梁などに留める"], ["t", "n"]); yt, yb = 116, 344
    for p in (a, b):
        x0, x1 = p.x0 + 62, p.x1 - 92; f.line(p.x0 + 10, yb + 8, p.x1 - 10, yb + 8, "slate", 2.4)
        if p is a:
            f.rect(x0 - 11, yt - 16, x1 - x0 + 22, 18, STEEL, "navy", 2.2); f.rect((x0 + x1) / 2 - 7, yt + 2, 14, yb - yt + 6, MB, "purple", 2); ys = [yt + 26 + k * 46 for k in range(5)]; [f.rect(x0, y - 6, x1 - x0, 12, GR, "teald", 2) for y in ys]; [f.rect(x - 10, yt - 16, 20, yb - yt + 24, STEEL, "navy", 2.2) for x in (x0, x1)]
            f.vdim(x1 + 24, ys[1], ys[2], "ピッチ", "red", 17, "r", ext=x1 + 12); f.t((x0 + x1) / 2, yt - 36, "間柱", 17, "purple", True); f.leader((x0 + x1) / 2, yt - 25, (x0 + x1) / 2, yt + 8, "purple"); f.t(x0 + 74, (ys[2] + ys[3]) / 2, "横胴縁", 18, "teald", True); f.leader(x0 + 74, (ys[2] + ys[3]) / 2 + 12, x0 + 60, ys[3] - 1, "teald"); f.t(x0 - 32, (ys[1] + ys[2]) / 2, "柱", 17.5, "navy", True)
        else:
            xs = [x0 + 34 + k * 48 for k in range(6)]; x1 = xs[-1] + 34; [f.rect(x - 6, yt - 6, 12, yb - yt - 4, GR, "teald", 2) for x in xs]; [f.rect(x0 - 11, y, x1 - x0 + 22, 18, STEEL, "navy", 2.2) for y in (yt - 16, yb - 18)]; [f.rect(x - 10, yt - 16, 20, yb - yt + 24, STEEL, "navy", 2.2) for x in (x0, x1)]
            f.arrow(xs[1], yt - 30, xs[2], yt - 30, "red", 2, 8, both=True); [f.line(x, yt - 38, x, yt - 18, "red", 1.1) for x in xs[1:3]]; f.t((xs[1] + xs[2]) / 2, yt - 47 + 1, "ピッチ", 17, "red"); f.t(x1 + 46, 196, "縦胴縁", 18, "teald", True); f.leader(x1 + 34, 208, xs[-1] + 2, 244, "teald"); f.t(x1 + 46, 292, "梁", 17.5, "navy", True); f.leader(x1 + 36, 298, x1 - 20, yb - 10)
    f.t(a.cx - 14, 378, "胴縁を、横向きに並べる", 17, "teald", True); f.t(b.cx - 14, 378, "胴縁を、縦向きに並べる", 17, "teald", True); F.append(f)


def f04():
    f = Fig("dbc04_muki", 452, "外壁材の長い向きと、胴縁の向きを、直角にします。", "1枚の外壁材が、何本もの胴縁にまたがって留まります。黒い点が、留める位置です。")
    a, b = f.panels(["縦張りの外壁材 → 横胴縁", "横張りの外壁材 → 縦胴縁"], ["t", "t"]); y0, y1 = 84, 330
    for p, v in ((a, 1), (b, 0)):
        x0, x1 = p.x0 + 54, p.x1 - 54; n = 5
        if v:
            ys = [y0 + 20 + k * 51 for k in range(n)]; [f.rect(x0, y - 7, x1 - x0, 14, GR, "teald", 2) for y in ys]; w = 62; m = 4
            for k in range(m): f.rect(x0 + 8 + k * w, y0, w, y1 - y0, WL, WLC, 2.2)
            for y in ys: f.line(x0 + 8, y - 7, x0 + 8 + m * w, y - 7, "teal", 1.3, "5 5"); f.line(x0 + 8, y + 7, x0 + 8 + m * w, y + 7, "teal", 1.3, "5 5")
            [f.circle(x0 + 8 + k * w + 13, y, 3.4, "navy", None) for k in range(m) for y in ys]; f.t(x1 - 44, (ys[1] + ys[2]) / 2, "横胴縁", 18, "teald", True); f.leader(x1 - 44, (ys[1] + ys[2]) / 2 - 12, x1 - 30, ys[1] + 2, "teald"); f.arrow(x0 + 8 + w * 1.55, y0 + 34, x0 + 8 + w * 1.55, y1 - 34, WLC, 3, 11, both=True)
        else:
            xs = [x0 + 22 + k * 76 for k in range(n)]; [f.rect(x - 7, y0, 14, y1 - y0, GR, "teald", 2) for x in xs]; h = 44; m = 4
            for k in range(m): f.rect(x0 - 4, y1 - 8 - (k + 1) * h, x1 - x0 + 8, h, WL, WLC, 2.2)
            for x in xs: f.line(x - 7, y1 - 8 - m * h, x - 7, y1 - 8, "teal", 1.3, "5 5"); f.line(x + 7, y1 - 8 - m * h, x + 7, y1 - 8, "teal", 1.3, "5 5")
            [f.circle(x, y1 - 8 - k * h - 11, 3.4, "navy", None) for k in range(m) for x in xs]; f.t((xs[2] + xs[3]) / 2, y0 + 30, "縦胴縁", 18, "teald", True); f.leader((xs[2] + xs[3]) / 2 + 28, y0 + 34, xs[3] - 2, y0 + 40, "teald"); f.arrow(x0 + 38, y1 - 8 - h * 2.5 + 3, x1 - 38, y1 - 8 - h * 2.5 + 3, WLC, 3, 11, both=True)
    f.t(a.cx, 352, "茶色の矢印：外壁材の長い向き", 16, WLC, True); f.t(b.cx, 352, "茶色の矢印：外壁材の長い向き", 16, WLC, True); F.append(f)


def f05():
    f = Fig("dbc05_mokuzo", 516, "木造の外壁では、胴縁の厚さが、そのまま空気の通り道になります。", "厚さ・幅・間隔は、国の木造工事の標準仕様書で、特に指定がないときの値です。")
    a, b = f.panels(["上から見た切り口", "横から見た切り口"], ["n", "t"], [1.16, 1]); x0, x1 = a.x0 + 22, a.x1 - 22; yo = 132; xs = [x0 + 62, x0 + 62 + 166, x0 + 62 + 332]
    f.t(a.x1 - 44, 104, "屋外", 16.5, "slate"); f.rect(x0, yo, x1 - x0, 20, WL, WLC, 2); f.rect(x0, yo + 20, x1 - x0, 26, "#e3f1fa", None); [f.rect(x - 32, yo + 20, 64, 26, GR, "teald", 2.2) for x in xs]; f.line(x0, yo + 49, x1, yo + 49, "blue", 3, "9 5"); f.rect(x0, yo + 52, x1 - x0, 13, "#f3e7cf", "navy", 1.6); [f.rect(x - 24, yo + 65, 48, 84, WOOD, "navy", 2) for x in xs]; f.rect(x0, yo + 149, x1 - x0, 13, "#eef1f4", "navy", 1.6)
    f.arrow(xs[0], yo - 20, xs[1], yo - 20, "red", 2, 9, both=True); [f.line(x, yo - 28, x, yo + 18, "red", 1.1) for x in xs[:2]]; f.t((xs[0] + xs[1]) / 2, yo - 40, "間隔 500 mm 以下", 17, "red"); f.t(a.cx, yo + 180, "室内", 16.5, "slate"); f.t((xs[0] + xs[1]) / 2, yo + 33, "通気層", 16.5, "blue", True)
    yy = 358; f.t(x0 + 4, yy, "通気胴縁（木材）", 17.5, "teald", True, "l"); f.leader(x0 + 62, yy - 12, xs[0] - 8, yo + 40, "teald"); f.t(x0 + 4, yy + 25, "厚さ 18・幅 45 mm 以上", 16.5, "teald", False, "l"); f.t(a.x1 - 20, yy, "柱・間柱", 17.5, "navy", True, "r"); f.leader(a.x1 - 52, yy - 12, xs[2] + 8, yo + 140); f.t(a.cx + 50, yy, "透湿防水シート", 17, "blue", True); f.leader(a.cx + 42, yy - 12, a.cx + 62, yo + 51, "blue"); f.t(a.cx + 50, yy + 25, "（雨水を止める）", 15.5, "slate")
    X = b.x0 + 128; yt, yb = 92, 340; f.rect(X, yt + 10, 20, yb - yt - 10, WL, WLC, 2); f.rect(X + 20, yt - 4, 34, yb - yt + 4, "#e3f1fa", None); f.line(X + 57, yt - 4, X + 57, yb + 8, "blue", 3, "9 5"); f.rect(X + 60, yt - 4, 13, yb - yt + 12, "#f3e7cf", "navy", 1.6); f.rect(X + 73, yt - 4, 74, yb - yt + 12, WOOD, "navy", 2); f.rect(X + 56, yb + 8, 112, 28, CONC, "navy", 2); f.curve([(X + 59, yb - 22), (X + 59, yb + 6), (X + 6, yb + 14), (X + 2, yb + 22)], "slate", 3)
    f.arrow(X - 34, yb + 2, X + 32, yb + 2, "blue", 3, 10); [f.arrow(X + 37, y, X + 37, y - 50, "blue", 3, 10) for y in (yb - 14, yb - 88, yb - 162)]; f.t(X - 14, 126, "外壁材", 17, WLC, True, "r"); f.leader(X - 12, 128, X + 8, 140, WLC); f.t(X - 14, 236, "空気が", 16.5, "blue", True, "r"); f.t(X - 14, 258, "上へ抜ける", 16.5, "blue", True, "r"); f.t(X - 40, yb + 2, "空気", 16.5, "blue", True, "r"); f.t(X + 110, 220, "柱", 18, "navy", True); f.t(X + 186, 110, "室内", 16.5, "slate"); f.t(X - 62, 92, "屋外", 16.5, "slate"); f.t(X + 112, yb + 22, "基礎", 16.5, "navy"); f.t(X - 40, yb + 50, "下のすき間 10〜15 mm 程度", 16, "slate", a="l"); F.append(f)


def f06():
    f = Fig("dbc06_cgata", 452, "鉄骨造の胴縁には、リップ溝形鋼（Cチャン）がよく使われます。", "リップは、フランジの先を内側へ折り返した部分です。図の板厚は、太く描いています。")
    a, b = f.panels(["断面の形", "寸法の読み方"], ["t", "n"], [1, 1.1]); s = 2.15; x, y, H, B, c_, t = a.x0 + 170, 108, 100 * s, 50 * s, 20 * s, 8; cee(f, x, y, H, B, c_, t, "r", sw=2.4)
    f.vdim(x - 28, y, y + H, "せい 100", "red", 17.5, "l", ext=x - 4); f.dim(x, x + B, y - 20, "幅 50", "red", 17.5); f.vdim(x + B + 18, y, y + c_, "リップ 20", "red", 17, "r", ext=x + B + 4); f.t(x + B + 24, y + H - 58, "厚さ 2.3", 17, "red", True, "l"); f.leader(x + B + 20, y + H - 54, x + B - 28, y + H - 5, "red"); f.t(x + 42, y + H / 2, "開いた側", 15.5, "slate", a="l"); f.t(a.cx, 352, "単位は mm", 15.5, "slate")
    f.t(b.cx, 116, "C-100×50×20×2.3", 30, "navy", True); w = tw("C-100×50×20×2.3", 30, True); xa = b.cx - w / 2; pos = []
    for pre, s_ in (("C-", "100"), ("C-100×", "50"), ("C-100×50×", "20"), ("C-100×50×20×", "2.3")): q = xa + tw(pre, 30, True); v = tw(s_, 30, True); f.line(q, 136, q + v, 136, "red", 3); pos.append(q + v / 2)
    for q, (X, s1) in zip(pos, ((b.x0 + 62, "せい"), (b.x0 + 176, "幅"), (b.x0 + 290, "リップ"), (b.x0 + 404, "板の厚さ"))): f.line(q, 138, X, 168, "red", 1.6); f.t(X, 182, s1, 17.5, "red", True)
    f.line(b.x0 + 20, 212, b.x1 - 20, 212, "line", 1.6)
    cee(f, b.x0 + 70, 232, 92, 46, 18, 6, "r"); f.t(b.x0 + 93, 348, "リップ溝形鋼", 17, "teald", True); chansec(f, b.x1 - 150, 278, 92, 46, 6, 9); f.t(b.x1 - 127, 348, "溝形鋼", 17, "navy", True); f.t(b.cx, 268, "リップの", 16, "slate"); f.t(b.cx, 290, "有無が違う", 16, "slate"); F.append(f)


def f07():
    f = Fig("dbc07_tomekata", 520, "柱に付けた胴縁ピースへ、C形鋼をボルトで留めます。", "留め方の一例です。ピースは、柱に溶接した小さな山形鋼（L形の鋼材）です。")
    a, b = f.panels(["横から見た切り口", "上から見た図"], ["t", "n"]); X, yw = a.x0 + 176, 196
    cut(f, X - 20, 84, 20, 312, STEEL, "navy", "tb"); cut(f, X - 92, 84, 72, 312, "#eef2f6", "navy", "tb", 1.4); f.rect(X - 20, 90, 20, 300, STEEL, None); f.line(X, 84, X, 396, "navy", 2.2); f.line(X - 20, 84, X - 20, 396, "navy", 2.2)
    f.poly([(X, yw - 84), (X + 10, yw - 84), (X + 10, yw - 11), (X + 92, yw - 11), (X + 92, yw), (X, yw)], "#f8dca8", WC, 2, join="miter"); fillet(f, X, yw - 84, 10, "ne")
    cee(f, X + 2, yw, 150, 75, 30, 6, "d"); bolt(f, X + 54, yw - 11, yw + 6, 16, kind="hex"); f.rect(X + 152, yw - 64, 12, 250, WL, WLC, 2); f.line(X + 172, yw + 36, X + 140, yw + 36, "navy", 3.4); f.rect(X + 164, yw + 30, 7, 12, BOLT, "navy", 1.4)
    f.t(X - 56, 250, "柱", 18, "navy", True); f.t(X + 30, 92, "胴縁ピース", 17, WC, True, "l"); f.leader(X + 40, 104, X + 7, yw - 62, WC); f.t(a.x1 - 6, 330, "外壁材", 17, WLC, True, "r"); f.leader(a.x1 - 60, 318, X + 161, 300, WLC); f.t(X + 76, 300, "胴縁（C形鋼）", 17.5, "teald", True); f.leader(X + 76, 288, X + 128, yw + 74, "teald"); f.t(X + 76, 326, "開いた側は下", 16, "slate"); f.t(X + 84, 150, "ボルト", 17, "navy", True, "l"); f.leader(X + 82, 156, X + 62, yw - 22); f.t(a.x1 - 6, 262, "ビス", 16.5, "navy", True, "r"); f.leader(a.x1 - 26, 250, X + 171, yw + 38)
    cx, yc = b.cx - 8, 300; f.rect(cx - 64, yc, 128, 15, STEEL, "navy", 2.2); cut(f, cx - 5, yc + 15, 10, 78, STEEL, "navy", "b"); hh = 112; y0 = yc - 2 - hh
    for s, e in ((-1, b.x0 + 22), (1, b.x1 - 30)): x1, x2 = sorted((cx + s * 5, e)); cut(f, x1, y0, x2 - x1, hh, GR, "teald", "l" if s < 0 else "r"); f.line(x1, y0 + 6, x2, y0 + 6, "teald", 1.3); f.line(x1, y0 + hh - 6, x2, y0 + hh - 6, "teald", 1.3)
    f.rect(cx - 74, yc - 70, 148, 70, "#f8dca8", WC, 2); f.line(cx - 74, yc - 9, cx + 74, yc - 9, WC, 1.3); bolts(f, [cx - 50, cx - 22, cx + 22, cx + 50], [yc - 42], 8); f.rect(b.x0 + 22, y0 - 14, b.x1 - b.x0 - 52, 12, WL, WLC, 2)
    f.t(b.cx, 92, "屋外", 16.5, "slate"); f.t(b.cx - 8, 124, "外壁材", 17, WLC, True); f.leader(b.cx - 8, 136, b.cx - 20, y0 - 8, WLC); f.t(b.x0 + 78, y0 + 58, "胴縁", 18, "teald", True); f.t(b.x1 - 86, y0 + 58, "胴縁", 18, "teald", True); f.t(cx + 84, 342, "胴縁ピース", 17, WC, True, "l"); f.leader(cx + 104, 330, cx + 66, yc - 16, WC); f.t(cx - 22, 356, "柱", 18, "navy", True, "r"); f.t(cx, 412, "H形鋼の柱の例", 16, "slate"); F.append(f)


def f08():
    f = Fig("dbc08_chigai", 470, "屋根なら母屋、壁なら胴縁、縦の補助の柱が間柱です。", "胴縁と母屋には、同じ形の鋼材がよく使われます。違いは、付く場所と受ける力です。")
    ps = f.panels(["母屋（もや）", "胴縁（どうぶち）", "間柱（まばしら）"], ["n", "t", "n"], size=20)
    for k, p in enumerate(ps):
        x0, x1, ye, yb, c = p.x0 + 52, p.x1 - 52, 184, 318, p.cx; f.line(p.x0 + 8, yb, p.x1 - 8, yb, "slate", 2.2); rise = 46; on = lambda j: (GR, "teald") if k == j else ("#eef2f6", "#9fb0c2")
        if k < 2:
            for x in (x0, x1): f.rect(x - 7, ye, 14, yb - ye, STEEL, "navy", 2)
            f.poly([(x0 - 7, ye - 8), (c, ye - 8 - rise), (x1 + 7, ye - 8), (x1 + 7, ye + 8), (c, ye + 8 - rise), (x0 - 7, ye + 8)], STEEL, "navy", 2)
            th = math.atan2(rise, c - x0 + 7)
            for s, xe in ((1, x0 - 7), (-1, x1 + 7)):
                for j in range(3): u = 8 + j * 32; x, y = xe + s * u * math.cos(th), ye - 8 - u * math.sin(th); f.poly([(x, y), (x + s * 10, y - 4), (x + s * 6, y - 18), (x - s * 4, y - 14)], *on(0), 1.6)
                for j in range(3): cee(f, xe - 15 if s > 0 else xe, ye + 22 + j * 36, 15, 11, 3.6, 2.2, "d", *on(1), sw=1.4)
        else:
            f.rect(x0 - 7, ye - 30, x1 - x0 + 14, 16, STEEL, "navy", 2); xm = (x0 + x1) / 2; f.rect(xm - 7, ye - 14, 14, yb - ye + 14, MB, "purple", 2.4); [f.rect(x - 8, ye - 30, 16, yb - ye + 30, STEEL, "navy", 2) for x in (x0, x1)]; [f.rect(x0 + 8, ye + 12 + j * 36, x1 - x0 - 16, 8, "#dff2ec", "teal", 1.2) for j in range(3)]
    a, b, c = ps
    for dx in (-54, 0, 54): f.arrow(a.cx + dx, 84, a.cx + dx, 110 + abs(dx) * 0.12, "orange", 3.4, 10)
    f.t(a.cx, 346, "屋根材を受ける横材", 17.5, "teald", True); f.t(a.cx, 372, "屋根の重さ・雪・風", 16, WC)
    for y in (206, 242, 278): f.arrow(b.x0 + 2, y, b.x0 + 26, y, "orange", 3.4, 10)
    f.t(b.cx, 346, "外壁材を受ける下地", 17.5, "teald", True); f.t(b.cx, 372, "風（壁を押す力、引く力）", 16, WC); f.t(c.cx, 346, "胴縁を途中で支える柱", 17.5, "purple", True); f.t(c.cx, 372, "胴縁から来る風の力", 16, WC); f.t(c.cx, 92, "上の梁まで届く", 16, "slate"); f.leader(c.cx, 104, c.cx, ye - 22, "slate"); F.append(f)


def f09():
    f = Fig("dbc09_futan", 480, "1本の胴縁は、上下のとなりとの中間まで、ピッチの幅の風を受け持ちます。", "面にかかる風圧力に幅を掛けると、胴縁1 m あたりの荷重になります。")
    a, b = f.panels(["外から見た図", "横から見た切り口"], ["n", "t"], [1.16, 1]); x0, x1 = a.x0 + 56, a.x1 - 96; ys = [104 + k * 68 for k in range(4)]; yt, yb = 84, 332; m = ys[2]
    f.rect(x0, m - 34, x1 - x0, 68, "#fbe3cf", None); [f.rect(x0, y - 6, x1 - x0, 12, GR, "teald", 2) for y in ys]; [f.rect(x - 9, yt, 18, yb - yt, STEEL, "navy", 2.2) for x in (x0, x1)]; f.line(x0, m - 34, x1, m - 34, "orange", 1.8, "7 5"); f.line(x0, m + 34, x1, m + 34, "orange", 1.8, "7 5")
    f.vdim(x1 + 24, m - 34, m + 34, "0.6 m", "orange", 18, "r", ext=x1 + 12); f.dim(x0, x1, 354, "スパン 4.0 m", "navy", 17); f.t((x0 + x1) / 2, m - 20, "受け持つ範囲", 16.5, WC, True); f.t((x0 + x1) / 2, ys[0] + 34, "胴縁のピッチも 0.6 m", 16.5, "slate")
    X = b.x0 + 200; f.rect(X, yt, 10, yb - yt, WL, WLC, 2); [cee(f, X + 10, y - 9, 34, 18, 6, 3, "d", sw=1.6) for y in ys]; f.rect(X + 44, yt, 22, yb - yt, STEEL, "navy", 2.2)
    for k in range(9): y = m - 30 + k * 7.5; f.arrow(X - 62, y, X - 6, y, "orange", 2, 8)
    for q in (-1, 1): f.line(X - 74, m + q * 34, X + 10, m + q * 34, "orange", 1.8, "7 5")
    f.t(X - 80, m - 12, "風圧力", 17.5, WC, True, "r"); f.t(X - 80, m + 12, "1.0 kN/m^2", 17, WC, True, "r"); f.t(X + 55, 348, "柱", 17.5, "navy", True); f.t(X + 76, ys[1] - 26, "胴縁", 18, "teald", True, "l"); f.leader(X + 82, ys[1] - 14, X + 38, ys[1] - 6, "teald"); f.eq(b.cx, 376, r"1.0×0.6=0.6\,kN/m", 21, "orange"); F.append(f)


def f10():
    f = Fig("dbc10_keisan", 500, "応力度は約 75 N/mm^2、たわみは約 12 mm です。", "両端で支えられた梁（単純梁）とみた計算です。たわみは、大きく描いています。")
    a, b = f.panels(["荷重・曲げモーメント・たわみ", "計算の流れ"], ["n", "t"], [1.05, 1]); bm = Beam(L0, [(0, "pin"), (L0, "roller")], [("w", 0, L0, W0, "0.6 kN/m")], EI=EI).solve(); X0, X1 = a.x0 + 58, a.x1 - 58
    f.beam_load(bm, X0, X1, 136, w_h=30); f.dim(X0, X1, 182, "4.0 m", "navy", 17); f.beam_diag(bm, X0, X1, 236, 52, "M", labels=[(2, "1.2 kN・m", 0, 20)]); d = -min(bm.v) * 1000
    f.line(X0, 348, X1, 348, "slate", 1.6, "6 5"); f.beam_defl(bm, X0, X1, 348, 26); f.t(a.cx, 394, "δ ≒ %.0f mm" % d, 18, WC, True)
    x = b.x0 + 22
    for k, (y, h, e, n) in enumerate(((92, "① 曲げモーメント", r"\frac{0.6×4.0^2}{8}=1.2\,kN・m", ""), (188, "② 曲げ応力度", r"\frac{1200000}{16100}≒75\,N/mm^2", "許容 235 以下"), (290, "③ たわみ", r"\frac{5wL^4}{384EI}≒12\,mm", "仮の制限 13.3 以下"))):
        f.t(x, y, h, 17.5, "navy", True, "l"); f.eq(b.cx, y + 42, e, 21, "red" if k < 2 else "orange")
        if n: f.t(b.x1 - 14, y, n, 16, "teald", True, "r")
        if k < 2: f.line(b.x0 + 14, y + (78 if k else 74), b.x1 - 10, y + (78 if k else 74), "line", 1.5)
    f.t(b.cx, 378, "w：荷重　L：スパン　E：ヤング係数", 15.5, "slate"); f.t(b.cx, 399, "I：断面二次モーメント", 15.5, "slate"); F.append(f)


def f11():
    f = Fig("dbc11_kurabe", 524, "ピッチが 1.5倍なら、どちらも 1.5倍。スパンが半分なら、たわみは 16分の1 です。", "棒の高さは、左の基本の条件との比です。風圧力は、すべて 1.0 kN/m^2 です。")
    ps = f.panels(["基本", "ピッチを 1.5倍にする", "中央に間柱を入れる"], ["n", "r", "t"], size=20); cs = [(0.6, 4.0), (0.9, 4.0), (0.6, 2.0)]; base = None
    for p, (pt, L) in zip(ps, cs):
        x0, x1, yt, yb = p.x0 + 34, p.x1 - 74, 92, 206; n = 4 if pt == 0.6 else 3; L == 2 and f.rect(p.cx - 20 - 6, yt - 8, 12, yb - yt + 12, MB, "purple", 2); gap = (yb - yt - 16) / 3 * pt / 0.6; ys = [yb - 10 - k * gap for k in range(n) if yb - 10 - k * gap > yt]; [f.rect(x0, y - 4, x1 - x0, 8, GR, "teald", 1.8) for y in ys]; [f.rect(x - 7, yt - 8, 14, yb - yt + 12, STEEL, "navy", 2) for x in (x0, x1)]
        if L == 2: f.t(p.cx - 20, 74, "間柱", 16, "purple", True)
        f.vdim(x1 + 18, ys[1], ys[0], "%.0f" % (pt * 1000), "red", 16.5, "r", ext=x1 + 9); f.dim(x0, x1 if L == 4 else p.cx - 20, 228, "%.1f m" % L, "navy", 16.5)
        w = 1.0 * pt; M = w * L * L / 8; d = 5 * w * L**4 / (384 * EI) * 1000; s = M * 1e6 / (Z0 * 1e3); base = base or (M, d)
        for j, (nm, v, t, c) in enumerate((("応力度", M / base[0], "%.0f N/mm^2" % s, "red"), ("たわみ", d / base[1], ("%.0f mm" if d > 1 else "%.2f mm") % d, "orange"))):
            bx = p.x0 + 84 + j * 124; H = 88 * v; yb2 = 412; f.rect(bx - 24, yb2 - H, 48, max(H, 2), F_M if c == "red" else "#fbe3cf", c, 2); f.t(bx, yb2 + 15, nm, 16, "navy", True); f.t(bx, yb2 - H - 13, t, 16.5, "red" if c == "red" else WC, True)
        f.line(p.x0 + 30, 412, p.x1 - 30, 412, "slate", 1.8)
    F.append(f)


def f12():
    f = Fig("dbc12_machigai", 560, "風が引く向き、鋼材の向き、外壁材との向きを確かめます。", "風は、壁を押すだけでなく、外へ引くこともあります。")
    ps = f.panels(["押す風だけを考える", "開いた側を上に向ける", "外壁材と同じ向きに並べる"], ["r", "r", "r"], size=18.5)
    for p in ps: f.rect(p.x0 + 4, 64, p.w - 8, 184, "#fdf1ed", None); f.rect(p.x0 + 4, 256, p.w - 8, 212, "#e9f6f1", None); f.cross(p.x0 + 24, 84); f.check(p.x0 + 24, 278)
    a, b, c = ps
    for y0, pull in ((84, 0), (276, 1)):
        x = a.cx - 54; f.rect(x, y0, 9, 92, WL, WLC, 1.8); cee(f, x + 9, y0 + 32, 84, 30, 11, 4, "d"); f.line(x + 9 + (2 if not pull else 82), y0 + 32, x + 9 + (2 if not pull else 82), y0 + 62, "purple", 6)
        for k in (18, 46, 74): f.arrow(*((x - 44, y0 + k, x - 4, y0 + k) if not pull else (x - 4, y0 + k, x - 44, y0 + k)), "orange", 3.4, 10)
        f.t(a.cx, y0 + 116, "外側のフランジが押される" if not pull else "内側のフランジが押される", 16, "purple", True)
        f.t(a.cx, y0 + 142, "外壁材が止めるので曲がりにくい" if not pull else "止める物がなく、横へ曲がりやすい", 15, "slate")
    f.t(a.cx, 442, "引く風でも、許容応力度を確かめる", 15.5, "teald", True)
    for y0, o in ((92, "u"), (284, "d")):
        x = b.cx - 50; cee(f, x, y0, 104, 50, 20, 6, o)
        if o == "u": f.poly([(x + 7, y0 + 16), (x + 97, y0 + 16), (x + 97, y0 + 43), (x + 7, y0 + 43)], "#9fd0ee", None); [f.line(x + q, y0 - 18, x + q - 4, y0 - 4, "blue", 2.4) for q in (34, 54, 74)]; cee(f, x, y0, 104, 50, 20, 6, o)
        else: [f.circle(x + q, y0 - 6, 2.6, "blue", None) for q in (16, 52, 88)]
        f.t(b.cx, y0 + 80, "水やほこりがたまる" if o == "u" else "水がたまりにくい", 16.5, "red" if o == "u" else "teald", True); f.t(b.cx, y0 + 105, "さびの原因になる" if o == "u" else "横胴縁では、ふつう下に向ける", 15.5, "slate")
    for y0, ok in ((84, 0), (276, 1)):
        x0, x1 = c.cx - 92, c.cx + 92; w = 46
        if ok: [f.rect(x0 - 8, y0 + 14 + k * 34, x1 - x0 + 16, 9, GR, "teald", 1.8) for k in range(3)]
        else: [f.rect(x0 + 32 + k * 62, y0 - 2, 9, 104, GR, "teald", 1.8) for k in range(3)]
        for k in range(4): f.rect(x0 + k * w, y0 + 4, w, 92, WL, WLC, 1.8, op=0.82)
        if ok: [f.circle(x0 + k * w + 11, y0 + 18.5 + j * 34, 3, "navy", None) for k in range(4) for j in range(3)]
        else: [f.circle(x0 + 36.5 + k * 62, y0 + 20 + j * 30, 3, "navy", None) for k in range(3) for j in range(3)]
        f.t(c.cx, y0 + 122, ("どの板も、胴縁と直角" if ok else "留まらない板ができる"), 16.5, "teald" if ok else "red", True); f.t(c.cx, y0 + 146, "3か所で留まる" if ok else "左から2枚目に、胴縁が当たらない", 15.5, "slate")
    F.append(f)


def f13():
    f = Fig("dbc13_mondai", 372, None); f.panels("練習問題：胴縁1本にかかる荷重と、曲げモーメントを求めよう", ["o"], divider=False)
    a = Panel(20, 400, 54, 372); ys = [110 + k * 62 for k in range(4)]; x0, x1 = 84, 330; m = ys[1]; f.rect(x0, m - 31, x1 - x0, 62, "#fbe3cf", None); [f.rect(x0, y - 5, x1 - x0, 10, GR, "teald", 2) for y in ys]; [f.rect(x - 8, 88, 16, 234, STEEL, "navy", 2.2) for x in (x0, x1)]
    f.vdim(x1 + 22, ys[1], ys[2], "0.6 m", "red", 17.5, "r", ext=x1 + 10); f.dim(x0, x1, 344, "3.0 m", "navy", 17.5)
    X0, X1 = 520, 840; f.beam(X0, X1, 176, 7); f.support("pin", X0, 176); f.support("roller", X1, 176); f.udl(X0, X1, 168, 34, "w ＝ ？ kN/m"); f.dim(X0, X1, 222, "3.0 m", "navy", 17.5); f.t(680, 262, "風圧力 1.5 kN/m^2", 18, WC, True); f.t(680, 290, "C-100×50×20×2.3（Z ≒ 16.1 cm^3）", 17, "navy"); f.t(680, 330, "w、M、曲げ応力度 σ は？", 19, "navy", True); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
