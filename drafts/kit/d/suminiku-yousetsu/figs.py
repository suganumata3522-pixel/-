# -*- coding: utf-8 -*-
"""隅肉溶接 — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *; from ks import *
F = []; WC = "#b24d0c"; PALE = "#fbe3cc"          # 溶接の線・有効長さに数えない部分


class Fig(Fig):
    """数式の = と × の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("\\approx ", "≒").replace("×", "\\,×\\,").replace("=", "\\,=\\,").replace("≒", "\\,≒\\,").replace("−", "\\,−\\,").replace("÷", "\\,÷\\,").replace("＋", "\\,+\\,"), *a, **k)


def ar(f, x1, x2, y, c="slate"): f.arrow(x1, y, x2, y, c, 1.6, 8, both=True)


def tee(f, x, y, s, t=24, w=95, h=120, tb=24, both=True):
    """T継手の断面。x=立てた板の中心、y=下の板の上面、s=溶接の大きさ"""
    f.rect(x - w, y, 2 * w, tb, STEEL, "navy", 2); f.rect(x - t / 2, y - h, t, h, STEEL, "navy", 2)
    fillet(f, x + t / 2, y, s, "ne")
    if both: fillet(f, x - t / 2, y, s, "nw")


def bead(f, x0, x1, y, h, taper=True, ripple=True, pale=0):
    """正面から見た溶接の帯。y=下端、h=高さ。pale=両端の色を薄くする幅"""
    e = h * 0.95 if taper else 0
    d = f"M {x0} {y} Q {x0 + e * 0.15} {y - h} {x0 + e} {y - h} L {x1 - e} {y - h} Q {x1 - e * 0.15} {y - h} {x1} {y} Z"; f.path(d, None, 0, WELD)
    if pale:
        f.path(f"M {x0} {y} Q {x0 + e * 0.15} {y - h} {x0 + e} {y - h} L {x0 + pale} {y - h} L {x0 + pale} {y} Z", None, 0, PALE); f.path(f"M {x1} {y} Q {x1 - e * 0.15} {y - h} {x1 - e} {y - h} L {x1 - pale} {y - h} L {x1 - pale} {y} Z", None, 0, PALE)
    if ripple:
        x = x0 + e + 6
        while x < x1 - e - 2: f.path(f"M {x} {y - h + 2} q {h * 0.35} {h * 0.45} 0 {h - 4}", "#d98338", 1.1); x += max(9, h * 0.7)
    f.path(d, WC, 1.7)


def f01():
    f = Fig("smy01_toha", 398, "隅肉溶接は、板と板がつくる隅に、三角形の断面で盛る溶接です。", "オレンジ色の所が、溶けて固まった溶接の金属です。どれも切り口を見た図です。")
    a, b, c = f.panels(["T継手", "重ね継手", "角継手"], ["t", "n", "n"])
    x, y = a.cx - 10, 214; tee(f, x, y, 32); f.t(x + 78, 122, "溶接", 18, WC, True); f.leader(x + 72, 136, x + 24, 202, WC)
    x = b.cx; f.rect(x - 40, 140, 148, 28, STEEL, "navy", 2); f.rect(x - 108, 168, 148, 28, STEEL, "navy", 2); fillet(f, x - 40, 168, 27, "nw"); fillet(f, x + 40, 168, 27, "se")
    x = c.cx + 4; f.rect(x - 90, 214, 160, 24, STEEL, "navy", 2); f.rect(x + 46, 94, 24, 120, STEEL, "navy", 2); fillet(f, x + 46, 214, 32, "nw")
    for p, s, u in ((a, "板を立てて付ける", "立てた板の根元の両側"), (b, "板をずらして重ねる", "重ねた板の端"), (c, "板の角を合わせる", "角の内側")): f.t(p.cx, 266, s, 17.5, "navy", True); f.t(p.cx, 292, u, 16, "slate")
    F.append(f)


def f02():
    f = Fig("smy02_sunpou", 476, "脚長は辺の長さ、サイズは設計で決める寸法、のど厚はサイズの0.7倍です。", "2つの脚長が違うときは、短いほうをサイズとします。のど厚は、破線の三角形で計算します。")
    a, b = f.panels(["等脚：2つの脚長が同じ", "不等脚：2つの脚長が違う"], ["t", "n"]); k = 20
    for p, lv, lh, x in ((a, 6, 6, a.cx - 46), (b, 6, 9, b.cx - 70)):
        y = 268; f.rect(x - 86, y, 330 if lh == 9 else 270, 32, STEEL, "navy", 2); f.rect(x - 42, 90, 42, y - 90, STEEL, "navy", 2)
        f.poly([(x, y), (x + lh * k, y), (x, y - lv * k)], WELD, WC, 1.8)
        if lh != lv: f.line(x, y - 6 * k, x + 6 * k, y, "navy", 2, "7 5")
        f.vdim(x - 58, y - lv * k, y, f"脚長 {lv} mm", side="l", ext=x - 2, size=16.5); f.dim(x, x + lh * k, y + 52, f"脚長 {lh} mm", ext=y + 34, size=16.5)
        f.line(x, y, x + 3 * k, y - 3 * k, "red", 4); right_angle(f, x + 3 * k, y - 3 * k, 10, -1, 1, "red", 2, 45)
        f.circle(x, y, 4.5, "red", None); X = x + (104 if lh == 9 else 88); f.line(X - 4, 162, x + 3 * k, y - 3 * k, "red", 1.4); f.t(X, 152, "のど厚 4.2 mm", 18.5, "red", True, "l")
    f.t(a.cx, 362, "サイズ S ＝ 6 mm", 19, "teald", True); f.t(b.cx, 362, "サイズ S ＝ 6 mm（短いほうの脚長）", 19, "navy", True); f.t(b.cx - 70 + 110, 122, "破線：6 mm の三角形", 16, "slate", a="l"); F.append(f)


def f03():
    f = Fig("smy03_nodo", 474, "のど厚は、サイズ S の約0.7倍です。強さは、いちばん薄いのどの断面で計算します。", "正確には 0.707 倍ですが、計算では 0.7 倍とします。")
    a, b = f.panels(["のど厚は、正方形の対角線の半分", "S ＝ 10 mm で、切り口の長さを比べる"], ["n", "t"])
    s = 166; x, y = a.cx - 118, 278; f.poly([(x, y), (x + s, y), (x, y - s)], WELD, WC, 2); f.poly([(x + s, y), (x + s, y - s), (x, y - s)], "#f6f9fb", "slate", 1.6, dash="6 5")
    f.line(x + s / 2, y - s / 2, x + s, y - s, "slate", 2, "6 5"); f.line(x, y, x + s / 2, y - s / 2, "red", 4.4); f.circle(x, y, 4.5, "red", None); right_angle(f, x + s / 2, y - s / 2, 11, -1, 1, "red", 2, 45)
    f.t(x + 100, y - 27, "のど厚", 18, "red", True); f.dim(x, x + s, y + 20, "S", ext=y + 3, size=18); f.vdim(x - 16, y - s, y, "S", side="l", ext=x - 3, size=18)
    f.t(x + s + 16, y - s + 4, "正方形の対角線は", 16, "slate", a="l"); f.eq(x + s + 16, y - s + 32, "\\sqrt{2}×S", 20, "slate", a="l"); f.t(x + s + 16, y - 82, "のど厚は、その半分", 16, "red", a="l"); f.eq(x + s + 16, y - 36, "\\frac{\\sqrt{2}×S}{2}", 21, "red", a="l")
    f.eq(a.cx, 342, "\\sqrt{2}÷2=1.414÷2=0.707", 20, "red")
    k = 13; x, y = b.cx - 30, 278; f.rect(x - 96, y, 300, 30, STEEL, "navy", 2); f.rect(x - 40, 112, 40, y - 112, STEEL, "navy", 2); f.poly([(x, y), (x + 10 * k, y), (x, y - 10 * k)], WELD, WC, 1.8)
    f.arrow(x - 20, 108, x - 20, 68, "orange", 4.6); f.t(x - 4, 84, "引く力", 17.5, WC, True, "l"); f.line(x + 1, y - 2, x + 1, y - 10 * k, "blue", 4.4); f.line(x + 2, y - 1, x + 10 * k, y - 1, "blue", 4.4); f.line(x + 2, y - 2, x + 5 * k, y - 5 * k, "red", 5)
    f.t(x - 66, 206, "10 mm", 18, "blue", True, "r"); f.leader(x - 60, 206, x, 206, "blue"); f.t(x + 78, 332, "10 mm", 18, "blue", True); f.leader(x + 78, 320, x + 78, y, "blue")
    f.t(x + 104, 166, "のど 7 mm", 19.5, "red", True, "l"); f.line(x + 100, 174, x + 5 * k, y - 5 * k, "red", 1.5); f.t(x + 104, 192, "いちばん薄い", 16, "red", a="l"); F.append(f)


def f04():
    f = Fig("smy04_yuukou", 446, "有効長さは、溶接した長さから、サイズ S の2倍を引いて求めます。", "溶接の始まりと終わりは、決めた大きさに届かないことがあるため、両端の S ずつを数えません。")
    p, = f.panels("溶接した所を正面から見る（S ＝ 6 mm、溶接長さ 150 mm の例）", ["n"]); k = 4.4; x0 = p.cx - 75 * k; x1 = x0 + 150 * k; S = 6 * k; y = 204
    f.rect(x0, 88, 150 * k, y - 88, STEEL, "navy", 2); f.rect(x0 - 70, y, 150 * k + 140, 28, STEEL, "navy", 2); bead(f, x0, x1, y, S, pale=S)
    f.t(p.cx, 118, "立てた板", 17, "navy"); f.t(p.cx, 218, "下の板", 16, "navy")
    for x, s in ((x0 + 13, "始まり"), (x1 - 13, "終わり")): q = 1 if x < p.cx else -1; f.line(x + q * 40, 146, x + q * 4, y - 14, "red", 1.5); f.t(x + q * 46, 138, s, 17.5, "red", True, "l" if q > 0 else "r")
    f.dim(x0, x0 + S, 252, "6", "red", 16, ext=234); f.dim(x1 - S, x1, 252, "6", "red", 16, ext=234); f.dim(x0 + S, x1 - S, 252, "有効長さ 138 mm", "teal", 18, ext=234); f.dim(x0, x1, 292, "溶接長さ 150 mm", "slate", 17, ext=234)
    f.eq(p.cx, 332, "150−2×6=138\\,mm", 22, "teal"); F.append(f)


def f05():
    f = Fig("smy05_kyoyou", 446, "隅肉溶接の許容応力度は、突合せ溶接の引張の約0.58倍です。", "長期の値で、小数点以下は切り捨てています。短期は、どちらも長期の1.5倍です。")
    a, b = f.panels(["隅肉溶接は、力の向きを問わない", "長期の許容応力度〔N/mm^2〕"], ["n", "t"], [1, 1.25])
    for i, s in enumerate(("引く", "押す", "ずらす")):
        x = a.x0 + 66 + i * 134; y = 232
        if i < 2:
            tee(f, x, y, 22, 16, 48, 92, 16)
            for q in (-1, 1): f.line(x + q * 8, y, x + q * 19, y - 11, "red", 3.4)
            f.arrow(x, y - 96, x, y - 138, "orange", 4.4) if i == 0 else f.arrow(x, y - 138, x, y - 96, "orange", 4.4)
        else:
            f.rect(x - 52, y, 104, 16, STEEL, "navy", 2); f.rect(x - 40, y - 92, 80, 92, STEEL, "navy", 2); bead(f, x - 40, x + 40, y, 15); f.arrow(x - 28, y - 112, x + 28, y - 112, "orange", 4.4)
        f.t(x, 270, s, 18, WC, True)
    f.t(a.cx, 302, "どれも、のどの断面の許容応力度は同じ", 16.5, "navy", True, maxw=a.w - 8); f.t(a.cx - 84, 336, "長期", 18, "red", True, "r"); f.eq(a.cx - 72, 336, "F÷(1.5×\\sqrt{3})", 21, "red", a="l")
    base, sc, x0 = 304, 0.92, b.x0 + 40; f.line(x0 - 16, base, b.x1 - 12, base, "navy", 2.4)
    for g, (Fv, fi, bu) in enumerate(((235, 90, 156), (325, 125, 216))):
        X = x0 + 14 + g * 236
        for j, (v, fl, col, nm) in enumerate(((fi, "#fdefe3", WC, "隅肉"), (bu, "#dbe8f4", "blue", "突合せの引張"))):
            xx = X + j * 98; f.rect(xx, base - v * sc, 74, v * sc, fl, col, 2.4); f.t(xx + 37, base - v * sc - 15, v, 21, col, True); (f.t(xx + 37, base - 28, nm, 16.5, col, True) if j == 0 else (f.t(xx + 37, base - 39, "突合せ", 16.5, col, True), f.t(xx + 37, base - 17, "の引張", 16.5, col, True)))
        f.t(X + 86, 324, f"F ＝ {Fv}", 18.5, "navy", True)
    f.t(b.cx, 348, "F：鋼材ごとに決まる基準の強さ", 15.5, "slate"); F.append(f)


def f06():
    f = Fig("smy06_reidai1", 470, "のど厚 → 有効長さ → 面積の順に求め、許容応力度を掛けます。", "許容応力度は、長期 90、短期 135 N/mm^2 です。")
    a, b, c = f.panels(["正面から見る", "横から見る", "順番に計算する"], ["n", "n", "t"], [1, 0.8, 1.45]); y = 286
    k = 1.24; x = a.cx; f.rect(x - 75 * k, 150, 150 * k, y - 150, STEEL, "navy", 2); f.rect(x - 124, y, 248, 24, STEEL, "navy", 2); bead(f, x - 75 * k, x + 75 * k, y, 15); f.arrow(x, 146, x, 98, "orange", 5); f.t(x + 14, 112, "引く力", 17.5, WC, True, "l"); f.dim(x - 75 * k, x + 75 * k, y + 46, "溶接長さ 150 mm", ext=y + 26, size=16.5)
    x = b.cx; tee(f, x, y, 34, 26, 88, y - 150); f.arrow(x, 146, x, 98, "orange", 5); f.t(x + 62, 226, "S ＝ 6 mm", 17.5, WC, True); f.line(x + 52, 238, x + 28, y - 18, WC, 1.5); f.t(x, y + 46, "両側に付ける", 16.5, "navy", True); f.t(x, y + 72, "F ＝ 235", 16.5, "slate")
    for i, (t, q, col) in enumerate((("① のど厚", "0.7×6=4.2\\,mm", "red"), ("② 有効長さ", "150−2×6=138\\,mm", "teal"), ("③ のどの面積（両側）", "4.2×138×2≒1159\\,mm^2", "navy"))):
        yy = 80 + i * 62; f.t(c.x0 + 8, yy, t, 17, col, True, "l"); f.eq(c.x0 + 22, yy + 28, q, 19.5, col, a="l")
    f.line(c.x0 + 6, 260, c.x1 - 6, 260, "line", 1.6); f.t(c.x0 + 8, 282, "④ 許容できる力", 17, WC, True, "l"); f.t(c.x0 + 22, 314, "長期", 17, WC, True, "l"); f.eq(c.x0 + 68, 314, "1159×90÷1000≒104\\,kN", 18.5, WC, a="l"); f.t(c.x0 + 22, 348, "短期", 17, WC, True, "l"); f.eq(c.x0 + 68, 348, "1159×135÷1000≒156\\,kN", 18.5, WC, a="l"); F.append(f)


def f07():
    f = Fig("smy07_reidai2", 466, "必要な有効長さを切り上げ、サイズの2倍を足すと、溶接長さが決まります。", "両側に S ＝ 8 mm、F ＝ 235、長期の場合です。両側の合計で、有効長さ 1 mm あたり 1.008 kN です。")
    a, b = f.panels(["有効長さと、長期に許容できる力", "溶接長さは 100 mm とする"], ["n", "t"], [1.15, 1]); q = 2 * 5.6 * 90 / 1000; r = 80 / q
    P = axes(f, a.x0 + 92, 316, 366, 212, "有効長さ〔mm〕", "許容できる力〔kN〕", (0, 134), (0, 112), xt=[(0, "0"), (40, "40"), (80, "80")], yt=[(40, "40"), (80, "80")])
    f.curve([P(0, 0), P(108, 108 * q)], "teal", 4); o = P(r, 80); f.line(P(0, 80)[0], o[1], o[0], o[1], "red", 2, "6 5"); f.line(o[0], o[1], o[0], P(0, 0)[1], "red", 2, "6 5"); f.circle(*o, 6.5, "red", "white", 2); f.t(P(4, 0)[0], o[1] - 15, "必要な力 80 kN", 17.5, "red", True, "l"); f.t(o[0] + 10, P(0, 30)[1], "79.4 mm", 18, "red", True, "l"); f.t(o[0] + 10, P(0, 30)[1] + 24, "以上が必要", 16, "red", a="l")
    k = 3.1; x0 = b.cx - 50 * k; x1 = x0 + 100 * k; S = 8 * k; y = 178; f.rect(x0, 92, 100 * k, y - 92, STEEL, "navy", 2); f.rect(x0 - 38, y, 100 * k + 76, 24, STEEL, "navy", 2); bead(f, x0, x1, y, S, pale=S)
    f.dim(x0, x0 + S, 222, "8", "red", 16.5, ext=204); f.dim(x1 - S, x1, 222, "8", "red", 16.5, ext=204); f.dim(x0 + S, x1 - S, 222, "有効長さ 84 mm", "teal", 17.5, ext=204); f.dim(x0, x1, 262, "溶接長さ 100 mm", "slate", 17, ext=204)
    f.eq(b.cx, 304, "80＋2×8=96\\,→\\,100\\,mm", 20.5, "teal"); f.t(b.cx, 342, "有効長さ 84 mm なら約 84.7 kN で、80 kN 以上", 16, "navy", True, maxw=b.w - 6); F.append(f)


def f08():
    f = Fig("smy08_mawashi", 432, "回し溶接では、板の角で止めず、そのまま回り込んで続けます。", "溶接の始まりと終わりを、力が集まりやすい板の角から遠ざけるためです。")
    a, b = f.panels(["角で止めた溶接", "角を回り込む溶接（回し溶接）"], ["r", "t"]); y0, h, w = 176, 34, 26
    for p, m in ((a, 0), (b, 1)):
        x0, xe = p.x0 + 44, p.x0 + 330; f.t(p.x0 + 12, 84, "真上から見る", 16, "slate", a="l"); f.rect(x0 - 24, 104, 400, 172, "#eef3f8", "slate", 1.4)
        if m: d = f"M {x0} {y0 - w} L {xe} {y0 - w} A {w} {w} 0 0 1 {xe + w} {y0} L {xe + w} {y0 + h} A {w} {w} 0 0 1 {xe} {y0 + h + w} L {x0} {y0 + h + w} Z"; f.path(d, WC, 1.8, WELD)
        else: [f.path(f"M {x0} {yy} L {xe - 12} {yy} Q {xe} {yy} {xe} {yy + w / 2} Q {xe} {yy + w} {xe - 12} {yy + w} L {x0} {yy + w} Z", WC, 1.8, WELD) for yy in (y0 - w, y0 + h)]
        f.rect(x0, y0, xe - x0, h, STEEL, "navy", 2.2); f.rect(x0 - 3, y0 - w - 3, 6, h + 2 * w + 6, "#eef3f8", None); zig(f, x0 + 3, y0 - w, y0 + h + w, "navy", 2); f.t((x0 + xe) / 2, y0 + h / 2, "立てた板", 17, "navy")
        if m:
            f.arrow(x0 + 80, y0 - w / 2, xe - 10, y0 - w / 2, "red", 2.6, 10); f.path(f"M {xe} {y0 - w / 2} Q {xe + w / 2} {y0 - w / 2} {xe + w / 2} {y0 + 6} L {xe + w / 2} {y0 + h - 6} Q {xe + w / 2} {y0 + h + w / 2} {xe} {y0 + h + w / 2}", "red", 2.6); f.arrow(xe, y0 + h + w / 2, x0 + 80, y0 + h + w / 2, "red", 2.6, 10)
            f.t(p.x0 + 230, 310, "角に、始まりも終わりも来ない", 18, "teald", True)
        else:
            for yy in (y0 - w / 2, y0 + h + w / 2): f.circle(xe - 6, yy, 14, "none", "red", 3)
            f.t(xe + 26, y0 + h / 2, "角", 18, "red", True); f.line(xe + 16, y0 + 10, xe + 6, y0 - 4, "red", 1.5); f.line(xe + 16, y0 + h - 10, xe + 6, y0 + h + 4, "red", 1.5); f.t(p.x0 + 230, 310, "欠陥の出やすい終わりが、角に来る", 18, "red", True)
    F.append(f)


def f09():
    f = Fig("smy09_size", 470, "サイズは必要な大きさにとどめ、薄いほうの板の厚さより大きくしないのが基本です。", "有効長さが同じ場合の比較です。必要な最小サイズは、採用する規準で確認します。")
    a, b = f.panels(["薄いほうの板の厚さ t と比べる", "S を2倍にすると、強さ2倍・量は4倍"], ["n", "o"], [0.82, 1.2])
    for i, (s, ok) in enumerate(((26, 1), (58, 0))):
        x = a.x0 + 88 + i * 190; y = 246; tee(f, x, y, s, 28, 80, 128, 34); ar(f, x - 14, x + 14, 102); f.t(x, 82, "t", 19, "navy", True)
        (f.check if ok else f.cross)(x - 44, 326, *((11,) if ok else (9,))); f.t(x + 14, 326, "S ≦ t" if ok else "S ＞ t", 19, "teald" if ok else "red", True); f.t(x, 358, "目安の範囲" if ok else "大きすぎる", 16, "slate")
    k = 14.5; y = 296
    for x, S, col in ((b.x0 + 50, 6, "navy"), (b.x0 + 226, 12, "navy")):
        f.poly([(x, y), (x + S * k, y), (x, y - S * k)], WELD, WC, 2); ar(f, x, x + S * k, y + 14); f.t(x + S * k / 2, y + 32, f"S ＝ {S} mm", 16.5, "slate")
        if S == 12: h = 6 * k; f.poly([(x, y - h), (x + h, y - h), (x + h, y)], "none", WC, 1.8, closed=False, dash="5 4"); f.line(x, y - h, x + h, y, WC, 1.8, "5 4")
    x = b.x0 + 226; h = 6 * k; [f.t(x + u * h, y - v * h, n, 18, WC, True) for u, v, n in ((0.32, 0.32, "1"), (0.68, 0.68, "2"), (1.32, 0.32, "3"), (0.32, 1.32, "4"))]
    f.t(b.x0 + 78, 270, "1", 18, WC, True); f.t(b.x0 + 93, 360, "強さ 1・量 1", 17.5, "navy", True); f.t(b.x0 + 314, 360, "強さ 2倍・量 4倍", 18.5, WC, True); f.t(b.x0 + 352, 116, "小さい三角形の", 16, "slate", a="l"); f.t(b.x0 + 352, 140, "4つ分", 18, WC, True, "l"); F.append(f)


def f10():
    f = Fig("smy10_kigou", 440, "三角の印が隅肉溶接、その横の数字がサイズを表します。", "両側に付ける場合の例です。片側だけに付けるときは、印も基線の片側だけに書きます。")
    a, b = f.panels(["図面の溶接記号", "実際の溶接"], ["n", "t"], [1.25, 1])
    x, y = a.x0 + 130, 306; f.rect(x - 96, y, 192, 24, STEEL, "navy", 2); f.rect(x - 11, y - 130, 22, 130, STEEL, "navy", 2)
    bx, by = x + 120, 186; L = 210; f.arrow(bx, by, x + 15, y - 5, "navy", 2.8, 13); f.line(bx, by, bx + L, by, "navy", 2.8); m = bx + 104; u = 32
    for d in (-1, 1): f.poly([(m - 18, by), (m - 18, by + d * u), (m + 18, by)], "#fdefe3", "navy", 2.8); f.t(m - 28, by + d * 19, "6", 22, "red", True, "r")
    f.t(m + 78, 118, "三角 ＝ 隅肉溶接", 17, WC, True); f.line(m + 34, 132, m + 4, by - 16, WC, 1.4); f.t(m - 52, 118, "数字 ＝ サイズ", 17, "red", True, "r"); f.line(m - 58, 130, m - 38, by - 28, "red", 1.4); f.t(bx + L - 2, by + 20, "基線", 17, "navy", True, "r"); f.t(x + 62, 214, "矢", 18, "navy", True); f.t(bx + 112, 268, "矢の先が、溶接する所", 16.5, "slate"); f.t(bx + 112, 294, "上下に印 ＝ 両側に付ける", 16.5, "slate")
    x, y = b.cx, 296; tee(f, x, y, 62, 40, 150, 180, 34); f.vdim(x + 108, y - 62, y, "6 mm", "red", 18, ext=x + 24); ar(f, x - 82, x - 20, y + 48, "red"); f.t(x - 92, y + 50, "6 mm", 18, "red", True, "r")
    for q in (-20, -82): f.line(x + q, y + 4, x + q, y + 54, "red", 1.1, op=0.7)
    F.append(f)


def f11():
    f = Fig("smy11_kensa", 420, "のどの断面を小さくする所や、割れの起点になる所を探します。", "ピットは、溶接の表面に開いた小さな穴です。左の2つと「割れ」は切り口、ほかは正面から見た図です。")
    P = f.panels(["アンダーカット", "のど厚不足", "長さ不足", "割れ", "ピット"], "rrrrr", gap=14, size=18); s = 74; y = 232

    def cor(p, weld=True):
        x = p.cx - 26; f.rect(x - 28, 96, 28, y - 96, STEEL, "navy", 2); f.rect(x - 50, y, 150, 26, STEEL, "navy", 2)
        if weld: f.poly([(x, y), (x + s, y), (x, y - s)], WELD, WC, 1.8)
        return x
    x = cor(P[0]); f.path(f"M {x + 1} {y - s - 14} Q {x - 13} {y - s - 8} {x + 1} {y - s + 1}", "red", 2.4, "white"); f.rect(x, y - s - 12, 3, 12, "white"); f.circle(x - 3, y - s - 7, 17, "none", "red", 2.2); f.t(x + 22, y - s - 20, "溝", 18, "red", True, "l")
    x = cor(P[1], False); f.path(f"M {x} {y} L {x + s} {y} Q {x + 16} {y - 16} {x} {y - s} Z", WC, 1.8, WELD); f.line(x, y - s, x + s, y, "slate", 1.8, "6 5"); f.line(x, y, x + 20, y - 20, "red", 4); f.t(x + 58, y - 96, "へこんで薄い", 16, "red", True)
    p = P[2]; x0, x1 = p.cx - 62, p.cx + 62; f.rect(x0, 112, 124, y - 112, STEEL, "navy", 2); f.rect(x0 - 16, y, 156, 26, STEEL, "navy", 2); bead(f, x0, x1 - 40, y, 18); f.rect(x1 - 38, y - 19, 36, 17, "none", "red", 2.2, dash="4 3"); f.t(x1 - 20, y - 38, "ない", 17, "red", True)
    x = cor(P[3]); f.poly([(x + 3, y - 3), (x + 12, y - 9), (x + 12, y - 18), (x + 22, y - 21), (x + 24, y - 31), (x + 35, y - 36)], "none", "red", 3.2, closed=False); f.t(x + 58, y - 70, "割れ", 17.5, "red", True); f.line(x + 50, y - 60, x + 26, y - 34, "red", 1.4)
    p = P[4]; x0, x1 = p.cx - 62, p.cx + 62; f.rect(x0, 112, 124, y - 112, STEEL, "navy", 2); f.rect(x0 - 16, y, 156, 26, STEEL, "navy", 2); bead(f, x0, x1, y, 26, ripple=False)
    for dx in (40, 66, 88): f.circle(x0 + dx, y - 13 + (3 if dx == 66 else -2), 4, "#5b2c0c", None)
    f.t(p.cx, y - 56, "小さな穴", 16.5, "red", True); f.line(p.cx - 2, y - 46, x0 + 66, y - 18, "red", 1.4)
    for p, (u, v) in zip(P, (("板が溶けて", "溝になる"), ("表面が", "へこんでいる"), ("端まで", "届いていない"), ("金属の中や", "表面に入る"), ("表面に", "穴が開く"))): f.t(p.cx, 284, u, 16, "slate"); f.t(p.cx, 307, v, 16, "slate")
    F.append(f)


def f12():
    f = Fig("smy12_machigai", 456, "サイズ・長さ・本数を、式に入れる前に1つずつ確かめます。", "S ＝ 6 mm、溶接長さ 150 mm、両側に溶接した例（例題1と同じ条件）です。")
    a, b, c = f.panels(["サイズ＝のど厚とする", "2S を引き忘れる", "両側なのに片側で計算"], "rrr", size=19)
    x, y, s = a.cx - 40, 178, 84; f.rect(x - 24, 84, 24, y - 84, STEEL, "navy", 2); f.rect(x - 54, y, 190, 20, STEEL, "navy", 2); f.poly([(x, y), (x + s, y), (x, y - s)], WELD, WC, 1.8); f.line(x, y, x + s / 2, y - s / 2, "red", 4); f.vdim(x - 34, y - s, y, "S", side="l", ext=x - 2, size=17); f.t(x + 62, 112, "のど厚", 17, "red", True, "l"); f.line(x + 60, 120, x + s / 2, y - s / 2, "red", 1.4)
    k = 1.44; x0 = b.cx - 75 * k; x1 = x0 + 150 * k; f.rect(x0, 84, 150 * k, 84, STEEL, "navy", 2); f.rect(x0 - 22, 168, 150 * k + 44, 20, STEEL, "navy", 2); bead(f, x0, x1, 168, 18, pale=16); [f.circle(q, 159, 15, "none", "red", 2.4) for q in (x0 + 7, x1 - 7)]; f.t(b.cx, 118, "両端は数えない", 17, "red", True)
    x = c.cx; tee(f, x, 178, 32, 22, 92, 94, 20); f.t(x - 62, 126, "1本", 17.5, WC, True); f.t(x + 62, 126, "2本目", 17.5, "red", True); f.circle(x + 24, 166, 24, "none", "red", 2.4)
    for p, ng, ok, w in ((a, "のど厚 6 mm", "0.7×6 ＝ 4.2 mm", "強さを大きく見すぎる"), (b, "有効長さ 150 mm", "150−12 ＝ 138 mm", "強さを大きく見すぎる"), (c, "4.2×138 ＝ 約580 mm^2", "2本で 約1,159 mm^2", "強さを半分に見てしまう")):
        f.rect(p.x0 + 6, 216, p.w - 12, 52, "#fdf1ee", None); f.rect(p.x0 + 6, 278, p.w - 12, 52, "#e9f6f2", None); f.cross(p.x0 + 28, 242, 7.5); f.check(p.x0 + 28, 304, 9.5); f.t(p.x0 + 48, 242, ng, 18.5, "red", True, "l", maxw=p.w - 60); f.t(p.x0 + 48, 304, ok, 18.5, "teald", True, "l", maxw=p.w - 60); f.t(p.cx, 350, "間違えると、" + w, 15.5, "slate", maxw=p.w - 6)
    F.append(f)


def f13():
    f = Fig("smy13_mondai", 330); a, b = f.panels(["練習問題：正面から見た図", "横から見た図"], ["o", "o"], [1.35, 1], bottom=322); y = 218
    k = 2.3; x = a.cx - 20; f.rect(x - 60 * k, 100, 120 * k, y - 100, STEEL, "navy", 2); f.rect(x - 60 * k - 44, y, 120 * k + 88, 24, STEEL, "navy", 2); bead(f, x - 60 * k, x + 60 * k, y, 14); f.arrow(x + 60 * k + 30, 184, x + 60 * k + 30, 112, "orange", 5); f.t(x + 60 * k + 44, 144, "引く力", 17, WC, True, "l"); f.dim(x - 60 * k, x + 60 * k, y + 44, "溶接長さ 120 mm", ext=y + 26, size=17)
    f.t(a.cx, 302, "長期に、何 kN まで許容できるか", 18.5, "navy", True)
    x = b.cx - 14; tee(f, x, y, 34, 26, 120, y - 100); f.t(x + 82, 150, "S ＝ 5 mm", 18, WC, True); f.line(x + 66, 162, x + 28, y - 18, WC, 1.5); f.t(b.cx, 276, "両側に隅肉溶接、F ＝ 235", 17, "navy", True); f.t(b.cx, 302, "（長期の許容応力度 90 N/mm^2）", 16, "slate"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
