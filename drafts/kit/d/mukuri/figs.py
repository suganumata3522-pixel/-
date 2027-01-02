# -*- coding: utf-8 -*-
"""むくりとは — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *; from ks import *
F = []
WC, UP, DN, BF = "#b24d0c", "#0b7f6b", "#c0392b", "#cfdcec"
L, EI = 12000.0, 205000 * 478e6
dl = lambda w, l=L: 5 * w * l ** 4 / (384 * EI)      # mm（w は kN/m ＝ N/mm）
D1, D2, D0 = dl(9.9), dl(5.4), dl(.9); AC = 25.0


class Fig(Fig):
    """数式の記号の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("×", "\\,×\\,").replace("=", "\\,=\\,").replace("≒", "\\,≒\\,").replace("÷", "\\,÷\\,"), *a, **k)


def arc(x0, x1, y, a, n=40, t0=0.0, t1=1.0): return [(x0 + (x1 - x0) * t, y - a * 4 * t * (1 - t)) for t in (t0 + (t1 - t0) * i / n for i in range(n + 1))]


def bow(f, x0, x1, y, a, h=22, fill=BF, c="navy", tf=4, sw=2):
    """反った梁。y=両端の上面、a=中央の上がり（マイナスは下がり）"""
    up, lo = arc(x0, x1, y, a), arc(x0, x1, y + h, a); f.poly(up + lo[::-1], fill, c, sw)
    for d in (tf, h - tf): f.curve(arc(x0, x1, y + d, a), c, 1.3)


def sup(f, x0, x1, y):
    for x in (x0, x1): f.poly([(x, y), (x - 11, y + 18), (x + 11, y + 18)], "white", "green", 2.4)


def udl(f, x0, x1, y, a, h=24, n=9):
    for i in range(n): t = i / (n - 1); x = x0 + (x1 - x0) * t; yy = y - a * 4 * t * (1 - t) - 3; f.arrow(x, yy - h, x, yy, "orange", 2.8, 8)


def f01():
    f = Fig("mkr01_toha", 500, "先に上へ反らせておくと、荷重がかかったときに、ほぼ水平になります。", "むくりは、荷重で下がる分を見込んで付けます。曲がりは、大きく描いています。")
    a, b = f.panels(["むくりがない梁", "むくりがある梁"], ["r", "t"])
    for p, u, v, c1, c2, s1, s2 in ((a, 0, -34, "slate", DN, "まっすぐ", "下がって見える"), (b, 34, 0, UP, UP, "上へ反らせておく", "ほぼ水平になる")):
        x0, x1 = p.x0 + 44, p.x1 - 44; y = 158
        f.t(p.x0 + 18, 92, "荷重をかける前", 16.5, "slate", a="l"); bow(f, x0, x1, y, u); sup(f, x0, x1, y + 22); f.line(x0, y, x1, y, "slate", 1.3, "5 4"); f.t(p.cx, y + 56, s1, 17.5, c1, True)
        y = 310; f.t(p.x0 + 18, 250, "かけた後", 16.5, "slate", a="l"); bow(f, x0, x1, y, v); sup(f, x0, x1, y + 22); f.line(x0, y, x1, y, "slate", 1.3, "5 4"); udl(f, x0, x1, y, v); f.t(p.cx, 388, s2, 18, c2, True)
    F.append(f)


def f02():
    f = Fig("mkr02_kotoba", 430, "むくりは真ん中が高い曲がり、たわみは真ん中が低い曲がりです。", "屋根では、ふくらんだ形をむくり屋根、へこんだ形をそり屋根といいます。")
    a, b, c = f.panels(["むくり（起り）", "たわみ", "屋根の形の呼び名"], ["t", "r", "n"]); y = 196
    for p, u, s, col in ((a, 36, "真ん中が上がる", UP), (b, -36, "真ん中が下がる", DN)):
        x0, x1 = p.x0 + 36, p.x1 - 36; f.line(x0, y, x1, y, "slate", 1.3, "5 4"); bow(f, x0, x1, y, u); sup(f, x0, x1, y + 22); f.arrow(p.cx, y + (-46 if u > 0 else 66), p.cx, y + (-74 if u > 0 else 94), col, 4.6, 13); f.t(p.cx, 316, s, 18, col, True)
    f.t(a.cx, 104, "前もって付けておく", 16.5, "slate"); f.t(b.cx, 104, "荷重がかかって起きる", 16.5, "slate")
    for cx, k, s, col in ((c.x0 + 78, 1, "むくり屋根", UP), (c.x1 - 78, -1, "そり屋根", "navy")):
        w, y0, yt = 62, 236, 164; n = 20; prof = [(cx + sg * w * (1 - i / n), y0 - (y0 - yt) * ((1 - (1 - i / n) ** 2) if k > 0 else (i / n) ** 1.9)) for sg, rng in ((-1, range(n + 1)), (1, range(n, -1, -1))) for i in rng]
        f.rect(cx - 42, y0, 84, 44, "#eef2f6", "navy", 2); f.poly(prof, "#c9d5e2", col, 2.6); f.t(cx, 316, s, 17, col, True)
    F.append(f)


def f03():
    f = Fig("mkr03_naze", 460, "強さが足りていても、下がりが目立つと、使いにくくなります。", "長い梁ほど、起こりやすい困りごとです。曲がりは、大きく描いています。")
    a, b, c = f.panels(["床がへこむ", "屋根に水がたまる", "下の戸や窓に当たる"], ["r", "r", "r"]); y = 214
    x0, x1 = a.x0 + 26, a.x1 - 26; bow(f, x0, x1, y, -30, 24); sup(f, x0, x1, y + 24); f.line(x0, y, x1, y, "slate", 1.4, "5 4"); f.circle(a.cx, y + 30 - 10, 9, "#e6a15c", "navy", 1.8); [f.arrow(a.cx + s * 84, y + 2, a.cx + s * 26, y + 16, "orange", 2.8, 8) for s in (-1, 1)]; person(f, x0 + 34, y + 9, 84); f.t(a.cx, 352, "物が真ん中へ転がる", 17, "red", True)
    x0, x1 = b.x0 + 26, b.x1 - 26; arcp = arc(x0, x1, y, -30); lv = y + 12; pond = [q for q in arcp if q[1] > lv]; f.poly(pond, WATER, None); bow(f, x0, x1, y, -30, 24); sup(f, x0, x1, y + 24); f.line(pond[0][0], lv, pond[-1][0], lv, "#1f6fb2", 2.4); [f.line(xx, 112 + k, xx - 7, 134 + k, "#1f6fb2", 2) for xx, k in ((b.cx - 84, 6), (b.cx - 42, 0), (b.cx, 8), (b.cx + 42, 0), (b.cx + 84, 6))]; f.t(b.cx, 352, "水の重さで、さらに下がる", 17, "red", True)
    x0, x1 = c.x0 + 26, c.x1 - 26; y = 146; bow(f, x0, x1, y, -24, 24); [f.rect(x - 9, y + 24, 18, 166, COLF, "navy", 1.8) for x in (x0 + 2, x1 - 2)]; yt = y + 24 + 20; f.rect(c.cx - 74, yt, 148, 336 - yt, "#f4ead6", "navy", 2.2); f.line(c.cx, yt, c.cx, 336, "navy", 2); f.rect(c.cx - 64, yt + 12, 54, 112, GLASS, "navy", 1.4); f.rect(c.cx + 10, yt + 12, 54, 112, GLASS, "navy", 1.4); f.line(c.x0 + 14, 336, c.x1 - 14, 336, "slate", 2.2); f.cross(c.cx, yt - 4, 11); f.t(c.cx, 358, "戸が動かなくなる", 17, "red", True); F.append(f)


def f04():
    f = Fig("mkr04_span", 480, "梁が 1.5 倍長くなると、たわみは約 5 倍になります。", "H-500×200×10×16 の梁に、1 m あたり 9.9 kN の重さがかかるときの、真ん中の下がりです。")
    f.panels("梁の長さと、たわみ（同じ梁・同じ重さ）", ["n"], divider=False); x0, yb, sc = 190, 348, 4.4; [(f.line(x0 - 30, yb - v * sc, 800, yb - v * sc, "#d5dde6", 1.2), f.t(x0 - 40, yb - v * sc, f"{v}", 15.5, "slate", a="r")) for v in (20, 40)]; f.line(x0 - 30, yb, 800, yb, "navy", 2.2)
    for i, l in enumerate((8, 10, 12, 14)):
        x = x0 + 60 + i * 150; v = dl(9.9, l * 1000); h = v * sc; f.path(f"M {x - 42} {yb} L {x - 42} {yb - h + 4} Q {x - 42} {yb - h} {x - 38} {yb - h} L {x + 38} {yb - h} Q {x + 42} {yb - h} {x + 42} {yb - h + 4} L {x + 42} {yb} Z", "none", 0, "#3b78b8" if l != 12 else "#1b4f8a"); f.t(x, yb - h - 16, f"{v:.0f} mm", 19, "navy", True); f.t(x, yb + 22, f"{l} m", 18, "navy", True)
    f.t(96, yb + 22, "梁の長さ", 16.5, "slate"); f.t(96, 126, "たわみ(mm)", 16.5, "slate"); xa, xb = x0 + 60, x0 + 360; yy = 146; f.curve([(xa, yb - dl(9.9, 8000) * sc - 34), (xa, yy), (xb - 20, yy)], "orange", 3); f.arrow(xb - 30, yy, xb - 2, yy, "orange", 3, 11); f.line(xb, yy, xb, yb - dl(9.9) * sc - 32, "orange", 3); f.t((xa + xb) / 2, yy - 16, "長さ 1.5 倍で、約 5 倍", 18, WC, True); F.append(f)


def f05():
    f = Fig("mkr05_rei", 520, "重さを、床を打つときと、使うときの2つに分けて考えます。", "小梁の例です。たわみの確認に使う人や物の重さは 0.8 kN/m² です（事務室、施行令第85条）。")
    a, b = f.panels(["床を上から見た図", "梁にかかる重さ"], ["n", "t"], [1, 1.15]); X0, X1, y0, y1 = a.x0 + 74, a.x1 - 42, 108, 372; n = 3; dx = (X1 - X0) / n; f.rect(X0 + dx * .5, y0, dx, y1 - y0, "#fbd9b0", None); xs = X0 + dx
    [f.line(X0 + dx * i, y0, X0 + dx * i, y1, "#0b8a74" if 0 < i < n else "#1f6fb2", 5 if 0 < i < n else 8) for i in range(n + 1)]; [f.line(X0, y, X1, y, "#1f6fb2", 8) for y in (y0, y1)]; [f.rect(x - 10, y - 10, 20, 20, "navy", None) for x in (X0, X1) for y in (y0, y1)]
    f.vdim(X0 - 24, y0, y1, "12 m", "navy", 17, "l"); [f.dim(X0 + dx * i, X0 + dx * (i + 1), 398, "3 m", "navy", 16.5) for i in range(n)]; f.t(a.cx + 16, 424, "小梁1本が受ける幅は 3 m", 16.5, WC, True)
    x0, x1 = b.x0 + 46, b.x1 - 46; s = 2.9; y = 232
    for k, (w, t1, t2, fill, c, yy) in enumerate(((9.9, "床のコンクリートと、梁の重さ", "9.9 kN/m", "#f6d2b4", WC, 180), (5.4, "仕上げと、人や物の重さ", "5.4 kN/m", "#fbeedd", "#a0722a", 314))):
        h = w * 3.6; f.rect(x0, yy - h, x1 - x0, h - 4, fill, c, 1.8); [f.arrow(x0 + 14 + (x1 - x0 - 28) * i / 8, yy - h + 4, x0 + 14 + (x1 - x0 - 28) * i / 8, yy - 4, c, 2.4, 7) for i in range(9)]; f.rect(x0, yy, x1 - x0, 16, BF, "navy", 2); sup(f, x0, x1, yy + 16); f.t(b.cx, yy - h - 18, t1, 17, c, True); f.t(b.cx, yy + 32, t2, 19, c, True)
    f.t(b.cx, 388, "H-500×200×10×16、長さ 12 m", 17, "navy", True); f.t(b.cx, 414, "I = 47,800 cm⁴、E = 205,000 N/mm²", 16.5, "slate"); F.append(f)


def f06():
    f = Fig("mkr06_kazoe", 470, "むくりは、床のコンクリートと梁の重さで下がる分だけ付けます。", "仕上げや人の重さの分まで付けると、ふだんは上へ反ったままになります。")
    f.panels("梁の真ん中が下がる量（mm）", ["n"], divider=False); x0, s = 210, 14.2; X = lambda v: x0 + v * s
    [(f.line(X(v), 112, X(v), 360, "#dde4eb", 1.2), f.t(X(v), 373, str(v), 15, "slate")) for v in (0, 10, 20, 30, 40)]
    f.t(x0 - 16, 142, "下がる量", 17.5, "navy", True, "r"); f.rect(X(0), 118, D1 * s - 2, 48, "#b9521c", None, rx=2); f.rect(X(D1), 118, D2 * s, 48, "#e0a871", None, rx=2); f.t(X(D1 / 2), 142, f"{D1:.1f}", 20, "white", True); f.t(X(D1 + D2 / 2), 142, f"{D2:.1f}", 20, "navy", True); f.t(X(D1 / 2), 96, "床のコンクリートと梁", 16.5, WC, True); f.t(X(D1 + D2 / 2), 96, "仕上げ・人・物", 16.5, "#8a5a1e", True); f.t(X(D1 + D2) + 10, 142, f"計 {D1 + D2:.1f}", 18.5, "navy", True, "l")
    f.t(x0 - 16, 236, "むくり", 17.5, UP, True, "r"); f.rect(X(0), 212, AC * s, 48, "#2f9e88", None, rx=2); f.t(X(AC / 2), 236, "25（上向き）", 19, "white", True); f.line(X(AC), 170, X(AC), 312, "slate", 1.6, "5 4")
    f.t(x0 - 16, 326, "残る下がり", 17.5, "navy", True, "r"); f.rect(X(AC), 302, (D1 + D2 - AC) * s, 48, "#3b78b8", None, rx=2); f.t(X(AC + (D1 + D2 - AC) / 2), 326, f"{D1 + D2 - AC:.1f}", 20, "white", True); f.line(X(D1 + D2), 170, X(D1 + D2), 298, "slate", 1.6, "5 4"); F.append(f)


def f07():
    f = Fig("mkr07_kotei", 470, "床のコンクリートを打つと、梁はほぼ水平になります。", "数字は、両端を 0 としたときの、真ん中の高さです。曲がりは、大きく描いています。")
    ps = f.panels(["① 工場", "② 建てたとき", "③ 床を打った後", "④ 使うとき"], ["t", "n", "n", "o"], size=20, gap=14); v = (AC, AC - D0, AC - D1, AC - D1 - D2); y = 214; s = 1.35
    for i, (p, q) in enumerate(zip(ps, v)):
        x0, x1 = p.x0 + 24, p.x1 - 24; f.line(x0 - 8, y, x1 + 8, y, "slate", 1.3, "5 4")
        if i >= 2: a2 = q * s; f.poly(arc(x0, x1, y, a2) + [(x1, y - 20), (x0, y - 20)], "#e9e4d8", None); f.line(x0, y - 20, x1, y - 20, "#8d8570", 2) if i == 2 else f.curve(arc(x0, x1, y - 20, (q - v[2]) * s), "#8d8570", 2); f.poly(arc(x0, x1, y, a2) + (arc(x0, x1, y - 20, (q - v[2]) * s)[::-1] if i == 3 else [(x1, y - 20), (x0, y - 20)]), "#e9e4d8", "#8d8570", 1.4)
        bow(f, x0, x1, y, q * s, 18); sup(f, x0, x1, y + 18) if i else None
        if i == 3: [f.arrow(x0 + (x1 - x0) * t, y - 66, x0 + (x1 - x0) * t, y - 26, "orange", 3, 9) for t in (.1, .36, .64, .9)]
        f.t(p.cx, 306, f"{'+' if q > 0 else '−'}{abs(q):.0f} mm", 23, UP if q > 5 else ("navy" if q > -5 else DN), True); f.t(p.cx, 344, ("寝かせて測った値", "自分の重さで少し下がる", "ほぼ水平", "人や物で少し下がる")[i], 15.5 if i in (1, 3) else 16.5, "slate")
    f.t(ps[2].cx, 128, "コンクリート", 15.5, "#7a6d45", True); f.leader(ps[2].cx, 139, ps[2].cx, y - 12, "#7a6d45"); F.append(f)


def f08():
    f = Fig("mkr08_katachi", 470, "むくりは、端で 0、真ん中で最大の、なめらかな曲線にします。", "a は真ん中のむくり、L は梁の長さ、x は端からの長さです。曲がりは、大きく描いています。")
    f.panels("長さ 12 m の梁に、25 mm のむくりを付ける例", ["n"], divider=False); x0, x1, y, A = 110, 830, 246, 100; f.line(x0, y, x1, y, "slate", 1.6, "5 4"); bow(f, x0, x1, y, A, 24); sup(f, x0, x1, y + 24)
    for i, v in enumerate((0, 18.75, 25, 18.75, 0)):
        x = x0 + (x1 - x0) * i / 4; t = i / 4; yt = y - A * 4 * t * (1 - t)
        if 0 < i < 4: f.arrow(x, y, x, yt + 2, UP, 3.4, 10); f.t(x, yt - 20, f"{v:.0f} mm", 19, UP, True)
        else: f.t(x, yt - 22, "0", 19, UP, True)
        f.t(x, y + 62, ("端", "3 m", "6 m（真ん中）", "9 m", "端")[i], 17, "navy", i == 2)
    f.eq(470, 352, r"y = \frac{4 a x (L - x)}{L^2}", 23, "navy"); F.append(f)


def f09():
    f = Fig("mkr09_tsukuri", 480, "鉄骨のむくりは、押す・温める・切る、のどれかで付けます。", "どれも工場で行います。どの方法を使うかは、梁の大きさと、工場の設備で決めます。")
    a, b, c = f.panels(["① 機械で押す", "② 片側を温める", "③ 曲線に切って組む"], ["n", "o", "t"]); y = 196
    x0, x1 = a.x0 + 30, a.x1 - 30; bow(f, x0, x1, y, 26, 34, tf=6); f.arrow(a.cx, y + 92, a.cx, y + 14, "orange", 7, 18); [f.arrow(x, y - 62, x, y - 6, "orange", 6, 16) for x in (x0 + 8, x1 - 8)]; f.t(a.cx, 306, "真ん中を押し上げる", 17, WC, True); f.t(a.cx, 350, "常温のまま、ゆっくり曲げる", 16.5, "navy")
    x0, x1 = b.x0 + 30, b.x1 - 30; bow(f, x0, x1, y, 26, 34, tf=6)
    for t in (.3, .5, .7): X = x0 + (x1 - x0) * t; Y = y - 26 * 4 * t * (1 - t) + 34; f.poly([(X - 11, Y), (X + 11, Y), (X, Y - 24)], "#e8622a", "red", 1.6); [f.line(X + d, Y + 22, X + d * .6, Y + 8, "red", 2.4) for d in (-7, 0, 7)]
    f.t(b.cx, 104, "上のフランジは温めない", 16, "slate"); f.t(b.cx, 268, "下側を、点々と温める", 17, "red", True); f.arrow(b.cx - 78, 300, b.cx - 18, 300, "red", 4, 12); f.arrow(b.cx + 78, 300, b.cx + 18, 300, "red", 4, 12); f.t(b.cx, 350, "冷えるときに、下側が縮む", 16.5, "navy")
    x0, x1 = c.x0 + 30, c.x1 - 30; f.poly(arc(x0, x1, 180, 24) + arc(x0, x1, 226, 24)[::-1], "#d5e0ea", "navy", 2); f.curve(arc(x0, x1, 168, 24), "#1f6fb2", 7); f.curve(arc(x0, x1, 238, 24), "#1f6fb2", 7); f.t(c.cx, 104, "フランジ", 17, "#1f6fb2", True); f.leader(c.cx, 115, c.cx, 140, "#1f6fb2"); f.t(c.cx, 180, "ウェブ", 17, "navy", True); f.t(c.cx, 276, "ウェブの板を曲線に切る", 17, "teald", True); f.t(c.cx, 350, "組み立てるH形鋼で使う", 16.5, "navy"); F.append(f)


def f10():
    f = Fig("mkr10_tsugite", 450, "とても長い梁やトラスは、つなぐ所で少しずつ角度をつけます。", "折れ線でも、つなぐ所が多ければ、なめらかな曲線に近づきます。曲がりは、大きく描いています。")
    a, b = f.panels(["継手で角度をつける", "トラスの節点を上げる"], ["n", "n"]); x0, x1, y, A, h = a.x0 + 34, a.x1 - 34, 232, 46, 34; X = [x0, x0 + (x1 - x0) * .32, x0 + (x1 - x0) * .68, x1]; Y = [y, y - A, y - A, y]; f.line(x0, y, x1, y, "slate", 1.4, "5 4")
    for i in range(3): f.poly([(X[i], Y[i]), (X[i + 1], Y[i + 1]), (X[i + 1], Y[i + 1] + h), (X[i], Y[i] + h)], BF, "navy", 2)
    for i in (1, 2): f.rect(X[i] - 20, Y[i] + 6, 40, h - 12, "#cfe0f3", "blue", 1.8); bolts(f, [X[i] - 10, X[i] + 10], [Y[i] + 12, Y[i] + 22], 3.4, "dot"); f.leader(a.cx + (X[i] - a.cx) * .55, 126, X[i], Y[i] + 2, "blue")
    sup(f, x0, x1, y + h); f.t(a.cx, 114, "継手（3つに分けた梁）", 17.5, "blue", True); f.t(a.cx, 334, "運ぶ長さに分けた、ひとつずつは直線", 16.5, "navy")
    n = 6; x0, x1 = b.x0 + 34, b.x1 - 34; A = 42; up = lambda i: 4 * (i / n) * (1 - i / n) * A; B = [(x0 + (x1 - x0) * i / n, 258 - up(i)) for i in range(n + 1)]; T = [(x0 + (x1 - x0) * i / n, 186 - up(i)) for i in range(n + 1)]; f.line(x0, 258, x1, 258, "slate", 1.4, "5 4")
    for i in range(n): f.line(*B[i], *B[i + 1], "navy", 5); f.line(*T[i], *T[i + 1], "navy", 5); f.line(*(T[i] if i < n / 2 else B[i]), *(B[i + 1] if i < n / 2 else T[i + 1]), "#1f6fb2", 3.2)
    for i in range(n + 1): f.line(*T[i], *B[i], "#1f6fb2", 3.2); f.circle(*B[i], 4.5, "white", "navy", 2); f.circle(*T[i], 4.5, "white", "navy", 2)
    sup(f, x0, x1, 263); f.arrow(b.cx, 316, b.cx, 226, UP, 4, 12); f.t(b.cx + 14, 302, "節点を上げる", 17, UP, True, "l"); f.t(b.cx, 334, "部材の長さを、少しずつ変えてつくる", 16.5, "navy"); F.append(f)


def f11():
    f = Fig("mkr11_ookisugi", 480, "むくりが大きすぎると、真ん中の床が薄くなります。", "床の上の面を水平に仕上げた場合です。曲がりは、大きく描いています。")
    a, b = f.panels(["ちょうどよいむくり", "大きすぎるむくり"], ["t", "r"]); y, top = 236, 176
    for p, u in ((a, 0), (b, 44)):
        x0, x1 = p.x0 + 34, p.x1 - 34; f.poly([(x0, top), (x1, top)] + arc(x0, x1, y, u)[::-1], "#e9e4d8", "#8d8570", 1.8)
        for t in ((.06, .36, .64, .94) if u == 0 else (.06, .28, .5, .72, .94)): X = x0 + (x1 - x0) * t; Y = y - u * 4 * t * (1 - t); f.rect(X - 3.5, Y - 30, 7, 30, "#9fb0c2", "navy", 1.3); f.rect(X - 8, Y - 36, 16, 7, "#9fb0c2", "navy", 1.3)
        bow(f, x0, x1, y, u, 26, tf=5); sup(f, x0, x1, y + 26); f.line(x0 - 8, top, x1 + 8, top, "slate", 2)
    f.t(a.cx, 112, "床の厚さが、どこでも同じ", 17.5, "teald", True); wa = a.w - 68; f.vdim(a.x0 + 34 + wa * .15, top, y, "厚さ", "navy", 16.5, "r"); f.vdim(a.x0 + 34 + wa * .73, top, y, "同じ", "navy", 16.5, "r")
    f.t(b.cx, 112, "ピン（スタッド）の頭が出そう", 17, "red", True); f.leader(b.cx, 123, b.cx, 160, "red"); f.t(b.cx, 336, "真ん中が薄い", 18, "red", True); f.t(a.cx, 336, "ほぼ水平", 18, "teald", True); f.t(a.cx, 366, "計算より少し小さめに付ける", 16.5, "navy"); f.t(b.cx, 366, "厚さと、鉄筋のかぶりが足りなくなる", 16.5, "navy"); F.append(f)


def f12():
    f = Fig("mkr12_rc_moku", 470, "鉄筋コンクリートでは型枠に、木造では木の向きで、むくりを付けます。", "右は、あらかじめ力をかけておくコンクリートの梁です。曲がりは、大きく描いています。")
    a, b, c = f.panels(["鉄筋コンクリート", "木造", "プレストレスト"], ["n", "o", "t"]); y = 168
    x0, x1 = a.x0 + 24, a.x1 - 24; f.poly(arc(x0, x1, y, 22) + arc(x0, x1, y + 42, 22)[::-1], "#e9e4d8", "#8d8570", 2); f.curve(arc(x0, x1, y + 47, 22), "#c48a4a", 8); xs = [x0 + (x1 - x0) * t for t in (.08, .36, .64, .92)]
    for X in xs: t = (X - x0) / (x1 - x0); Y = y + 52 - 22 * 4 * t * (1 - t); f.line(X, Y, X, 304, "slate", 5); f.rect(X - 12, 304, 24, 6, "slate", None); f.rect(X - 12, Y - 2, 24, 5, "slate", None)
    f.line(a.x0 + 12, 311, a.x1 - 12, 311, "slate", 2); f.t(a.cx, 104, "型枠の真ん中を高くする", 16.5, WC, True); f.leader(a.cx + 40, 115, a.cx + 52, y + 26, WC); f.t(a.cx, 344, "支えの高さで調節する", 16.5, "navy")
    x0, x1 = b.x0 + 24, b.x1 - 24; up, lo = arc(x0, x1, y + 20, 26), arc(x0, x1, y + 72, 26); f.poly(up + lo[::-1], WOOD, "#8a5a1e", 2); [f.curve(arc(x0 + 2, x1 - 2, y + 20 + d, 26), "#b98a4c", 1.5) for d in (13, 26, 39)]; sup(f, x0 + 6, x1 - 6, y + 72); f.t(b.cx, 112, "背（せ）：ふくらんだ側", 16.5, UP, True); f.leader(b.cx, 123, b.cx, y - 4, UP); f.t(b.cx, 268, "腹（はら）：へこんだ側", 16.5, "#8a5a1e", True); f.leader(b.cx, 257, b.cx, y + 44, "#8a5a1e"); f.t(b.cx, 344, "曲がりのある木は、背を上に使う", 16.5, "navy")
    x0, x1 = c.x0 + 40, c.x1 - 40; f.poly(arc(x0, x1, y + 20, 20) + arc(x0, x1, y + 82, 20)[::-1], "#e9e4d8", "#8d8570", 2); cab = [(x0 + (x1 - x0) * t, y + 42 - 20 * 4 * t * (1 - t) + 26 * 4 * t * (1 - t)) for t in (i / 30 for i in range(31))]; f.curve(cab, "red", 3.4); [f.rect(x - 5, y + 30, 10, 24, "slate", None) for x in (x0, x1)]; f.arrow(x0 - 36, y + 42, x0 - 8, y + 42, "orange", 4.4, 12); f.arrow(x1 + 36, y + 42, x1 + 8, y + 42, "orange", 4.4, 12); sup(f, x0 + 8, x1 - 8, y + 82); f.t(c.cx, 112, "鋼線で両側から押す", 16.5, WC, True); f.arrow(c.cx, 302, c.cx, 262, UP, 4.4, 12); f.t(c.cx, 344, "押す力で、自然に上へ反る", 16.5, "navy"); F.append(f)


def f13():
    f = Fig("mkr13_mondai", 410, None); a, b = f.panels(["問1　むくりを付けた梁はどれ？", "問2　むくりは何 mm にする？"], ["o", "o"], [1, 1.1])
    for s, u, y in (("ア", -26, 110), ("イ", 0, 208), ("ウ", 26, 318)): x0, x1 = a.x0 + 92, a.x1 - 52; f.line(x0, y, x1, y, "slate", 1.3, "5 4"); bow(f, x0, x1, y, u, 18); sup(f, x0, x1, y + 18); f.t(a.x0 + 44, y + 12, s, 23, "red", True)
    x0, x1, y = b.x0 + 56, b.x1 - 56, 262; bow(f, x0, x1, y, 0, 24); sup(f, x0, x1, y + 24); f.dim(x0, x1, 326, "10 m", "navy", 17)
    for (w, yy, t, c) in ((1, 224, "床のコンクリートと梁：16 mm 下がる", WC), (2, 148, "仕上げ・人・物：9 mm 下がる", "#8a5a1e")): [f.arrow(x0 + (x1 - x0) * i / 8, yy - 20, x0 + (x1 - x0) * i / 8, yy + 24, c, 2.6, 8) for i in range(9)]; f.t(b.cx, yy - 38, t, 17, c, True)
    f.t(b.cx, 366, "5 mm きざみで、少し小さめに決める", 16.5, "navy", True); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
