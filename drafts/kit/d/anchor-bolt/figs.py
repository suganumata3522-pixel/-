# -*- coding: utf-8 -*-
"""アンカーボルト — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *; from ks import *
F = []; MORT = "#d9d3c4"; TF, PF = "#cfeae3", "#ded3ee"; SH = "#dbe3ec"


class Fig(Fig):
    """数式の = と × の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("×", "\\,×\\,").replace("=", "\\,=\\,"), *a, **k)


def ct(f, x, y, s, size=16, c="slate", b=True, a="m", fill=CONC):
    """コンクリートの上に置く文字（砂利の点を消してから書く）"""
    w = tw(s, size, b); x0 = {"m": x - w / 2, "l": x, "r": x - w}[a]; f.rect(x0 - 4, y - size * 0.66, w + 8, size * 1.32, fill); f.t(x, y, s, size, c, b, a)


def base(f, x, yF, B, top, fw, fd, d=6, emb=82, pw=None, nuts=2, col=True, hot=None):
    """露出柱脚。yF=基礎の上面。hot=力を受けて緑にするボルト（-1 左・1 右）。戻り値=(ベースプレートの上面, ボルトの x)"""
    concrete(f, x - fw / 2, yF, fw, fd); pw = pw or B * 2.0; tp = max(7, round(1.3 * d)); tm = max(5, round(0.8 * d)); yb = yF - tm - tp; bx = pw / 2 - 1.9 * d
    f.rect(x - pw / 2 - 3, yF - tm, pw + 6, tm, MORT, "navy", 1.4); f.rect(x - pw / 2, yb, pw, tp, PL, "navy", 1.9)
    if col: colside(f, x, top, yb, B, cutb=False)
    for s in (-1, 1):
        anchor(f, x + s * bx, yb, yF + emb, d, "plate", nuts, proj=d)
        if hot and s in hot: f.line(x + s * bx, yb - 3, x + s * bx, yF + emb - 6, "teal", max(4, d * 0.6))
    return yb, (x - bx, x + bx)


def thr(f, x, y0, y1, d, step=4, c="navy", w=1.0):
    """横から見たねじ山（細い線）"""
    y = y0
    while y < y1: f.line(x - d / 2, y, x + d / 2, y + 1.6, c, w); y += step


def f01():
    f = Fig("acb01_toha", 486, "アンカーボルトは、柱の足元を基礎に留める、埋め込み式のボルトです。", "先端をコンクリートに埋め、上に出たねじにナットを締めて、柱の板を押さえます。")
    a, b = f.panels(["アンカーボルトの各部の名前", "地震のとき、片側の柱が浮き上がろうとする"], ["n", "t"], [1.15, 1]); x, yF = a.cx, 214
    yb, bx = base(f, x, yF, 96, 88, 330, 172, 13, 138, 250); L, R_ = a.x0 + 6, a.x1 - 6
    for X in bx: thr(f, X, yb - 38, yb - 27, 13)
    f.t(L, 112, "ナット（二重）", 16, "slate", a="l"); f.leader(L + 74, 122, bx[0] - 11, yb - 16); f.t(L, 172, "座金", 16, "slate", a="l"); f.leader(L + 38, 174, bx[0] - 14, yb - 1); f.t(L, 200, "敷きモルタル", 15, "slate", a="l"); f.leader(L + 92, 201, x - 118, yF - 5)
    f.t(R_, 112, "ねじ部", 16, "slate", a="r"); f.leader(R_ - 38, 122, bx[1] + 7, yb - 32); f.lines(R_, 158, ["ベース", "プレート"], 16, "slate", a="r"); f.leader(R_ - 66, 172, x + 124, yb + 8)
    ct(f, x, yF + 68, "軸部", 16.5); f.leader(x - 22, yF + 68, bx[0] + 7, yF + 68); f.leader(x + 22, yF + 68, bx[1] - 7, yF + 68); ct(f, x, yF + 138, "定着板", 16.5); f.leader(x - 30, yF + 138, bx[0] + 24, yF + 136); f.leader(x + 30, yF + 138, bx[1] - 24, yF + 136); ct(f, x - 128, yF + 16, "基礎", 16.5)
    g = 296; xs = (b.cx - 74, b.cx + 86); f.rect(xs[0], g + 6, 160, 20, CONC, "navy", 1.8)
    for X in xs: f.rect(X - 15, g, 30, 34, CONC, "navy", 1.8); f.rect(X - 32, g + 34, 64, 15, CONC, "navy", 1.8); f.rect(X - 7, 104, 14, g - 108, COLF, "navy", 2); f.rect(X - 14, g - 5, 28, 5, PL, "navy", 1.6)
    for y in (104, 196): f.rect(xs[0] + 7, y, 146, 15, STEEL, "navy", 2); f.arrow(xs[0] - 72, y + 8, xs[0] - 12, y + 8, "orange", 4.8)
    f.t(xs[0] - 44, 84, "地震の力", 17, "#b24d0c", True); f.arrow(xs[0] - 28, g - 6, xs[0] - 28, g - 54, "teal", 4.8); f.arrow(xs[1] + 28, g - 54, xs[1] + 28, g - 6, "purple", 4.8)
    f.t(xs[0] - 38, g - 32, "浮き上がる", 16.5, "teald", True, "r"); f.t(xs[1] + 38, g - 32, "押される", 16.5, "purple", True, "l"); f.t(b.cx + 6, g + 68, "引っ張られる側を、ボルトが引き止める", 16.5, "navy", True); F.append(f)


def f02():
    f = Fig("acb02_yakuwari", 440, "アンカーボルトの役割は、引き抜き・横ずれへの抵抗と、位置決めです。", "オレンジは柱が受ける力、緑はアンカーボルトが引き止める力です。")
    a, b, c = f.panels(["引き抜く力に抵抗する", "横ずれの力に抵抗する", "柱の位置を決める"], "nnn"); yF = 262
    yb, bx = base(f, a.cx, yF, 60, 150, 210, 84, 8, 66, 150, hot=(-1, 1)); f.arrow(a.cx, 142, a.cx, 84, "orange", 5.4, 15)
    for X, s in ((bx[0] - 22, 0), (bx[1] + 22, 0)): f.arrow(X, yF + 14, X, yF + 62, "teal", 4.4, 12)
    yb, bx = base(f, b.cx, yF, 60, 150, 210, 84, 8, 66, 150, hot=(-1, 1)); f.arrow(b.cx - 104, 190, b.cx - 34, 190, "orange", 5.4, 15)
    for X in bx: f.arrow(X + 50 if X < b.cx else X + 40, yF + 20, X + 6, yF + 20, "teal", 4.2, 12)
    x = c.cx; concrete(f, x - 105, yF, 210, 84); f.rect(x - 78, yF - 6, 156, 6, MORT, "navy", 1.4)
    for s in (-1, 1): X = x + s * 60; f.rect(X - 4, yF - 46, 8, 46 + 60, SH, "navy", 1.5); thr(f, X, yF - 44, yF - 14, 8); f.rect(X - 14, yF + 58, 28, 6, BOLT, "navy", 1.5); f.line(X, 206, X, yF - 50, "slate", 1.4, "4 4")
    f.rect(x - 75, 190, 150, 11, PL, "navy", 1.9); colside(f, x, 104, 190, 60, cutb=False); [f.rect(x + s * 60 - 6, 189, 12, 13, "white", "navy", 1.4) for s in (-1, 1)]; f.arrow(x, 206, x, 246, "orange", 5, 14); F.append(f)


def f03():
    f = Fig("acb03_tatekata", 462, "構造用は柱脚の力を受け、建方用は建てる間の位置決めと仮の固定に使います。", "右の2つは、根巻き柱脚で建方用を使う例です。引き抜く力を受けさせる場合は、構造用を使います。")
    a, b, c = f.panels(["構造用：完成後も力を受ける", "建方用：建てる間だけ支える", "建方用：完成後は根巻きが受ける"], ["t", "n", "n"], size=18.5); yF = 280
    yb, bx = base(f, a.cx, yF, 56, 124, 216, 84, 9, 72, 160, hot=(-1,)); f.moment(a.cx, 128, 40, True, None, "orange", 4.6, span=150, start=-165); f.arrow(bx[0] - 24, yF + 12, bx[0] - 24, yF + 64, "teal", 4.4, 12); f.t(a.cx + 58, 108, "柱脚の力", 16.5, "#b24d0c", True, "l")
    for p in (b, c):
        if p is c:
            concrete(f, p.cx - 108, yF, 216, 84); concrete(f, p.cx - 62, 156, 124, yF - 156, "#eef2f5")
            for i in range(5): f.line(p.cx - 55, 172 + i * 24, p.cx + 55, 172 + i * 24, REBAR, 1.5)
            for s in (-1, 1): rebar(f, [(p.cx + s * 44, 172), (p.cx + s * 44, 164), (p.cx + s * 54, 164), (p.cx + s * 54, yF + 66)], 3.2)
        else: concrete(f, p.cx - 108, yF, 216, 84)
        x = p.cx; f.rect(x - 41, yF - 5, 82, 5, MORT, "navy", 1.3); f.rect(x - 40, yF - 13, 80, 8, PL, "navy", 1.8); colside(f, x, 124, yF - 13, 50, cutb=False)
        for s in (-1, 1): anchor(f, x + s * 33, yF - 13, yF + 40, 5, "plate", 1, proj=5)
    f.t(b.cx, 92, "位置を決め、仮に留める", 16.5, "navy", True); f.t(c.x1 - 4, 132, "根巻き", 16, "slate", a="r"); f.leader(c.x1 - 28, 144, c.cx + 58, 186); F.append(f)


def f04():
    f = Fig("acb04_mokuzou", 440, "木造の土台を留めるものや、固まったコンクリートに後から付けるものもあります。", "後から付けるアンカーは、使える条件と強さの確かめ方が別に決められています。")
    a, b = f.panels(["木造の土台用：土台を基礎に留める", "あと施工アンカー：後から取り付ける"], ["n", "n"]); x, yF = a.cx, 236
    concrete(f, x - 190, yF, 380, 108); f.rect(x - 190, yF - 44, 380, 44, WOOD, "navy", 2); f.rect(x + 82, 78, 46, yF - 122, WOOD, "navy", 2); X = x - 60
    f.path(f"M {X} {yF - 66} V {yF + 62} q 0 18 18 18 q 18 0 18 -18 v -8", "navy", 11); f.path(f"M {X} {yF - 65} V {yF + 62} q 0 18 18 18 q 18 0 18 -18 v -7", SH, 7.5); f.rect(X - 17, yF - 49, 34, 5, BOLT, "navy", 1.5); f.rect(X - 11, yF - 61, 22, 12, BOLT, "navy", 1.5)
    f.t(x + 105, 130, "柱", 17, "navy", True); f.rect(x + 20, yF - 34, 44, 24, WOOD); f.t(x + 42, yF - 22, "土台", 17, "navy", True); ct(f, x + 120, yF + 56, "基礎", 17); f.t(X - 26, 118, "アンカーボルト", 16.5, "slate", True); f.t(X - 26, 142, "（M12 など）", 16, "slate"); f.leader(X - 10, 154, X, yF - 66)
    x, yF = b.cx, 206; concrete(f, x - 200, yF, 400, 138); X = x - 100; f.rect(X - 9, yF, 18, 84, "white", "navy", 1.8); f.rect(X - 7, yF - 40, 14, 74, "#aebfd0", "navy", 1.6); f.poly([(X - 7, yF + 34), (X + 7, yF + 34), (X, yF + 46)], "#aebfd0", "navy", 1.6); [f.line(X - 7, yF - 34 + 14 * i, X + 7, yF - 27 + 14 * i, "navy", 1.4) for i in range(5)]; f.rect(X - 22, yF - 78, 44, 38, "#c5d1dd", "navy", 2); f.arrow(X + 44, yF - 66, X + 44, yF - 18, "orange", 4.6, 13)
    X = x + 100; f.rect(X - 9, yF, 18, 84, "#f0e3b8", "navy", 1.8); f.rect(X - 5, yF - 44, 10, 124, SH, "navy", 1.6); thr(f, X, yF - 42, yF - 32, 10); f.rect(X - 56, yF - 12, 112, 12, PL, "navy", 1.9); f.rect(X - 15, yF - 16, 30, 4, BOLT, "navy", 1.4); f.rect(X - 11, yF - 28, 22, 12, BOLT, "navy", 1.5)
    f.t(x - 100, 98, "① 孔をあける", 17, "navy", True); f.t(x + 100, 98, "② ボルトを固定する", 17, "navy", True); ct(f, x, yF + 116, "すでに固まったコンクリート", 16.5); F.append(f)


def screw(f, x0, x1, xt, y, dsh, dout, droot, p=18):
    """縦に切ったボルト（軸は横）。x0〜xt がねじ、xt〜x1 が軸"""
    up = []; dn = []; n = int((xt - x0) / p); st = (xt - x0) / n
    for i in range(n): a = x0 + st * i; up += [(a, y - droot / 2), (a + st / 2, y - dout / 2)]; dn += [(a + st * 0.0, y + dout / 2), (a + st / 2, y + droot / 2)]
    up += [(xt, y - droot / 2), (xt + 8, y - dsh / 2), (x1, y - dsh / 2)]; dn += [(xt, y + (dout if dsh == dout else droot) / 2), (xt + 8, y + dsh / 2), (x1, y + dsh / 2)]
    f.poly(up + dn[::-1], STEEL, "navy", 2.2, join="miter")


def f05():
    f = Fig("acb05_neji", 470, "ABR はねじ山を盛り上げ、ABM はねじの谷を削って作ります。", "ボルトを縦に切った断面です。違いがわかるように、ねじ山を大きく描いています。")
    a, b = f.panels(["ABR：転造ねじ", "ABM：切削ねじ"], ["n", "n"]); y = 200
    for p, dsh, ab in ((a, 82, "R"), (b, 106, "M")):
        x0, x1, xt = p.x0 + 36, p.x1 - 44, p.x0 + 226; screw(f, x0, x1, xt, y, dsh, 106, 70); f.rect(x1 - 3, y - dsh / 2 - 3, 8, dsh + 6, "white"); zig(f, x1 - 2, y - dsh / 2, y + dsh / 2)
        for s in (-1, 1): f.line(x0 - 14, y + s * 53, x1 + 18, y + s * 53, "red", 1.5, "6 5")
        f.vdim(x1 - 60, y - dsh / 2, y + dsh / 2, "", c="teal"); f.t(x1 - 70, y, "軸の太さ", 16.5, "teald", True, "r"); f.t(x0 + 95, y, "ねじ部", 17, "navy", True); f.t(x0 - 6, y - 78, "赤い破線 ＝ ねじの外径", 16, "red", a="l")
        f.t(p.cx, 296, "軸は、ねじの外径より細い" if ab == "R" else "軸は、ねじの外径とほぼ同じ太さ", 18, "navy", True); f.t(p.cx, 330, "丸い棒を転がし、ねじ山を盛り上げる" if ab == "R" else "丸い棒の表面を削り、ねじの谷を作る", 16.5, "slate"); f.t(p.cx, 358, "強さの級：%s400・%s490" % (("ABR", "ABR") if ab == "R" else ("ABM", "ABM")), 16.5, "slate")
    F.append(f)


def f06():
    f = Fig("acb06_nobi", 478, "軸部が先に伸びると、揺れのエネルギーを吸収できます。", "右のグラフは考え方を示す模式図です。色を塗った面積が、吸収できるエネルギーを表します。")
    a, b = f.panels(["同じように引っ張っても、壊れ方が違う", "引っ張る力と、伸びの関係"], ["n", "n"]); y0, y1 = 158, 322
    for x, kind in ((a.x0 + 118, "nobi"), (a.x1 - 118, "kire")):
        dy = 26 if kind == "nobi" else 0; T = y0 - dy; f.rect(x - 58, y1, 116, 14, PL, "navy", 2); f.rect(x - 26, y1 + 14, 52, 14, BOLT, "navy", 1.8)
        if kind == "nobi":
            f.path(f"M {x - 13} {T} V {T + 60} Q {x - 8} {T + 104} {x - 8} {T + 124} Q {x - 8} {T + 144} {x - 13} {y1} H {x + 13} Q {x + 8} {T + 144} {x + 8} {T + 124} Q {x + 8} {T + 104} {x + 13} {T + 60} V {T} Z", "teal", 2.4, TF); top = T; f.arrow(x + 40, T + 142, x + 40, T + 70, "teal", 3.4, 11, both=True); f.t(x + 52, T + 106, "伸びる", 17, "teald", True, "l")
        else:
            f.rect(x - 13, T + 30, 26, y1 - T - 30, SH, "navy", 2); f.poly([(x - 13, T + 30), (x - 6, T + 24), (x, T + 33), (x + 6, T + 24), (x + 13, T + 30)], "white", "red", 2.4, closed=False); T -= 14; f.poly([(x - 13, T), (x + 13, T), (x + 13, T + 28), (x + 6, T + 22), (x, T + 31), (x - 6, T + 22), (x - 13, T + 28)], SH, "navy", 2); f.poly([(x - 13, T + 28), (x - 6, T + 22), (x, T + 31), (x + 6, T + 22), (x + 13, T + 28)], "none", "red", 2.4, closed=False); f.t(x + 24, T + 36, "切れる", 17, "red", True, "l")
        thr(f, x, T + 4, T + 22, 26); f.rect(x - 26, T - 24, 52, 22, BOLT, "navy", 1.8); f.arrow(x, T - 28, x, T - 62, "orange", 5, 14)
    f.t(a.x0 + 118, 370, "軸部が先に伸びる", 18, "teald", True); f.t(a.x1 - 118, 370, "ねじ部で急に切れる", 18, "red", True)
    P = axes(f, b.x0 + 62, 334, 336, 196, "伸び", "引っ張る力", (0, 1), (0, 1)); A = [(0, 0), (0.1, 0.62), (0.16, 0.635), (0.3, 0.65), (0.5, 0.71), (0.7, 0.77), (0.85, 0.8), (0.94, 0.79)]; pa = [P(*q) for q in A]
    f.poly(pa + [P(0.94, 0)], TF, None); f.poly([P(0, 0), P(0.082, 0.51), P(0.082, 0)], "#f6cfc6", None); f.curve(pa, "teal", 4.5); f.curve([P(0, 0), P(0.082, 0.51)], "red", 4.5); q = P(0.082, 0.51); f.cross(q[0], q[1], 7, "red", 4); f.circle(*pa[-1], 6, "teal", "white", 2)
    f.t(P(0.56, 0)[0], P(0, 0.93)[1], "軸部が先に伸びる", 17.5, "teald", True); f.t(P(0.56, 0)[0], P(0, 0.34)[1], "吸収できるエネルギー", 17.5, "teald", True); f.t(P(0.15, 0)[0], P(0, 0.12)[1] + 0, "急に切れる", 16.5, "red", True, "l"); F.append(f)


def f07():
    f = Fig("acb07_teichaku", 500, "定着長さは径 d の20倍以上、そのうえで先端を曲げるか、定着板を付けます。", "紫の矢印は、コンクリートがボルトを引き止める力です。平成12年建設省告示第1456号の規定です。")
    a, b, c = f.panels(["まっすぐ：付着だけに頼る", "先端をかぎ状に曲げる", "先端に定着板を付ける"], ["r", "t", "t"], size=19.5); yF, d, L = 152, 10, 200
    for p, k in ((a, "s"), (b, "h"), (c, "p")):
        x = p.cx + (14 if k == "p" else 0); concrete(f, x - 100, yF, 200, 254); y1 = yF + L
        if k == "s": f.rect(x - d / 2, yF - 34, d, L + 34, SH, "navy", 1.8)
        elif k == "p": f.rect(x - d / 2, yF - 34, d, L + 34, SH, "navy", 1.8); f.rect(x - 22, y1 - 7, 44, 7, BOLT, "navy", 1.8); f.rect(x - 9, y1 - 15, 18, 8, BOLT, "navy", 1.6)
        else: f.path(f"M {x} {yF - 34} V {y1 - 12} q 0 22 22 22 q 22 0 22 -22 v -12", "navy", d + 3); f.path(f"M {x} {yF - 33} V {y1 - 12} q 0 22 22 22 q 22 0 22 -22 v -11", SH, d - 1)
        thr(f, x, yF - 32, yF - 12, d); f.arrow(x, yF - (43 if k == "h" else 38), x, yF - 80, "orange", 5, 14)
        for i in range(4):
            Y = yF + 34 + i * 34; [f.arrow(x + s * 14, Y - 8, x + s * 14, Y + 12, "purple", 2.4, 8) for s in (-1, 1)]
        if k == "p": [f.arrow(x + s * 17, y1 - 36, x + s * 17, y1 - 9, "purple", 4, 11) for s in (-1, 1)]
        if k == "h": f.arrow(x + 22, y1 - 34, x + 22, y1 + 2, "purple", 4, 11)
    f.vdim(c.cx - 98, yF, yF + L, "20d", side="l", ext=c.cx + 2, c="red", size=18); f.t(c.cx - 107, yF + L / 2 + 22, "以上", 16, "red", a="r")
    ct(f, a.cx, yF + 228, "先端の加工も必要", 17.5, "red"); ct(f, b.cx, yF + 232, "かぎの部分が引っかかる", 16.5, "teald"); ct(f, c.cx + 14, yF + 228, "定着板が引っかかる", 16.5, "teald"); F.append(f)


def f08():
    f = Fig("acb08_yuukou", 446, "引っ張れる力は、ねじ部の有効断面積で計算します。", "並目ねじの M20、基準強度 F ＝ 235 N/mm^2 の場合です。長期の許容応力度は 156 としています。")
    a, b = f.panels(["ねじ部は、径の円より小さい", "M20 の1本で引っ張れる力"], ["n", "t"], [1, 1.25]); s = 6.2; y = 178
    x1, x2 = a.cx - 100, a.cx + 100; f.circle(x1, y, 10 * s, STEEL, "navy", 2.4); f.circle(x2, y, 10 * s, "none", "slate", 1.6, dash="5 4"); f.circle(x2, y, round(17.6545 / 2 * s, 1), TF, "teal", 2.6)
    f.t(x1, y - 10, "314", 24, "navy", True); f.t(x1, y + 18, "mm^2", 17, "navy"); f.t(x2, y - 10, "245", 24, "teald", True); f.t(x2, y + 18, "mm^2", 17, "teald"); f.t(x1, y + 88, "径 20 mm の円", 18, "navy", True); f.t(x1, y + 114, "計算には使わない", 16, "slate"); f.t(x2, y + 88, "ねじ部の有効断面", 18, "teald", True); f.t(x2, y + 114, "谷のぶんだけ小さい", 16, "slate"); f.dim(x1 - 10 * s, x1 + 10 * s, y - 84, "20 mm", ext=y - 66)
    x0 = b.x0 + 78; k = 5.4; f.line(x0, 84, x0, 336, "navy", 2.4)
    for yy, n1, v, q, c, fl in ((104, "長期", 38.2, "156\\times 245", "blue", F_Q), (226, "短期", 57.6, "235\\times 245", "teal", TF)):
        f.rect(x0, yy, v * k, 46, fl, c, 2.4); f.t(x0 - 14, yy + 23, n1, 19, c, True, "r"); f.t(x0 + v * k / 2, yy + 23, f"約 {v} kN", 20, c, True); f.eq(x0 + 12, yy + 72, q + ("=38220\\,N" if n1 == "長期" else "=57575\\,N"), 18, "navy", a="l")
    F.append(f)


def pl(f, x, y, h, col, hot, d=9):
    """上から見たベースプレート。hot=緑にするボルトの (sx, sy)"""
    f.rect(x - h, y - h, 2 * h, 2 * h, PL, "navy", 2); boxsec(f, x, y, col, col, 6)
    for sx in (-1, 1):
        for sy in (-1, 1): g = (sx, sy) in hot; f.circle(x + sx * h * 0.72, y + sy * h * 0.72, d, "teal" if g else "white", "navy", 2)


def f09():
    f = Fig("acb09_honsuu", 474, "曲げがなければ全部のボルトで、曲げがあれば引張側のボルトで受けます。", "左は、短期の引き抜き 180 kN を M20 の4本で受ける例、右は曲げだけがかかる例です。")
    a, b = f.panels(["引き抜くだけのとき：4本で分け合う", "曲げがあるとき：引張側だけが効く"], ["n", "n"]); yF = 282
    x = a.x0 + 140; yb, bx = base(f, x, yF, 70, 160, 230, 92, 9, 74, 170, hot=(-1, 1)); f.arrow(x, 150, x, 92, "orange", 5.6, 15); f.t(x + 16, 104, "180 kN", 19, "orange", True, "l")
    X = a.x1 - 86; pl(f, X, 232, 66, 62, [(p, q) for p in (-1, 1) for q in (-1, 1)]); f.t(X, 140, "上から見る", 16, "slate"); f.t(X, 330, "1本あたり", 16.5, "teald", True); f.eq(X, 358, "180÷4=45\\,kN", 18, "teal")
    x = b.x0 + 140; yb, bx = base(f, x, yF, 70, 160, 230, 92, 9, 74, 170, hot=(-1,)); f.moment(x, 164, 48, True, None, "orange", 5, span=150, start=-165); f.t(x + 66, 128, "曲げ", 19, "orange", True, "l"); f.poly([(x + 22, yF), (x + 86, yF), (x + 86, yF + 34)], PF, "purple", 1.6, op=0.85); f.arrow(x + 102, yF + 58, x + 102, yF + 8, "purple", 4, 12)
    f.arrow(bx[0] - 24, yF + 12, bx[0] - 24, yF + 62, "teal", 4.4, 12); X = b.x1 - 86; pl(f, X, 232, 66, 62, [(-1, -1), (-1, 1)]); f.t(X, 140, "上から見る", 16, "slate"); f.t(X, 330, "緑の2本だけが", 16.5, "teald", True); f.t(X, 356, "引っ張られる", 16.5, "teald", True); F.append(f)


def f10():
    f = Fig("acb10_kowarekata", 456, "ボルトだけを強くしても、コンクリートが先に壊れると力を伝えられません。", "赤い線は、コンクリートが割れる所、またはボルトがすべる所です。")
    a, b, c = f.panels(["ボルトが抜ける", "円すい形にはがれる", "端が割れる"], "rrr"); yF = 178; W2, H = 236, 150
    x = a.cx; concrete(f, x - W2 / 2, yF, W2, H); f.rect(x - 6, yF, 12, 104, "white", None); f.rect(x - 6, yF - 60, 12, 138, SH, "navy", 1.8); f.line(x - 6, yF, x - 6, yF + 104, "red", 2.4); f.line(x + 6, yF, x + 6, yF + 104, "red", 2.4); f.line(x - 6, yF + 104, x + 6, yF + 104, "red", 2.4)
    x = b.cx; h = 84; u = 16; concrete(f, x - W2 / 2, yF, W2, H); f.poly([(x - 20 - h, yF), (x + 20 + h, yF), (x + 20, yF + h), (x - 20, yF + h)], "white", "red", 2.4); f.poly([(x - 20 - h, yF - u), (x + 20 + h, yF - u), (x + 20, yF + h - u), (x - 20, yF + h - u)], CONC2, "navy", 1.8); f.rect(x - 6, yF - 60 - u, 12, h + 60, SH, "navy", 1.8); f.rect(x - 20, yF + h - u - 7, 40, 7, BOLT, "navy", 1.8)
    x = c.cx + 66; xe = c.cx + W2 / 2; x0 = c.cx - W2 / 2; concrete(f, x0, yF, W2, H); f.poly([(x + 14, yF - 2), (xe + 3, yF - 2), (xe + 3, yF + 104), (x + 14, yF + 60)], "white", None); f.poly([(x + 24, yF + 2), (xe + 14, yF + 6), (xe + 14, yF + 106), (x + 24, yF + 62)], CONC2, "navy", 1.8); f.curve([(x + 12, yF), (x + 14, yF + 60), (xe, yF + 104)], "red", 2.8); f.rect(x - 6, yF - 60, 12, 160, SH, "navy", 1.8); f.rect(x - 20, yF + 100, 40, 7, BOLT, "navy", 1.8); f.dim(x, xe, yF + H + 16, "近い", ext=yF + H + 4)
    for X, t in ((a.cx, yF - 60), (b.cx, yF - 76)): f.arrow(X, t - 2, X, t - 40, "orange", 5, 14)
    f.arrow(x - 62, yF - 36, x - 12, yF - 36, "orange", 4.4, 13)
    f.t(a.cx, 346, "埋め込みが短い・先端がまっすぐ", 16, "slate", maxw=a.w - 4); f.t(b.cx, 346, "埋め込みが浅い・間隔が狭い", 16, "slate", maxw=b.w - 4); F.append(f)


def f11():
    f = Fig("acb11_suetsuke", 506, "位置は型板とフレームで固定し、ねじはナットの外に3山以上出します。", "公共建築工事標準仕様書（建築工事編）令和7年版の内容をもとにした図です。")
    a, b = f.panels(["コンクリートを打つ前に、動かないように留める", "柱を建てた後の、ナットとねじ"], ["n", "t"], [1.35, 1]); x, g = a.cx - 4, 392
    f.line(x - 206, g, x + 206, g, "slate", 3); [f.rect(x + s * 158 - 6, 176, 12, g - 176, WOOD, "navy", 1.6) for s in (-1, 1)]; f.line(x - 150, 192, x + 150, 192, "blue", 1.8, "8 6")
    for s in (-1, 1): f.rect(x + s * 98 - 4, 222, 8, g - 222, "#aebfd0", "navy", 1.5)
    for y in (222, 318): f.rect(x - 102, y, 204, 9, "#aebfd0", "navy", 1.5)
    for s in (-1, 1):
        X = x + s * 58; f.rect(X - 5, 112, 10, 246, SH, "navy", 1.6); f.rect(X - 18, 354, 36, 7, BOLT, "navy", 1.6); f.rect(X - 8, 108, 16, 32, "#f1dfb4", "#b98a3a", 1.6)
    f.rect(x - 86, 154, 172, 9, WOOD, "navy", 1.8)
    for s in (-1, 1): X = x + s * 58; f.rect(X - 10, 164, 20, 8, BOLT, "navy", 1.4); f.rect(X - 10, 145, 20, 8, BOLT, "navy", 1.4)
    f.t(a.x0 + 6, 98, "ねじの養生（布やテープ）", 16, "slate", a="l"); f.leader(a.x0 + 146, 110, x - 67, 122); f.t(a.x1 - 6, 112, "型板", 17, "navy", True, "r"); f.leader(a.x1 - 44, 118, x + 82, 157); f.lines(a.x1 - 6, 192, ["コンクリート", "を打つ高さ"], 15.5, "blue", a="r"); f.leader(a.x1 - 106, 193, x + 140, 192, "blue"); f.lines(x, 252, ["鋼製", "アンカー", "フレーム"], 16, "navy", True, lh=1.35); f.leader(x, 307, x, 320); f.t(a.x0 + 4, 290, "型枠", 16, "slate", a="l"); f.leader(a.x0 + 40, 290, x - 160, 290)
    x = b.cx - 10; d = 36; yb = 268; concrete(f, x - 130, yb + 48, 260, 76); f.rect(x - 130, yb + 32, 260, 16, MORT, "navy", 1.6); f.rect(x - 130, yb, 260, 32, PL, "navy", 2.2); f.rect(x - d / 2 - 5, yb, d + 10, 32, "white", "navy", 1.4); f.rect(x - d / 2, 130, d, yb + 124 - 130, SH, "navy", 2); f.rect(x - 38, yb - 7, 76, 7, BOLT, "navy", 1.8)
    for i in range(2): f.rect(x - 31, yb - 8 - (i + 1) * 31, 62, 30, BOLT, "navy", 1.8); [f.line(x + k * 14, yb - 8 - (i + 1) * 31, x + k * 14, yb - 9 - i * 31, "navy", 1.1) for k in (-1, 1)]
    top = yb - 70; [f.line(x - d / 2, y, x + d / 2, y + 4, "navy", 1.6) for y in range(136, int(top) - 4, 12)]; f.vdim(x - 42, 130, top, "3山以上", side="l", ext=x - d / 2 - 2, c="red", size=17); f.t(x + 44, 226, "二重ナット", 17, "teald", True, "l"); f.t(b.x0 + 10, yb - 14, "座金", 17, "teald", True, "l"); f.leader(b.x0 + 50, yb - 12, x - 36, yb - 4); f.leader(x + 66, 366, x + d / 2 + 3, yb + 16) ; ct(f, x + 72, 374, "孔", 16.5); F.append(f)


def f12():
    f = Fig("acb12_machigai", 500, "長さは基礎の上面から測り、有効断面積で計算し、ナットは戻り止めをします。", "真ん中は、径 20 mm の円と、並目ねじの M20 のねじ部を比べています。")
    a, b, c = f.panels(["上に出た部分も数える", "径の円の面積で計算する", "ナット1つで済ませる"], "rrr", size=19.5); x, yF = a.cx, 150
    concrete(f, x - 60, yF, 120, 134); f.rect(x - 34, yF - 14, 68, 8, PL, "navy", 1.6); f.rect(x - 37, yF - 6, 74, 6, MORT, "navy", 1.3); anchor(f, x, yF - 14, yF + 110, 9, "plate", 2, proj=20); f.vdim(x - 84, yF - 52, yF + 110, "×", side="l", ext=x - 8, c="red", size=20); f.vdim(x + 84, yF, yF + 110, "○", ext=x + 10, c="teal", size=20)
    s = 4.6; y = 176
    for X, r, t, col, fl in ((b.cx - 68, 10, "314", "red", "#fae0da"), (b.cx + 68, 17.6545 / 2, "245", "teal", TF)): f.circle(X, y, round(r * s, 1), fl, col, 2.6); f.t(X, y - 8, t, 21, col, True); f.t(X, y + 15, "mm^2", 15.5, col)
    f.t(b.cx - 68, y + 68, "径の円", 17, "red", True); f.t(b.cx + 68, y + 68, "ねじ部", 17, "teald", True)
    for X, n, col in ((c.cx - 68, 1, "red"), (c.cx + 68, 2, "teal")): yb = 206; f.rect(X - 50, yb, 100, 16, PL, "navy", 1.8); f.rect(X - 50, yb + 16, 100, 10, MORT, "navy", 1.4); concrete(f, X - 50, yb + 26, 100, 44); anchor(f, X, yb, yb + 66, 16, "plate", n, proj=20); thr(f, X, yb - 3 - n * 13.6 - 17, yb - 6 - n * 13.6, 16, 5); f.t(X, 118, "1つ" if n == 1 else "二重", 17, col, True)
    for p, ng, ok in ((a, "ボルトの上端から測る", "基礎の上面から測る"), (b, "235×314 で計算", "235×245 で計算"), (c, "ゆるむおそれがある", "戻り止めになる")):
        f.rect(p.x0 + 4, 300, p.w - 8, 48, "#fdf1ee"); f.rect(p.x0 + 4, 358, p.w - 8, 48, "#e9f6f2"); f.cross(p.x0 + 28, 324, 8); f.check(p.x0 + 28, 382, 10); f.t(p.x0 + 52, 324, ng, 18, "red", True, "l", maxw=p.w - 62); f.t(p.x0 + 52, 382, ok, 18, "teald", True, "l", maxw=p.w - 62)
    F.append(f)


def f13():
    f = Fig("acb13_mondai", 384); p, = f.panels("練習問題：M24 のアンカーボルトの定着長さと、引っ張れる力は？", ["o"], bottom=384); x, yF = 330, 168
    concrete(f, x - 130, yF, 260, 200); f.rect(x - 70, yF - 10, 140, 10, MORT, "navy", 1.4); f.rect(x - 68, yF - 26, 136, 16, PL, "navy", 1.9); anchor(f, x, yF - 26, yF + 160, 12, "plate", 2, proj=14); f.arrow(x, 96, x, 66, "orange", 5, 13); f.t(x + 16, 78, "引っ張る力", 17, "#b24d0c", True, "l"); f.vdim(x - 152, yF, yF + 160, "（1）何 mm 以上？", side="l", ext=x - 24, c="red", size=17)
    f.t(520, 140, "M24（径 24 mm）", 19, "navy", True, "l"); f.t(520, 176, "基準強度 F ＝ 235 N/mm^2", 18, "navy", a="l"); f.t(520, 210, "ねじ部の有効断面積 353 mm^2", 18, "navy", a="l"); f.t(520, 262, "（2）短期に引っ張れる力は、", 18, "red", True, "l"); f.t(558, 290, "1本で約何 kN？", 18, "red", True, "l"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
