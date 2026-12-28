# -*- coding: utf-8 -*-
"""構造力学とは — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from mech import Beam, Frame, val
S = [(0, "pin"), (6, "roller")]                       # 例題の梁はすべてスパン 6 m・10 kN/m
W10 = lambda s=None: Beam(6, S, [("w", 0, 6, 10, s) if s else ("w", 0, 6, 10)]).solve()
F = []


def portal():
    fr = Frame().node("A", 0, 0).node("C", 0, 3.4).node("D", 6, 3.4).node("B", 6, 0).member("AC", "A", "C").member("CD", "C", "D").member("DB", "D", "B").support("A", "fix").support("B", "fix").udl("CD", 10)
    return fr, fr.solve()


def rot(pts, cx, cy, deg, dx=0, dy=0):
    a = math.radians(deg); return [(cx + (x - cx) * math.cos(a) - (y - cy) * math.sin(a) + dx, cy + (x - cx) * math.sin(a) + (y - cy) * math.cos(a) + dy) for x, y in pts]


def guide(f, x, y, s=1.0):
    """柱の頭を横に動かさず、上下だけ動けるようにする支え（両側のローラー）"""
    for sg in (-1, 1):
        f.circle(x + sg * 13.5 * s, y, 4 * s, "white", "navy", 2); f.hatch(x + sg * 19 * s, y, 26 * s, side="l" if sg < 0 else "r", n=3)


def hpts(cx, cy, H, B, tw_, tf):
    x0, x1, y0, y1, a, b = cx - B / 2, cx + B / 2, cy - H / 2, cy + H / 2, cx - tw_ / 2, cx + tw_ / 2
    return [(x0, y0), (x1, y0), (x1, y0 + tf), (b, y0 + tf), (b, y1 - tf), (x1, y1 - tf), (x1, y1), (x0, y1), (x0, y1 - tf), (a, y1 - tf), (a, y0 + tf), (x0, y0 + tf)]


def f01():
    f = Fig("rkg01_toha", 402, "力の通り道・部材のがんばり・変形の3つを、計算で確かめる学問です。", "同じ建物に、同じ床の重さがかかったときの3つの見方です。")
    ps = f.panels(["力がどこを通るか", "部材がどれだけがんばるか", "どれだけ変形するか"]); fr, r = portal(); s, oy = 28, 256
    for i, p in enumerate(ps):
        v = f.frame(fr, p.cx - 3 * s, oy, s); (xa, ya), (xc, yc), (xd, yd) = v.pt("A"), v.pt("C"), v.pt("D")
        if i == 0:
            f.udl(xc, xd, yc - 4, 26, "床の重さ"); v.members()
            for x in (xa, xd): f.rect(x - 25, oy + 1, 50, 15, CONC, "slate", 2)
            f.hatch(p.cx, oy + 18, p.w - 24)
            for sg, x in ((-1, xc), (1, xd)):
                f.arrow(p.cx + sg * 8, yc + 18, x - sg * 18, yc + 18, "teal", 3.4, 11); f.arrow(x - sg * 18, yc + 32, x - sg * 18, oy - 6, "teal", 3.4, 11)
            f.t(p.cx, yc + 44, "梁", 17, "teald", True); f.t(xc + 44, (yc + oy) / 2 + 8, "柱", 17, "teald", True); f.t(p.cx, 302, "床 → 梁 → 柱 → 基礎 → 地盤", 16.5, "navy", True)
        elif i == 1:
            v.diag(r, "M", 0.92); v.members(5); v.supports(s=0.9); f.t(p.cx, 92, "赤い図が大きいほど", 16, "red"); f.t(p.cx, 116, "強く曲げられている", 16, "red"); f.t(p.cx, 302, "部材の中の力を求める", 16.5, "navy", True)
        else:
            v.members(5, "#b7c3cf"); v.supports(s=0.9); m = max(abs(q) for q in r.info["CD"]["v"]); v.defl(r, 34 / m); f.t(p.cx, 134, "点線が変形した形", 16, "orange"); f.t(p.cx, 302, "たわみや傾きを求める", 16.5, "navy", True)
    F.append(f)


def f02():
    f = Fig("rkg02_kankei", 408, "力学で値を計算し、材料の強さと比べて、設計で寸法を決めます。", "構造力学は、設計の判断を支える「計算のことば」です。")
    ps = f.panels(["構造力学", "材料", "構造設計"], ["n", "n", "t"], gap=44, divider=False)
    p = ps[0]; b = W10(); X0, X1 = p.x0 + 36, p.x1 - 36; f.beam_load(b, X0, X1, 128, w_h=26, sup_s=0.85); f.beam_diag(b, X0, X1, 188, 40, "M", labels=None, name=False)
    p = ps[1]; y = 236
    f.hsec(p.x0 + 52, y - 56, 112, 62, 7, 10); x = p.cx - 36; f.rect(x, y - 112, 72, 112, CONC, "slate", 2.2)
    for dx, dy, rr in ((16, 18, 6), (46, 26, 8), (26, 48, 7), (56, 62, 6), (18, 78, 8), (46, 92, 7), (60, 104, 4)): f.circle(x + dx, y - 112 + dy, rr, CONC2, "slate", 1.2)
    x = p.x1 - 86; f.rect(x, y - 112, 66, 112, WOOD, "#8a6a3a", 2.2)
    for rr in (14, 26, 40, 56): f.path(f"M {x + 1} {y - rr * 1.6:.1f} Q {x + 34} {y - rr * 1.6 - 18:.1f} {x + 65} {y - rr * 1.6:.1f}", "#b08a52", 1.6)
    p = ps[2]; base = y; f.line(p.x0 + 24, base, p.x1 - 24, base, "slate", 2); h = 78; f.rect(p.cx - 78, base - h, 56, h, F_M, "red", 2.2); f.rect(p.cx + 18, base - 112, 56, 112, F_T, "teal", 2.2)
    f.line(p.cx - 90, base - 112, p.cx + 18, base - 112, "teal", 1.8, "6 5"); f.arrow(p.cx - 50, base - h - 3, p.cx - 50, base - 110, "teal", 2.2, 9, both=True); f.t(p.cx - 38, base - 95, "余裕", 15.5, "teald", True, "l"); f.t(p.cx - 50, base + 16, "生じる値", 15.5, "red", True); f.t(p.cx + 46, base + 16, "耐える値", 15.5, "teald", True)
    f.t(ps[1].x0 + 52, y + 16, "鉄骨", 15.5, "slate"); f.t(ps[1].cx, y + 16, "コンクリート", 15.5, "slate"); f.t(ps[1].x1 - 53, y + 16, "木材", 15.5, "slate")
    for p, s in zip(ps, ("どれだけの力が生じるか", "どこまで耐えられるか", "比べて、断面を決める")): f.t(p.cx, 294, s, 17.5, "navy", True)
    f.t((ps[0].x1 + ps[1].x0) / 2, 170, "＋", 28, "navy", True); f.arrow(ps[1].x1 + 6, 170, ps[2].x0 - 2, 170, "navy", 4, 13); F.append(f)


def f03():
    f = Fig("rkg03_itsutsu", 372, "構造力学で学ぶことは、この5つの問いにまとめられます。", "①と②の答えが、③から⑤を解くための材料になります。")
    ps = f.panels(["① 反力", "② 応力", "③ 応力度", "④ たわみ", "⑤ 壊れ方"], ["n", "n", "n", "n", "r"], gap=16, size=19); b = W10()
    for i, p in enumerate(ps):
        X0, X1, y = p.x0 + 22, p.x1 - 22, 134
        if i in (0, 1, 3): f.beam_load(b, X0, X1, y, w_h=20, w=5, sup_s=0.72)
        if i == 0: f.react(X0, y + 28, None, 32); f.react(X1, y + 33, None, 32)
        if i == 1: f.beam_diag(b, X0, X1, 182, 34, "M", labels=None, name=False)
        if i == 2:
            cx, y0, y1 = p.cx + 26, 96, 214; ym = (y0 + y1) / 2; f.hsec(p.x0 + 40, ym, y1 - y0, 56, 6, 9); f.poly([(cx, y0), (cx - 34, y0), (cx, ym)], "#e6def2", "purple", 2); f.poly([(cx, y1), (cx + 34, y1), (cx, ym)], F_T, "teal", 2); f.line(cx, y0, cx, y1, "navy", 2.4)
        if i == 3: f.beam_defl(b, X0, X1, y + 3, 56)
        if i == 4:
            yt, yb = 118, 196; f.load(p.cx, yt - 3, 24); f.line(p.cx, yt, p.cx, yb, "slate", 1.6, "6 5"); f.curve([(p.cx + 18 * math.sin(math.pi * k / 40), yt + (yb - yt) * k / 40) for k in range(41)], "navy", 6); f.support("pin", p.cx, yb + 1, s=0.72)
            guide(f, p.cx, yt, 0.85); f.circle(p.cx, yt, 4, "navy", None)
        f.t(p.cx, 246, ["支点はどれだけ", "部材の中に", "断面はどれだけ", "どれだけ", "いつ、どう"][i], 16, "navy", True, maxw=p.w); f.t(p.cx, 270, ["支えるか", "どんな力が出るか", "きついか", "変形するか", "壊れるか"][i], 16, "navy", True, maxw=p.w)
    F.append(f)


def f04():
    f = Fig("rkg04_reidai", 404, "この1本の鉄骨梁を使って、5つの問いを順番に解きます。", "断面の値（Z・I）は、断面性能表から読み取ります。")
    a, b = f.panels(["梁と荷重", "断面　H-300×150×6.5×9"], ["n", "n"], [1.15, 1])
    f.beam_load(W10("w = 10 kN/m"), a.x0 + 64, a.x1 - 64, 158, w_h=34); f.dim(a.x0 + 64, a.x1 - 64, 246, "スパン L = 6 m", ext=226); f.t(a.x0 + 38, 158, "A", 19, "navy", True); f.t(a.x1 - 36, 158, "B", 19, "navy", True); f.t(a.cx, 288, "床の重さを受ける小梁を想定", 16, "slate")
    s = 0.56; H, B, tw_, tf = 300 * s, 150 * s, 6.5 * s, 9 * s; cx, cy = b.x0 + 116, 182; f.hsec(cx, cy, H, B, tw_, tf); f.vdim(cx - B / 2 - 18, cy - H / 2, cy + H / 2, "300", side="l"); f.dim(cx - B / 2, cx + B / 2, cy + H / 2 + 17, "150")
    f.leader(cx + 60, cy - H / 2 + 3, cx + 36, cy - H / 2 + 3); f.t(cx + 66, cy - H / 2 + 3, "フランジ厚 9", 15, "slate", a="l"); f.leader(cx + 60, cy - 46, cx + 1, cy - 46); f.t(cx + 66, cy - 46, "ウェブ厚 6.5", 15, "slate", a="l")
    x = cx + 66; f.t(x, 190, "断面係数（曲げの強さ）", 15.5, "navy", a="l"); f.t(x, 214, "Z = 481 cm^3", 18, "red", True, "l"); f.t(x, 248, "断面二次モーメント", 15.5, "navy", a="l"); f.t(x, 272, "I = 7210 cm^4", 18, "orange", True, "l"); f.t(x, 302, "寸法の単位は mm", 14.5, "slate", a="l"); F.append(f)


def f05():
    f = Fig("rkg05_kiru", 452, "梁の真ん中で切って片側だけを見ると、中央の曲げモーメントが出ます。", "左右対称なので、中央の切り口ではせん断力 Q は 0 です。")
    a, b = f.panels(["問い①　支点はどれだけ支えるか", "問い②　切り口にどんな力が出るか"], ["n", "t"]); y = 170
    X0, X1 = a.x0 + 66, a.x1 - 66; f.beam_load(W10(), X0, X1, y, w_h=30, react="num"); f.load(a.cx, y - 38, 26, "合計 10 × 6 = 60 kN", w=5.4)
    f.t(a.cx, 302, "左右対称だから、半分ずつ支える", 16.5, "slate"); f.eq(a.cx, 338, "R_A = R_B = 60 \\div 2 = 30\\,kN", 20, "teal")
    X0 = b.x0 + 62; X1 = X0 + 252; f.udl(X0, X1, y - 3, 30, w=2.6); f.beam(X0, X1, y); f.react(X0, y + 2, "30 kN", 36, lside="l"); xm = (X0 + X1) / 2; f.load(xm, y - 38, 26, "合計 10 × 3 = 30 kN", w=5.4)
    f.line(X1 + 3, y - 52, X1 + 3, y + 38, "red", 2.4, "6 4"); f.t(X1 + 26, y - 66, "中央で切る", 16.5, "red", True); f.moment(X1 + 42, y, 24, cw=False, c="red"); f.t(X1 + 82, y, "M", 20, "red", True)
    f.dim(xm, X1, 236, "1.5 m", ext=180); f.dim(X0, X1, 268, "3 m", ext=222); f.eq(b.cx, 326, "M = 30 \\times 3 - 30 \\times 1.5 = 45\\,kN・m", 20, "red"); F.append(f)


def f06():
    f = Fig("rkg06_qm", 522, "せん断力は両端で最大、曲げモーメントは中央で最大です。", "切る位置を左から右へ動かし、そのときの値を並べた図が Q図と M図です。")
    b = W10("10 kN/m"); X0, X1 = 200, 740; r = f.beam_load(b, X0, X1, 80, react="num", react_L=28); X = r["X"]; f.line(X(3), 90, X(3), 340, "slate", 1.3, "5 5")
    f.beam_diag(b, X0, X1, 252, 42, "Q", labels=[(0, "30 kN", 34, -16), (6, "−30 kN", -34, 16)]); f.beam_diag(b, X0, X1, 340, 60, "M")
    f.t(X1 + 34, 240, "せん断力", 16, "blue", True, "l"); f.t(X1 + 34, 264, "切り口をずらす力", 15.5, "slate", a="l"); f.t(X1 + 34, 344, "曲げモーメント", 16, "red", True, "l"); f.t(X1 + 34, 368, "切り口を曲げる力", 15.5, "slate", a="l"); F.append(f)


def f07():
    f = Fig("rkg07_ouryokudo", 420, "いちばんきついのは断面の上端と下端で、約93.6 N/mm^2 です。", "この断面は上下対称なので、中央の高さ（中立軸）で曲げ応力度が 0 になります。")
    a, b, c = f.panels(["曲げられた梁", "断面の応力度 σ", "式にすると"], ["n", "n", "t"])
    # 円弧に曲げた梁（下が伸び、上が縮む）
    R, th, h = 330, 0.36, 62; cx, cyc = a.cx, 150 - R + h / 2 + 34; P = lambda t, rr: (cx + rr * math.sin(t), cyc + rr * math.cos(t)); ts = [-th + 2 * th * k / 30 for k in range(31)]
    top, bot = [P(t, R - h) for t in ts], [P(t, R) for t in ts]; f.poly(top + bot[::-1], STEEL, "navy", 2.4); f.curve([P(t, R - h / 2) for t in ts], "red", 1.8, "8 5")
    for t in [-th + 2 * th * k / 6 for k in range(1, 6)]: f.line(*P(t, R - h), *P(t, R), "slate", 1.3)
    f.t(cx, 100, "上側は縮む（圧縮）", 17, "purple", True); f.t(cx, 252, "下側は伸びる（引張）", 17, "teald", True); f.t(cx, 284, "赤の破線：中立軸", 15.5, "red")
    y0, y1, ym, x = 100, 270, 185, b.cx + 30; k = 72 / 93.6; q = 93.555 * k; f.hsec(b.x0 + 38, ym, y1 - y0, 60, 5, 7); f.line(b.x0 + 4, ym, x + 90, ym, "red", 1.5, "8 5"); f.poly([(x, y0), (x - q, y0), (x, ym)], "#e6def2", "purple", 2.2); f.poly([(x, y1), (x + q, y1), (x, ym)], F_T, "teal", 2.2); f.line(x, y0, x, y1, "navy", 2.6)
    f.t(x + 10, y0 + 6, "圧縮 93.6", 16, "purple", True, "l"); f.t(x - 10, y1 - 6, "引張 93.6", 16, "teald", True, "r"); f.t(b.cx + 20, 298, "単位は N/mm^2", 14.5, "slate")
    f.eq(c.cx, 116, "\\sigma = \\frac{M}{Z}", 24, "teal"); f.eq(c.cx, 186, "= \\frac{45 \\times 10^6}{481 \\times 10^3}", 22); f.eq(c.cx, 242, "\\approx 93.6\\,N/mm^2", 21, "red"); f.t(c.cx, 280, "Z は曲げに対する断面の強さ", 15.5, "slate"); F.append(f)


def f08():
    f = Fig("rkg08_tawami", 436, "中央のたわみは約11.4 mm で、スパンの約 1/525 です。", "たわみはスパンに比べてごく小さいので、図では拡大して描きます。")
    a, b = f.panels(["たわみを図にすると", "式にすると"], ["n", "t"], [1.25, 1]); bm = W10(); X0, X1 = a.x0 + 58, a.x1 - 58; s = (X1 - X0) / 6; dl = 11.417e-3
    f.t(a.cx, 86, "実際と同じ縮尺", 16, "slate", True); f.line(X0, 116, X1, 116, "slate", 1.2, "5 5"); K = lambda b_, y, h: [(X0 + (X1 - X0) * u / 6, y - v / max(abs(q) for q in b_.v) * h) for u, v in zip(b_.x, b_.v)]
    f.curve(K(bm, 116, dl * s), "orange", 5); f.support("pin", X0, 119, s=0.8); f.support("roller", X1, 119, s=0.8)
    h = 60 * dl * s; f.line(a.x0 + 10, 164, a.x1 - 10, 164, "line", 1.3); f.t(a.cx, 184, "たわみだけを60倍に拡大", 16, "slate", True); y = 222; f.beam(X0, X1, y, 5, "#b7c3cf"); f.support("pin", X0, y + 3, s=0.8); f.support("roller", X1, y + 3, s=0.8); f.beam_defl(bm, X0, X1, y + 3, h); f.vdim(a.cx, y + 4, y + 3 + h, "δ", "orange", 20); f.t(a.cx, y + h + 20, "約11.4 mm", 17, "orange", True); f.dim(X0, X1, 328, "6000 mm")
    f.eq(b.cx, 118, "\\delta = \\frac{5wL^4}{384EI}", 24, "teal"); f.eq(b.cx, 194, "= \\frac{5 \\times 10 \\times 6000^4}{384 \\times 205000 \\times 7210 \\times 10^4}", 20); f.eq(b.cx, 256, "\\approx 11.4\\,mm", 22, "orange"); f.t(b.cx, 296, "E：ヤング係数（材料のかたさ）", 15, "slate"); f.t(b.cx, 320, "I：断面二次モーメント（断面のかたさ）", 15, "slate"); F.append(f)


def f09():
    f = Fig("rkg09_kowareru", 418, "部材の限界は、横に曲がる・ねじれる・折れ曲がるなど、いくつもあります。", "例題の梁では、まんなかの「横座屈」を別に確かめます。")
    ps = f.panels(["座屈", "横座屈", "塑性ヒンジ"], ["r", "r", "r"])
    p = ps[0]; yt, yb = 128, 240; f.load(p.cx, yt - 5, 32, "圧縮力"); f.line(p.cx, yt, p.cx, yb, "slate", 1.8, "6 5"); f.curve([(p.cx + 23 * math.sin(math.pi * k / 40), yt + (yb - yt) * k / 40) for k in range(41)], "navy", 7); f.support("pin", p.cx, yb + 2, s=0.85); guide(f, p.cx, yt); f.circle(p.cx, yt, 4.5, "navy", None); f.arrow(p.cx + 34, 184, p.cx + 74, 184, "red", 3.6, 12)
    p = ps[1]; cx, cy = p.cx - 24, 190; g = hpts(cx, cy, 128, 64, 6, 9); f.poly(g, "none", "slate", 1.6, dash="6 5"); f.poly(rot(g, cx, cy, 13, 30, 4), STEEL, "navy", 2.4, join="miter"); f.arrow(cx + 88, 138, cx + 126, 138, "red", 3.6, 12); f.t(cx + 60, 100, "圧縮側が横へ逃げる", 16, "red", True); f.t(cx - 42, 190, "元の位置", 15, "slate", a="r")
    p = ps[2]; X0, X1, y = p.x0 + 34, p.x1 - 34, 172; f.line(X0, y, X1, y, "slate", 1.5, "6 5"); f.mem((X0, y), (p.cx, y + 46)); f.mem((p.cx, y + 46), (X1, y)); f.support("pin", X0, y + 3, s=0.85); f.support("roller", X1, y + 3, s=0.85); f.phinge(p.cx, y + 46); f.load(p.cx, y + 36, 58, "荷重"); f.t(p.cx, y + 74, "ここで折れ曲がり続ける", 16, "red", True)
    for p, s, u in zip(ps, ("押された柱が横に曲がる", "曲げた梁が横へねじれる", "断面全体が降伏する"), ("柱・筋かいで確かめる", "鉄骨の梁で確かめる", "大地震時の検討で使う")): f.t(p.cx, 294, s, 17, "navy", True); f.t(p.cx, 318, u, 15.5, "slate")
    F.append(f)


def icon(f, i, cx, cy):
    """学ぶ順番の地図に使う小さな図。(cx,cy)=中心、およそ 120×56 px"""
    T = cy
    if i == 0: f.arrow(cx - 34, T + 20, cx + 36, T - 18, "orange", 5, 14); f.circle(cx - 34, T + 20, 4.5, "navy", None)
    elif i == 1: f.line(cx - 34, T + 12, cx + 40, T + 12, "navy", 6); f.arrow(cx + 38, T - 28, cx + 38, T + 6, "orange", 4, 11); f.moment(cx - 34, T + 12, 26, True, w=3.2, start=-150, span=125); f.circle(cx - 34, T + 12, 4, "navy", None)
    elif i == 2: f.line(cx - 48, T + 2, cx + 48, T + 2, "navy", 5); f.poly([(cx, T + 5), (cx - 11, T + 25), (cx + 11, T + 25)], "white", "navy", 2.2); f.arrow(cx - 42, T - 26, cx - 42, T - 3, "orange", 3.6, 10); f.arrow(cx + 42, T - 26, cx + 42, T - 3, "orange", 3.6, 10)
    elif i == 3: f.support("pin", cx - 46, T - 14, s=0.85); f.support("roller", cx, T - 14, s=0.85); f.support("fix", cx + 34, T - 2, "l", 0.8); f.line(cx + 34, T - 2, cx + 62, T - 2, "navy", 5)
    elif i == 4: f.rect(cx - 60, T - 20, 44, 44, CONC, "slate", 2); f.rect(cx - 50, T - 10, 24, 34, "white", "slate", 1.6); f.arrow(cx - 10, T + 2, cx + 12, T + 2, "teal", 3, 9); f.poly([(cx + 20, T + 24), (cx + 20, T - 18), (cx + 60, T - 18), (cx + 60, T + 24)], "none", "navy", 4, closed=False)
    elif i == 5: f.udl(cx - 50, cx + 50, T + 14, 26); f.beam(cx - 50, cx + 50, T + 16, 5)
    elif i == 6: f.beam(cx - 44, cx + 44, T - 12, 5); a = f.support("pin", cx - 44, T - 10, s=0.6); a = f.support("roller", cx + 44, T - 10, s=0.6); f.arrow(cx - 44, T + 32, cx - 44, T + 13, "teal", 3.4, 9); f.arrow(cx + 44, T + 34, cx + 44, T + 16, "teal", 3.4, 9)
    elif i == 7: b = W10(); f.beam_diag(b, cx - 50, cx + 50, T - 14, 15, "Q", labels=None, name=False, signs=False); f.beam_diag(b, cx - 50, cx + 50, T + 8, 20, "M", labels=None, name=False)
    elif i == 8: b = Beam(8, [(0, "pin"), (6, "roller")], [("w", 0, 8, 10)]).solve(); f.beam_load(b, cx - 52, cx + 52, T + 2, w_h=16, w=5, sup_s=0.62)
    elif i == 9:
        x0, h, a = cx - 60, 36, 18; y0 = T + 20; t = [(x0, y0), (x0 + 2 * a, y0), (x0 + 4 * a, y0)]; u = [(x0 + a, y0 - h), (x0 + 3 * a, y0 - h)]
        for p, q in ((t[0], t[2]), (u[0], u[1]), (t[0], u[0]), (u[0], t[1]), (t[1], u[1]), (u[1], t[2])): f.mem(p, q, 3)
        for p in t + u: f.node(*p, 3.6)
        f.poly([(cx + 24, y0), (cx + 24, y0 - h), (cx + 62, y0 - h), (cx + 62, y0)], "none", "navy", 5, closed=False)
    elif i == 10: f.hsec(cx, T, 56, 40, 5, 7); f.line(cx - 44, T, cx + 44, T, "red", 1.6, "7 4")
    elif i == 11: f.line(cx, T - 28, cx, T + 28, "navy", 2.4); f.poly([(cx, T - 28), (cx - 34, T - 28), (cx, T)], "#e6def2", "purple", 2); f.poly([(cx, T + 28), (cx + 34, T + 28), (cx, T)], F_T, "teal", 2)
    elif i == 12: b = W10(); f.beam(cx - 50, cx + 50, T - 14, 5, "#b7c3cf"); f.support("pin", cx - 50, T - 12, s=0.55); f.support("roller", cx + 50, T - 12, s=0.55); f.beam_defl(b, cx - 50, cx + 50, T - 12, 32)
    elif i == 13: f.arrow(cx, T - 36, cx, T - 20, "orange", 3.6, 9); f.line(cx, T - 16, cx, T + 30, "slate", 1.5, "5 4"); guide(f, cx, T - 14, 0.6); f.curve([(cx + 13 * math.sin(math.pi * k / 30), T - 16 + 46 * k / 30) for k in range(31)], "navy", 5)
    elif i == 14: b = Beam(12, [(0, "pin"), (6, "roller"), (12, "roller")], [("w", 0, 12, 10)]).solve(); f.beam_diag(b, cx - 54, cx + 54, T - 2, 22, "M", labels=None, name=False); [f.support("pin" if k == 0 else "roller", cx - 54 + 54 * k, T + 1, s=0.5) for k in range(3)]
    elif i == 15: f.line(cx - 46, T - 8, cx + 46, T - 8, "slate", 1.4, "5 4"); f.mem((cx - 46, T - 8), (cx, T + 20), 5); f.mem((cx, T + 20), (cx + 46, T - 8), 5); f.phinge(cx, T + 20, 6.5); f.arrow(cx, T - 30, cx, T + 10, "orange", 3.6, 10)


STEPS = ["力", "モーメント", "つり合い", "支点と節点", "モデル化", "荷重", "反力", "応力図", "梁の種類", "トラス・ラーメン", "断面の性質", "応力度", "たわみ", "座屈", "不静定", "塑性"]


def f10():
    f = Fig("rkg10_chizu", 672, "上の段から順に進むと、前に学んだことがそのまま次に使えます。", "迷ったら、まず⑦反力と⑧応力図までを目標にします。")
    cols = [("力の基本", "navy", HEAD_N), ("梁を解く準備", "teal", HEAD_T), ("骨組と断面", "blue", "#e6f0f8"), ("変形と限界", "red", HEAD_R)]; rh, x0, cw = 144, 124, 204
    for r, (nm, c, fl) in enumerate(cols):
        y = 8 + r * rh; f.rect(0, y, W, rh - 10, fl); f.t(58, y + (rh - 10) / 2, nm, 17, c if c != "teal" else "teald", True, maxw=106)
        for k in range(4):
            i = r * 4 + k; x = x0 + k * cw; f.rect(x, y + 10, cw - 34, rh - 30, "white", "line", 1.6, rx=6); icon(f, i, x + (cw - 34) / 2, y + 86); f.t(x + (cw - 34) / 2, y + 28, "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯"[i] + " " + STEPS[i], 16.5, "navy", True, maxw=cw - 42)
            if k < 3: f.arrow(x + cw - 31, y + 67, x + cw - 4, y + 67, "slate", 3, 10)
    F.append(f)


def f11():
    f = Fig("rkg11_bibun", 452, "微分は「傾き」、積分は「面積」と読みかえれば進めます。", "例題の梁では、Q図の左半分の面積 45 が、中央の曲げモーメント 45 kN・m と同じです。")
    a, b = f.panels(["積分 ＝ Q図の面積", "微分 ＝ M図の傾き"], ["n", "n"]); bm = W10()
    X0, X1, y = a.x0 + 74, a.x1 - 40, 190; X = lambda v: X0 + (X1 - X0) * v / 6; f.beam_diag(bm, X0, X1, y, 76, "Q", labels=None, signs=False, name=False); f.poly([(X0, y), (X0, y - 76), (X(3), y)], "#a3c9e8", "blue", 2.6); f.line(X0, y, X1, y, "navy", 2.6); f.t(X0 - 12, y + 24, "Q図", 18, "blue", True, "r"); f.vdim(X0 - 12, y - 76, y, "30", "blue", side="l"); f.dim(X0, X(3), y + 22, "3 m"); f.t(X(0.95), y - 20, "面積", 17, "blue", True)
    f.t(a.cx, 300, "左半分の三角形の面積", 16, "slate"); f.eq(a.cx, 338, "3 \\times 30 \\div 2 = 45", 21, "blue")
    X0, X1, y = b.x0 + 74, b.x1 - 40, 124; X = lambda v: X0 + (X1 - X0) * v / 6; h = 104; f.beam_diag(bm, X0, X1, y, h, "M", labels=None); s = h / 45; f.line(X0, y, X(1.9), y + 30 * 1.9 * s, "navy", 2.2, "7 5"); f.line(X(1.7), y + h, X(4.3), y + h, "navy", 2.2, "7 5"); f.circle(X(3), y + h, 5, "red", None)
    f.t(X(0.86), y + 86, "左端の傾き 30", 16, "navy", True, "r"); f.t(X(3), y + h + 20, "中央の傾き 0", 16, "navy", True); f.t(b.cx, 276, "下向きがプラスなので、右下がりがプラスの傾き", 15.5, "slate"); f.t(b.cx, 303, "傾きは、その位置の Q の値と同じ", 16, "slate"); f.eq(b.cx, 338, "Q = 30\\,(左端)\\quad Q = 0\\,(中央)", 19, "blue"); F.append(f)


def f12():
    f = Fig("rkg12_ude", 440, "腕の長さは、力の矢印の延長線までの最短距離です。", "部材に沿った長さ 5 m ではなく、力の線に直角に測った 4 m を使います。")
    a, b = f.panels(["部材の長さで測ってしまう", "力の線に直角に測る"], ["r", "t"]); s = 44
    for p, good in ((a, 0), (b, 1)):
        ox, oy = p.x0 + 116, 266; tx, ty = ox + 4 * s, oy - 3 * s; f.line(tx, ty + 6, tx, oy + 22, "orange", 1.8, "7 5"); f.mem((ox, oy), (tx, ty)); f.support("fix", ox, oy + 4); f.load(tx, ty - 3, 40, "10 kN"); f.circle(ox, oy, 6, "navy", None); f.t(ox - 40, oy - 14, "支点", 16, "navy", True)
        if good:
            f.arrow(ox + 8, oy, tx - 1, oy, "teal", 2.4, 9, both=True); f.t((ox + tx) / 2 + 20, oy + 20, "4 m", 18, "teald", True); f.poly([(tx - 13, oy), (tx - 13, oy - 13), (tx, oy - 13)], "none", "teal", 2, closed=False); f.t(tx + 12, oy - 66, "力の線", 16, "orange", a="l"); f.check(p.x0 + 24, 90)
        else:
            nx, ny = -3 / 5 * 20, -4 / 5 * 20; f.arrow(ox + nx, oy + ny, tx + nx, ty + ny, "red", 2.4, 9, both=True); f.t((ox + tx) / 2 - 38, (oy + ty) / 2 - 30, "5 m", 18, "red", True); f.t(tx + 12, oy - 66, "力の線", 16, "orange", a="l"); f.cross(p.x0 + 24, 90)
        f.t(p.cx, 328, "10 × 4 ＝ 40 kN・m" if good else "10 × 5 ＝ 50 kN・m", 19, "teald" if good else "red", True)
    F.append(f)


def f13():
    f = Fig("rkg13_muki", 496, "M図は、曲げられて伸びる側（引張側）に描きます。", "公式を覚えるより、たわんだ形を先に思い浮かべると間違えにくくなります。")
    ps = f.panels(["両端で支えた梁", "片方だけ固定した梁（片持ち梁）"])
    for p, bm, up in zip(ps, (W10(), Beam(6, [(0, "fix")], [("P", 6, 10)]).solve()), (0, 1)):
        X0, X1, y = p.x0 + 84, p.x1 - 84, 134; f.beam_load(bm, X0, X1, y, w_h=24, P_len=30, w=5, sup_s=0.8); f.beam_defl(bm, X0, X1, y + 4, 40); f.t(p.cx + (0 if not up else -46), 210 if not up else 104, "下側が伸びる" if not up else "上側が伸びる", 16.5, "teald", True)
        f.line(p.x0 + 6, 236, p.x1 - 6, 236, "line", 1.3); q = p.w / 4
        for good, cx in ((0, p.x0 + q), (1, p.x1 - q)):
            xa, xb = cx - 76, cx + 76; yy = 316; M = max(abs(v) for v in bm.M); f.beam_diag(bm, xa, xb, yy, 1, "M", labels=None, name=False, scale=(44 if good else -44) / M); (f.check(cx - 94, 260) if good else f.cross(cx - 94, 260, 8)); f.t(cx, 380, ("下側に描く" if not up else "上側に描く") if good else ("上側に描く" if not up else "下側に描く"), 17, "teald" if good else "red", bool(good))
    F.append(f)


def f14():
    f = Fig("rkg14_tani", 424, "計算の前に、力は N、長さは mm にそろえます。", "10^3 は1000、10^6 は100万のことです。")
    a, b, c = f.panels(["断面係数（cm^3 → mm^3）", "曲げ（kN・m → N・mm）", "そろえないと…"], ["n", "n", "r"], [1, 1, 1])
    s, x, y, d = 11, a.cx - 74, 128, 34; n = 10; f.rect(x, y, s * n, s * n, "#f3f7fa", "navy", 2); f.poly([(x, y), (x + d, y - d), (x + d + s * n, y - d), (x + s * n, y)], "#e3ebf2", "navy", 2); f.poly([(x + s * n, y), (x + s * n + d, y - d), (x + s * n + d, y - d + s * n), (x + s * n, y + s * n)], "#d3dce6", "navy", 2)
    for k in range(1, n): f.line(x + k * s, y, x + k * s, y + s * n, "line", 1.1); f.line(x, y + k * s, x + s * n, y + k * s, "line", 1.1)
    f.t(x + s * n / 2, y + s * n + 16, "1 cm ＝ 10 mm", 16, "slate"); f.t(a.cx, 286, "10 × 10 × 10 ＝ 1000 倍", 16.5, "navy", True); f.t(a.cx, 318, "481 cm^3 ＝ 481×10^3 mm^3", 17, "teald", True)
    for k, (t1, t2) in enumerate((("45 kN・m", None), ("45×10^3 N・m", "kN → N で 1000倍"), ("45×10^6 N・mm", "m → mm で 1000倍"))):
        yy = 104 + k * 92; f.rect(b.cx - 90, yy - 20, 180, 40, HEAD_N if k < 2 else HEAD_T, "slate" if k < 2 else "teal", 1.8, rx=6); f.t(b.cx, yy, t1, 18, "navy" if k < 2 else "teald", True)
        if t2: f.arrow(b.cx - 72, yy - 68, b.cx - 72, yy - 24, "orange", 3.4, 11); f.t(b.cx - 58, yy - 46, t2, 15, "orange", True, "l")
    f.cross(c.x0 + 22, 92, 8); f.t(c.cx, 92, "そのまま割る", 16.5, "slate"); f.eq(c.cx, 146, "\\frac{45}{481} \\approx 0.094", 21, "red"); f.line(c.x0 + 14, 196, c.x1 - 14, 196, "line", 1.4)
    f.check(c.x0 + 22, 222, 10); f.t(c.cx, 222, "そろえて割る", 16.5, "slate"); f.eq(c.cx, 276, "\\frac{45 \\times 10^6}{481 \\times 10^3} \\approx 93.6", 20, "teal"); f.t(c.cx, 322, "答えが1000倍ちがう", 16.5, "navy", True); F.append(f)


CASES = (("もとの梁", 6, 10, "45 kN・m", 1), ("荷重が2倍", 6, 20, "90 kN・m", 2), ("スパンが2倍", 12, 10, "180 kN・m", 4)); PX = 27


def f15():
    f = Fig("rkg15_mondai", 262); ps = f.panels(["もとの梁", "（1）荷重が2倍", "（2）スパンが2倍"], ["n", "o", "o"], [1, 1, 1.72], bottom=262)
    for p, (nm, L, w, ans, k) in zip(ps, CASES):
        b = Beam(L, [(0, "pin"), (L, "roller")], [("w", 0, L, w, f"{w} kN/m")]).solve(); X0, X1 = p.cx - L * PX / 2, p.cx + L * PX / 2; f.beam_load(b, X0, X1, 156, w_h=22 * w / 10, sup_s=0.85); f.dim(X0, X1, 208, f"{L} m"); f.t(p.cx, 238, "中央の M ＝ 45 kN・m" if k == 1 else "中央の M ＝ ？", 17, "navy" if k == 1 else "red", True, maxw=p.w - 4)
    F.append(f)


def f16():
    f = Fig("rkg16_kaitou", 440, "荷重が2倍なら M は2倍、スパンが2倍なら M は4倍になります。", "スパンは「荷重の合計」と「腕の長さ」の両方に効くので、2倍の2倍で4倍です。")
    ps = f.panels(["もとの梁", "（1）荷重が2倍", "（2）スパンが2倍"], ["n", "t", "t"], [1, 1, 1.72])
    for p, (nm, L, w, ans, k) in zip(ps, CASES):
        b = Beam(L, [(0, "pin"), (L, "roller")], [("w", 0, L, w)]).solve(); X0, X1 = p.cx - L * PX / 2, p.cx + L * PX / 2; f.beam_load(b, X0, X1, 122, w_h=19 * w / 10, sup_s=0.8); sc = 0.56; f.beam_diag(b, X0, X1, 174, 1, "M", labels=None, name=False, scale=sc)
        f.t(p.cx, 174 + 45 * k * sc + 18, ans, 18, "red", True); f.t(p.cx, 322, f"{w} × {L}^2 ÷ 8" + ("" if k == 1 else f"（{k}倍）"), 17, "navy", True)
    F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13, f14, f15, f16): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
