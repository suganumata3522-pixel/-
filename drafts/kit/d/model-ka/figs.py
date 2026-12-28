# -*- coding: utf-8 -*-
"""構造物のモデル化 — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from mech import Beam, Frame, val
SS = lambda L: [(0, "pin"), (L, "roller")]
FF = lambda L: [(0, "fix"), (L, "fix")]
F = []


# ───────── この草案だけの部品 ─────────
def portal(hinge=False, w=15, L=6, H=3.5):
    """柱脚固定の門形骨組。hinge=True で梁の両端をピン接合にする"""
    fr = Frame().node("A", 0, 0).node("C", 0, H).node("D", L, H).node("B", L, 0).member("AC", "A", "C").member("CD", "C", "D", hinge_i=hinge, hinge_j=hinge).member("DB", "D", "B").support("A", "fix").support("B", "fix")
    if w: fr.udl("CD", w)
    return fr


def footing(f, x, y, cw=22, w=70, h=16, c=CONC):
    """柱の下の基礎（上面 y）"""
    f.rect(x - w / 2, y, w, h, c, "slate", 1.8)


def spring(f, x, y1, y2, c="teal", n=4, a=8):
    """鉛直のばね"""
    e = 6; L = y2 - y1 - 2 * e; pts = [(x, y1), (x, y1 + e)]
    for i in range(2 * n): pts.append((x + (a if i % 2 == 0 else -a), y1 + e + L * (i + 0.5) / (2 * n)))
    f.curve(pts + [(x, y2 - e), (x, y2)], c, 2.6)


def to_right(f, x, y, L=34): f.arrow(x, y, x + L, y, "slate", 5, 13)


def joint(f, x, y, rigid, s=1.0, bl=92, cl=62):
    """鉄骨の柱（左）と梁（右）の接合部を横から見た図。(x,y)=梁の材軸と柱の中心の交点"""
    cw, bh, tf = 34 * s, 56 * s, 6 * s; xf = x + cw / 2
    f.rect(x - cw / 2, y - cl * s, cw, 2 * cl * s, STEEL, "navy", 2)
    for xx in (x - cw / 2 + tf, xf - tf): f.line(xx, y - cl * s, xx, y + cl * s, "navy", 1.2)
    g = 0 if rigid else 11 * s; x0, x1 = xf + g, xf + bl * s
    if not rigid: f.rect(xf, y - 17 * s, 40 * s, 34 * s, "#c9d6e2", "slate", 1.6)
    if rigid: f.rect(x0, y - bh / 2, x1 - x0, bh, "#eef3f8", None)
    else: f.line(x0, y - bh / 2, x0, y + bh / 2, "navy", 1.8)
    for yy in (y - bh / 2, y + bh / 2 - tf): f.rect(x0, yy, x1 - x0, tf, "navy")
    z = 6 * s; e = bh / 2 + 9 * s; f.curve([(x1, y - e), (x1, y - z), (x1 + z, y - z / 2), (x1 - z, y + z / 2), (x1, y + z), (x1, y + e)], "slate", 1.8)      # 破断線
    if rigid:
        for sg in (-1, 1):
            f.line(x - cw / 2, y + sg * (bh / 2 - tf / 2), xf, y + sg * (bh / 2 - tf / 2), "navy", 3 * s)
            f.poly([(xf, y + sg * bh / 2), (xf + 11 * s, y + sg * bh / 2), (xf, y + sg * (bh / 2 + 10 * s))], "red", None)
        f.line(xf + 1.5, y - bh / 2 + tf, xf + 1.5, y + bh / 2 - tf, "red", 3)
    else:
        for yy in (y - 8 * s, y + 8 * s): f.circle(xf + 27 * s, yy, 4 * s, "orange", None)
    return xf


# ───────── 図 ─────────
def f01():
    f = Fig("mdl01_toha", 408, "建物を、計算できる「線と点と矢印」の絵に置き換えることがモデル化です。", "壁紙や窓の形は省き、力の計算に必要なものだけを残します。")
    a, b = f.panels(["実物の建物", "計算のためのモデル"], ["n", "t"])
    g = 280; x0, bw, hh = a.cx - 150, 150, 82
    f.hatch(a.cx, g, a.w - 30)
    for i in range(3): f.rect(x0 + i * bw - 24, g + 1, 48, 15, CONC2, "slate", 1.6)
    for k in range(2):
        yt = g - hh * (k + 1)
        f.rect(x0, yt, 2 * bw, hh, "#f7f3ea", None)
        for i in range(2): X = x0 + i * bw + 40; f.rect(X, yt + 26, bw - 80, 32, "#d9e8f5", "slate", 1.6); f.line(X + (bw - 80) / 2, yt + 26, X + (bw - 80) / 2, yt + 58, "slate", 1.4)
        f.rect(x0 - 9, yt - 1, 2 * bw + 18, 15, CONC, "slate", 1.8)
    for i in range(3): f.rect(x0 + i * bw - 9, g - 2 * hh - 1, 18, 2 * hh + 1, CONC, "slate", 1.8)
    f.t(a.cx, 90, "床・家具・人の重さが載っている", 16, "slate")
    X0 = b.cx - 150; Y = lambda k: g - hh * k
    for k in (1, 2):
        f.udl(X0, X0 + 2 * bw, Y(k) - 3, 20, "荷重（矢印）" if k == 2 else None, size=17); f.beam(X0, X0 + 2 * bw, Y(k), 6)
    for i in range(3):
        f.line(X0 + i * bw, g, X0 + i * bw, Y(2) - 3, "navy", 6); f.support("fix", X0 + i * bw, g)
        for k in (1, 2): f.rigid(X0 + i * bw, Y(k), 12)
    f.t(X0 + 75, g - 41, "柱・梁（線）", 17, "navy", True)
    f.leader(X0 + 224, g - 36, X0 + 292, g - 78, "navy"); f.t(X0 + 220, g - 24, "節点", 17, "navy", True)
    f.t(b.cx, g + 26, "支点（地面との接点）", 17, "teald", True); F.append(f)


def f02():
    f = Fig("mdl02_tejun", 366, "線 → 節点 → 支点 → 荷重の順に、置き換えていきます。", "同じ門形の骨組を、左から順に書き足した図です。残る⑤は、平面で解くか立体で解くかの判断です。")
    ps = f.panels(["① 部材を線に", "② 節点を決める", "③ 支点を決める", "④ 荷重を矢印に"], ["n", "n", "n", "t"], gap=16, size=19)
    for i, p in enumerate(ps):
        x0, x1, yt, yb = p.x0 + 44, p.x1 - 44, 142, 222
        if i == 0:
            for x in (x0, x1): f.rect(x - 11, yt - 11, 22, yb - yt + 11, CONC, "#b4c1cd", 1.6)
            f.rect(x0 - 11, yt - 11, x1 - x0 + 22, 22, CONC, "#b4c1cd", 1.6)
        for a, b in (((x0, yb), (x0, yt)), ((x0, yt), (x1, yt)), ((x1, yt), (x1, yb))): f.line(*a, *b, "navy" if i != 0 else "navy", 5, cap="square")
        if i >= 1:
            for x in (x0, x1): f.rigid(x, yt, 15, "teal" if i == 1 else "navy")
        if i >= 2:
            for x in (x0, x1): f.support("fix", x, yb + 2, c="teal" if i == 2 else "navy", s=0.85)
        if i == 3: f.udl(x0, x1, yt - 2, 24, "床の重さ", size=16)
        f.t(p.cx, 254, ["材の中心を通る線", "剛か、ピンか", "固定か、ピンか", "向き・位置・大きさ"][i], 16.5, "navy", True, maxw=p.w - 6)
    F.append(f)


def f03():
    f = Fig("mdl03_sunpou", 478, "部材は断面の図心を通る線に置き換え、寸法も線から線までで取ります。", "赤い鎖線（長い線と短い線の繰り返し）が材軸です。スパンは柱の中心どうし、高さは梁の中心どうしの距離です。")
    a, b = f.panels(["実物（ある階の柱と梁）", "モデル"], ["n", "t"], [1.35, 1])
    s = 45; w = 0.6 * s; xl = a.x0 + 118; xr = xl + 6 * s; yb = 300; yt = yb - 3.5 * s; e = 24
    f.rect(xl - w / 2, yt - w / 2 - e, w, 3.5 * s + w + 2 * e, CONC, None); f.rect(xr - w / 2, yt - w / 2 - e, w, 3.5 * s + w + 2 * e, CONC, None)
    for y in (yt, yb): f.rect(xl + w / 2, y - w / 2, 6 * s - w, w, CONC, None)
    f.rect(xl + w / 2, yt + w / 2, 6 * s - w, 3.5 * s - w, "white", "slate", 2)
    for x, sg in ((xl, -1), (xr, 1)): f.line(x + sg * w / 2, yt - w / 2 - e, x + sg * w / 2, yb + w / 2 + e, "slate", 2)
    for y0, y1 in ((yt - w / 2 - e, yt - w / 2), (yb + w / 2, yb + w / 2 + e)):
        f.line(xl + w / 2, y0, xl + w / 2, y1, "slate", 2); f.line(xr - w / 2, y0, xr - w / 2, y1, "slate", 2)
    f.line(xl + w / 2, yt - w / 2, xr - w / 2, yt - w / 2, "slate", 2); f.line(xl + w / 2, yb + w / 2, xr - w / 2, yb + w / 2, "slate", 2)
    for x in (xl, xr): f.line(x, yt - w / 2 - e, x, yb + w / 2 + e, "red", 2, "10 4 3 4")
    for y in (yt, yb): f.line(xl - w / 2, y, xr + w / 2, y, "red", 2, "10 4 3 4")
    ym = (yt + yb) / 2
    f.dim(xl + w / 2, xr - w / 2, ym + 30, "内法 5.4 m"); f.dim(xl, xr, yb + w / 2 + e + 20, "芯々 6.0 m", "red", 17, ext=yb + w / 2 + e + 4)
    f.vdim(xl - 44, yt, yb, "3.5 m", "red", 17, "l", ext=xl - w / 2 - 4); f.arrow(xl + 74, yt + w / 2, xl + 74, yb - w / 2, "slate", 1.6, 8, both=True); f.t(xl + 84, ym - 22, "内法 2.9 m", 16, "slate", a="l")
    f.t(xr + 30, yt - 28, "柱幅 0.6 m", 15.5, "slate", a="l"); f.t(xr + 30, yt, "梁せい 0.6 m", 15.5, "slate", a="l"); f.t(xr + 30, yb, "材軸", 17, "red", True, "l")
    s2 = 36; X0 = b.cx - 3 * s2 + 22; X1 = X0 + 6 * s2; Y1 = yb - 12; Y0 = Y1 - 3.5 * s2
    for x in (X0, X1): f.line(x, Y0 - 28, x, Y1 + 28, "navy", 6)
    for y in (Y0, Y1): f.beam(X0, X1, y, 6)
    for x in (X0, X1):
        for y in (Y0, Y1): f.rigid(x, y, 13)
    f.dim(X0, X1, yb + w / 2 + e + 20, "スパン 6.0 m", "red", 17, ext=Y1 + 34); f.vdim(X0 - 30, Y0, Y1, "3.5 m", "red", 17, "l", ext=X0 - 6)
    f.t(b.cx + 22, (Y0 + Y1) / 2, "線には太さがない", 17, "navy", True); F.append(f)


def f04():
    f = Fig("mdl04_setten", 446, "曲げを伝えるつなぎ方は剛接合、伝えないつなぎ方はピン接合とみなします。", "オレンジの点線は、床の重さで変形した形を大きくして描いたものです。")
    for p, h in zip(f.panels(["剛接合とみなす", "ピン接合とみなす"], ["n", "n"]), (False, True)):
        joint(f, p.x0 + 54, 172, not h, 1.1, 74)
        f.t(p.x0 + 92, 264, "上下のフランジも" if not h else "ウェブだけを", 15.5, "slate"); f.t(p.x0 + 92, 286, "溶接でつなぐ" if not h else "ボルトで留める", 15.5, "slate")
        to_right(f, p.x0 + 176, 176, 32); f.t(p.x0 + 191, 154, "モデル", 14.5, "slate")
        fr = portal(h); r = fr.solve(); rr = portal(True).solve(); m = max(abs(v) for v in rr.info["CD"]["v"])
        v = f.frame(fr, p.x0 + 242, 220, 27); f.udl(v.pt("C")[0], v.pt("D")[0], v.pt("C")[1] - 5, 20)
        for q in fr.members.values(): f.mem(v.pt(q["i"]), v.pt(q["j"]), 5, "#a9b8c6")
        for n in "AB": f.support("fix", *v.pt(n))
        v.defl(r, 34 / m, w=3.2)
        for n in "CD":
            if h: f.node(*v.pt(n))
            else: f.rigid(*v.pt(n), 13)
        x = p.x0 + 242 + 81; f.t(x, 264, "柱と梁の角度は変わらない" if not h else "梁の端だけが回転する", 16.5, "teald", True, maxw=250); f.t(x, 290, "柱も一緒に曲がる" if not h else "柱は曲がらない", 15.5, "slate")
        f.t(p.cx, 338, "図の記号：黒い四角（または印なし）" if not h else "図の記号：白い丸", 16, "navy", True)
    F.append(f)


def f05():
    f = Fig("mdl05_shiten", 456, "柱の足元が回転できるかどうかで、支点の種類を選びます。", "どちらともいえないときは、回転のしにくさを「回転ばね」で表します。")
    ps = f.panels(["固定支点", "ピン支点", "回転ばねつきの支点"], ["n", "n", "n"])
    for i, p in enumerate(ps):
        g = 170; x = p.cx; f.hatch(x, g, p.w - 24)
        if i == 0:
            for sg in (-1, 1): f.rect(x + sg * 88 - 30, g + 14, 60, 30, CONC, "slate", 1.8); f.t(x + sg * 88, g + 29, "基礎梁", 14.5, "slate")
            f.rect(x - 58, g + 1, 116, 58, CONC, "slate", 2); f.rect(x - 15, 84, 30, g + 42 - 84, STEEL, "navy", 2)
            f.t(x + 24, 104, "柱を深く埋め込む", 15, "slate", a="l", maxw=122)
        else:
            f.rect(x - 58, g + 1, 116, 36, CONC, "slate", 2); W2 = 17 if i == 1 else 20; f.rect(x - W2, 84, 2 * W2, g - 8 - 84, STEEL, "navy", 2); B = 26 if i == 1 else 46; f.rect(x - B, g - 8, 2 * B, 8, "navy")
            for d in ((-7, 7) if i == 1 else (-34, 34)):
                f.line(x + d, g - 17, x + d, g + 28, "orange", 3.4); f.rect(x + d - 5, g - 16, 10, 7, "orange")
            f.t(x + 28, 104, "ボルトは中央寄り" if i == 1 else "ボルトは両側", 15, "slate", a="l", maxw=120)
        y = 306; f.line(x, y - 58, x, y, "navy", 7)
        if i == 0: f.support("fix", x, y)
        elif i == 1: f.support("pin", x, y)
        else:
            f.support("pin", x, y)
            pts = [(x + (4 + 14 * t) * math.cos(-math.pi / 2 + 0.25 + t * 4 * math.pi) , y - 22 + (4 + 14 * t) * math.sin(-math.pi / 2 + 0.25 + t * 4 * math.pi)) for t in [k / 80 for k in range(81)]]
            f.curve([(px, py + 22 - 6) for px, py in pts], "red", 2.6)
            f.t(x + 34, y - 22, "回転ばね", 16, "red", True, "l")
        f.t(x, 354, ["足元はほとんど回転しない", "足元は回転できる", "少し回転する"][i], 16.5, "teald", True, maxw=p.w - 8)
    f.t(ps[0].x0 + 8, 262, "モデル", 15, "slate", a="l"); f.t(ps[1].x0 + 8, 262, "モデル", 15, "slate", a="l"); f.t(ps[2].x0 + 8, 262, "モデル", 15, "slate", a="l"); F.append(f)


def f06():
    f = Fig("mdl06_futan", 484, "梁は、両側の床から半分ずつ、合わせて 3 m 幅の荷重を受け持ちます。", "この幅を「負担幅」といいます。面の荷重に負担幅をかけると、線の荷重になります。")
    a, b = f.panels(["上から見た図（床と梁）", "梁のモデル"], ["n", "t"], [1.15, 1])
    s = 45; x0 = a.x0 + 80; x1 = x0 + 6 * s; yt = 90; Y = lambda m: yt + m * s
    f.rect(x0, Y(0), 6 * s, 6 * s, "#f7f3ea", None); f.rect(x0, Y(1.5), 6 * s, 3 * s, "#fbe3cf", None)
    for m in (1.5, 4.5): f.line(x0, Y(m), x1, Y(m), "orange", 1.8, "7 5")
    f.rect(x0 + 2.5 * s, Y(1.5), s, 3 * s, "#f3b98c", "orange", 1.6)
    for k in (0.55, 1.6, 4.4, 5.45): f.arrow(x0 + k * s, Y(1.65), x0 + k * s, Y(2.85), "orange", 3, 10); f.arrow(x0 + k * s, Y(4.35), x0 + k * s, Y(3.15), "orange", 3, 10)
    for x in (x0, x1): f.line(x, Y(0) - 4, x, Y(6) + 4, "slate", 8)
    for m in (0, 3, 6): f.beam(x0, x1, Y(m), 9 if m == 3 else 6, "navy" if m == 3 else "#7e93a8")
    f.t(x0 - 14, Y(3), "この梁", 16, "navy", True, "r"); f.t(x0 - 12, Y(3) + 21, "（小梁）", 14.5, "navy", a="r"); f.t(x0 - 14, Y(0.75), "大梁", 16, "slate", True, "r"); f.t(x1 + 14, Y(0.75), "大梁", 16, "slate", True, "l"); f.t(x0 + 3 * s, Y(0.85), "床 5 kN/m^2", 17, "navy", True)
    f.vdim(x1 + 22, Y(1.5), Y(3), "1.5 m", ext=x1 + 8); f.vdim(x1 + 22, Y(3), Y(4.5), "1.5 m", ext=x1 + 8); f.vdim(x1 + 84, Y(1.5), Y(4.5), "3 m", "orange", 17, ext=x1 + 76)
    f.t(x0 + 3 * s, Y(5.3), "濃い所：梁 1 m あたりの受け持ち", 15, "slate")
    f.dim(x0, x1, Y(6) + 26, "スパン 6 m", ext=Y(6) + 8)
    bm = Beam(6, SS(6), [("w", 0, 6, 15, "15 kN/m")]).solve(); f.beam_load(bm, b.x0 + 50, b.x1 - 50, 158, w_h=36, dims=[(0, 6, "6 m")])
    f.t(b.cx, 264, "梁 1 m あたりの荷重", 17, "slate"); f.eq(b.cx, 300, "5\\,kN/m^2 \\times 3\\,m = 15\\,kN/m", 21, "orange"); f.t(b.cx, 336, "（支点はピンとローラーで表した場合）", 15, "slate"); F.append(f)


def f07():
    f = Fig("mdl07_kame", 478, "四辺の梁で支えた床は、角から45度の線で分けます。", "短い梁には三角形、長い梁には台形の荷重がかかります。床1枚（片側）の分だけを描いています。")
    a, b = f.panels(["床の分け方（上から見た図）", "梁にかかる荷重"], ["n", "t"], [1.1, 1])
    s = 54; x0 = a.x0 + 82; yt = 110; P = lambda x, y: (x0 + x * s, yt + y * s); T1, T2 = "#fbe3cf", F_T
    f.poly([P(0, 0), P(6, 0), P(4.5, 1.5), P(1.5, 1.5)], T2); f.poly([P(0, 3), P(6, 3), P(4.5, 1.5), P(1.5, 1.5)], T2)
    f.poly([P(0, 0), P(1.5, 1.5), P(0, 3)], T1); f.poly([P(6, 0), P(4.5, 1.5), P(6, 3)], T1)
    for p, q in (((0, 0), (1.5, 1.5)), ((0, 3), (1.5, 1.5)), ((6, 0), (4.5, 1.5)), ((6, 3), (4.5, 1.5)), ((1.5, 1.5), (4.5, 1.5))): f.line(*P(*p), *P(*q), "slate", 2, "7 5")
    f.rect(*P(0, 0), 6 * s, 3 * s, "none", "navy", 7)
    X, Y = P(0, 0); f.path(f"M {X + 34} {Y} A 34 34 0 0 1 {X + 24.04:.1f} {Y + 24.04:.1f}", "red", 2.4); f.t(X + 50, Y + 18, "45°", 16, "red", True, "l")
    f.t(*P(3, 0.85), "台形 6.75 m^2", 17, "teald", True); f.t(*P(3, 2.3), "台形 6.75 m^2", 17, "teald", True); 
    for d, tx in ((-11, "三角形"), (11, "2.25 m^2")): f.t(P(0, 0)[0] + 8, P(0, 1.5)[1] + d, tx, 14.5, "#b24d0c", True, "l"); f.t(P(6, 0)[0] - 8, P(0, 1.5)[1] + d, tx, 14.5, "#b24d0c", True, "r")
    f.dim(*[P(v, 0)[0] for v in (0, 6)], yt + 3 * s + 32, "6 m", ext=yt + 3 * s + 10); f.vdim(x0 - 22, yt, yt + 3 * s, "3 m", side="l", ext=x0 - 8)
    f.t(a.cx, yt + 3 * s + 68, "頂点は、短い辺の半分の 1.5 m 分", 17, "navy", True); f.t(a.cx, yt + 3 * s + 96, "5 × 1.5 ＝ 7.5 kN/m", 18, "orange", True)
    s2 = 46; h = 40
    y1 = 170; X0 = b.cx - 1.5 * s2; X = lambda v: X0 + v * s2
    f.udl(X(0), X(1.5), y1 - 3, 0.01, h2=h); f.udl(X(1.5), X(3), y1 - 3, h, h2=0.01); f.beam(X(0), X(3), y1); f.support("pin", X(0), y1 + 3, s=0.85); f.support("roller", X(3), y1 + 3, s=0.85); f.t(X(1.5), y1 - 60, "7.5 kN/m", 17, "orange", True); f.dim(X(0), X(3), y1 + 46, "3 m", size=15); f.t(X(3) + 34, y1 - 22, "短い梁", 17, "navy", True, "l")
    y2 = 312; X0 = b.cx - 3 * s2; f.udl(X0, X0 + 1.5 * s2, y2 - 3, 0.01, h2=h); f.udl(X0 + 1.5 * s2, X0 + 4.5 * s2, y2 - 3, h); f.udl(X0 + 4.5 * s2, X0 + 6 * s2, y2 - 3, h, h2=0.01); f.beam(X0, X0 + 6 * s2, y2); f.support("pin", X0, y2 + 3, s=0.85); f.support("roller", X0 + 6 * s2, y2 + 3, s=0.85); f.t(b.cx, y2 - 60, "7.5 kN/m", 17, "orange", True); f.t(X0 + 6 * s2 + 10, y2 - 34, "長い梁", 17, "navy", True)
    f.dim(X0, X0 + 1.5 * s2, y2 + 46, "1.5 m", size=15); f.dim(X0 + 1.5 * s2, X0 + 4.5 * s2, y2 + 46, "3 m", size=15); f.dim(X0 + 4.5 * s2, X0 + 6 * s2, y2 + 46, "1.5 m", size=15); F.append(f)


def f08():
    f = Fig("mdl08_kiridasu", 440, "力が1つの面の中で流れるなら平面で、ねじれるなら立体で解きます。", "右の図は上から見た床です。壁が片側に寄ると、水平力を受けた床が回転します。")
    a, b, c = f.panels(["建物の骨組（立体）", "1枚だけ切り出す", "立体のまま解く例"], ["n", "t", "n"])
    O = (a.x0 + 26, 296); P = lambda x, y, z: (O[0] + 62 * x + 40 * y, O[1] - 74 * z - 26 * y)
    def fr(y, col, w):
        for x in range(3): f.mem(P(x, y, 0), P(x, y, 2), w, col)
        for z in (1, 2): f.mem(P(0, y, z), P(2, y, z), w, col)
    for y in (2, 1, 0):
        fr(y, "teal" if y == 1 else "#a9b8c6", 6 if y == 1 else 4)
        if y:
            for x in range(3):
                for z in (1, 2): f.mem(P(x, y, z), P(x, y - 1, z), 2.6, "#c3ced9")
    f.t(a.cx, 334, "緑の1枚を取り出す", 17, "teald", True)
    X0, bw, hh, g = b.cx - 72, 82, 74, 270
    for z in (1, 2): f.beam(X0, X0 + 2 * bw, g - hh * z, 6, "teal"); f.hload(X0, g - hh * z, 30, None)
    for i in range(3):
        f.line(X0 + i * bw, g, X0 + i * bw, g - 2 * hh - 3, "teal", 6); f.support("fix", X0 + i * bw, g, s=0.9)
        for z in (1, 2): f.rigid(X0 + i * bw, g - hh * z, 12, "teald")
    f.t(X0 - 20, g - 2 * hh - 24, "水平力", 16, "orange", True); f.t(b.cx, 308, "面の中の力だけを考える", 16, "slate"); f.t(b.cx, 334, "手計算でも追いやすい", 17, "teald", True)
    # 剛床の回転（左端の壁の位置を中心に回る剛体変位）
    W2, H2 = 170, 104; cx, cy = c.cx - 6, 206; L, T = cx - W2 / 2, cy - H2 / 2; th = math.radians(-9)
    rot = lambda x, y: (L + (x - L) * math.cos(th) - (y - cy) * math.sin(th), cy + (x - L) * math.sin(th) + (y - cy) * math.cos(th))
    f.rect(L, T, W2, H2, "#f1f4f7", "#a9b8c6", 2); q = [rot(x, y) for x, y in ((L, T), (L + W2, T), (L + W2, T + H2), (L, T + H2))]; f.poly(q, "none", "orange", 2.8, dash="8 6")
    f.line(L, T, L, T + H2, "navy", 9); f.t(L - 10, cy, "壁", 18, "navy", True, "r")
    for x in (L + W2 / 2, L + W2):
        for y in (T, T + H2): f.rect(x - 5, y - 5, 10, 10, "#a9b8c6")
    f.arrow(cx, T + H2 + 42, cx, T + H2 + 6, "orange", 4.6); f.t(cx + 12, T + H2 + 34, "水平力", 16, "orange", True, "l")
    f.t(c.cx + 30, 94, "壁の反対側が大きく動く", 15.5, "slate"); f.t(c.cx, 334, "ねじれは1枚の面では表せない", 16.5, "navy", True, maxw=c.w - 6); F.append(f)


def f09():
    f = Fig("mdl09_tanbu", 520, "荷重もスパンも同じなのに、端の決め方で曲げモーメントが変わります。", "2つの図は同じ縮尺です。M図は引張側に描くので、両端固定の端では上側に出ます。")
    a, b = f.panels(["両端が回転できるとみる（単純梁）", "両端が回転しないとみる（両端固定）"], ["n", "n"])
    s = Beam(6, SS(6), [("w", 0, 6, 15, "15 kN/m")]).solve(); x = Beam(6, FF(6), [("w", 0, 6, 15, "15 kN/m")]).solve(); m0 = max(abs(v) for v in s.v)
    for p, bm in ((a, s), (b, x)):
        X0, X1 = p.x0 + 74, p.x1 - 40; f.beam_load(bm, X0, X1, 132, w_h=28, sup_s=0.9)
        f.beam_diag(bm, X0, X1, 236, 1, "M", scale=0.85, labels=[(3, "67.5 kN・m", 0, 18)] if bm is s else [(0, "45 kN・m", 14, -4), (6, "45 kN・m", -14, -4), (3, "22.5 kN・m", 0, 18)], size=18)
        f.line(X0, 352, X1, 352, "slate", 1.4); f.beam_defl(bm, X0, X1, 352, 46 * max(abs(v) for v in bm.v) / m0); f.t(X0 - 14, 352, "たわみ", 16, "orange", True, "r")
        f.t(p.cx + 17, 418, "たわみを 1 とすると" if bm is s else "同じ断面なら、たわみは 1/5", 16, "slate")
    F.append(f)


def f10():
    f = Fig("mdl10_goiki", 452, "変形しにくい所は「変形しない」と決めて、計算を簡単にします。", "剛域は柱と梁が重なる部分の中に取り、剛床は床の面に平行な方向だけに使う約束です。")
    a, b = f.panels(["剛域：柱と梁が重なる部分", "剛床：床の面内"], ["n", "n"])
    # 剛域
    cx, cy = a.x0 + 104, 190; w, h = 48, 60
    f.poly([(cx - w / 2, 92), (cx + w / 2, 92), (cx + w / 2, cy - h / 2), (cx + 98, cy - h / 2), (cx + 98, cy + h / 2), (cx + w / 2, cy + h / 2), (cx + w / 2, 288), (cx - w / 2, 288)], CONC, None)
    f.curve([(cx - w / 2, 92), (cx - w / 2, 288)], "slate", 2); f.curve([(cx + w / 2, 92), (cx + w / 2, cy - h / 2), (cx + 98, cy - h / 2)], "slate", 2); f.curve([(cx + w / 2, 288), (cx + w / 2, cy + h / 2), (cx + 98, cy + h / 2)], "slate", 2)
    f.rect(cx - w / 2, cy - h / 2, w, h, "#bfe2da", "teal", 2, dash="6 4"); f.t(cx - w / 2 - 10, 106, "柱", 17, "navy", True, "r"); f.t(cx + 74, cy, "梁", 17, "navy", True)
    f.t(cx + 14, 316, "コンクリートのかたまり", 16, "slate"); to_right(f, a.x0 + 218, cy, 36)
    mx = a.x0 + 312; f.line(mx, 92, mx, 288, "navy", 5); f.beam(mx, mx + 112, cy, 5); f.rect(mx - w / 2, cy - h / 2, w, h, "none", "slate", 1.4, dash="5 4"); f.line(mx, cy - h / 2 + 11, mx, cy + h / 2 - 11, "teal", 12); f.line(mx, cy, mx + w / 2 - 9, cy, "teal", 12); f.leader(mx + 40, cy - 52, mx + w / 2, cy - h / 2 + 5); f.t(mx + 30, cy - 64, "重なる部分", 15, "slate", a="l")
    f.leader(mx + 48, cy + 52, mx + 4, cy + 13, "teal"); f.t(mx + 30, cy + 66, "剛域（太い線）", 16.5, "teald", True, "l", maxw=112); f.t(mx + 30, 316, "曲がらない線にする", 16, "slate")
    # 剛床：平行移動＋回転の剛体変位
    W2, H2 = 236, 116; L, T = b.x0 + 96, 128; th = math.radians(-5); dx, dy = 30, -8; X, Y = L + W2 / 2, T + H2 / 2
    R = lambda x, y: (X + dx + (x - X) * math.cos(th) - (y - Y) * math.sin(th), Y + dy + (x - X) * math.sin(th) + (y - Y) * math.cos(th))
    f.rect(L, T, W2, H2, "#f1f4f7", "#a9b8c6", 2, dash="7 5"); f.poly([R(x, y) for x, y in ((L, T), (L + W2, T), (L + W2, T + H2), (L, T + H2))], "#d8efe9", "teal", 3, op=0.85)
    for i in range(3):
        for j in range(2): x, y = L + W2 * i / 2, T + H2 * j; f.rect(x - 5, y - 5, 10, 10, "#a9b8c6"); u, v = R(x, y); f.circle(u, v, 6, "navy", None)
    f.hload(L - 6, Y, 42, "水平力", right=True, size=16, lpos="above"); f.t(X + dx, Y + dy, "形は長方形のまま", 17, "teald", True)
    f.t(b.cx, 316, "動くのは、平行移動と回転だけ（上から見た図）", 16, "slate", maxw=b.w - 6); f.t(b.x0 + 60, T + H2 + 34, "灰色：動く前", 15, "slate"); f.t(a.cx, 344, "剛域は重なりより短く取ることが多い。長さは規準で確認", 15, "slate", maxw=a.w - 6); f.t(b.cx, 344, "柱や壁の頭が、床と一緒に動くと考える", 15, "slate", maxw=b.w - 6); F.append(f)


def f11():
    f = Fig("mdl11_kabe", 420, "面である耐力壁も、線の部材に置き換えて骨組の中に入れられます。", "壁と同じくらい水平に変形しにくくなるように、置き換える部材の性質を決めます。")
    ps = f.panels(["実物の耐力壁", "ブレースに置き換え", "壁の要素に置き換え"], ["n", "t", "t"])
    for i, p in enumerate(ps):
        xl, xr, yt, yb = p.cx - 62, p.cx + 78, 126, 264
        f.hload(xl - (12 if i == 0 else 6), yt, 48, "水平力", size=16, lpos="above")
        if i == 0:
            f.rect(xl, yt, xr - xl, yb - yt, "#dfe7ee", "slate", 1.6); f.t((xl + xr) / 2, (yt + yb) / 2, "壁", 21, "navy", True)
            for x in (xl, xr): f.rect(x - 11, yt - 12, 22, yb - yt + 12, CONC2, "slate", 2)
            f.rect(xl - 11, yt - 12, xr - xl + 22, 24, CONC2, "slate", 2); f.hatch((xl + xr) / 2, yb, xr - xl + 40)
        else:
            if i == 1:
                f.line(xl, yb, xr, yt, "teal", 5); f.line(xl, yt, xr, yb, "teal", 5); f.line(xl, yb, xl, yt, "navy", 6); f.line(xr, yb, xr, yt, "navy", 6); f.beam(xl - 3, xr + 3, yt, 6)
                for x in (xl, xr): f.support("pin", x, yb + 3)
                for x in (xl, xr): f.node(x, yt, 5.5)
            else:
                m = (xl + xr) / 2
                for x in (xl, xr): f.line(x, yb, x, yt, "navy", 5)
                f.beam(xl - 6, xr + 6, yt, 13, "teal"); f.beam(xl - 6, xr + 6, yb, 13, "teal"); f.line(m, yt, m, yb, "teal", 9)
                for x in (xl, xr): f.node(x, yt + 13, 5); f.node(x, yb - 13, 5)
                f.hatch(m, yb + 8, xr - xl + 40); f.t(m + 12, (yt + yb) / 2 - 12, "壁の柱", 15.5, "teald", True, "l"); f.leader(m + 20, yb - 34, m + 34, yb - 5, "teal"); f.t(m + 6, yb - 46, "剛な梁", 15.5, "teald", True, "l"); f.t(xl + 34, yt + 38, "両わき", 15, "navy", True); f.t(xl + 34, yt + 58, "の柱", 15, "navy", True); f.leader(xl + 24, yt + 70, xl + 1, yt + 90, "navy")
        f.t(p.cx + 4, 316, ["面で水平力を受ける", "斜めの2本で受ける", "中央の1本に性質をまとめる"][i], 16.5, "navy", True, maxw=p.w - 6)
    F.append(f)


def f12():
    f = Fig("mdl12_zatsuheki", 452, "雑壁や地盤が骨組に与える影響も、線やばねで表せます。", "雑壁は柱の動ける長さを変え、地盤のやわらかさは足元の沈み方を変えます。")
    a, b = f.panels(["雑壁：柱に取り付く腰壁", "基礎：地盤をばねで表す"], ["n", "n"])
    yt, yb, ys = 118, 268, 210
    x0, x1 = a.x0 + 36, a.x0 + 166
    f.rect(x0, ys, x1 - x0, yb - ys, "#ecd9b8", "#8a6a3a", 1.8); f.t((x0 + x1) / 2, (ys + yb) / 2, "腰壁", 17, "navy", True); f.t((x0 + x1) / 2, (yt + ys) / 2 + 4, "窓", 16, "slate")
    for x in (x0, x1): f.rect(x - 9, yt - 9, 18, yb - yt + 9, CONC, "slate", 2)
    f.rect(x0 - 9, yt - 9, x1 - x0 + 18, 18, CONC, "slate", 2); f.hatch((x0 + x1) / 2, yb, 176)
    to_right(f, a.x0 + 194, 190, 34); X0, X1 = a.x0 + 262, a.x0 + 374
    for x in (X0, X1): f.line(x, yt, x, yb, "navy", 5); f.line(x, ys, x, yb, "teal", 13); f.support("fix", x, yb + 1, s=0.85)
    f.beam(X0 - 2, X1 + 2, yt, 5)
    for x in (X0, X1): f.rigid(x, yt, 12)
    f.t((X0 + X1) / 2, (ys + yb) / 2, "曲がらない", 15.5, "teald", True, maxw=92); f.vdim(X1 + 16, yt, ys, "動ける", size=15); f.t(X1 + 25, (yt + ys) / 2 + 20, "長さ", 15, "slate", a="l")
    f.t(a.cx, 312, "柱の動ける長さが短くなる", 17, "navy", True); f.t(a.cx, 340, "短い柱には、せん断力が集まりやすい", 15.5, "slate")
    x0, x1 = b.x0 + 46, b.x0 + 176; ff = 236
    f.rect(b.x0 + 8, ff + 1, 206, 52, "#efe6d2", None); f.rect(x0, ff - 18, x1 - x0, 19, CONC, "slate", 2)
    for x in (x0, x1): f.rect(x - 9, yt - 9, 18, ff - yt + 14, CONC, "slate", 2); f.rect(x - 32, ff + 2, 64, 23, CONC2, "slate", 2); f.t(x, ff + 13.5, "基礎", 14.5, "navy")
    f.rect(x0 - 9, yt - 9, x1 - x0 + 18, 18, CONC, "slate", 2); f.t((x0 + x1) / 2, ff + 39, "地盤", 16.5, "#6f5328", True); f.t((x0 + x1) / 2, ff - 32, "基礎梁", 15.5, "slate")
    to_right(f, b.x0 + 230, 190, 34); X0, X1 = b.x0 + 302, b.x0 + 414
    for x in (X0, X1): f.line(x, yt, x, ff, "navy", 5); spring(f, x, ff + 2, ff + 38); f.hatch(x, ff + 39, 44)
    f.beam(X0 - 2, X1 + 2, yt, 5); f.beam(X0, X1, ff, 5)
    for x in (X0, X1): f.rigid(x, yt, 12); f.rigid(x, ff, 12)
    f.t((X0 + X1) / 2, ff + 22, "ばね", 16.5, "teald", True); f.t((X0 + X1) / 2, 88, "水平方向の支えは省略", 14.5, "slate"); f.t((X0 + X1) / 2, ff - 14, "基礎梁", 15.5, "slate")
    f.t(b.cx, 312, "やわらかい地盤ほど、ばねも弱くする", 17, "navy", True); f.t(b.cx, 340, "沈み方の差が、骨組に与える力も計算できる", 15.5, "slate", maxw=b.w - 6); F.append(f)


def f13():
    f = Fig("mdl13_yoimodel", 452, "よいモデルでは、荷重が地面まで届く道筋が実物と同じです。", "梁の上に柱が立つ場合、柱が運んできた力 P は、必ず下の梁を通ります。")
    a, b, c = f.panels(["実物：梁の上に立つ柱", "道筋が切れたモデル", "道筋が合ったモデル"], ["n", "r", "t"])
    bm = Beam(6, SS(6), [("P", 3, 30, "P")]).solve(); y = 206
    x0, x1 = a.x0 + 40, a.x1 - 40; f.load(a.cx, 126, 24, "P", size=17)
    f.rect(a.cx - 10, 126, 20, y - 11 - 126, CONC, "slate", 2)
    for x in (x0, x1): f.rect(x - 11, y - 11, 22, 72, CONC, "slate", 2)
    f.rect(x0 - 11, y - 11, x1 - x0 + 22, 22, CONC, "slate", 2); f.hatch(a.cx, y + 62, a.w - 30)
    f.line(a.cx, 148, a.cx, y, "orange", 3, "6 5"); f.arrow(a.cx - 8, y, x0, y, "orange", 3, 11, dash="6 5"); f.arrow(a.cx + 8, y, x1, y, "orange", 3, 11, dash="6 5")
    for x in (x0, x1): f.arrow(x, y + 14, x, y + 56, "orange", 3, 11)
    f.t(a.cx, y + 34, "力の道筋", 16, "orange", True)
    for p, good in ((b, 0), (c, 1)):
        X0, X1 = p.x0 + 44, p.x1 - 44
        if good:
            f.load(p.cx, 126, 24, "P", size=17); f.line(p.cx, 126, p.cx, y, "navy", 5); f.beam(X0, X1, y); f.support("pin", X0, y + 3); f.support("roller", X1, y + 3); f.beam_diag(bm, X0, X1, 276, 42, "M", labels=None, name=False)
            f.t(p.cx, 344, "P が梁を曲げる", 17, "teald", True); f.check(p.x0 + 20, 96)
        else:
            f.load(p.cx, 114, 24, "P", size=17); f.line(p.cx, 114, p.cx, 160, "navy", 5); f.support("fix", p.cx, 160, c="red"); f.beam(X0, X1, y); f.support("pin", X0, y + 3); f.support("roller", X1, y + 3); f.line(X0, 276, X1, 276, "navy", 2.6)
            f.t(p.cx + 34, 146, "実物にない支点", 15, "red", True, "l"); f.t(p.cx, 300, "M ＝ 0 になってしまう", 16, "red"); f.t(p.cx, 344, "P が梁に伝わらない", 17, "red", True); f.cross(p.x0 + 20, 96)
    F.append(f)


def f14():
    f = Fig("mdl14_machigai", 577, "荷重は「1回だけ・受け持つ幅だけ」数え、接合部は実物の固さを見て決めます。")
    ps = f.panels(["荷重を二重に数える", "負担幅を全幅で取る", "固い接合部をピンとみる"])
    for p in ps: f.cross(p.x0 + 18, 86, 7); f.check(p.x0 + 18, 304, 9); f.line(p.x0 + 6, 280, p.x1 - 6, 280, "line", 1.3)
    p = ps[0]; X0, X1 = p.x0 + 46, p.x1 - 46
    y = 172; f.udl(X0, X1, y - 3, 20, None); f.beam(X0, X1, y, 6); f.support("pin", X0, y + 3, s=0.8); f.support("roller", X1, y + 3, s=0.8); f.load(p.cx, y - 3, 58, "小梁から 45 kN", w=5.4, size=16, c="red"); f.t(X0 - 14, 130, "床 15 kN/m", 15, "orange", True, "l")
    f.t(p.cx, 247, "床の重さを2回数えている", 15.5, "slate")
    y = 394; f.beam(X0, X1, y, 6); f.support("pin", X0, y + 3, s=0.8); f.support("roller", X1, y + 3, s=0.8); f.load(p.cx, y - 3, 42, "小梁から 45 kN", w=5.4, size=16); f.t(p.cx, 465, "床の荷重は小梁から届く分だけ", 16.5, "teald", True, maxw=p.w - 6); f.t(p.cx, 487, "（一方向の床の場合）", 15, "slate", maxw=p.w - 6)
    for y in (172, 394):
        f.line(p.cx, y + 8, p.cx, y + 47, "slate", 1.1, op=0.7); f.dim(X0, p.cx, y + 42, "3 m", size=15); f.dim(p.cx, X1, y + 42, "3 m", size=15)
    p = ps[1]; d = 96
    for y, full in ((157, 1), (379, 0)):
        for k in (-1, 0, 1):
            f.hsec(p.cx + k * d, y + 27, 40, 26, 4, 5, STEEL if k else "#fbe3cf")
        f.rect(p.cx - d - 26, y - 5, 2 * d + 52, 11, CONC, "slate", 1.6); q = d if full else d / 2; f.rect(p.cx - q, y - 5, 2 * q, 11, "#f4c4b8" if full else "#f3b98c", "red" if full else "orange", 1.8)
        f.dim(p.cx - q, p.cx + q, y - 26, "3 ＋ 3 ＝ 6 m" if full else "3 m", "red" if full else "teal", 16, ext=y - 10); f.t(p.cx, 236 if full else 465, "隣の梁までの全部を数えると" if full else "両側から半分ずつ", 15.5, "slate"); f.t(p.cx, 259 if full else 487, "5 × 6 ＝ 30 kN/m（2倍）" if full else "5 × 3 ＝ 15 kN/m", 15.5 if full else 16.5, "slate" if full else "teald", not full)
    p = ps[2]; s = Beam(6, SS(6), [("w", 0, 6, 15)]).solve(); x = Beam(6, FF(6), [("w", 0, 6, 15)]).solve()
    for y, bm in ((158, s), (380, x)):
        joint(f, p.x0 + 56, y, True, 0.8, 50, 54); to_right(f, p.x0 + 125, y, 24); X0, X1 = p.x0 + 168, p.x1 - 20; f.beam_diag(bm, X0, X1, y - 6, 1, "M", labels=None, name=False, scale=0.5)
        if bm is s: f.node(X0, y - 6, 5.5); f.node(X1, y - 6, 5.5); f.t((X0 + X1) / 2, y - 28, "端の M ＝ 0", 15, "red")
        else: f.support("fix", X0, y - 6, "l", 0.7); f.support("fix", X1, y - 6, "r", 0.7)
        f.t(p.cx, 236 if bm is s else 465, "フランジまで溶接したのに" if bm is s else "固定に近いとみて", 15.5, "slate"); f.t(p.cx, 259 if bm is s else 487, "端の曲げを見落とす" if bm is s else "端の曲げも計算に入れる", 15.5 if bm is s else 16.5, "slate" if bm is s else "teald", bm is x, maxw=p.w - 6)
    F.append(f)


def f15():
    f = Fig("mdl15_mondai", 370); p = f.panels("練習問題：色を付けた小梁をモデル化して、曲げモーメントの最大値を求めよう", ["o"], bottom=370)[0]
    s = 48; x0 = 250; x1 = x0 + 8 * s; yt = 84; Y = lambda k: yt + k * 2.5 * 32
    f.rect(x0, yt, x1 - x0, 2 * 2.5 * 32 + 40, "#f7f3ea", None)
    for x in (x0, x1): f.line(x, yt - 8, x, Y(2) + 48, "slate", 9)
    for k in range(3): f.beam(x0 + 4, x1 - 4, Y(k) + 20, 9 if k == 1 else 5, "orange" if k == 1 else "#7e93a8")
    f.t((x0 + x1) / 2, Y(1) - 20, "床 6 kN/m^2", 18, "navy", True); f.t((x0 + x1) / 2, Y(1) + 46, "求める小梁（両端はピン接合）", 17, "orange", True)
    for k in (0, 1): f.vdim(x1 + 30, Y(k) + 20, Y(k + 1) + 20, "2.5 m", ext=x1 + 10)
    f.t(x0 - 18, Y(1) + 20, "大梁", 17, "navy", True, "r"); f.t(x1 + 90, Y(1) + 20, "上から見た図", 16, "slate", a="l"); f.dim(x0, x1, Y(2) + 78, "大梁の中心から中心まで 8 m", ext=Y(2) + 54); F.append(f)


def f16():
    f = Fig("mdl16_kaitou", 516, "荷重は 15 kN/m、最大の曲げモーメントは中央で 120 kN・m です。", "確かめ：荷重の合計 15 × 8 ＝ 120 kN は、反力の合計 60 ＋ 60 ＝ 120 kN と合います。")
    b = Beam(8, SS(8), [("w", 0, 8, 15, "6 × 2.5 ＝ 15 kN/m")]).solve(); X0, X1 = 200, 740; r = f.beam_load(b, X0, X1, 80, react="num", react_L=28, w_h=30); X = r["X"]; f.line(X(4), 90, X(4), 336, "slate", 1.3, "5 5")
    f.beam_diag(b, X0, X1, 246, 42, "Q", labels=[(0, "60 kN", 34, -16), (8, "−60 kN", -34, 16)]); f.beam_diag(b, X0, X1, 336, 60, "M"); f.t(X1 + 34, 246, "中央で Q ＝ 0", 16, "blue", a="l"); f.t(X1 + 34, 336, "15 × 8^2 ÷ 8", 16, "red", a="l"); f.t(X1 + 34, 360, "＝ 120", 16, "red", a="l"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13, f14, f15, f16): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
