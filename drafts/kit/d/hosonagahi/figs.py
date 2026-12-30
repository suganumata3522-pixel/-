# -*- coding: utf-8 -*-
"""細長比 — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from kb import *
F = []
E = 205000.0
SCR = lambda lam: math.pi ** 2 * E / lam ** 2            # オイラーの座屈応力度 N/mm²
LAM = lambda s: math.pi * math.sqrt(E / s)               # σcr = s になる細長比
IX, IY = math.sqrt(4720 / 63.5), math.sqrt(1600 / 63.5)  # H-200×200×8×12 の i（cm）
KL = 4.493409457909064                                   # tan(kL) = kL の解（一端固定・他端ピン）
GHOST = "#aebccb"

# 座屈したときの形。u=0 が下端、u=1 が上端。最大値を 1 にそろえる
_fp = lambda u: KL * (1 - math.cos(KL * u)) + math.sin(KL * u) - KL * u
_fpm = max(_fp(i / 1000) for i in range(1001))
SHAPE = {"pp": lambda u: math.sin(math.pi * u), "ff": lambda u: (1 - math.cos(2 * math.pi * u)) / 2, "fp": lambda u: _fp(u) / _fpm,
         "fr": lambda u: 1 - math.cos(math.pi * u / 2), "s": lambda u: math.sin(2 * math.pi * u)}


def pts(x, yt, yb, fn, amp): return [(x + amp * fn(i / 60), yb - (yb - yt) * i / 60) for i in range(61)]


def top_pin(f, x, y, s=0.85):
    h, b = 20 * s, 13 * s; f.poly([(x, y), (x - b, y - h), (x + b, y - h)], "white", "navy", 2.4, join="miter"); f.hatch(x, y - h - 1, 42 * s, side="t")


def column(f, x, yt, yb, kind, amp=26, P="P", w=6):
    """両端の支点・まっすぐな柱・座屈した形（橙の破線）・押す力"""
    fn = SHAPE[kind]; f.line(x, yt, x, yb, "navy", w)
    if kind == "s" or kind == "pp": f.support("pin", x, yb, s=0.85); top_pin(f, x, yt); ya = yt - 28
    elif kind == "ff": f.support("fix", x, yb, s=0.85); f.hatch(x, yt, 46, side="t"); ya = yt - 10
    elif kind == "fp": f.support("fix", x, yb, s=0.85); top_pin(f, x, yt); ya = yt - 28
    else: f.support("fix", x, yb, s=0.85); ya = yt - 3
    f.curve(pts(x, yt, yb, fn, amp), "orange", 3, "8 6")
    if P: f.load(x, ya, 26, None, w=4.2); f.t(x + 13, ya - 20, P, 17, "orange", True, "l")


def f01():
    f = Fig("hsn01_toha", 446, "細長比 λ は、長さを断面二次半径 i で割った「細長さ」の値です。", "丸太のほうが10倍長いのに、太いので細長比は小さくなります（左と中央は縮尺が別です）。")
    a, b, c = f.panels(["割りばし（細長い）", "丸太（ずんぐり）", "細長比の公式"], ["r", "n", "t"], [1, 1, 1.12])
    yt, yb = 128, 288                                   # 160px が長さ。太さも実際の比率で描く
    x = a.x0 + 118; f.curve(pts(x, yt, yb, SHAPE["pp"], 30), "#8a6a3a", 160 * 5 / 200 + 1); f.load(x, yt, 34, "押す力"); f.hatch(x, yb + 2, 90)
    f.vdim(a.x0 + 52, yt, yb, "", ext=x - 6); f.t(a.x0 + 14, 98, "長さ", 15.5, "slate", a="l"); f.t(a.x0 + 14, 118, "200 mm", 15.5, "slate", a="l"); f.rect(x + 74, 172, 26, 26, WOOD, "#8a6a3a", 2); f.t(x + 87, 214, "5 mm 角", 15.5, "slate"); f.t(x + 87, 238, "i ＝ 約1.44 mm", 15, "slate")
    f.t(a.cx, 334, "λ ＝ 約139", 20, "red", True)
    x = b.x0 + 118; f.rect(x - 8, yt, 16, 160, WOOD, "#8a6a3a", 2); f.load(x, yt, 34, "押す力"); f.hatch(x, yb + 2, 90)
    f.vdim(b.x0 + 52, yt, yb, "", ext=x - 12); f.t(b.x0 + 14, 98, "長さ", 15.5, "slate", a="l"); f.t(b.x0 + 14, 118, "2000 mm", 15.5, "slate", a="l"); f.circle(x + 87, 172, 24, WOOD, "#8a6a3a", 2); f.t(x + 87, 214, "直径 200 mm", 15.5, "slate"); f.t(x + 87, 238, "i ＝ 50 mm", 15, "slate")
    f.t(b.cx, 334, "λ ＝ 40", 20, "navy", True)
    f.eq(c.cx, 142, "λ = \\frac{L_k}{i}", 34, "teal"); X = c.x0 + 22
    f.t(X, 212, "λ（ラムダ）：細長比", 16.5, "navy", True, "l"); f.t(X, 242, "L_k：座屈長さ〔mm〕", 16.5, "slate", a="l"); f.t(X, 272, "i：断面二次半径〔mm〕", 16.5, "slate", a="l"); f.line(c.x0 + 16, 298, c.x1 - 16, 298, "line", 1.4); f.t(c.cx, 334, "mm ÷ mm なので単位なし", 17, "teald", True); F.append(f)


def f02():
    f = Fig("hsn02_lk", 480, "この4つの支え方では、座屈長さは 0.5L から 2L まで変わります。", "橙の破線は座屈した形。緑の点から点までの「山ひとつ分」の長さが座屈長さ L_k です。")
    ps = f.panels(["両端固定", "一端固定・他端ピン", "両端ピン", "一端固定・他端自由"], ["n", "n", "t", "r"], gap=16, size=18); yt, yb = 142, 302; H = yb - yt
    for p, k, (u0, u1), s, e in zip(ps, ("ff", "fp", "pp", "fr"), ((0.25, 0.75), (1 - math.pi / KL, 1), (0, 1), (0, 0)), ("L_k ＝ 0.5L", "L_k ＝ 0.7L", "L_k ＝ L", "L_k ＝ 2L"), ("最も座屈しにくい", "曲がりは少し上寄り", "基準になる形", "山の半分が L なので2倍")):
        x = p.cx - 6; column(f, x, yt, yb, k, 26); f.vdim(x - 52, yt, yb, "L", side="l", ext=x - 30)
        if k != "fr":
            Y = lambda u: yb - H * u; fn = SHAPE[k]
            for u in (u0, u1): f.circle(x + 26 * fn(u), Y(u), 5, "teal", "white", 1.6); f.line(x + 26 * fn(u) + 7, Y(u), x + 62, Y(u), "teal", 1.2, "3 3")
            f.vdim(x + 58, Y(u1), Y(u0), "L_k", "teal", 17)
        f.t(p.cx, 350, s, 20, "teald" if k != "fr" else "red", True); f.t(p.cx, 378, e, 15, "slate", maxw=p.w - 4)
    F.append(f)


def hmini(f, cx, cy, s=0.3, ax=None):
    f.hsec(cx, cy, 200 * s, 200 * s, max(8 * s, 3), max(12 * s, 4), sw=1.8)


def f03():
    f = Fig("hsn03_rei1", 506, "支え方が両方の向きで同じなら、H形鋼の柱は弱軸で決まります。", "長さ 4 m、両端ピン。細長比が大きい向きに曲がります。")
    a, b, c = f.panels(["断面と2つの軸", "強軸（x軸）まわり", "弱軸（y軸）まわり"], ["n", "n", "r"], [1.06, 1, 1])
    s = 0.74; cx, cy = a.cx - 4, 200; f.hsec(cx, cy, 200 * s, 200 * s, 8 * s, 12 * s)
    f.line(cx - 104, cy, cx + 104, cy, "teal", 2, CHAIN); f.t(cx + 118, cy, "x", 18, "teald", True); f.line(cx, cy - 100, cx, cy + 100, "red", 2, CHAIN); f.t(cx, cy - 113, "y", 18, "red", True)
    f.dim(cx - 100 * s, cx + 100 * s, 322, "200 mm", ext=282); f.vdim(cx - 118, cy - 100 * s, cy + 100 * s, "", ext=cx - 80); f.t(cx - 132, cy, "200", 15.5, "slate", rot=-90)
    f.t(a.cx, 358, "A ＝ 63.5 cm^2", 16.5, "navy", True); f.t(a.cx, 382, "I_x ＝ 4720、I_y ＝ 1600 cm^4", 16, "slate"); f.t(a.cx, 406, "弱軸は y軸", 16, "red")
    for p, col, L1, L2, up in ((b, "teald", f"4720 ÷ 63.5", None, True), (c, "red", "", None, False)):
        x = p.x0 + 84; column(f, x, 142, 296, "pp", 24); f.vdim(x - 40, 142, 296, "", ext=x - 22); f.t(x - 56, 219, "L_k ＝ 4 m", 15.5, "slate", rot=-90)
        X, Y = p.x1 - 72, 210; hmini(f, X, Y, 0.34)
        if up: f.arrow(X + 48, Y - 34, X + 48, Y + 34, "orange", 3.4, 10, both=True)
        else: f.arrow(X - 34, Y + 48, X + 34, Y + 48, "orange", 3.4, 10, both=True)
        f.t(X, 146, "曲がる向き", 15.5, "slate")
    f.t(b.cx, 352, "i_x ＝ √(4720 ÷ 63.5) ＝ 約8.62 cm", 15.5, "slate", maxw=b.w); f.t(c.cx, 352, "i_y ＝ √(1600 ÷ 63.5) ＝ 約5.02 cm", 15.5, "slate", maxw=c.w)
    f.t(b.cx, 380, "400 ÷ 8.62", 16.5, "navy"); f.t(c.cx, 380, "400 ÷ 5.02", 16.5, "navy"); f.t(b.cx, 408, "λ_x ＝ 約46", 20, "teald", True); f.t(c.cx, 408, "λ_y ＝ 約80", 20, "red", True); F.append(f)


def f04():
    f = Fig("hsn04_sasae", 470, "弱軸の向きを支えたら、こんどは強軸の細長比（約46）で決まります。", "横の支えは、支えた向きにしか効きません。もう一方の向きも必ず計算します。")
    a, b, c = f.panels(["弱軸の向き：支えなし", "弱軸の向き：中央を支える", "強軸の向き：支えは効かない"], ["r", "t", "n"], size=19); yt, yb = 142, 302; ym = 222
    x = a.cx - 20; column(f, x, yt, yb, "pp", 28); f.vdim(x - 46, yt, yb, "4 m", side="l", ext=x - 24)
    x = b.cx - 20; column(f, x, yt, yb, "s", 24); f.line(x + 3, ym, x + 92, ym, "teal", 6); f.hatch(x + 93, ym, 44, side="r", c="teal"); f.circle(x, ym, 6, "white", "teal", 3); f.t(x + 66, ym - 34, "横の支え", 16, "teald", True); f.vdim(x - 46, yt, ym, "2 m", side="l", ext=x - 24); f.vdim(x - 46, ym, yb, "2 m", side="l", ext=x - 24)
    x = c.cx - 26; column(f, x, yt, yb, "pp", 28); f.vdim(x - 46, yt, yb, "4 m", side="l", ext=x - 24); f.rect(x - 7, ym - 7, 14, 14, "#d8efe9", "teal", 2.4); f.leader(x + 50, ym + 34, x + 4, ym + 5, "teal"); f.t(x + 54, ym + 38, "支えは奥行きの", 15, "teald", a="l"); f.t(x + 54, ym + 58, "向きにある", 15, "teald", a="l")
    for p, e, s, col in ((a, "400 ÷ 5.02", "λ_y ＝ 約80", "red"), (b, "200 ÷ 5.02", "λ_y ＝ 約40", "teald"), (c, "400 ÷ 8.62", "λ_x ＝ 約46", "navy")): f.t(p.cx, 344, e, 16.5, "slate"); f.t(p.cx, 372, s, 20, col, True)
    F.append(f)


def f05():
    f = Fig("hsn05_mokuchu", 436, "柱が太いほど細長比は小さくなり、制限の150から離れます。", "座屈長さ 2.7 m の木の柱。正方形の断面では、i は一辺を √12 で割った値です。")
    a, b = f.panels(["断面と断面二次半径 i", "細長比 λ（2700 ÷ i）"], ["n", "t"]); s = 0.86; base = 246
    for k, d in enumerate((90, 105, 120)):
        cx = a.x0 + 78 + k * 152; w = d * s; f.rect(cx - w / 2, base - w, w, w, WOOD, "#8a6a3a", 2.2); f.line(cx - w / 2, base - w, cx + w / 2, base, "#c9ae7c", 1.2); f.line(cx + w / 2, base - w, cx - w / 2, base, "#c9ae7c", 1.2)
        f.t(cx, base + 26, f"{d} mm 角", 18, "navy", True); f.t(cx, base + 62, "i ＝", 16, "slate"); f.t(cx, base + 88, f"約{d / math.sqrt(12):.1f} mm", 18, "teald", True)
    P = axes(f, b.x0 + 60, 296, 350, 186, "", "λ", (0, 3), (0, 170), yt=((0, "0"), (50, "50"), (100, "100"), (150, "150")))
    f.line(*P(0, 150), *P(3, 150), "red", 2.6, "8 5"); f.t(P(3, 150)[0], P(0, 150)[1] - 15, "木造の柱の上限 150", 16, "red", True, "r")
    for k, d in enumerate((90, 105, 120)):
        lam = 2700 * math.sqrt(12) / d; x, y = P(k + 0.5, lam); f.rect(x - 30, y, 60, 296 - y, F_T, "teal", 2.2); f.t(x, y - 14, f"約{lam:.0f}", 18, "teald", True); f.t(x, 316, f"{d}角", 16.5, "navy", True)
    F.append(f)


def f06():
    f = Fig("hsn06_seigen", 432, "圧縮材の細長比には、法令で決められた上限があります。", "建築基準法施行令の値。橙の印は、この記事の例題で求めた細長比です。")
    p, = f.panels("細長比の上限（この値以下にする）", ["n"]); X0, X1 = 250, 860; X = lambda v: X0 + (X1 - X0) * v / 300
    for v in (0, 50, 100, 150, 200, 250, 300): f.line(X(v), 92, X(v), 314, "line", 1.2); f.t(X(v), 330, str(v), 15, "slate")
    f.t(X1 + 34, 330, "λ", 17, "slate", True)
    for k, (n, r, lim, ex, el) in enumerate((("木造の柱", "令第43条第6項", 150, 2700 * math.sqrt(12) / 105, "105角：約89"), ("鉄骨の柱", "令第65条", 200, 400 / IY, "H形鋼：約80"), ("鉄骨の柱以外の圧縮材", "令第65条", 250, None, None))):
        y = 128 + k * 72; f.t(X0 - 16, y - 11, n, 17.5, "navy", True, "r", maxw=226); f.t(X0 - 16, y + 13, r, 15, "slate", a="r")
        f.rect(X0, y - 19, X(lim) - X0, 38, F_T, "teal", 2); f.rect(X(lim), y - 19, X1 - X(lim), 38, "#fae9e4"); f.line(X(lim), y - 27, X(lim), y + 27, "red", 4); f.t(X(lim) + 12, y, f"{lim} 以下", 18, "red", True, "l", halo=False)
        if ex: f.poly([(X(ex), y - 9), (X(ex) + 9, y), (X(ex), y + 9), (X(ex) - 9, y)], "orange", "white", 1.5); f.t(X(ex) - 15, y, el, 15.5, "#b24d0c", True, "r")
    F.append(f)


def f07():
    f = Fig("hsn07_naze", 456, "細長い部材ほど、はじめの小さな曲がりが大きく育ちます。", "鋼材（弾性範囲）の計算例。はじめの曲がりと圧縮応力度は左右で同じ、曲がりは誇張した図です。")
    a, b = f.panels(["細長比 80 の柱", "細長比 200 の柱"], ["t", "r"]); yt, yb = 140, 318; e0 = 13
    for p, lam, c in ((a, 80, "teald"), (b, 200, "red")):
        m = 1 / (1 - 40 / SCR(lam)); x = p.x0 + 128; d = (yb - yt) * math.sqrt(12) / lam
        f.line(x, yt, x, yb, "slate", 1.2, "3 4"); f.curve(pts(x, yt, yb, SHAPE["pp"], e0), GHOST, d); f.curve(pts(x, yt, yb, SHAPE["pp"], e0 * m), "orange", max(d, 3), "9 6"); f.support("pin", x, yb, s=0.85); top_pin(f, x, yt); f.load(x, yt - 28, 26, None, w=4.2)
        f.t(x + 14, yt - 48, "圧縮応力度 40 N/mm^2", 15.5, "orange", True, "l"); X = p.x0 + 326
        f.t(X, 188, "力をかけると、曲がりは", 16, "slate"); f.t(X, 222, f"はじめの約{m:.1f}倍", 21, c, True)
        f.line(X - 84, 262, X - 54, 262, GHOST, 6); f.t(X - 46, 262, "はじめの曲がり", 15.5, "slate", a="l"); f.line(X - 84, 288, X - 54, 288, "orange", 3, "9 6"); f.t(X - 46, 288, "力をかけたあと", 15.5, "slate", a="l")
    F.append(f)


def curve_axes(f, ymax, yt, h=250, oy=346, ox=120, w=640):
    r = axes(f, ox, oy, w, h, "", "応力度〔N/mm^2〕", (0, 250), (0, ymax), xt=[(v, str(v)) for v in (0, 50, 100, 150, 200, 250)], yt=yt); f.t(ox + w + 26, oy, "細長比 λ", 17, "slate", True, "l"); return r


def f08():
    f = Fig("hsn08_graph", 486, "オイラーの式では、細長比が2倍で座屈応力度は 1/4 になります。", "鋼材（E ＝ 205000 N/mm^2）の計算値。降伏点 235 を超える部分は、先に降伏するので破線です。")
    P = curve_axes(f, 400, [(100, "100"), (200, "200"), (300, "300"), (400, "400")]); ly = LAM(235); q = lambda l: P(l, SCR(l))
    f.poly([P(0, 0), P(0, 235), P(ly, 235)] + [q(ly + (250 - ly) * i / 60) for i in range(61)] + [P(250, 0)], "#f3f7fa"); f.line(*P(0, 0), *P(250, 0), "slate", 2)
    f.line(*P(0, 235), *P(ly, 235), "red", 3.4); f.line(*P(ly, 235), *P(250, 235), "red", 2, "7 5"); f.curve([q(LAM(395) + (ly - LAM(395)) * i / 40) for i in range(41)], "blue", 3, "8 6"); f.curve([q(ly + (250 - ly) * i / 80) for i in range(81)], "blue", 4)
    f.t(P(250, 235)[0], P(0, 235)[1] - 15, "鋼材の降伏点 235（SN400など）", 16, "red", True, "r")
    for l, s, dx, dy, an in ((80, "λ ＝ 80：約316", 14, -14, "l"), (120, "λ ＝ 120：約141", 14, -14, "l"), (200, "λ ＝ 200：約51", 6, -20, "m")): x, y = q(l); f.circle(x, y, 6, "orange", "white", 2); f.t(x + dx, y + dy, s, 16.5, "navy", True, an)
    f.t(P(42, 0)[0], P(0, 110)[1], "降伏が先", 18, "red", True); f.t(P(135, 0)[0], P(0, 42)[1], "座屈が先", 18, "blue", True); f.eq(P(222, 0)[0], P(0, 330)[1], "σ_{cr} = \\frac{π^2E}{λ^2}", 22, "blue"); F.append(f)


def f09():
    f = Fig("hsn09_genkai", 486, "限界細長比 Λ は、座屈の計算のしかたを切り替える境目です。", "F ＝ 235 N/mm^2 の鋼材の例。座屈応力度が 0.6F ＝ 141 になる細長比が、約120です。")
    P = curve_axes(f, 280, [(141, "0.6F"), (235, "F")]); L = LAM(141); q = lambda l: P(l, SCR(l)); T = P(0, 280)[1]; B = P(0, 0)[1]
    f.rect(P(0, 0)[0] + 1, T, P(L, 0)[0] - P(0, 0)[0] - 1, B - T - 1, "#fdf2e9"); f.rect(P(L, 0)[0], T, P(250, 0)[0] - P(L, 0)[0], B - T - 1, "#eaf2f9")
    f.line(*P(0, 235), *P(250, 235), "red", 2, "7 5"); f.line(*P(0, 141), *P(L, 141), "slate", 1.8, "5 4"); f.line(P(L, 0)[0], T, P(L, 0)[0], B, "teal", 3); f.curve([q(LAM(275) + (L - LAM(275)) * i / 40) for i in range(41)], "blue", 2.6, "8 6"); f.curve([q(L + (250 - L) * i / 80) for i in range(81)], "blue", 4)
    f.circle(*P(L, 141), 7, "teal", "white", 2); f.t(P(L, 0)[0] + 12, P(0, 24)[1], "Λ ＝ 約120", 20, "teald", True, "l")
    f.t(P(50, 0)[0], P(0, 100)[1], "ずんぐりした側", 18, "#b24d0c", True); f.t(P(50, 0)[0], P(0, 74)[1], "降伏の影響を受ける座屈", 16, "slate")
    f.t(P(192, 0)[0], P(0, 205)[1], "細長い側", 18, "blue", True); f.t(P(192, 0)[0], P(0, 179)[1], "弾性座屈（オイラーの式）", 16, "slate"); F.append(f)


def f10():
    f = Fig("hsn10_kyoudo", 440, "細長い柱では、強い鋼材に替えても座屈の強さは変わりません。", "棒は「降伏点」と「座屈応力度」の小さいほう。残留応力などを考えない、理想的な柱の比較です。")
    for p, lam, note in zip(f.panels(["ずんぐりした柱（λ ＝ 40）", "細長い柱（λ ＝ 150）"], ["n", "r"]), (40, 150), ("降伏で決まる → 強い鋼材が有利", "座屈で決まる → どちらも同じ")):
        base = 296; f.line(p.x0 + 40, base, p.x1 - 40, base, "slate", 2)
        for k, (Fy, c, fl) in enumerate(((235, "navy", STEEL), (325, "blue", F_Q))):
            v = min(Fy, SCR(lam)); h = v * 0.56; x = p.cx + (-86, 86)[k]; f.rect(x - 46, base - h, 92, h, fl, c, 2.2); f.t(x, base - h - 16, (f"約{v:.0f}" if v < Fy else f"{v:.0f}") + " N/mm^2", 17.5, c, True); f.t(x, base + 19, f"F ＝ {Fy}", 17, "navy", True)
        f.t(p.cx, 344, note, 17, "teald" if lam == 40 else "red", True); x0 = p.x0 + 54; f.hatch(x0, base, 44)      # 柱の絵
        if lam == 40: f.rect(x0 - 11, base - 92, 22, 92, STEEL, "navy", 2); f.arrow(x0, base - 128, x0, base - 96, "orange", 4, 11)
        else: f.curve([(x0 + 13 * math.sin(math.pi * i / 20), base - 172 * i / 20) for i in range(21)], "navy", 5); f.arrow(x0, base - 210, x0, base - 176, "orange", 4, 11)
    F.append(f)


def f11():
    f = Fig("hsn11_brace", 462, "細い平鋼のブレースは、引っ張られる側の1本だけで計算します。", "圧縮される側は細長比が約1,700もあり、力を受けるとすぐに曲がるためです。")
    a, b = f.panels(["左から力を受けた骨組", "平鋼の細長比"], ["n", "t"], [1.25, 1]); X0, X1, yt, yb = a.x0 + 132, a.x0 + 392, 134, 294; dx = 20
    n = 60; L = math.hypot(X1 - X0 - dx, yb - yt); ux, uy = (X1 - X0 - dx) / L, (yb - yt) / L; f.curve([(X0 + dx + ux * L * i / n - uy * 22 * math.sin(math.pi * i / n), yt + uy * L * i / n + ux * 22 * math.sin(math.pi * i / n)) for i in range(n + 1)], "purple", 3.4, "9 6")
    f.line(X0, yb, X1 + dx, yt, "teal", 5); f.line(X0, yb, X0 + dx, yt, "navy", 7); f.line(X1, yb, X1 + dx, yt, "navy", 7); f.line(X0 + dx, yt, X1 + dx, yt, "navy", 7, cap="round")
    for x in (X0, X1): f.support("pin", x, yb)
    for q in ((X0 + dx, yt), (X1 + dx, yt), (X0, yb), (X1, yb)): f.node(*q, 6)
    f.hload(X0 + dx, yt, 54, "地震の力", lpos="above"); f.leader(X1 + 44, 214, X1 - 34, 171, "teal"); f.t(X1 + 14, 232, "引張：", 16, "teald", True, "l"); f.t(X1 + 14, 254, "ぴんと張る", 16, "teald", True, "l")
    f.leader(X0 - 24, 216, X0 + 70, 200, "purple"); f.t(X0 - 28, 232, "圧縮：", 16, "purple", True, "r"); f.t(X0 - 28, 254, "曲がって", 16, "purple", True, "r"); f.t(X0 - 28, 276, "効かない", 16, "purple", True, "r"); f.t((X0 + X1) / 2, 352, "変形は誇張しています", 15, "slate")
    cx = b.cx; f.rect(cx - 90, 112, 180, 14, STEEL, "navy", 2); f.vdim(cx + 112, 112, 126, "厚さ 6 mm", ext=cx + 94); f.t(cx - 70, 92, "平鋼の断面", 16, "slate")
    f.t(cx, 172, "薄いほうの向きで考える", 16.5, "navy", True); f.eq(cx, 216, "i = \\frac{6}{\\sqrt{12}} = 約1.73\\,mm", 19, "navy"); f.t(cx, 268, "長さ 3 m（3000 mm）のとき", 16, "slate"); f.t(cx, 298, "λ ＝ 3000 ÷ 1.73", 18, "navy", True); f.t(cx, 334, "約1,700", 24, "red", True); F.append(f)


def f12():
    f = Fig("hsn12_machigai", 474, "i の向き・長さ・単位の3つを、最後に見直します。", "H-200×200、長さ 4 m の柱の例。")
    ps = f.panels(["i の選び方", "長さの選び方", "単位のそろえ方"])
    for p in ps: f.cross(p.x0 + 18, 88, 7); f.check(p.x0 + 18, 246, 9); f.line(p.x0 + 6, 226, p.x1 - 6, 226, "line", 1.3)
    p = ps[0]
    for y, ok in ((130, 0), (288, 1)):
        x = p.x0 + 78; hmini(f, x, y, 0.33); c = "teal" if ok else "red"
        if ok: f.line(x, y - 46, x, y + 46, c, 2.4, CHAIN)
        else: f.line(x - 46, y, x + 46, y, c, 2.4, CHAIN)
        f.t(p.x0 + 214, y - 14, "弱軸の i を使う" if ok else "強軸の i を使う", 16, "teald" if ok else "slate", ok); f.t(p.x0 + 214, y + 14, "400 ÷ 5.02" if ok else "400 ÷ 8.62", 16, "slate"); f.t(p.cx, y + 66, "λ ＝ 約80" if ok else "λ ＝ 約46 は小さすぎ", 16.5, "teald" if ok else "red", True)
    p = ps[1]
    for y, ok in ((130, 0), (288, 1)):
        x = p.x0 + 66; yt, yb = y - 36, y + 34; f.line(x, yt, x, yb, "navy", 6); f.hatch(x, yb, 48); f.curve(pts(x, yt, yb, SHAPE["fr"], 24), "orange", 2.8, "7 5"); f.vdim(x - 24, yt, yb, "4 m", side="l", size=14.5)
        f.t(p.x0 + 204, y - 14, "上端が自由", 16, "slate"); f.t(p.x0 + 204, y + 14, "L_k ＝ 2L ＝ 8 m" if ok else "L_k ＝ 4 m とする", 16, "teald" if ok else "slate", ok); f.t(p.cx, y + 66, "λ ＝ 800 ÷ 5.02 ＝ 約159" if ok else "λ ＝ 約80 は小さすぎ", 16.5, "teald" if ok else "red", True)
    p = ps[2]
    for y, ok in ((130, 0), (288, 1)):
        x0 = p.x0 + 34; f.rect(x0, y - 26, 104, 34, "#e0f1eb" if ok else "#fae9e4", "teal" if ok else "red", 2, rx=5); f.rect(p.x1 - 138, y - 26, 104, 34, "#e0f1eb" if ok else "#fae9e4", "teal" if ok else "red", 2, rx=5); f.t(x0 + 52, y - 9, "400 cm" if ok else "4 m", 18, "navy", True); f.t(p.x1 - 86, y - 9, "5.02 cm", 18, "navy", True); f.t(p.cx, y - 9, "÷", 22, "navy", True)
        f.t(p.cx, y + 30, "同じ単位で割る" if ok else "m と cm の混在", 15.5, "slate"); f.t(p.cx, y + 66, "λ ＝ 約80" if ok else "λ ＝ 約0.8 は誤り", 16.5, "teald" if ok else "red", True)
    F.append(f)


def f13():
    f = Fig("hsn13_mondai", 366); p, = f.panels("練習問題：この柱の細長比は、150 以下でしょうか", ["o"], bottom=366); x = 330; yt, yb = 132, 316
    f.rect(x - 6, yt, 12, yb - yt, WOOD, "#8a6a3a", 2); f.support("pin", x, yb, s=0.85); top_pin(f, x, yt); f.load(x, yt - 28, 26, None, w=4.2); f.vdim(x - 62, yt, yb, "座屈長さ 3.0 m", side="l", ext=x - 24); f.t(x + 26, 224, "木の柱", 17, "navy", True, "l"); f.t(x + 26, 248, "（両端ピン）", 15.5, "slate", a="l")
    cx, cy, w = 640, 210, 126; f.rect(cx - w / 2, cy - w / 2, w, w, WOOD, "#8a6a3a", 2.4); f.line(cx - w / 2, cy - w / 2, cx + w / 2, cy + w / 2, "#c9ae7c", 1.4); f.line(cx + w / 2, cy - w / 2, cx - w / 2, cy + w / 2, "#c9ae7c", 1.4); f.dim(cx - w / 2, cx + w / 2, 300, "105 mm", ext=278); f.vdim(cx + w / 2 + 28, cy - w / 2, cy + w / 2, "105 mm", ext=cx + w / 2 + 5); f.t(cx, 118, "断面（105角）", 17, "navy", True); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
