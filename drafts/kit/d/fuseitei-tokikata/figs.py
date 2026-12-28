# -*- coding: utf-8 -*-
"""不静定構造の解き方 — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from mech import Beam, Frame, val
F = []
S2 = [(0, "pin"), (6, "roller"), (12, "roller")]; SS = [(0, "pin"), (12, "roller")]; A3 = [(0, "fix"), (6, "roller"), (12, "fix")]
REN = Beam(12, S2, [("w", 0, 12, 20, "20 kN/m")]).solve()            # 例題1
D1 = Beam(12, SS, [("w", 0, 12, 20, "w")]).solve(); D2 = Beam(12, SS, [("P", 6, -150)]).solve()


def defl(f, b, x0, x1, y, sc, c="orange", w=3, dash="8 6", a=0, e=None):
    """たわみ曲線を共通の縮尺 sc(px/値) で描く"""
    e = b.L if e is None else e; X = lambda v: x0 + (x1 - x0) * (v - a) / (e - a)
    f.curve([(X(p), y - v * sc) for p, v in zip(b.x, b.v) if a - 1e-9 <= p <= e + 1e-9], c, w, dash)


def mpart(f, b, x0, x1, y, sc, a, e, sg=1):
    """M図の a〜e m の部分だけを描く"""
    X = lambda v: x0 + (x1 - x0) * (v - a) / (e - a); pts = [(X(p), y + sg * v * sc) for p, v in zip(b.x, b.M) if a - 1e-9 <= p <= e + 1e-9]
    f.poly([(x0, y)] + pts + [(x1, y)], F_M, None); f.poly([(x0, y)] + pts + [(x1, y)], "none", "red", 2.6, closed=False); f.line(x0, y, x1, y, "navy", 4); return X


def bload(f, b, x0, x1, y, **k):
    """beam_load と同じ。固定端の壁と荷重の矢印が重ならないように、荷重の端だけ少し内側へ寄せる"""
    fx = [x for x, q in b.supports if q == "fix"]; X = lambda v: x0 + (x1 - x0) * v / b.L; P = [X(v) for v in fx]; org = f.udl
    def u(a, c, *r, **q): org(a + (10 if any(abs(a - v) < 1 for v in P if v < (x0 + x1) / 2) else 0), c - (10 if any(abs(c - v) < 1 for v in P if v > (x0 + x1) / 2) else 0), *r, **q)
    f.udl = u; out = f.beam_load(b, x0, x1, y, **k); del f.udl; return out


def f01():
    f = Fig("fst01_isu", 420, "支えが1つ多いと、どこがどれだけ支えるかは、すぐには決まりません。", "4本脚の分担は、脚の長さのわずかなちがいや、脚と床のかたさで変わります。")
    a, b = f.panels(["3本脚のいす ＝ 静定", "4本脚のいす ＝ 不静定"], ["t", "o"])
    for p, four in ((a, 0), (b, 1)):
        cx, ys, yf = p.cx, 152, 246
        legs = [(-58, 0), (0, 16), (58, 0)] if not four else [(-62, 10), (-34, -14), (34, -14), (62, 10)]
        f.poly([(cx - 118, yf - 26), (cx + 118, yf - 26), (cx + 158, yf + 28), (cx - 158, yf + 28)], "#eef2f6", "line", 1.4)
        for i, (dx, dy) in enumerate(legs):
            yb = yf + dy - (9 if four and i == 3 else 0); xb = cx + dx * 1.42
            f.poly([(cx + dx - 6, ys), (cx + dx + 6, ys), (xb + 4, yb), (xb - 4, yb)], WOOD, "#8a6a3a", 1.8)
            if four and i == 3: f.circle(xb, yb + 6, 13, "none", "red", 2.6); f.leader(xb + 34, yb - 44, xb + 9, yb - 4, "red"); f.t(xb + 22, yb - 54, "少しだけ短い", 16, "red", True, "l")
        f.ellipse(cx, ys, 92, 17, WOOD, "#8a6a3a", 2.2); f.load(cx, ys - 10, 38, "人の重さ");
        f.t(cx, 296, "4本の分担は、つり合い式だけでは決まらない" if four else "3本の分担は、つり合い式だけで決まる", 17.5, "orange" if four else "teald", True, maxw=p.w - 10)
        f.t(cx, 324, "短い脚が浮けば、残りの脚が受け持つ" if four else "少しくらい長さがちがっても、3本とも床に着く", 15.5, "slate", maxw=p.w - 10)
    F.append(f)


def dots(f, x, y, n, c, lab, tot=4):
    f.t(x, y, lab, 16.5, "navy", True, "l")
    for i in range(n): f.rect(x + 122 + i * 34, y - 12, 25, 24, c if i < 3 else "red", None, rx=3)
    f.t(x + 122 + n * 34 + 6, y, f"{n}つ", 17, "red" if n > 3 else "navy", True, "l")


def f02():
    f = Fig("fst02_tarinai", 420, "未知の反力が4つに対して、つり合い式は3つしかありません。", "荷重が下向きだけなら H_A ＝ 0。残りは未知3つ・式2つで、やはり1つ足りません。")
    a, b = f.panels(["単純梁（静定）", "2スパン連続梁（不静定）"], ["t", "o"])
    y = 146
    for p, sup in ((a, [("pin", 0), ("roller", 1)]), (b, [("pin", 0), ("roller", .5), ("roller", 1)])):
        X0, X1 = p.x0 + 100, p.x1 - 50; f.udl(X0, X1, y - 3, 28, "w"); f.beam(X0, X1, y)
        f.hload(X0 - 10, y, 36, "H_A", "teal", w=4.2, size=17)
        for (k, r), s in zip(sup, "ABC"): x = X0 + (X1 - X0) * r; bt = f.support(k, x, y + 3); f.react(x, bt, "V_" + s, 30)
        x0 = p.x0 + 92; dots(f, x0, 278, len(sup) + 1, "teal", "未知の反力"); dots(f, x0, 312, 3, "slate", "つり合い式")
    F.append(f)


def f03():
    f = Fig("fst03_jouken", 404, "3つともつり合っています。Bが動かないのは、真ん中だけです。", "合計はどれも 240 kN。変形の条件を加えて、はじめて答えが1つに決まります。")
    ps = f.panels(["R_B が 100 kN なら", "R_B が 150 kN なら", "R_B が 200 kN なら"], ["r", "t", "r"]); sc = 34 / 1800; y = 146
    for p, R, RA, s, c in zip(ps, (100, 150, 200), (70, 45, 20), ("Bが沈んでしまう", "Bの高さは変わらない", "Bが持ち上がってしまう"), ("red", "teald", "red")):
        b = Beam(12, SS, [("w", 0, 12, 20), ("P", 6, -R)]).solve(); X0, X1 = p.x0 + 38, p.x1 - 38; f.udl(X0, X1, y - 42, 20, "20 kN/m", size=16)
        f.line(X0, y, X1, y, "#b7c3cf", 6); f.support("pin", X0, y + 3, s=0.8); f.support("roller", X1, y + 3, s=0.8); defl(f, b, X0, X1, y, sc)
        yb = y - b.at("v", 6) * sc; f.arrow(p.cx, 236, p.cx, yb + 6, "teal", 4.6, 13); f.t(p.cx, 252, f"{R} kN", 18, "teal", True)
        for x in (X0, X1): f.react(x, y + 30 + (4 if x == X1 else 0), f"{RA} kN", 26 if x == X0 else 22, size=16)
        f.t(p.cx, 294, s, 18, c, True)
    F.append(f)


def f04():
    f = Fig("fst04_yoryoku", 566, "「沈む量」と「押し戻す量」が等しくなる R が、Bの反力です。", "たわみは3段とも同じ縮尺です。③は小さく、この縮尺ではほぼまっすぐに見えます。")
    X0, X1 = 250, 640; cx = (X0 + X1) / 2; sc = 62 / 5400
    for i, (y, h, s, c) in enumerate(((78, "支点Bを外す", "中央が沈む", "red"), (250, "Bを上向きに押す", "中央が上がる", "teald"), (392, "①と②を足す", "Bは動かない", "navy"))):
        f.rect(0, (4, 170, 328)[i], W, 32, HEAD_T if i == 2 else HEAD_N); f.circle(24, (20, 186, 344)[i], 12, "teal" if i == 2 else "navy", None); f.t(24, (20, 186, 344)[i], i + 1, 16, "white", True); f.t(46, (20, 186, 344)[i], h, 18, "teald" if i == 2 else "navy", True, "l")
        f.t(X0 - 40, y + (22 if i == 0 else 6), s, 17, c, True, "r")
    y = 88; f.udl(X0, X1, y - 3, 22); f.t(X0 - 12, y - 18, "w", 18, "orange", True, "r"); f.beam(X0, X1, y, 5, "#9fb0c0"); f.support("pin", X0, y + 2, s=.8); f.support("roller", X1, y + 2, s=.8); defl(f, D1, X0, X1, y, sc); f.vdim(cx, y + 4, y + 62, "δ_1", "red", 18); f.eq(790, y + 24, "\\delta_1 = \\frac{5w(2L)^4}{384EI}", 21, "red")
    y = 278; f.beam(X0, X1, y, 5, "#9fb0c0"); f.support("pin", X0, y + 2, s=.8); f.support("roller", X1, y + 2, s=.8); defl(f, D2, X0, X1, y, sc); f.vdim(cx, y - 62, y - 4, "δ_2", "teald", 18); f.arrow(cx, y + 42, cx, y + 6, "teal", 4.6, 13); f.t(cx + 14, y + 30, "R", 19, "teal", True, "l"); f.eq(790, y - 24, "\\delta_2 = \\frac{R(2L)^3}{48EI}", 21, "teald")
    y = 400; f.udl(X0, X1, y - 3, 22); f.beam(X0, X1, y, 5, "#9fb0c0"); f.support("pin", X0, y + 2, s=.8); f.support("roller", X1, y + 2, s=.8); f.support("roller", cx, y + 2, s=.8); f.react(cx, y + 31, "R", 28); f.dim(X0, cx - 16, y + 54, "L"); f.dim(cx + 16, X1, y + 54, "L"); defl(f, REN, X0, X1, y, sc); f.eq(790, y - 12, "\\delta_1 = \\delta_2", 21); f.eq(790, y + 38, "R = \\frac{5wL}{4}", 23, "teald")
    F.append(f)


def f05():
    f = Fig("fst05_rei1", 566, "スパン内の最大は約 50.6 kN・m で、位置は外側の支点から 2.25 m です。", "スパン中央（支点から 3 m）は 45 kN・m。支点の上は、上側が引っ張られて 90 kN・m です。")
    X0, X1 = 170, 770; r = f.beam_load(REN, X0, X1, 78, react="num", react_L=26); X = r["X"]
    for v, s in ((0, "A"), (6, "B"), (12, "C")): f.t(X(v) - 32, 96, s, 18, "navy", True)
    f.dim(X(0) + 34, X(6) - 40, 146, "6 m"); f.dim(X(6) + 40, X(12) - 34, 146, "6 m")
    for p in (2.25,): f.line(X(p), 252, X(p), 402, "slate", 1.4, "5 5")
    f.beam_diag(REN, X0, X1, 252, 44, "Q", labels=[(0, "45 kN", 34, -12), (6, "−75 kN", -46, 4), (6, "75 kN", 40, -4), (12, "−45 kN", -34, 12)])
    d = f.beam_diag(REN, X0, X1, 402, 56, "M", labels=[(6, "90", 26, 2), (2.25, "約 50.6", 0, 18), (9.75, "約 50.6", 0, 18)]); Y = d["Y"]
    f.circle(X(2.25), Y(50.625), 5, "red", None); f.leader(X(3) + 34, Y(45) + 24, X(3), Y(45), "slate"); f.circle(X(3), Y(45), 4, "white", "red", 2); f.t(X(3) + 36, Y(45) + 32, "スパン中央は 45", 16, "slate", False, "l")
    f.dim(X(0), X(2.25), 380, "2.25 m"); f.t(X1 + 26, 402, "（kN・m）", 15.5, "red", a="l"); F.append(f)


def f06():
    f = Fig("fst06_hikaku", 418, "連続にすると、真ん中が軽くなり、そのぶん支点の上に曲げが出ます。", "M図は左右とも同じ縮尺です。たわみの最大も、単純梁の約4割に減ります。")
    a, b = f.panels(["単純梁を2本ならべる", "1本につなげる（連続梁）"], ["n", "t"]); y, ym, sc = 134, 252, 0.62; g = 17
    s = Beam(6, [(0, "pin"), (6, "roller")], [("w", 0, 6, 20)]).solve(); X0, X1 = a.x0 + 48, a.x1 - 40; cx = (X0 + X1) / 2
    f.udl(X0, cx - g, y - 3, 28); f.udl(cx + g, X1, y - 3, 28); f.t(cx, y - 50, "20 kN/m", 18, "orange", True)
    for q0, q1 in ((X0, cx - g), (cx + g, X1)): f.beam(q0, q1, y); f.beam_diag(s, q0, q1, ym, 1, "M", labels=None, name=False, scale=sc); f.t((q0 + q1) / 2, ym + 90 * sc + 17, "90", 18, "red", True)
    f.support("pin", X0, y + 3, s=.8); f.support("roller", cx - g, y + 3, s=.66); f.support("pin", cx + g, y + 3, s=.66); f.support("roller", X1, y + 3, s=.8); f.t(cx, ym - 28, "支点の上は 0", 16, "slate")
    X0, X1 = b.x0 + 48, b.x1 - 40; f.beam_load(REN, X0, X1, y, w_h=28, sup_s=.8); d = f.beam_diag(REN, X0, X1, ym, 1, "M", name=False, scale=sc, labels=[(6, "90", 24, 4), (2.25, "約 50.6", 0, 17), (9.75, "約 50.6", 0, 17)]); F.append(f)


def portal(k, kind):
    fr = Frame().node("A", 0, 0).node("C", 0, 3).node("D", 6, 3).node("B", 6, 0).member("AC", "A", "C", EI=k).member("CD", "C", "D").member("DB", "D", "B", EI=k).support("A", "pin").support("B", kind).udl("CD", 20); return fr, fr.solve()


def pdraw(f, x, y, s, k, kind, sc, wc, r=None, lab=True):
    """門形骨組とM図。wc=柱の線の太さ。r を渡すとその結果のM図を重ねる"""
    fr, rr = portal(k, kind); rr = r or rr; v = f.frame(fr, x, y, s); 
    if sc: v.diag(rr, "M", sc)
    for m in ("AC", "DB"): f.mem(v.pt(fr.members[m]["i"]), v.pt(fr.members[m]["j"]), wc)
    f.mem(v.pt("C"), v.pt("D"), 6); v.supports(s=.75)
    if sc and lab:
        mc, mm = -val(rr, "CD", "M", 0), val(rr, "CD", "M", 3); tx, ty = v.tip(rr, "CD", 3, "M", sc); f.t(tx, ty + 15, f"{mm:.0f}", 17, "red", True)
        if mc > 1: tx, ty = v.tip(rr, "AC", 3, "M", sc, "l"); f.t(tx - 6, ty + 8, f"{mc:.0f}", 17, "red", True, "r")
    return v


def f07():
    f = Fig("fst07_katasa", 516, "静定ならM図は同じまま。不静定では、かたい柱のほうへ曲げが集まります。", "梁のかたさを1として、細い柱は 1/3、太い柱は 3 の場合です。単位は kN・m です。")
    ps = f.panels(["骨組と荷重", "柱が細いとき", "柱が太いとき"], ["n", "n", "n"], [0.9, 1, 1]); s, sc = 23, 0.5
    for y, kind, nm, c in ((222, "roller", "静定", "teald"), (398, "pin", "不静定", "orange")):
        p = ps[0]; x = p.x0 + 104; v = pdraw(f, x, y, s, 1, kind, 0, 6, lab=False); f.udl(v.pt("C")[0], v.pt("D")[0], v.pt("C")[1] - 3, 20, "20 kN/m", size=16)
        f.t(p.x0 + 44, y - 50, nm, 19, c, True); f.t(p.x0 + 44, y - 16, "右の柱脚", 15, "slate"); f.t(p.x0 + 44, y + 5, "ローラー" if kind == "roller" else "ピン", 15.5, "slate", True)
        for p, k, wc in ((ps[1], 1 / 3, 4), (ps[2], 3, 12)): pdraw(f, p.cx - 3 * s, y, s, k, kind, sc, wc)
    f.line(8, 270, W - 8, 270, "line", 1.4); F.append(f)


def f08():
    f = Fig("fst08_tan", 404, "右端の固定をゆるめると、固定されたままの左端が、より多く受け持ちます。", "w ＝ 20 kN/m、スパン 6 m。左端の支え方は同じなのに、曲げは 60 から 90 に増えます。")
    a, b = f.panels(["両端固定梁", "一端固定・他端ローラーの梁"], ["n", "o"])
    for p, k in ((a, "fix"), (b, "roller")):
        bm = Beam(6, [(0, "fix"), (6, k)], [("w", 0, 6, 20, "20 kN/m")]).solve(); X0, X1 = p.x0 + 62, p.x1 - 62; bload(f, bm, X0, X1, 136, w_h=28, sup_s=.85)
        d = f.beam_diag(bm, X0, X1, 238, 1, "M", labels=None, name=False, scale=0.6); Y = d["Y"]; X = d["X"]; e = -bm.at("M", 0)
        f.t(X0 - 10, Y(-e / 2), f"{e:.0f}", 20, "red", True, "r"); (m, x), _ = bm.peak(); f.t(X(x), Y(m) + 18, "約 50.6" if k == "roller" else f"{m:.0f}", 18, "red", True)
        if k == "fix": f.t(X1 + 10, Y(-30), "60", 20, "red", True, "l")
    F.append(f)


def f09():
    f = Fig("fst09_chinka", 496, "不静定では、支点が沈んだり温度が変わったりするだけで、力が生じます。", "静定では、骨組が力を受けずに動けるので、応力は生じません。")
    a, b = f.panels(["静定の梁", "不静定の梁"], ["t", "r"]); f.line(8, 246, W - 8, 246, "line", 1.4)
    for p in (a, b): f.t(p.x0 + 12, 82, "支点が沈む", 17, "navy", True, "l"); f.t(p.x0 + 12, 266, "温度が上がる", 17, "navy", True, "l")
    y, dl = 128, 26
    X0, X1 = a.x0 + 80, a.x1 - 80; f.line(X0, y, X1, y, "slate", 1.5, "6 5"); f.mem((X0, y), (X1, y + dl), 6); f.support("pin", X0, y + 3, s=.85); f.support("roller", X1, y + dl + 3, s=.85); f.arrow(X1 + 34, y - 4, X1 + 34, y + dl + 4, "red", 3.4, 11); f.t(a.cx, 218, "まっすぐ傾くだけ（曲げは 0）", 18, "teald", True)
    X0, X1 = b.x0 + 80, b.x1 - 80; st = Beam(12, SS, [("P", 6, 48 / 12 ** 3)]).solve(); f.line(X0, y, X1, y, "slate", 1.5, "6 5"); defl(f, st, X0, X1, y, dl, "navy", 6, None); f.support("pin", X0, y + 3, s=.85); f.support("roller", X1, y + 3, s=.85); f.support("roller", b.cx, y + dl + 3, s=.85); f.arrow(b.cx + 42, y + dl + 4, b.cx + 42, y + dl + 34, "red", 3.4, 11); f.t(b.cx, 218, "梁が曲げられる（曲げが生じる）", 18, "red", True)
    y = 312; X0, X1 = a.x0 + 80, a.x1 - 100; f.beam(X0, X1, y); f.beam(X1, X1 + 22, y, 7, "teal"); f.support("pin", X0, y + 3, s=.85); f.support("roller", X1 + 22, y + 3, s=.85); f.arrow(X1 + 30, y, X1 + 62, y, "teal", 3.6, 11); f.t(a.cx, 382, "自由に伸びるだけ（軸方向力は 0）", 18, "teald", True)
    X0, X1 = b.x0 + 80, b.x1 - 80; f.beam(X0, X1, y); f.support("pin", X0, y + 3, s=.85); f.support("pin", X1, y + 3, s=.85); f.arrow(X0 - 54, y, X0 - 10, y, "red", 4); f.arrow(X1 + 54, y, X1 + 10, y, "red", 4); f.t(b.cx, 382, "伸びられず、圧縮力が生じる", 18, "red", True); F.append(f)


G1 = Beam(12, [(0, "fix"), (6, "fix"), (12, "fix")], [("w", 0, 6, 20, "20 kN/m")]).solve(); G2 = Beam(12, A3, [("M", 6, 60)]).solve(); G3 = Beam(12, A3, [("w", 0, 6, 20, "20 kN/m")]).solve()


def f10():
    f = Fig("fst10_kotei", 432, "いったん固定し、ゆるめて分ける。反対の端には半分だけ伝わります。", "ABとBCの長さと断面が同じなら、60 は 30 ずつに分かれます。上は上側引張、下は下側引張（kN・m）です。")
    a, b = f.panels(["① 節点Bを仮に固定する", "② Bをゆるめる"], ["n", "t"]); y = 156; sc = 24 / max(abs(v) for v in G2.v)
    for p, bm in ((a, G1), (b, G2)):
        X0, X1 = p.x0 + 50, p.x1 - 50; cx = p.cx; f.support("fix", X0, y, "l"); f.support("fix", X1, y, "r"); f.line(X0, y, X1, y, "#9fb0c0", 5); defl(f, bm, X0, X1, y, sc)
        for x, s in ((X0 + 12, "A"), (cx, "B"), (X1 - 12, "C")): f.t(x, y + 48, s, 18, "navy", True)
        if p is a:
            f.udl(X0 + 10, cx - 16, y - 3, 28, "20 kN/m"); f.rect(cx - 13, y - 13, 26, 26, "navy"); f.leader(cx + 46, y - 38, cx + 9, y - 9, "navy"); f.t(cx + 50, y - 48, "回らないように固定", 16, "navy", True, "l")
            f.t(X0 + 16, y + 80, "上 60", 21, "red", True); f.t(cx - 30, y + 80, "上 60", 21, "red", True); f.t((cx + X1) / 2 + 6, y + 80, "0", 21, "red", True); f.t(p.cx, 310, "両端固定梁として、端の曲げを求める", 17, "navy", True); f.t(p.cx, 338, "20 × 6^2 ÷ 12 ＝ 60", 17, "slate")
        else:
            f.support("roller", cx, y + 3, s=.8); f.moment(cx, y, 26, cw=False, c="teal"); f.t(cx, y - 52, "60 を左右に分ける", 17, "teald", True)
            for x, s in ((X0 + 8, "上 15"), (cx - 34, "下 30"), (cx + 34, "上 30"), (X1 - 8, "下 15")): f.t(x, y + 80, s, 21, "red", True)
            f.arrow(cx - 66, y + 80, X0 + 40, y + 80, "teal", 2.6, 10); f.arrow(cx + 66, y + 80, X1 - 40, y + 80, "teal", 2.6, 10); f.t((X0 + cx) / 2 - 8, y + 100, "半分伝わる", 15.5, "teald", True); f.t((X1 + cx) / 2 + 8, y + 100, "半分伝わる", 15.5, "teald", True)
            f.t(p.cx, 310, "Bの回転が、両側の梁を曲げる", 17, "navy", True); f.t(p.cx, 338, "遠い端 ＝ 30 ÷ 2 ＝ 15", 17, "slate")
    F.append(f)


def f11():
    f = Fig("fst11_gousei", 536, "①と②を足すと、M_A ＝ 75、M_B ＝ 30、M_C ＝ 15 kN・m です。", "AとBは上側が、Cは下側が引っ張られます。3つのM図は同じ縮尺で、単位は kN・m です。")
    X0, X1, sc = 270, 770, 0.72; bload(f, G3, X0, X1, 60, w_h=26, sup_s=.85); X = lambda v: X0 + (X1 - X0) * v / 12
    for v, s in ((0.45, "A"), (5.35, "B"), (11.55, "C")): f.t(X(v), 82, s, 18, "navy", True)
    for y, b, h, h2, c, labs in ((174, G1, "① 固定したとき", None, "navy", [(0, "60", -10, 16), (6, "60", 14, -26 + 40)]), (262, G2, "② ゆるめた分", None, "navy", [(0, "15", -10, 0), (6, "30", 0, 0), (12, "15", 10, 0)]), (406, G3, "① ＋ ②", "これが答え", "teald", [(0, "75", -10, 20), (6, "30", 0, -16), (12, "15", 10, 0)])):
        if h2: f.rect(0, 318, 172, 140, HEAD_T)
        f.t(86, y - (12 if h2 else 0), h, 19, c, True); d = f.beam_diag(b, X0, X1, y, 1, "M", labels=None, name=False, scale=sc); Y = d["Y"]
        if h2: f.t(86, y + 18, h2, 17, c)
        L, Rr = b.at("M", 0), b.at("M", 12); f.t(X0 - 10, Y(L / 2), f"{-L:.0f}", 19, "red", True, "r")
        if abs(Rr) > 1: f.t(X1 + 10, Y(Rr / 2) + 2, f"{Rr:.0f}", 19, "red", True, "l")
        if b is G1: f.t(X(6) + 10, Y(-30), "60", 19, "red", True, "l")
        elif b is G2: f.t(X(6) - 10, Y(30) + 10, "30", 19, "red", True, "r"); f.t(X(6) + 10, Y(-30) - 10, "30", 19, "red", True, "l")
        else: f.t(X(6), Y(-30) - 15, "30", 19, "red", True)
    f.line(190, 320, W - 20, 320, "line", 1.6); F.append(f)


def f12():
    f = Fig("fst12_nyuryoku", 456, "手計算の見当とくらべれば、支点の入れ忘れに気づけます。", "左右とも 20 kN/m、全長 12 m。M図は同じ縮尺で、単位は kN・m です。")
    a, b = f.panels(["正しい入力（Bに支点がある）", "支点Bを入れ忘れた入力"], ["t", "r"]); sc = 0.25; bad = Beam(12, SS, [("w", 0, 12, 20, "20 kN/m")]).solve()
    for p, bm in ((a, REN), (b, bad)):
        X0, X1 = p.x0 + 50, p.x1 - 50; f.beam_load(bm, X0, X1, 134, w_h=28, sup_s=.85); d = f.beam_diag(bm, X0, X1, 230, 1, "M", labels=None, name=False, scale=sc); X, Y = d["X"], d["Y"]
        if bm is REN: f.t(X(6) + 18, 200, "90", 19, "red", True, "l"); f.t(p.cx, 300, "支点の上で wL^2/8 ＝ 90", 18, "teald", True); f.t(p.cx, 330, "見当どおりの大きさと向き", 16, "slate")
        else: f.t(p.cx, 270, "360", 21, "red", True); f.t(p.cx, 346, "見当の4倍。引張側も逆", 18, "red", True)
    F.append(f)


def f13():
    f = Fig("fst13_yoryoku", 400, "不静定の骨組は、1か所が弱っても、ほかの場所に力を回せます。", "回った先に、その力を受けられるだけの強さがあることが前提です。")
    a, b = f.panels(["静定：単純梁の中央が折れ曲がる", "不静定：連続梁の支点上が折れ曲がる"], ["r", "t"]); y = 140
    X0, X1 = a.x0 + 60, a.x1 - 60; f.line(X0, y, X1, y, "slate", 1.5, "6 5"); f.mem((X0, y), (a.cx, y + 74)); f.mem((a.cx, y + 74), (X1, y)); f.support("pin", X0, y + 3, s=.85); f.support("roller", X1, y + 3, s=.85); f.phinge(a.cx, y + 74); f.load(a.cx, y + 66, 86, "荷重"); f.t(a.cx, 258, "支える形がなくなり、落ちてしまう", 18, "red", True); f.t(a.cx, 288, "赤い丸は、折れ曲がるように回る所", 15.5, "slate")
    X0, X1 = b.x0 + 60, b.x1 - 60; s = Beam(6, [(0, "pin"), (6, "roller")], [("w", 0, 6, 20)]).solve(); m = 26 / max(-v for v in s.v); f.udl(X0, X1, y - 3, 26, "荷重"); f.line(X0, y, X1, y, "#b7c3cf", 6)
    for q0, q1 in ((X0, b.cx), (b.cx, X1)): defl(f, s, q0, q1, y, m, "navy", 6, None)
    f.support("pin", X0, y + 3, s=.85); f.support("roller", X1, y + 3, s=.85); f.support("roller", b.cx, y + 3, s=.85); f.phinge(b.cx, y); f.t(b.cx, 258, "2本の単純梁として、支え続ける", 18, "teald", True); f.t(b.cx, 288, "支点上の負担が、スパンの中へ移る", 15.5, "slate"); F.append(f)


def f14():
    f = Fig("fst14_machigai", 466, "最大の位置、支点上の引張側、かたさの影響の3つを見直します。")
    ps = f.panels(["最大はどこか", "支点上のM図の向き", "柱を太くしたあと"])
    for p in ps: f.cross(p.x0 + 18, 86, 7); f.check(p.x0 + 18, 252, 9); f.line(p.x0 + 6, 230, p.x1 - 6, 230, "line", 1.3)
    p = ps[0]
    for y, ok in ((124, 0), (290, 1)):
        X = mpart(f, REN, p.x0 + 50, p.x1 - 36, y, .56, 0, 6)
        f.t(X(0) - 16, y, "A", 16, "navy", True); f.t(X(6) + 16, y, "B", 16, "navy", True)
        if ok: f.circle(X(2.25), y + 50.625 * .56, 5, "teal", None); f.dim(X(0), X(2.25), y - 18, "3L/8", size=15); f.t(p.cx, 356, "9wL^2/128 は A から 3L/8", 16.5, "teald", True, maxw=p.w - 8); f.t(p.cx, 380, "中央は wL^2/16", 16.5, "teald", True)
        else: f.line(X(3), y - 14, X(3), y + 45 * .56, "slate", 1.4, "4 4"); f.circle(X(3), y + 45 * .56, 5, "slate", None); f.t(X(3), y - 24, "中央", 15, "slate"); f.t(p.cx, 190, "中央を 9wL^2/128 とする", 16, "slate"); f.t(p.cx, 213, "（最大の値を書いてしまう）", 14.5, "slate")
    p = ps[1]
    for y, ok in ((128, 0), (306, 1)):
        X0, X1 = p.x0 + 50, p.x1 - 30
        if ok: f.beam_diag(REN, X0, X1, y, 1, "M", labels=None, name=False, scale=.44)
        else: pts = [(X0 + (X1 - X0) * x / 12, y + abs(m) * .44) for x, m in zip(REN.x, REN.M)]; f.poly([(X0, y)] + pts + [(X1, y)], F_M, "red", 2.6); f.line(X0, y, X1, y, "navy", 2.6)
        for x, k in ((X0, "pin"), ((X0 + X1) / 2, "roller"), (X1, "roller")):
            if ok: f.support(k, x, y, s=.6)
        f.t(p.cx, 362 if ok else 196, "引張側（上側）に描く" if ok else "支点の上も下側に描く", 16.5 if ok else 16, "teald" if ok else "slate", ok)
    p = ps[2]
    for y, ok in ((162, 0), (334, 1)):
        old = portal(1 / 3, "pin")[1]; pdraw(f, p.cx - 60, y, 21, 3, "pin", .42, 11, None if ok else old); f.t(p.cx, 383 if ok else 211, "太くした柱で解き直す" if ok else "前の M図をそのまま使う", 16.5 if ok else 16, "teald" if ok else "slate", ok)
    F.append(f)


PQ = Beam(5, [(0, "fix"), (5, "roller")], [("w", 0, 5, 16, "16 kN/m")]).solve()


def f15():
    f = Fig("fst15_mondai", 290); f.panels("練習問題：ローラーの反力 R と、固定端の曲げモーメントを求めよう", ["o"], bottom=290)
    X0, X1, y = 230, 710, 138; f.udl(X0 + 10, X1, y - 3, 32, "16 kN/m"); f.beam(X0, X1, y); f.support("fix", X0, y, "l"); bt = f.support("roller", X1, y + 3); f.react(X1, bt, "R", 32); f.t(X0 - 30, y, "A", 19, "navy", True); f.t(X1 + 32, y, "B", 19, "navy", True); f.dim(X0, X1, 262, "L ＝ 5 m", ext=246); F.append(f)


def f16():
    f = Fig("fst16_kaitou", 530, "R ＝ 30 kN、固定端の曲げモーメントは 50 kN・m（上側引張）です。", "確かめ：固定端の鉛直反力は 16 × 5 − 30 ＝ 50 kN。上下の合計は 80 kN で合います。")
    a, b = f.panels(["① Bを外した片持ち梁", "② Bを R で押し上げる"], ["n", "n"], bottom=226); sc = 44 / 1250; y = 128
    ca = Beam(5, [(0, "fix")], [("w", 0, 5, 16)]).solve(); cr = Beam(5, [(0, "fix")], [("P", 5, -30)]).solve()
    X0, X1 = a.x0 + 40, a.x0 + 230; f.udl(X0 + 10, X1, y - 3, 24, "w", size=17); f.support("fix", X0, y, "l", s=.8); f.beam(X0, X1, y, 5); defl(f, ca, X0, X1, y, sc); f.vdim(X1 + 12, y, y + 44, "δ_1", "red", 17); f.eq(a.x1 - 78, y + 18, "\\delta_1 = \\frac{wL^4}{8EI}", 20, "red")
    X0, X1 = b.x0 + 40, b.x0 + 230; f.support("fix", X0, y, "l", s=.8); f.beam(X0, X1, y, 5); defl(f, cr, X0, X1, y, sc); f.arrow(X1, y + 46, X1, y + 6, "teal", 4.6, 13); f.t(X1, y + 60, "R", 19, "teal", True); f.vdim(X1 + 12, y - 44, y, "δ_2", "teald", 17); f.eq(b.x1 - 78, y + 18, "\\delta_2 = \\frac{RL^3}{3EI}", 20, "teald")
    f.line(8, 226, W - 8, 226, "line", 1.4); X0, X1 = 210, 640; r = bload(f, PQ, X0, X1, 290, w_h=24, sup_s=.85); f.react(X1, 290 + 4 + 34, "30 kN", 28, lside="r")
    d = f.beam_diag(PQ, X0, X1, 376, 1, "M", scale=.9, name=False, labels=None); f.t(X0 - 12, 354, "50 kN・m", 18, "red", True, "r"); f.t(X0 - 12, 384, "M図", 17, "red", True, "r"); X = d["X"]; Y = d["Y"]; f.t(X(3.125), Y(28.125) + 18, "約 28.1 kN・m", 17, "red", True)
    f.eq(800, 300, "\\delta_1 = \\delta_2", 21); f.eq(800, 350, "R = \\frac{3wL}{8}", 22, "teald"); f.eq(800, 408, "M_A = \\frac{wL^2}{8}", 22, "red"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13, f14, f15, f16): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
