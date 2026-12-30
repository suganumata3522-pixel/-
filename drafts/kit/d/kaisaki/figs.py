# -*- coding: utf-8 -*-
"""完全溶込み溶接と開先 — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *; from ks import *
F = []; WC = "#b24d0c"; BK = "#7d93a8"; DIA = "#aebfd0"          # 溶接の線・裏当て金・ダイアフラム


class Fig(Fig):
    """数式の記号の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("\\approx ", "≒").replace("×", "\\,×\\,").replace("=", "\\,=\\,").replace("≒", "\\,≒\\,").replace("−", "\\,−\\,").replace("÷", "\\,÷\\,"), *a, **k)


def ar(f, x1, x2, y, c="slate"): f.arrow(x1, y, x2, y, c, 1.6, 8, both=True)


def bevelT(f, x, y, t, L, g=8, ang=35, up=True, back=True, over=5, bw=30, bh=8, cut=True):
    """レ形開先の溶接。x=相手の板の面（左）、y=フランジの上面、t=厚さ、L=フランジの長さ、up=開先が上に開く。裏当て金は開先の底側"""
    m = (lambda v: v) if up else (lambda v: 2 * y + t - v); d = t * math.tan(math.radians(ang)); P = lambda L_: [(a, m(b)) for a, b in L_]
    if back: a, b = sorted((m(y + t), m(y + t + bh))); f.rect(x + 1, a, g + bw, b - a, BK, "navy", 1.6)
    f.poly(P([(x, y - over * 0.6), (x + (g + d) * 0.5, y - over), (x + g + d + 3, y), (x + g, y + t), (x, y + t)]), WELD, WC, 1.6)
    f.poly(P([(x + g + d, y), (x + L, y), (x + L, y + t), (x + g, y + t)]), STEEL, "navy", 2)
    return d


def web(f, xs, xe, y0, y1, face, r=38, ri=0, top=True, bot=True):
    """ウェブ（上下にスカラップ）。xs=左端、face=フランジの始まり、y0/y1=上フランジの下面・下フランジの上面"""
    A = lambda cy, s: [(face + r * math.cos(math.radians(a)), cy + s * r * math.sin(math.radians(a))) for a in range(0, 91, 6)]
    p = [(xs, y0)] if not top else [(xs, y0 + r)] + A(y0, 1)[::-1]
    q = [(xs, y1)] if not bot else A(y1, -1) + [(xs, y1 - r)]
    f.poly(p + [(xe, y0), (xe, y1)] + q, "#dfe6ee", "navy", 1.9)


def f01():
    f = Fig("ksk01_toha", 446, "完全溶込み溶接は、板の厚さ全体を溶かしてつなぎます。", "赤い線は、溶けずに残った合わせ目です。どれも切り口を見た図です。")
    a, b, c = f.panels(["完全溶込み溶接", "部分溶込み溶接", "隅肉溶接"], ["t", "n", "n"]); y, h = 236, 24
    for p, k in ((a, 0), (b, 1), (c, 2)):
        x = p.cx; f.rect(x - 100, y, 200, 30, STEEL, "navy", 2)
        if k == 0: f.poly([(x - h, y - 42), (x, y - 14), (x + h, y - 42), (x + h, 96), (x - h, 96)], STEEL, "navy", 2); f.poly([(x - h, y - 42), (x, y - 14), (x + h, y - 42), (x + h + 13, y), (x - h - 13, y)], WELD, WC, 1.7)
        elif k == 1:
            f.poly([(x - h, y - 24), (x - 9, y), (x + 9, y), (x + h, y - 24), (x + h, 96), (x - h, 96)], STEEL, "navy", 2)
            for s in (-1, 1): f.poly([(x + s * h, y - 24), (x + s * 9, y), (x + s * (h + 12), y)], WELD, WC, 1.7)
            f.line(x - 9, y, x + 9, y, "red", 5)
        else: f.rect(x - h, 96, 2 * h, y - 96, STEEL, "navy", 2); fillet(f, x + h, y, 32, "ne"); fillet(f, x - h, y, 32, "nw"); f.line(x - h, y, x + h, y, "red", 5)
    for p, s, u, cl in ((a, "厚さ全体が溶けている", "合わせ目は残らない", "teald"), (b, "厚さの一部だけ溶けている", "合わせ目が中央に残る", "navy"), (c, "板の外側の隅に盛る", "合わせ目が全部残る", "navy")): f.t(p.cx, 300, s, 18, cl, True); f.t(p.cx, 328, u, 16.5, "slate")
    f.t(a.cx + 62, 132, "立てた板", 16, "slate", a="l"); f.line(a.cx + 58, 132, a.cx + h, 140, "slate", 1.4); F.append(f)


def f02():
    f = Fig("ksk02_namae", 446, "開先は、溶接のために板の間につくる溝です。ここに溶けた金属を流し込みます。", "ルートは「根元」のことで、溝のいちばん底を指します。")
    a, b = f.panels(["溶接する前", "溶接した後"], ["n", "t"], [1.45, 1]); x, y, t, g, fc, an, L = a.cx - 26, 152, 108, 36, 22, 28, 172
    groove(f, x, y, t, "V", L=L, gap=g, ang=an, face=fc, weld=False); u = t - fc; d = u * math.tan(math.radians(an)); yc = y + u + g / 2 / math.tan(math.radians(an))
    for s in (-1, 1): f.line(x + s * (g / 2 + d), y, x + s * (g / 2 + d + 24 * math.tan(math.radians(an))), y - 24, "red", 1.5, "5 4"); f.line(x + s * g / 2, y + u, x + s * g / 2, y + t, "blue", 5)
    angle(f, x, yc, yc - y + 18, 90 - an, 90 + an, None, "red", 2.6); f.t(x, 98, "開先角度", 19, "red", True)
    for s in (-1, 1): f.line(x + s * g / 2, y + t + 3, x + s * g / 2, y + t + 26, "teal", 1.2)
    ar(f, x - g / 2, x + g / 2, y + t + 20, "teal"); f.t(x, y + t + 42, "ルート間隔", 18, "teald", True)
    f.t(x - 128, y + t + 42, "ルート面", 18, "blue", True); f.t(x - 128, y + t + 66, "端の削り残し", 15.5, "slate"); f.line(x - 112, y + t + 30, x - g / 2 - 3, y + t - 8, "blue", 1.5)
    f.vdim(x + L + 16, y, y + t, "板の厚さ", ext=x + L + 3, size=16.5); f.t(x - 128, 190, "板", 17, "navy"); f.t(x + 128, 190, "板", 17, "navy")
    x = b.cx; groove(f, x, y, t, "V", L=150, gap=g, ang=an, face=fc, over=8); f.t(x, 200, "溶接", 18, WC, True); f.t(x, y + t + 42, "厚さ全体が、1枚の板の", 17, "teald", True); f.t(x, y + t + 67, "ようにつながる", 17, "teald", True); F.append(f)


def f03():
    f = Fig("ksk03_shurui", 436, "開先の種類は、どちらの板を、どの面から削るかで分かれます。", "上の段は溶接する前、下の段は溶接した後です。名前は、溝の形に似た文字から付いています。")
    P = f.panels(["I 形", "V 形", "レ形", "X 形", "K 形"], "nntnn", gap=14, size=20)
    for p, k, s, u in zip(P, "IVレXK", ("斜めに", "両方の板を", "片方の板だけ", "両方の板を", "片方の板だけ"), ("削らない", "片面から削る", "片面から削る", "両面から削る", "両面から削る")):
        t = 18 if k == "I" else 48; kw = dict(L=74, gap=7, ang=30, face=0 if k == "I" else 5)
        for y, w in ((100, False), (206, True)): groove(f, p.cx - (6 if k in "レK" else 0), y + (48 - t) / 2, t, k, weld=w, over=5, **kw)
        f.t(p.cx, 296, s, 17, "teald" if k == "レ" else "navy", True); f.t(p.cx, 321, u, 17, "teald" if k == "レ" else "navy", True)
    F.append(f)


def f04():
    f = Fig("ksk04_root", 430, "ルート間隔は、狭すぎても広すぎてもいけません。", "必要な寸法は、板の厚さや溶接の方法などで変わるので、採用する標準図で確認します。")
    P = f.panels(["狭すぎる", "ちょうどよい", "広すぎる"], "rtr"); y, t, an, L = 130, 62, 25, 122; tn = math.tan(math.radians(an))
    for p, g in zip(P, (4, 18, 60)):
        x = p.cx; groove(f, x, y, t, "V", L=L, gap=g, ang=an, face=4, weld=g > 10, over=7); f.rect(x - max(46, g / 2 + 22), y + t, 2 * max(46, g / 2 + 22), 14, BK, "navy", 1.8)
        for s in (-1, 1): f.line(x + s * g / 2, y + t + 18, x + s * g / 2, y + t + 38, "slate", 1.2)
        if g > 30: ar(f, x - g / 2, x + g / 2, y + t + 32)
        else: f.arrow(x - g / 2 - 24, y + t + 32, x - g / 2, y + t + 32, "slate", 1.6, 8); f.arrow(x + g / 2 + 24, y + t + 32, x + g / 2, y + t + 32, "slate", 1.6, 8)
        if g < 10:
            u = t - 4; w = lambda q: g / 2 + (u - q) * tn; f.poly([(x - w(0) - 4, y), (x, y - 7), (x + w(0) + 4, y), (x + w(38), y + 38), (x - w(38), y + 38)], WELD, WC, 1.6); f.line(x, y + 40, x, y + t, "red", 4.5); f.circle(x, y + 52, 17, "none", "red", 2.4)
    for p, s, u, c in zip(P, ("底まで溶けない", "底まで溶ける", "溶接の量が増える"), ("つながらない所が残る", "溶接の量も、むだがない", "板のひずみも大きくなる"), ("red", "teald", "red")): f.t(p.cx, 270, s, 19, c, True); f.t(p.cx, 298, u, 16.5, "slate")
    f.t(P[1].cx + 100, 226, "裏当て金", 16, "slate"); f.line(P[1].cx + 84, 216, P[1].cx + 40, 200, "slate", 1.4); f.t(P[0].cx, 326, "（赤い線の所）", 15.5, "red"); F.append(f)


def f05():
    f = Fig("ksk05_uraate", 446, "裏当て金があると、片面からの溶接だけで底まで溶かせます。", "裏当て金を使わないときは、裏側から削って（裏はつり）、裏からも溶接します。")
    a, b = f.panels(["裏当て金を使う", "裏はつりをして、両面から溶接する"], ["t", "n"], [0.62, 1.4]); y, t, an = 160, 54, 28
    x = a.cx; groove(f, x, y, t, "V", L=112, gap=20, ang=an, face=0, over=7); f.rect(x - 46, y + t, 92, 15, BK, "navy", 1.9); f.arrow(x, 92, x, y - 16, WC, 4.4); f.t(x + 14, 104, "表から溶接", 17, WC, True, "l"); f.t(x, y + t + 46, "裏当て金", 19, "navy", True); f.line(x, y + t + 34, x, y + t + 10, "navy", 1.5); f.t(x, 296, "溶けた金属が", 16.5, "slate"); f.t(x, 320, "下へ落ちるのを防ぐ", 16.5, "slate")
    for i, (s, u) in enumerate((("① 表から溶接", "底に溶け残り"), ("② 裏から削る", "裏はつり"), ("③ 裏からも溶接", "厚さ全体がつながる"))):
        x = b.x0 + 100 + i * 194; groove(f, x, y, t, "V", L=84, gap=6, ang=an, face=12, over=7, weld=False); fc, g = 12, 6; u2 = t - fc; w = lambda q: g / 2 + (u2 - q) * math.tan(math.radians(an))
        f.poly([(x - w(0) - 4, y), (x, y - 7), (x + w(0) + 4, y), (x + w(u2 - 6), y + u2 - 6), (x - w(u2 - 6), y + u2 - 6)], WELD, WC, 1.6)
        if i == 0: f.line(x, y + u2 - 4, x, y + t, "red", 4); f.circle(x, y + t - 6, 15, "none", "red", 2.4); f.arrow(x, 92, x, y - 16, WC, 4.4)
        else:
            d = f"M {x - 19} {y + t} Q {x - 13} {y + t - 24} {x} {y + t - 25} Q {x + 13} {y + t - 24} {x + 19} {y + t}"
            f.path(d + " Z", None, 0, "white") if i == 1 else f.path(d + f" Q {x} {y + t + 13} {x - 19} {y + t} Z", WC, 1.7, WELD)
            if i == 1: f.path(d, "navy", 2); f.line(x - 18, y + t, x + 18, y + t, "white", 3)
            f.arrow(x, y + t + 52, x, y + t + 14, "blue" if i == 1 else WC, 4.4)
        f.t(x, 296, s, 18, "navy", True); f.t(x, 322, u, 16, "red" if i == 0 else "slate" if i == 1 else "teald", i != 1)
        if i < 2: f.arrow(x + 88, y + t / 2, x + 106, y + t / 2, "slate", 3, 9)
    F.append(f)


def f06():
    f = Fig("ksk06_endtab", 466, "エンドタブを付けると、溶接の始まりと終わりが、梁のフランジの外へ出ます。", "梁の上フランジを、真上から見た図です。赤い丸は、欠陥が出やすい所を表します。")
    a, b = f.panels(["エンドタブなし", "エンドタブあり"], ["r", "t"])
    for p, m in ((a, 0), (b, 1)):
        x0 = p.x0 + 66; xf = x0 + 90; w = 22; y0, y1 = 142, 280; f.rect(x0, 82, 90, 280, DIA, "navy", 2)
        f.rect(xf + w, y0, p.x1 - 26 - xf - w, y1 - y0, STEEL, None); [f.line(xf + w, yy, p.x1 - 26, yy, "navy", 2) for yy in (y0, y1)]; f.line(xf + w, y0, xf + w, y1, "navy", 2); zig(f, p.x1 - 26, y0, y1)
        e = 40 if m else 0
        if m: [f.rect(xf + w, yy, 62, 46, "#cfeae3", "teal", 2) for yy in (y0 - 46, y1)]
        f.path(f"M {xf} {y0 - e} H {xf + w} V {y1 + e} H {xf} Z", WC, 1.7, WELD); yy = y0 - e + 12
        while yy < y1 + e - 4: f.path(f"M {xf + 3} {yy} q {w / 2 - 3} 5 {w - 6} 0", "#d98338", 1.1); yy += 11
        for yy, s in ((y0 - e + 7, "始まり"), (y1 + e - 7, "終わり")):
            f.circle(xf + w / 2, yy, 13, "none", "red", 3); f.t(p.x0 + 6, yy, s, 17, "red", True, "l"); f.line(p.x0 + 60, yy, xf - 4, yy, "red", 1.4)
        f.t(x0 + 45, 212, "ダイア", 16, "navy"); f.t(x0 + 45, 234, "フラム", 16, "navy"); f.t(xf + w + 118, 211, "梁のフランジ", 17.5, "navy", True)
        if m: f.t(xf + w + 74, y0 - 22, "エンドタブ", 18, "teald", True, "l"); f.t(xf + w + 74, y1 + 24, "エンドタブ", 18, "teald", True, "l"); f.t(xf + 160, 360, "欠陥は、フランジの外", 18, "teald", True)
        else: f.t(xf + 160, 330, "欠陥が、フランジの中に残る", 18, "red", True)
    F.append(f)


def f07():
    f = Fig("ksk07_scallop", 466, "スカラップの先には力が集まるため、形を工夫した方法が使われるようになりました。", "梁の端の上側を、横から見た図です。赤い丸は力が集まりやすい所、緑の丸はなめらかにした所です。")
    P = f.panels(["スカラップ", "改良型スカラップ", "ノンスカラップ"], "rtt"); y, t = 118, 24
    for i, p in enumerate(P):
        xs, xf, xe = p.x0 + 52, p.x0 + 66, p.x1 - 22; r = 84; yw = y + t; yb = 300; C = lambda cx, cy, rr, q: (cx + rr * math.cos(math.radians(q)), cy + rr * math.sin(math.radians(q)))
        if i == 0: pts = [(xs, yb), (xs, yw + r)] + [C(xf, yw, r, q) for q in range(90, -1, -5)]
        elif i == 1:
            r2 = 24; k = math.sqrt((r - r2) ** 2 - r2 ** 2); a0 = math.degrees(math.asin(r2 / (r - r2)))       # 小さな円を切り欠きの内側に置き、フランジの下面と大きな円の両方に接するようにする
            pts = [(xs, yb), (xs, yw + r)] + [C(xf, yw, r, 90 - (90 - a0) * j / 14) for j in range(15)] + [C(xf + k, yw + r2, r2, a0 - (90 + a0) * j / 10) for j in range(11)]
        else: pts = [(xs, yb), (xs, yw + 10), (xf, yw + 10), (xf, yw)]
        f.rect(p.x0 + 18, yw + 10, 34, yb - yw - 10, COLF, None); f.poly(pts + [(xe, yw), (xe, yb)], "#dfe6ee", None); f.poly(pts + [(xe, yw)], "none", "navy", 2, closed=False); f.line(xs, yw + 10, xs, yb, "navy", 2)
        f.rect(xs, (yw + r + 4) if i < 2 else yw + 16, 8, yb - ((yw + r + 4) if i < 2 else yw + 16), WELD, WC, 1.4)
        f.rect(p.x0 + 18, y - 10, 48, t + 20, DIA, "navy", 2); bevelT(f, xf, y, t, xe - xf, 9, 35, True, True, bw=26, bh=11); f.line(xe, y, xe, y + t, STEEL, 3); zig(f, xe, y, yb); f.t(p.x0 + 35, 268, "柱", 16, "navy"); f.t(xe - 50, 262, "ウェブ", 17, "navy"); f.t(xe - 20, y - 18, "フランジ", 16, "navy", a="r")
        if i == 0: f.circle(xf + r, yw + 2, 13, "none", "red", 3); f.t(xe - 8, yw + 44, "力が集まる", 17, "red", True, "r"); f.line(xe - 50, yw + 34, xf + r + 14, yw + 8, "red", 1.4)
        if i == 1: f.circle(xf + k, yw + 3, 13, "none", "teal", 2.6)
        if i == 2: f.t(xf + 46, yw + 44, "裏当て金", 16, "slate", a="l"); f.line(xf + 60, yw + 34, xf + 26, yw + 8, "slate", 1.4)
    for p, s, u, c in zip(P, ("ウェブの角を扇形に切り欠く", "先をなめらかにつなぐ", "ウェブを切り欠かない"), ("溶接が交わらず、裏当て金も通せる", "力の集まりをやわらげる", "裏当て金は、ウェブの両側に分ける"), ("navy", "teald", "teald")): f.t(p.cx, 330, s, 17.5, c, True); f.t(p.cx, 357, u, 15.5, "slate", maxw=p.w - 4)
    F.append(f)


def f08():
    f = Fig("ksk08_zentai", 522, "梁の上下のフランジを完全溶込み溶接で、ウェブを隅肉溶接で、柱側に付けた例です。", "工場で溶接する場合の一例です。ウェブは、高力ボルトで留めることもあります。")
    a, b = f.panels(["横から見る", "真上から見る"], ["n", "n"], [1.5, 1]); xc, B, e, dt, tf = a.x0 + 112, 104, 15, 26, 18; xr = xc + B / 2; face = xr + e; y1, y2 = 148, 368; xe = a.x1 - 24
    colside(f, xc, 86, 430, B); yt, yb = y1 - tf / 2, y2 - tf / 2; web(f, xr, xe, yt + tf, yb, face, 40)
    for q in (y1, y2): f.rect(xc - B / 2 - e, q - dt / 2, B + 2 * e, dt, DIA, "navy", 2)
    bevelT(f, face, yt, tf, xe - face, 8, 35, True, True, bw=22, bh=9); bevelT(f, face, yb, tf, xe - face, 8, 35, False, True, bw=22, bh=9)
    f.rect(xr, yt + tf + 43, 9, yb - yt - tf - 86, WELD, WC, 1.5); f.line(xe, yt, xe, yb + tf, "white", 5); zig(f, xe, yt, yb + tf)
    f.t(xc, 258, "柱", 18, "navy", True); f.t(xe - 60, 292, "ウェブ", 17, "navy"); f.t(xe - 62, yt - 18, "上フランジ", 16.5, "navy"); f.t(xe - 62, yb + tf + 18, "下フランジ", 16.5, "navy")
    f.t(face + 24, 102, "完全溶込み溶接", 18, WC, True, "l"); f.line(face + 40, 114, face + 12, yt - 3, WC, 1.6); f.t(face + 24, 416, "完全溶込み溶接", 18, WC, True, "l"); f.line(face + 40, 404, face + 12, yb + tf + 4, WC, 1.6)
    f.t(face + 82, 194, "裏当て金（フランジの内側）", 16.5, "slate", True, "l"); f.line(face + 78, 190, face + 24, yt + tf + 5, "slate", 1.5); f.t(face + 82, 222, "スカラップ", 16.5, "blue", True, "l"); f.line(face + 78, 220, face + 32, yt + tf + 24, "blue", 1.5); f.t(face + 82, 258, "ウェブの隅肉溶接", 16.5, WC, True, "l"); f.line(face + 78, 258, xr + 9, 258, WC, 1.5)
    f.t(xc, 194, "ダイアフラム", 15, "navy"); f.line(xc, 183, xc, 158, "navy", 1.4)
    x0 = b.x0 + 20; s = 134; xf = x0 + s; w = 20; f.rect(x0, 142, s, 190, DIA, "navy", 2); boxsec(f, x0 + s / 2 - 1, 237, 104, 104, 9, fill=COLF); f.rect(x0 + s / 2 - 44, 194, 86, 86, DIA, "navy", 1.8, rx=9); f.t(x0 + 22, 362, "柱", 18, "navy", True); f.line(x0 + 26, 350, x0 + 32, 281, "navy", 1.4)
    fy0, fy1 = 178, 296; f.rect(xf + w, fy0, b.x1 - 16 - xf - w, fy1 - fy0, STEEL, None); [f.line(xf + w, yy, b.x1 - 16, yy, "navy", 2) for yy in (fy0, fy1)]; zig(f, b.x1 - 16, fy0, fy1); [f.rect(xf + w, yy, 50, 34, "#cfeae3", "teal", 2) for yy in (fy0 - 34, fy1)]; f.rect(xf, fy0 - 30, w, fy1 - fy0 + 60, WELD, WC, 1.7)
    f.t(xf + w + 78, 237, "上フランジ", 16.5, "navy"); f.t(xf + w + 20, 112, "エンドタブ", 17.5, "teald", True); f.line(xf + w + 24, 124, xf + w + 28, fy0 - 26, "teal", 1.5); f.t(xf + 6, 380, "完全溶込み溶接", 18, WC, True); f.line(xf + 10, 368, xf + 10, fy1 + 24, WC, 1.6); f.t(x0 + s / 2, 120, "ダイアフラム", 16.5, "navy", True); f.line(x0 + s / 2, 130, x0 + s / 2, 152, "navy", 1.4); F.append(f)


def f09():
    f = Fig("ksk09_tsuyosa", 456, "この例では、両側を隅肉溶接しても、完全溶込み溶接の約半分の力までです。", "厚さ 16 mm・幅 200 mm の板、F ＝ 325 N/mm^2、短期の引張。隅肉溶接はサイズ 12 mm です。")
    a, b, c = f.panels(["完全溶込み溶接", "両側の隅肉溶接", "短期に許容できる引張力"], ["t", "n", "n"], [1, 1, 1.25]); y, k = 254, 3; h = 8 * k
    for p, m in ((a, 0), (b, 1)):
        x = p.cx; f.rect(x - 96, y, 192, 30, STEEL, "navy", 2)
        if m == 0: f.poly([(x - h, y - 42), (x, y - 14), (x + h, y - 42), (x + h, 132), (x - h, 132)], STEEL, "navy", 2); f.poly([(x - h, y - 42), (x, y - 14), (x + h, y - 42), (x + h + 12, y), (x - h - 12, y)], WELD, WC, 1.7)
        else: f.rect(x - h, 132, 2 * h, y - 132, STEEL, "navy", 2); fillet(f, x + h, y, 12 * k, "ne"); fillet(f, x - h, y, 12 * k, "nw"); [f.line(x + s * h, y, x + s * (h + 6 * k), y - 6 * k, "red", 4) for s in (-1, 1)]
        f.arrow(x, 128, x, 80, "orange", 5); f.t(x + 14, 92, "引く力", 17, WC, True, "l")
    f.line(a.cx - h, y - 2, a.cx + h, y - 2, "red", 4); f.t(a.cx, 308, "のど厚 16 mm（板の厚さ）", 17.5, "red", True); f.t(a.cx, 336, "長さは幅の 200 mm 全部", 16, "slate"); f.t(b.cx, 308, "のど厚 8.4 mm が2本", 17.5, "red", True); f.t(b.cx, 336, "有効長さ 200 − 24 ＝ 176 mm", 16, "slate", maxw=b.w - 4)
    base, sc = 322, 0.192; f.line(c.x0 + 24, base, c.x1 - 20, base, "navy", 2.4)
    for j, (v, s, fl, col, u) in enumerate(((1040, "1,040 kN", "#cfeae3", "teal", "完全溶込み"), (552.9, "約553 kN", "#fdefe3", WC, "隅肉（両側）"))): X = c.x0 + 56 + j * 150; f.rect(X, base - v * sc, 96, v * sc, fl, col, 2.6); f.t(X + 48, base - v * sc - 18, s, 20, col, True); f.t(X + 48, 344, u, 17, col, True)
    F.append(f)


def f10():
    f = Fig("ksk10_bubun", 440, "部分溶込み溶接では、溶けていない所を力が通れず、溶接した所に集まります。", "そのため、引張や曲げが大きくかかる所には向きません。緑の線は、力の流れを表します。")
    a, b = f.panels(["切り口（両側から溶接した例）", "引っ張ったときの力の流れ"], ["n", "r"], [1, 1.05]); t, dp = 124, 38
    for p, m in ((a, 0), (b, 1)):
        x, y = p.cx, 116; L = 158
        f.rect(x - L, y, L, t, STEEL, "navy", 2); f.rect(x, y, L, t, STEEL, "navy", 2)
        for s in (1, -1): Y = lambda v: y + v if s > 0 else y + t - v; f.poly([(x - 26, Y(0)), (x, Y(-7)), (x + 26, Y(0)), (x, Y(dp))], WELD, WC, 1.7)
        f.line(x, y + dp, x, y + t - dp, "red", 5)
        if m:
            for i in range(8):
                v0 = (i - 3.5) / 4 * (t / 2 - 3); s = 1 if v0 > 0 else -1; v1 = s * (t / 2 - dp + 3 + abs(v0) / (t / 2) * (dp - 6)); f.curve([(x + q, y + t / 2 + v0 + (v1 - v0) * math.exp(-(q / 40) ** 2)) for q in range(-150, 151, 6)], "teal", 2)
            f.arrow(x + L + 6, y + t / 2, x + L + 50, y + t / 2, "orange", 5); f.arrow(x - L - 6, y + t / 2, x - L - 50, y + t / 2, "orange", 5); f.t(x, 280, "溶けていない所を、よけて通る", 18, "red", True)
        else:
            f.vdim(x + L + 14, y, y + dp, "のど厚", "teal", 17, ext=x + 30); f.vdim(x + L + 14, y + t - dp, y + t, "のど厚", "teal", 17, ext=x + 30); f.t(x - 84, y + t / 2, "溶けていない所", 16.5, "red", True); f.t(x, 280, "のど厚は、設計で決めた溶込みの深さ", 17.5, "teald", True)
    f.t(a.cx, 312, "板の厚さより小さい", 16.5, "slate"); f.t(b.cx, 312, "溶接した所に、力が集まる", 16.5, "slate"); F.append(f)


def f11():
    f = Fig("ksk11_kuichigai", 456, "食い違いは、厚さ 15 mm までは 1.5 mm、超えると厚さの 1/10 で、上限は 3 mm です。", "平成12年建設省告示第1464号の、突合せ継手の値です。計算で確かめた補強をする場合を除きます。")
    a, b = f.panels(["突合せ継手の食い違い", "板の厚さと、食い違いの許容値"], ["n", "t"], [0.9, 1.2]); x, y, t, e = a.cx, 128, 62, 20; L = 150
    f.poly([(x - 46, y), (x + 46, y + e), (x + 14, y + e + t), (x - 14, y + t)], WELD, WC, 1.7); f.poly([(x - L, y), (x - 46, y), (x - 14, y + t), (x - L, y + t)], STEEL, "navy", 2); f.poly([(x + L, y + e), (x + 46, y + e), (x + 14, y + e + t), (x + L, y + e + t)], STEEL, "navy", 2)
    f.line(x - 46, y, x + 112, y, "red", 1.5, "6 4"); f.arrow(x + 94, y - 30, x + 94, y - 1, "red", 2.2, 9); f.arrow(x + 94, y + e + 30, x + 94, y + e + 1, "red", 2.2, 9); f.t(x + 88, y - 26, "食い違い", 18, "red", True, "r")
    for i, (u, v, c) in enumerate((("厚さ 15 mm 以下", "1.5 mm 以下", "navy"), ("厚さ 15 mm 超", "厚さの 1/10 以下", "navy"), ("", "かつ 3 mm 以下", "navy"))): f.t(a.x0 + 30, 266 + i * 32, u, 17, "slate", a="l"); f.t(a.x0 + 206, 266 + i * 32, v, 18, "teald", True, "l")
    P = axes(f, b.x0 + 66, 314, 400, 196, "板の厚さ〔mm〕", "許容値〔mm〕", (0, 52), (0, 4.5), xt=[(0, "0"), (15, "15"), (19, "19"), (30, "30")], yt=[(1.5, "1.5"), (3, "3")])
    f.line(*P(30, 3), *P(43, 4.3), "slate", 1.8, "6 5"); f.curve([P(0, 1.5), P(15, 1.5), P(30, 3), P(50, 3)], "teal", 4.4)
    for u, v, s, dx, dy in ((19, 1.9, "1.9 mm", 14, 14), (40, 3, "40 mm でも 3 mm", 0, 22)): q = P(u, v); f.circle(*q, 6.5, "red", "white", 2); f.t(q[0] + dx, q[1] + dy, s, 17.5, "red", True, "l" if dx else "m")
    q = P(19, 1.9); f.line(q[0], q[1] + 7, q[0], P(0, 0)[1], "red", 1.4, "5 4"); f.t(P(41, 4.1)[0] - 12, P(0, 4.15)[1], "厚さの 1/10", 16, "slate", a="r"); F.append(f)


def f12():
    f = Fig("ksk12_machigai", 470, "裏当て金は強さに数えず、溶接の端は板の外へ出し、隅肉との強さの差を見込みます。", "左と右は、厚さ 16 mm・幅 200 mm の板の例（F ＝ 325 N/mm^2、短期）です。")
    a, b, c = f.panels(["裏当て金を計算に入れる", "エンドタブを省く", "隅肉でも同じ強さと思う"], "rrr", size=19)
    x, y = a.cx - 14, 100; groove(f, x, y, 48, "V", L=96, gap=14, ang=26, face=0, over=6); f.rect(x - 44, y + 48, 88, 20, BK, "navy", 1.9); f.vdim(x + 108, y, y + 48, "16", "teal", 17, ext=x + 98); f.t(x, y + 90, "裏当て金は数えない", 16.5, "red", True)
    x = b.cx - 34; f.rect(x - 66, 82, 60, 112, DIA, "navy", 2); f.rect(x + 8, 100, 120, 76, STEEL, "navy", 2); f.rect(x - 6, 100, 14, 76, WELD, WC, 1.6); [f.circle(x + 1, yy, 10, "none", "red", 2.8) for yy in (105, 171)]; f.t(x + 68, 138, "フランジ", 16, "navy")
    x = c.cx; y = 172; f.rect(x - 92, y, 184, 22, STEEL, "navy", 2); f.rect(x - 16, 82, 32, y - 82, STEEL, "navy", 2); fillet(f, x + 16, y, 24, "ne"); fillet(f, x - 16, y, 24, "nw"); f.t(x + 88, 112, "S ＝ 12 mm", 16.5, WC, True); f.line(x + 66, 124, x + 28, y - 14, WC, 1.4)
    for p, ng, ok in ((a, ("板の厚さ＋裏当て金", ""), ("板の厚さ 16 mm だけ", "")), (b, ("板の中で始めて終わる", ""), ("板の外で始めて終わる", "")), (c, ("隅肉でも 1,040 kN", ""), ("両側の隅肉で 約553 kN", ""))):
        f.rect(p.x0 + 6, 220, p.w - 12, 54, "#fdf1ee", None); f.rect(p.x0 + 6, 284, p.w - 12, 54, "#e9f6f2", None); f.cross(p.x0 + 28, 247, 7.5); f.check(p.x0 + 28, 311, 9.5); f.t(p.x0 + 48, 247, ng[0], 18.5, "red", True, "l", maxw=p.w - 60); f.t(p.x0 + 48, 311, ok[0], 18.5, "teald", True, "l", maxw=p.w - 60)
    for p, s in ((a, "底を受けるための板だから"), (b, "欠陥を、力の通る所に残さない"), (c, "この例では、約半分の力まで")): f.t(p.cx, 360, s, 16, "slate", maxw=p.w - 6)
    F.append(f)


def f13():
    f = Fig("ksk13_mondai", 340); a, b = f.panels(["練習問題（1）許容できる引張力", "練習問題（2）食い違い"], ["o", "o"], [1.2, 1], bottom=332); x, y, t = a.cx, 128, 40
    groove(f, x, y, t, "V", L=138, gap=8, ang=28, face=3, over=6); f.rect(x - 36, y + t, 72, 12, BK, "navy", 1.8); f.arrow(x + 144, y + t / 2, x + 196, y + t / 2, "orange", 5); f.arrow(x - 144, y + t / 2, x - 196, y + t / 2, "orange", 5); f.t(x + 172, y - 12, "引く力", 17, WC, True); f.t(x - 90, y + t / 2, "12 mm", 17.5, "navy", True)
    f.t(x, 228, "厚さ 12 mm・幅 150 mm、F ＝ 235", 18, "navy", True); f.t(x, 258, "全幅を完全溶込み溶接", 17, "slate"); f.t(x, 300, "短期に、何 kN まで許容できるか", 18.5, WC, True)
    x, e = b.cx, 13; f.poly([(x - 33, y), (x + 33, y + e), (x + 12, y + e + t), (x - 12, y + t)], WELD, WC, 1.7); f.poly([(x - 140, y), (x - 33, y), (x - 12, y + t), (x - 140, y + t)], STEEL, "navy", 2); f.poly([(x + 140, y + e), (x + 33, y + e), (x + 12, y + e + t), (x + 140, y + e + t)], STEEL, "navy", 2); f.line(x - 33, y, x + 116, y, "red", 1.5, "6 4")
    f.arrow(x + 96, y - 28, x + 96, y - 1, "red", 2.2, 9); f.arrow(x + 96, y + e + 28, x + 96, y + e + 1, "red", 2.2, 9); f.t(x + 86, y - 24, "食い違い", 17.5, "red", True, "r"); f.t(x, 228, "同じ厚さ 12 mm の板", 18, "navy", True); f.t(x, 300, "食い違いは、何 mm までか", 18.5, WC, True); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
