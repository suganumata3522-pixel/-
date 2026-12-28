# -*- coding: utf-8 -*-
"""仮想仕事法 — 図版。本物の荷重・M図＝橙と赤、仮の荷重・m図＝青で統一。図はすべて計算結果か式から描く"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from mech import Beam, Frame, val
F = []
SS = [(0, "pin"), (6, "roller")]; CL = [(0, "fix")]


# ───── 自分用の部品 ─────
def bd(f, b, x0, x1, y, scale, virt=False):
    """梁の M図（赤）／仮の m図（青）。＋（下側引張）を下へ描く"""
    c, fl = (BLUE, F_Q) if virt else (RED, F_M); X = lambda v: x0 + (x1 - x0) * v / b.L
    pts = [(X(a), y + v * scale) for a, v in zip(b.x, b.M)]
    f.poly([(x0, y)] + pts + [(x1, y)], fl, None); f.poly([(x0, y)] + pts + [(x1, y)], "none", c, 2.6, closed=False); f.line(x0, y, x1, y, "navy", 2.6)


def vbeam(f, b, x0, x1, y, L=44, label="1", w=7, s=1.0):
    """仮の荷重（青）だけが載った梁"""
    X = lambda v: x0 + (x1 - x0) * v / b.L; f.beam(x0, x1, y, w)
    for x, k in b.supports: f.support(k, X(x), y if k == "fix" else y + w / 2, side="l" if k == "fix" else "b", s=s)
    for ld in b.loads:
        if ld[0] == "P": f.load(X(ld[1]), y - w / 2, L, label, "blue", size=20)
        else: f.moment(X(ld[1]), y, 22, ld[2] < 0, label, "blue", size=20)
    return X


def fd(v, r, scale, virt=False):
    """骨組の M図／m図。引張側に描く。塗りは半透明、輪郭は全部材の塗りの上に重ねる（角で重なっても両方見える）"""
    c = BLUE if virt else RED; geo = []
    for mem in v.fr.members:
        I, x0, y0, cc, s = v._geo(r, mem); base, tip = [], []
        for a, q in zip(I["x"], I["M"]):
            X, Y = v.P(x0 + a * cc, y0 + a * s); d = q * scale; base.append((X, Y)); tip.append((X + s * d, Y + cc * d))
        if max(abs(q) for q in I["M"]) > 1e-6: geo.append([base[0]] + tip + [base[-1]])
    for g in geo: v.f.poly(g, c, None, op=0.17)
    for g in geo: v.f.poly(g, "none", c, 2.4, closed=False)


def heads(f, hs, tones, **kw):
    """見出し帯。r＝本物（薄い赤） b＝仮（薄い青） t＝結果（薄い緑） n＝どちらでもない"""
    k = len(f.o); ps = f.panels(hs, ["o" if t == "b" else t for t in tones], **kw)
    for i in range(k, len(f.o)): f.o[i] = f.o[i].replace("#fdefe3", "#dfecf8").replace("#b24d0c", "#185f98")
    return ps


def shape(f, x, y, w, h, fn, c, fl, n=40):
    """高さ関数 fn(t), t=0..1 を基線の下へ描く"""
    pts = [(x + w * i / n, y + h * fn(i / n)) for i in range(n + 1)]
    f.poly([(x, y)] + pts + [(x + w, y)], fl, c, 2.4); f.line(x, y, x + w, y, "navy", 2.6)


def spring(f, x, y0, y1, c="teal", n=7, a=11):
    e = 12; pts = [(x, y0), (x, y0 + e)]; h = (y1 - y0 - 2 * e) / n
    for i in range(n): pts.append((x + (a if i % 2 == 0 else -a), y0 + e + h * (i + 0.5)))
    f.curve(pts + [(x, y1 - e), (x, y1)], c, 3)


def rahmen(P):
    fr = Frame().node("A", 0, 0).node("C", 0, 4).node("D", 6, 4).node("B", 6, 0)
    for m, i, j in (("AC", "A", "C"), ("CD", "C", "D"), ("DB", "D", "B")): fr.member(m, i, j, EA=1e7)
    return fr.support("A", "pin").support("B", "roller").nodal("C", fx=P)


def truss(P):
    fr = Frame().node("A", 0, 0).node("B", 6, 0).node("C", 3, 4)
    for m, i, j in (("AC", "A", "C"), ("CB", "C", "B"), ("AB", "A", "B")): fr.member(m, i, j, hinge_i=True, hinge_j=True)
    return fr.support("A", "pin").support("B", "roller").nodal("C", fy=-P)


# ───── 図 ─────
def f01():
    f = Fig("ksg01_toha", 386, "知りたい点に「大きさ1の力」を仮にかけて、変位を求めます。", "左の本物の曲げと、右の仮の曲げを掛けて足すと、C点の下がり δ が出ます。")
    a, b = heads(f, ["本物の荷重：C点の下がり δ を知りたい", "仮の荷重：C点に 1 の力だけをかける"], "rb"); y = 158
    bm = Beam(6, SS, [("P", 2, 30, "P")]).solve(); X0, X1 = a.x0 + 58, a.x1 - 58; X = f.beam_load(bm, X0, X1, y, P_len=42)["X"]
    f.beam_defl(bm, X0, X1, y + 3, 62); yc = y + 3 - bm.at("v", 4) / max(abs(v) for v in bm.v) * 62; f.vdim(X(4), y + 5, yc, "δ", "orange", 20); f.circle(X(4), y, 6, "orange", "white", 2); f.t(X(4), y - 22, "C", 19, "navy", True)
    f.t(a.cx, 262, "破線：荷重でたわんだ形", 16, "orange")
    bv = Beam(6, SS, [("P", 4, 1)]).solve(); X0, X1 = b.x0 + 58, b.x1 - 58; X = vbeam(f, bv, X0, X1, y, 42); f.t(X(4) + 22, y - 22, "C", 19, "navy", True); f.circle(X(4), y, 6, "orange", "white", 2)
    f.t(X(2), y - 22, "P は載せない", 16, "slate"); f.t(b.cx, 232, "同じ梁・同じ支点のまま", 17, "blue", True); f.t(b.cx, 262, "知りたい所に、知りたい向きで", 17, "blue", True); F.append(f)


def f02():
    f = Fig("ksg02_bane", 478, "棒の先の下がり 30 mm は、「3 × 10 mm」で求められます。", "3 は仮の力 1 によるばねの力、10 mm は本物の荷重によるばねの伸びです。")
    ps = heads(f, ["本物：10 kN を載せる", "仮：先端に 1 をかける", "結果：先端は 30 mm 下がる"], "rbt"); y = 214; yc = 92
    for i, p in enumerate(ps):
        x0 = p.x0 + (46 if i < 2 else 34); s = 62; X = lambda v: x0 + s * v
        if i < 2:
            f.hatch(X(1), yc, 54, side="t"); spring(f, X(1), yc, y - 4); f.beam(X(0), X(3), y, 8); f.support("pin", X(0), y + 4)
            f.t(X(0) - 20, y - 14, "A", 18, "navy", True)
            if i == 0: f.load(X(2), y - 4, 44, "10 kN"); f.t(X(1) + 18, 118, "k ＝ 2000 kN/m", 15.5, "teald", True, "l")
            else: f.load(X(3), y - 4, 44, "1", "blue", size=20)
            for k in range(3): f.dim(X(k), X(k + 1), 278, "1 m", size=15, ext=268)
            f.t(p.cx, 322, "ばねの力　20 kN" if i == 0 else "ばねの力　3", 18, "teald", True); f.t(p.cx, 350, "10 × 2 ÷ 1 ＝ 20" if i == 0 else "1 × 3 ÷ 1 ＝ 3", 16.5, "slate")
            f.t(p.cx, 378, "伸び　10 mm" if i == 0 else "伸びは計算しない", 16.5, "slate")
        else:
            k = 2.4; f.hatch(X(1), yc, 54, side="t"); spring(f, X(1), yc, y + 10 * k - 4); f.line(X(0), y, X(3), y, "slate", 2, "6 5"); f.mem((X(0), y), (X(3), y + 30 * k), 8); f.support("pin", X(0), y + 4)
            f.t(X(0) - 20, y - 14, "A", 18, "navy", True); f.vdim(X(3) + 12, y, y + 30 * k, "30 mm", "orange", 16); f.line(X(1), y + 10 * k, X(1) + 42, y + 10 * k, "slate", 1.3); f.vdim(X(1) + 34, y, y + 10 * k, "", "orange"); f.t(X(1) + 34, y - 17, "10 mm", 16, "orange", a="l")
            f.t(p.cx, 322, "3 × 10 mm ＝ 30 mm", 19, "teald", True); f.t(p.cx, 350, "先端は、ばねの位置の", 16.5, "slate"); f.t(p.cx, 378, "3倍動く", 16.5, "slate")
    F.append(f)


def f03():
    f = Fig("ksg03_shigoto", 400, "先に載っている力は、大きさを変えないまま動くので、仕事に 1/2 が付きません。", "仕事は「力 × 動いた距離」。グラフの塗った面積が、その力のした仕事です。")
    a, b = heads(f, ["0 から少しずつ増やす力（本物の荷重 P）", "先に載っている力（仮の力 1）"], "rb")
    for p, k in ((a, 0), (b, 1)):
        ox, oy = p.x0 + 110, 260; w, h = 200, 120
        f.poly([(ox, oy), (ox + w, oy - h), (ox + w, oy)] if k == 0 else [(ox, oy), (ox, oy - h * 0.72), (ox + w, oy - h * 0.72), (ox + w, oy)], "#fbeee2" if k == 0 else F_Q, "orange" if k == 0 else "blue", 2.6)
        f.arrow(ox, oy, ox + w + 60, oy, "slate", 2, 10); f.arrow(ox, oy, ox, oy - h - 40, "slate", 2, 10); f.t(ox - 10, oy - h - 32, "力", 17, "slate", a="r"); f.t(ox + w + 66, oy, "動いた距離", 15, "slate", a="l", maxw=80)
        if k == 0: f.line(ox, oy - h, ox + w, oy - h, "slate", 1.3, "5 5"); f.t(ox - 12, oy - h, "P", 19, "orange", True, "r"); f.t(ox + 136, oy - 34, "面積 P×Δ÷2", 17, "orange", True); f.t(ox + w, oy + 20, "Δ", 18, "orange", True)
        else: f.t(ox - 12, oy - h * 0.72, "1", 19, "blue", True, "r"); f.t(ox + w / 2, oy - h * 0.36, "面積 1 × δ", 19, "blue", True); f.t(ox + w, oy + 20, "δ", 19, "orange", True)
        f.t(p.cx, 302, "Δ：荷重 P の載っている点が動く距離" if k == 0 else "δ：本物の荷重で、仮の力の点が動く距離", 15.5, "slate")
    F.append(f)


def f04():
    f = Fig("ksg04_kizami", 424, "梁は、小さな「曲げのばね」が並んだものと考えられます。", "1切れごとの「仮の曲げ m × 本物の曲がり角 dθ」を、端から端まで足します。")
    a, b, c = heads(f, ["梁を細かく切る", "本物の曲げで曲がる角度", "仮の曲げがする仕事"], "nrb")
    X0, X1, y = a.x0 + 36, a.x1 - 36, 176; n = 9; st = (X1 - X0) / n; f.rect(X0, y - 17, X1 - X0, 34, "#e8eef4", "navy", 2.2); f.rect(X0 + 5 * st, y - 17, st, 34, "#f3b38a", "orange", 2.4)
    for i in range(1, n): f.line(X0 + i * st, y - 17, X0 + i * st, y + 17, "slate", 1.3)
    f.support("pin", X0 + 2, y + 18); f.support("roller", X1 - 2, y + 18); f.load(X0 + 3 * st, y - 17, 34, "P"); f.dim(X0 + 5 * st, X0 + 6 * st, y - 32, "", size=15); f.t(X0 + 5.5 * st, y - 52, "dx", 18, "slate", True)
    f.t(a.cx, 262, "1切れの長さが dx", 17, "navy", True); f.t(a.cx, 292, "（とても短い長さ）", 15.5, "slate")

    def piece(cx, yt, yb, wt, wb, R=None):
        """下側が伸び、上側が縮んだ1切れ（両側面は上方の1点 O に向かう）"""
        k = (wb - wt) / 2 / (yb - yt); Oy = yt - wt / 2 / k; r1_, r2_ = math.hypot(wt / 2, yt - Oy), math.hypot(wb / 2, yb - Oy); t = math.atan(k)
        arc = lambda r: [(cx + r * math.sin(-t + 2 * t * i / 20), Oy + r * math.cos(-t + 2 * t * i / 20)) for i in range(21)]
        f.poly(arc(r1_) + arc(r2_)[::-1], "#f9dcc6", "orange", 2.6); return Oy, t
    Oy, t = piece(b.cx, 186, 244, 66, 100); f.line(b.cx, Oy, b.cx - 33, 186, "slate", 1.4, "5 4"); f.line(b.cx, Oy, b.cx + 33, 186, "slate", 1.4, "5 4")
    rr = 58; f.curve([(b.cx + rr * math.sin(-t + 2 * t * i / 16), Oy + rr * math.cos(-t + 2 * t * i / 16)) for i in range(17)], "red", 2.4); f.t(b.cx + 34, Oy + 34, "dθ", 19, "red", True, "l")
    f.moment(b.cx - 78, 216, 19, True, c="red"); f.moment(b.cx + 78, 216, 19, False, c="red"); f.t(b.cx - 112, 216, "M", 19, "red", True); f.t(b.cx + 112, 216, "M", 19, "red", True); f.eq(b.cx, 302, "d\\theta = \\frac{M}{EI}dx", 21, "red")
    piece(c.cx, 166, 224, 66, 100); f.moment(c.cx - 78, 196, 19, True, c="blue"); f.moment(c.cx + 78, 196, 19, False, c="blue"); f.t(c.cx - 112, 196, "m", 19, "blue", True); f.t(c.cx + 112, 196, "m", 19, "blue", True)
    f.t(c.cx, 100, "m がかかったまま、", 16, "slate"); f.t(c.cx, 125, "dθ だけ曲がる", 16, "slate"); f.eq(c.cx, 292, "m \\times \\frac{M}{EI}dx", 22, "teal"); F.append(f)


def f05():
    f = Fig("ksg05_shiki", 452, "式の M と m は、同じ構造に別々の荷重をかけたときの曲げモーメントです。", "M と m がどちらも大きい所の曲がりが、δ に大きく効きます。EI が小さいほど、δ は大きくなります。")
    ps = heads(f, ["M：本物の曲げ", "m：仮の曲げ", "EI：曲がりにくさ", "∫ dx：足し合わせ"], "rbnn", gap=16, size=19, bottom=268)
    bm, bv = Beam(6, SS, [("P", 2, 30, "P")]).solve(), Beam(6, SS, [("P", 4, 1)]).solve()
    p = ps[0]; f.beam_load(bm, p.x0 + 30, p.x1 - 30, 132, P_len=30, sup_s=0.8, w=6); bd(f, bm, p.x0 + 30, p.x1 - 30, 186, 36 / 40); f.t(p.cx, 246, "本物の荷重による M図", 15.5, "red", True, maxw=p.w)
    p = ps[1]; vbeam(f, bv, p.x0 + 30, p.x1 - 30, 132, 30, w=6, s=0.8); bd(f, bv, p.x0 + 30, p.x1 - 30, 186, 36 / (4 / 3), True); f.t(p.cx, 246, "仮の力 1 による m図", 15.5, "blue", True, maxw=p.w)
    p = ps[2]; f.hsec(p.cx - 40, 146, 104, 62, 8, 11); f.line(p.cx - 84, 146, p.cx + 4, 146, "slate", 1.4, "7 4"); f.t(p.cx + 12, 124, "E 材料", 16.5, "navy", True, "l"); f.t(p.cx + 12, 156, "I 断面の形", 16.5, "navy", True, "l"); f.t(p.cx, 246, "かけた値を1つの数で使う", 14.5, "slate", maxw=p.w)
    p = ps[3]; x0, x1 = p.x0 + 26, p.x1 - 26; n = 8; g = lambda t: math.sin(math.pi * t) ** 1.0
    prod = lambda q: bm.at("M", q) * bv.at("M", q); mx_ = max(prod(i / 20) for i in range(121)); st = (x1 - x0) / 12
    for i in range(12): q = 6 * (i + 0.5) / 12; f.rect(x0 + st * i, 190 - 92 * prod(q) / mx_, st, 92 * prod(q) / mx_, "#e3ddf0", "slate", 1.4)
    f.line(x0, 190, x1, 190, "navy", 2.6); f.t(p.cx, 212, "左端から右端まで", 15, "slate"); f.t(p.cx, 246, "細かい帯を足し合わせる", 15.5, "slate", True, maxw=p.w)
    f.eq(470, 322, "\\delta = \\int \\frac{M \\times m}{EI}dx", 28, "navy"); F.append(f)


def f06():
    f = Fig("ksg06_kakete", 396, "高い側が同じ三角形どうしなら、M × m の面積は長方形の 1/3 です。", "M × m のグラフは直線にはならず、放物線になります。破線は高さ ab の長方形です。")
    a, b, c = heads(f, ["本物 M（高さ a）", "仮 m（高さ b）", "M × m（高さ ab）"], "rbt"); w, h, y = 190, 120, 232
    for p, fn, cl, fl, s, half in ((a, lambda t: t, "red", F_M, "a", "a/2"), (b, lambda t: t, "blue", F_Q, "b", "b/2"), (c, lambda t: t * t, "teal", F_T, "ab", "ab/4")):
        x = p.cx - w / 2 - 6
        if p is c: f.rect(x, y - h, w, h, "none", "slate", 1.6, dash="6 5")
        shape(f, x, y, w, -h, fn, cl, fl); f.t(x + w + 10, y - h, s, 20, cl, True, "l"); v = fn(0.5); f.line(x + w / 2, y, x + w / 2, y - h * v, cl, 1.6, "4 4"); f.circle(x + w / 2, y - h * v, 4.5, cl, None); f.t(x + w / 2 - 10, y - h * v - 14, half, 17, cl, True, "r"); f.dim(x, x + w, y + 24, "L")
    f.t(c.cx - 6, 288, "塗った面積 ＝ abL/3", 18, "teald", True); f.t(a.cx - 6, 288, "中央の高さは a の半分", 16, "slate"); f.t(b.cx - 6, 288, "中央の高さは b の半分", 16, "slate"); F.append(f)


TRI, REC, REV = lambda t: t, lambda t: 1.0, lambda t: 1 - t
PAR, MID, QUA = lambda t: 4 * t * (1 - t), lambda t: 1 - abs(2 * t - 1), lambda t: t * t
HAYAMI = [("長方形 × 三角形", REC, TRI, "\\frac{1}{2}abL"), ("三角形（高い側が同じ）", TRI, TRI, "\\frac{1}{3}abL"), ("三角形（高い側が反対）", TRI, REV, "\\frac{1}{6}abL"),
          ("中央が山の放物線 × 三角形", PAR, TRI, "\\frac{1}{3}abL"), ("放物線 × 中央が山の三角形", PAR, MID, "\\frac{5}{12}abL"), ("端が高い放物線 × 三角形\n（高い側が同じ）", QUA, TRI, "\\frac{1}{4}abL")]


def f07():
    f = Fig("ksg07_hayami", 530, "形がこの早見図にあれば、積分は掛け算だけで済みます。", "a は M図、b は m図のいちばん大きい値。L は掛け合わせる区間の長さです。"); H = 208
    for k in range(2):
        for p, (nm, m1, m2, e) in zip(f.panels([" " if "\n" in q[0] else q[0] for q in HAYAMI[3 * k:3 * k + 3]], None, y=H * k + 6 * k, bottom=H * (k + 1) + 14 * k, hh=42 + 14 * k, size=18), HAYAMI[3 * k:3 * k + 3]):
            if "\n" in nm: [f.t(p.cx, p.y0 - 10 - 56 + 17 + 23 * i, q, 17, "navy", True) for i, q in enumerate(nm.split("\n"))]
            y = p.y0 + 22; w = 96; xa, xb = p.x0 + 34, p.x1 - 34 - w; shape(f, xa, y, w, 48, m1, "red", F_M); shape(f, xb, y, w, 48, m2, "blue", F_Q); f.t((xa + w + xb) / 2, y + 22, "×", 21, "navy", True)
            for x, fn, s, cl in ((xa, m1, "a", "red"), (xb, m2, "b", "blue")):
                q = {id(REV): 0.04, id(TRI): 0.96, id(QUA): 0.96}.get(id(fn), 0.5); f.t(x + w * q, y + 62, s, 18, cl, True)
            f.eq(p.cx, y + 98, "= " + e, 20, "teal")
    F.append(f)


def f08():
    f = Fig("ksg08_rei1", 452, "先端のたわみは δ ＝ PL^3/(3EI) です。", "どちらも上側が引っ張られるので、M図も m図も上側に描きます。")
    a, b = heads(f, ["本物：先端に P", "仮：先端に 1"], "rb")
    bm, bv = Beam(3, CL, [("P", 3, 10, "P")]).solve(), Beam(3, CL, [("P", 3, 1)]).solve()
    for p, k in ((a, 0), (b, 1)):
        X0, X1, y = p.x0 + 80, p.x1 - 62, 148
        if k == 0: f.beam_load(bm, X0, X1, y, P_len=42)
        else: vbeam(f, bv, X0, X1, y, 42)
        xs = X0 + (X1 - X0) * 0.4; f.dim(xs, X1, 182, "x", size=18, ext=154); by = 296; bd(f, (bm, bv)[k], X0, X1, by, 66 / (30, 3)[k], bool(k)); c = ("red", "blue")[k]
        f.line(xs, by, xs, by - 66 * 0.6, c, 2, "4 4"); f.t(X0 - 12, by - 60, ("PL", "L")[k], 19, c, True, "r"); f.t(X0 - 12, by, ("M図", "m図")[k], 17, c, True, "r"); f.eq(xs + 26, by - 66 * 0.6 - 14, ("M = Px", "m = x")[k], 20, c, "l"); f.t(p.cx, 338, ("先端から x の位置：P × x", "先端から x の位置：1 × x")[k], 16, "slate")
    F.append(f)


def f09():
    f = Fig("ksg09_rei2", 500, "中央のたわみは δ ＝ 5wL^4/(384EI) です。", "左右が対称なので、左半分だけ積分して2倍します。")
    a, b = heads(f, ["本物：等分布荷重 w", "仮：中央に 1"], "rb")
    bm, bv = Beam(6, SS, [("w", 0, 6, 10, "w")]).solve(), Beam(6, SS, [("P", 3, 1)]).solve()
    for p, k in ((a, 0), (b, 1)):
        X0, X1, y = p.x0 + 62, p.x1 - 62, 138; X = lambda v: X0 + (X1 - X0) * v / 6; c = ("red", "blue")[k]
        if k == 0: f.beam_load(bm, X0, X1, y, w_h=28)
        else: vbeam(f, bv, X0, X1, y, 34)
        f.react(X0, y + 34, ("wL/2", "1/2")[k], 24, size=16); f.react(X1, y + 43, ("wL/2", "1/2")[k], 24, size=16); by = 266; B = (bm, bv)[k]; bd(f, B, X0, X1, by, 60 / (45, 1.5)[k], bool(k))
        f.line(X(3), 150, X(3), by + 60, "slate", 1.3, "5 5"); f.dim(X0, X(1.5), by - 20, "x", size=17); f.line(X(1.5), by, X(1.5), by + B.at("M", 1.5) * 60 / (45, 1.5)[k], c, 2, "4 4")
        f.t(X(3), by + 78, ("wL^2/8", "L/4")[k], 18, c, True); f.eq(p.cx, 388, ("M = \\frac{wL}{2}x - \\frac{w}{2}x^2", "m = \\frac{1}{2}x")[k], 19, c); f.t(X0 - 12, by, ("M図", "m図")[k], 17, c, True, "r")
    F.append(f)


def f10():
    f = Fig("ksg10_rei3", 450, "本物も仮も、まず反力を求めてから M図を描きます。", "C点の横の動きが知りたいので、仮の力 1 は C点に、横向きにかけます。")
    a, b = heads(f, ["本物：C点に水平力 12 kN", "仮：C点に水平力 1"], "rb")
    for p, P, k in ((a, 12, 0), (b, 1, 1)):
        fr = rahmen(P); r = fr.solve(); v = f.frame(fr, p.x0 + 128, 250, 34); x, y = v.pt("C"); v.members().supports()
        f.hload(x, y, 46, ("12 kN", "1")[k], ("orange", "blue")[k], size=(18, 20)[k]); v.reacts(r, {"A": (("12 kN", "1")[k], ("8 kN", "2/3")[k]), "B": (None, ("8 kN", "2/3")[k])}, 26, 41)
        for n, dx, dy in (("A", -22, -4), ("C", -4, -20), ("D", 6, -20), ("B", 22, -4)): X, Y = v.pt(n); f.t(X + dx, Y + dy, n, 18, "navy", True)
        X, Y = v.pt("D"); f.vdim(X + 46, Y, v.pt("B")[1], "4 m", ext=X + 34); f.dim(x, X, Y - 40, "6 m", ext=Y - 30); f.t((x + X) / 2 + 22, Y + 92, "EI は一定", 16, "slate")
        X0, Y0 = v.pt("A"); q = (Y0 - Y) * 0.6; f.arrow(x + 20, Y0, x + 20, Y0 - q, "slate", 2, 9); f.line(x, Y0 - q, x + 27, Y0 - q, "slate", 1.3); f.line(x + 5, Y0, x + 27, Y0, "slate", 1.3); f.t(x + 30, Y0 - q / 2, "y", 19, "slate", True, "l")
        q = (X - x) * 0.55; f.arrow(X, Y + 22, X - q, Y + 22, "slate", 2, 9); f.line(X - q, Y, X - q, Y + 29, "slate", 1.3); f.t(X - q / 2, Y + 40, "s", 19, "slate", True)
    F.append(f)


def f11():
    f = Fig("ksg11_rei3m", 420, "C点の横の動きは δ ＝ 640/EI ＝ 20 mm です。", "EI ＝ 32000 kN・m^2 のとき。右の図は、動きを大きく誇張して描いています。")
    a, b, c = heads(f, ["本物の M図", "仮の m図", "結果：変形"], "rbt"); fr = rahmen(12); r = fr.solve(); f1 = rahmen(1); r1_ = f1.solve(); s = 27; oy = 252
    for p, fx, rr, sc, k in ((a, fr, r, 0.62, 0), (b, f1, r1_, 0.62 * 12, 1)):
        v = f.frame(fx, p.x0 + 82, oy, 30); d = 48 * 0.62; fd(v, rr, sc, bool(k)); v.members(6).supports(s=0.85); cl = ("red", "blue")[k]; X, Y = v.pt("C")
        n = ("48", "4")[k]; f.leader(X + d, Y - 20, X + d, Y, cl); f.t(X + d - 8, Y - 32, "柱 " + n, 17, cl, True, "l"); f.leader(X - 16, Y + d, X, Y + d, cl); f.t(X - 21, Y + d, "梁 " + n, 17, cl, True, "r"); f.t(X - 14, Y - 14, "C", 18, "navy", True); f.t(v.pt("D")[0] + 4, Y - 18, "D", 18, "navy", True); f.t(v.pt("B")[0] - 12, (Y + oy) / 2 + 26, "0", 17, cl, True, "r"); f.t(X - 12, Y + 72, "柱", 16, "slate", a="r"); f.t((X + v.pt("D")[0]) / 2 + 16, Y - 18, "梁", 16, "slate")
    v = f.frame(fr, c.x0 + 56, oy, s); v.members(6, "#b7c3cf").supports(s=0.85); u = r.disp_node["C"][0]; mag = 44 / u; v.defl(r, mag); x, y = v.pt("C"); f.arrow(x, y - 20, x + 44, y - 20, "orange", 3, 10); f.t(x + 52, y - 21, "δ ＝ 20 mm", 18, "orange", True, "l"); f.circle(x + 44, y, 4.5, "orange", None); f.t(x - 14, y - 12, "C", 18, "navy", True)
    f.t(a.cx, 318, "内側が引張（単位は kN・m）", 16, "slate"); f.t(b.cx, 318, "こちらも内側が引張", 16, "slate"); f.t(c.cx, 318, "右の柱脚もローラーで横へ動く", 16, "slate"); F.append(f)


def f12():
    f = Fig("ksg12_kaku", 416, "たわみ角がほしいときは、力の代わりにモーメント 1 をかけます。", "先端のたわみ角は θ ＝ PL^2/(2EI)。m ＝ 1 なので、M図の面積 PL^2/2 を EI で割るだけです。")
    a, b, c = heads(f, ["知りたいのは先端の角度 θ", "本物の M図", "仮：先端にモーメント 1"], "rrb"); bm = Beam(3, CL, [("P", 3, 10, "P")]).solve(); bv = Beam(3, CL, [("M", 3, -1)]).solve()
    X0, X1, y = a.x0 + 40, a.x1 - 70, 160; f.beam(X0, X1, y, 6, "#b7c3cf"); f.support("fix", X0, y, "l"); f.beam_defl(bm, X0, X1, y, 56); xe, ye = X1, y + 56; sl = bm.at("th", 3) / abs(bm.at("v", 3)) * 56 * 3 / (X1 - X0); f.line(xe - 70, ye + 70 * sl, xe + 60, ye - 60 * sl, "red", 2); f.line(xe, ye, xe + 62, ye, "slate", 1.6, "5 4")
    t = math.atan(-sl); f.curve([(xe + 46 * math.cos(t * i / 10), ye + 46 * math.sin(t * i / 10)) for i in range(11)], "red", 2.4); f.t(xe + 60, ye + 17, "θ", 20, "red", True, "l"); f.load(X1, y - 3, 34, "P"); f.t(a.cx, 294, "赤い線：先端での接線", 16, "red")
    X0, X1 = b.x0 + 62, b.x1 - 36; f.beam_load(bm, X0, X1, 140, P_len=32, sup_s=0.8); bd(f, bm, X0, X1, 252, 58 / 30); f.t(X0 - 10, 200, "PL", 18, "red", True, "r"); f.eq(X0 + 82, 200, "M = Px", 19, "red", "l"); f.t(b.cx, 294, "三角形の面積は PL^2/2", 16, "slate")
    X0, X1 = c.x0 + 58, c.x1 - 52; vbeam(f, bv, X0, X1, 140, s=0.8); bd(f, bv, X0, X1, 252, 40, True); f.t(X0 - 12, 214, "1", 19, "blue", True, "r"); f.eq((X0 + X1) / 2, 232, "m = 1", 19, "blue"); f.t(c.cx, 294, "どの位置でも 1（一定）", 16, "slate"); F.append(f)


def f13():
    f = Fig("ksg13_truss", 502, "トラスは、曲げの代わりに軸力を掛けて足します。", "C点の下がりは δ ＝ 380/EA。EA ＝ 200000 kN なら 1.9 mm です。")
    a, b = heads(f, ["本物の軸力 N（80 kN を載せる）", "仮の軸力 n（1 を載せる）"], "rb")
    for p, P, k in ((a, 80, 0), (b, 1, 1)):
        fr = truss(P); r = fr.solve(); v = f.frame(fr, p.x0 + 118, 276, 37); A, B, C_ = v.pt("A"), v.pt("B"), v.pt("C")
        for m, i, j in (("AC", A, C_), ("CB", C_, B), ("AB", A, B)): f.mem(i, j, 6, "purple" if val(r, m, "N", 0) < 0 else "teal")
        v.supports(); [f.node(*q) for q in (A, B, C_)]; f.load(C_[0], C_[1] - 6, 34, ("80 kN", "1")[k], ("orange", "blue")[k], lside="r", size=19)
        fm = lambda q: f"{q:+.4g}".replace("-", "−").replace("+", "＋"); mx, my = (A[0] + C_[0]) / 2, (A[1] + C_[1]) / 2; f.t(mx - 16, my - 8, fm(val(r, "AC", "N", 0)), 19, "purple", True, "r"); f.t((B[0] + C_[0]) / 2 + 16, my - 8, fm(val(r, "CB", "N", 0)), 19, "purple", True, "l"); f.t(C_[0], A[1] - 18, fm(val(r, "AB", "N", 0)), 19, "teald", True)
        f.t(A[0] - 24, A[1] - 6, "A", 18, "navy", True); f.t(B[0] + 24, B[1] - 6, "B", 18, "navy", True); f.t(C_[0] - 20, C_[1] - 10, "C", 18, "navy", True); f.react(A[0], 313, ("40 kN", "0.5")[k], 22, size=16); f.react(B[0], 321, ("40 kN", "0.5")[k], 22, size=16)
        f.dim(A[0], B[0], 376, "6 m"); f.vdim(B[0] + 58, C_[1], A[1], "4 m", ext=B[0] + 48); f.t(C_[0], 402, "紫：圧縮（−）　緑：引張（＋）", 15, "slate")
    F.append(f)


def f14():
    f = Fig("ksg14_machigai", 512, "かける位置と向き・符号・かけるものの種類を、計算の前と後に見直します。")
    ps = f.panels(["1 をかける向き", "符号", "たわみ角のとき"])
    for p in ps: f.cross(p.x0 + 18, 88, 7); f.check(p.x0 + 18, 278, 9); f.line(p.x0 + 6, 256, p.x1 - 6, 256, "line", 1.3)
    p = ps[0]; fr = rahmen(1); f.t(p.cx + 8, 88, "横の動きが知りたいのに縦へ", 16, "slate", maxw=p.w - 50); f.t(p.cx + 8, 278, "知りたい向きと同じ横へ", 16.5, "teald", True)
    for oy, k in ((212, 0), (408, 1)):
        v = f.frame(fr, p.x0 + 96, oy, 19); v.members(6).supports(s=0.75); x, y = v.pt("C")
        if k: f.hload(x, y, 32, "1", "blue", size=19)
        else: f.load(x, y - 3, 22, "1", "blue", size=19, lside="r")
    p = ps[1]; S2 = [(0, "pin"), (4, "roller")]; bm = Beam(6, S2, [("P", 6, 10)]).solve(); bv = Beam(6, S2, [("P", 2, 1)]).solve(); X0, X1 = p.x0 + 44, p.x1 - 36; X = lambda v: X0 + (X1 - X0) * v / 6
    f.t(p.cx + 8, 88, "引張側を見ずに、全部 ＋ で足す", 16, "slate", maxw=p.w - 50); y = 172; bd(f, bm, X0, X1, y, 1.9); bd(f, bv, X0, X1, y, 38, True); f.t(X(0.2), y - 34, "M は上側", 16, "red", True, "l"); f.t(X(3.4), y + 38, "m は下側", 16, "blue", True, "l"); f.t(p.cx, 236, "本当は、掛けると − になる", 16, "slate")
    f.t(p.cx + 8, 278, "− になったら、1 と逆向き", 16.5, "teald", True, maxw=p.w - 50); y = 378; f.beam(X0, X1, y, 5, "#b7c3cf"); f.support("pin", X0, y + 3, s=0.8); f.support("roller", X(4), y + 3, s=0.8); f.load(X(6), y - 3, 34, "P"); mv = max(abs(q) for q in bm.v); f.beam_defl(bm, X0, X1, y, 46); f.arrow(X(2), y - 14, X(2), y - 48, "orange", 3.4, 10); f.t(X(2) + 12, y - 40, "中央は上がる", 16, "orange", True, "l", maxw=100); f.t(p.cx - 10, 432, "破線：たわんだ形", 15, "orange")
    p = ps[2]; bw = Beam(3, CL, [("P", 3, 1)]).solve(); bM = Beam(3, CL, [("M", 3, -1)]).solve(); X0, X1 = p.x0 + 60, p.x1 - 60
    f.t(p.cx + 8, 88, "力 1 をかける", 16, "slate"); vbeam(f, bw, X0, X1, 176, 36, s=0.9); f.t(p.cx, 236, "これで出るのは、たわみ δ", 16, "slate"); f.t(p.cx + 8, 278, "モーメント 1 をかける", 16.5, "teald", True); vbeam(f, bM, X0, X1, 368, s=0.9); f.t(p.cx, 432, "これで、たわみ角 θ が出る", 16, "slate"); F.append(f)


def f15():
    f = Fig("ksg15_mondai", 290); f.panels("練習問題：先端 B の、たわみ δ とたわみ角 θ を求めよう", ["o"], bottom=290)
    b = Beam(3, CL, [("w", 0, 3, 10, "w")]).solve(); X0, X1 = 230, 710; u = f.udl; f.udl = lambda q0, q1, *r, **o: u(q0 + 10, q1, *r, **o); f.beam_load(b, X0, X1, 156, w_h=34); del f.udl; f.t(X0 - 26, 156, "A", 19, "navy", True); f.t(X1 + 22, 156, "B", 19, "navy", True); f.dim(X0, X1, 222, "L", size=18, ext=196); f.t(470, 256, "EI は一定。w は長さあたりの荷重", 16, "slate"); F.append(f)


def f16():
    f = Fig("ksg16_kaitou", 440, "たわみは δ ＝ wL^4/(8EI)、たわみ角は θ ＝ wL^3/(6EI) です。", "x は先端 B から測ります。本物の M図は共通で、仮の m図だけを取り替えます。")
    ps = heads(f, ["本物の M図", "たわみ用の m図", "たわみ角用の m図"], "rbb"); bs = [Beam(3, CL, [("w", 0, 3, 10, "w")]).solve(), Beam(3, CL, [("P", 3, 1)]).solve(), Beam(3, CL, [("M", 3, -1)]).solve()]
    for k, (p, b, h, s, e, tx) in enumerate(zip(ps, bs, (62, 62, 34), ("wL^2/2", "L", "1"), ("M = \\frac{1}{2}wx^2", "m = x", "m = 1"), ("端が高い放物線", "先端に力 1", "先端にモーメント 1"))):
        X0, X1 = p.x0 + 72, p.x1 - 46; c = "blue" if k else "red"
        if k: vbeam(f, b, X0, X1, 140, 32, s=0.8)
        else: u = f.udl; f.udl = lambda q0, q1, *r, u=u, **o: u(q0 + 10, q1, *r, **o); f.beam_load(b, X0, X1, 140, w_h=28, sup_s=0.8); del f.udl
        by = 262; bd(f, b, X0, X1, by, h / max(abs(q) for q in b.M), bool(k)); f.t(X0 - 10, by - h + 6, s, 18, c, True, "r"); f.eq(p.cx + 14, 304, e, 20, c); f.t(p.cx + 14, 340, tx, 16, "slate")
    F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13, f14, f15, f16): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
