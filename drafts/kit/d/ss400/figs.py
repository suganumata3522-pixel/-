# -*- coding: utf-8 -*-
"""SS400 — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *; from ks import *
F = []; R3 = math.sqrt(3); G = 9.80665
TF, QF, OFL, GF, NGF = "#cfeae3", "#d9e8f5", "#fbe3d2", "#e9eef3", "#f8dfd8"      # 引張（緑）・せん断（青）・橙・灰・赤


class Fig(Fig):
    """数式の = と × の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("×", "\\,×\\,").replace("=", "\\,=\\,").replace("≒", "\\,≒\\,"), *a, **k)


def bar(f, x, y0, v, k, w, fill, c, sw=2.4):
    """下の線 y0 から上へ、値 v の棒。戻り値=上端の y"""
    f.rect(x - w / 2, y0 - v * k, w, v * k, fill, c, sw); return y0 - v * k


def f01():
    f = Fig("ssy01_kigou", 420, "SS400 の 400 は、引張強さの下限〔N/mm^2〕を表します。", "引張強さは、引っ張ったときに耐えられる最大の応力度（断面 1 mm^2 あたりの力）です。")
    a, b = f.panels(["記号の意味", "400 が表すもの"], ["n", "t"], [1.55, 1]); x, y = a.x0 + 60, 206; box(f, x, y, 400, 104, 34, STEEL)
    for q, s, z in ((x + 70, "S", 70), (x + 146, "S", 70), (x + 282, "400", 70)): f.t(q, y - 52, s, z, "navy", True)
    for q, lx, h, s, c in ((x + 70, x + 26, "S：Steel", "鋼（はがね）", "teald"), (x + 146, x + 172, "S：Structure", "構造", "blue"), (x + 282, x + 336, "400：引張強さ", "下限の値〔N/mm^2〕", "red")):
        f.line(q - (22 if s != "下限の値〔N/mm^2〕" else 58), y - 12, q + (22 if s != "下限の値〔N/mm^2〕" else 58), y - 12, c, 4); f.line(q, y - 10, lx, 262, c, 1.8); f.t(lx, 278, h, 18.5, c, True); f.t(lx, 306, s, 16.5, "slate")
    cx, cy = b.cx, 176; f.rect(cx - 62, cy - 19, 124, 38, TF, "teal", 2.4); [f.arrow(cx + s * 66, cy, cx + s * 116, cy, "orange", 5) for s in (-1, 1)]; [f.t(cx + s * 122, cy - 26, "400 N", 18.5, "#b24d0c", True) for s in (-1, 1)]
    f.t(cx, cy, "断面 1 mm^2", 17, "teald", True); f.t(cx, 244, "1 mm^2 あたり 400 N の力まで、", 17.5, "navy", True, maxw=b.w - 6); f.t(cx, 272, "切れずに耐えられる", 17.5, "navy", True); f.t(cx, 306, "（ただし、伸びは元に戻らない）", 16, "slate"); F.append(f)


def sscurve(x, top=450):
    """応力ひずみ曲線の模式図（x=0〜1、降伏点235・引張強さ top）"""
    if x < 0.09: return 235 * x / 0.09
    if x < 0.24: return 235
    if x < 0.76: return top - (top - 235) * ((0.76 - x) / 0.52) ** 2.3
    return top - 70 * ((x - 0.76) / 0.24) ** 2


def f02():
    f = Fig("ssy02_kyokusen", 462, "SS400 は、引張強さよりずっと小さい応力度で降伏し始めます。", "左は形を簡単にした模式図です。基準強度 F は、おおむね降伏点の下限にあたる値です。")
    a, b = f.panels(["SS400 を引っ張ったとき（模式図）", "板の厚さと F の値"], ["n", "t"], [1.6, 1]); P = axes(f, a.x0 + 74, 326, 440, 214, "ひずみ（伸びの割合）", "応力度〔N/mm^2〕", (0, 1), (0, 560), yt=[(156, "156"), (235, "235"), (400, "400"), (510, "510")])
    x0, y1 = P(0, 510); xe, y2 = P(1, 400); f.rect(x0 + 1, y1, xe - x0 - 1, y2 - y1, GF, None); f.line(x0, y1, xe, y1, "slate", 1.4, "5 4"); f.line(x0, y2, xe, y2, "slate", 1.4, "5 4"); f.t(P(0.27, 0)[0], (y1 + y2) / 2, "引張強さの範囲 400〜510", 17, "navy", True)
    f.line(*P(0, 156), *P(0.3, 156), "teal", 1.8, "5 4"); f.line(*P(0, 235), *P(0.09, 235), "slate", 1.4, "5 4"); f.curve([P(i / 200, sscurve(i / 200)) for i in range(201)], "red", 3.6); f.cross(*P(1, 380), 7, "red", 3.6)
    f.circle(*P(0.76, 450), 6, "navy", "white", 2); f.circle(*P(0.09, 235), 6, "red", "white", 2); f.circle(*P(156 / 235 * 0.09, 156), 6, "teal", "white", 2)
    f.t(P(0.34, 0)[0], P(0, 238)[1], "降伏点（F ＝ 235 の場合）", 17, "red", True, "l"); f.leader(P(0.33, 0)[0], P(0, 238)[1], P(0.2, 0)[0], P(0, 235)[1], "red"); f.t(P(0.32, 0)[0], P(0, 156)[1], "長期の許容応力度 156", 17, "teald", True, "l")
    for y, t, s, v, c in ((108, 26, "厚さ40mm以下", "235", "teal"), (212, 62, "40mm超100mm以下", "215", "orange")):
        f.rect(b.x0 + 14, y, 150, t, STEEL, "navy", 2.2); f.t(b.x0 + 89, y + t + 19, s, 16, "slate"); f.arrow(b.x0 + 178, y + t / 2, b.x0 + 214, y + t / 2, "slate", 2.6, 9); f.t(b.x0 + 226, y + t / 2, f"F ＝ {v}", 21, "teald" if c == "teal" else "#b24d0c", True, "l")
    f.t(b.cx, 330, "板が厚いほど、降伏点は低い", 17.5, "navy", True, maxw=b.w - 6); F.append(f)


def f03():
    f = Fig("ssy03_tani", 430, "400 N/mm^2 は 400 MPa と同じ大きさで、約41 kgf/mm^2 です。", "kgf（キログラム重）は、質量 1 kg の物にかかる重力を1とする、力の単位です。")
    a, b = f.panels(["断面 1 mm^2 の針金で考える", "同じ強さを3つの単位で読む"], ["n", "t"], [1, 1.75]); x = a.cx - 40
    f.hatch(x, 92, 120, side="t"); f.line(x, 92, x, 208, "navy", 4); weight(f, x, 270, "約41 kg", 92, 60, size=18); f.circle(x + 118, 146, 34, "white", "slate", 2); f.rect(x + 107, 135, 22, 22, TF, "teal", 2.2); f.line(x + 3, 146, x + 84, 146, "slate", 1.5); f.t(x + 118, 196, "断面 1 mm^2", 16, "slate"); f.arrow(x, 276, x, 316, "orange", 4.6); f.t(x + 14, 302, "約 400 N", 18, "#b24d0c", True, "l")
    x0, L = b.x0 + 118, 400; X = lambda n: x0 + L * n / 500; f.rect(X(400) - 38, 80, 76, 218, "#fdefe3", "orange", 1.8, rx=8)
    for y, nm, c, k, n, step in ((112, "N/mm^2", "navy", 1, 5, 100), (186, "MPa", "teal", 1, 5, 100), (260, "kgf/mm^2", "purple", G, 5, 10)):
        f.t(b.x0 + 6, y, nm, 18, c, True, "l"); f.line(x0, y, x0 + L, y, c, 3)
        for i in range(n * 5 + 1):
            q = X(i * step / 5 * k)
            if q <= x0 + L + 0.5: f.line(q, y, q, y - (13 if i % 5 == 0 else 7), c, 2 if i % 5 == 0 else 1.2)
        for i in range(n + 1): f.t(X(i * step * k), y + 18, str(i * step), 17, c, i == 4 and k == 1)
        f.circle(X(400), y, 5.5, "red", "white", 1.8)
    f.t(X(400), 260 - 28, "約41", 18, "red", True)
    f.t(b.cx, 318, "昔の記号 SS41 の 41 は、kgf/mm^2 で表した引張強さ", 16.5, "purple", True, maxw=b.w - 6); F.append(f)


def f04():
    f = Fig("ssy04_mitsudo", 438, "SS400 の密度は 7.85 g/cm^3 で、同じ体積の水の7.85倍の重さです。", "右の板は、厚さだけを大きく描いています。単位は、m と kg にそろえて計算します。")
    a, b = f.panels(["1 m^3 の水と鋼", "厚さ 1mm、1 m 四方の板"], ["n", "t"], [1.35, 1])
    for x, fl, nm, s, c in ((a.x0 + 38, WATER, "水", "1,000 kg", "blue"), (a.x0 + 292, STEEL, "SS400", "7,850 kg", "navy")): box(f, x, 266, 128, 128, 56, fl); f.t(x + 64, 188, nm, 21, c, True); f.t(x + 64, 222, "1 m^3", 18, "slate"); f.dim(x, x + 128, 290, "1 m", ext=270); f.t(x + 74, 326, s, 21, c, True)
    x, y = b.x0 + 44, 212; w, dx, dy = 200, 92, 74; f.poly([(x, y), (x + dx, y - dy), (x + dx + w, y - dy), (x + w, y)], STEEL, "navy", 2.2); f.rect(x, y, w, 9, PL, "navy", 1.8); f.poly([(x + w, y), (x + w + dx, y - dy), (x + w + dx, y - dy + 9), (x + w, y + 9)], PL, "navy", 1.8)
    f.dim(x, x + w, y + 34, "1 m", ext=y + 13); f.line(x + w + 5, y + 14, x + w + dx + 5, y - dy + 14, "slate", 1.5); f.t(x + w + dx / 2 + 22, y - dy / 2 + 24, "1 m", 16, "slate"); f.leader(x - 14, y - 13, x + 3, y + 5); f.t(x - 4, y - 25, "1 mm", 16, "slate", a="r")
    f.eq(b.cx, 286, "1×1×0.001×7850", 19, "teal"); f.eq(b.cx, 320, "=7.85\\,kg", 21, "teal"); F.append(f)


def shearblk(f, cx, cy, s=62, d=14, col=QF, c="blue"):
    """せん断を受ける四角（ひし形に変形）と4本の矢印"""
    x, yb = cx - s / 2 - d / 2, cy + s / 2; f.poly([(x, yb), (x + d, yb - s), (x + d + s, yb - s), (x + s, yb)], col, c, 2.4); u = math.atan2(s, d); cu, su = math.cos(u), math.sin(u); L = math.hypot(s, d)
    f.arrow(x + d + 2, yb - s - 11, x + d + s, yb - s - 11, "orange", 4, 10); f.arrow(x + s - 2, yb + 11, x, yb + 11, "orange", 4, 10)
    f.arrow(x + s + 12 + 4 * cu, yb - 4 * su, x + s + 12 + (L - 2) * cu, yb - (L - 2) * su, "orange", 4, 10); f.arrow(x - 12 + (L - 4) * cu, yb - (L - 4) * su, x - 12 + 2 * cu, yb - 2 * su, "orange", 4, 10)


def f05():
    f = Fig("ssy05_kyoyo", 416, "断面 1 cm^2 の SS400 なら、長期に約15.6 kN まで引っ張れます。", "厚さ40mm以下の場合です。1 cm^2 ＝ 100 mm^2 なので、許容応力度〔N/mm^2〕に100を掛けました。")
    a, b = f.panels(["長期：いつもかかる力", "短期：地震や風が加わるとき"], ["n", "t"])
    for p, v, fs in ((a, 156, 90), (b, 235, 135)):
        x1, x2, y = p.cx - 112, p.cx + 124, 148; f.rect(x1 - 52, y - 24, 104, 48, TF, "teal", 2.4); f.t(x1, y, "1 cm^2", 18, "teald", True); [f.arrow(x1 + s * 56, y, x1 + s * 98, y, "orange", 5, 12) for s in (-1, 1)]; shearblk(f, x2, y)
        f.t(x1, 222, f"{v * 100 / 1000:.1f} kN", 25, "teald", True); f.t(x2, 222, f"{fs * 100 / 1000:.1f} kN", 25, "blue", True); f.t(x1, 258, f"引張 {v} N/mm^2", 17.5, "teald", True); f.t(x2, 258, f"せん断 {fs} N/mm^2", 17.5, "blue", True)
        f.line(p.x0 + 14, 282, p.x1 - 14, 282, "line", 1.5); f.t(p.cx, 306, "長期は降伏点までに余裕をとる" if v == 156 else "長期の1.5倍まで使える", 17, "slate")
    F.append(f)


def f06():
    f = Fig("ssy06_chigai", 430, "引張強さの級と F が同じでも、決められている性質が違います。", "どれも400級で、厚さ40mm以下なら F ＝ 235 N/mm^2 です。絵は使い方の例です。")
    a, b, c = f.panels(["SS400：一般構造用", "SM400：溶接構造用", "SN400：建築構造用"], ["n", "n", "t"])
    x, y = a.cx, 170; angsec(f, x - 104, y + 46, 92, 92, 10); chansec(f, x - 6 + 16, y, 96, 46, 8, 10); f.rect(x + 78, y - 46, 46, 92, PL, "navy", 2); bolts(f, [x + 101], [y - 24, y + 24], 8, "hex"); f.t(x, 246, "形鋼や板を広く使う", 17.5, "navy", True); f.t(x, 276, "成分の決まりが少ない", 16.5, "slate")
    groove(f, b.cx, 142, 44, "V", L=116, gap=8, backing=True); f.leader(b.cx + 62, 112, b.cx + 12, 146, "#b24d0c"); f.t(b.cx + 66, 104, "溶接", 17, "#b24d0c", True, "l"); f.t(b.cx, 246, "溶接でつなぐ部材に使う", 17.5, "navy", True); f.t(b.cx, 276, "溶接に関わる成分を決めている", 16.5, "slate", maxw=b.w - 4)
    conn(f, c.cx, 122, 52, 74, 6, L=66, kind="through", bolt_n=2, up=36, dn=20); f.t(c.cx, 246, "柱と梁の骨組に使う", 17.5, "teald", True); f.t(c.cx, 276, "B・C種は、降伏点の上限や", 16.5, "slate", maxw=c.w - 4); f.t(c.cx, 300, "降伏比も決めている", 16.5, "slate"); f.t(a.cx, 328, "JIS G 3101", 16, "slate"); f.t(b.cx, 328, "JIS G 3106", 16, "slate"); f.t(c.cx, 328, "JIS G 3136", 16, "slate"); F.append(f)


def f07():
    f = Fig("ssy07_yousetsu", 452, "溶接の多い柱と梁には、SN 材などを選ぶのが一般的です。", "SS400 は溶接が禁止された鋼材ではありません。溶接性を決める成分の規定が、SN・SM より少ない鋼材です。")
    a, b = f.panels(["柱と大梁の接合部（溶接が多い）", "大梁と小梁の接合部（ボルトで留める）"], ["t", "o"])
    conn(f, a.cx, 148, 78, 118, 9, L=104, kind="through", bolt_n=3, up=58, dn=44); f.leader(a.cx + 96, 104, a.cx + 53, 146, "red"); f.t(a.cx + 100, 96, "溶接", 17.5, "red", True, "l"); f.t(a.cx, 340, "SN 材などを使う", 19, "teald", True)
    x, y, H = b.cx - 84, 108, 176; f.hsec(x, y + H / 2, H, 96, 9, 13); h = 112; px, py = x + 4.5, y + 13; f.rect(px, py, 78, H - 26, PL, "navy", 2)
    q0, q1, _ = hside(f, px + 26, b.x1 - 46, y + 20, h, 8, cutr=True, fill="#fbe3d2"); f.rect(px + 26, y + 34, 52, h - 28, "#fbe3d2", None); f.line(px + 78, py, px + 78, y + 20, "navy", 2); f.line(px + 26, y + 19, px + 26, y + 21 + h, "navy", 2.2); f.line(px + 78, y + 30, px + 78, y + 10 + h, "slate", 1.5, "5 4"); bolts(f, [px + 54], [y + 20 + 28, y + 20 + 56, y + 20 + 84], 7, "hex")
    f.t(x - 56, y + H / 2, "大梁", 18, "navy", True, "r"); f.t(b.x1 - 128, y + 76, "小梁 SS400", 18.5, "#b24d0c", True); f.leader(px + 128, y + H - 2, px + 60, y + 108); f.t(px + 134, y + H + 2, "ボルト", 17.5, "navy", True, "l"); f.t(b.cx, 340, "SS400 がよく使われる", 19, "#b24d0c", True); F.append(f)


def f08():
    f = Fig("ssy08_ss490", 440, "SS490 と SS540 は強い鋼材ですが、溶接する所には使いません。", "告示にある「溶接部の基準強度の表」に、載っているのは SS400 だけです（告示にある SS 材3種類の中で）。")
    f.panels("基準強度 F〔N/mm^2〕と、溶接部の表にあるか", ["n"]); y0, k = 274, 0.5
    for i, (nm, v, good) in enumerate((("SS400", 235, True), ("SS490", 275, False), ("SS540", 375, False))):
        x = 200 + i * 270; c = "teal" if good else "slate"; t = bar(f, x, y0, v, k, 120, TF if good else GF, c); f.t(x, t + 26, v, 24, "teald" if good else "navy", True); f.t(x, y0 - 20, f"{nm}", 19, "navy", True)
        y = y0 + 32; (f.check(x - 78, y, 10) if good else f.cross(x - 78, y, 8)); f.t(x - 60, y, "溶接部の表にある" if good else "溶接部の表にない", 17.5, "teald" if good else "red", True, "l")
        X = x + 92; f.rect(X, 164, 46, 14, STEEL, "navy", 1.8); f.rect(X + 17, 120, 12, 44, STEEL, "navy", 1.8)
        if good: fillet(f, X + 29, 164, 13, "ne"); fillet(f, X + 17, 164, 13, "nw")
        else: f.cross(X + 23, 200, 8)
    f.line(90, y0, 850, y0, "navy", 2.6); f.t(850, y0 + 66, "厚さ40mm以下の値", 15, "slate", a="r"); F.append(f)


OR_, NV, GY_ = "#e8863a", "#5f7f9e", "#dfe5eb"
def f09():
    f = Fig("ssy09_tatemono", 512, "SS400 は、小梁・階段・金物など、骨組に取り付く部材によく使われます。", "使い分けの例です。どの部材にどの鋼材を使うかは、構造図の材料の欄で確かめます。")
    f.panels("鉄骨造の建物の断面（説明のための例）", ["n"]); x0, x1, yg, y2, ye, yr = 300, 650, 384, 250, 136, 100; cx = (x0 + x1) / 2
    ground(f, 190, 760, yg + 26)
    for x in (x0, x1): f.rect(x - 34, yg + 4, 68, 40, CONC, "navy", 1.8); [f.line(x + s * 19, yg - 14, x + s * 19, yg + 30, "slate", 4) for s in (-1, 1)]; f.rect(x - 28, yg - 3, 56, 7, NV, "navy", 1.4); f.rect(x - 9, ye, 18, yg - 3 - ye, NV, "navy", 1.6)
    f.rect(x0 + 9, y2, x1 - x0 - 18, 20, NV, "navy", 1.6); f.rect(x0 + 9, y2 - 9, x1 - x0 - 18, 9, CONC, "navy", 1.4)
    f.poly([(x0 - 9, ye), (cx, yr), (x1 + 9, ye), (x1 + 9, ye + 17), (cx, yr + 17), (x0 - 9, ye + 17)], NV, "navy", 1.6)
    for x in (x0, x1): [f.rect(x - 15, y, 30, 5, "#16365a", None) for y in (y2 - 1, y2 + 16)]
    for i in range(1, 8):
        for s in (-1, 1): t = i / 8; X = cx + s * t * (x1 - x0) / 2; Y = yr + (ye - yr) * t; f.rect(X - 5, Y - 12, 10, 11, GY_, "navy", 1.2) if i % 2 else None
    for x, s in ((x0, -1), (x1, 1)):
        for y in (174, 214, 296, 336): f.rect(x + s * 9 - (12 if s < 0 else 0), y, 12, 10, GY_, "navy", 1.2)
    for x in (372, 606): f.poly([(x - 9, y2 + 1), (x + 9, y2 + 1), (x + 9, y2 + 5), (x + 2, y2 + 5), (x + 2, y2 + 15), (x + 9, y2 + 15), (x + 9, y2 + 19), (x - 9, y2 + 19), (x - 9, y2 + 15), (x - 2, y2 + 15), (x - 2, y2 + 5), (x - 9, y2 + 5)], OR_, "navy", 1.2)
    n = 9; sx, sy = 420, yg - 4; ex = 556; st = (ex - sx) / n; rs = (sy - (y2 - 6)) / n; pts = [(sx, sy)]
    for i in range(n): pts += [(sx + st * i, sy - rs * (i + 1)), (sx + st * (i + 1), sy - rs * (i + 1))]
    f.poly(pts, "none", OR_, 5, closed=False, join="miter"); f.line(sx + 8, sy + 2, ex + 4, y2 + 8, OR_, 5)
    for (tx, ty, a, s, c), (lx, ly) in (((752, 92, "l", "母屋（屋根材を支える）", "g"), (cx + 112, 116)), ((752, 180, "l", "胴縁（外壁材を支える）", "g"), (x1 + 16, 180)), ((752, 252, "l", "小梁", "o"), (610, y2 + 10)), ((752, 312, "l", "階段", "o"), (0, 0)), ((188, 92, "r", "屋根の梁", "n"), (cx - 90, yr + 28)), ((188, 180, "r", "柱", "n"), (x0 - 4, 196)), ((188, 256, "r", "ダイアフラム", "n"), (x0 - 12, y2 + 2)), ((188, 318, "r", "2階の大梁", "n"), (x0 + 46, y2 + 12))):
        if c is None: continue
        q = "#b24d0c" if c == "o" else "slate" if c == "g" else "navy"; w = 172
        if s == "階段": lx, ly = ex - 26, sy - rs * 7.2 + 10
        f.line(tx + (-6 if a == "l" else 6), ty, lx, ly, "slate", 1.4); f.circle(lx, ly, 3, "slate", None); f.t(tx, ty, s, 16.5, q, True, a, maxw=w)
    f.rect(764, 412, 20, 13, GY_, "navy", 1.2); f.t(792, 419, "SSC400 が多い", 16, "slate", True, "l"); f.rect(764, 360, 20, 13, OR_, "navy", 1.2); f.t(792, 367, "SS400 の例", 16, "#b24d0c", True, "l"); f.rect(764, 386, 20, 13, NV, "navy", 1.2); f.t(792, 393, "SN 材などの例", 16, "navy", True, "l"); F.append(f)


def f10():
    f = Fig("ssy10_omosa", 424, "重さは「体積 × 密度」で求めます。単位は m と kg にそろえます。", "板の厚さは大きく描いています。SS400 の密度は 7,850 kg/m^3 です。")
    a, b = f.panels(["SS400 の板", "順番に計算する"], ["n", "t"], [1.15, 1]); x, y, w, t = a.x0 + 104, 226, 236, 24; dx, dy = 84, 72
    f.poly([(x, y), (x + dx, y - dy), (x + dx + w, y - dy), (x + w, y)], STEEL, "navy", 2.2); f.rect(x, y, w, t, PL, "navy", 2); f.poly([(x + w, y), (x + w + dx, y - dy), (x + w + dx, y - dy + t), (x + w, y + t)], PL, "navy", 2)
    f.dim(x, x + w, y + 52, "長さ 2,000 mm", ext=y + t + 4); f.vdim(x - 14, y, y + t, "", side="l", ext=x - 3); f.t(x - 10, y - 22, "厚さ 12 mm", 16, "slate", a="r"); f.line(x + w + 6, y + t + 4, x + w + dx + 6, y - dy + t + 4, "slate", 1.5); f.t(x + w + dx / 2 + 20, y - dy / 2 + 46, "幅 300 mm", 16, "slate", a="l", maxw=90); f.t(x + w / 2 + dx / 2, y - dy / 2, "SS400", 20, "navy", True)
    f.t(b.x0 + 12, 92, "① 体積", 18, "navy", True, "l"); f.eq(b.cx, 126, "0.012×0.3×2=0.0072\\,m^3", 20, "navy"); f.arrow(b.cx, 152, b.cx, 178, "slate", 3, 10); f.t(b.x0 + 12, 196, "② 質量", 18, "teald", True, "l"); f.eq(b.cx, 230, "0.0072×7850=56.52\\,kg", 20, "teal"); f.t(b.cx, 286, "約 56.5 kg", 25, "teald", True); F.append(f)


def f11():
    f = Fig("ssy11_hippari", 446, "引っ張ってよい力は「許容応力度 × 断面積」で求めます。", "ねじを切っていない丸鋼の場合です。ねじがある所は断面が小さくなるので、別に計算します。")
    a, b, c = f.panels(["吊り材の丸鋼", "断面", "引っ張ってよい力"], ["n", "n", "t"], [0.85, 0.9, 1.35]); x = a.cx - 20
    hside(f, x - 78, x + 78, 84, 46, 7, cutl=True, cutr=True); f.rect(x - 7, 130, 14, 138, TF, "teal", 2.2); f.rect(x - 34, 268, 68, 12, PL, "navy", 2); f.arrow(x, 284, x, 336, "orange", 5); f.t(x + 14, 318, "引く力", 17.5, "#b24d0c", True, "l"); f.t(x + 18, 200, "SS400", 17.5, "teald", True, "l")
    X, y, r = b.cx, 176, 66; f.circle(X, y, r, TF, "teal", 2.6); f.line(X - r - 16, y, X + r + 16, y, "slate", 1.3, CHAIN); f.line(X, y - r - 16, X, y + r + 16, "slate", 1.3, CHAIN); f.dim(X - r, X + r, y + r + 34, "直径 20 mm", ext=y + r + 18); f.eq(X, 322, "\\frac{π}{4}×20^2≒314\\,mm^2", 18.5, "teal")
    y0, k = 270, 1.95
    for q, v, fa, nm, fl, col in ((c.cx - 76, 156 * 314 / 1000, 156, "長期", TF, "teald"), (c.cx + 76, 235 * 314 / 1000, 235, "短期", OFL, "#b24d0c")): t = bar(f, q, y0, v, k, 104, fl, "teal" if fa == 156 else "orange"); f.t(q, t - 18, f"約 {v:.1f} kN", 20, col, True); f.t(q, y0 + 20, nm, 18.5, "navy", True); f.t(q, y0 + 48, f"{fa} × 314", 17, "slate"); 
    f.line(c.x0 + 14, y0, c.x1 - 14, y0, "navy", 2.6); F.append(f)


def f12():
    f = Fig("ssy12_machigai", 432, "許容応力度の計算に使うのは、400 ではなく F ＝ 235 です。", "SS400 は厚さ40mm以下の場合です。計算した値は小数点以下を切り捨てました。単位は N/mm^2 です。")
    a, b, c = f.panels(["400 を降伏点と思う", "400 で許容応力度を計算", "SS490 を溶接する"], ["r", "r", "r"], size=19)
    P = axes(f, a.x0 + 62, 164, 180, 70, "", "", (0, 1), (0, 480), yt=[(235, "235"), (400, "400")]); f.curve([P(i / 200, sscurve(i / 200, 400)) for i in range(201)], "red", 3.2); f.circle(*P(0.09, 235), 5, "red", "white", 1.6); f.circle(*P(0.76, 400), 5, "navy", "white", 1.6)
    y = 128; f.rect(b.cx - 62, y - 22, 124, 44, STEEL, "navy", 2.2); [f.arrow(b.cx + s * 66, y, b.cx + s * 112, y, "orange", 4.6, 12) for s in (-1, 1)]; f.t(b.cx, y, "SS400", 19, "navy", True); f.t(b.cx, 168, "長期に引っ張る", 16, "slate")
    x, y = c.cx, 150; f.rect(x - 74, y, 148, 20, STEEL, "navy", 2.2); f.rect(x - 9, 84, 18, y - 84, STEEL, "navy", 2.2); fillet(f, x + 9, y, 17, "ne"); fillet(f, x - 9, y, 17, "nw"); f.t(x + 40, 104, "SS490", 18, "navy", True, "l")
    for p in (a, b, c): f.rect(p.x0 + 6, 192, p.w - 12, 62, "#fdf1ee", None); f.rect(p.x0 + 6, 266, p.w - 12, 70, "#e9f6f2", None); f.cross(p.x0 + 30, 223, 9); f.check(p.x0 + 30, 301, 11)
    f.t(a.x0 + 56, 223, "降伏点は 400", 18, "red", True, "l"); f.t(a.x0 + 56, 289, "400 は引張強さ", 18, "teald", True, "l"); f.t(a.x0 + 56, 315, "降伏点はもっと低い", 16.5, "teald", True, "l")
    f.eq(b.x0 + 58, 223, "\\frac{400}{1.5}≒266", 20, "red", a="l"); f.eq(b.x0 + 58, 301, "\\frac{235}{1.5}≒156", 20, "teal", a="l")
    f.t(c.x0 + 56, 223, "強いので溶接にも使う", 17.5, "red", True, "l", maxw=c.w - 70); f.t(c.x0 + 56, 289, "溶接する所には", 17.5, "teald", True, "l"); f.t(c.x0 + 56, 315, "SN490B などを選ぶ", 17.5, "teald", True, "l", maxw=c.w - 70); F.append(f)


def f13():
    f = Fig("ssy13_mondai", 286); f.panels("練習問題：SS400 の平鋼（孔なし）", ["o"], bottom=286); x, y, w, t = 170, 158, 500, 18; dx, dy = 66, 44
    f.poly([(x, y), (x + dx, y - dy), (x + dx + w, y - dy), (x + w, y)], STEEL, "navy", 2.2); f.rect(x, y, w, t, PL, "navy", 2); f.poly([(x + w, y), (x + w + dx, y - dy), (x + w + dx, y - dy + t), (x + w, y + t)], PL, "navy", 2)
    f.arrow(x - 8, y - 6, x - 72, y - 6, "orange", 5); f.arrow(x + w + dx + 8, y - 24, x + w + dx + 72, y - 24, "orange", 5); f.dim(x, x + w, y + 46, "1 m", ext=y + t + 4); f.t(x + w + dx / 2 + 22, y + 14, "幅 100 mm", 16, "slate", a="l"); f.line(x + w + 5, y + t + 4, x + w + dx + 5, y - dy + t + 4, "slate", 1.5); f.leader(x - 16, y + 34, x + 3, y + t / 2); f.t(x - 22, y + 44, "厚さ 9 mm", 16, "slate", a="r")
    f.t(470, 252, "（1）1 m の質量は？　　（2）短期に引っ張ってよい力は？", 19, "navy", True); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
