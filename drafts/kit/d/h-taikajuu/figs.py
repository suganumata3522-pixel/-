# -*- coding: utf-8 -*-
"""H鋼の耐荷重の計算 — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..")); sys.path.insert(0, HERE)
from kf import *; from kb import *; from ks import *
import calc as K
F = []
WC, UP, DN, BF = "#b24d0c", "#0b7f6b", "#c0392b", "#cfdcec"
BAR, BARD, BARL = "#3b78b8", "#1b4f8a", "#b9cde4"
S2 = (200, 100, 5.5, 8)


class Fig(Fig):
    """数式の記号の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("×", "\\,×\\,").replace("=", "\\,=\\,").replace("≒", "\\,≒\\,").replace("÷", "\\,÷\\,"), *a, **k)


def sup(f, x0, x1, y):
    for x in (x0, x1): f.poly([(x, y), (x - 11, y + 18), (x + 11, y + 18)], "white", "green", 2.4)


def hbeam(f, x0, x1, y, h=24, fill=BF, c="navy", tf=4): f.rect(x0, y, x1 - x0, h, fill, c, 2); [f.line(x0, y + d, x1, y + d, c, 1.3) for d in (tf, h - tf)]
def arc(x0, x1, y, a, n=40): return [(x0 + (x1 - x0) * i / n, y - a * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]
def bow(f, x0, x1, y, a, h=22, tf=4): f.poly(arc(x0, x1, y, a) + arc(x0, x1, y + h, a)[::-1], BF, "navy", 2); [f.curve(arc(x0, x1, y + d, a), "navy", 1.3) for d in (tf, h - tf)]
def arrows(f, x0, x1, y, n=7, L=30, c="orange", w=3.2): [f.arrow(x0 + (x1 - x0) * i / (n - 1), y - L, x0 + (x1 - x0) * i / (n - 1), y - 4, c, w, 9) for i in range(n)]
def vbar(f, x, yb, w, h, c): f.path(f"M {x - w / 2} {yb} L {x - w / 2} {yb - h + 4} Q {x - w / 2} {yb - h} {x - w / 2 + 4} {yb - h} L {x + w / 2 - 4} {yb - h} Q {x + w / 2} {yb - h} {x + w / 2} {yb - h + 4} L {x + w / 2} {yb} Z", "none", 0, c)
def hbar(f, x, y, w, h, c): f.path(f"M {x} {y - h / 2} L {x + w - 4} {y - h / 2} Q {x + w} {y - h / 2} {x + w} {y - h / 2 + 4} L {x + w} {y + h / 2 - 4} Q {x + w} {y + h / 2} {x + w - 4} {y + h / 2} L {x} {y + h / 2} Z", "none", 0, c)


def f01():
    f = Fig("hth01_mittsu", 480, "3つを計算して、いちばん小さい値が、その梁の耐荷重になります。", "壊れ方と下がり方は、大きく描いています。")
    a, b, c = f.panels(["① 曲げ", "② せん断", "③ たわみ"], ["r", "r", "r"]); y = 176
    x0, x1 = a.x0 + 30, a.x1 - 30; h = 26; m = a.cx; f.poly([(x0, y), (m, y + 26), (m, y + 26 + h - 12), (m - 9, y + 26 + h - 2), (x0, y + h)], BF, "navy", 2); f.poly([(x1, y), (m, y + 26), (m, y + 26 + h - 12), (m + 9, y + 26 + h - 2), (x1, y + h)], BF, "navy", 2); f.line(m, y + 27, m, y + 40, "red", 3); sup(f, x0, x1, y + h); f.arrow(m, y - 44, m, y + 18, "orange", 7, 17); f.t(a.cx, 300, "真ん中で折れない", 18.5, "red", True); f.t(a.cx, 346, "上が縮み、下が伸びる力を調べる", 16, "navy")
    x0, x1 = b.x0 + 30, b.x1 - 30; q = x0 + 52; hbeam(f, x0, q, y, h); hbeam(f, q + 3, x1, y + 16, h); sup(f, x0, x0, y + h); sup(f, x1, x1, y + h + 16); arrows(f, q + 12, x1 - 4, y + 14, 6, 34); f.line(q + 1.5, y - 10, q + 1.5, y + 56, "red", 2.4, "6 4"); f.t(b.cx, 300, "ずれて切れない", 18.5, "red", True); f.t(b.cx, 346, "端の近くで、縦にずれる力を調べる", 16, "navy")
    x0, x1 = c.x0 + 30, c.x1 - 30; bow(f, x0, x1, y, -34, h); sup(f, x0, x1, y + h); f.line(x0, y, x1, y, "slate", 1.5, "5 4"); f.arrow(c.cx, y + 2, c.cx, y + 31, "red", 3.6, 11); arrows(f, x0, x1, y, 7, 30); f.t(c.cx, 300, "下がりすぎない", 18.5, "red", True); f.t(c.cx, 346, "真ん中の下がりを調べる", 16, "navy"); F.append(f)


def f02():
    f = Fig("hth02_jouken", 490, "同じ H鋼でも、長さ・サイズ・のせ方で、耐荷重は大きく変わります。", "どれも、両端を支えた梁の例です。")
    a, b, c = f.panels(["長さ", "サイズ", "のせ方"], ["n", "t", "o"]); y = 150
    for p0, w, yy, s1, col in ((a, 92, 150, "短い：たくさんのる", UP), (a, 224, 290, "長い：少ししかのらない", DN)): x0, x1 = p0.cx - w / 2, p0.cx + w / 2; hbeam(f, x0, x1, yy, 18, tf=3); sup(f, x0, x1, yy + 18); arrows(f, x0, x1, yy, 5 if w < 100 else 9, 40 if w < 100 else 16, w=4.4 if w < 100 else 2.4); f.t(p0.cx, yy + 60, s1, 17, col, True)
    f.hsec(b.cx - 74, 232, 78, 40, 3, 4, BF, "navy", 1.8); f.hsec(b.cx + 56, 201, 140, 74, 4, 6, BF, "navy", 2); f.t(b.cx - 74, 298, "小さい", 17, DN, True); f.t(b.cx + 56, 298, "大きい", 17, UP, True); f.line(b.x0 + 18, 273, b.x1 - 18, 273, "slate", 1.6); f.t(b.cx, 350, "背が高いほど、強い", 17, "navy", True)
    for yy, s1, col, k in ((150, "全体に広げる：強い", UP, 0), (290, "真ん中に集める：弱い", DN, 1)): x0, x1 = c.x0 + 40, c.x1 - 40; hbeam(f, x0, x1, yy, 18, tf=3); sup(f, x0, x1, yy + 18); (f.arrow(c.cx, yy - 46, c.cx, yy - 4, "orange", 8, 18) if k else arrows(f, x0, x1, yy, 8, 28)); f.t(c.cx, yy + 60, s1, 17, col, True)
    F.append(f)


def f03():
    f = Fig("hth06_kigou", 480, "4つの数字は、高さ・幅・ウェブの厚さ・フランジの厚さです。", "単位はすべて mm です。この4つだけで、耐荷重を計算できます。")
    f.panels("H-200×100×5.5×8 の読み方", ["n"], divider=False); C = ("#1b4f8a", "#0b7f6b", "#6b4aa0", "#b24d0c")
    for i, (v, s1, col) in enumerate(zip(("200", "100", "5.5", "8"), ("高さ（せい）", "幅", "ウェブの厚さ", "フランジの厚さ"), C)): y = 112 + i * 68; f.rect(70, y - 24, 90, 48, "white", col, 2.6, rx=6); f.t(115, y, v, 25, col, True); f.t(182, y, s1, 20, col, True, "l")
    cx, cy, s = 660, 226, 1.15; H, B = 200 * s, 100 * s; f.hsec(cx, cy, H, B, 5.5 * s, 8 * s, BF, "navy"); f.vdim(cx - B / 2 - 30, cy - H / 2, cy + H / 2, "200", C[0], 20, "l"); f.dim(cx - B / 2, cx + B / 2, cy + H / 2 + 24, "100", C[1], 20); f.t(cx + 148, cy - 20, "ウェブ 5.5", 19, C[2], True); f.leader(cx + 96, cy - 20, cx + 2, cy - 6, C[2]); f.t(cx + 148, cy - H / 2 + 4, "フランジ 8", 19, C[3], True); f.leader(cx + 96, cy - H / 2 + 4, cx + 44, cy - H / 2 + 5, C[3]); F.append(f)


def f04():
    f = Fig("hth07_danmen", 500, "大きな四角から、両わきの空いた四角を引くと、H の強さが出ます。", "I は曲がりにくさ、Z は曲げに対する強さを表す数字です。角の丸みは省きます。")
    f.panels("断面の計算のしかた", ["t"], divider=False); cy, s = 184, .88; H, B, tw, tf = 200 * s, 100 * s, 5.5 * s, 8 * s
    f.rect(190 - B / 2, cy - H / 2, B, H, "#f6d2b4", WC, 2.4); f.vdim(190 - B / 2 - 24, cy - H / 2, cy + H / 2, "H", WC, 20, "l"); f.dim(190 - B / 2, 190 + B / 2, cy + H / 2 + 22, "B", WC, 20); f.t(190, cy, "全体", 18, WC, True); f.t(332, cy, "−", 34, "navy", True)
    bw = (B - tw) / 2; f.rect(470 - B / 2, cy - H / 2, B, H, "none", "slate", 1.6, dash="5 4"); [f.rect(x, cy - H / 2 + tf, bw, H - 2 * tf, "#dfe7ef", "slate", 1.8) for x in (470 - B / 2, 470 + tw / 2)]; f.t(470 - B / 2 + bw / 2, cy, "空き", 16, "slate", True); f.t(470 + tw / 2 + bw / 2, cy, "空き", 16, "slate", True); f.vdim(470 + B / 2 + 22, cy - H / 2 + tf, cy + H / 2 - tf, "h", "slate", 20, "r"); f.t(608, cy, "＝", 30, "navy", True); f.hsec(750, cy, H, B, tw, tf, BF, "navy")
    f.eq(330, 346, r"I = \frac{BH^3 - bh^3}{12}", 24, "navy"); f.eq(640, 346, r"Z = \frac{I}{H/2}", 24, "navy"); f.t(470, 398, "b は空きの幅の合計、h は空きの高さ", 16.5, "slate"); F.append(f)


def f05():
    f = Fig("hth08_rei", 480, "H-200×100×5.5×8、長さ 4 m の梁に、全体に重さをのせる例です。", "上のフランジは床で押さえられ、横に動かないものとします。")
    a, b = f.panels(["計算する梁", "梁に生じる力"], ["n", "n"], [1.15, 1]); x0, x1, y = a.x0 + 48, a.x1 - 48, 196; f.rect(x0 - 8, y - 26, x1 - x0 + 16, 22, CONC, "navy", 1.6); f.t((x0 + x1) / 2, y - 15, "床", 15.5, "navy"); hbeam(f, x0, x1, y, 30, tf=5); sup(f, x0, x1, y + 30); arrows(f, x0, x1, y - 26, 9, 34); f.t((x0 + x1) / 2, 114, "全体に、同じようにのせる", 17, WC, True); f.dim(x0, x1, y + 82, "4 m", "navy", 20); f.t((x0 + x1) / 2, 318, "鋼材：SS400（基準強度 235 N/mm²）", 17, "navy", True); f.t((x0 + x1) / 2, 352, "下がりの限度：長さの 300分の1", 17, "navy", True)
    x0, x1 = b.x0 + 54, b.x1 - 54; y = 130; f.poly([(x0, y), (x1, y)] + [(x0 + (x1 - x0) * (1 - t), y + 74 * 4 * t * (1 - t)) for t in (i / 30 for i in range(31))], "#f6d5d0", "red", 2); f.line(x0, y, x1, y, "navy", 2.4); f.t(b.cx, y + 30, "曲げ", 17.5, "red", True); f.t(b.cx, y + 94, "真ん中で最大", 17, "red", True)
    y = 302; f.poly([(x0, y), (x0, y - 40), (x1, y + 40), (x1, y)], "#d4e2f3", "blue", 2); f.line(x0, y, x1, y, "navy", 2.4); f.t(x0 + 34, y + 20, "せん断", 17.5, "blue", True); f.t(b.cx + 30, y - 26, "両端で最大", 17, "blue", True); F.append(f)


def f06():
    (wb, ws, wd), net = K.udl(S2, 4); f = Fig("hth09_hikaku", 450, "この梁は、いちばん小さい「曲げ」の 13.7 kN/m で決まります。", "梁そのものの重さ（1 m あたり 0.2 kN）を引いて、13.5 kN/m が、のせられる重さです。")
    f.panels("3つの計算で出た上限（1 m あたり）", ["n"], divider=False); x0, k = 250, 11.5
    for i, (v, s1, c) in enumerate(((wb, "曲げ（折れない）", BARD), (ws, "せん断（切れない）", BARL), (wd, "たわみ（下がりすぎない）", BARL))): y = 124 + i * 78; hbar(f, x0, y, v * k, 46, c); f.t(x0 - 14, y, s1, 17, "navy", True, "r"); f.t(x0 + v * k + 14, y, f"{math.floor(v * 10) / 10:.1f} kN/m", 20, "navy", True, "l")
    f.line(x0, 90, x0, 318, "navy", 2); f.line(x0, 318, x0 + 50 * k, 318, "navy", 2); [(f.line(x0 + v * k, 318, x0 + v * k, 325, "navy", 2), f.t(x0 + v * k, 337, f"{v}", 15.5, "slate")) for v in (0, 10, 20, 30, 40, 50)]; f.line(x0 + wb * k, 152, x0 + wb * k, 318, "red", 2, "6 4"); f.t(x0 + wb * k + 150, 124, "いちばん小さい", 18, "red", True, "l"); F.append(f)


def f07():
    f = Fig("hth03_nagasa", 510, "長さが 2 倍になると、1 m あたりにのせられる重さは、4 分の 1 より小さくなります。", "H-200×100×5.5×8 の全体に、同じようにのせる場合です。梁の重さは引いてあります。")
    f.panels("梁の長さと、1 m あたりにのせられる重さ", ["n"], divider=False); x0, yb = 130, 372; X = lambda L: x0 + (L - 1.6) * 112; Y = lambda w: yb - w * 4.0
    f.line(x0, yb, 880, yb, "navy", 2); f.line(x0, yb, x0, 124, "navy", 2); [(f.line(x0 - 7, Y(v), x0, Y(v), "navy", 2), f.t(x0 - 14, Y(v), str(v), 16, "slate", a="r")) for v in (0, 20, 40)]; f.t(74, 128, "kN/m", 16, "slate"); xc = X(4.2)
    for u, v, s1, fl, c in ((x0 + 2, xc - 1, "曲げで決まる", "#dfeaf7", BARD), (xc + 1, 880, "たわみで決まる", "#fbe6d0", WC)): f.rect(u, 80, v - u, 32, fl, c, 1.4, rx=4); f.t((u + v) / 2, 96, s1, 17.5, c, True)
    f.line(xc, 112, xc, yb, "slate", 1.5, "5 4"); f.curve([(X(L), Y(K.udl(S2, L)[1])) for L in (2 + i * .05 for i in range(121))], BARD, 3.2)
    for L in K.SPAN: v = K.udl(S2, L)[1]; lo = L == 4; f.circle(X(L), Y(v), 6.5, BARD, "white", 2); f.t(X(L) + (-10 if lo else 12), Y(v) + (20 if lo else -19), K.dn(v), 19, "navy", True, "r" if lo else "l"); f.line(X(L), yb, X(L), yb + 7, "navy", 2); f.t(X(L), yb + 20, f"{L} m", 17, "navy", True)
    F.append(f)


def f08():
    f = Fig("hth04_size", 560, "幅が同じなら、高さが 2 倍の H鋼は、2 倍以上の重さをのせられます。", "長さ 4 m の梁の真ん中に、1点でのせる場合です。")
    f.panels("サイズと、真ん中にのせられる重さ（長さ 4 m）", ["n"], divider=False); x0, k = 372, 25; G4 = [(100, K.SEC[0], K.SEC[3]), (125, K.SEC[1], K.SEC[5]), (150, K.SEC[2], K.SEC[6]), (200, K.SEC[4], K.SEC[7])]
    for i, (B, lo, hi) in enumerate(G4):
        y = 92 + i * 96; f.t(24, y + 20, f"幅 {B}", 17.5, "teald", True, "l"); i and f.line(20, y - 27, 920, y - 27, "#d5dde6", 1.2)
        for s, yy, c in ((lo, y, BARL), (hi, y + 40, BARD)): v = K.mid(s, 4)[1] / K.G; f.hsec(122, yy, s[0] * .095, s[1] * .095, 1.3, 1.8, "navy", "navy", 1); f.t(156, yy, "×".join(f"{q:g}" for q in s), 17.5, "navy", True, "l"); hbar(f, x0, yy, v * k, 30, c); f.t(x0 + v * k + 12, yy, f"{math.floor(v * 10) / 10:.1f} トン", 18, "navy", True, "l")
    f.line(x0, 70, x0, 452, "navy", 2); F.append(f)


def f09():
    f = Fig("hth05_nosekata", 500, "同じ梁でも、真ん中に集めると、のせられる重さは半分になります。", "H-200×100×5.5×8、長さ 4 m の例です。下の赤い図は、曲げの大きさを表します。")
    a, b = f.panels(["全体に広げる", "真ん中に集める"], ["t", "r"])
    for p, k, s1, c in ((a, 0, "合計 54 kN（約 5.5 トン）", UP), (b, 1, "27 kN（約 2.7 トン）", DN)):
        x0, x1, y = p.x0 + 50, p.x1 - 50, 176; hbeam(f, x0, x1, y); sup(f, x0, x1, y + 24); (f.arrow(p.cx, y - 52, p.cx, y - 4, "orange", 10, 22) if k else arrows(f, x0, x1, y, 9, 36)); f.t(p.cx, 100, s1, 19, c, True); y = 262
        f.poly([(x0, y), (x1, y)] + ([(p.cx, y + 74)] if k else [(x0 + (x1 - x0) * (1 - t), y + 74 * 4 * t * (1 - t)) for t in (i / 30 for i in range(31))]), "#f6d5d0", "red", 2); f.line(x0, y, x1, y, "navy", 2.2); f.t(p.cx, y + 26, "曲げ", 17, "red", True); f.t(p.cx, y + 98, "一か所だけが大きい" if k else "なだらかに広がる", 17, "navy", True)
    F.append(f)


def f10():
    v0, v1 = K.udl(S2, 4)[1], K.udl(S2, 4, True)[1]; f = Fig("hth10_muki", 480, "寝かせて使うと、のせられる重さは約15分の1になります。", "H-200×100×5.5×8、長さ 4 m の全体にのせる例です。")
    a, b = f.panels(["ウェブを縦にする", "ウェブを横に寝かせる"], ["t", "r"]); s = .82; yb = 318
    f.hsec(a.cx - 60, yb - 100 * s, 200 * s, 100 * s, 5.5 * s, 8 * s, BF, "navy"); f.line(a.x0 + 30, yb + 2, a.x1 - 30, yb + 2, "slate", 2.2); arrows(f, a.cx - 92, a.cx - 28, yb - 200 * s, 3, 40, w=5); f.t(a.cx + 88, 186, "1 m あたり", 17, "slate"); f.t(a.cx + 88, 218, f"{math.floor(v0 * 10) / 10:.1f} kN", 27, UP, True); f.t(a.cx, 358, "上下のフランジが踏ん張る", 17, UP, True)
    cx, H, B, tw, tf = b.cx - 70, 200 * s, 100 * s, 5.5 * s, 8 * s; cy = yb - B / 2; [f.rect(x, cy - B / 2, tf, B, BF, "navy", 2.2) for x in (cx - H / 2, cx + H / 2 - tf)]; f.rect(cx - H / 2 + tf, cy - tw / 2, H - 2 * tf, tw, BF, "navy", 2.2); f.line(b.x0 + 20, yb + 2, b.x1 - 20, yb + 2, "slate", 2.2); [f.arrow(x, cy - B / 2 - 44, x, cy - B / 2 - 4, "orange", 5, 13) for x in (cx - H / 2 + tf / 2, cx + H / 2 - tf / 2)]; f.t(b.cx + 120, 186, "1 m あたり", 17, "slate"); f.t(b.cx + 120, 218, f"{math.floor(v1 * 100) / 100:.2f} kN", 27, DN, True); f.t(b.cx, 358, "背が低いので、よく曲がる", 17, DN, True); F.append(f)


def f11():
    f = Fig("hth11_yokozakutsu", 490, "押さえのない長い梁は、真下ではなく、横に倒れながら曲がります。", "右の「約半分」は、例の梁の途中に、押さえがない場合のおよその値です。")
    a, b, c = f.panels(["押さえなし", "床や小梁で押さえる", "曲げに使える強さ"], ["r", "t", "n"]); H, B, tw, tf = 130, 66, 5, 7; cy = 212
    f.hsec(a.cx - 42, cy - 12, H, B, tw, tf, "#f2f5f8", "#9fb3c6", 1.6); th = math.radians(20); ox, oy = a.cx + 34, cy + 10; R = lambda x, y: (ox + x * math.cos(th) - y * math.sin(th), oy + x * math.sin(th) + y * math.cos(th)); f.poly([R(x, y) for x, y in ((-B / 2, -H / 2), (B / 2, -H / 2), (B / 2, -H / 2 + tf), (tw / 2, -H / 2 + tf), (tw / 2, H / 2 - tf), (B / 2, H / 2 - tf), (B / 2, H / 2), (-B / 2, H / 2), (-B / 2, H / 2 - tf), (-tw / 2, H / 2 - tf), (-tw / 2, -H / 2 + tf), (-B / 2, -H / 2 + tf))], BF, "navy", 2.2); f.arrow(a.cx - 42, 92, a.cx - 42, 134, "orange", 6, 15); f.arrow(a.cx - 4, 120, a.cx + 42, 120, "red", 5, 14); f.t(a.cx + 62, 100, "横に倒れる", 16.5, "red", True); f.t(a.cx, 340, "上側が、押されて逃げる", 16.5, "navy")
    f.rect(b.x0 + 24, cy - H / 2 - 30, b.w - 48, 28, CONC, "navy", 1.8); f.hsec(b.cx, cy, H, B, tw, tf, BF, "navy"); [f.line(b.cx + d, cy - H / 2 - 22, b.cx + d, cy - H / 2, "navy", 4) for d in (-16, 16)]; [f.arrow(b.cx + sg * 92, cy - H / 2 + 18, b.cx + sg * 40, cy - H / 2 + 6, UP, 4, 12) for sg in (-1, 1)]; f.t(b.cx, 340, "上側が、横へ動けない", 16.5, "navy"); f.t(b.cx, 106, "床とつなぐ", 16.5, UP, True)
    yb = 306; f.line(c.x0 + 30, yb, c.x1 - 20, yb, "navy", 2); vbar(f, c.cx - 50, yb, 66, 168, BAR); vbar(f, c.cx + 54, yb, 66, 84, BAR); f.t(c.cx - 50, yb - 184, "156", 20, "navy", True); f.t(c.cx + 54, yb - 100, "約半分", 19, "red", True); f.t(c.cx - 50, yb + 22, "押さえあり", 16.5, "navy", True); f.t(c.cx + 54, yb + 22, "押さえなし", 16.5, "navy", True); f.t(c.cx, 362, "単位は N/mm²、長さ 4 m の例", 15.5, "slate"); F.append(f)


def f12():
    f = Fig("hth12_dame", 470, "この4つの場面では、早見表の値をそのまま使えません。", "人の上につるすものや、動くものを支えるときは、かならず専門家に計算を頼みます。")
    ps = f.panels(["片側だけで支える", "つり上げる・動かす", "穴や切り欠き", "さびて薄い"], ["r", "r", "r", "r"], size=18, gap=14); a, b, c, e = ps; y = 190
    f.rect(a.x0 + 16, 116, 22, 170, CONC, "navy", 2); f.poly([(a.x0 + 38, y), (a.x1 - 22, y + 22), (a.x1 - 22, y + 42), (a.x0 + 38, y + 26)], BF, "navy", 2); f.arrow(a.x1 - 30, y - 34, a.x1 - 30, y + 16, "orange", 6, 15); f.t(a.cx, 318, "根元に4倍の曲げ", 16.5, "red", True)
    hbeam(f, b.x0 + 14, b.x1 - 14, 132, 24); f.rect(b.cx - 22, 156, 44, 18, "#8b9bb0", "navy", 1.8); f.line(b.cx, 174, b.cx, 226, "navy", 2.6); f.rect(b.cx - 30, 226, 60, 44, "#e6c89a", "navy", 2); f.arrow(b.cx + 34, 250, b.cx + 74, 250, "orange", 4, 12); f.arrow(b.cx - 34, 250, b.cx - 74, 250, "orange", 4, 12); f.t(b.cx, 318, "ゆれと勢いが加わる", 16.5, "red", True)
    hbeam(f, c.x0 + 14, c.x1 - 14, 176, 54, tf=6); f.circle(c.cx - 34, 203, 15, "white", "red", 2.6); f.rect(c.cx + 22, 222, 34, 9, "white", "red", 2.4); f.t(c.cx, 318, "残った所に力が集まる", 16.5, "red", True)
    hbeam(f, e.x0 + 14, e.x1 - 14, 176, 54, tf=6); [f.ellipse(e.x0 + 14 + dx, 176 + dy, rx, ry, "#a5522d", None) for dx, dy, rx, ry in ((36, 48, 22, 5), (92, 50, 30, 4), (150, 47, 24, 6), (62, 26, 12, 7), (128, 22, 16, 8))]; f.t(e.cx, 318, "厚さが減っている", 16.5, "red", True); F.append(f)


def f13():
    f = Fig("hth13_mondai", 420, None); a, b = f.panels(["問1　1 m あたり何 kN まで？", "問2　真ん中に何 kN まで？"], ["o", "o"])
    for p, k in ((a, 0), (b, 1)): x0, x1, y = p.x0 + 48, p.x1 - 48, 196; hbeam(f, x0, x1, y, 32, tf=5); sup(f, x0, x1, y + 32); (f.arrow(p.cx, y - 62, p.cx, y - 4, "orange", 10, 22) if k else arrows(f, x0, x1, y, 10, 42)); f.dim(x0, x1, y + 84, "5 m", "navy", 20); f.t(p.cx, 330, "H-300×150×6.5×9", 20, "navy", True); f.t(p.cx, 366, "上のフランジは、床で押さえてある", 16.5, "slate")
    f.t(a.cx, 110, "全体にのせる", 17.5, WC, True); f.t(b.cx, 110, "1点でのせる", 17.5, WC, True); F.append(f)


for fn in (f01, f02, f07, f08, f09, f03, f04, f05, f06, f10, f11, f12, f13): fn()      # 本文に出てくる順
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
