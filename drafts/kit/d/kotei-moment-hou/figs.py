# -*- coding: utf-8 -*-
"""固定モーメント法 — 図版（すべて計算結果から描く）"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from mech import Beam, Frame, val, extreme
F = []
AFC = [(0, "fix"), (6, "roller"), (12, "fix")]
FIXED = Beam(12, [(0, "fix"), (6, "fix"), (12, "fix")], [("w", 0, 6, 20, "20 kN/m")]).solve()   # Bを仮に固定
REL = Beam(12, AFC, [("M", 6, 60)]).solve()                                                     # Bをゆるめた分（反時計回り60）
ANS = Beam(12, AFC, [("w", 0, 6, 20, "20 kN/m")]).solve()                                       # 本当の答え


def defl(f, b, x0, s, y, mag, c="orange"): f.curve([(x0 + s * a, y - v * mag) for a, v in zip(b.x, b.v)], c, 3, "8 6")


def lock(f, x, y, s=30):
    """仮の固定（灰色のわく）"""
    f.rect(x - s / 2, y - s / 2, s, s, "#c3ced8", "slate", 2.2, rx=4); f.line(x - s / 2 + 5, y - s / 2 + 5, x + s / 2 - 5, y + s / 2 - 5, "slate", 2); f.line(x - s / 2 + 5, y + s / 2 - 5, x + s / 2 - 5, y - s / 2 + 5, "slate", 2)


def abc(f, x0, s, y, locked=False, names=True, c="navy", w=6, dy=0):
    """A固定・B支点・C固定の連続梁"""
    f.beam(x0, x0 + 12 * s, y, w, c); f.support("fix", x0, y, "l", 0.8); f.support("fix", x0 + 12 * s, y, "r", 0.8); f.support("roller", x0 + 6 * s, y + 3, s=0.85)
    if locked: lock(f, x0 + 6 * s, y, 26)
    if names:
        f.t(x0, y + 44 + dy, "A", 18, "navy", True); f.t(x0 + 6 * s, y + 52 + dy, "B", 18, "navy", True); f.t(x0 + 12 * s, y + 44 + dy, "C", 18, "navy", True)


def f1():
    f = Fig("kmh01_toha", 372, "いったん全部を固定し、あとから1つずつゆるめる解き方です。", "橙の破線は、計算で求めたたわみの形です。3つとも同じ倍率で描いています。")
    ps = f.panels(["① Bも仮に固定する", "② Bをゆるめる", "③ 足すと本当の形"], ["n", "n", "t"]); s, mag, y = 19.6, 0.4, 172
    for i, (p, b) in enumerate(zip(ps, (FIXED, REL, ANS))):
        x0 = p.cx - 6 * s
        if i != 1: f.udl(x0 + 10, x0 + 6 * s - (16 if i == 0 else 0), y - 3, 30, "荷重", size=17)
        abc(f, x0, s, y, i == 0); defl(f, b, x0, s, y, mag)
        if i == 1: f.moment(x0 + 6 * s, y, 27, False, None, "red", 3.4); f.t(x0 + 6 * s, y - 50, "Bが回る", 17, "red", True)
        f.t(p.cx, 252, ["Bは回れない", "BCも一緒に曲がる", "①＋②"][i], 18, ["navy", "navy", "teald"][i], True)
    F.append(f)


def f2():
    f = Fig("kmh02_junbi", 470, "固定端モーメント、剛度と剛比、分配率の3つを先に用意します。")
    a, b, c = f.panels(["① 固定端モーメント", "② 剛度 K と剛比 k", "③ 分配率 μ"], ["n", "n", "t"])
    x0, x1 = a.x0 + 46, a.x1 - 46
    b1 = Beam(6, [(0, "fix"), (6, "fix")], [("w", 0, 6, 1, "w")]).solve(); u = f.udl; f.udl = lambda q0, q1, *r, **o: u(q0 + 10, q1 - 10, *r, **o); f.beam_load(b1, x0, x1, 140, w=6, w_h=26, sup_s=0.8); del f.udl; f.eq(a.cx, 196, "M=\\frac{wL^2}{12}", 21, "red")
    b2 = Beam(6, [(0, "fix"), (6, "fix")], [("P", 3, 1, "P")]).solve(); f.beam_load(b2, x0, x1, 304, w=6, P_len=34, sup_s=0.8); f.eq(a.cx, 360, "M=\\frac{PL}{8}", 21, "red")
    x0, x1 = b.x0 + 40, b.x1 - 40; f.beam(x0, x1, 128, 12); f.dim(x0, x1, 158, "長さ L"); f.t(b.cx, 100, "断面二次モーメント I", 17, "navy", True); f.eq(b.cx, 222, "K=\\frac{I}{L}", 23, "navy"); f.t(b.cx, 268, "太く短いほど大きい", 17, "slate")
    f.eq(b.cx, 326, "k=\\frac{K}{K_0}", 23, "navy"); f.t(b.cx, 372, "基準の K_{0} の何倍か", 17, "slate")
    x, y = c.cx - 26, 186
    f.mem((x - 84, y), (x, y), 5); f.mem((x, y), (x + 108, y), 10); f.mem((x, y), (x, y + 84), 5); f.rigid(x, y, 17)
    f.support("fix", x - 84, y, "l", 0.7); f.support("fix", x + 108, y, "r", 0.7); f.support("fix", x, y + 84, "b", 0.8)
    f.t(x - 46, y - 58, "k＝1", 17); f.t(x - 46, y - 30, "0.25", 19, "teal", True); f.t(x + 62, y - 58, "k＝2", 17); f.t(x + 62, y - 30, "0.5", 19, "teal", True); f.t(x + 14, y + 36, "k＝1", 17, a="l"); f.t(x + 14, y + 62, "0.25", 19, "teal", True, "l")
    f.eq(c.cx, 336, "μ=\\frac{k}{Σk}", 23, "teal"); f.t(c.cx, 380, "Σk ＝ 1＋2＋1 ＝ 4", 17, "slate"); F.append(f)


def end_theta(f, x, y, b, s, mag, ln=92, right=True):
    """端の接線と θ"""
    th = b.th[0] * mag / s; f.line(x, y, x + ln, y - ln * th, "red", 1.8); a = math.atan(-th); r = ln * 0.72
    f.path(f"M {x + r:.1f} {y:.1f} A {r:.1f} {r:.1f} 0 0 1 {x + r * math.cos(a):.1f} {y + r * math.sin(a):.1f}", "red", 2)
    return x + ln, y - ln * th


def f3():
    f = Fig("kmh03_onajikaku", 370, "同じ角度 θ だけ回すのに、長さが半分の部材は2倍のモーメントがいります。", "断面と材料は同じで、反対の端は固定した場合です。")
    a, b = f.panels(["長さ 6 m の部材", "長さ 3 m の部材"], ["n", "t"]); s, mag, y = 46, 0.52, 166
    for p, L, M in ((a, 6, 20), (b, 3, 40)):
        x0 = p.cx - L * s / 2; bm = Beam(L, [(0, "pin"), (L, "fix")], [("M", 0, -M)]).solve()
        f.beam(x0, x0 + L * s, y, 6); f.support("pin", x0, y + 3, s=0.85); f.support("fix", x0 + L * s, y, "r", 0.9); defl(f, bm, x0, s, y, mag)
        ex, ey = end_theta(f, x0, y, bm, s, mag); f.t(ex + 9, ey + 8, "θ", 20, "red", True, "l"); f.moment(x0, y, 30, True, None, "orange"); f.t(x0, y - 52, f"{M} kN・m", 19, "orange", True); f.t(p.cx, 254, ["", "θ 回すのに 20 kN・m", "θ 回すのに 40 kN・m"][1 if L == 6 else 2], 19, "navy" if L == 6 else "teald", True)
    F.append(f)


def f4():
    f = Fig("kmh04_wakare", 400, "節点に加えたモーメントは、剛比の割合で分かれます。", "左の6 m と右の3 m は同じ断面です。短い右の部材が、2倍引き受けます。")
    a, b = f.panels(["節点Bを 60 kN・m で回す", "そのときの M図"], ["n", "t"]); s, mag, y = 36, 0.6, 172
    bm = Beam(9, [(0, "fix"), (6, "roller"), (9, "fix")], [("M", 6, -60)]).solve()
    for p in (a, b):
        x0 = p.cx - 4.5 * s; f.support("fix", x0, y, "l", 0.8); f.support("fix", x0 + 9 * s, y, "r", 0.8)
        if p is a:
            f.beam(x0, x0 + 9 * s, y, 6); f.support("roller", x0 + 6 * s, y + 3, s=0.85); defl(f, bm, x0, s, y, mag); f.moment(x0 + 6 * s, y, 28, True, None, "orange"); f.t(x0 + 6 * s, y - 52, "60 kN・m", 18, "orange", True)
            f.t(x0 + 2.6 * s, y - 52, "k＝1", 18, "navy", True); f.t(x0 + 8.3 * s, y - 52, "k＝2", 18, "navy", True); f.t(x0 + 2.6 * s, y + 80, "分配率 1/3", 18, "teald", True); f.t(x0 + 7.7 * s, y + 80, "分配率 2/3", 18, "teald", True)
        else:
            f.beam_diag(bm, x0, x0 + 9 * s, y, 60, "M", name=False, labels=[(6, "20", -14, -10), (6, "40", 20, -4), (0, "10", 12, 16), (9, "20", 0, -18)]); f.t(x0 + 2.4 * s, y + 92, "60 × 1/3 ＝ 20", 18, "red", True); f.t(x0 + 7.4 * s, y + 92, "60 × 2/3 ＝ 40", 18, "red", True)
        f.t(x0 + 6 * s, y + (50 if p is a else -52), "B" if p is a else "", 18, "navy", True) if p is a else None
    F.append(f)


def f5():
    f = Fig("kmh05_toutatsu", 372, "片方の端を回すと、固定した反対の端に半分が伝わります。", "赤い回転の矢印は、部材の端が受けるモーメント。どちらも時計回りです。")
    a, b = f.panels(["変形と、両端のモーメント", "M図"], ["n", "t"]); s, y = 48, 164
    bm = Beam(6, [(0, "pin"), (6, "fix")], [("M", 0, -60)]).solve(); x0 = a.cx - 3 * s
    f.beam(x0, x0 + 6 * s, y, 6); f.support("pin", x0, y + 3, s=0.85); f.support("fix", x0 + 6 * s, y, "r", 0.9); defl(f, bm, x0, s, y, 0.45); f.moment(x0, y, 32, True, None, "red"); f.moment(x0 + 6 * s, y, 32, True, None, "red"); f.t(x0 + 6, y - 54, "60 kN・m", 18, "red", True); f.t(x0 + 6 * s - 6, y - 54, "30 kN・m", 18, "red", True)
    f.t(a.cx, 256, "同じ回転の向きで 1/2", 19, "red", True)
    x0 = b.cx - 3 * s; f.support("fix", x0 + 6 * s, y, "r", 0.9); r = f.beam_diag(bm, x0, x0 + 6 * s, y, 58, "M", name=False, labels=[(0, "60", 16, 14), (6, "30", 0, -18)]); X = x0 + 4 * s; f.circle(X, y, 5, "white", "red", 2.6); f.leader(X, y + 48, X, y + 8); f.t(X, y + 62, "M＝0（左端から 2L/3）", 16, "slate"); F.append(f)


def f6():
    f = Fig("kmh06_fugou", 400, "左右どちらの端かで、同じ符号でも引張側が変わります。", "赤い回転の矢印は、部材の端が受けるモーメント。塗った側が引張側です。")
    a, b, c = f.panels(["梁の両端が＋（時計回り）", "梁の両端が−（反時計回り）", "柱の上下が＋"], ["n", "n", "n"], [1.1, 1.1, 0.8])
    y = 168
    for p, sg in ((a, -1), (b, 1)):
        bm = Beam(6, [(0, "pin"), (6, "roller")], [("M", 0, 40 * sg), ("M", 6, 40 * sg)]).solve(); x0, x1 = p.x0 + 70, p.x1 - 70
        f.beam_diag(bm, x0, x1, y, 38, "M", name=False, labels=None); f.beam(x0, x1, y, 6); f.moment(x0 - 36, y, 20, sg < 0, None, "red"); f.moment(x1 + 36, y, 20, sg < 0, None, "red")
        up, dn = ((x1 - 30, "右端は上側"), (x0 + 30, "左端は下側")) if sg < 0 else ((x0 + 30, "左端は上側"), (x1 - 30, "右端は下側"))
        f.t(up[0], y - 60, up[1], 18, "red", True); f.t(dn[0], y + 60, dn[1], 18, "red", True); f.t(p.cx, 274, "左端が＋ → 下側引張" if sg < 0 else "左端が− → 上側引張", 17, "slate")
    fr = Frame().node("A", 0, 0).node("B", 0, 4).member("AB", "A", "B").support("A", "pin").support("B", "rollerx").nodal("A", m=-40).nodal("B", m=-40); r = fr.solve(); X, y0, y1 = c.cx, 250, 122
    v = f.frame(fr, X, y0, (y0 - y1) / 4); v.diag(r, "M", 0.95); v.members(6); f.moment(X, y1 - 22, 18, True, None, "red"); f.moment(X, y0 + 32, 18, True, None, "red")
    f.t(X - 46, y1 + 14, "上端は", 17, "red", True, "r"); f.t(X - 46, y1 + 38, "左側", 17, "red", True, "r"); f.t(X + 46, y0 - 34, "下端は", 17, "red", True, "l"); f.t(X + 46, y0 - 10, "右側", 17, "red", True, "l"); F.append(f)


def f7():
    f = Fig("kmh07_rei1", 400, "Bで止めていた 60 が、30 と 30 に分かれ、両端へ 15 ずつ伝わります。", "赤い矢印は、部材の端が受けるモーメント（kN・m）。時計回りを＋とします。")
    a, b = f.panels(["① Bを仮に固定する", "② Bをゆるめる"], ["n", "t"]); s, y = 30, 176
    for p, bm in ((a, FIXED), (b, REL)):
        x0 = p.cx - 6 * s; xb = x0 + 6 * s
        if p is a: f.udl(x0 + 10, xb - 16, y - 3, 30, "20 kN/m")
        abc(f, x0, s, y, p is a, dy=4); defl(f, bm, x0, s, y, 0.4)
        if p is a:
            f.dim(x0, xb, 290, "6 m"); f.dim(xb, xb + 6 * s, 290, "6 m"); vals = [(x0 + 40, "−60"), (xb - 44, "＋60")]
            f.t(xb + 24, y - 30, "仮の固定", 17, "slate", a="l"); f.leader(xb + 48, y - 20, xb + 8, y - 8); f.t(xb + 3.2 * s, y + 80, "荷重がないので 0", 16, "slate")
        else:
            f.moment(xb, y, 28, False, None, "teal", 3.2); f.t(xb, y - 50, "Bは反時計回りに回る", 17, "teal", True); vals = [(x0 + 34, "−15"), (xb - 44, "−30"), (xb + 44, "−30"), (x0 + 12 * s - 34, "−15")]
            for u, w in ((xb - 70, x0 + 62), (xb + 70, x0 + 12 * s - 62)): f.arrow(u, y + 82, w, y + 82, "teal", 2.6, 10); f.t((u + w) / 2, y + 62, "1/2", 17, "teal", True)
            f.t(p.cx, 292, "分配：−30 と −30　　到達：−15 と −15", 17, "teald", True)
        for X, tx in vals: f.moment(X, y + 52, 14, tx[0] == "＋", None, "red", 3); f.t(X, y + 82, tx, 20, "red", True)
    F.append(f)


def f8():
    f = Fig("kmh08_hyou", 500, "同じ列を縦に足すと、部材の端のモーメントが求まります。", "緑の矢印が到達です。分配した値の半分を、反対の端の列へ書き移します。"); f.table = True
    X = [300, 460, 620, 800]; y = 34; x0, xb, x1 = 262, 540, 842
    f.beam(x0, x1, y, 6); f.support("fix", x0, y, "l", 0.7); f.support("fix", x1, y, "r", 0.7); f.support("roller", xb, y + 3, s=0.75); f.t(x0 - 24, y, "A", 18, b=True); f.t(xb + 32, y + 24, "B", 18, b=True); f.t(x1 + 24, y, "C", 18, b=True)
    f.rect(0, 74, W, 38, "navy" and NAVY); f.t(100, 93, "単位：kN・m", 17, "white", True)
    for x, s in zip(X, ("ABのA端", "ABのB端", "BCのB端", "BCのC端")): f.t(x, 93, s, 18, "white", True)
    rows = [("分配率 μ", ["", "1/2", "1/2", ""], "slate"), ("固定端モーメント", ["−60", "＋60", "0", "0"], "navy"), ("分配", ["", "−30", "−30", ""], "navy"), ("到達", ["−15", "", "", "−15"], "teal"), ("合計", ["−75", "＋30", "−30", "−15"], "red"), ("引張側", ["上", "上", "上", "下"], "red")]
    h = 49
    for i, (k, vs, c) in enumerate(rows):
        yy = 112 + i * h; f.rect(0, yy, 200, h, "#e6f1f1" if i % 2 else "#ecf6f6"); f.rect(200, yy, W - 200, h, "#fdf0ec" if i == 4 else ("#f6f9fb" if i % 2 else "#ffffff")); f.line(0, yy + h, W, yy + h, "line", 1); f.t(100, yy + h / 2, k, 18, "navy", True)
        for x, v in zip(X, vs):
            if v: f.t(x, yy + h / 2, v, 20, c, i >= 1)
    f.line(xb, 112, xb, 112 + 6 * h, "line", 1.6)
    yd, yt = 112 + 2.5 * h, 112 + 3.5 * h; f.arrow(X[1] - 32, yd + 8, X[0] + 34, yt - 6, "teal", 2.6, 10); f.arrow(X[2] + 32, yd + 8, X[3] - 34, yt - 6, "teal", 2.6, 10); F.append(f)


def f9():
    f = Fig("kmh09_gousei", 376, "固定したときのM図と、ゆるめた分のM図を足すと、答えになります。", "数値の単位は kN・m。3つとも同じ縮尺です。")
    ps = f.panels(["① 固定した分", "＋ ② ゆるめた分", "＝ 答え"], ["n", "n", "t"]); s, y, sc = 19.6, 180, 0.95
    xm = ANS.peak("M")[0][1]; labs = [[(0, "60", 12, -8), (6, "60", 12, -52), (3, "30", 0, 17)], [(0, "15", 14, -10), (6, "30", -12, 16), (6, "30", 12, -10), (12, "15", -10, 16)], [(0, "75", 12, -8), (6, "30", 12, -14), (xm, "38.9", 0, 18), (12, "15", -10, 17)]]
    for p, b, lb in zip(ps, (FIXED, REL, ANS), labs):
        x0 = p.cx - 6 * s; f.beam_diag(b, x0, x0 + 12 * s, y, 1, "M", scale=sc, name=False, labels=lb); f.support("fix", x0, y, "l", 0.7); f.support("fix", x0 + 12 * s, y, "r", 0.7)
        for k, n in ((0, "A"), (6, "B"), (12, "C")): f.t(x0 + k * s, 250, n, 17, "navy", True)
        if b is FIXED: lock(f, x0 + 6 * s, y, 20)
    F.append(f)


def portal(w=24, ls="sym"):
    fr = Frame().node("A", 0, 0).node("B", 0, 4).node("C", 8, 4).node("D", 8, 0).member("AB", "A", "B").member("BC", "B", "C").member("CD", "C", "D").support("A", "fix").support("D", "fix")
    if ls == "sym": fr.udl("BC", w)
    if ls == "P": fr.pload("BC", 2, 60)
    if ls == "H": fr.nodal("B", fx=30)
    return fr, fr.solve()


def f10():
    f = Fig("kmh10_rahmen", 402, "左右対称なので、BとCは逆向きに同じ角度だけ回り、横には動きません。", "橙の破線は、計算で求めた変形の形です。")
    a, b = f.panels(["門形ラーメンと剛比", "変形の形"], ["n", "t"]); fr, r = portal(); s = 31
    v = f.frame(fr, a.cx - 4 * s, 262, s); v.udl("BC", 28, "24 kN/m"); v.members(6); v.supports(s=0.9)
    for n, dx, dy in (("A", -40, 0), ("D", 40, 0), ("B", -20, 0), ("C", 20, 0)): x, y = v.pt(n); f.t(x + dx, y + dy, n, 18, "navy", True)
    f.t(a.cx, v.pt("B")[1] + 22, "梁 k＝0.5", 18, "teald", True); f.t(v.pt("A")[0] + 14, 202, "柱 k＝1", 18, "teald", True, "l"); f.t(v.pt("D")[0] - 14, 202, "柱 k＝1", 18, "teald", True, "r"); f.dim(v.pt("A")[0], v.pt("D")[0], 300, "8 m", ext=276); f.vdim(v.pt("D")[0] + 62, v.pt("C")[1], 262, "4 m")
    v = f.frame(fr, b.cx - 4 * s, 262, s); v.members(5, "#b7c3cf"); v.supports(s=0.9); m = max(abs(q) for q in r.info["BC"]["v"]); v.defl(r, 34 / m)
    (x, y), (x2, y2) = v.pt("B"), v.pt("C"); f.moment(x, y, 26, True, None, "red"); f.moment(x2, y2, 26, False, None, "red"); f.t(x - 40, y, "B", 18, "navy", True); f.t(x2 + 40, y, "C", 18, "navy", True); f.t(x, y - 46, "時計回り", 17, "red", True); f.t(x2, y2 - 46, "反時計回り", 17, "red", True); f.t(b.cx, y + 62, "下にたわむ", 17, "orange", True); F.append(f)


def f11():
    f = Fig("kmh11_kotae", 420, "柱と梁に 0.8：0.2 で分けると、1回で答えになります。", "M図の値は kN・m。B点では、柱と梁の値がどちらも 102.4 でそろいます。")
    a, b = f.panels(["B点で分ける", "M図"], ["n", "t"]); fr, r = portal(); x, y = a.x0 + 110, 158
    f.mem((x, y), (x + 296, y), 6); f.mem((x, y), (x, 306), 6); f.rigid(x, y, 17); f.support("fix", x, 306, "b", 0.9); f.t(x - 24, y, "B", 18, b=True); f.t(x - 44, 306, "A", 18, b=True); f.t(x + 296, y + 24, "Cへ続く", 16, "slate", a="r")
    for k, (tx, c) in enumerate((("分配率 0.2", "teald"), ("固定端 −128", "navy"), ("分配 ＋25.6", "navy"), ("合計 −102.4", "red"))): f.t(x + 26 + (k // 2) * 142, y - 58 + (k % 2) * 28, tx, 18, c, True, "l")
    f.t(x + 18, y + 38, "分配率 0.8", 18, "teald", True, "l"); f.t(x + 18, y + 66, "分配 ＋102.4", 18, "red", True, "l"); f.arrow(x - 22, y + 40, x - 22, 278, "teal", 2.8, 11); f.t(x - 34, y + 74, "1/2", 18, "teal", True, "r"); f.t(x + 18, 280, "到達 ＋51.2", 18, "red", True, "l")
    s, sc = 27, 0.42; v = f.frame(fr, b.cx - 4 * s, 290, s); v.diag(r, "M", sc); v.members(5); v.supports(s=0.9)
    X, Y = v.pt("B"); X2, Y2 = v.pt("C"); f.t(X + 14, Y - 44, "102.4", 18, "red", True, "l"); f.t(X2 - 14, Y - 44, "102.4", 18, "red", True, "r"); tx, ty = v.tip(r, "BC", 4, "M", sc); f.t(tx, ty + 18, "89.6", 18, "red", True); f.t(X + 32, 274, "51.2", 18, "red", True, "l"); f.t(X2 - 32, 274, "51.2", 18, "red", True, "r"); f.t(X - 46, Y + 16, "102.4", 18, "red", True, "r"); f.t(X2 + 46, Y + 16, "102.4", 18, "red", True, "l"); F.append(f)


def iterate(n=5):
    """梁の有効剛比を使わず、BとCを同時に n 回ゆるめる。戻り値: 不つり合いの大きさ, 柱頭の値"""
    mc, mb = 1 / 1.5, 0.5 / 1.5; u = 128.0; top = 0; us, tops = [], []
    for _ in range(n): us.append(u); top += u * mc; tops.append(top); u = u * mb / 2
    return us, tops


def f12():
    us, tops = iterate(4); tops = [0] + tops[:3]; f = Fig("kmh12_shuusoku", 410, "この例では、3回の分配で正しい値の約 99.5% になります。", "門形ラーメンを、対称を使わずに解いた場合。「1回後」は、分配と到達を1回ずつ終えたときの値です。")
    a, b = f.panels(["残る不つり合い（kN・m）", "柱の上端のモーメント（kN・m）"], ["n", "t"]); yb = 288
    for p, vs, mx, hh, c in ((a, us, 128, 178, "#e8a476"), (b, tops, 102.4, 160, "#7fc4bb")):
        f.line(p.x0 + 24, yb, p.x1 - 24, yb, "navy", 2.4)
        for i, v in enumerate(vs):
            x = p.x0 + 80 + i * (p.w - 160) / 3; h = hh * v / mx; f.rect(x - 27, yb - h, 54, h, c, "orange" if p is a else "teal", 1.6)
            if p is a: f.t(x, yb - h - 15, ["128", "21.3", "3.6", "0.6"][i], 18, "orange", True)
            else: f.t(x, yb - (h / 2 if i else 15), ["0", "85.3", "99.6", "101.9"][i], 18, "navy", True)
            f.t(x, yb + 20, f"{i}回後" if i else "分配前", 17, "ink")
    f.line(b.x0 + 24, yb - 160, b.x1 - 24, yb - 160, "red", 2, "8 5"); f.t(b.cx, yb - 180, "正しい値 102.4", 18, "red", True); F.append(f)


def f13():
    f = Fig("kmh13_yoko", 410, "節点が横に動く骨組は、この手順だけでは解けません。", "門形ラーメンの場合です。破線は計算で求めた変形の形で、図ごとに倍率を変えています。", "r")
    ps = f.panels(["左右対称の荷重", "かたよった荷重", "横からの荷重"], ["t", "r", "r"]); s = 23; y0 = 236
    for i, (p, k) in enumerate(zip(ps, ("sym", "P", "H"))):
        fr, r = portal(24, k); v = f.frame(fr, p.cx - 4 * s + (4 if k == "H" else 0), y0, s); v.members(5, "#b7c3cf"); v.supports(s=0.8)
        m = max(abs(q) for q in (r.info["BC"]["v"] if k != "H" else r.info["AB"]["v"])); v.defl(r, (26 if k != "H" else 26) / m); x, y = v.pt("B")
        if k == "sym": f.udl(x, v.pt("C")[0], y - 4, 26)
        if k == "P": f.load(x + 2 * s, y - 3, 36)
        if k == "H": f.hload(x, y, 34)
        x2 = v.pt("C")[0]
        if k != "sym": f.arrow(x2 + 2, y - 26, x2 + 36, y - 26, "red", 3, 10)
        f.t(p.cx, y0 + 38, ["横に動かない", "少し横に動く", "大きく横に動く"][i], 18, ["teald", "red", "red"][i], True); f.t(p.cx, y0 + 66, "この手順だけで解ける" if i == 0 else "追加の手順がいる", 16.5, "slate")
        (f.check if k == "sym" else f.cross)(p.x0 + 20, 80)
    F.append(f)


def star(f, x, y, L, ks, ends=True, w=5):
    """節点から出る部材。ks={'l':k,...}"""
    d = dict(l=(-1, 0), r=(1, 0), t=(0, -1), b=(0, 1))
    for k, v in ks.items():
        dx, dy = d[k]; f.mem((x, y), (x + dx * L, y + dy * L), w * (1.7 if v == 2 else 1))
        if ends: f.support("fix", x + dx * L, y + dy * L, k, 0.75)
    f.rigid(x, y, 16)


def f14():
    f = Fig("kmh14_machigai", 520, "分配したあとに合計が 0 になるか、分配率の合計が 1 かを確かめます。", None)
    a, b, c = f.panels(["分配のときの符号", "ピンの端への到達", "分配率の合計"], ["n", "n", "n"]); f.line(6, 258, W - 6, 258, "line", 1.4)
    for p, bad in ((a, 1), (a, 0)):
        y = 132 if bad else 330; x = p.cx + 14; col = "red" if bad else "teald"; (f.cross if bad else f.check)(p.x0 + 20, y - 46)
        f.mem((x - 104, y), (x + 90, y), 5); f.rigid(x, y, 16); f.t(x - 56, y - 24, "＋60", 18, "navy", True); f.t(x - 56, y + 24, "＋30" if bad else "−30", 18, col, True); f.t(x + 50, y + 24, "＋30" if bad else "−30", 18, col, True)
        f.t(p.cx, y + 62, "＋60＋30＋30 ＝ 120" if bad else "＋60−30−30 ＝ 0", 18, col, True); f.t(p.cx, y + 90, "同じ符号のまま" if bad else "符号を逆にして分ける", 16.5, "slate")
    for bad in (1, 0):
        p = b; y = 132 if bad else 330; col = "red" if bad else "teald"; (f.cross if bad else f.check)(p.x0 + 20, y - 46); x0, x1 = p.x0 + 66, p.x1 - 50
        f.beam(x0, x1, y, 5); f.rigid(x0, y, 16); f.support("pin", x1, y + 3, s=0.85); f.t(x0 + 8, y - 28, "−30" if bad else "分配", 18, "navy", True); f.t(x1, y - 28, "−15" if bad else "0", 18, col, True)
        if bad: f.arrow(x0 + 36, y - 28, x1 - 28, y - 28, "red", 2.4, 10)
        else: f.t(p.cx, y - 28, "伝えない", 16.5, "teald")
        f.t(p.cx, y + 62, "ピンの端に 15 が残る" if bad else "剛比を 0.75 倍にして分配", 17.5, col, True); f.t(p.cx, y + 90, "ピンなら M は 0 のはず" if bad else "到達はさせない", 16.5, "slate")
    for bad in (1, 0):
        p = c; y = 126 if bad else 324; col = "red" if bad else "teald"; (f.cross if bad else f.check)(p.x0 + 20, y - 40); x = p.cx
        f.mem((x - 92, y), (x, y), 5); f.mem((x, y), (x + 92, y), 9); f.mem((x, y), (x, y + 44), 5); f.rigid(x, y, 16)
        f.t(x - 52, y - 24, "1/4", 18, col, True); f.t(x + 52, y - 24, "1/2", 18, col, True); f.t(x + 14, y + 32, "1/2" if bad else "1/4", 18, col, True, "l")
        f.t(p.cx, y + 68, "合計が 1.25 になっている" if bad else "1/4＋1/2＋1/4 ＝ 1", 18, col, True); f.t(p.cx, y + 96, "剛比の読み違い" if bad else "分ける前に足す", 16.5, "slate")
    F.append(f)


def cross4():
    fr = Frame().node("O", 0, 0); P = dict(l=(-4, 0), t=(0, 4), r=(4, 0), b=(0, -4)); K = dict(l=1, t=1, r=2, b=1)
    for k, (x, y) in P.items():
        fr.node(k, x, y); fr.support(k, "fix")
        if k in "lb": fr.member(k, k, "O", EI=K[k])
        else: fr.member(k, "O", k, EI=K[k])
    fr.nodal("O", m=-50); return fr, fr.solve()


def f15():
    f = Fig("kmh15_mondai", 392, "節点Oの分配率、分配モーメント、到達モーメントを求めてください。", None, "o")
    p = f.panels("4本の部材が集まる節点O", ["o"])[0]; x, y, L = 360, 196, 100; star(f, x, y, L, dict(l=1, t=1, r=2, b=1))
    f.t(x - 56, y - 22, "k＝1", 19, "teald", True); f.t(x + 58, y - 24, "k＝2", 19, "teald", True); f.t(x + 14, y - 62, "k＝1", 19, "teald", True, "l"); f.t(x + 14, y + 62, "k＝1", 19, "teald", True, "l"); f.t(x - 20, y + 22, "O", 19, "navy", True)
    f.moment(590, 160, 24, False, None, "red"); f.t(628, 160, "不つり合い −50 kN・m", 20, "red", True, "l"); f.t(628, 192, "（反時計回り）", 17, "slate", a="l"); f.t(628, 238, "4本とも、反対の端は固定", 17, "slate", a="l"); F.append(f)


def f16():
    f = Fig("kmh16_kaitou", 420, "剛比2の部材が、剛比1の部材の2倍を引き受けます。", "M図の値は kN・m。Oの側と固定端の側では、引張側が反対になります。")
    a, b = f.panels(["分配と到達", "分配・到達した分の M図"], ["n", "t"]); x, y, L = a.cx, 200, 98; star(f, x, y, L, dict(l=1, t=1, r=2, b=1))
    f.t(x - 42, y - 24, "＋10", 19, "red", True); f.t(x + 62, y - 22, "＋20", 19, "red", True); f.t(x + 14, y - 62, "＋10", 19, "red", True, "l"); f.t(x + 14, y + 50, "＋10", 19, "red", True, "l")
    f.t(x - L - 20, y, "＋5", 19, "teal", True, "r"); f.t(x + L + 20, y, "＋10", 19, "teal", True, "l"); f.t(x + 32, y - L + 2, "＋5", 19, "teal", True, "l"); f.t(x + 34, y + L - 2, "＋5", 19, "teal", True, "l"); f.t(a.x0 + 14, 92, "赤：分配", 17, "red", True, "l"); f.t(a.x0 + 14, 118, "緑：到達", 17, "teal", True, "l")
    fr, r = cross4(); v = f.frame(fr, b.cx, y, L / 4); sc = 2.3; v.diag(r, "M", sc); v.members(4); f.rigid(b.cx, y, 13)
    for n, sd in (("l", "l"), ("r", "r"), ("t", "t"), ("b", "b")): X, Y = v.pt(n); f.support("fix", X, Y, sd, 0.75)
    f.t(b.cx + 28, y + 50, "20", 18, "red", True, "l"); f.t(b.cx + L - 4, y - 38, "10", 18, "red", True); f.t(b.cx - 20, y - 38, "10", 18, "red", True, "r") ; f.t(b.cx - L + 14, y + 26, "5", 18, "red", True); f.t(b.cx + 47, y - 17, "10", 18, "red", True); f.t(b.cx - 44, y + 18, "10", 18, "red", True); f.t(b.cx - 24, y - L + 18, "5", 18, "red", True); f.t(b.cx + 26, y + L - 16, "5", 18, "red", True); F.append(f)


for fn in (f1, f2, f3, f4, f5, f6, f7, f8, f9, f10, f11, f12, f13, f14, f15, f16): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
