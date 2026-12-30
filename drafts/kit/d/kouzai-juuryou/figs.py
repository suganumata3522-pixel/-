# -*- coding: utf-8 -*-
"""鋼材の重量計算 — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *; from ks import *
F = []; RHO = 7.85                       # 鋼の密度 g/cm3
TF, RF, PF2 = "#cfeae3", "#f7d3ca", "#fde3cf"   # 緑・赤・橙の塗り


# ── 断面積 mm2 と 1 m の質量 kg/m（check.py と本文でも使う） ──
def a_flat(b, t): return b * t
def a_round(d): return math.pi / 4 * d * d
def a_pipe(D, t): return math.pi * (D - t) * t
def a_box(A, B, t): return 2 * (A + B - 2 * t) * t
def a_ang(A, t): return (2 * A - t) * t
def a_chan(H, B, t1, t2): return 2 * B * t2 + (H - 2 * t2) * t1
def kgm(a): return a / 100 * 0.785


def f01():
    f = Fig("kjk01_katachi", 588, "形ごとに決まった寸法を測れば、断面積と重さを計算できます。", "記号は、下の早見表の公式と共通です。寸法はすべて mm で測ります。")
    f.panels("重さの計算に使う寸法（実際より厚く描いています）", ["n"]); X = [118, 353, 588, 822]; n1, n2 = 86, 302; c1, c2 = 176, 400
    for x in (235, 470, 705): f.line(x, 78, x, 494, "line", 1.4)
    f.line(20, 278, 920, 278, "line", 1.4)
    for x, s in zip(X, ("鉄板", "平鋼（フラットバー）", "丸棒", "角棒")): f.t(x, n1, s, 18, "navy", True)
    for x, s in zip(X, ("丸パイプ", "角パイプ", "等辺アングル", "溝形鋼（チャンネル）")): f.t(x, n2, s, 18, "navy", True)
    x = X[0]; box(f, x - 74, 206, 100, 13, 66, STEEL); f.dim(x - 74, x + 26, 230, "横", ext=208); f.t(x + 64, 200, "縦", 16, "slate"); f.t(x - 88, 200, "t", 18, "red", True)
    x = X[1]; f.rect(x - 60, c1 - 14, 104, 26, STEEL, "navy", 2.2); f.dim(x - 60, x + 44, c1 + 34, "幅", ext=c1 + 15); f.vdim(x + 58, c1 - 14, c1 + 12, "厚さ", c="red", ext=x + 47)
    x = X[2]; f.circle(x, c1 - 12, 42, STEEL, "navy", 2.2); f.dim(x - 42, x + 42, c1 + 54, "d（直径）", c="red", ext=c1 - 12)
    x = X[3]; f.rect(x - 40, c1 - 52, 80, 80, STEEL, "navy", 2.2); f.dim(x - 40, x + 40, c1 + 50, "a", c="red", ext=c1 + 31)
    x = X[4 - 4]; pipesec(f, x, c2 - 16, 100, 11); f.dim(x - 50, x + 50, c2 + 58, "D（外径）", ext=c2 - 16); f.leader(x + 72, c2 - 66, x + 32, c2 - 47, "red"); f.t(x + 82, c2 - 68, "t", 18, "red", True)
    x = X[1] - 14; f.rect(x - 48, c2 - 62, 96, 96, STEEL, "navy", 2.2); f.rect(x - 38, c2 - 52, 76, 76, "white", "navy", 2.2); f.dim(x - 48, x + 48, c2 + 56, "A", ext=c2 + 37); f.vdim(x + 64, c2 - 62, c2 + 34, "B", ext=x + 51); f.leader(x - 74, c2 - 34, x - 43, c2 - 20, "red"); f.t(x - 82, c2 - 38, "t", 18, "red", True)
    x = X[2] - 40; angsec(f, x, c2 + 34, 96, 96, 12); f.vdim(x - 16, c2 - 62, c2 + 34, "A", side="l", ext=x - 3); f.dim(x, x + 96, c2 + 56, "A", ext=c2 + 37); f.leader(x + 38, c2 - 40, x + 6, c2 - 28, "red"); f.t(x + 47, c2 - 42, "t", 18, "red", True)
    x = X[3] - 26; chansec(f, x, c2 - 14, 100, 54, 9, 13); f.vdim(x - 16, c2 - 64, c2 + 36, "H", side="l", ext=x - 3); f.dim(x, x + 54, c2 + 58, "B", ext=c2 + 39); f.leader(x + 37, c2 - 14, x + 5, c2 - 14, "red"); f.t(x + 50, c2 - 14, "t1", 17, "red", True); f.leader(x + 70, c2 - 66, x + 46, c2 - 58, "red"); f.t(x + 83, c2 - 68, "t2", 17, "red", True); F.append(f)


def f02():
    f = Fig("kjk02_kangae", 442, "断面積さえわかれば、どんな形の鋼材でも 1 m の重さが出ます。", "断面が長さの向きに変わらない鋼材の場合です。15.7 ＝ 20 × 0.785 で求めています。")
    a, b = f.panels(["断面積 → 体積 → 重さの順に求める", "断面積が同じなら、1 m の重さも同じ"], ["n", "t"], [1.1, 1])
    x, y = a.x0 + 60, 212; w, h, d, an = 46, 46, 300, 17; box(f, x, y, w, h, d, STEEL, ang=an); f.rect(x, y - h, w, h, TF, "teal", 2.6); dx, dy = d * math.cos(math.radians(an)), d * math.sin(math.radians(an))
    f.t(x + w / 2, y + 22, "断面積", 17, "teald", True); f.arrow(x + w + 12, y + 14, x + w + dx + 12, y - dy + 14, "slate", 1.6, 8, both=True); f.t(x + w + dx / 2 + 62, y - dy / 2 + 34, "長さ 1 m（100 cm）", 16.5, "slate")
    f.t(a.cx, 284, "断面積 × 長さ ＝ 体積〔cm^3〕", 19, "navy", True); f.t(a.cx, 322, "体積 × 密度 7.85 g/cm^3 ＝ 重さ〔g〕", 19, "navy", True)
    s = 0.92; cy = 152; X = [b.x0 + 74, b.cx + 6, b.x1 - 66]
    f.rect(X[0] - 50 * s, cy - 10 * s, 100 * s, 20 * s, TF, "teal", 2.4); f.circle(X[1], cy, math.sqrt(8000 / math.pi) / 2 * s, TF, "teal", 2.4); t = 100 - math.sqrt(8000); angsec(f, X[2] - 50 * s, cy + 50 * s, 100 * s, 100 * s, t * s, TF, "teal", 2.4)
    for x, nm in zip(X, ("平鋼", "丸棒", "アングル")): f.t(x, 226, nm, 17, "navy", True); f.t(x, 252, "20 cm^2", 17, "teald")
    f.t(b.cx, 304, "どれも 1 m で 15.7 kg", 21, "teald", True); F.append(f)


def f03():
    f = Fig("kjk03_keisuu", 452, "棒の 0.785 も、鉄板の 7.85 も、鋼の密度から出てくる数字です。", "体積に鋼の密度 7.85 g/cm^3 を掛け、1,000 で割って g を kg に直しています。")
    a, b = f.panels(["棒：断面積 1 cm^2・長さ 1 m", "鉄板：厚さ 1 mm・広さ 1 m^2"], ["n", "n"])
    x, y = a.x0 + 66, 200; box(f, x, y, 22, 22, 300, STEEL, ang=14); f.rect(x, y - 22, 22, 22, TF, "teal", 2.4); f.t(x + 6, y + 22, "1 cm^2", 17, "teald", True); f.arrow(x + 34, y + 12, x + 34 + 300 * math.cos(math.radians(14)), y + 12 - 300 * math.sin(math.radians(14)), "slate", 1.6, 8, both=True); f.t(x + 226, y + 2, "100 cm", 16.5, "slate")
    x, y = b.x0 + 60, 196; box(f, x, y, 190, 5, 150, STEEL, ang=34); f.dim(x, x + 190, y + 24, "100 cm", ext=y + 3); f.t(x + 190 + 78, y - 26, "100 cm", 16.5, "slate", a="l"); f.t(x - 10, y - 2, "0.1 cm", 16.5, "teald", True, "r")
    for p, l1, l2, l3 in ((a, "1 × 100 ＝ 100 cm^3", "100 × 7.85 ＝ 785 g", "＝ 0.785 kg"), (b, "100 × 100 × 0.1 ＝ 1,000 cm^3", "1,000 × 7.85 ＝ 7,850 g", "＝ 7.85 kg")):
        f.t(p.cx, 264, l1, 18.5, "navy", True); f.t(p.cx, 298, l2, 18.5, "navy", True); f.t(p.cx, 337, l3, 24, "red", True)
    F.append(f)


def f04():
    f = Fig("kjk04_teppan", 432, "鉄板は、厚さ〔mm〕× 7.85 で 1 m^2 の重さを出し、面積を掛けます。", "面積は m で計算します。600 mm ＝ 0.6 m、1,200 mm ＝ 1.2 m です。")
    a, b, c = f.panels(["重さを知りたい鉄板", "1 m^2 の板と比べる", "計算"], ["n", "n", "t"], [1.12, 0.86, 1.12])
    x, y = a.x0 + 48, 236; an = 40; d = 118; box(f, x, y, 176, 12, d, STEEL, ang=an); f.dim(x, x + 176, y + 26, "1,200 mm", ext=y + 3); dx, dy = d * math.cos(math.radians(an)), d * math.sin(math.radians(an)); f.arrow(x + 188, y + 2, x + 188 + dx, y + 2 - dy, "slate", 1.6, 8, both=True); f.t(x + 224, y + 12, "600 mm", 16, "slate"); f.leader(x - 2, y - 70, x + 4, y - 6, "red"); f.t(x - 36, y - 84, "厚さ 12 mm", 17, "red", True, "l")
    s = 146; X, Y = b.cx - s / 2 + 6, 96; f.rect(X, Y, s, s, "#f4f7fa", None); f.rect(X, Y + s - 0.6 * s, 1.2 * s, 0.6 * s, TF, "teal", 2.6); f.rect(X, Y, s, s, "none", "slate", 2, dash="6 5"); f.t(X + s / 2, Y + 30, "1 m^2 ＝ 94.2 kg", 17, "slate", True); f.t(X + 0.5 * s, Y + s - 46, "0.72 m^2", 19, "teald", True); f.dim(X, X + 1.2 * s, Y + s + 22, "1.2 m", ext=Y + s + 3); f.t(X - 8, Y + s - 45, "0.6 m", 16, "slate", a="r"); f.t(b.cx, 312, "破線が 1 m 角の板", 16, "slate")
    for i, (k, q, col) in enumerate((("① 1 m^2 の重さ", "12 × 7.85 ＝ 94.2 kg", "navy"), ("② 面積", "0.6 × 1.2 ＝ 0.72 m^2", "navy"), ("③ 板1枚の重さ", "94.2 × 0.72 ≒ 67.8 kg", "red"))): f.t(c.x0 + 16, 90 + i * 84, k, 17, "teald", True, "l"); f.t(c.cx + 6, 122 + i * 84, q, 21, col, True, maxw=c.w - 20)
    F.append(f)


def f05():
    f = Fig("kjk05_marubou", 402, "丸棒は、円の面積に 0.785 を掛けて 1 m の重さを出します。", "1 cm^2 ＝ 100 mm^2 なので、mm^2 の値を 100 で割ると cm^2 になります。")
    a, b = f.panels(["直径 16 mm・長さ 4 m の丸棒", "断面積 → 1 m の重さ → 1本の重さ"], ["n", "t"], [0.92, 1])
    f.circle(a.x0 + 84, 176, 48, TF, "teal", 2.6); f.dim(a.x0 + 36, a.x0 + 132, 246, "d ＝ 16 mm", ext=176); f.t(a.x0 + 84, 108, "断面（拡大）", 16, "slate")
    x, y = a.x0 + 176, 184; L = 214; f.rect(x, y - 8, L, 16, STEEL, "navy", 2, rx=0); f.ellipse(x, y, 4.5, 8, TF, "teal", 2); f.leader(a.x0 + 138, 179, x, y, "teal"); f.dim(x, x + L, y + 34, "4 m", ext=y + 11)
    for i, (k, q, col) in enumerate((("① 断面積", None, "navy"), ("② 1 m の重さ", "2.011 × 0.785 ＝ 1.5786 → 約1.58 kg/m", "navy"), ("③ 4 m の重さ", "1.5786 × 4 ≒ 6.31 kg", "red"))):
        y = 90 + i * 78; f.t(b.x0 + 14, y, k, 17, "teald", True, "l")
        if q: f.t(b.cx + 8, y + 31, q, 19.5, col, True, maxw=b.w - 24)
        else: f.eq(b.cx + 40, y + 24, "\\frac{π}{4}×\\,16^2\\,=\\,201.1\\,mm^2\\,=\\,2.011\\,cm^2", 19.5, "navy")
    F.append(f)


def f06():
    f = Fig("kjk06_nijou", 448, "丸棒の重さは、直径の2乗に比例して増えます。", "直径が2倍になると、断面積も 1 m の重さも4倍です。グラフの丸は、下の早見表の値です。")
    a, b = f.panels(["直径と 1 m の重さ", "直径 16 mm と 32 mm を比べる"], ["n", "t"], [1.12, 1])
    P = axes(f, a.x0 + 66, 314, 366, 200, "", "重さ〔kg/m〕", (0, 36), (0, 7), xt=[(0, "0"), (9, "9"), (16, "16"), (32, "32")], yt=[(1.58, "1.58"), (6.31, "6.31")])
    for d in (16, 32): q = P(d, kgm(a_round(d))); f.line(q[0], q[1], q[0], 314, "slate", 1.4, "5 4"); f.line(a.x0 + 66, q[1], q[0], q[1], "slate", 1.4, "5 4")
    f.t(P(24, 0)[0], 332, "直径〔mm〕", 16, "slate", True)
    f.curve([P(i * 0.5, kgm(a_round(i * 0.5))) for i in range(68)], "red", 3.6)
    for d in (9, 13, 16, 19, 22, 25, 32): q = P(d, kgm(a_round(d))); f.circle(*q, 5.5, "red", "white", 1.8)
    s = 4.0; x1, x2 = b.x0 + 96, b.x0 + 288; cy = 168; f.circle(x1, cy, 8 * s, TF, "teal", 2.6); f.circle(x2, cy, 16 * s, TF, "teal", 2.6); f.t(x1, cy, "16", 18, "teald", True); f.t(x2, cy, "32", 18, "teald", True)
    f.t(x1, 262, "1.58 kg/m", 19, "navy", True); f.t(x2, 262, "6.31 kg/m", 19, "navy", True); f.arrow(x1 + 44, cy, x2 - 72, cy, "orange", 4); f.t((x1 + x2) / 2 - 14, cy - 24, "直径 2倍", 17, "#b24d0c", True); f.t(b.cx, 314, "2 × 2 ＝ 4 倍の重さ", 21, "red", True); F.append(f)


def f07():
    f = Fig("kjk07_marupaipu", 470, "丸パイプの断面積は、厚さの真ん中を通る円の長さ × 厚さで求まります。", "その円の直径は、外径 D から厚さ t を1つ引いた D − t です。図は厚めに描いています。")
    a, b = f.panels(["外径 114.3・厚さ 4.5 の丸パイプ", "切り開いて、まっすぐ伸ばすと"], ["n", "t"], [1, 1.12])
    cx, cy, R, t = a.cx, 200, 88, 20; pipesec(f, cx, cy, 2 * R, t, TF, "teal", 2.4); f.circle(cx, cy, R - t / 2, "none", "red", 2.2, dash="7 5"); f.arrow(cx - R + t / 2, cy, cx + R - t / 2, cy, "red", 1.8, 9, both=True); f.t(cx, cy - 18, "D − t", 19, "red", True); f.t(cx, cy + 20, "109.8", 17, "red"); f.dim(cx - R, cx + R, cy + R + 28, "D ＝ 114.3", ext=cy); f.leader(cx + R + 40, cy - 70, cx + R * math.cos(0.72) - 7, cy - R * math.sin(0.72) + 6, "slate"); f.t(cx + R + 46, cy - 84, "t ＝ 4.5", 17, "slate")
    x, y, L = b.x0 + 34, 104, b.w - 96; f.rect(x, y, L, 18, TF, "teal", 2.4); f.line(x, y + 9, x + L, y + 9, "red", 2, "7 5"); f.dim(x, x + L, y + 42, "長さ π ×（D − t）", ext=y + 21, c="red"); f.vdim(x + L + 12, y, y + 18, "t", ext=x + L + 3)
    f.t(b.x0 + 16, 186, "断面積", 17, "teald", True, "l"); f.t(b.cx + 10, 214, "π × 109.8 × 4.5 ≒ 1,552 mm^2", 20, "navy", True); f.t(b.x0 + 16, 254, "1 m の重さ", 17, "teald", True, "l"); f.t(b.cx + 10, 282, "109.8 × 4.5 × 0.02466 ≒ 12.2 kg/m", 20, "red", True)
    f.t(b.cx, 328, "0.02466 ＝ π × 0.00785", 16, "slate"); F.append(f)


def f08():
    f = Fig("kjk08_kakupaipu", 458, "角パイプは、4枚の板に分けて足します。", "角の丸みを省くので、この寸法では、規格表の値より2 % ほど大きめに出ます。")
    a, b, c = f.panels(["4枚の板に分ける", "計算（100×100×3.2）", "実物の角（拡大）"], ["n", "t", "n"], [1, 1.16, 0.84])
    s, t, g = 150, 16, 7; x, y = a.cx - s / 2 - 8, 106
    for yy in (y, y + s - t): f.rect(x, yy, s, t, TF, "teal", 2.2)
    for xx in (x, x + s - t): f.rect(xx, y + t + g, t, s - 2 * t - 2 * g, PF2, "orange", 2.2)
    f.t(x + s / 2, y + 32, "A × t", 18, "teald", True); f.t(x + s / 2, y + s / 2 + 8, "(B − 2t) × t", 18, "#b24d0c", True, maxw=s - 2 * t - 6); f.dim(x, x + s, y - 18, "A ＝ 100", ext=y - 3); f.vdim(x + s + 14, y, y + s, "B", ext=x + s + 3); f.t(a.cx, 292, "同じ板が2枚ずつ", 17, "navy", True); f.t(a.cx, 322, "2 ×（A ＋ B − 2t）× t", 18, "navy", True, maxw=a.w - 10)
    for i, (k, q, col) in enumerate((("① A ＋ B − 2t", "200 − 6.4 ＝ 193.6 mm", "navy"), ("② 断面積", "2 × 193.6 × 3.2 ≒ 1,239 mm^2", "navy"), ("③ 1 m の重さ", "1,239 × 0.00785 ≒ 9.73 kg/m", "red"))): f.t(b.x0 + 12, 90 + i * 88, k, 17, "teald", True, "l"); f.t(b.cx + 4, 122 + i * 88, q, 20, col, True, maxw=b.w - 16)
    X, Y, Q, T = c.cx - 72, 112, 210, 42; r = 84
    f.path(f"M {X} {Y} H {X + 150} V {Y + T} H {X + T} V {Y + 150} H {X} Z", None, 0, RF); f.path(f"M {X + 150} {Y} H {X + r} A {r} {r} 0 0 0 {X} {Y + r} V {Y + 150} H {X + T} V {Y + r} A {r - T} {r - T} 0 0 1 {X + r} {Y + T} H {X + 150} Z", None, 0, STEEL)
    f.path(f"M {X + T} {Y + r} A {r - T} {r - T} 0 0 1 {X + r} {Y + T} H {X + T} Z", None, 0, STEEL)
    f.path(f"M {X + 150} {Y} H {X + r} A {r} {r} 0 0 0 {X} {Y + r} V {Y + 150}", "navy", 2.4); f.path(f"M {X + 150} {Y + T} H {X + r} A {r - T} {r - T} 0 0 0 {X + T} {Y + r} V {Y + 150}", "navy", 2.4); f.path(f"M {X + r} {Y} H {X} V {Y + r}", "red", 1.8, dash="6 5"); f.path(f"M {X + r} {Y + T} H {X + T} V {Y + r}", "slate", 1.6, dash="6 5")
    f.t(c.cx, 292, "赤い所は実物にない", 16.5, "red", True, maxw=c.w - 6); F.append(f)


def f09():
    f = Fig("kjk09_angle", 478, "アングルは2枚、溝形鋼は3枚の板に分けて足します。", "丸みは省いています。mm^2 は 100 で割って cm^2 に直します。")
    a, b = f.panels(["アングル 50×50×6", "溝形鋼 100×50×5×7.5"], ["n", "n"])
    s = 2.7; x, y = a.x0 + 74, 238; A, t = 50 * s, 6 * s; f.rect(x, y - A, t, A, TF, "teal", 2.4); f.rect(x + t, y - t, A - t, t, PF2, "orange", 2.4); f.vdim(x - 14, y - A, y, "50", side="l", ext=x - 3); f.dim(x + t, x + A, y + 24, "44", ext=y + 3); f.t(x + t + 12, y - A + 34, "50 × 6 ＝ 300 mm^2", 18, "teald", True, "l"); f.t(x + A + 14, y - 8, "44 × 6 ＝ 264 mm^2", 18, "#b24d0c", True, "l")
    s = 1.52; x, cy = b.x0 + 78, 170; H, B, t1, t2 = 100 * s, 50 * s, 5 * s * 1.25, 7.5 * s * 1.25; y0 = cy - H / 2; f.rect(x, y0, B, t2, TF, "teal", 2.4); f.rect(x, y0 + H - t2, B, t2, TF, "teal", 2.4); f.rect(x, y0 + t2, t1, H - 2 * t2, PF2, "orange", 2.4); f.vdim(x - 14, y0, y0 + H, "100", side="l", ext=x - 3); f.dim(x, x + B, y0 + H + 22, "50", ext=y0 + H + 3)
    f.t(x + B + 14, y0 + 8, "50 × 7.5 × 2 ＝ 750 mm^2", 18, "teald", True, "l", maxw=b.x1 - x - B - 18); f.t(x + t1 + 14, cy + 2, "85 × 5 ＝ 425 mm^2", 18, "#b24d0c", True, "l", maxw=b.x1 - x - t1 - 18)
    for p, q1, q2 in ((a, "300 ＋ 264 ＝ 564 mm^2", "5.64 × 0.785 ≒ 4.43 kg/m"), (b, "750 ＋ 425 ＝ 1,175 mm^2", "11.75 × 0.785 ≒ 9.22 kg/m")): f.t(p.cx, 320, q1, 18.5, "navy", True, maxw=p.w - 8); f.t(p.cx, 358, q2, 21, "red", True)
    F.append(f)


HK = [("角棒", "100×100", a_flat(100, 100)), ("丸棒", "直径 100", a_round(100)), ("角パイプ", "100×100×3.2", a_box(100, 100, 3.2)), ("溝形鋼", "100×50×5×7.5", a_chan(100, 50, 5, 7.5)), ("丸パイプ", "外径 100・厚さ 3.2", a_pipe(100, 3.2))]


def f10():
    f = Fig("kjk10_hikaku", 500, "同じ高さ 100 mm でも、薄い板でできた形はずっと軽くなります。", "角棒と角パイプでは約8倍の差です。丸パイプの寸法は、比べるための仮の値です。")
    f.panels("高さ 100 mm の鋼材、長さ 1 m の重さ", ["n"]); x0, k = 338, 6.35; s = 0.52
    for i, (n, d, A) in enumerate(HK):
        y = 104 + i * 69; w = kgm(A); cx = 58; h = 100 * s
        if i == 0: f.rect(cx - h / 2, y - h / 2, h, h, STEEL, "navy", 2)
        elif i == 1: f.circle(cx, y, h / 2, STEEL, "navy", 2)
        elif i == 2: f.rect(cx - h / 2, y - h / 2, h, h, "none", "navy", 3.4)
        elif i == 3: chansec(f, cx - h / 4, y, h, h / 2, 3.2, 4.6, sw=1.4)
        else: f.circle(cx, y, h / 2 - 1, "none", "navy", 3.4)
        f.t(112, y - 11, n, 18, "navy", True, "l"); f.t(112, y + 13, d, 15.5, "slate", a="l"); full = i < 2; f.rect(x0, y - 17, w * k, 34, STEEL if full else TF, "navy" if full else "teal", 2.2); f.t(x0 + w * k + 10 if not full else x0 + w * k - 12, y, f"{w:.3g} kg/m", 19, "navy" if full else "teald", True, "l" if not full else "r")
    f.line(x0, 76, x0, 408, "navy", 2.2); F.append(f)


def f11():
    f = Fig("kjk11_kadai", 492, "部材ごとに「1 m の重さ × 長さ」を求めて、全部足します。", "孔・ボルト・溶接の重さを省いた概算です。")
    a, b = f.panels(["機械を載せる架台（かだい）", "重さを積み上げる"], ["n", "t"], [1, 1.12]); s = 128
    ox, oy = a.x0 + 66, 316; ax, ay = s * 0.62 * math.cos(math.radians(36)), s * 0.62 * math.sin(math.radians(36)); P = lambda x, d, z: (ox + s * x + ax * d, oy - s * z - ay * d); W0 = 8.5
    def m(p, q, c="#9fb3c6"): f.line(*p, *q, "navy", W0 + 3.4, cap="square"); f.line(*p, *q, c, W0, cap="square")
    def bp(x, d): u, v = P(x, d, 0); f.poly([(u - 20, v + 7), (u - 8, v - 4), (u + 20, v - 4), (u + 8, v + 7)], PF2, "orange", 2)
    for x in (0, 1.5): bp(x, 1); m(P(x, 1, 0.03), P(x, 1, 1))
    m(P(0, 1, 0.2), P(1.5, 1, 0.2))
    for x in (0, 1.5): m(P(x, 0.07, 1), P(x, 0.93, 1))
    m(P(0, 1, 1), P(1.5, 1, 1))
    for x in (0, 1.5): bp(x, 0); m(P(x, 0, 0.03), P(x, 0, 1))
    m(P(0, 0, 0.2), P(1.5, 0, 0.2)); m(P(0, 0, 1), P(1.5, 0, 1))
    f.vdim(ox - 20, oy - s, oy, "1 m", side="l", ext=ox - 9); f.dim(ox, ox + 1.5 * s, 350, "1.5 m", ext=oy + 12); f.arrow(P(0, 0, 1)[0] - 6, P(0, 0, 1)[1] - 16, P(0, 1, 1)[0] - 6, P(0, 1, 1)[1] - 16, "slate", 1.6, 8, both=True); f.t(P(0, 0.5, 1)[0] - 24, P(0, 0.5, 1)[1] - 32, "1 m", 16, "slate")
    f.leader(ox + 1.5 * s + 66, 340, ox + 1.5 * s + 14, oy + 3, "orange"); f.t(ox + 1.5 * s + 84, 354, "ベースプレート", 16, "#b24d0c", True)
    y = 88; f.t(b.x0 + 12, y, "角パイプ 100×100×3.2（合計 12 m）", 17, "navy", True, "l", maxw=b.w - 16); f.t(b.cx, y + 32, "9.73 × 12 ≒ 116.8 kg", 20, "navy", True); y = 164; f.t(b.x0 + 12, y, "ベースプレート 200×200×12（4枚）", 17, "#b24d0c", True, "l", maxw=b.w - 16); f.t(b.cx, y + 32, "0.2 × 0.2 × 94.2 × 4 ≒ 15.1 kg", 20, "navy", True)
    f.line(b.x0 + 14, 222, b.x1 - 14, 222, "line", 1.6); f.t(b.x0 + 12, 246, "合計", 17, "teald", True, "l"); f.t(b.cx, 278, "116.8 ＋ 15.1 ≒ 132 kg", 23, "red", True); f.t(b.x0 + 12, 322, "力に直すと", 17, "teald", True, "l"); f.t(b.cx, 354, "132 × 9.8 ÷ 1,000 ≒ 1.29 kN", 20, "navy", True); F.append(f)


def f12():
    f = Fig("kjk12_machigai", 442, "単位・外径・角の数え方の3つを確かめると、計算の間違いに気づけます。", "左は100倍、中央は軽め、右は重めに出ます。")
    a, b, c = f.panels(["mm^2 に 0.785 を掛ける", "D に内径を入れる", "角を2回数える"], ["r", "r", "r"], size=19)
    s = 1.75
    for p, two in ((a, False), (c, True)):
        x, y = p.cx - 50 * s / 2, 172; A, t = 50 * s, 6 * s * 1.35; angsec(f, x, y, A, A, t, STEEL)
        if two: f.rect(x - 3, y - t - 3, t + 6, t + 6, RF, "red", 2.4)
        else: f.t(x + 60, y - 50, "564 mm^2", 17, "navy", True)
    f.leader(c.cx + 22, 122, c.cx - 50 * s / 2 + 8, 166, "red"); f.t(c.cx + 46, 110, "角", 18, "red", True)
    x, y = b.cx - 40, 128; pipesec(f, x, y, 104, 9); f.arrow(x - 43, y, x + 43, y, "red", 1.8, 8, both=True); f.t(x, y - 16, "105.3", 16.5, "red", True); f.vdim(x + 72, y - 52, y + 52, "外径 114.3", ext=x)
    for p, n1, n2, o1, o2 in ((a, "564 × 0.785", "≒ 443 kg/m", "5.64 × 0.785", "≒ 4.43 kg/m"), (b, "D に 105.3 を使う", "≒ 11.2 kg/m", "D に 114.3 を使う", "≒ 12.2 kg/m"), (c, "50 × 6 × 2 ＝ 600", "≒ 4.71 kg/m", "（50 ＋ 44）× 6 ＝ 564", "≒ 4.43 kg/m")):
        f.rect(p.x0 + 4, 210, p.w - 8, 64, "#fdf1ee", None); f.rect(p.x0 + 4, 284, p.w - 8, 64, "#e9f6f2", None); f.cross(p.x0 + 25, 242, 8); f.check(p.x0 + 25, 316, 9.5)
        for y0, q1, q2, col in ((242, n1, n2, "red"), (316, o1, o2, "teald")): f.t(p.x0 + 45, y0 - 14, q1, 17, col, True, "l", maxw=p.w - 54, minsize=14); f.t(p.x0 + 45, y0 + 14, q2, 18, col, True, "l")
    F.append(f)


def f13():
    f = Fig("kjk13_mondai", 292); a, b = f.panels(["（1）鉄板は何 kg？", "（2）丸棒は何 kg？"], ["o", "o"], bottom=292)
    x, y = a.x0 + 66, 212; d, an = 128, 38; box(f, x, y, 220, 10, d, STEEL, ang=an); f.dim(x, x + 220, y + 26, "2,000 mm", ext=y + 3); dx, dy = d * math.cos(math.radians(an)), d * math.sin(math.radians(an)); f.arrow(x + 232, y + 2, x + 232 + dx, y + 2 - dy, "slate", 1.6, 8, both=True); f.t(x + 290, y - 4, "1,000 mm", 16, "slate", a="l"); f.leader(x - 4, y - 72, x + 4, y - 5, "red"); f.t(x - 46, y - 86, "厚さ 9 mm", 17, "red", True, "l")
    f.circle(b.x0 + 84, 146, 42, STEEL, "navy", 2.4); f.dim(b.x0 + 42, b.x0 + 126, 212, "直径 20 mm", ext=146); x, y = b.x0 + 184, 146; f.rect(x, y - 9, 220, 18, STEEL, "navy", 2); f.dim(x, x + 220, y + 36, "長さ 3 m", ext=y + 12); f.t(b.x0 + 84, 88, "断面", 16, "slate"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
