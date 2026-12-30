# -*- coding: utf-8 -*-
"""鋼材の許容応力度 — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *; from ks import *
from mech import Frame
F = []; R3 = math.sqrt(3)
TF, PF, QF, OFL, GF = "#cfeae3", "#ded3ee", "#d9e8f5", "#fbe3d2", "#e9eef3"      # 引張（緑）・圧縮（紫）・せん断（青）・橙・灰


class Fig(Fig):
    """数式の = と × の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("×", "\\,×\\,").replace("=", "\\,=\\,").replace("≒", "\\,≒\\,"), *a, **k)


def bar(f, x, y0, v, k, w, fill, c, sw=2.4):
    """下の線 y0 から上へ、値 v の棒。戻り値=上端の y"""
    f.rect(x - w / 2, y0 - v * k, w, v * k, fill, c, sw); return y0 - v * k


def f01():
    f = Fig("kkz01_toha", 440, "鋼材の許容応力度は、基準強度 F から計算で決まります。", "圧縮と曲げは、座屈（横へ曲がって逃げること）が起きない場合の上限です。")
    a, b = f.panels(["長期：いつもかかる力", "短期：地震や風が加わるとき"], ["n", "t"]); y0, k, F0 = 300, 0.82, 235
    f.line(a.x0 + 4, y0 - F0 * k, b.x1 - 4, y0 - F0 * k, "red", 1.8, "7 5"); f.t(a.x0 + 8, y0 - F0 * k - 14, "基準強度 F ＝ 235", 17, "red", True, "l")
    for p, s in ((a, 1.5), (b, 1.0)):
        x1, x2 = p.cx - 86, p.cx + 86; q = "\\frac{F}{1.5}" if s > 1 else "F"; r = "\\frac{F}{1.5\\sqrt{3}}" if s > 1 else "\\frac{F}{\\sqrt{3}}"
        t = bar(f, x1, y0, F0 / s, k, 128, TF, "teal"); m = (t + y0) / 2; f.eq(x1, m - 24, q, 22, "teald"); f.t(x1, m + 30, f"{int(F0 / s + 1e-9)}", 25, "teald", True)
        t = bar(f, x2, y0, F0 / s / R3, k, 128, QF, "blue"); m = (t + y0) / 2
        if s > 1: f.eq(x2 - 26, m, r, 17, "blue"); f.t(x2 + 32, m, f"{int(F0 / s / R3)}", 25, "blue", True)
        else: f.eq(x2, m - 20, r, 20, "blue"); f.t(x2, m + 30, f"{int(F0 / s / R3)}", 25, "blue", True)
        f.line(p.x0 + 24, y0, p.x1 - 24, y0, "navy", 2.6); f.t(x1, y0 + 20, "引張・圧縮・曲げ", 17, "teald", True); f.t(x2, y0 + 20, "せん断", 17, "blue", True)
    f.t(b.x1 - 6, y0 + 43, "単位：N/mm^2", 15, "slate", a="r"); F.append(f)


def sscurve(x):
    """応力ひずみ曲線の模式図（x=0〜1、降伏点235・引張強さ400）"""
    if x < 0.09: return 235 * x / 0.09
    if x < 0.24: return 235
    if x < 0.76: return 400 - 165 * ((0.76 - x) / 0.52) ** 2.3
    return 400 - 62 * ((x - 0.76) / 0.24) ** 2


def f02():
    f = Fig("kkz02_kyokusen", 452, "基準強度 F は、おおむね降伏点の下限にあたる値です。", "SS400 や SN490B の数字は、引張強さを表します。左は形を簡単にした模式図で、厚さ40mm以下の場合です。")
    a, b = f.panels(["400級の鋼を引っ張ったとき（模式図）", "記号の数字と F の違い"], ["n", "t"], [1.45, 1])
    P = axes(f, a.x0 + 74, 318, 400, 206, "ひずみ（伸びの割合）", "応力度〔N/mm^2〕", (0, 1), (0, 430), yt=[(156, "156"), (235, "235"), (400, "400")])
    f.line(*P(0, 400), *P(0.76, 400), "slate", 1.4, "5 4"); f.line(*P(0, 156), *P(0.42, 156), "teal", 1.8, "5 4"); f.line(*P(0, 235), *P(0.09, 235), "slate", 1.4, "5 4")
    f.curve([P(i / 200, sscurve(i / 200)) for i in range(201)], "red", 3.6); f.cross(*P(1, 338), 7, "red", 3.6)
    f.circle(*P(0.09, 235), 6, "red", "white", 2); f.circle(*P(0.76, 400), 6, "navy", "white", 2); f.circle(*P(156 / 235 * 0.09, 156), 6, "teal", "white", 2)
    f.t(P(0.5, 0)[0], P(0, 218)[1], "降伏点 ≒ 基準強度 F", 17.5, "red", True); f.leader(P(0.26, 0)[0], P(0, 218)[1], P(0.17, 0)[0], P(0, 233)[1], "red")
    f.t(P(0.76, 0)[0], P(0, 400)[1] - 17, "引張強さ", 17.5, "navy", True); f.t(P(0.44, 0)[0], P(0, 156)[1], "長期の許容応力度 F/1.5", 17.5, "teald", True, "l")
    y0, k = 304, 0.42
    for i, (nm, u, fv) in enumerate((("SS400", 400, 235), ("SN490B", 490, 325))):
        x = b.cx + (-88, 88)[i]; t = bar(f, x - 34, y0, u, k, 60, GF, "slate"); f.t(x - 34, t + 20, u, 19, "slate", True); t = bar(f, x + 34, y0, fv, k, 60, OFL, "red"); f.t(x + 34, t + 20, fv, 19, "red", True)
        f.t(x - 34, y0 - 16, "引張強さ", 14, "slate", maxw=56); f.t(x + 34, y0 - 16, "F", 17, "red", True); f.t(x, y0 + 22, nm, 18.5, "navy", True)
    f.line(b.x0 + 16, y0, b.x1 - 16, y0, "navy", 2.6); f.t(b.x1 - 6, y0 + 48, "単位：N/mm^2", 14.5, "slate", a="r"); F.append(f)


def smallframe(f, cx, yb, w=112, h=62, n=2):
    """2階建ての骨組（紺の線）。戻り値=各階の梁の y"""
    ys = [yb - h * (i + 1) for i in range(n)]
    for x in (cx - w / 2, cx + w / 2): f.line(x, yb, x, ys[-1], "navy", 7)
    for y in ys: f.line(cx - w / 2 - 3.5, y, cx + w / 2 + 3.5, y, "navy", 7)
    f.hatch(cx, yb + 1, w + 50); return ys


def f03():
    f = Fig("kkz03_chouki", 446, "いつもの力は長期、地震や風が加わったときの力は短期の値と比べます。", "右は F ＝ 235 N/mm^2 の鋼材の例です。応力度の動き方は、説明のために作ったものです。")
    a, b, c = f.panels(["いつもかかる力", "地震や風が加わる", "応力度と、許される上限"], ["n", "o", "t"], [1, 1, 1.75])
    for p, s in ((a, 0), (b, 1)):
        cx = p.cx + (22 if s else 0); ys = smallframe(f, cx, 292)
        for y in ys: f.udl(cx - 50, cx + 50, y - 3, 20, w=2.0)
        if s: [f.arrow(cx - 118, y, cx - 64, y, "red", 4.6) for y in ys]; f.t(p.x0 + 6, 132, "地震・風", 17, "red", True, "l")
        f.t(p.cx, 328, "建物・家具・人の重さ" if not s else "いつもの力 ＋ 地震や風", 16, "#b24d0c" if not s else "red", True, maxw=p.w - 6)
    P = axes(f, c.x0 + 52, 306, 316, 198, "時間", "応力度", (0, 1), (0, 262), yt=[(156, "156"), (235, "235")])
    f.line(*P(0, 156), *P(1, 156), "teal", 2.4, "8 5"); f.line(*P(0, 235), *P(1, 235), "red", 2.4, "8 5")
    f.t(P(0.03, 0)[0], P(0, 156)[1] - 14, "長期の上限 F/1.5", 16.5, "teald", True, "l"); f.t(P(0.03, 0)[0], P(0, 235)[1] - 14, "短期の上限 F", 16.5, "red", True, "l")
    g = lambda t: 105 + (0 if not 0.52 < t < 0.9 else 100 * math.sin((t - 0.52) / 0.38 * math.pi) * math.sin((t - 0.52) / 0.38 * 9 * math.pi))
    f.curve([P(i / 400, g(i / 400)) for i in range(401)], "navy", 2.8); f.t(P(0.25, 0)[0], P(0, 105)[1] + 17, "いつもの力", 16, "navy", True); f.t(P(0.7, 0)[0], P(0, 0)[1] + 18, "地震のとき", 16, "red", True); F.append(f)


def f04():
    f = Fig("kkz04_root3", 408, "鋼は、せん断では引張の約0.58倍の応力度で降伏し始めます。", "そのため、許容せん断応力度は、許容引張応力度を √3（約1.73）で割った値になります。")
    a, b, c = f.panels(["引っ張る力", "ずらす力（せん断）", "降伏し始める応力度の比"], ["n", "n", "t"], [1, 1, 1.15])
    w, h = 150, 66; y = 176; f.rect(a.cx - w / 2 - 14, y - h / 2 + 4, w + 28, h - 8, TF, "teal", 2.4); f.rect(a.cx - w / 2, y - h / 2, w, h, "none", "slate", 1.6, dash="6 5")
    [f.arrow(a.cx + s * (w / 2 + 18), y, a.cx + s * (w / 2 + 58), y, "orange", 5) for s in (-1, 1)]; f.t(a.cx, 262, "長さが伸びる", 17.5, "teald", True); f.t(a.cx, 288, "破線：力をかける前", 15, "slate")
    s, d = 108, 26; x, yb = b.cx - s / 2 - d / 2, 228; f.poly([(x, yb), (x + d, yb - s), (x + d + s, yb - s), (x + s, yb)], QF, "blue", 2.4); f.rect(x, yb - s, s, s, "none", "slate", 1.6, dash="6 5")
    f.arrow(x + d + 6, yb - s - 14, x + d + s, yb - s - 14, "orange", 5); f.arrow(x + s - 6, yb + 14, x, yb + 14, "orange", 5); u = math.atan2(s, d); cu, su = math.cos(u), math.sin(u); L = math.hypot(s, d)
    f.arrow(x + s + 15 + 8 * cu, yb - 8 * su, x + s + 15 + (L - 4) * cu, yb - (L - 4) * su, "orange", 5); f.arrow(x - 15 + (L - 8) * cu, yb - (L - 8) * su, x - 15 + 4 * cu, yb - 4 * su, "orange", 5)
    f.t(b.cx, 272, "四角がひし形にずれる", 17.5, "blue", True)
    y0, k = 268, 176; t1 = bar(f, c.cx - 66, y0, 1, k, 92, TF, "teal"); t2 = bar(f, c.cx + 66, y0, 1 / R3, k, 92, QF, "blue"); f.t(c.cx - 66, (t1 + y0) / 2, "1", 26, "teald", True); f.t(c.cx + 66, (t2 + y0) / 2 - 18, "約 0.58", 20, "blue", True); f.eq(c.cx + 66, (t2 + y0) / 2 + 18, "\\frac{1}{\\sqrt{3}}", 17, "blue")
    f.line(c.x0 + 20, y0, c.x1 - 20, y0, "navy", 2.6); f.t(c.cx - 66, y0 + 20, "引張", 17.5, "teald", True); f.t(c.cx + 66, y0 + 20, "せん断", 17.5, "blue", True); F.append(f)


def f05():
    f = Fig("kkz05_reidai", 436, "孔の分を引いた断面積で、応力度を計算します。", "ボルトは力の向きに1列なので、どこで切っても孔は最大で1つです。ボルトの長さなどは省いています。")
    a, b = f.panels(["平鋼のブレースの端（正面から見た図）", "孔の位置で切った断面"], ["n", "t"], [1.6, 1])
    y, s = 178, 1.05; h = 90 * s; x0 = a.x0 + 84; pl = [(a.x0 + 16, y - 82), (a.x0 + 16, y + 82), (a.x0 + 262, y + 66), (a.x0 + 336, y + 30), (a.x0 + 336, y - 30), (a.x0 + 262, y - 66)]; f.poly(pl, PL, "navy", 2)
    f.rect(x0 - 40, y - h / 2, a.x1 - 78 - x0 + 40, h, STEEL, "navy", 2.4); f.rect(a.x1 - 80, y - h / 2 - 4, 6, h + 8, "white"); zig(f, a.x1 - 78, y - h / 2, y + h / 2)
    xs = [x0 + 56 * i for i in range(5)]; bolts(f, xs, [y], 12.5, "hex"); f.line(xs[4], y - h / 2 - 30, xs[4], y - 24, "red", 2, "6 4"); f.line(xs[4], y + 24, xs[4], y + h / 2 + 22, "red", 2, "6 4"); f.t(xs[4] + 10, y - h / 2 - 22, "ここで切る", 17, "red", True, "l")
    f.arrow(a.x1 - 66, y, a.x1 - 8, y, "orange", 5.5); f.t(a.x1 - 6, y + 28, "140 kN", 18.5, "#b24d0c", True, "r"); f.t(xs[4] + 66, y, "平鋼", 17, "navy", True); f.t(a.x0 + 66, y - 104, "骨組側の板", 16, "slate", a="m")
    f.leader(xs[0] + 20, y + 98, xs[0] + 4, y + 16); f.t(xs[0] + 24, y + 108, "M16 の高力ボルト5本（孔の径 18mm）", 16.5, "navy", True, "l")
    k = 1.9; cx, yt = b.cx - 22, 96; w = 9 * k * 1.5; H = 90 * k; hh = 18 * k; m = yt + H / 2
    for q0, q1 in ((yt, m - hh / 2), (m + hh / 2, yt + H)): f.rect(cx - w / 2, q0, w, q1 - q0, TF, "teal", 2.4)
    f.rect(cx - w / 2, m - hh / 2, w, hh, "none", "slate", 1.6, dash="5 4"); f.vdim(cx - w / 2 - 34, yt, yt + H, "90", side="l", ext=cx - w / 2 - 4); f.vdim(cx + w / 2 + 22, m - hh / 2, m + hh / 2, "18（孔）", ext=cx + w / 2 + 3)
    f.line(cx - w / 2, yt - 4, cx - w / 2, yt - 16, "slate", 1.2); f.line(cx + w / 2, yt - 4, cx + w / 2, yt - 16, "slate", 1.2); f.t(cx + w / 2 + 12, yt - 12, "厚さ 9", 16, "slate", a="l")
    f.eq(b.cx, 304, "(90−18)×9=648\\,mm^2", 20, "teal"); f.t(b.cx, 334, "緑の部分の面積（図は厚さだけ大きく描いた）", 14.5, "slate", maxw=b.w - 4); F.append(f)


def f06():
    f = Fig("kkz06_hantei", 446, "同じ力でも、長期か短期か、どの鋼材かで判定が変わります。", "棒が許容引張応力度、破線が例題の平鋼に生じる応力度です。検定比は「応力度 ÷ 許容応力度」です。")
    p, = f.panels("140 kN で引っ張った平鋼（孔を引いた断面積 648 mm^2）の判定", ["n"]); y0, k = 288, 0.62; s = 140000 / 648
    for i, (nm, kd, v, lab) in enumerate((("SN400B", "長期", 235 / 1.5, "156.6"), ("SN400B", "短期", 235, "235"), ("SN490B", "長期", 325 / 1.5, "216.6"), ("SN490B", "短期", 325, "325"))):
        x = 168 + i * 178 + (26 if i > 1 else 0); good = v >= s; c = "teal" if good else "red"; t = bar(f, x, y0, v, k, 96, TF if good else "#f8dfd8", c); f.t(x, y0 - 34, lab, 20, "teald" if good else "red", True); f.t(x, y0 + 20, f"{nm}　{kd}", 17, "navy", True)
        (f.check if good else f.cross)(x - 56, y0 + 50, 9); f.t(x - 40, y0 + 50, "検定比 " + ("1.38", "0.92", "0.997", "0.66")[i], 17, "teald" if good else "red", True, "l")
    f.line(60, y0, 880, y0, "navy", 2.6); f.line(60, y0 - s * k, 880, y0 - s * k, "orange", 3, "9 6"); f.t(64, y0 - s * k - 16, "生じる応力度 約216", 17.5, "#b24d0c", True, "l"); f.t(64, 82, "単位：N/mm^2", 15, "slate", a="l"); F.append(f)


def rot(pts, cx, cy, a): c, s = math.cos(a), math.sin(a); return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


def f07():
    f = Fig("kkz07_zakutsu", 446, "細長い柱や、横の支えが少ない梁では、F/1.5 より小さい値を使います。", "破線は変形する前の形です。変形は大きく描いています。")
    a, b, c = f.panels(["短い柱", "細長い柱", "横の支えが少ない梁（断面）"], ["t", "r", "r"], [0.9, 0.9, 1.2])
    x, yb = a.cx, 286; f.rect(x - 28, yb - 74, 56, 74, PF, "purple", 2.4); f.hatch(x, yb + 1, 120); f.load(x, yb - 74, 54); f.t(x, 330, "ほぼ F/1.5", 17.5, "teald", True)
    x = b.cx; yt = 134; L = yb - 30 - yt; f.line(x, yt, x, yt + L, "slate", 1.8, "6 5"); f.curve([(x + 34 * math.sin(math.pi * i / 40), yt + L * i / 40) for i in range(41)], "purple", 7); f.support("pin", x, yt + L); [(f.line(x + q * 11, yt - 13, x + q * 11, yt + 13, "navy", 2.4), [f.line(x + q * 12, yt - 11 + 8 * j, x + q * 19, yt - 6 + 8 * j, "navy", 1.4) for j in range(3)]) for q in (-1, 1)]; f.circle(x, yt, 6.5, "white", "navy", 3); f.load(x, yt - 5, 46)
    f.arrow(x + 46, yt + L / 2, x + 84, yt + L / 2, "red", 3.6, 11); f.t(x + 60, yt + L / 2 - 20, "曲がる", 16.5, "red", True); f.t(x, 330, "F/1.5 より小さい", 17.5, "red", True)
    H, B, tw_, tf = 136, 68, 7, 11; cx, cy = c.cx - 40, 208; x0, x1, y0, y1, p, q = cx - B / 2, cx + B / 2, cy - H / 2, cy + H / 2, cx - tw_ / 2, cx + tw_ / 2
    P = [(x0, y0), (x1, y0), (x1, y0 + tf), (q, y0 + tf), (q, y1 - tf), (x1, y1 - tf), (x1, y1), (x0, y1), (x0, y1 - tf), (p, y1 - tf), (p, y0 + tf), (x0, y0 + tf)]
    f.poly(P, "none", "slate", 1.7, dash="6 5"); Q = [(u + 26, v) for u, v in rot(P, cx, y1, math.radians(13))]; f.poly(Q, STEEL, "navy", 2.4); f.poly([Q[0], Q[1], Q[2], Q[3], Q[10], Q[11]], PF, "purple", 2.4)
    X = max(u for u, _ in Q); f.arrow(X + 8, y0 + 18, X + 52, y0 + 18, "red", 3.6, 11); f.t(X + 28, y0 - 6, "横へ倒れる", 16.5, "red", True); f.leader(c.x0 + 74, 104, Q[11][0] + 14, Q[11][1] + 1); f.t(c.x0 + 6, 92, "押される側（圧縮）", 16.5, "purple", True, "l"); f.t(c.cx, 330, "曲げでも F/1.5 より小さい", 17.5, "red", True); F.append(f)


def f08():
    f = Fig("kkz08_atsusa", 428, "告示の表の鋼材では、厚さが40mmを超えると F は小さくなります。", "図の値を使えるのは、厚さ100mm以下の鋼材です。橙の丸い部分は、冷えるのが遅い所を表します。")
    a, b = f.panels(["板の断面（熱い板が冷えるとき）", "厚さと基準強度 F〔N/mm^2〕"], ["n", "t"], [1, 1.35])
    for y, t, tag, c1 in ((104, 22, "薄い板", "全体が早く冷える"), (222, 74, "厚い板", "中の冷え方が遅い")):
        x, w = a.x0 + 88, 270; f.rect(x, y, w, t, STEEL, "navy", 2.2)
        if t > 40: f.rect(x + 22, y + 22, w - 44, t - 44, "#f6c9ae", None, rx=14); f.t(x + w / 2, y + t / 2, "熱が残りやすい", 16, "#b24d0c", True)
        for i in range(5): q = x + 30 + i * (w - 60) / 4; f.arrow(q, y - 3, q, y - 23, "orange", 2.6, 8); f.arrow(q, y + t + 3, q, y + t + 23, "orange", 2.6, 8)
        f.t(a.x0 + 12, y + t / 2, tag, 17, "navy", True, "l"); f.t(x + w / 2, y + t + 38, c1, 16.5, "slate")
    y0, k = 288, 0.6
    for i, (nm, v1, v2) in enumerate((("SS400・SN400B など", 235, 215), ("SM490A・SN490B など", 325, 295))):
        x = b.cx + (-124, 124)[i]; t1 = bar(f, x - 54, y0, v1, k, 100, TF, "teal"); t2 = bar(f, x + 54, y0, v2, k, 100, OFL, "orange"); f.t(x - 54, t1 + 22, v1, 21, "teald", True); f.t(x + 54, t2 + 22, v2, 21, "#b24d0c", True)
        f.t(x - 54, y0 - 34, "40mm", 15, "teald"); f.t(x - 54, y0 - 15, "以下", 15, "teald"); f.t(x + 54, y0 - 34, "40mm超", 15, "#b24d0c"); f.t(x + 54, y0 - 15, "100mm以下", 15, "#b24d0c"); f.t(x, y0 + 22, nm, 17.5, "navy", True)
    f.line(b.x0 + 14, y0, b.x1 - 14, y0, "navy", 2.6); F.append(f)


def f09():
    f = Fig("kkz09_yousetsu", 420, "違う鋼材を溶接する所の基準強度は、小さいほうの値にします。", "どちらも厚さ40mm以下の場合です。溶接部は、弱いほうの鋼材に合わせて考えます。")
    a, b = f.panels(["種類の違う鋼材を溶接でつなぐ", "それぞれの基準強度 F〔N/mm^2〕"], ["n", "t"], [1.15, 1])
    X, y, H = a.x0 + 150, 134, 124; f.rect(X - 26, y - 44, 26, H + 88, PL, "navy", 2.4); hside(f, X + 9, a.x1 - 40, y, H, 11, cutr=True)
    for q in (y, y + H - 11): f.poly([(X, q - 3), (X + 14, q - 3), (X + 9, q + 14), (X, q + 14)], WELD, "#b24d0c", 1.6)
    f.t(a.x0 + 8, y + H / 2 - 12, "板 SN400B", 17.5, "red", True, "l"); f.t(a.x0 + 8, y + H / 2 + 14, "F ＝ 235", 17.5, "red", True, "l"); f.t((X + a.x1) / 2, y + H / 2 - 12, "梁 SN490B", 17.5, "teald", True); f.t((X + a.x1) / 2, y + H / 2 + 14, "F ＝ 325", 17.5, "teald", True)
    f.leader(X + 78, y - 34, X + 9, y - 2, "#b24d0c"); f.t(X + 84, y - 38, "溶接した所", 17, "#b24d0c", True, "l")
    y0, k = 290, 0.6
    for x, v, nm, fl, c in ((b.cx - 128, 325, "梁", TF, "teal"), (b.cx, 235, "板", "#f8dfd8", "red"), (b.cx + 128, 235, "溶接部", WELD, "#b24d0c")): t = bar(f, x, y0, v, k, 92, fl, c); f.t(x, t + 26, v, 23, "navy" if nm == "溶接部" else {"teal": "teald", "red": "red"}[c], True); f.t(x, y0 + 20, nm, 18, "navy", True)
    f.line(b.x0 + 14, y0, b.x1 - 14, y0, "navy", 2.6); f.line(b.cx - 46, y0 - 235 * k, b.cx + 174, y0 - 235 * k, "red", 1.8, "6 4"); F.append(f)


def f10():
    f = Fig("kkz10_zairyou", 440, "倒れないかを調べる計算では、材料強度を使います。", "JIS の炭素鋼の鋼材は、F の1.1倍まで材料強度の基準強度にとれます（右は F ＝ 235 の場合）。")
    a, b, c = f.panels(["損傷しないかを調べる", "倒れないかを調べる", "使う強さ〔N/mm^2〕"], ["n", "o", "t"], [1, 1, 0.95])
    fr = Frame(); [fr.node(n, x, y) for n, x, y in (("A", 0, 0), ("B", 0, 3.6), ("C", 4.6, 3.6), ("D", 4.6, 0))]
    fr.member("AB", "A", "B", EI=1.0).member("BC", "B", "C", EI=1.0).member("CD", "D", "C", EI=1.0); fr.support("A", "fix").support("D", "fix"); fr.nodal("B", fx=10); r = fr.solve(); s = 36; yb = 284
    v = f.frame(fr, a.cx - 2.3 * s + 10, yb, s); v.members(6, "#b5c3d1"); v.supports(); u = r.info["AB"]["v"][-1]; v.defl(r, 0.30 / abs(u) * s, w=3.6); f.hload(*v.pt("B"), 48, "地震", size=17, lpos="above")
    f.t(a.cx, 324, "元に戻る範囲（許容応力度）", 16.5, "teald", True, maxw=a.w - 4)
    x0 = b.cx - 2.3 * s - 2; w, h, d = 4.6 * s, 3.6 * s, 34; hh = math.sqrt(h * h - d * d)
    for x in (x0, x0 + w): f.line(x, yb, x, yb - h, "#b5c3d1", 6); f.hatch(x, yb, 54)
    f.line(x0, yb - h, x0 + w, yb - h, "#b5c3d1", 6); f.poly([(x0, yb), (x0 + d, yb - hh), (x0 + d + w, yb - hh), (x0 + w, yb)], "none", "navy", 6.5, closed=False)
    for px, py in ((x0, yb), (x0 + w, yb), (x0 + d + 11, yb - hh), (x0 + d + w - 11, yb - hh)): f.phinge(px, py, 8)
    f.hload(x0, yb - h, 48, "大きな地震", size=17, lpos="above"); f.t(b.cx, 324, "赤い丸：降伏した所", 16.5, "red", True, maxw=b.w - 4)
    y0, k = 284, 0.66; t = bar(f, c.cx - 64, y0, 235, k, 90, TF, "teal"); f.t(c.cx - 64, t + 26, "235", 22, "teald", True); t = bar(f, c.cx + 64, y0, 258.5, k, 90, OFL, "orange"); f.t(c.cx + 64, t + 26, "258.5", 22, "#b24d0c", True); f.t(c.cx + 64, t + 54, "まで", 16, "#b24d0c", True)
    f.t(c.cx - 64, y0 - 20, "F", 19, "teald", True); f.t(c.cx + 64, y0 - 20, "1.1F", 19, "#b24d0c", True); f.line(c.x0 + 12, y0, c.x1 - 12, y0, "navy", 2.6); f.t(c.cx - 64, y0 + 22, "許容応力度", 16.5, "teald", True); f.t(c.cx - 64, y0 + 42, "（短期・引張）", 14.5, "slate"); f.t(c.cx + 64, y0 + 22, "材料強度", 16.5, "#b24d0c", True); f.t(c.cx + 64, y0 + 42, "（引張）", 14.5, "slate"); F.append(f)


def f11():
    f = Fig("kkz11_machigai", 424, "記号の数字、力の種類、板の厚さの3つを確かめてから F を使います。", "SS400 の長期の例です。計算した値は小数点以下を切り捨てました。単位は N/mm^2 です。")
    a, b, c = f.panels(["400 を F と思う", "せん断に 156 を使う", "厚い板に 235 を使う"], ["r", "r", "r"], size=19)
    f.rect(a.cx - 100, 92, 200, 52, STEEL, "navy", 2.2); f.t(a.cx, 118, "SS400", 22, "navy", True); f.t(a.cx, 162, "400 は引張強さ", 16, "slate")
    x, y = b.cx - 9, 118; f.poly([(x - 60, y + 24), (x - 42, y - 24), (x + 78, y - 24), (x + 60, y + 24)], QF, "blue", 2.2); f.arrow(x - 34, y - 36, x + 72, y - 36, "orange", 4, 11); f.arrow(x + 54, y + 36, x - 52, y + 36, "orange", 4, 11); f.arrow(x + 76, y + 20, x + 90, y - 18, "orange", 4, 11); f.arrow(x - 58, y - 20, x - 72, y + 18, "orange", 4, 11); f.t(x - 82, y, "ずらす力", 16, "slate", a="r", maxw=60)
    f.rect(c.cx - 92, 86, 150, 60, STEEL, "navy", 2.2); f.vdim(c.cx + 72, 86, 146, "50mm", ext=c.cx + 60); f.t(c.cx - 16, 162, "40mm を超える板", 16, "slate")
    for p, ng, ok in ((a, "\\frac{400}{1.5}≒266", "\\frac{235}{1.5}≒156"), (b, "\\frac{235}{1.5}≒156", "\\frac{235}{1.5\\sqrt{3}}≒90"), (c, "F=235", "F=215")):
        f.rect(p.x0 + 6, 182, p.w - 12, 66, "#fdf1ee", None); f.rect(p.x0 + 6, 260, p.w - 12, 70, "#e9f6f2", None); f.cross(p.x0 + 34, 215, 9); f.check(p.x0 + 34, 295, 11); f.eq(p.x0 + 64, 215, ng, 20, "red", a="l"); f.eq(p.x0 + 64, 295, ok, 20, "teal", a="l")
    F.append(f)


def f12():
    f = Fig("kkz12_mondai", 270); a, b = f.panels(["（1）SN490B　厚さ 25mm", "（2）SM490A　厚さ 50mm"], ["o", "o"], bottom=270)
    for p, t, q in ((a, 25, "長期と短期の許容引張応力度は？"), (b, 50, "長期の許容引張応力度は？")):
        x, w, y = p.cx - 120, 220, 140; h = t * 1.25; f.rect(x, y - h / 2, w, h, STEEL, "navy", 2.4); [f.arrow(p.cx - 10 + s * (w / 2 + 6), y, p.cx - 10 + s * (w / 2 + 54), y, "orange", 5) for s in (-1, 1)]
        f.t(x + w / 2, y, f"厚さ {t}mm", 17, "navy", True); f.t(p.cx, 214, q, 18.5, "navy", True)
    F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
