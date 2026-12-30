# -*- coding: utf-8 -*-
"""単位体積重量 — 図版。値はすべてこのファイルの中で計算して描く"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from kb import *
F = []
G = 9.80665
RC = 24.0
DEN = dict(steel=7.85, water=1.0, sugi=0.38)
STEELW = DEN["steel"] * G
WOODC = "#ecd9b8"
REDF = "#f3b9ab"
GREENF = "#cfe9e1"


def fat(f, x, y, L, c="orange", w=20, up=False):
    """長さ L がそのまま力の大きさになる太い矢印（下向き。up で上向き）"""
    s = -1 if up else 1; hd = min(16, L); hw = w * 0.95 * hd / 16
    if L > hd: f.rect(x - w / 2, min(y, y + s * (L - hd)), w, L - hd, c)
    f.poly([(x - hw, y + s * (L - hd)), (x + hw, y + s * (L - hd)), (x, y + s * L)], c)


def f01():
    f = Fig("tjr01_toha", 442, "1 m^3 あたりの重さを kN で表したものが、単位体積重量です。", "矢印の長さは、重さに比例させています。人の身長は 1.7 m です。")
    ps = f.panels(["鋼材", "鉄筋コンクリート", "水", "スギ（木材）"], ["n", "t", "n", "n"], gap=18)
    vals = [STEELW, RC, DEN["water"] * G, DEN["sugi"] * G]; lab = ["約77 kN", "24 kN", "約9.8 kN", "約3.7 kN"]; fl = [STEEL, CONC, WATER, WOODC]; S = 66; yb = 202
    for i, p in enumerate(ps):
        x = p.x0 + (52 if i != 1 else 30)
        box(f, x, yb, S, S, 40, fl[i]); f.t(x + S / 2, yb - S / 2, "1 m^3", 17, "navy", True); f.line(p.x0 + 8, yb + 1, p.x1 - 8, yb + 1, "slate", 2)
        fat(f, x + S / 2, yb + 8, vals[i] * 1.5); f.t(x + S / 2 + 26, yb + 24, lab[i], 20, "#b24d0c", True, "l")
        if i == 1: person(f, p.x1 - 40, yb, S * 1.7)
    F.append(f)


def f02():
    f = Fig("tjr02_mitsudo", 410, "密度は質量、単位体積重量は力。重力加速度を掛けるとつながります。", "どちらも、同じ 1 m^3 の鉄筋コンクリートを表しています。")
    a, b, c = f.panels(["密度（質量）", "重力加速度を掛ける", "単位体積重量（力）"], ["n", "o", "t"], [1, 0.86, 1])
    pans = balance(f, a.cx, a.y0 + 78, 84, 0); (xl, yl), (xr, yr) = pans
    box(f, xl - 21, yl, 28, 24, 15, CONC); weight(f, xr, yr, "", 38, 25); f.t(xl, yl + 26, "1 m^3", 16, "navy", True); f.t(xr, yr + 26, "分銅", 16, "slate")
    f.t(a.cx, a.y1 - 78, "2,450 kg/m^3", 23, "navy", True); f.t(a.cx, a.y1 - 44, "てんびんで比べる量", 16.5, "slate"); f.t(a.cx, a.y1 - 18, "場所が変わっても同じ", 16.5, "slate")
    f.arrow(b.x0 + 40, b.y0 + 74, b.x1 - 40, b.y0 + 74, "orange", 9, 26); f.t(b.cx, b.y0 + 40, "× 約9.8 m/s^2", 20, "#b24d0c", True)
    f.lines(b.cx, b.y0 + 122, ["2,450 × 9.8", "＝ 24,010 N"], 19, "navy", True, lh=1.6); f.t(b.cx, b.y0 + 190, "≒ 24 kN", 22, "teal", True); f.t(b.cx, b.y1 - 18, "1 kN ＝ 1,000 N", 16.5, "slate")
    x = c.cx - 40; yb = c.y0 + 96; box(f, x, yb, 64, 64, 38, CONC); f.t(x + 32, yb - 32, "1 m^3", 17, "navy", True); f.line(c.cx - 100, yb + 2, c.cx + 100, yb + 2, "slate", 2.4); fat(f, x + 32, yb + 10, 50); f.t(x + 60, yb + 34, "下へ押す力", 16.5, "#b24d0c", True, "l")
    f.t(c.cx, c.y1 - 78 + 6, "24 kN/m^3", 23, "teal", True); f.t(c.cx, c.y1 - 42, "梁や地面に掛かる力", 16.5, "slate"); f.t(c.cx, c.y1 - 16, "構造計算で使う", 16.5, "slate"); F.append(f)


def f03():
    f = Fig("tjr03_nagare", 408, "厚さ、幅、長さを順に掛けると、求めたい形の重さになります。", "鉄筋コンクリートの板の例。はじめに体積 0.25 × 2 × 3 ＝ 1.5 m^3 を出し、24 を掛けても同じです。")
    ps = f.panels(["1 m^3 あたり", "1 m^2 あたり", "長さ 1 m あたり", "全体"], ["n", "n", "n", "t"], gap=18); S = 44; k = 0.62; yb = 220
    dims = [(1, 1, 1), (1, 1, 0.25), (2, 1, 0.25), (2, 3, 0.25)]; v = [RC, RC * 0.25, RC * 0.25 * 2, RC * 0.25 * 2 * 3]; un = ["kN/m^3", "kN/m^2", "kN/m", "kN"]; op = [None, "× 厚さ 0.25 m", "× 幅 2 m", "× 長さ 3 m"]
    for i, p in enumerate(ps):
        w, d, h = dims[i][0] * S, dims[i][1] * S * k, dims[i][2] * S; tot = w + d * math.cos(math.radians(38)); x = p.cx - tot / 2 if i < 3 else p.x1 - tot - 10
        _, _, dx, dy = box(f, x, yb, w, h, d, CONC)
        if i == 0: f.t(p.cx, p.y0 + 22, "鉄筋コンクリート", 18, "slate", True)
        else: f.t(p.cx, p.y0 + 22, op[i], 19, "#b24d0c", True)
        f.dim(x, x + w, yb + 16, f"{dims[i][0]} m", ext=yb + 3); f.t(x + w + dx / 2 + 12, yb - dy / 2 + 12, f"{dims[i][1]} m", 16, "slate", a="l")
        if i: f.t(x - 9, yb - h / 2, "0.25 m", 15.5, "slate", a="r") 
        else: f.t(x - 9, yb - h / 2, "1 m", 16, "slate", a="r")
        f.t(p.cx, p.y1 - 28, f"{v[i]:g} {un[i]}", 24, "teal" if i == 3 else "navy", True)
        if i: f.arrow(p.x0 - 26, p.y1 - 28, p.x0 + 12, p.y1 - 28, "orange", 5, 13)
    F.append(f)


def sect(f, cx, y, S, mode, wing=100):
    """スラブつき梁の断面。mode='full' 梁を全高で塗る / 'cut' スラブより下だけ塗る。戻り値 (x0,x1,ys,yb)"""
    bw, H, t = 0.4 * S, 0.7 * S, 0.15 * S; x0, x1 = cx - bw / 2, cx + bw / 2
    f.rect(x0 - wing, y, bw + 2 * wing, t, CONC2, "navy", 1.8)
    if mode == "full": f.rect(x0, y, bw, H, "#fbe3d2", "navy", 2.2); f.rect(x0, y, bw, t, REDF, "red", 2.4)
    else: f.rect(x0, y + t, bw, H - t, GREENF, "navy", 2.2)
    return x0, x1, y + t, y + H


def f04():
    f = Fig("tjr04_hari", 448, "床と梁を別々に数えるときは、重なる部分を片方から引きます。", "赤い部分を引かないと、1 m あたり 0.4 × 0.15 × 24 ＝ 1.44 kN を二重に数えます。")
    a, b = f.panels(["梁の高さを全部入れると", "スラブより下だけを数えると"], ["o", "t"]); S = 220; y = a.y0 + 42
    x0, x1, ys, yb = sect(f, a.cx, y, S, "full"); f.vdim(x1 + 120, y, yb, "0.7 m"); f.line(x1 + 103, y, x1 + 125, y, "slate", 1.1, op=0.7); f.line(x1 + 4, yb, x1 + 125, yb, "slate", 1.1, op=0.7); f.dim(x0, x1, yb + 18, "0.4 m", ext=yb + 4); f.t(x0 - 60, y + 0.075 * S, "スラブ", 16.5, "navy", True)
    f.t(a.x0 + 96, y - 24, "重なる部分", 17, "red", True); f.leader(a.x0 + 142, y - 24, x0 + 24, y + 12, "red")
    f.t(a.cx, a.y1 - 50, "0.4 × 0.7 × 24", 20, "navy", True); f.t(a.cx, a.y1 - 20, "＝ 6.72 kN/m", 22, "#b24d0c", True)
    x0, x1, ys, yb = sect(f, b.cx, y, S, "cut"); f.vdim(x1 + 26, ys, yb, "0.55 m", ext=x1 + 4); f.dim(x0, x1, yb + 18, "0.4 m", ext=yb + 4); f.t(b.cx, y + 0.075 * S, "スラブは床の重さで数える", 16.5, "navy", True); f.t(b.cx, (ys + yb) / 2, "梁", 19, "teald", True)
    f.vdim(x1 + 122, y, ys, "0.15 m", ext=x1 + 103)
    f.t(b.cx, b.y1 - 50, "0.4 × 0.55 × 24", 20, "navy", True); f.t(b.cx, b.y1 - 20, "＝ 5.28 kN/m", 22, "teal", True); F.append(f)


def f05():
    f = Fig("tjr05_hashira", 408, "柱は体積を、床は厚さを、単位体積重量に掛けます。", "柱は 1 本の重さ（kN）、床は 1 m^2 あたりの重さ（kN/m^2）で表すと便利です。")
    a, b = f.panels(["柱 1 本の重さ", "床 1 m^2 あたりの重さ"], ["n", "n"]); S = 56; yb = a.y1 - 34; x = a.x0 + 104
    f.line(a.x0 + 20, yb + 1, a.x0 + 222, yb + 1, "slate", 2.4); _, _, dx, dy = box(f, x, yb, 0.6 * S, 3.5 * S, 0.6 * S * 0.6, CONC); f.vdim(x - 16, yb - 3.5 * S, yb, "3.5 m", side="l", ext=x - 3); f.dim(x, x + 0.6 * S, yb + 16, "0.6 m", ext=yb + 4)
    f.t(x + 0.6 * S + dx + 6, yb - 12, "0.6 m", 15.5, "slate", a="l")
    X = a.x0 + 232; f.lines(X, a.y0 + 48, ["体積", "0.6 × 0.6 × 3.5"], 17.5, "slate", a="l"); f.t(X, a.y0 + 102, "＝ 1.26 m^3", 19, "navy", True, "l"); f.t(X, a.y0 + 156, "1.26 × 24", 19, "navy", True, "l"); f.t(X, a.y0 + 190, "＝ 30.24 kN", 23, "teal", True, "l")
    S = 132; x = b.x0 + 78; y = b.y0 + 134; d = S * 0.62; _, _, dx, dy = box(f, x, y, S, 0.15 * S, d, CONC); f.t(x + (S + dx) / 2, y - 0.15 * S - dy / 2, "1 m^2 の床", 18, "navy", True); f.dim(x, x + S, y + 18, "1 m", ext=y + 4); f.t(x + S + dx / 2 + 14, y - dy / 2 + 12, "1 m", 16, "slate", a="l")
    f.t(x - 9, y - 0.075 * S, "0.15 m", 16, "slate", a="r"); f.t(b.cx, b.y0 + 208, "0.15 × 24 ＝ 3.6 kN/m^2", 22, "teal", True); f.t(b.cx, b.y1 - 16, "仕上げ・天井・設備は別に足す", 16.5, "slate"); F.append(f)


def cyl(f, x, y0, y1, r, fill=CONC, ry=None):
    ry = ry or r * 0.32; f.path(f"M {x - r} {y0} V {y1} A {r} {ry} 0 0 0 {x + r} {y1} V {y0}", "navy", 2, fill); f.ellipse(x, y0, r, ry, "#f2f6f9", "navy", 2)


def f06():
    f = Fig("tjr06_enchu", 420, "円柱は、円の断面積 πD^2/4 に長さと単位体積重量を掛けます。", "D は直径です。円の面積は、同じ幅の正方形の約 0.785 倍になります。")
    a, b = f.panels(["直径 1.0 m・長さ 10 m の杭", "断面積から重さへ"], ["n", "t"], [0.75, 1]); S = 21; x = a.cx - 10; y0 = a.y0 + 34; ground(f, a.x0 + 26, x - 14, y0); ground(f, x + 18, a.x1 - 26, y0)
    f.rect(a.x0 + 26, y0 + 13, a.w - 52, 10 * S + 14, "#f4eee4"); cyl(f, x, y0, y0 + 10 * S, S / 2, CONC, 3.4); f.vdim(x + 40, y0, y0 + 10 * S, "10 m", ext=x + 14); f.t(x - 20, y0 + 60, "直径 1.0 m", 16.5, "slate", a="r"); f.line(x - 18, y0 + 60, x - 11, y0 + 60, "slate", 1.5); f.t(x - 24, y0 + 150, "地盤", 16.5, "slate", a="r")
    S = 150; X = b.x0 + 28; Y = b.y0 + 38; f.rect(X, Y, S, S, "none", "slate", 1.6, dash="6 5"); f.circle(X + S / 2, Y + S / 2, S / 2, CONC, "navy", 2.4); f.dim(X, X + S, Y + S + 20, "D ＝ 1.0 m", ext=Y + S + 4); f.t(X + S / 2, Y + S / 2, "0.785 m^2", 19, "navy", True); f.t(X + S / 2, Y - 16, "点線：1 m 角の正方形", 15.5, "slate")
    x = X + S + 34; f.t(x, Y + 8, "① 断面積", 16.5, "slate", a="l"); f.t(x, Y + 36, "3.14 × 1.0^2 ÷ 4 ＝ 0.785 m^2", 18, "navy", True, "l", maxw=b.x1 - x - 4); f.t(x, Y + 78, "② 体積", 16.5, "slate", a="l"); f.t(x, Y + 106, "0.785 × 10 ＝ 7.85 m^3", 18, "navy", True, "l"); f.t(x, Y + 148, "③ 重さ", 16.5, "slate", a="l"); f.t(x, Y + 178, "7.85 × 24 ≒ 188 kN", 21, "teal", True, "l"); F.append(f)


def f07():
    f = Fig("tjr07_kouzai", 420, "鋼材は、断面積〔cm^2〕× 0.785 で 1 m あたりの kg になります。", "0.785 は、1 cm^2・1 m の鋼材の質量〔kg〕です。")
    a, b = f.panels(["なぜ 0.785 を掛けるのか", "H-300×150×6.5×9 の場合"], ["n", "t"]); x, y = a.x0 + 40, a.y0 + 70; f.rect(x, y, 330, 13, STEEL, "navy", 2); f.poly([(x, y), (x + 9, y - 8), (x + 339, y - 8), (x + 330, y)], "#eef2f6", "navy", 1.6); f.poly([(x + 330, y), (x + 339, y - 8), (x + 339, y + 5), (x + 330, y + 13)], "#b8c6d4", "navy", 1.6)
    f.dim(x, x + 330, y + 34, "100 cm", ext=y + 16); f.t(x + 262, y - 36, "1 cm^2", 16.5, "slate"); f.leader(x + 318, y - 32, x + 335, y + 1)
    f.lines(a.cx, a.y0 + 146, ["体積 1 × 100 ＝ 100 cm^3", "鋼材 1 cm^3 は 7.85 g"], 18, "slate", lh=1.65); f.t(a.cx, a.y0 + 214, "100 × 7.85 ＝ 785 g", 19, "navy", True); f.t(a.cx, a.y1 - 16, "＝ 0.785 kg", 23, "teal", True)
    k = 0.56; cx = b.x0 + 122; cy = b.y0 + 112; f.hsec(cx, cy, 300 * k, 150 * k, 6.5 * k + 1, 9 * k + 1); f.dim(cx - 75 * k, cx + 75 * k, cy + 150 * k + 20, "150 mm", ext=cy + 150 * k + 4); f.vdim(cx - 75 * k - 16, cy - 150 * k, cy + 150 * k, "300 mm", side="l", ext=cx - 75 * k - 3)
    x = b.x0 + 212; f.t(x, b.y0 + 24, "断面積 46.8 cm^2", 18, "slate", a="l"); f.t(x, b.y0 + 72, "46.8 × 0.785", 19, "navy", True, "l"); f.t(x, b.y0 + 104, "≒ 36.7 kg/m", 21, "navy", True, "l"); f.t(x, b.y0 + 158, "36.7 × 9.8 ÷ 1,000", 19, "navy", True, "l"); f.t(x, b.y0 + 190, "≒ 0.36 kN/m", 22, "teal", True, "l"); F.append(f)


def f08():
    f = Fig("tjr08_koukan", 424, "鋼管は断面積から、鋼板は厚さから、重さを求めます。", "鋼管の断面積は「厚さの中心を通る円周 × 厚さ」で求められます。")
    a, b = f.panels(["鋼管（外径 200・厚さ 10 mm）", "鋼板（厚さ 9 mm）"], ["n", "n"]); k = 0.78; cx, cy = a.x0 + 104, a.y0 + 106
    f.circle(cx, cy, 100 * k, STEEL, "navy", 2.2); f.circle(cx, cy, 90 * k, "white", "navy", 2.2); f.circle(cx, cy, 95 * k, "none", "orange", 2, "5 4"); f.dim(cx - 95 * k, cx + 95 * k, cy, "190 mm", "#b24d0c"); f.dim(cx - 100 * k, cx + 100 * k, cy + 100 * k + 20, "200 mm", ext=cy + 100 * k * 0.3); f.t(cx, cy + 100 * k + 52, "橙の点線＝厚さの中心", 15.5, "#b24d0c")
    x = a.x0 + 214; f.t(x, a.y0 + 24, "断面積", 16.5, "slate", a="l"); f.t(x, a.y0 + 52, "3.14 × 19 × 1.0", 19, "navy", True, "l"); f.t(x, a.y0 + 84, "≒ 59.7 cm^2", 20, "navy", True, "l"); f.t(x, a.y0 + 134, "1 m あたりの質量", 16.5, "slate", a="l"); f.t(x, a.y0 + 162, "59.7 × 0.785", 19, "navy", True, "l"); f.t(x, a.y0 + 196, "≒ 46.9 kg/m", 22, "teal", True, "l")
    S = 170; x = b.x0 + 96; y = b.y0 + 122; _, _, dx, dy = box(f, x, y, S, 6, S * 0.62, STEEL); f.t(x + (S + dx) / 2, y - 6 - dy / 2, "1 m^2 の鋼板", 18, "navy", True); f.dim(x, x + S, y + 18, "1 m", ext=y + 4); f.t(x + S + dx / 2 + 12, y - dy / 2 + 12, "1 m", 16, "slate", a="l"); f.t(x - 9, y - 3, "厚さ 9 mm", 16, "slate", a="r")
    f.t(b.cx, b.y0 + 182, "7,850 × 0.009 ＝ 70.65 kg/m^2", 19, "navy", True); f.t(b.cx, b.y0 + 218, "70.65 × 9.8 ÷ 1,000", 18, "navy"); f.t(b.cx, b.y1 - 16, "≒ 0.69 kN/m^2", 22, "teal", True); F.append(f)


def f09():
    f = Fig("tjr09_shiage", 406, "床の固定荷重は、構造体の重さに仕上げの重さを足します。", "モルタルは、厚さ 1 cm ごとに 200 N/m^2（建築基準法施行令第84条の表）で計算しています。")
    a, b = f.panels(["床の断面（層ごとに分ける）", "1 m^2 あたりの重さを積み上げる"], ["n", "t"]); k = 7; x, w = a.x0 + 24, 214; y = a.y0 + 38; m, s = 3 * k, 15 * k
    f.rect(x, y, w, m, "#f6e3cf", "navy", 1.8); f.rect(x, y + m, w, s, CONC, "navy", 2); f.vdim(x + w + 14, y, y + m, "モルタル 3 cm", ext=x + w + 3); f.vdim(x + w + 14, y + m, y + m + s, "スラブ 15 cm", ext=x + w + 3)
    f.t(x + w / 2, y + m + s / 2, "鉄筋コンクリート", 18, "navy", True); f.t(a.cx, a.y1 - 62, "モルタル：200 × 3 ＝ 600 N/m^2", 18, "#b24d0c", True); f.t(a.cx, a.y1 - 28, "スラブ：0.15 × 24 ＝ 3.6 kN/m^2", 18, "navy", True)
    K = 45; X, W2 = b.x0 + 70, 92; yb = b.y1 - 30; f.line(b.x0 + 30, yb, b.x0 + 210, yb, "slate", 2.4); f.rect(X, yb - 3.6 * K, W2, 3.6 * K, CONC, "navy", 2); f.rect(X, yb - 4.2 * K, W2, 0.6 * K, "#f6e3cf", "navy", 2)
    f.t(X + W2 / 2, yb - 1.8 * K, "3.6", 22, "navy", True); f.t(X + W2 / 2, yb - 3.9 * K, "0.6", 18, "#b24d0c", True); f.t(X + W2 / 2, yb + 18, "単位：kN/m^2", 15.5, "slate"); x = b.x0 + 232; f.t(x, yb - 3.9 * K, "600 N ＝ 0.6 kN", 17, "slate", a="l"); f.t(x, yb - 86, "3.6 ＋ 0.6", 20, "navy", True, "l"); f.t(x, yb - 50, "＝ 4.2 kN/m^2", 24, "teal", True, "l"); F.append(f)


def f10():
    f = Fig("tjr10_suichu", 432, "水の中では、押しのけた水の重さの分だけ軽くなります。", "地下室のように中が空だと、押しのける水が増えて、床を押し上げる力も大きくなります。")
    a, b, c = f.panels(["空気中の 1 m^3", "水の中の 1 m^3", "地下室の浮き上がり"], ["n", "t", "o"], [0.85, 1.05, 1.1]); K = 3.0; S = 64
    x = a.cx - 44; yb = a.y0 + 116; box(f, x, yb, S, S, 36, CONC); f.t(x + S / 2, yb - S / 2, "1 m^3", 17, "navy", True); fat(f, x + S / 2, yb + 8, 24 * K); f.t(x + S / 2 + 26, yb + 34, "24 kN", 20, "#b24d0c", True, "l"); f.t(a.cx, a.y1 - 18, "24 kN/m^3", 22, "navy", True)
    f.rect(b.x0 + 14, b.y0 + 18, b.w - 28, 214 - 10, WATER); f.line(b.x0 + 14, b.y0 + 18, b.x1 - 14, b.y0 + 18, "blue", 2.4); f.path(f"M {b.x0 + 14} {b.y0 + 4} V {b.y0 + 222} H {b.x1 - 14} V {b.y0 + 4}", "navy", 2.6)
    x = b.x0 + 62; box(f, x, yb, S, S, 36, CONC); f.t(x + S / 2, yb - S / 2, "1 m^3", 17, "navy", True); fat(f, x + 14, yb + 8, 24 * K); fat(f, x + 86, yb + 8 + 9.8 * K, 9.8 * K, "blue", up=True); f.t(x - 6, yb + 92, "重さ 24 kN", 16.5, "#b24d0c", True, "l"); f.t(x + 111, yb + 22, "浮力", 16.5, "blue", True, "l"); f.t(x + 111, yb + 46, "9.8 kN", 16.5, "blue", True, "l"); f.t(b.cx, b.y1 - 14, "24 − 9.8 ＝ 14.2 kN/m^3", 20, "teal", True)
    # 地下室
    gy = c.y0 + 60; wl = gy + 34; X0, X1 = c.cx - 88, c.cx + 88; bt = gy + 122; f.rect(c.x0 + 6, wl, c.w - 12, bt + 58 - wl, WATER); f.line(c.x0 + 6, wl, c.x1 - 6, wl, "blue", 2, "7 5"); f.t(c.x0 + 8, wl + 15, "地下水", 15.5, "blue", True, "l")
    ground(f, c.x0 + 6, X0, gy); ground(f, X1, c.x1 - 6, gy); f.rect(X0, gy - 4, X1 - X0, bt - gy + 4, CONC2, "navy", 2); f.rect(X0 + 16, gy + 12, X1 - X0 - 32, bt - gy - 34, "white", "navy", 1.8); fat(f, c.cx, gy - 42, 36); f.t(c.cx + 26, gy - 28, "建物の重さ", 16.5, "#b24d0c", True, "l", maxw=112)
    f.t(c.cx, gy + 54, "地下室", 17, "slate", True)
    for i in range(5): xx = X0 + 14 + (X1 - X0 - 28) * i / 4; f.arrow(xx, bt + 30, xx, bt + 4, "blue", 3.6, 11)
    f.t(c.cx, bt + 44, "水圧が床を押し上げる", 16.5, "blue", True); f.t(c.cx, c.y1 - 14, "重さが足りないと浮く", 18, "#b24d0c", True); F.append(f)


def f11():
    f = Fig("tjr11_machigai", 480, "長さは m に直し、重なりは引き、kg と kN を分けます。", "答えの桁がおかしいときは、単位を見直します。")
    ps = f.panels(["mm のまま掛ける", "重なりを2回数える", "kg と kN を混同する"], ["n", "n", "n"], gap=20); yo = ps[0].y0 + 176
    for p in ps: f.rect(p.x0 + 4, p.y0, p.w - 8, 158, "#fdf3ef"); f.rect(p.x0 + 4, yo - 6, p.w - 8, 158, "#eef8f4"); f.cross(p.x0 + 28, p.y0 + 24); f.check(p.x0 + 28, yo + 18)
    a, b, c = ps
    for y, col, w, h, l1, l2 in ((a.y0, "red", "400 mm", "700 mm", "400 × 700 × 24", "＝ 6,720,000"), (yo, "teal", "0.4 m", "0.7 m", "0.4 × 0.7 × 24", "＝ 6.72 kN/m")):
        f.rect(a.cx - 20, y + 10, 40, 70, CONC, "navy", 2); f.t(a.cx, y + 93, w, 15, "slate"); f.t(a.cx + 28, y + 45, h, 15, "slate", a="l"); f.t(a.cx, y + 114, l1, 17, "navy", True); f.t(a.cx, y + 138, l2, 18.5, col, True)
    for y, m, col, l1, l2 in ((b.y0, "full", "red", "梁 0.7 m 分 ＋ スラブ", "赤い部分が 2 回分"), (yo, "cut", "teal", "梁 0.55 m 分 ＋ スラブ", "重なりは 1 回だけ")): sect(f, b.cx + 6, y + 14, 122, m, 60); f.t(b.cx, y + 116, l1, 16.5, "navy", True); f.t(b.cx, y + 140, l2, 18, col, True)
    for y, col, l1, l2 in ((c.y0, "red", "36.7 kg/m を", "36.7 kN/m と書く"), (yo, "teal", "36.7 × 9.8 ÷ 1,000", "≒ 0.36 kN/m")): f.hsec(c.cx, y + 52, 84, 42, 3.4, 4); f.t(c.cx, y + 114, l1, 17, "navy", True); f.t(c.cx, y + 139, l2, 18.5, col, True)
    F.append(f)


def slab(f, x, y, S=46, k=0.62):
    _, _, dx, dy = box(f, x, y, 4 * S, 0.2 * S, 3 * S * k, CONC); h = 0.2 * S; f.dim(x, x + 4 * S, y + 20, "4 m", ext=y + 4); f.t(x + 4 * S + dx / 2 + 14, y - dy / 2 + 12, "3 m", 17, "slate", a="l"); f.t(x - 10, y - h / 2, "厚さ 200 mm", 16, "slate", a="r"); return x + (4 * S + dx) / 2, y - h - dy / 2


def f12():
    f = Fig("tjr12_mondai", 262); f.panels("練習問題：この床 1 枚の体積と重さを求めよう", ["o"], bottom=262); x, y = slab(f, 290, 212, 62); person(f, 760, 212, 1.7 * 62); f.line(690, 213, 830, 213, "slate", 2.4); f.t(778, 122, "身長 1.7 m", 15.5, "slate", a="l"); f.t(x, y, "鉄筋コンクリートの床", 19, "navy", True); F.append(f)


def f13():
    f = Fig("tjr13_kaitou", 404, "床 1 枚の重さは 57.6 kN、質量にすると約 5.9 t です。", "確かめ：1 m^2 あたり 0.2 × 24 ＝ 4.8 kN/m^2。面積 12 m^2 を掛けても 57.6 kN です。")
    a, b, c = f.panels(["① 体積", "② 重さ（力）", "③ 質量に直す"], ["n", "t", "n"]); S = 36
    _, _, dx, dy = box(f, a.x0 + 62, a.y0 + 116, 4 * S, 0.2 * S + 2, 3 * S * 0.62, CONC); f.dim(a.x0 + 62, a.x0 + 62 + 4 * S, a.y0 + 134, "4 m", ext=a.y0 + 120); f.t(a.x0 + 62 + 4 * S + dx / 2 + 12, a.y0 + 116 - dy / 2 + 12, "3 m", 16, "slate", a="l"); f.t(a.x0 + 54, a.y0 + 111, "0.2 m", 16, "slate", a="r")
    f.t(a.cx, a.y1 - 62, "3 × 4 × 0.2", 20, "navy", True); f.t(a.cx, a.y1 - 24, "＝ 2.4 m^3", 23, "navy", True)
    x = b.cx - 80; box(f, x, b.y0 + 72, 4 * 32, 10, 60, CONC); fat(f, b.cx - 10, b.y0 + 82, 57.6 * 1.1); f.t(b.cx + 18, b.y0 + 112, "57.6 kN", 20, "#b24d0c", True, "l"); f.t(b.cx, b.y1 - 62, "2.4 × 24", 20, "navy", True); f.t(b.cx, b.y1 - 24, "＝ 57.6 kN", 23, "teal", True)
    pans = balance(f, c.cx, c.y0 + 62, 84, 0); (xl, yl), (xr, yr) = pans; box(f, xl - 26, yl, 40, 4, 14, CONC); weight(f, xr, yr, "", 38, 25); f.t(xl, yl + 24, "床", 16, "navy", True); f.t(xr, yr + 24, "5.9 t", 17, "#b24d0c", True); f.t(c.cx, c.y1 - 62, "57.6 ÷ 9.8", 20, "navy", True); f.t(c.cx, c.y1 - 24, "≒ 5.9 t", 23, "navy", True); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
