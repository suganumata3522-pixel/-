# -*- coding: utf-8 -*-
"""建物・寸法・身近な物を描く部品。kf.Fig と一緒に使う:  from kf import *;  from kb import *
どの関数も最初の引数は f（Fig）。座標は px（y は下向き）。見本は $KIT/samples/kb_sheet.png、使い方は $KIT/samples/kb_figs.py。"""
import math
from kf import *
from kf import _c

CHAIN = "16 4 3 4"            # 一点鎖線（通り芯・中心線）
WATER, SOIL, GLASS = "#d3e6f5", "#e9e0d2", "#e4f0f6"


# ───── 地面・レベル・通り芯 ─────
def ground(f, x1, x2, y, label=None, c="slate"):
    """地面の線（下側に斜線）。y=地面の高さ"""
    f.line(x1, y, x2, y, c, 3); n = max(4, int((x2 - x1) / 14)); st = (x2 - x1) / n
    for i in range(n): gx = x1 + st * (i + 0.85); f.line(gx, y + 2, gx - 9, y + 11, c, 1.5)
    if label: f.t(x1 - 8, y, label, 16, c, True, "r")


def level(f, x, y, label, L=60, side="r", c="teal", size=16.5, dash=None):
    """レベル記号 ▽。線は (x,y) から side 側へ L だけ伸び、その先に文字。▽の先端が線に触れる"""
    s = 1 if side == "r" else -1; f.line(x, y, x + s * L, y, c, 1.8, dash); m = x + s * (L - 12)
    f.poly([(m, y - 1), (m - 7, y - 13), (m + 7, y - 13)], "white", c, 1.8, join="miter"); f.t(x + s * (L + 8), y - 3, label, size, c, True, "l" if side == "r" else "r")


def bubble(f, x, y, s, r=17, c="teal", size=16): f.circle(x, y, r, "white", c, 2.2); f.t(x, y, s, size, c, True)      # 通り符号の丸


def plan(f, ox, oy, xs, ys, s, nx=None, ny=None, col=0.6, beams=True, ext=34, r=17, grid=True, off=(0, 0)):
    """平面図。(ox,oy)=左下の通り芯の交点（px）、xs/ys=通り芯の位置（m、0 から）、s=px/m。nx/ny=通り符号（下と左に丸で出す）。col=柱の一辺(m)、0 なら柱なし。
    off=(dx,dy) m：柱芯を通り芯からずらす量。戻り値 P(x,y)=m→px"""
    P = lambda x, y: (ox + s * x, oy - s * y); X0, X1, Y0, Y1 = P(xs[0], 0)[0], P(xs[-1], 0)[0], P(0, ys[0])[1], P(0, ys[-1])[1]
    if beams:
        for y in ys: f.line(X0, P(0, y)[1], X1, P(0, y)[1], "#9fb3c6", 6)
        for x in xs: f.line(P(x, 0)[0], Y0, P(x, 0)[0], Y1, "#9fb3c6", 6)
    if grid:
        for i, x in enumerate(xs): px = P(x, 0)[0]; f.line(px, Y1 - 14, px, Y0 + ext, "teal", 1.5, CHAIN); nx and bubble(f, px, Y0 + ext + r, nx[i], r)
        for i, y in enumerate(ys): py = P(0, y)[1]; f.line(X0 - ext, py, X1 + 14, py, "teal", 1.5, CHAIN); ny and bubble(f, X0 - ext - r, py, ny[i], r)
    if col:
        for x in xs:
            for y in ys: a, b = P(x + off[0], y + off[1]); d = col * s; f.rect(a - d / 2, b - d / 2, d, d, "navy")
    return P


def frame_section(f, ox, oy, spans, hts, s, slab=0.18, col=0.5, beam=0.6, gl=0.0, found=True, fill=CONC2, sw=1.8):
    """建物の断面図（柱・梁・床）。(ox,oy)=左端の柱芯と1階床面の交点（px）。spans=スパン(m)の並び、hts=階高(m)の並び、gl=1階床から地面までの高さ(m)。戻り値 P(x,y)"""
    P = lambda x, y: (ox + s * x, oy - s * y); xs = [0]; ys = [0]
    for a in spans: xs.append(xs[-1] + a)
    for a in hts: ys.append(ys[-1] + a)
    R = lambda x0, y0, x1, y1, fl=fill: f.rect(P(x0, y1)[0], P(x0, y1)[1], s * (x1 - x0), s * (y1 - y0), fl, "navy", sw); d = 1.0
    if found:
        for x in xs: R(x - 0.9, -gl - 1.3, x + 0.9, -gl - 0.8)
        R(xs[0] - col / 2, -gl - 0.8, xs[-1] + col / 2, -slab)
    for i in range(len(hts)):
        for x in xs: R(x - col / 2, ys[i], x + col / 2, ys[i + 1] - beam)
    for k, y in enumerate(ys):
        if k: R(xs[0] - col / 2, y - beam, xs[-1] + col / 2, y - slab, "#e1e9ee")
        R(xs[0] - col / 2, y - slab, xs[-1] + col / 2, y)
    return P


def house(f, x, y, w, h, rise, over=14, door=True, win=1, fill="#f7f3ea", roof="#9fb3c6", c="navy"):
    """切妻の家の立面。(x,y)=左下の角、w=幅、h=軒までの高さ、rise=棟までの高さ"""
    f.rect(x, y - h, w, h, fill, c, 2.2); f.poly([(x - over, y - h + over * rise / (w / 2)), (x + w / 2, y - h - rise), (x + w + over, y - h + over * rise / (w / 2))], roof, c, 2.4)
    if door: f.rect(x + w * 0.12, y - h * 0.62, w * 0.2, h * 0.62, "#d8c39a", c, 1.6)
    for i in range(win): f.rect(x + w * (0.44 + 0.27 * i), y - h * 0.66, w * 0.2, h * 0.34, GLASS, c, 1.6)


def person(f, x, y, h=70, c="slate"):
    """立っている人。(x,y)=足元の中央、h=身長"""
    r = h * 0.1; f.circle(x, y - h + r, r, _c(c), None); w = max(3.0, h * 0.075); hip, sh = y - h * 0.46, y - h * 0.76
    f.line(x, sh, x, hip, c, w * 1.8, cap="round")
    for s in (-1, 1): f.line(x, hip, x + s * h * 0.1, y - w * 0.4, c, w, cap="round"); f.line(x, sh + w * 0.2, x + s * h * 0.17, hip + h * 0.02, c, w, cap="round")


# ───── 立体・重さ ─────
def box(f, x, y, w, h, d=None, fill=CONC, c="navy", sw=2.0, ang=38):
    """斜めに見た直方体。(x,y)=手前の面の左下、w×h=手前の面、d=奥行き(px)。戻り値=(手前の面の中心x, 中心y, 奥行きの dx, dy)"""
    d = 0.5 * min(w, h) if d is None else d; dx, dy = d * math.cos(math.radians(ang)), d * math.sin(math.radians(ang))
    f.poly([(x, y - h), (x + dx, y - h - dy), (x + w + dx, y - h - dy), (x + w, y - h)], fill, c, sw); f.poly([(x + w, y), (x + w + dx, y - dy), (x + w + dx, y - h - dy), (x + w, y - h)], fill, c, sw)
    f.poly([(x + w, y), (x + w + dx, y - dy), (x + w + dx, y - h - dy), (x + w, y - h)], "#16365a", None, op=0.10); f.rect(x, y - h, w, h, fill, c, sw)
    return x + w / 2, y - h / 2, dx, dy


def tank(f, x, y, w, h, lv=0.8, label=None, c="navy"):
    """水の入った容器（正面）。(x,y)=左下、lv=水位（0〜1）"""
    f.rect(x, y - h * lv, w, h * lv, WATER); f.line(x, y - h * lv, x + w, y - h * lv, "blue", 2); f.path(f"M {x} {y - h} V {y} H {x + w} V {y - h}", c, 3)
    if label: f.t(x + w / 2, y - h * lv / 2, label, 16.5, "blue", True)


def weight(f, x, y, label, w=64, h=46, c="orange", size=16.5, hang=0):
    """分銅。(x,y)=底の中央。hang>0 なら上に吊り糸をその長さだけ描く"""
    if hang: f.line(x, y - h, x, y - h - hang, "slate", 2)
    f.poly([(x - w / 2, y), (x - w * 0.36, y - h), (x + w * 0.36, y - h), (x + w / 2, y)], "#fbe3d2", c, 2.2); f.t(x, y - h * 0.46, label, size, "#b24d0c", True)


def balance(f, cx, cy, L=150, tilt=0, c="navy"):
    """てんびん。(cx,cy)=支点、L=片腕、tilt>0 で右が下がる（度）。戻り値=左右の皿の位置 [(x,y),(x,y)]"""
    a = math.radians(tilt); p = [(cx - L * math.cos(a), cy - L * math.sin(a)), (cx + L * math.cos(a), cy + L * math.sin(a))]
    f.line(*p[0], *p[1], c, 6, cap="round"); f.poly([(cx, cy), (cx - 22, cy + 58), (cx + 22, cy + 58)], "#e1e9ee", c, 2.2); f.circle(cx, cy, 5, "white", c, 2.4); out = []
    for x, y in p: f.line(x, y, x - 26, y + 34, "slate", 1.6); f.line(x, y, x + 26, y + 34, "slate", 1.6); f.line(x - 34, y + 35, x + 34, y + 35, c, 4, cap="round"); out.append((x, y + 33))
    return out


def spring(f, x1, y1, x2, y2, n=6, amp=10, c="slate", w=2.6, lead=0.12):
    """ばね（ジグザグ）。両端 lead の割合だけ直線"""
    L = math.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / L, (y2 - y1) / L; pts = [(x1, y1), (x1 + ux * L * lead, y1 + uy * L * lead)]; m = 2 * n
    for i in range(m): t = L * (lead + (1 - 2 * lead) * (i + 0.5) / m); s = amp if i % 2 else -amp; pts.append((x1 + ux * t - uy * s, y1 + uy * t + ux * s))
    f.curve(pts + [(x2 - ux * L * lead, y2 - uy * L * lead), (x2, y2)], c, w)


# ───── 寸法・勾配・目盛り ─────
def slope(f, x, y, run, rise, lr=None, lh=None, c="teal", w=3.2, right=True, fill="#d8efe9", size=17):
    """勾配の直角三角形。(x,y)=低いほうの角、run=水平の長さ、rise=高さ（px）。lr/lh=水平・高さのラベル。right=True で右へ上がる"""
    s = 1 if right else -1; X = x + s * run; f.poly([(x, y), (X, y), (X, y - rise)], fill, c, 1.8); f.line(x, y, X, y - rise, c, w, cap="round"); q = min(12, rise * 0.35, run * 0.2)
    f.path(f"M {X - s * q:.1f} {y:.1f} V {y - q:.1f} H {X:.1f}", c, 1.5)
    if lr: f.t((x + X) / 2, y + size * 0.95, lr, size, c, True)
    if lh: f.t(X + s * 9, y - rise / 2, lh, size, c, True, "l" if right else "r")


def ruler(f, x, y, L, n, labels=None, h=30, sub=1, c="slate", size=14.5, fill="#fff8e6"):
    """ものさし。(x,y)=左上、L=長さ、n=大目盛りの数、sub=大目盛りの間の分割数、labels=n+1 個"""
    f.rect(x - 8, y, L + 16, h, fill, c, 1.6)
    for i in range(n * sub + 1): big = i % sub == 0; f.line(x + L * i / (n * sub), y, x + L * i / (n * sub), y + (h * 0.42 if big else h * 0.22), c, 1.8 if big else 1.1)
    for i, s in enumerate(labels or []): f.t(x + L * i / n, y + h * 0.72, s, size, c)


def right_angle(f, x, y, s=13, sx=1, sy=-1, c="red", w=2.2, rot=0):
    """直角の記号。(x,y)=角、sx/sy=開く向き、rot=回転（度・時計回り）"""
    a = math.radians(rot); R = lambda u, v: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)); f.curve([R(sx * s, 0), R(sx * s, sy * s), R(0, sy * s)], c, w)


def angle(f, x, y, r, a0, a1, label=None, c="red", w=2.2, size=17, lr=None):
    """角度の円弧。a0→a1 は度（数学の向き：反時計回りが＋、右が0°）"""
    n = 24; P = lambda a, q=r: (x + q * math.cos(math.radians(a)), y - q * math.sin(math.radians(a))); f.curve([P(a0 + (a1 - a0) * i / n) for i in range(n + 1)], c, w)
    if label: q = P((a0 + a1) / 2, lr or r + 20); f.t(q[0], q[1], label, size, c, True)


# ───── グラフ・トラス ─────
def axes(f, ox, oy, w, h, xl, yl, xr=(0, 1), yr=(0, 1), c="slate", size=16.5, xt=(), yt=()):
    """グラフの軸。(ox,oy)=原点、w×h=大きさ、xr/yr=軸の範囲、xt/yt=目盛り [(値, 文字)]。戻り値 P(x,y)=値→px"""
    P = lambda x, y: (ox + w * (x - xr[0]) / (xr[1] - xr[0]), oy - h * (y - yr[0]) / (yr[1] - yr[0]))
    f.arrow(ox, oy, ox + w + 16, oy, c, 2, 9); f.arrow(ox, oy, ox, oy - h - 16, c, 2, 9); f.t(ox + w + 20, oy + size * 1.05, xl, size, c, True, "r"); f.t(ox - 2, oy - h - 16 - size * 0.85, yl, size, c, True, "m")
    for v, s in xt: q = P(v, yr[0])[0]; f.line(q, oy, q, oy + 6, c, 1.6); f.t(q, oy + 18, s, 15, c)
    for v, s in yt: q = P(xr[0], v)[1]; f.line(ox, q, ox - 6, q, c, 1.6); f.t(ox - 11, q, s, 15, c, a="r")
    return P


COMP, TENS, ZERO = "purple", "teal", "#9aa8b6"        # 圧縮=紫（太い線）、引張=緑、力が 0=灰色（破線）
def truss(f, nodes, mems, ox, oy, s, N=None, w=(8, 4.5), tol=1e-6, labels=None, size=16, nodeR=5.5):
    """トラス。nodes={名前:(x,y) m・y上向き}、mems=[(i,j)]、N=軸力の並び（引張＋、圧縮−）を渡すと色分け。labels={部材番号:(文字,dx,dy)}。戻り値 P(名前)"""
    P = lambda k: (ox + s * nodes[k][0], oy - s * nodes[k][1])
    for i, (a, b) in enumerate(mems):
        v = None if N is None else N[i]; col, ww, ds = ("navy", 6, None) if v is None else (ZERO, 3, "7 5") if abs(v) < tol else (TENS, w[1], None) if v > 0 else (COMP, w[0], None); f.line(*P(a), *P(b), col, ww, ds)
    for k in nodes: f.circle(*P(k), nodeR, "white", "navy", 2.6)
    for i, (t, dx, dy) in (labels or {}).items(): a, b = P(mems[i][0]), P(mems[i][1]); v = N[i] if N is not None else 0; f.t((a[0] + b[0]) / 2 + dx, (a[1] + b[1]) / 2 + dy, t, size, "slate" if abs(v) < tol else TENS if v > 0 else COMP, True)
    return P


def legend(f, x, y, items, size=15.5, gap=26, sw=26):
    """凡例。items=[(色, 文字)] または [(色, 文字, 太さ, 破線)]。横に並べる。戻り値=右端の x"""
    for it in items:
        col, s = it[0], it[1]; ww = it[2] if len(it) > 2 else 6; ds = it[3] if len(it) > 3 else None; f.line(x, y, x + sw, y, col, ww, ds); f.t(x + sw + 7, y, s, size, "slate", a="l"); x += sw + 7 + tw(s, size) + gap
    return x - gap
