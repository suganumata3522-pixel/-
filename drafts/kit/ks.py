# -*- coding: utf-8 -*-
"""鉄骨の図の部品（kf.py の Fig に描く）。寸法はすべて px。見本: samples/ks_figs.py と samples/ks_sheet.png
使い方: from kf import *; from kb import *; from ks import *"""
import math, random
from kf import *
BOLT, WELD, PL, COLF, REBAR = "#9fb0c2", "#f2a65e", "#c5d1dd", "#e6edf4", "#8a5a3c"      # ボルト / 溶接金属 / 板 / 柱 / 鉄筋


def zig(f, x, y0, y1, c="navy", w=2.0, s=6):
    """縦の破断線（部材がまだ続くことを表す）"""
    m = (y0 + y1) / 2; f.path(f"M {x} {y0 - 5} V {m - 2 * s} L {x + s} {m - s} L {x - s} {m + s} L {x} {m + 2 * s} V {y1 + 5}", c, w)


def zigh(f, x0, x1, y, c="navy", w=2.0, s=6):
    """横の破断線"""
    m = (x0 + x1) / 2; f.path(f"M {x0 - 5} {y} H {m - 2 * s} L {m - s} {y - s} L {m + s} {y + s} L {m + 2 * s} {y} H {x1 + 5}", c, w)


def hside(f, x0, x1, y, H, tf=7, cutl=False, cutr=False, fill=STEEL, c="navy", sw=2.2):
    """H形鋼を横から見た形。y=上フランジの上面、H=せい、tf=フランジ厚。cutl/cutr=True で破断線。戻り値=(上フランジ下面, 下フランジ上面, 下面)"""
    f.rect(x0, y, x1 - x0, H, fill, None)
    for d in (0, tf, H - tf, H): f.line(x0, y + d, x1, y + d, c, sw)
    for x, cut in ((x0, cutl), (x1, cutr)):
        if cut: zig(f, x, y, y + H, c, sw)
        else: f.line(x, y - sw / 2, x, y + H + sw / 2, c, sw)
    return y + tf, y + H - tf, y + H


def colside(f, xc, y0, y1, B, fill=COLF, c="navy", sw=2.4, cut=True, cutb=None):
    """角形鋼管（またはH形鋼）の柱を横から見た形。xc=中心、B=幅。cut=上、cutb=下の破断線（省略時は cut と同じ）"""
    f.rect(xc - B / 2, y0, B, y1 - y0, fill, None); f.line(xc - B / 2, y0, xc - B / 2, y1, c, sw); f.line(xc + B / 2, y0, xc + B / 2, y1, c, sw)
    for y, k in ((y0, cut), (y1, cut if cutb is None else cutb)):
        if k: zigh(f, xc - B / 2, xc + B / 2, y, c, sw)
        else: f.line(xc - B / 2 - sw / 2, y, xc + B / 2 + sw / 2, y, c, sw)


def plate(f, x, y, w, h, fill=PL, c="navy", sw=2.0): f.rect(x, y, w, h, fill, c, sw)


def bolts(f, xs, ys, r=7, kind="hex", c="navy"):
    """正面から見たボルト。xs・ys の全部の組に描く。kind: hex=六角の頭と座金 / tor=丸い頭 / hole=孔 / dot=小さな黒丸"""
    for x in xs:
        for y in ys:
            if kind == "dot": f.circle(x, y, r * 0.75, c, "white", 1.4)
            elif kind == "hole": f.circle(x, y, r, "white", c, 2)
            else:
                f.circle(x, y, r * 1.35, "#dfe6ee", c, 1.5)
                if kind == "hex": f.poly([(x + r * math.cos(math.radians(60 * i + 30)), y + r * math.sin(math.radians(60 * i + 30))) for i in range(6)], BOLT, c, 1.6)
                else: f.circle(x, y, r, BOLT, c, 1.6)


def bolt(f, x, y1, y2, d=18, kind="hex", up=False, tail=False, gap=0, nuts=1, fill=BOLT, c="navy", sw=1.8):
    """横から見たボルト（軸は縦）。y1=頭側の板の面、y2=ナット側の板の面（y1<y2 なら頭が上）。kind: hex=六角頭・座金両側 / tor=トルシア形（丸頭・座金はナット側だけ）/ plain=普通ボルト。
    tail=True でトルシア形の先端（ピンテール）を残す。gap=孔のすきま(px)。nuts=2 で二重ナット。戻り値=先端の y"""
    s = 1 if y2 > y1 else -1; R = lambda a, b, w, fl=fill: f.rect(x - w / 2, min(a, b), w, abs(b - a), fl, c, sw)
    if gap: f.rect(x - d / 2 - gap, min(y1, y2), d + 2 * gap, abs(y2 - y1), "white", None)
    hw = 1.65 * d; wt = 0.2 * d; a = y1
    if kind in ("hex",): R(a - s * wt, a, 2.0 * d); a -= s * wt
    e = y2 + s * wt; tip = e + s * nuts * 0.85 * d + s * 0.35 * d
    f.rect(x - d / 2, min(a, tip), d, abs(tip - a), "#dbe3ec", c, sw)
    if kind == "tor": h = 0.62 * d; f.path(f"M {x - hw / 2} {a} Q {x - hw / 2} {a - s * h} {x} {a - s * h} Q {x + hw / 2} {a - s * h} {x + hw / 2} {a} Z", c, sw, fill)
    else:
        h = 0.62 * d; R(a, a - s * h, hw); [f.line(x + k * hw * 0.25, a, x + k * hw * 0.25, a - s * h, c, 1.1) for k in (-1, 1)]
    R(y2, e, 2.0 * d); b = e
    for i in range(nuts): R(b, b + s * 0.85 * d - (s * 1.5 if nuts > 1 else 0), hw); [f.line(x + k * hw * 0.25, b, x + k * hw * 0.25, b + s * 0.8 * d, c, 1.1) for k in (-1, 1)]; b += s * 0.85 * d
    for i in range(3): y = b + s * (0.08 + 0.1 * i) * d; f.line(x - d / 2, y, x + d / 2, y, c, 0.9)
    if tail: f.rect(x - d * 0.28, min(tip, tip + s * 0.18 * d), d * 0.56, 0.18 * d, "#dbe3ec", c, sw); f.rect(x - d * 0.4, min(tip + s * 0.18 * d, tip + s * 0.95 * d), d * 0.8, 0.77 * d, fill, c, sw); tip += s * 0.95 * d
    return tip


def fillet(f, x, y, s, q="ne", fill=WELD, c="#b24d0c", sw=1.6):
    """隅肉溶接の三角形。(x,y)=板と板の隅、s=サイズ、q=溶接がある向き（ne=右上 nw=左上 se=右下 sw=左下）"""
    a, b = {"ne": (1, -1), "nw": (-1, -1), "se": (1, 1), "sw": (-1, 1)}[q]; f.poly([(x, y), (x + a * s, y), (x, y + b * s)], fill, c, sw)


def groove(f, x, y, t, kind="V", L=110, gap=6, ang=30, face=3, backing=False, weld=True, over=5, fill=STEEL):
    """突合せ継手の断面。(x,y)=開先の中心と板の上面、t=板厚、L=左右の板の長さ、gap=ルート間隔、ang=片側の角度(度)、face=ルート面。kind: I V レ X K。weld=False で溶接前"""
    tn = math.tan(math.radians(ang)); u = t - face; h = (t - face) / 2; b = y + t; xl, xr = x - gap / 2, x + gap / 2
    dl, dr = {"I": (0, 0), "V": (u * tn, u * tn), "レ": (0, u * tn * 1.35), "X": (h * tn, h * tn), "K": (0, h * tn * 1.35)}[kind]
    if kind in ("X", "K"): lp = [(xl - dl, y), (xl, y + h), (xl, y + h + face), (xl - dl, b)]; rp = [(xr + dr, y), (xr, y + h), (xr, y + h + face), (xr + dr, b)]
    else: lp = [(xl - dl, y), (xl, y + u if dl else y), (xl, b)]; rp = [(xr + dr, y), (xr, y + u if dr else y), (xr, b)]
    if weld:
        top = [(xl - dl - 4, y), (x + (dr - dl) / 2, y - over), (xr + dr + 4, y)]; bot = [(xr + dr + 4, b), (x + (dr - dl) / 2, b + over), (xl - dl - 4, b)] if kind in ("X", "K") else [(xr + 1, b), (xl - 1, b)]
        f.poly(top + rp[1:-1] + bot + lp[::-1][1:-1] if kind in ("X", "K") else [top[0], top[1], top[2]] + rp[1:] + lp[::-1][:-1], WELD, "#b24d0c", 1.6)
    f.poly([(x - L, y)] + lp + [(x - L, b)], fill, "navy", 2); f.poly([(x + L, y)] + rp + [(x + L, b)], fill, "navy", 2)
    if weld: f.poly([top[0], top[1], top[2]], WELD, "#b24d0c", 1.6)
    if backing: f.rect(x - gap / 2 - 20, b, gap + 40, max(8, t * 0.35), PL, "navy", 1.8)


def concrete(f, x, y, w, h, fill=CONC, c="navy", sw=2.0, n=None):
    """コンクリートの断面（砂利の点つき）"""
    f.rect(x, y, w, h, fill, c, sw); r = random.Random(7)
    for i in range(int(w * h / 900) if n is None else n): a, b = x + 6 + r.random() * (w - 12), y + 6 + r.random() * (h - 12); f.circle(a, b, 1.3 + r.random() * 1.2, "#a9b8c4", None)


def rebar(f, pts, w=3.6): f.poly(pts, "none", REBAR, w, closed=False)
def rebardot(f, xs, ys, r=4): [f.circle(x, y, r, REBAR, None) for x in xs for y in ys]


def anchor(f, x, ybp, yend, d=9, end="plate", nuts=2, proj=16, fill=BOLT, c="navy"):
    """アンカーボルト。ybp=ベースプレートの上面、yend=下端。end: plate=定着板 / hook=かぎ形。nuts=ナットの数。proj=ナットの上に出る長さ"""
    top = ybp - 3 - nuts * d * 0.85 - proj; f.rect(x - d / 2, top, d, yend - top, "#dbe3ec", c, 1.6)
    if end == "plate": f.rect(x - d * 1.8, yend - 5, d * 3.6, 6, fill, c, 1.6); f.rect(x - d * 0.85, yend - 5 - d * 0.8, d * 1.7, d * 0.8, fill, c, 1.4)
    else: f.path(f"M {x} {yend - 2} q 0 {d * 1.7} {d * 1.7} {d * 1.7} q {d * 1.7} 0 {d * 1.7} {-d * 1.7} v {-d * 0.9}", c, d + 2.4); f.path(f"M {x} {yend - 3} q 0 {d * 1.7} {d * 1.7} {d * 1.7} q {d * 1.7} 0 {d * 1.7} {-d * 1.7} v {-d * 0.8}", "#dbe3ec", d - 1)
    f.rect(x - d * 1.1, ybp - 3, d * 2.2, 3, fill, c, 1.2)
    for i in range(nuts): f.rect(x - d * 0.85, ybp - 3 - (i + 1) * d * 0.85, d * 1.7, d * 0.8, fill, c, 1.5)


def boxsec(f, cx, cy, H, B, t, r=None, fill=STEEL, c="navy", sw=2.2):
    """角形鋼管の断面。H=高さ B=幅 t=厚さ r=角の外側の丸み"""
    r = 2 * t if r is None else r; f.rect(cx - B / 2, cy - H / 2, B, H, fill, c, sw, rx=r); f.rect(cx - B / 2 + t, cy - H / 2 + t, B - 2 * t, H - 2 * t, "white", c, sw, rx=max(0, r - t))


def pipesec(f, cx, cy, D, t, fill=STEEL, c="navy", sw=2.2): f.circle(cx, cy, D / 2, fill, c, sw); f.circle(cx, cy, D / 2 - t, "white", c, sw)


def chansec(f, x, cy, H, B, tw_, tf, fill=STEEL, c="navy", sw=2.2):
    """溝形鋼の断面。x=ウェブの外面（左）"""
    y = cy - H / 2; f.poly([(x, y), (x + B, y), (x + B, y + tf), (x + tw_, y + tf), (x + tw_, y + H - tf), (x + B, y + H - tf), (x + B, y + H), (x, y + H)], fill, c, sw)


def angsec(f, x, y, A, B, t, fill=STEEL, c="navy", sw=2.2):
    """山形鋼の断面。(x,y)=角の外側（左下）。A=縦の辺 B=横の辺"""
    f.poly([(x, y), (x, y - A), (x + t, y - A), (x + t, y - t), (x + B, y - t), (x + B, y)], fill, c, sw)


def conn(f, xc, y, B, H, tf=8, L=130, kind="through", sides="lr", bolt_n=4, up=70, dn=70, web="bolt", weld=True, dt=None):
    """柱（角形鋼管）と梁（H形鋼）の接合部を横から見た図。y=梁の上フランジの上面。kind: through=通しダイアフラム / inner=内ダイアフラム(破線) / outer=外ダイアフラム / none=なし。
    web: bolt=シアプレートと高力ボルト / weld。戻り値 dict(xl, xr=柱の左右の面, yt, yb=上下フランジの中心, x0, x1=梁の端)"""
    dt = dt or tf + 5; xl, xr = xc - B / 2, xc + B / 2; colside(f, xc, y - up, y + H + dn, B); yt, yb = y + tf / 2, y + H - tf / 2; e = {"through": 12, "outer": 34}.get(kind, 0)
    for s in sides:
        q = -1 if s == "l" else 1; face = xl - e if s == "l" else xr + e; far = face + q * L
        hside(f, min(face, far), max(face, far), y, H, tf, cutl=s == "l", cutr=s == "r")
        if web == "bolt": px = xl if s == "l" else xr; w = 40 + e; plate(f, px - w if s == "l" else px, y + tf + 14, w, H - 2 * tf - 28); n = bolt_n; [bolts(f, [px + q * (w - 13)], [y + tf + 26 + (H - 2 * tf - 52) * i / max(1, n - 1)], 5, "dot") for i in range(n)]
        if weld: [f.poly([(face - 5, yy - tf / 2 - 3), (face + 5, yy - tf / 2 - 3), (face + 2, yy + tf / 2 + 2), (face - 2, yy + tf / 2 + 2)], "red") for yy in (yt, yb)]
    for yy in (yt, yb):
        if kind in ("through", "outer"): f.rect(xl - e, yy - dt / 2, B + 2 * e, dt, "#aebfd0", "navy", 1.9)
        elif kind == "inner": f.rect(xl + 2, yy - dt / 2, B - 4, dt, "#d5dee8", "navy", 1.6, dash="5 4")
    return dict(xl=xl, xr=xr, yt=yt, yb=yb, x0=xl - e - L, x1=xr + e + L, e=e)


def weldsym(f, xa, ya, x, y, L=90, kind="fillet", size=None, where="arrow", tail=None, c="navy", field=False, around=False):
    """溶接記号の基本形。(xa,ya)=矢の先（溶接する所）、(x,y)=基線の矢に近い端、L=基線の長さ（負なら左へ）。where: arrow=矢の側（基線の下）/ other=反対側（基線の上）/ both。kind: fillet=隅肉 / bevel=レ形"""
    s = 1 if L > 0 else -1; f.arrow(x, y, xa, ya, c, 2.2, 10); f.line(x, y, x + L, y, c, 2.2); m = x + L * 0.5
    for d, w in ((1, "arrow"), (-1, "other")):
        if where in (w, "both"):
            if kind == "fillet": f.poly([(m - 9, y), (m - 9, y + d * 17), (m + 9, y)], "none", c, 2.2)
            else: f.line(m - 6, y, m - 6, y + d * 17, c, 2.2); f.line(m - 6, y, m + 9, y + d * 17, c, 2.2)
            if size: f.t(m - 14, y + d * 11, size, 16, c, True, "r")
    if tail: f.line(x + L, y, x + L + s * 12, y - 11, c, 2.2); f.line(x + L, y, x + L + s * 12, y + 11, c, 2.2); f.t(x + L + s * 18, y, tail, 15.5, c, a="l" if s > 0 else "r")
    if field: f.line(x, y, x, y - 26, c, 2.2); f.poly([(x, y - 26), (x + 15, y - 20), (x, y - 14)], c)
    if around: f.circle(x, y, 6, "none", c, 2.2)
