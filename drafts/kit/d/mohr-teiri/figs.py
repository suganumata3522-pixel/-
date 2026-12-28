# -*- coding: utf-8 -*-
"""モールの定理 — 図版（M図・Q図・たわみは mech.Beam の計算結果から描く）"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from mech import Beam
F = []; L0 = 6.0; SS = [(0, "pin"), (L0, "roller")]


def conj(b, sup, hinges=(), N=60):
    """M/EI を下向き＋の荷重として載せた「仮の梁」"""
    xs = [b.L * i / N for i in range(N + 1)]
    return Beam(b.L, sup, [("tri", p, q, b.at("M", p, "r"), b.at("M", q, "l")) for p, q in zip(xs, xs[1:])], hinges=hinges).solve()


B1 = Beam(L0, SS, [("P", 3, 30, "P")]).solve(); C1 = conj(B1, SS)                      # 単純梁・中央集中
B2 = Beam(L0, [(0, "fix")], [("P", L0, 30, "P")]).solve(); C2 = conj(B2, [(L0, "fix")])  # 片持ち梁・先端集中
B3 = Beam(L0, [(0, "fix")], [("w", 0, L0, 10, "w")]).solve(); C3 = conj(B3, [(L0, "fix")])  # 片持ち梁・等分布
B4 = Beam(L0, SS, [("w", 0, L0, 10, "w")]).solve(); C4 = conj(B4, SS)                  # 単純梁・等分布


def eload(f, b, x0, x1, y, h, xa=0.0, xb=None, w=7, step=27, arrows=True, skip=False):
    """弾性荷重。M が下側引張(＋)なら梁の上に下向き、上側引張(−)なら梁の下に上向き。形は M の計算値"""
    xb = b.L if xb is None else xb; m = max(abs(v) for v in b.M); X = lambda v: x0 + (x1 - x0) * (v - xa) / (xb - xa)
    N = 60; g = [xa + (xb - xa) * i / N for i in range(N + 1)]; val = lambda v: b.at("M", v, "l" if v > xa else "r") / m * h
    s = 1 if sum(val(v) for v in g) > 0 else -1; yb = y - s * (w / 2 + 3); pts = [(X(v), yb - val(v)) for v in g]
    f.poly([(X(xa), yb)] + pts + [(X(xb), yb)], F_M); f.poly([(X(xa), yb)] + pts + [(X(xb), yb)], "none", "red", 2.2, closed=False)
    n = max(4, round((x1 - x0) / step))
    for i in range(n + 1):
        v = xa + (xb - xa) * i / n; q = val(v)
        if arrows and abs(q) > 13 and not (skip and i == 0): f.arrow(X(v), yb - q, X(v), yb, "orange", 2.4, 8)   # skip=固定端の斜線と重なる端の矢印を省く
    return X


def ends(f, x0, x1, y, c="navy", dy=0): f.t(x0 - 22, y + dy, "A", 18, c, True); f.t(x1 + 22, y + dy, "B", 18, c, True)


def f01():
    f = Fig("moj01_toha", 428, "M/EI を荷重とみなすと、せん断力がたわみ角、曲げモーメントがたわみになります。", "単純梁の例です。固定端のある梁は、支点を入れ替えてから M/EI を載せます。")
    a, b, c = f.panels(["① 実際の梁の M図", "② M/EI を荷重にする", "③ 仮の梁の Q と M"], ["n", "o", "t"])
    x0, x1 = a.x0 + 38, a.x1 - 38; f.beam_load(B1, x0, x1, 146, P_len=36, sup_s=0.85); f.beam_diag(B1, x0, x1, 222, 50, "M", labels=None, name=False); f.t(a.cx, 304, "曲げモーメント M", 17, "red", True)
    x0, x1 = b.x0 + 38, b.x1 - 38; eload(f, B1, x0, x1, 206, 64); f.beam(x0, x1, 206); f.support("pin", x0, 209.5, s=0.85); f.support("roller", x1, 209.5, s=0.85)
    f.t(b.cx, 104, "M を EI で割った荷重", 17, "orange", True); f.t(b.cx, 268, "この荷重を「弾性荷重」、", 16, "slate"); f.t(b.cx, 292, "載せる梁を「仮の梁」と呼ぶ", 16, "slate")
    x0, x1 = c.x0 + 30, c.x1 - 30; f.beam_diag(C1, x0, x1, 128, 34, "Q", labels=None, name=False, signs=False); f.t(c.cx, 182, "せん断力 Q ＝ たわみ角 θ", 17, "blue", True)
    f.beam_diag(C1, x0, x1, 222, 50, "M", labels=None, name=False); f.t(c.cx, 304, "曲げ M ＝ たわみ δ", 17, "red", True); F.append(f)


def f02():
    f = Fig("moj02_kakudo", 384, "たわみ角 θ は梁の傾き、たわみ δ は梁が下がった量です。", "この記事では、右へ行くほど下がる傾きと、下向きのたわみを＋とします。")
    a, b = f.panels(["単純梁の中央に荷重", "片持ち梁の先端に荷重"], ["n", "n"])
    x0, x1, y = a.x0 + 62, a.x1 - 62, 150; h = 66; f.line(x0, y, x1, y, "slate", 1.6, "3 4"); f.beam_defl(B1, x0, x1, y, h, "navy", 5, None); f.support("pin", x0, y + 2); f.support("roller", x1, y + 2); f.load(a.cx, y, 34, "P")
    s = 3 * h / (x1 - x0); f.line(x0, y, x0 + 118, y + s * 118, "orange", 2.2, "7 5"); f.path(f"M {x0 + 84} {y} A 84 84 0 0 1 {x0 + 84 * math.cos(math.atan(s)):.1f} {y + 84 * math.sin(math.atan(s)):.1f}", "orange", 2.4); f.t(x0 + 100, y + 17, "θ", 19, "orange", True)
    f.vdim(a.cx, y + 2, y + h - 3, "δ", "orange", 20); f.line(a.cx - 48, y + h + 5, a.cx + 48, y + h + 5, "teal", 2.2); f.t(a.cx, y + h + 26, "中央は傾きが 0", 16, "teald", True); f.t(a.cx, 276, "支点は δ ＝ 0 だが、傾きはある", 16.5, "slate")
    x0, x1 = b.x0 + 62, b.x1 - 84; f.line(x0, y, x1, y, "slate", 1.6, "3 4"); r = f.beam_defl(B2, x0, x1, y, h, "navy", 5, None); f.support("fix", x0, y, side="l"); f.load(x1, y + h, 22, None); f.t(x1 + 22, y + h - 18, "P", 18, "orange", True)
    s = 1.5 * h / (x1 - x0); xs = x1 - 118; f.line(x1, y + h, xs, y + h - s * 118, "orange", 2.2, "7 5"); 
    f.vdim(x1 + 38, y, y + h, "δ", "orange", 20, ext=x1 + 8); f.line(xs, y + h - s * 118, xs + 104, y + h - s * 118, "slate", 1.4, "3 4")
    q = math.atan(s); f.path(f"M {xs + 80} {y + h - s * 118:.1f} A 80 80 0 0 1 {xs + 80 * math.cos(q):.1f} {y + h - s * 118 + 80 * math.sin(q):.1f}", "orange", 2.4); f.t(xs + 96, y + h - s * 118 + 15, "θ", 19, "orange", True)
    f.t(x0 + 12, y + 50, "固定端は", 16, "teald", True, "l"); f.t(x0 + 12, y + 74, "θ ＝ 0、δ ＝ 0", 16, "teald", True, "l"); f.t(b.cx, 276, "先端で θ も δ も最大になる", 16.5, "slate"); F.append(f)


def f03():
    f = Fig("moj03_tashikomi", 452, "小さな曲がりを足すと傾きの変化、傾きを足していくと下がった量になります。", "曲がりは大きく誇張しています。継ぎ目の短い線は計算上の区切りで、ヒンジではありません。")
    a, b = f.panels(["梁を短く切った1区間", "区間をつなぐと、たわみの形になる"], ["n", "t"], [1, 1.15])
    cx, cy, R, t, al = a.cx, 92, 168, 21, 17; P = lambda r, d: (cx + r * math.sin(math.radians(d)), cy + r * math.cos(math.radians(d)))
    A = [-al + 2 * al * i / 30 for i in range(31)]
    for d in (-al, al): f.line(cx, cy, *P(R - t, d), "slate", 1.5, "5 5")
    f.poly([P(R - t, d) for d in A] + [P(R + t, d) for d in A[::-1]], STEEL, "navy", 2.4); f.curve([P(R, d) for d in A], "orange", 2.2, "7 5")
    f.curve([P(56, d) for d in A], "orange", 2.6); f.leader(cx + 50, 118, *P(56, 9), "orange"); f.t(cx + 56, 112, "両端の傾きの差", 16.5, "orange", True, "l")
    xl, yl = P(R, -al - 15); f.moment(xl - 8, yl + 6, 22, True, c="red"); xr, yr = P(R, al + 15); f.moment(xr + 8, yr + 6, 22, False, c="red"); f.t(xl - 46, yl + 8, "M", 19, "red", True); f.t(xr + 46, yr + 8, "M", 19, "red", True)
    f.t(cx, cy + R + t + 17, "破線（中立軸）の長さ ＝ Δx", 16, "orange"); f.eq(cx, 338, "傾きの差 = \\frac{M}{EI} \\times Δx", 20, "orange")
    x0, x1, y, h = b.x0 + 66, b.x1 - 66, 136, 118; X = lambda v: x0 + (x1 - x0) * v / 6; m = max(-v for v in B1.v); Y = lambda v: y - B1.at("v", v) / m * h
    f.line(x0, y, x1, y, "slate", 1.6, "3 4"); s = (Y(2) - Y(1)); f.line(X(2), Y(2), X(3) + 14, Y(2) + s * (1 + 14 / (X(1) - X(0))), "orange", 2.2, "7 5")
    f.curve([(X(i), Y(i)) for i in range(7)], "navy", 5)
    for i in range(1, 6):                       # 継ぎ目：部材に直交する短い目盛り（白丸は中間ヒンジの記号なので使わない）
        tx, ty = X(i + 1) - X(i - 1), Y(i + 1) - Y(i - 1); r = math.hypot(tx, ty); f.line(X(i) + ty / r * 11, Y(i) - tx / r * 11, X(i) - ty / r * 11, Y(i) + tx / r * 11, "navy", 2.4)
    f.support("pin", x0, y + 3); f.support("roller", x1, y + 3); f.t(X(3) + 24, Y(2) + s + 22, "まっすぐ進んだ場合", 15.5, "orange", a="l", maxw=150)
    f.t(b.cx, 100, "継ぎ目ごとに、少しずつ向きが変わる", 16.5, "navy", True); f.eq(b.cx, 338, "下がる量 = 傾き \\times Δx の合計", 19, "orange"); F.append(f)


def f04():
    f = Fig("moj04_taiou", 470, "荷重 → Q → M と、M/EI → θ → δ は、同じ足し算を2回くり返す関係です。", "載せるものの形が同じなら、出てくる図の形も同じです。だから Q と M の計算を借りられます。")
    ps = f.panels(["載せるもの", "1回足し込む", "2回足し込む"], ["o", "n", "t"], x0=112, gap=34, divider=False); Y1, Y2 = 164, 318; H = 50
    f.t(54, Y1 - 24, "力の計算", 18, "navy", True); f.t(54, Y2 - 24, "変形の計算", 18, "navy", True); f.line(10, 236, W - 10, 236, "line", 1.5)
    U = Beam(L0, SS, [("tri", 0, 3, 0, 10), ("tri", 3, 6, 10, 0)]).solve()
    x0, x1 = ps[0].x0 + 26, ps[0].x1 - 26; xm = (x0 + x1) / 2; f.poly([(x0, Y1 - 7), (xm, Y1 - 7 - H), (x1, Y1 - 7)], "#fbeee2", "orange", 2.4)
    for i in range(1, 8):
        x = x0 + (x1 - x0) * i / 8; q = H * (1 - abs(i - 4) / 4)
        if q > 12: f.arrow(x, Y1 - 7 - q, x, Y1 - 7, "orange", 2.4, 8)
    f.beam(x0, x1, Y1); f.support("pin", x0, Y1 + 3, s=0.7); f.support("roller", x1, Y1 + 3, s=0.7); f.t(xm, Y1 + 45, "荷重 w", 18, "orange", True)
    eload(f, B1, x0, x1, Y2, H); f.beam(x0, x1, Y2); f.support("pin", x0, Y2 + 3, s=0.7); f.support("roller", x1, Y2 + 3, s=0.7); f.t(xm, Y2 + 45, "弾性荷重 M/EI", 18, "red", True)
    x0, x1 = ps[1].x0 + 20, ps[1].x1 - 20; xm = (x0 + x1) / 2; f.beam_diag(U, x0, x1, Y1 - 18, 38, "Q", labels=None, name=False, signs=False); f.t(xm, Y1 + 45, "せん断力 Q", 18, "blue", True)
    for v0, sg, fl in ((0, 1, "#fbe3cf"),):
        mt = max(abs(v) for v in B1.th); X = lambda v: x0 + (x1 - x0) * v / L0; pts = [(X(p), Y2 - 18 + v / mt * 38) for p, v in zip(B1.x, B1.th)]
        f.poly([(x0, Y2 - 18)] + pts + [(x1, Y2 - 18)], fl); f.curve([(x0, Y2 - 18)] + pts + [(x1, Y2 - 18)], "orange", 2.6); f.line(x0, Y2 - 18, x1, Y2 - 18, "navy", 2.6); f.t(xm, Y2 + 45, "たわみ角 θ", 18, "orange", True)
    x0, x1 = ps[2].x0 + 20, ps[2].x1 - 20; xm = (x0 + x1) / 2; f.beam_diag(U, x0, x1, Y1 - 44, 56, "M", labels=None, name=False); f.t(xm, Y1 + 45, "曲げモーメント M", 18, "red", True)
    mv = max(abs(v) for v in B1.v); X = lambda v: x0 + (x1 - x0) * v / L0; pts = [(X(p), Y2 - 44 - v / mv * 56) for p, v in zip(B1.x, B1.v)]
    f.poly([(x0, Y2 - 44)] + pts, "#fbe3cf"); f.curve(pts, "orange", 2.6); f.line(x0, Y2 - 44, x1, Y2 - 44, "navy", 2.6); f.t(xm, Y2 + 45, "たわみ δ", 18, "orange", True)
    for i in (0, 1):
        for y in (Y1 - 18, Y2 - 18): f.arrow(ps[i].x1 - 4, y, ps[i + 1].x0 + 4, y, "teal", 4, 12)
    F.append(f)


def f05():
    f = Fig("moj05_yomikae", 498, "固定端と自由端、中間支点と中間ヒンジは、仮の梁では入れ替わります。", "上の3段は、梁の左端どうしを比べています。≠ 0 は「0 とは限らない」の意味です。"); f.table = True
    a, b, c = f.panels(["実際の梁", "θ ＝ Q、δ ＝ M と読み替える", "仮の梁"], ["n", "o", "t"], [1, 1.25, 1], size=20); rh = 71
    rows = [("単純支持の端", "θ ≠ 0、δ ＝ 0", "Q ≠ 0、M ＝ 0", "単純支持の端"), ("固定端", "θ ＝ 0、δ ＝ 0", "Q ＝ 0、M ＝ 0", "自由端"), ("自由端", "θ ≠ 0、δ ≠ 0", "Q ≠ 0、M ≠ 0", "固定端"),
            ("中間支点", "δ ＝ 0、傾きは左右で同じ", "M ＝ 0、Q は左右で同じ", "中間ヒンジ"), ("中間ヒンジ", "δ ≠ 0、傾きが左右で違う", "M ≠ 0、Q が左右で違う", "中間支点")]
    def part(p, k, y):
        x0, x1 = p.x0 + 26, p.x0 + 126; xm = (x0 + x1) / 2; f.beam(x0, x1, y, 6)
        if k == "単純支持の端": f.support("pin", x0, y + 3, s=0.72)
        elif k == "固定端": f.support("fix", x0, y, side="l", s=0.72)
        elif k == "自由端": f.arrow(x0, y - 23, x0, y - 5, "orange", 2.4, 8); f.t(x0 + 9, y - 17, "この端", 14.5, "orange", a="l")
        elif k == "中間支点": f.support("pin", xm, y + 3, s=0.72)
        elif k == "中間ヒンジ": f.node(xm, y, 6)
        f.t(x1 + 18, y, k, 17, "navy", True, "l", maxw=p.x1 - x1 - 20)
    for i, (k, d1, d2, k2) in enumerate(rows):
        y = 96 + rh * i
        if i: f.line(8, y - 32, W - 8, y - 32, "line", 1.2)
        part(a, k, y - 2); part(c, k2, y - 2); f.t(b.cx, y - 13, d1, 16.5, "orange", True); f.t(b.cx, y + 13, "→ " + d2, 16.5, "teald", True)
    F.append(f)


def f06():
    f = Fig("moj06_muki", 532, "弾性荷重は、M図を描いた側（引張側）へ向けて載せます。", "どちらの梁も、仮の梁の M図は下側に出ます。その形が、下向きのたわみの形です。")
    for p, b, c, k in zip(f.panels(["単純梁：M図は下側", "片持ち梁：M図は上側"], ["n", "n"]), (B1, B2), (C1, C2), (0, 1)):
        x0, x1 = p.x0 + 100, p.x1 - 50; f.beam_load(b, x0, x1, 116 if k == 0 else 142, P_len=24, sup_s=0.75, lbl=False) if 0 else None
        ym = 100 if k == 0 else 148; f.beam_diag(b, x0, x1, ym, 48, "M", labels=None, name=False); f.beam(x0, x1, ym, 5)
        if k == 0: f.support("pin", x0, ym + 2, s=0.7); f.support("roller", x1, ym + 2, s=0.7)
        else: f.support("fix", x0, ym, side="l", s=0.75)
        f.t(p.x0 + 40, 124, "M図", 17, "red", True)
        yc = 264 if k == 0 else 214; eload(f, b, x0, x1, yc, 50); f.beam(x0, x1, yc)
        if k == 0: f.support("pin", x0, yc + 3, s=0.7); f.support("roller", x1, yc + 3, s=0.7)
        else: f.support("fix", x1, yc, side="r", s=0.85)
        f.t(p.x0 + 40, 228, "弾性荷重", 16, "orange", True); f.t(p.x0 + 40, 250, "下向き" if k == 0 else "上向き", 16, "orange", True)
        yd = 340; f.beam_diag(c, x0, x1, yd, 58, "M", labels=None, name=False); f.t(p.x0 + 40, yd + 18, "仮の梁の", 15.5, "red", True); f.t(p.x0 + 40, yd + 40, "M ＝ δ", 17, "red", True); f.t(p.cx + 20, yd + 82, "下側に出る ＝ 下向きにたわむ", 16.5, "teald", True)
    F.append(f)


def f07():
    f = Fig("moj07_rei1", 470, "仮の梁の反力は、三角形の半分の面積。これが端のたわみ角です。", "半分の三角形は、底辺が L/2、高さが PL/4EI です。面積は PL²/16EI になります。".replace("²", "^2"))
    a, b = f.panels(["実際の梁の M図", "仮の梁に M/EI を載せる"], ["n", "o"])
    x0, x1 = a.x0 + 60, a.x1 - 60; f.beam_load(B1, x0, x1, 146, P_len=36); f.beam_diag(B1, x0, x1, 224, 52, "M", labels=None, name=False); ends(f, x0, x1, 146); f.eq(a.cx, 308, "\\frac{PL}{4}", 20, "red")
    x0, x1 = b.x0 + 74, b.x1 - 74; y = 212; eload(f, B1, x0, x1, y, 70); f.beam(x0, x1, y); f.support("pin", x0, y + 3); f.support("roller", x1, y + 3); f.eq(b.cx, 98, "高さ \\frac{PL}{4EI}", 19, "red"); ends(f, x0, x1, y)
    f.react(x0, y + 33, None, 30); f.react(x1, y + 42, None, 30); f.eq(x0, 314, "\\frac{PL^2}{16EI}", 20, "teal"); f.eq(x1, 322, "\\frac{PL^2}{16EI}", 20, "teal")
    f.dim(x0, b.cx, 368, "L/2", ext=354); f.dim(b.cx, x1, 368, "L/2", ext=354); F.append(f)


def f08():
    f = Fig("moj08_chuuou", 462, "中央で切ると、曲げモーメントは PL^3/48EI。これが中央のたわみです。", "合力の大きさは反力と同じです。三角形の重心は、高い側（中央）から底辺の 1/3 の位置です。")
    a, b = f.panels(["仮の梁の左半分", "切り口まわりのモーメント"], ["n", "t"], [1.05, 1])
    x0, x1, y = a.x0 + 84, a.x1 - 96, 196; X = eload(f, B1, x0, x1, y, 74, 0, 3, arrows=False); f.beam(x0, x1, y); f.line(x1 + 3, y - 92, x1 + 3, y + 26, "red", 2.4, "6 4"); f.t(x1 + 3, y - 104, "中央（切り口）", 16, "red", True)
    xg = X(2); f.arrow(xg, y - 98, xg, y - 6, "orange", 5, 14); f.eq(xg - 46, 116, "\\frac{PL^2}{16EI}", 20, "orange"); f.react(x0, y + 2, None, 40); f.eq(x0, 274, "\\frac{PL^2}{16EI}", 20, "teal"); f.t(x0 - 22, y, "A", 18, "navy", True)
    f.dim(xg, x1, 236, "L/6", ext=208); f.dim(X(0), x1, 324, "L/2", ext=308); f.moment(x1 + 44, y, 22, False, c="red"); f.t(x1 + 82, y, "δ", 20, "red", True)
    f.t(b.cx, 90, "反力 × 腕 − 弾性荷重 × 腕", 17, "slate"); f.eq(b.cx, 136, "δ = \\frac{PL^2}{16EI} \\times \\frac{L}{2} - \\frac{PL^2}{16EI} \\times \\frac{L}{6}", 20); f.eq(b.cx, 206, "= \\frac{PL^3}{32EI} - \\frac{PL^3}{96EI}", 20); f.eq(b.cx, 272, "= \\frac{(3-1)PL^3}{96EI}", 20); f.eq(b.cx, 340, "= \\frac{PL^3}{48EI}", 23, "teal"); F.append(f)


def f09():
    f = Fig("moj09_suuchi", 408, "端の傾きは約 1/219、中央のたわみは約 9.13 mm です。", "1/219 は、219 mm 進むと 1 mm 下がる傾きです。梁の自重は含めていません。")
    a, b = f.panels(["計算する鉄骨の梁", "たわんだ形（縦は大きく誇張）"], ["n", "t"], [1.15, 1])
    B = Beam(L0, SS, [("P", 3, 30, "P = 30 kN")]).solve(); x0, x1 = a.x0 + 40, a.x1 - 176; r = f.beam_load(B, x0, x1, 156, P_len=40, react="num" if 0 else None); f.dim(x0, x1, 226, "L = 6 m", ext=202); ends(f, x0, x1, 156, dy=-14)
    f.hsec(a.x1 - 74, 166, 108, 54, 5, 7); f.t(a.x1 - 74, 98, "断面", 16, "slate"); f.t(a.x1 - 90, 244, "H-300×150×6.5×9", 16, "navy", True); f.t(a.cx, 278, "I ＝ 7210 cm^4（断面二次モーメント）", 16, "slate"); f.t(a.cx, 304, "E ＝ 205000 N/mm^2（ヤング係数）", 16, "slate")
    x0, x1, y, h = b.x0 + 56, b.x1 - 56, 150, 78; f.line(x0, y, x1, y, "slate", 1.6, "3 4"); f.beam_defl(B, x0, x1, y, h, "navy", 5, None); f.support("pin", x0, y + 3); f.support("roller", x1, y + 3); f.vdim(b.cx, y, y + h - 3, "9.13 mm", "orange", 18); ends(f, x0, x1, y, dy=-8)
    s = 3 * h / (x1 - x0); f.line(x0, y, x0 + 92, y + 92 * s, "orange", 2.2, "7 5"); f.t(b.cx, 112, "もとの位置", 15.5, "slate"); f.t(b.cx, 256, "中央のたわみ δ", 16.5, "orange", True); f.leader(x0 + 8, 278, x0 + 92, y + 92 * s, "orange"); f.t(b.cx - 20, 300, "A端の傾き θ_{A} ＝ 0.00457 rad（約 1/219）", 16.5, "orange", True, maxw=b.w - 50); F.append(f)


def cant(f, B, qlab, area, arm_l, arm_s, mlab, xg):
    a, b, c = f.panels(["実際の梁と M図", "仮の梁（固定端と自由端を交換）", "B点の Q と M"], ["n", "o", "t"], [1, 1.16, 0.9], size=19)
    x0, x1 = a.x0 + 54, a.x1 - 40; u = f.udl; f.udl = lambda q0, q1, *r, **o: u(q0 + 10, q1, *r, **o); f.beam_load(B, x0, x1, 138, P_len=32, w_h=26, sup_s=0.75); del f.udl; f.beam_diag(B, x0, x1, 262, 54, "M", labels=None, name=False); f.eq(x0 - 26, 236, mlab, 20, "red"); ends(f, x0, x1, 138); f.t(a.cx + 24, 288, "M図（上側が引張）", 16.5, "red", True); f.dim(x0, x1, 318, "L", ext=278)
    x0, x1, y = b.x0 + 64, b.x1 - 48, 128; f.eq(x0 - 32, y + 50, qlab, 20, "red"); X = lambda v: x0 + (x1 - x0) * v / L0; eload(f, B, x0, x1, y, 74, arrows=False); f.beam(x0, x1, y); f.support("fix", x1, y, side="r", s=0.9); ends(f, x0, x1, y, dy=0) if 0 else (f.t(x0 - 22, y, "A", 18, "navy", True), f.t(x1 + 24, y, "B", 18, "navy", True))
    f.arrow(X(xg), 246, X(xg), y + 8, "orange", 5, 14); f.eq(X(xg) + 14, 246, "合力 " + area, 20, "orange", "l"); f.dim(X(xg), x1, 294, arm_l, ext=280); f.t(b.cx, 94, "A は自由端、B は固定端になる", 15.5, "slate"); f.dim(x0, X(xg), 294, arm_s, ext=280)
    return c


def f10():
    f = Fig("moj10_rei2", 428, "固定端と自由端を入れ替えてから載せると、先端の θ と δ が出ます。", "三角形の重心は、高い側の A から L/3、B からは 2L/3 の位置です。")
    c = cant(f, B2, "\\frac{PL}{EI}", "\\frac{PL^2}{2EI}", "2L/3", "L/3", "PL", 2.0)
    f.t(c.cx, 92, "Q ＝ 三角形の面積", 16.5, "slate"); f.eq(c.cx, 134, "θ_B = \\frac{PL^2}{2EI}", 21, "teal"); f.line(c.x0 + 16, 176, c.x1 - 16, 176, "line", 1.4)
    f.t(c.cx, 200, "M ＝ 面積 × 腕の長さ", 16.5, "slate"); f.eq(c.cx, 244, "δ_B = \\frac{PL^2}{2EI} \\times \\frac{2L}{3}", 20); f.eq(c.cx, 306, "= \\frac{PL^3}{3EI}", 21, "teal"); F.append(f)


def f11():
    f = Fig("moj11_houbutsu", 432, "この放物線の面積は長方形の 1/3、重心は先端から 3L/4 です。", "左の先端Bが、右の頂点に対応します。M も切り口の面積も、x の2乗で増えます。")
    a, b = f.panels(["M図の面積と重心", "四角すいで考えると"], ["n", "t"])
    x0, x1, y, h = a.x0 + 92, a.x1 - 60, 252, 134; X = lambda v: x1 - (x1 - x0) * v; f.rect(x0, y - h, x1 - x0, h, "none", "slate", 1.6, dash="6 5"); pts = [(X(i / 40), y - h * (i / 40)**2) for i in range(41)]; f.poly([(x1, y)] + pts + [(x0, y)], F_M, "red", 2.6); f.line(x0, y, x1, y, "navy", 5)
    f.eq(x0 - 44, y - h + 12, "\\frac{wL^2}{2}", 20, "red"); f.t(a.cx + 42, y - h + 30, "長方形", 16, "slate"); xg = X(0.75); yg = y - h * 0.3; f.line(xg, yg + 8, xg, 282, "orange", 1.4, "4 4"); f.circle(xg, yg, 6, "orange", "white", 1.6)   # 重心の高さは 3h/10
    f.t(xg - 12, yg - 1, "重心", 16, "orange", True, "r"); xm = X(0.5); f.line(xm, y - 3, xm, y - h * 0.25, "red", 3); f.t(xm - 13, y - 17, "M", 16, "red", True); f.dim(xm, x1, y - h * 0.46, "x", "red", 18, ext=y - h * 0.25 - 4); f.t(x0 - 6, y + 20, "A（固定端）", 16, "navy", True); f.t(x1 + 4, y + 20, "B（先端）", 16, "navy", True); f.dim(xg, x1, 296, "3L/4", ext=285) ; f.dim(x0, x1, 324, "L", ext=302)
    ax, ay = b.x1 - 50, 190; bx = b.x0 + 86; dx, dy = 34, 26; s = 56
    def sq(t):       # 頂点から t(0〜1) の切り口（奥行きは斜め）
        cx = ax + (bx - ax) * t; return [(cx - dx * t, ay - s * t + dy * t), (cx - dx * t, ay + s * t + dy * t), (cx + dx * t, ay + s * t - dy * t), (cx + dx * t, ay - s * t - dy * t)]
    q = sq(1); f.poly([(ax, ay), q[3], q[2]], "#dfeee9", None); f.poly([(ax, ay), q[3], q[0]], "#eef7f4", "teal", 2.2); f.poly([(ax, ay), q[0], q[1]], "#d8efe9", "teal", 2.2); f.poly([(ax, ay), q[2], q[1]], "#c9e5dc", "teal", 2.2); f.line(*q[2], *q[3], "teal", 1.6, "5 4"); 
    m = sq(0.5); f.poly(m, "#f8dfd8", "red", 2.2); mx = (ax + bx) / 2; f.line(mx, ay, mx, 256, "red", 1.1, "4 4"); f.circle(mx, ay, 3, "red", None); f.dim(mx, ax, 262, "x", "red", 18); f.line(ax, ay + 6, ax, 267, "red", 1.1, "4 4"); f.t(ax + 4, ay - 24, "頂点", 16, "navy", True); f.t(b.cx + 60, 96, "切り口の面積は x^2 に比例", 16.5, "red", True); f.line(b.cx + 40, 108, m[3][0], m[3][1], "red", 1.4)
    f.t(b.cx, 296, "体積は、底面積 × 高さの 1/3", 17, "teald", True); f.t(b.cx, 322, "重心は、頂点から高さの 3/4", 17, "teald", True); F.append(f)


def f12():
    f = Fig("moj12_rei3", 428, "等分布荷重でも手順は同じです。違うのは、面積と重心の位置だけです。", "合力の矢印は放物線の重心を通ります。腕の長さは B から 3L/4 です。")
    c = cant(f, B3, "\\frac{wL^2}{2EI}", "\\frac{wL^3}{6EI}", "3L/4", "L/4", "\\frac{wL^2}{2}", 1.5)
    f.t(c.cx, 92, "Q ＝ 放物線の面積", 16.5, "slate"); f.eq(c.cx, 134, "θ_B = \\frac{wL^3}{6EI}", 21, "teal"); f.line(c.x0 + 16, 176, c.x1 - 16, 176, "line", 1.4)
    f.t(c.cx, 200, "M ＝ 面積 × 腕の長さ", 16.5, "slate"); f.eq(c.cx, 244, "δ_B = \\frac{wL^3}{6EI} \\times \\frac{3L}{4}", 20); f.eq(c.cx, 306, "= \\frac{wL^4}{8EI}", 21, "teal"); F.append(f)


def f13():
    f = Fig("moj13_hanbun", 426, "単純梁の右半分は、長さ L/2 の片持ち梁を P/2 で押し上げた形と同じです。", "左右対称なので、中央の傾きは 0 です。そのため中央を固定端とみなせます。")
    a, b = f.panels(["単純梁の中央に P", "右半分だけを見る"], ["n", "t"])
    x0, x1, y, h = a.x0 + 62, a.x1 - 62, 160, 60; f.line(x0, y, x1, y, "slate", 1.6, "3 4"); f.beam_defl(B1, x0, x1, y, h, "navy", 5, None); f.support("pin", x0, y + 3); f.support("roller", x1, y + 3); f.load(a.cx, y + h, 86, "P"); f.react(x0, y + 33, "P/2", 32); f.react(x1, y + 42, "P/2", 32)
    f.line(a.cx - 52, y + h + 8, a.cx + 52, y + h + 8, "teal", 2.4); f.t(a.cx, y + h + 30, "傾き 0", 17, "teald", True); f.dim(x0, a.cx, 308, "L/2", ext=292); f.dim(a.cx, x1, 308, "L/2", ext=292)
    R = Beam(3, [(0, "fix")], [("P", 3, -15)]).solve(); x0, x1 = b.x0 + 70, b.x1 - 110; y2 = y + h; f.line(x0, y2, x1 + 46, y2, "slate", 1.6, "3 4"); m = max(R.v); f.curve([(x0 + (x1 - x0) * p / 3, y2 - v / m * h) for p, v in zip(R.x, R.v)], "navy", 6); f.support("fix", x0, y2, side="l"); f.arrow(x1, y2 + 48, x1, y + 6, "teal", 4.6); f.t(x1, y2 + 62, "P/2", 18, "teal", True)
    f.vdim(x1 + 34, y, y2, "δ", "orange", 20, ext=x1 + 8); f.t(x0 + 10, y2 - 46, "中央", 16.5, "teald", True, "l"); f.dim(x0, x1, 308, "L/2", ext=294)
    f.eq(b.cx, 106, "δ = \\frac{(P/2)(L/2)^3}{3EI} = \\frac{PL^3}{48EI}", 20, "teal"); F.append(f)


def f14():
    f = Fig("moj14_machigai", 478, "支点の入れ替え、腕の長さ、単位の3つを、最後に見直します。")
    ps = f.panels(["固定端の入れ替え", "重心までの腕の長さ", "単位（N と mm）"])
    for p in ps: f.cross(p.x0 + 16, 88, 7); f.check(p.x0 + 16, 260, 9); f.line(p.x0 + 6, 238, p.x1 - 6, 238, "line", 1.3)
    p = ps[0]; x0, x1 = p.x0 + 68, p.x1 - 48
    for y, k in ((104, 0), (276, 1)):
        eload(f, B2, x0, x1, y, 54, skip=not k); f.beam(x0, x1, y, 6); f.support("fix", x1 if k else x0, y, side="r" if k else "l", s=0.8); f.t(x0 - (20 if k else 24), y, "A", 17, "navy", True); f.t(x1 + (24 if k else 20), y, "B", 17, "navy", True)
    f.t(p.cx, 186, "A を固定のままにする", 16, "slate"); f.t(p.cx, 212, "→ B で δ ＝ 0 になってしまう", 15.5, "slate"); f.t(p.cx, 362, "B を固定端にする", 16.5, "teald", True); f.t(p.cx, 388, "→ B で δ が出る", 15.5, "slate")
    p = ps[1]; x0, x1 = p.x0 + 66, p.x1 - 50; X = lambda v: x0 + (x1 - x0) * v / L0
    for y, k in ((104, 0), (276, 1)):
        eload(f, B2, x0, x1, y, 48, arrows=False); f.beam(x0, x1, y, 6); f.support("fix", x1, y, side="r", s=0.8); f.t(x0 - 20, y, "A", 17, "navy", True); f.t(x1 + 24, y, "B", 17, "navy", True); g = X(2); f.arrow(g, y + 58, g, y + 7, "orange", 4.4, 12)
        if k: f.dim(g, x1, y + 70, "2L/3", size=15)
        else: f.dim(x0, g, y + 66, "L/3", "red", 15)
    f.t(p.cx, 194, "A からの L/3 をかけてしまう", 16, "slate"); f.t(p.cx, 218, "→ δ が半分になる", 15.5, "slate"); f.t(p.cx, 378, "求めたい B からの距離を使う", 16.5, "teald", True)
    p = ps[2]; x0, x1 = p.x0 + 44, p.x1 - 34; xm = (x0 + x1) / 2
    for y, k in ((112, 0), (284, 1)):
        f.line(x0, y, x1, y, "slate", 1.4, "3 4"); f.beam_defl(B1, x0, x1, y, 34 if k else 0.6, "navy", 5, None); f.support("pin", x0, y + 3, s=0.75); f.support("roller", x1, y + 3, s=0.75); f.load(xm, y, 24)
        f.t(xm, y + (52 if k else 30), "δ ＝ 9.13 mm" if k else "δ ＝ 0.00913 mm", 17, "teald" if k else "red", True)
    f.t(p.cx, 186, "P ＝ 30（kN）のまま代入", 16, "slate"); f.t(p.cx, 212, "→ 1000分の1になる", 15.5, "slate"); f.t(p.cx, 378, "P ＝ 30000（N）で代入", 16.5, "teald", True); F.append(f)


def f15():
    f = Fig("moj15_mondai", 262); f.panels("練習問題：端のたわみ角 θ と、中央のたわみ δ を求めよう", ["o"], bottom=262); x0, x1 = 210, 730
    f.beam_load(B4, x0, x1, 144, w_h=32); ends(f, x0, x1, 144); f.dim(x0, x1, 222, "L", ext=208); f.t(x1 + 60, 128, "", 16) if 0 else None; f.t(x1 + 52, 118, "EI は一定", 16.5, "slate", a="l"); F.append(f)


def f16():
    f = Fig("moj16_kaitou", 474, "半分の面積 wL^3/24EI が θ、中央のモーメント 5wL^4/384EI が δ です。", "腕の長さの差は L/2 − 3L/16 ＝ 5L/16 です。")
    a, b = f.panels(["仮の梁の左半分", "切り口まわりのモーメント"], ["n", "t"], [1.05, 1])
    x0, x1, y = a.x0 + 84, a.x1 - 96, 206; X = eload(f, B4, x0, x1, y, 66, 0, 3, arrows=False); f.beam(x0, x1, y); f.line(x1 + 3, y - 84, x1 + 3, y + 26, "red", 2.4, "6 4"); f.t(x1 + 3, y - 98, "中央（切り口）", 16, "red", True); f.eq(x1 + 48, y - 56, "\\frac{wL^2}{8EI}", 20, "red")
    xg = X(3 - 3 * 6 / 16); f.arrow(xg, y - 98, xg, y - 6, "orange", 5, 14); f.eq(xg - 44, 118, "\\frac{wL^3}{24EI}", 20, "orange"); f.react(x0, y + 2, None, 40); f.eq(x0, 284, "\\frac{wL^3}{24EI}", 20, "teal"); f.t(x0 - 22, y, "A", 18, "navy", True)
    f.dim(xg, x1, 246, "3L/16", ext=218); f.dim(x0, x1, 336, "L/2", ext=320); f.moment(x1 + 44, y + 4, 22, False, c="red"); f.t(x1 + 82, y + 4, "δ", 20, "red", True)
    f.t(b.cx, 92, "反力 × 腕 − 弾性荷重 × 腕", 17, "slate"); f.eq(b.cx, 140, "δ = \\frac{wL^3}{24EI} \\times \\frac{L}{2} - \\frac{wL^3}{24EI} \\times \\frac{3L}{16}", 20); f.eq(b.cx, 212, "= \\frac{wL^3}{24EI} \\times \\frac{5L}{16}", 20); f.eq(b.cx, 284, "= \\frac{5wL^4}{384EI}", 23, "teal"); f.eq(b.cx, 350, "θ = \\frac{wL^3}{24EI}（反力）", 20, "teal"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13, f14, f15, f16): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
