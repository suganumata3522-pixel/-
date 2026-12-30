# -*- coding: utf-8 -*-
"""ダイアフラム — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *; from ks import *
F = []
DIA, DC = "#a5dccf", "teald"              # ダイアフラムの塗りと線（全部の図で共通）
WC = "#b24d0c"


class Fig(Fig):
    """数式の = と × の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("\\approx ", "≒").replace("×", "\\,×\\,").replace("=", "\\,=\\,").replace("≒", "\\,≒\\,"), *a, **k)


def dia(f, x, y, w, h, dash=None, sw=2.2): f.rect(x, y, w, h, DIA, DC, sw, dash=dash)


def cut(f, x, y, w, h, fill, c, ends, sw=2.2):
    """端が続く板。ends に含む側（t b l r）だけを破断線にする"""
    f.rect(x, y, w, h, fill, None)
    for k, a in dict(t=(x, y, x + w, y), b=(x, y + h, x + w, y + h), l=(x, y, x, y + h), r=(x + w, y, x + w, y + h)).items():
        if k not in ends: f.line(*a, c, sw, cap="square")
    for k in ends: zigh(f, x, x + w, y if k == "t" else y + h, c, sw, 5) if k in "tb" else zig(f, x if k == "l" else x + w, y, y + h, c, sw, 5)


def joint(f, xc, y, B, H, tf=8, dt=None, **k):
    """conn に、色を付けたダイアフラムを重ねる"""
    dt = dt or tf + 5; r = conn(f, xc, y, B, H, tf, dt=dt, **k); e = r["e"]
    for yy in (r["yt"], r["yb"]):
        if k.get("kind") == "inner": f.rect(r["xl"] + 2, yy - dt / 2, B - 4, dt, DIA, DC, 1.8, dash="5 4")
        elif k.get("kind", "through") != "none": dia(f, r["xl"] - e, yy - dt / 2, B + 2 * e, dt)
    return r


def solid(f, O, s, x, y, z, fill=STEEL, c="navy", sw=1.8, k=(0.46, 0.33)):
    """斜めに見た直方体。x・y・z は (小, 大)。見えるのは正面(z小)・上面(y大)・右面(x大)"""
    P = lambda a, b, d: (O[0] + s * (a + k[0] * d), O[1] - s * (b + k[1] * d)); (x0, x1), (y0, y1), (z0, z1) = x, y, z
    f.poly([P(x0, y1, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y1, z1)], fill, c, sw)
    R = [P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)]; f.poly(R, fill, c, sw); f.poly(R, "#16365a", None, op=0.13)
    f.poly([P(x0, y0, z0), P(x1, y0, z0), P(x1, y1, z0), P(x0, y1, z0)], fill, c, sw); return P


def f01():
    f = Fig("dfr01_toha", 500, "ダイアフラムは、梁の上下のフランジと同じ高さに入れる板です。", "緑の板がダイアフラムです。いちばんよく使われる「通しダイアフラム」で描いています。")
    a, b = f.panels(["角形鋼管の柱と、H形鋼の梁の接合部", "横から見た図"], ["n", "n"], [1.12, 1]); O = (a.cx - 74, 326); s = 3.0
    yb, yt = 0, 38.7; B = (0, 30); Z = (0, 30); D = (-3, 33); fl = (5, 25); wb = (14.2, 15.8)
    def beam(x0, x1):
        solid(f, O, s, (x0, x1), (yb - 1, yb + 1), fl); solid(f, O, s, (x0, x1), (yb + 1, yt - 1), wb); solid(f, O, s, (x0, x1), (yt - 1, yt + 1), fl)
    beam(-44, -3); solid(f, O, s, B, (-22, yb - 1.6), Z, COLF); solid(f, O, s, D, (yb - 1.6, yb + 1.6), (-3, 33), DIA, DC, 2.2); solid(f, O, s, B, (yb + 1.6, yt - 1.6), Z, COLF)
    solid(f, O, s, D, (yt - 1.6, yt + 1.6), (-3, 33), DIA, DC, 2.2); solid(f, O, s, B, (yt + 1.6, 62), Z, COLF); beam(33, 74)
    f.t(O[0] + 45, 163, "柱", 18, "navy", True); f.t(O[0] - 96, 262, "梁", 18, "navy", True); f.t(O[0] + 196, 262, "梁", 18, "navy", True)
    f.t(a.x0 + 12, 88, "ダイアフラム", 18, "teald", True, "l"); f.t(a.x0 + 12, 111, "（上下に1枚ずつ）", 15.5, "slate", a="l"); f.leader(a.x0 + 96, 124, O[0] + 6, 210)
    X = b.cx; r = joint(f, X, 150, 88, 172, 11, L=110, up=62, dn=56, weld=False, bolt_n=5)
    f.t(X, 246, "柱", 18, "navy", True); f.t(b.x1 - 6, 88, "上フランジ", 16.5, "navy", True, "r"); f.leader(b.x1 - 46, 101, b.x1 - 58, r["yt"]); f.t(b.x1 - 6, 368, "下フランジ", 16.5, "navy", True, "r"); f.leader(b.x1 - 46, 355, b.x1 - 58, r["yb"])
    f.t(b.x0 + 8, 88, "ダイアフラム", 16.5, "teald", True, "l"); f.leader(b.x0 + 78, 101, r["xl"] - 5, r["yt"]); f.t(b.x0 + 8, 368, "ダイアフラム", 16.5, "teald", True, "l"); f.leader(b.x0 + 78, 355, r["xl"] - 5, r["yb"]); F.append(f)


def planjoint(f, cx, cy, B, e, bf, L, kind, sides="lr", t=8):
    """柱をダイアフラムのすぐ上で水平に切って、上から見た図"""
    for q in ([-1] if "l" in sides else []) + ([1] if "r" in sides else []): x = cx + q * (B / 2 + e); f.rect(min(x, x + q * L), cy - bf / 2, L, bf, STEEL, "navy", 2)
    if kind != "inner": dia(f, cx - B / 2 - e, cy - B / 2 - e, B + 2 * e, B + 2 * e)
    f.rect(cx - B / 2, cy - B / 2, B, B, "#9fb0c2", "navy", 2, rx=2 * t); f.rect(cx - B / 2 + t, cy - B / 2 + t, B - 2 * t, B - 2 * t, "white" if kind == "outer" else DIA, "navy", 1.8, rx=t)


def f02():
    f = Fig("dfr02_shurui", 590, "3種類は、板が柱を貫くか、中に入るか、外を回るかで見分けます。", "下の段は、柱をダイアフラムのすぐ上で水平に切り、上から見た図です。")
    for p, k, e, L, cp in zip(f.panels(["通しダイアフラム", "内ダイアフラム", "外ダイアフラム"], ["t", "n", "n"]), ("through", "inner", "outer"), (12, 0, 34), (78, 90, 56), ("板が柱を貫く", "板が柱の中に入る", "板が柱の外を回る")):
        joint(f, p.cx, 128, 84, 120, 9, L=L, kind=k, up=48, dn=46, weld=False); planjoint(f, p.cx, 386, 84, e, 56, L, k)
        f.t(p.x0 + 6, 80, "横から", 15.5, "slate", a="l"); f.t(p.x0 + 6, 320, "上から", 15.5, "slate", a="l"); f.t(p.cx, 486, cp, 18, "teald" if k == "through" else "navy", True)
    F.append(f)


def wall_w(y, yt, yb, A, l=26.0):
    """集中した線荷重を受ける板のたわみの形：e^(−ξ)(cosξ＋sinξ)。上で外へ、下で内へ"""
    ph = lambda d: math.exp(-abs(d) / l) * (math.cos(abs(d) / l) + math.sin(abs(d) / l)); return A * (ph(y - yt) - ph(y - yb))


def f03():
    f = Fig("dfr03_nashi", 474, "ダイアフラムがないと、梁のフランジが柱の薄い板を曲げてしまいます。", "柱を縦に切った断面です。変形は大きく描き、梁のウェブは省いています。")
    a, b = f.panels(["ダイアフラムなし", "ダイアフラムあり"], ["r", "t"]); y0, y1, yt, yb, B, t = 84, 366, 158, 296, 120, 10
    for p, A in ((a, 24), (b, 0)):
        xl, xr = p.x0 + 92, p.x0 + 92 + B; ys = [y0 + (y1 - y0) * i / 140 for i in range(141)]; w = [wall_w(y, yt, yb, A) for y in ys]
        f.rect(xl, y0, t, y1 - y0, "#9fb0c2", "navy", 2); 
        if A: f.line(xr, y0, xr, y1, "slate", 1.6, "6 5")
        f.poly([(xr - t + v, y) for y, v in zip(ys, w)] + [(xr + v, y) for y, v in reversed(list(zip(ys, w)))], "#9fb0c2", "navy", 2)
        for y in (y0, y1): zigh(f, xl, xr, y, "slate", 1.6)
        for y, s, c, nm, ps in ((yt, 1, "teal", "引張", "上フランジが引っ張る"), (yb, -1, "purple", "圧縮", "下フランジが押す")):
            x = xr + s * A; f.rect(x, y - 7, p.x0 + 316 - x, 14, STEEL, "navy", 2); X = p.x0 + 324
            f.arrow(X, y, X + 58, y, c, 5) if s > 0 else f.arrow(X + 58, y, X, y, c, 5); f.t(X + 68, y, nm, 17.5, "teald" if s > 0 else c, True, "l"); f.t(p.x0 + 234 if A else p.x0 + 224, y + (-25 if s > 0 else 27), ps, 16, "slate", a="l")
        if not A: dia(f, xl + t, yt - 10, B - 2 * t, 20); dia(f, xl + t, yb - 10, B - 2 * t, 20); f.t((xl + xr) / 2, 227, "中で", 17, "teald", True); f.t((xl + xr) / 2, 251, "支える", 17, "teald", True)
        f.t(xl - 14, 227, "柱の", 16, "navy", True, "r"); f.t(xl - 14, 250, "板", 16, "navy", True, "r")
    f.t(a.x0 + 262, 214, "外へふくらむ", 17.5, "red", True, "l"); f.leader(a.x0 + 258, 208, a.x0 + 92 + B + 10, 178); f.t(a.x0 + 262, 246, "内へへこむ", 17.5, "red", True, "l"); f.leader(a.x0 + 258, 252, a.x0 + 92 + B - 12, 278); F.append(f)


def f04():
    f = Fig("dfr04_nagare", 470, "ダイアフラムは、力を反対側の梁や、柱の側面の板へ流します。", "上フランジの高さで、柱を上から見た図です。緑の線は、引張力が流れる道すじを表します。")
    a, b = f.panels(["左右の梁が、同じ力で引くとき", "梁が片側だけのとき"], ["n", "n"]); cy, B, e, bf, t = 214, 156, 16, 96, 12
    for p, sd in ((a, "lr"), (b, "r")):
        cx = p.cx if sd == "lr" else p.cx - 66; planjoint(f, cx, cy, B, e, bf, 66, "through", sd, t); L = B / 2 + e
        if sd == "lr":
            for d in (-30, 0, 30): f.line(cx - L - 50, cy + d, cx + L + 50, cy + d, "teal", 3)
            f.arrow(cx + L + 72, cy, cx + L + 124, cy, "teal", 5.4); f.arrow(cx - L - 72, cy, cx - L - 124, cy, "teal", 5.4); f.t(cx + L + 98, cy - 24, "引く", 17, "teald", True); f.t(cx - L - 98, cy - 24, "引く", 17, "teald", True)
            f.t(cx, 340, "まっすぐ反対側へ通り抜ける", 18, "teald", True)
        else:
            for q in (-1, 1):
                f.rect(cx - B / 2 + 14, cy + q * (B / 2 - t / 2) - t / 2, B - 28, t, "#7fb2dc", "blue", 2)
                for k, (d, xe) in enumerate(((10, -44), (24, -8), (38, 28))): f.path(f"M {cx + L + 50} {cy + q * d} H {cx + xe + 34} Q {cx + xe} {cy + q * d} {cx + xe} {cy + q * (B / 2 - t)}", "teal", 3)
                f.arrow(cx + 46, cy + q * (B / 2 + e + 15), cx - 46, cy + q * (B / 2 + e + 15), "blue", 4.6)
            f.arrow(cx + L + 72, cy, cx + L + 124, cy, "teal", 5.4); f.t(cx + L + 98, cy - 24, "引く", 17, "teald", True); f.t(cx + L + 16, cy - B / 2 - e - 15, "側面の板が引き止める", 17, "blue", True, "l"); f.t(cx + L + 16, cy + B / 2 + e + 15, "側面の板が引き止める", 17, "blue", True, "l")
            f.t(p.cx, 362, "2枚の側面へ分かれて流れる", 18, "teald", True)
    F.append(f)


def endforce(f, x, y, H, tf, w, j, M, num=False):
    """梁の端（左の切り口）に働く引張・圧縮の組。x=切り口、y=上面"""
    hside(f, x, x + w, y, H, tf, cutr=True); yt, yb = y + tf / 2, y + H - tf / 2
    f.arrow(x - 4, yt, x - 72, yt, "teal", 5.4); f.arrow(x - 72, yb, x - 4, yb, "purple", 5.4); f.vdim(x + 46, yt, yb, j, "navy", 17); return yt, yb


def f05():
    f = Fig("dfr05_keisan", 456, "端の曲げを、上下のフランジの中心の間隔で割ると、フランジの力になります。", "ウェブが受け持つ曲げを省いた見積もりです。梁に軸力はないものとします。")
    a, b = f.panels(["曲げは、引張と圧縮の組になる", "フランジの力を計算する"], ["n", "t"], [1.18, 1]); x, y, H, tf = a.x0 + 224, 112, 200, 14
    yt, yb = endforce(f, x, y, H, tf, 158, "387 mm", None); f.t(x - 40, yt - 24, "引張 T", 18, "teald", True); f.t(x - 40, yb + 26, "圧縮 C", 18, "purple", True)
    f.moment(x - 74, (yt + yb) / 2, 36, False, None, "orange", 4.4, span=230, start=-65); f.t(x - 122, (yt + yb) / 2 - 12, "端の曲げ", 17, WC, True, "r"); f.t(x - 122, (yt + yb) / 2 + 13, "200 kN・m", 17, WC, True, "r")
    f.vdim(x + 178, y, y + H, "400 mm", ext=x + 162); f.t(x + 96, 346, "梁 H-400×200×8×13", 17, "navy", True)
    f.t(b.x0 + 16, 86, "① 中心の間隔", 18, "navy", True, "l"); f.eq(b.cx, 122, "j=400−13=387\\,mm", 21); f.line(b.x0 + 16, 154, b.x1 - 16, 154, "line", 1.6)
    f.t(b.x0 + 16, 180, "② フランジの力", 18, "navy", True, "l"); f.eq(b.cx, 226, "T=C=\\frac{M}{j}", 22); f.eq(b.cx, 296, "=\\frac{200}{0.387}≒517\\,kN", 22, "teald"); f.t(b.cx, 344, "387 mm ＝ 0.387 m", 16, "slate"); F.append(f)


def f06():
    f = Fig("dfr06_tooshi", 510, "通しダイアフラムは、柱を切って板をはさみ、溶接でつなぎ直します。", "板は柱より少し大きくし、出した所に梁のフランジを溶接します。溶接の形は簡単に描いています。")
    a, b = f.panels(["柱を切って、板をはさむ", "溶接する所（柱の右側を拡大した断面）"], ["n", "t"], [0.78, 1.22]); X, B, y = a.x0 + 118, 92, 78
    for nm, w, h, k in (("柱（上の階）", B, 60, 1), ("ダイアフラム", B + 28, 15, 2), ("短く切った柱", B, 84, 0), ("ダイアフラム", B + 28, 15, 2), ("柱（下の階）", B, 60, 3)):
        if k == 2: dia(f, X - w / 2, y, w, h)
        else: colside(f, X, y, y + h, w, cut=k == 1, cutb=k == 3)
        f.t(X + 76, y + h / 2, nm, 17, "teald" if k == 2 else "navy", True, "l"); y += h
        y += 23
    W, ym, tw_, td, tf, pr = b.x0 + 196, 234, 44, 58, 40, 74; yp, yq = ym - td / 2, ym + td / 2; Xp = W + pr; g = 34
    cut(f, b.x0 + 34, yp, Xp - b.x0 - 34, td, DIA, DC, "l", 2.4)
    f.poly([(W - tw_, 92), (W, 92), (W, yp - g), (W - tw_, yp)], COLF, None); f.line(W - tw_, 92, W - tw_, yp, "navy", 2.2); f.line(W, 92, W, yp - g, "navy", 2.2); f.poly([(W - tw_, yp), (W, yp - g), (W + 9, yp)], WELD, WC, 1.8); zigh(f, W - tw_, W, 92, s=5)
    f.poly([(W - tw_, 376), (W, 376), (W, yq + g), (W - tw_, yq)], COLF, None); f.line(W - tw_, 376, W - tw_, yq, "navy", 2.2); f.line(W, 376, W, yq + g, "navy", 2.2); f.poly([(W - tw_, yq), (W, yq + g), (W + 9, yq)], WELD, WC, 1.8); zigh(f, W - tw_, W, 376, s=5)
    fy0, fy1 = ym - tf / 2, ym + tf / 2; xe = b.x1 - 26; f.poly([(Xp + 30, fy0), (xe, fy0), (xe, fy1), (Xp, fy1)], STEEL, None); f.line(Xp + 30, fy0, xe, fy0, "navy", 2.2); f.line(Xp, fy1, xe, fy1, "navy", 2.2); f.poly([(Xp, fy1), (Xp, fy0 - 3), (Xp + 15, fy0 - 8), (Xp + 33, fy0)], WELD, WC, 1.8); zig(f, xe, fy0, fy1)
    f.t(b.x0 + 100, ym, "ダイアフラム", 17.5, "teald", True); f.t(W - tw_ - 12, 128, "柱の板（上）", 16.5, "navy", True, "r"); f.t(W - tw_ - 12, 346, "柱の板（下）", 16.5, "navy", True, "r"); f.t((Xp + xe) / 2 + 20, ym, "梁のフランジ", 17, "navy", True)
    f.t(W + 150, 118, "完全溶込み溶接（3か所）", 17.5, WC, True, maxw=250)
    for q in ((W + 60, 132, W - 8, yp - 10), (W + 110, 132, Xp + 10, fy0 + 4)): f.leader(*q, WC)
    f.line(W + 52, 306, W - 8, yq + 12, WC, 1.5); f.circle(W - 8, yq + 12, 3, WC, None); f.t(W + 58, 312, "ここも溶接", 16, WC, a="l")
    F.append(f)


def f07():
    f = Fig("dfr07_uchisoto", 474, "内ダイアフラムは柱の中に隠れ、外ダイアフラムは柱の外に大きく出ます。", "左は柱を縦に切った断面、右は上から見た図です。右では、梁を省いています。")
    a, b = f.panels(["内ダイアフラム：柱の中に板を入れる", "外ダイアフラム：仕上げの板と当たりやすい"], ["n", "n"], size=19); xl, xr, t = a.cx - 74, a.cx + 74, 13
    y0, y1, yt, yb = 86, 352, 146, 292
    for y in (yt, yb):
        dia(f, xl + t, y - 11, 148 - 2 * t, 22)
        for q in (-1, 1):
            x = a.cx + q * 74; f.rect(min(x, x + q * 96), y - 7, 96, 14, STEEL, "navy", 2); f.poly([(x, y - 10), (x + q * 12, y - 7), (x, y + 7)], WELD, WC, 1.4); xi = a.cx + q * (74 - t); f.rect(min(xi, xi - q * 9), y - 11, 9, 22, WELD, WC, 1.4)
    for x in (xl, xr - t): f.rect(x, y0, t, y1 - y0, "#9fb0c2", "navy", 2)
    zigh(f, xl, xr, y0, "slate", 1.6); zigh(f, xl, xr, y1, "slate", 1.6); f.t(a.cx, 196, "柱の中を", 17, WC, True); f.t(a.cx, 220, "溶接する", 17, WC, True); f.leader(a.cx + 40, 208, a.cx + 74 - t - 5, 156, WC)
    f.t(a.x0 + 8, 208, "ふつう柱は", 16.5, "navy", True, "l"); f.t(a.x0 + 8, 232, "切らない", 16.5, "navy", True, "l"); f.leader(a.x0 + 97, 220, xl + 6, 220); f.t(a.x1 - 8, 112, "梁のフランジ", 16.5, "navy", True, "r"); f.t(a.cx, 376, "中の溶接は、小さな孔をあけて行う方法など", 16.5, "slate", maxw=a.w - 6)
    cx, cy, B, e, m = b.cx - 20, 212, 108, 48, 24; dia(f, cx - B / 2 - e, cy - B / 2 - e, B + 2 * e, B + 2 * e); f.rect(cx - B / 2, cy - B / 2, B, B, "#9fb0c2", "navy", 2, rx=22); f.rect(cx - B / 2 + 11, cy - B / 2 + 11, B - 22, B - 22, "white", "navy", 1.8, rx=11); f.t(cx, cy, "柱", 18, "navy", True)
    f.rect(cx - B / 2 - m, cy - B / 2 - m, B + 2 * m, B + 2 * m, "none", "red", 2.6, dash="9 6"); f.t(b.x1 - 6, 176, "仕上げの板", 16.5, "red", True, "r"); f.t(b.x1 - 6, 199, "を張る位置", 16.5, "red", True, "r"); f.leader(b.x1 - 88, 189, cx + B / 2 + m, 206, "red")
    f.t(b.x1 - 6, 262, "外へ出る", 16.5, "teald", True, "r"); f.leader(b.x1 - 76, 264, cx + B / 2 + e - 10, 274, "teald"); f.t(b.cx, 376, "溶接は外からできるが、板が仕上げの線を越える", 16.5, "slate", maxw=b.w - 6); F.append(f)


def closeup(f, xm, ym, td, tf, sh, s, wl=100, wr=112, ok=True):
    """ダイアフラムの端と梁フランジの拡大。sh=梁フランジの上へのずれ(mm)。戻り値=(板の上端, 下端, フランジの上端, 下端)"""
    a, b, c, d = ym - td * s / 2, ym + td * s / 2, ym - (tf / 2 + sh) * s, ym + (tf / 2 - sh) * s
    cut(f, xm - wl, a, wl, b - a, DIA, DC, "l"); f.poly([(xm + 26, c), (xm + wr, c), (xm + wr, d), (xm, d)], STEEL, None); f.line(xm + 26, c, xm + wr, c, "navy", 2.2); f.line(xm, d, xm + wr, d, "navy", 2.2); f.poly([(xm, d), (xm, max(c, a)), (xm + 26, c)] if c >= a else [(xm, d), (xm, a), (xm + 26, c)], WELD, WC, 1.6); zig(f, xm + wr, c, d); return a, b, c, d


def f08():
    f = Fig("dfr08_atsusa", 470, "板を梁フランジより厚くしておくと、高さが少しずれても内側に収まります。", "3 mm のずれは、説明のための仮の値です。")
    ps = f.panels(["板 19 mm：中心がそろう", "板 19 mm：3 mm ずれる", "板 16 mm：3 mm ずれる"], ["t", "t", "r"], size=19.5, divider=False); s = 5.0; ym = 196; [f.line(x, 70, x, 334, "line", 1.6) for x in (309.3, 630.7)]
    for p, td, sh, m, m2, ng in zip(ps, (19, 19, 16), (0, 3, 3), ("上下に 3 mm の余裕", "上の端がちょうどそろう", "1.5 mm はみ出す"), ("（19 − 13）÷ 2 ＝ 3 mm", None, None), (0, 0, 1)):
        xm = p.cx - 6; a, b, c, d = closeup(f, xm, ym, td, 13, sh, s, 104, 104); f.line(xm - 112, ym, xm + 116, ym, "slate", 1.4, CHAIN)
        f.t(xm - 52, ym - 20, f"{td} mm", 18, "teald", True); f.t(xm + 68, ym - sh * s - (16 if not sh else 8), "13 mm", 18, "navy", True)
        if not sh:
            for u, v in ((a, c), (d, b)): f.line(xm + 4, a if u == a else b, xm + 48, a if u == a else b, "teald", 1.4, "4 3")
            for u, v in ((a, c), (d, b)): f.arrow(xm + 40, u, xm + 40, v, "teald", 1.6, 5, both=True)
            f.t(xm + 54, a, "3 mm", 16, "teald", True, "l"); f.t(xm + 54, b + 1, "3 mm", 16, "teald", True, "l")
        elif not ng: f.line(xm - 100, a, xm + 100, a, "teald", 1.6, "5 4"); f.t(p.cx, a - 20, "同じ高さ", 16, "teald", True)
        else: f.line(xm, a, xm + 112, a, "red", 1.6, "5 4"); f.rect(xm + 28, c, 74, a - c, "#f3b8aa", "red", 1.4); f.t(p.cx, c - 20, "ここが外に出る", 16, "red", True)
        (f.cross if ng else f.check)(p.x0 + 30, 290, 9 if ng else 11); f.t(p.x0 + 52, 290, m, 18, "red" if ng else "teald", True, "l", maxw=p.w - 58); m2 and f.t(p.x0 + 52, 318, m2, 15.5, "slate", a="l", maxw=p.w - 54)
    f.t(470, 364, "必要な厚さ ＝ 梁フランジの厚さ ＋ 見込むずれ × 2 ＝ 13 ＋ 3 × 2 ＝ 19 mm", 19, "navy", True); F.append(f)


def f09():
    f = Fig("dfr09_zaishitsu", 470, "柱が大きく曲がると、通しダイアフラムは厚さの向きに引っ張られます。", "そのため、厚さの向きの性能を保証した SN材の C種 が、よく使われます。")
    a, b, c = f.panels(["柱が曲がると、片側が引っ張られる", "拡大すると", "厚さの向きに弱い板だと"], ["n", "n", "r"], [1.05, 1, 1], size=18.5)
    X, B = a.cx - 10, 84; colside(f, X, 128, 352, B); dia(f, X - B / 2 - 13, 226, B + 26, 17); f.moment(X, 116, 40, True, None, "orange", 4.4, span=150, start=-165)
    f.t(X + 52, 96, "曲げ", 17, WC, True, "l"); f.arrow(X - B / 2 + 7, 206, X - B / 2 + 7, 156, "teal", 5); f.arrow(X + B / 2 - 7, 156, X + B / 2 - 7, 206, "purple", 5); f.t(X - B / 2 - 12, 178, "引張", 17, "teald", True, "r"); f.t(X + B / 2 + 12, 178, "圧縮", 17, "purple", True, "l")
    f.circle(X - B / 2, 234, 27, "none", "red", 2.4); f.t(X - B / 2 - 32, 274, "右で拡大", 16, "red", True, "r", maxw=80)
    for p, bad in ((b, 0), (c, 1)):
        x, w, y, h = p.cx + 4, 46, 192, 64; f.rect(p.cx - 116, y, 232, h, DIA, DC, 2.4); f.rect(x - w / 2, 118, w, y - 118, "#9fb0c2", "navy", 2); f.rect(x - w / 2, y + h, w, 74, "#9fb0c2", "navy", 2); [f.poly([(x - w / 2 - 6, v), (x + w / 2 + 6, v), (x + w / 2, v + q * 13), (x - w / 2, v + q * 13)], WELD, WC, 1.6) for v, q in ((y, -1), (y + h, 1))]
        f.arrow(x, 160, x, 84, "teal", 6); f.arrow(x, y + h + 32, x, y + h + 106, "teal", 6)
        if not bad: f.arrow(p.cx - 86, y + 5, p.cx - 86, y + h - 5, "red", 2.6, 9, both=True); f.t(p.cx - 74, y + 21, "厚さ", 16, "red", True, "l"); f.t(p.cx - 74, y + 43, "の向き", 16, "red", True, "l"); f.t(p.cx + 44, 150, "柱の板", 16.5, "navy", True, "l"); f.t(p.cx + 44, 290, "柱の板", 16.5, "navy", True, "l"); f.t(p.cx - 118, y + h + 22, "ダイアフラム", 15, "teald", True, "l")
        else:
            for k in (1, 2, 3, 4, 5): f.line(p.cx - 113, y + h * k / 6, p.cx + 113, y + h * k / 6, "#6fb9aa", 1.2)
            u = h / 6; f.curve([(x - 62, y + 3 * u), (x - 40, y + 3 * u), (x - 36, y + 2 * u), (x - 8, y + 2 * u), (x - 4, y + 3 * u), (x + 20, y + 3 * u), (x + 24, y + 2 * u), (x + 60, y + 2 * u)], "red", 4.6); f.t(p.cx + 40, 284, "層がはがれる", 16.5, "red", True, "l", maxw=106); f.t(p.cx + 40, 307, "ような割れ", 16.5, "red", True, "l", maxw=106)
    F.append(f)


def f10():
    f = Fig("dfr10_dansa", 500, "左右の梁の高さが違うときは、板の枚数か、梁の端の形で合わせます。", "上フランジの高さをそろえた例です。梁の継手や、ボルトの板は省いています。")
    ps = f.panels(["板を3枚にする", "梁の端を斜めに広げる", "段差が小さい"], ["t", "t", "r"]); y, tf, dt, B, e = 138, 9, 14, 80, 12
    for p, H2, k in zip(ps, (104, 116, 146), (0, 1, 2)):
        H1 = 168; X = p.cx; colside(f, X, y - 54, y + H1 + 50, B); xl, xr = X - B / 2 - e, X + B / 2 + e; hside(f, p.x0 + 14, xl, y, H1, tf, cutl=True)
        if k != 1: hside(f, xr, p.x1 - 14, y, H2, tf, cutr=True)
        else:
            x1, xk = p.x1 - 14, xr + 48; f.poly([(xr, y), (x1, y), (x1, y + H2), (xk, y + H2), (xr, y + H1)], STEEL, None); f.line(xr, y, x1, y, "navy", 2.2); f.line(xr, y + tf, x1, y + tf, "navy", 2.2); f.curve([(x1, y + H2), (xk, y + H2), (xr, y + H1)], "navy", 2.2); f.curve([(x1, y + H2 - tf), (xk - 3, y + H2 - tf), (xr, y + H1 - tf * 1.4)], "navy", 2.2); zig(f, x1, y, y + H2); f.line(xr, y, xr, y + H1, "navy", 2.2)
        lv = [y + tf / 2, y + H1 - tf / 2] + ([y + H2 - tf / 2] if k != 1 else [])
        for v in lv: dia(f, xl, v - dt / 2, B + 2 * e, dt)
        if k == 2: f.circle(X + 4, y + (H1 + H2) / 2 - tf / 2, 30, "none", "red", 2.8)
        a, s = (("上は共通、下は2枚", "左右の下フランジに1枚ずつ"), ("板は2枚で済む", "低い梁の端を、柱の近くで高くする"), ("板どうしが近すぎる", "間に手が入らず、溶接できない"))[k]
        (f.cross if k == 2 else f.check)(p.x0 + 24, 384, 9 if k == 2 else 10); f.t(p.x0 + 44, 384, a, 17.5, "red" if k == 2 else "teald", True, "l", maxw=p.w - 48); f.t(p.cx, 408, s, 15.5, "slate", maxw=p.w)
    F.append(f)


def f11():
    f = Fig("dfr11_zure", 486, "内ダイアフラムのずれの上限は、間にはさむ柱の板が、梁フランジより厚いかどうかで変わります。", "平成12年建設省告示第1464号 第二号イ(1)")
    a, b = f.panels(["柱の板が、梁フランジより厚い", "柱の板が、梁フランジの厚さ以下"], ["n", "n"]); s, tf = 5.0, 13
    for p, tc, r, cap in ((a, 16, 4, 5), (b, 12, 5, 4)):
        e = min(tf / r, cap); xm = p.cx; ym = 186; h = tf * s; w = tc * s; cut(f, xm - w / 2, 78, w, 218, "#c3cfdb", "navy", "tb")
        f.rect(xm - w / 2 - 128, ym - h / 2, 128, h, DIA, DC, 2.4); f.rect(xm + w / 2, ym - h / 2 - e * s, 128, h, STEEL, "navy", 2.2); f.t(xm - w / 2 - 74, ym - 12, "ダイアフラム", 16, "teald", True); f.t(xm - w / 2 - 74, ym + 13, "（柱の中）", 15.5, "slate"); f.t(xm + w / 2 + 64, ym - e * s - 12, "梁フランジ", 16.5, "navy", True); f.t(xm + w / 2 + 64, ym - e * s + 13, "13 mm", 16.5, "navy")
        f.t(xm, 104, "柱の板", 16, "navy", True, maxw=w - 4, minsize=14.5); f.t(xm, 276, f"{tc} mm", 16.5, "navy", True, maxw=w - 6)
        y0, y1 = ym - h / 2 - e * s, ym - h / 2; f.line(xm - w / 2 - 34, y0, xm + w / 2 - 2, y0, "red", 1.6, "5 4"); f.arrow(xm - w / 2 - 11, y0 - 24, xm - w / 2 - 11, y0, "red", 2.2, 8); f.arrow(xm - w / 2 - 11, y1 + 24, xm - w / 2 - 11, y1, "red", 2.2, 8); f.t(xm - w / 2 - 22, y0 - 17, "ずれ e", 17.5, "red", True, "r")
        f.t(p.cx, 324, f"e は、フランジ厚の 1/{r} 以下 かつ {cap} mm 以下", 18.5, "red", True, maxw=p.w - 8); f.eq(p.cx, 368, "13×\\frac{1}{%d}=%s\\,mm\\,以下" % (r, f"{tf / r:g}"), 20)
    F.append(f)


def f12():
    f = Fig("dfr12_machigai", 520, "高さをそろえ、梁フランジより厚い板を選び、板の名前を区別します。", "パネルゾーンは、上下のダイアフラムにはさまれた、柱の側面の板の部分です。")
    ps = f.panels(["高さがずれている", "板が梁フランジより薄い", "パネルゾーンと混同する"], ["r", "r", "r"], size=19); a, b, c = ps
    for p, rows in ((a, ((19, 12, 1), (19, 0, 0))), (b, ((9, 0, 1), (19, 0, 0)))):
        for (td, sh, ng), ym in zip(rows, (146, 330)):
            f.rect(p.x0 + 4, ym - 74, p.w - 8, 156, "#fdf1ee" if ng else "#e9f6f2", None); xm = p.cx + 14; closeup(f, xm, ym, td, 13, sh, 3.0, 78, 88); W = xm - 26
            y0, y1 = ym - td * 1.5, ym + td * 1.5; f.rect(W - 26, ym - 60, 24, y0 - ym + 60, "#9fb0c2", "navy", 1.8); f.rect(W - 26, y1, 24, ym + 46 - y1, "#9fb0c2", "navy", 1.8)
            (f.cross if ng else f.check)(p.x0 + 26, ym - 50, 9 if ng else 11)
    f.t(a.cx, 208, "梁フランジが板の外へ出る", 16.5, "red", True); f.t(a.cx, 394, "板の厚さの内側に収める", 16.5, "teald", True); f.t(b.cx, 208, "上下とも、板からはみ出す", 16.5, "red", True); f.t(b.cx, 394, "梁フランジより厚い板にする", 16.5, "teald", True)
    X, B = c.cx + 26, 86
    for ng, y in ((1, 98), (0, 282)):
        f.rect(c.x0 + 4, y - 26, c.w - 8, 156, "#fdf1ee" if ng else "#e9f6f2", None); colside(f, X, y - 14, y + 92, B); f.rect(X - B / 2 + 3, y + 10, B - 6, 58, "#f6cdbf" if ng else "#bcd9f0", "red" if ng else "blue", 2)
        for v in (y + 3, y + 73): dia(f, X - B / 2 - 9, v - 6, B + 18, 13)
        (f.cross if ng else f.check)(c.x0 + 26, y - 2, 9 if ng else 11)
    f.t(X, 126, "パネル", 15.5, "red", True); f.t(X, 148, "ゾーン", 15.5, "red", True); f.t(c.cx, 208, "側面をダイアフラムと呼ぶ", 16.5, "red", True, maxw=c.w - 14); f.t(X, 310, "パネル", 15.5, "blue", True); f.t(X, 332, "ゾーン", 15.5, "blue", True); f.leader(c.x0 + 72, 300, X - B / 2 - 6, 286, "teald"); f.t(c.x0 + 42, 312, "水平", 15.5, "teald", True); f.t(c.cx, 394, "水平の板がダイアフラム", 16.5, "teald", True); F.append(f)


def f13():
    f = Fig("dfr13_mondai", 372); a, = f.panels("練習問題：フランジの力と、板の厚さを求めよう", ["o"], bottom=372); x, y, H, tf = 380, 104, 176, 13
    hside(f, x, x + 300, y, H, tf, cutr=True); yt, yb = y + tf / 2, y + H - tf / 2; f.arrow(x - 4, yt, x - 76, yt, "teal", 5.4); f.arrow(x - 76, yb, x - 4, yb, "purple", 5.4); f.t(x - 86, yt, "引張 T ＝ ？", 19, "teald", True, "r"); f.t(x - 86, yb, "圧縮 C", 18, "purple", True, "r")
    f.moment(x - 78, (yt + yb) / 2, 34, False, None, "orange", 4.4, span=230, start=-65); f.t(x - 126, (yt + yb) / 2, "端の曲げ 150 kN・m", 18, WC, True, "r"); f.vdim(x + 330, y, y + H, "梁せい 350 mm", ext=x + 306, size=17); f.leader(x + 176, 142, x + 176, yt); f.t(x + 176, 156, "フランジ厚 12 mm", 17, "navy", True); f.t(x + 150, 226, "ウェブの分担は考えない", 16, "slate"); f.t(470, 334, "（1）上のダイアフラムに入る力は？　（2）上下に 3 mm のずれを見込む板の厚さは？", 18.5, "navy", True); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
