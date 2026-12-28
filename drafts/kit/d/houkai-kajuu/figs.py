# -*- coding: utf-8 -*-
"""崩壊荷重 — 図版。M図・荷重の値は、塑性ヒンジを1つずつ入れる増分計算の結果から描く"""
import sys, os, math, copy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from mech import Beam, Frame, val
F = []
MP, SP, HH = 120.0, 6.0, 4.0        # Mp[kN・m]、スパン[m]、階高[m]


# ───────── 計算（崩壊まで、塑性ヒンジを1つずつ増やす） ─────────
def plastic(build, cands, Mp):
    """build(hinges) は単位荷重の Frame を返す。cands=[(部材, 'i'|'j')]。戻り値 (各段階 [(荷重, できたヒンジ)], 崩壊時の結果)"""
    hinges, lam, tot, steps, last = [], 0.0, None, [], None
    while True:
        try: r = build(hinges).solve()
        except Exception: break
        if max(abs(v) for v in r.U) > 1e6: break
        if tot is None: tot = {m: [0.0] * len(I["M"]) for m, I in r.info.items()}
        best = []
        for m, e in cands:
            if (m, e) in hinges: continue
            k = 0 if e == "i" else -1; dm = r.info[m]["M"][k]; m0 = tot[m][k]
            if abs(dm) < 1e-7: continue
            best.append((((Mp if dm > 0 else -Mp) - m0) / dm, (m, e)))
        if not best: break
        d = min(b[0] for b in best); new = [h for v, h in best if v - d < 1e-3 * max(1, lam)]
        for m, I in r.info.items(): tot[m] = [a + d * b for a, b in zip(tot[m], I["M"])]
        lam += d; hinges = hinges + new; steps.append((lam, new)); last = r
    out = copy.deepcopy(last)
    for m in out.info: out.info[m]["M"] = tot[m]
    return steps, out


def beam_frame(left, right, load, L=SP):
    def build(hs):
        f = Frame().node("A", 0, 0).node("E", L / 2, 0).node("B", L, 0)
        for m, i, j in (("AE", "A", "E"), ("EB", "E", "B")): f.member(m, i, j, hinge_i=(m, "i") in hs, hinge_j=(m, "j") in hs)
        f.support("A", left).support("B", right)
        if load == "P": f.nodal("E", fy=-1)
        else: f.udl("AE", 1).udl("EB", 1)
        return f
    return build, [("AE", "i"), ("AE", "j"), ("EB", "j")]


def portal(base, H=1, V=0):
    def build(hs):
        f = Frame().node("A", 0, 0).node("C", 0, HH).node("E", SP / 2, HH).node("D", SP, HH).node("B", SP, 0)
        for m, i, j in (("AC", "A", "C"), ("CE", "C", "E"), ("ED", "E", "D"), ("DB", "D", "B")): f.member(m, i, j, hinge_i=(m, "i") in hs, hinge_j=(m, "j") in hs)
        f.support("A", base).support("B", base)
        if H: f.nodal("C", fx=H)
        if V: f.nodal("E", fy=-V)
        return f
    return build, [("AC", "i"), ("AC", "j"), ("CE", "j"), ("DB", "i"), ("DB", "j")]


SIM = plastic(*beam_frame("pin", "roller", "P"), MP); FP = plastic(*beam_frame("fix", "pin", "P"), MP); FF = plastic(*beam_frame("fix", "fix", "P"), MP)
FW = plastic(*beam_frame("fix", "fix", "w"), MP); QZ = plastic(*beam_frame("fix", "fix", "w", 8.0), 200.0)
PFIX = plastic(*portal("fix"), MP); PPIN = plastic(*portal("pin"), MP); PCMB = plastic(*portal("fix", 1, 1), MP)
Pu = lambda s: s[0][-1][0]


# ───────── 部品 ─────────
def arc(f, x, y, r, a0, a1, c="red", w=2.4):
    """画面の角度（右が0°、時計回りが＋）で円弧を描く"""
    f.curve([(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / 20)), y + r * math.sin(math.radians(a0 + (a1 - a0) * i / 20))) for i in range(21)], c, w)


def folded(f, X0, X1, y, d, left="fix", right="fix", hinges="LCR", s=0.85, w=7, dash=True):
    """中央で d(px) 下がって折れた梁。hinges に含まれる位置を赤丸（塑性ヒンジ）にする。戻り値 (中央x, 傾き[度])"""
    xc = (X0 + X1) / 2
    if dash: f.line(X0, y, X1, y, "slate", 1.5, "6 5")
    for x, k, sd in ((X0, left, "l"), (X1, right, "r")):
        if k == "fix": f.support("fix", x, y, sd, s=s)
        else: f.support(k, x, y + 3, s=s)
    f.mem((X0, y), (xc, y + d), w); f.mem((xc, y + d), (X1, y), w)
    for x, yy, k, h in ((X0, y, left, "L"), (xc, y + d, "mid", "C"), (X1, y, right, "R")):
        if h in hinges: f.phinge(x, yy)
        elif k in ("pin", "roller"): f.node(x, yy, 5.5)
    return xc, math.degrees(math.atan2(d, xc - X0))


def delta(f, xc, y, d):
    """中央のヒンジが下がった量 δ の寸法（ヒンジの高さから補助線を出す）"""
    f.line(xc + 10, y + d, xc + 66, y + d, "slate", 1.3); f.arrow(xc + 58, y, xc + 58, y + d, "slate", 1.6, 8, both=True); f.t(xc + 42, y + 17, "δ", 19, "slate", True)


def mdiag(f, res, X0, X1, y, scale, Lm=SP):
    """beam_frame の結果から M図（引張側）を描く"""
    pts = []
    for m, off in (("AE", 0), ("EB", Lm / 2)):
        I = res.info[m]; pts += [(X0 + (X1 - X0) * (off + a) / Lm, y + v * scale) for a, v in zip(I["x"], I["M"])]
    f.poly([(X0, y)] + pts + [(X1, y)], F_M, None); f.poly([(X0, y)] + pts + [(X1, y)], "none", "red", 2.6, closed=False); f.line(X0, y, X1, y, "navy", 2.8)


def fr_mech(f, ox, oy, s, th, drop=False, base="fix", hinges="ABCDE", ssz=0.85, w=6.5, sway=True):
    """門形ラーメンの崩壊形。th=回転角(rad, 誇張)。戻り値：各点の px"""
    sh = th * HH if sway else 0; dp = th * SP / 2 if drop else 0
    P = lambda x, y: (ox + s * x, oy - s * y)
    o = dict(A=P(0, 0), C=P(0, HH), D=P(SP, HH), B=P(SP, 0)); q = dict(A=P(0, 0), C=P(sh, HH), E=P(sh + SP / 2, HH - dp), D=P(sh + SP, HH), B=P(SP, 0))
    f.curve([o["A"], o["C"], o["D"], o["B"]], "slate", 1.5, "6 5")
    for n in "AB": f.support(base, q[n][0], q[n][1] + (3 if base == "pin" else 0), s=ssz)
    for a, b in ("AC", "CE", "ED", "DB"): f.mem(q[a], q[b], w)
    def along(a, b, k): L = math.hypot(b[0] - a[0], b[1] - a[1]); return (a[0] + (b[0] - a[0]) * k / L, a[1] + (b[1] - a[1]) * k / L)
    q["Ch"], q["Dh"] = along(q["C"], q["A"], 15), along(q["D"], q["B"], 15)
    q["Cb"], q["Db"] = along(q["C"], q["E"], 15), along(q["D"], q["E"], 15)
    for h in hinges.split(): f.phinge(*q[h], 7)
    if base == "pin":
        for n in "AB": f.node(*q[n], 5.5)
    return q


# ───────── 図 ─────────
def f01():
    f = Fig("hkj01_toha", 392, "塑性ヒンジが必要な数だけでき、骨組が動き出すときの荷重が「崩壊荷重」です。", "赤い丸は塑性ヒンジ。部材が曲げに耐えきれず、折れ曲がるように回り出した所です。")
    a, b = f.panels(["ヒンジが足りないうちは、まだ支えられる", "必要な数がそろうと、動き出す"], ["n", "r"]); y = 148
    X0, X1 = a.x0 + 62, a.x1 - 62; f.udl(X0 + 10, X1 - 10, y - 4, 26, "荷重 w"); f.support("fix", X0, y, "l", s=0.9); f.support("fix", X1, y, "r", s=0.9)
    b1 = Beam(6, [(0, "fix"), (6, "fix")], [("w", 0, 6, 12)]).solve(); b2 = Beam(6, [(0, "pin"), (6, "roller")], [("w", 0, 6, 2)]).solve(); vs = [p + q for p, q in zip(b1.v, b2.v)] if len(b1.v) == len(b2.v) else None; m = max(abs(v) for v in vs)
    f.curve([(X0 + (X1 - X0) * x / 6, y - v / m * 26) for x, v in zip(b1.x, vs)], "navy", 7); f.phinge(X0, y); f.phinge(X1, y)
    f.t(a.cx, 226, "ヒンジは両端の2か所だけ", 18, "navy", True); f.t(a.cx, 256, "中央がまだ曲げに耐えている", 16.5, "slate"); f.t(a.cx, 284, "→ 荷重を増やせる", 17, "teald", True)
    X0, X1 = b.x0 + 62, b.x1 - 62; f.udl(X0 + 10, X1 - 10, y - 4, 26, "崩壊荷重 w_u"); xc, _ = folded(f, X0, X1, y, 40, s=0.9); f.t(b.cx, 226, "中央にもできて、合計3か所", 18, "red", True); f.t(b.cx, 256, "3つの蝶番でつながった、動く仕掛けになる", 16.5, "slate"); f.t(b.cx, 284, "→ 荷重はもう増やせない", 17, "red", True); F.append(f)


def f02():
    f = Fig("hkj02_hinge", 402, "塑性ヒンジは、曲げモーメント M_p で抵抗しながら回り続けます。", "M_p は全塑性モーメント。断面のすべてが降伏したときの曲げモーメントです。")
    a, b, c = f.panels(["普通のピン", "塑性ヒンジ", "回転角と曲げの関係"], ["n", "r", "n"]); y = 138
    for p, red in ((a, 0), (b, 1)):
        X0, X1, d = p.x0 + 44, p.x1 - 44, 34; f.mem((X0, y), (p.cx, y + d)); f.mem((p.cx, y + d), (X1, y))
        if red:
            f.phinge(p.cx, y + d, 9); f.moment(p.cx - 48, y + d - 13, 24, cw=False, c="red", span=230, start=25); f.moment(p.cx + 48, y + d - 13, 24, cw=True, c="red", span=230, start=155); f.eq(p.cx - 48, y - 28, "M_p", 19, "red"); f.eq(p.cx + 48, y - 28, "M_p", 19, "red")
        else: f.node(p.cx, y + d, 8)
        f.t(p.cx, 222, "さびついた蝶番" if red else "油をさした蝶番", 19, "red" if red else "navy", True)
        f.t(p.cx, 254, "重いが、力をかけ続ければ回る" if red else "軽くふれるだけで回る", 16, "slate", maxw=p.w - 8); f.t(p.cx, 284, "曲げは M_p のまま" if red else "曲げは 0 のまま", 19, "red" if red else "teald", True)
    ox, oy = c.x0 + 52, 250; f.arrow(ox, oy, c.x1 - 10, oy, "slate", 2, 10); f.arrow(ox, oy, ox, 82, "slate", 2, 10); f.t(ox - 18, 92, "M", 18, "slate", True); f.t(c.x1 - 44, oy + 20, "回転角", 16, "slate"); f.t(ox - 14, oy + 14, "0", 15, "slate")
    f.line(ox, oy, c.x1 - 30, oy, "teal", 5); f.curve([(ox, oy), (ox, 142), (c.x1 - 30, 142)], "red", 4.4); f.eq(ox - 9, 142, "M_p", 19, "red", "r"); f.t(ox + 108, 122, "塑性ヒンジ", 17, "red", True); f.t(ox + 108, 232, "普通のピン", 17, "teald", True); F.append(f)


def f03():
    f = Fig("hkj03_kosuu", 372, "この3つの梁では、支えの余りが多いほど、必要な塑性ヒンジが増えます。", "赤い丸は塑性ヒンジ、白い丸は普通のピン。縦の荷重だけなので、横の反力は除いて数えています。")
    ps = f.panels(["単純梁（静定）", "一端固定・他端ピン", "両端固定梁"], ["n", "n", "n"]); y = 142
    for p, l, r, h, n, s in zip(ps, ("pin", "fix", "fix"), ("roller", "pin", "fix"), ("C", "LC", "LCR"), (1, 2, 3), ("余りの反力 0", "余りの反力 1つ", "余りの反力 2つ")):
        xc, _ = folded(f, p.x0 + 44, p.x1 - 44, y, 38, l, r, h); f.load(xc, y + 32, 48, "P"); f.t(p.cx, 232, s, 16.5, "slate"); f.t(p.cx, 266, f"塑性ヒンジ {n}つで崩壊", 19, "red", True)
    F.append(f)


def f04():
    f = Fig("hkj04_shigoto", 420, "「荷重がした仕事」と「ヒンジが吸収した仕事」を等しいとおきます。", "仕事は「力 × 動いた距離」、回転なら「モーメント × 回った角度」です。")
    a, b = f.panels(["さびついたドアを押す（上から見た図）", "崩壊した梁を、もう少しだけ動かす"], ["n", "t"])
    hx, hy, L, th = a.x0 + 92, 118, 250, 17; ex, ey = hx + L * math.cos(math.radians(th)), hy + L * math.sin(math.radians(th))
    f.rect(hx - 62, hy - 9, 54, 18, CONC, "slate", 2); f.line(hx, hy, hx + L, hy, "slate", 1.6, "7 5"); f.mem((hx, hy), (ex, ey), 9, "#8a6a3a"); f.phinge(hx, hy, 9)
    k = 0.985; px, py = hx + (ex - hx) * k, hy + (ey - hy) * k; f.load(px, py - 4, 40, None); f.t(px - 13, py - 30, "P", 19, "orange", True, "r"); arc(f, hx, hy, 108, 0, th); f.t(hx + 128, hy + 18, "θ", 19, "red", True)
    f.vdim(hx + L + 22, hy, py, "δ", "slate", 19); f.t(hx - 30, hy + 36, "壁", 16, "slate"); f.t(hx + 28, hy + 62, "抵抗 M", 18, "red", True); f.line(hx + 4, hy + 11, hx + 18, hy + 50, "red", 1.5)
    f.t(a.cx, 240, "押した仕事 ＝ さびが吸収した仕事", 17, "slate"); f.eq(a.cx, 282, "P \\times \\delta = M \\times \\theta", 24)
    X0, X1, y = b.x0 + 62, b.x1 - 62, 138; xc, al = folded(f, X0, X1, y, 48); f.load(xc, y + 42, 56, "P_u"); delta(f, xc, y, 48); arc(f, X0, y, 76, 0, al); f.t(X0 + 96, y + 13, "θ", 18, "red", True)
    f.t(b.cx, 240, "荷重の仕事 ＝ ヒンジが吸収した仕事の合計", 17, "slate", maxw=b.w - 10); f.t(b.cx, 282, "P_u × δ ＝ M_p ×（回転角の合計）", 21, "teald", True, maxw=b.w - 14); F.append(f)


def f05():
    f = Fig("hkj05_rei1", 432, "単純梁の崩壊荷重は P_u ＝ 4M_p/L。中央のヒンジは 2θ 回ります。", "左半分が θ、右半分が反対向きに θ 傾くので、折れ曲がりは θ ＋ θ ＝ 2θ です。")
    a, b = f.panels(["崩壊した形", "中央のヒンジを拡大"], ["n", "t"], [1.1, 1])
    X0, X1, y = a.x0 + 56, a.x1 - 56, 136; xc, al = folded(f, X0, X1, y, 52, "pin", "roller", "C"); f.load(xc, y + 46, 62, "P_u"); arc(f, X0, y, 78, 0, al); arc(f, X1, y, 78, 180, 180 - al); f.t(X0 + 98, y + 13, "θ", 18, "red", True); f.t(X1 - 98, y + 13, "θ", 18, "red", True); delta(f, xc, y, 52)
    f.dim(X0, xc, 228, "L/2", ext=218); f.dim(xc, X1, 228, "L/2", ext=218); f.eq(a.cx, 276, "\\delta = \\theta \\times \\frac{L}{2}", 21)
    cx, cy, R, g = b.cx, 196, 150, 24; c, s = math.cos(math.radians(g)), math.sin(math.radians(g))
    f.mem((cx - R * c, cy - R * s), (cx, cy), 10); f.mem((cx, cy), (cx + R * c, cy - R * s), 10); f.line(cx, cy, cx + 160, cy, "slate", 1.6, "6 5"); f.line(cx, cy, cx + R * c, cy + R * s, "slate", 2, "9 5")
    arc(f, cx, cy, 74, 0, g); arc(f, cx, cy, 74, 0, -g); f.t(cx + 94, cy + 18, "θ", 20, "red", True); f.t(cx + 94, cy - 18, "θ", 20, "red", True); f.phinge(cx, cy, 11)
    f.t(cx + R * c + 4, cy + R * s + 14, "左半分を延ばした線", 15.5, "slate"); f.t(cx - 94, cy - 74, "左半分", 17, "navy", True); f.t(cx + 94, cy - 74, "右半分", 17, "navy", True); f.t(cx - 90, 262, "折れ曲がりの角", 16.5, "slate"); f.t(cx - 90, 292, "θ ＋ θ ＝ 2θ", 20, "red", True); F.append(f)


def f06():
    f = Fig("hkj06_rei2", 412, "回転角の合計は、両端固定で 4θ、一端固定・他端ピンで 3θ です。", "壁は傾かないので、固定端のヒンジの回転角は、梁の傾き θ と同じになります。")
    for p, r, h, e, s, k in zip(f.panels(["両端固定", "一端固定・他端ピン"], ["n", "n"]), ("fix", "pin"), ("LCR", "LC"), ("P_u = \\frac{8M_p}{L}", "P_u = \\frac{6M_p}{L}"), ("θ ＋ 2θ ＋ θ ＝ 4θ", "θ ＋ 2θ ＝ 3θ"), (1, 0)):
        X0, X1, y = p.x0 + 62, p.x1 - 62, 132; xc, al = folded(f, X0, X1, y, 50, "fix", r, h); f.load(xc, y + 44, 56, "P_u"); arc(f, X0, y, 74, 0, al); f.t(X0 + 96, y + 13, "θ", 18, "red", True); f.t(xc, y + 78, "2θ", 19, "red", True)
        if k: arc(f, X1, y, 74, 180, 180 - al); f.t(X1 - 96, y + 13, "θ", 18, "red", True)
        else: f.t(X1 - 6, y + 50, "数えない", 15.5, "slate")
        f.t(p.cx, 246, "回転角の合計　" + s, 18, "red", True); f.eq(p.cx, 294, e, 21, "teal")
    F.append(f)


def f07():
    f = Fig("hkj07_mzu", 412, "崩壊するとき、塑性ヒンジの位置の曲げはどれも M_p ＝ 120 kN・m です。", "スパン 6 m。端でも曲げを受け持てる梁ほど、大きな荷重を支えられます。M図の単位は kN・m です。")
    for p, res, l, r in zip(f.panels(["単純梁", "一端固定・他端ピン", "両端固定"], ["n", "n", "t"]), (SIM, FP, FF), ("pin", "fix", "fix"), ("roller", "pin", "fix")):
        X0, X1, y = p.x0 + 40, p.x1 - 40, 138; f.load(p.cx, y - 3, 34, f"P_u ＝ {Pu(res):.0f} kN"); f.beam(X0, X1, y, 6)
        for x, k, sd in ((X0, l, "l"), (X1, r, "r")): f.support(k, x, y + (0 if k == "fix" else 3), sd if k == "fix" else "b", s=0.8)
        ym, sc = 236, 0.36; mdiag(f, res[1], X0, X1, ym, sc); f.phinge(p.cx, ym + 120 * sc, 6); f.t(p.cx, ym + 120 * sc + 19, "120", 17, "red", True)
        if l == "fix": f.phinge(X0, ym - 120 * sc, 6); f.t(X0 + 30, ym - 120 * sc, "120", 17, "red", True)
        if r == "fix": f.phinge(X1, ym - 120 * sc, 6); f.t(X1 - 30, ym - 120 * sc, "120", 17, "red", True)
    F.append(f)


def f08():
    w1, wu = FW[0][0][0], FW[0][1][0]
    f = Fig("hkj08_michinori", 424, "端が M_p に達してからも、荷重は 40 から約53.3 kN/m まで約1.33倍に増やせます。", "両端固定・等分布荷重。スパン 6 m、M_p ＝ 120 kN・m の場合です。")
    a, b, c = f.panels(["① 端にヒンジができる", "② 中央にもできて崩壊", "荷重とたわみの関係"], ["n", "r", "n"]); y, ym, sc = 136, 246, 0.36
    for p, w, ws, res, mid in ((a, w1, "w ＝ 40 kN/m", None, "60"), (b, wu, "w_u ＝ 約53.3 kN/m", FW[1], "120")):
        X0, X1 = p.x0 + 42, p.x1 - 42; f.udl(X0 + 10, X1 - 10, y - 3, 30 * w / wu, ws, size=17); f.beam(X0, X1, y, 6); f.support("fix", X0, y, "l", s=0.8); f.support("fix", X1, y, "r", s=0.8)
        if res is None:
            bm = Beam(6, [(0, "fix"), (6, "fix")], [("w", 0, 6, w)]).solve(); f.beam_diag(bm, X0, X1, ym, 1, "M", labels=None, name=False, scale=sc)
        else: mdiag(f, res, X0, X1, ym, sc); f.phinge(p.cx, ym + 120 * sc, 6)
        for x, s in ((X0, 1), (X1, -1)): f.phinge(x, ym - 120 * sc, 6); f.t(x + s * 30, ym - 120 * sc - 2, "120", 17, "red", True)
        f.t(p.cx, ym + float(mid) * sc + 19, mid, 17, "red", True)
    # 荷重−たわみ：①まで両端固定（wL^4/384EI）、そのあとの増分は両端ピン（5ΔwL^4/384EI）
    ox, oy, kx, ky = c.x0 + 48, 296, 5.0, 11.0; P = lambda d, w: (ox + d * kx, oy - w * ky); d1, d2 = 12, 12 + 5 * 4
    f.arrow(ox, oy, c.x1 - 4, oy, "slate", 2, 10); f.arrow(ox, oy, ox, 82, "slate", 2, 10); f.t(ox - 18, 90, "w", 18, "slate", True); f.t(c.x1 - 74, oy + 20, "中央のたわみ", 15.5, "slate")
    for (d, w), s in (((d1, 12), "40"), ((d2, 16), "53.3")): f.line(ox, P(0, w)[1], P(d, w)[0], P(d, w)[1], "slate", 1.3, "5 4"); f.t(ox - 7, P(0, w)[1], s, 15.5, "navy", True, "r")
    f.curve([P(0, 0), P(d1, 12), P(d2, 16), P(d2 + 11, 16)], "orange", 4); f.phinge(*P(d1, 12), 6); f.phinge(*P(d2, 16), 6); f.t(P(d1, 12)[0] + 12, P(0, 12)[1] + 16, "① 端にヒンジ", 16, "red", True, "l"); f.t(P(d2, 16)[0] + 6, P(0, 16)[1] - 19, "② 崩壊", 16, "red", True); F.append(f)


def f09():
    f = Fig("hkj09_mongata", 458, "柱脚が固定なら4か所、ピンなら2か所のヒンジで、横に倒れます。", "高さ 4 m、スパン 6 m、柱も梁も M_p ＝ 120 kN・m。荷重 P は柱の頭に横からかかります。")
    for p, bs, h, res, s, e in zip(f.panels(["柱脚が固定", "柱脚がピン"], ["n", "n"]), ("fix", "pin"), ("A B Ch Dh", "Ch Dh"), (PFIX, PPIN), ("θ × 4か所 ＝ 4θ", "θ × 2か所 ＝ 2θ"), (4, 2)):
        ox, oy, sc = p.x0 + 130, 254, 33; q = fr_mech(f, ox, oy, sc, 0.22, False, bs, h); f.hload(q["C"][0], q["C"][1], 44, "P_u"); sh = 0.22 * 4 * sc
        f.arrow(ox + 6 * sc, q["D"][1] - 18, ox + 6 * sc + sh, q["D"][1] - 18, "slate", 1.8, 8, both=True); f.t(ox + 6 * sc + sh / 2, q["D"][1] - 34, "δ", 18, "slate", True)
        aa = math.degrees(math.atan(0.22)); arc(f, ox, oy, 82, -90, -90 + aa); f.t(ox + 11, oy - 97, "θ", 17, "red", True)
        f.vdim(ox + 6 * sc + sh + 26, q["D"][1], oy, "4 m", size=16); f.dim(ox, ox + 6 * sc, 300, "6 m", ext=288); f.t(p.cx, 330, s, 18, "red", True); f.t(p.cx, 358, f"P_u ＝ {e} × 120 ÷ 4 ＝ {Pu(res):.0f} kN", 18, "teald", True)
    F.append(f)


def f10():
    f = Fig("hkj10_mongata_m", 412, "崩壊時の M図から柱のせん断力を求めても、同じ崩壊荷重になります。", "柱のせん断力は、柱の上下の曲げの和 ÷ 高さ。左右2本の柱を足すと荷重 P_u になります。")
    for p, res, s in zip(f.panels(["柱脚が固定（P_u ＝ 120 kN）", "柱脚がピン（P_u ＝ 60 kN）"], ["n", "n"]), (PFIX, PPIN), ("(120 ＋ 120) ÷ 4 ＝ 60 kN　→　2本で 120 kN", "120 ÷ 4 ＝ 30 kN　→　2本で 60 kN")):
        fr = res[1].frame; sc = 0.27; v = f.frame(fr, p.cx - 99, 256, 33); v.diag(res[1], "M", sc); v.members(5, hinges=False)
        for n in "AB":
            x, y = v.pt(n); fx = res is PFIX; f.support("fix" if fx else "pin", x, y + (0 if fx else 3), s=0.8)
            if not fx: f.node(x, y, 5)
        pts = [("AC", 4, "l", -1), ("DB", 0, "r", -1)] + ([("AC", 0, "r", 1), ("DB", 4, "l", 1)] if res is PFIX else [])
        for m, x, sd, sg in pts:
            X, Y = v.tip(res[1], m, x, "M", sc, sd); r = X > v.pt("A" if m == "AC" else "B")[0]; f.t(*((v.pt("C")[0] - 9, v.pt("C")[1] + 24) if (m, x) == ("AC", 4) else (X + (6 if r else -6), Y + (12 if (m, x) == ("DB", 0) else -10))), "120", 16.5, "red", True, "r" if (m, x) == ("AC", 4) or not r else "l")
        f.hload(*v.pt("C"), 44, "P_u"); f.t(p.cx, 312, s, 17, "teald", True, maxw=p.w - 8)
    F.append(f)


def f11():
    f = Fig("hkj11_kumiawase", 452, "3つの形のうち、いちばん小さい約102.9 kN が崩壊荷重です。", "横の力 P と縦の力 P が同時にかかる場合。赤い丸の横の角度は、ヒンジの回転角です。")
    ps = f.panels(["① 梁だけ壊れる", "② 横に倒れる", "③ 組み合わさる"], ["n", "n", "r"]); sc = 27
    for i, (p, dr, sw, h) in enumerate(zip(ps, (1, 0, 1), (0, 1, 1), ("Cb E Db", "A B Ch Dh", "A B E Dh"))):
        ox, oy, th = p.x0 + (64 if i == 0 else 66), 244, 0.2; q = fr_mech(f, ox, oy, sc, th, dr, "fix", h, 0.75, 6, sw); f.hload(q["C"][0], q["C"][1], 32, "P", size=17); f.load(q["E"][0], q["E"][1] - 2, 34, "P", size=17)
        lab = [("Cb", 6, 22, "θ"), ("E", 0, 21, "2θ"), ("Db", -6, 22, "θ")] if i == 0 else [("A", 24, -14, "θ"), ("B", 24, -14, "θ"), ("Ch", 18, 6, "θ"), ("Dh", 17, 4, "θ")] if i == 1 else [("A", 24, -14, "θ"), ("B", 24, -14, "θ"), ("E", 0, 21, "2θ"), ("Dh", 19, 4, "2θ")]
        for k, dx, dy, s in lab: f.t(q[k][0] + dx, q[k][1] + dy, s, 16, "red", True)
        if i == 0: f.dim(ox, q["E"][0], 276, "3 m", ext=266); f.dim(q["E"][0], ox + 6 * sc, 276, "3 m", ext=266); f.vdim(ox + 6 * sc + 31, q["D"][1], oy, "4 m", size=16)
        f.t(p.cx, 308, ("ヒンジ 4θ、荷重 P × 3θ", "ヒンジ 4θ、荷重 P × 4θ", "ヒンジ 6θ、荷重 P × 7θ")[i], 15.5, "slate", maxw=p.w - 4); f.t(p.cx, 340, ("P ＝ 160 kN", "P ＝ 120 kN", "P ＝ 約102.9 kN")[i], 20, ("navy", "navy", "red")[i], True)
    F.append(f)


def over():
    """②の形のまま P=120 kN を両方にかけたとき、つり合いを満たす M（横に倒れる形の M ＋ 単純梁の PL/4）"""
    r = copy.deepcopy(PFIX[1])
    for m in ("CE", "ED"): I = r.info[m]; I["M"] = [v + (60 * x if m == "CE" else 60 * (3 - x)) for x, v in zip(I["x"], I["M"])]
    return r


def f12():
    f = Fig("hkj12_tashikame", 418, "崩壊する形から求めた荷重は、M_p を超える所がなければ正解です。", "左は、②の形を正しいと考えて M図を描いたもの。中央が 180 kN・m になり、成り立ちません。")
    for p, r, ok in zip(f.panels(["②の形のまま（P ＝ 120 kN）", "③の形（P ＝ 約102.9 kN）"], ["r", "t"]), (over(), PCMB[1]), (0, 1)):
        sc = 0.25; v = f.frame(PFIX[1].frame, p.cx - 102, 258, 34); v.diag(r, "M", sc); v.members(5, hinges=False)
        for n in "AB": f.support("fix", *v.pt(n), s=0.8)
        T = lambda m, x, sd="r": v.tip(r, m, x, "M", sc, sd)
        X, Y = T("AC", 0); f.t(X - 6 if X < v.pt("A")[0] else X + 6, Y - 10, "120", 16.5, "red", True, "r" if X < v.pt("A")[0] else "l")
        X, Y = T("DB", 4, "l"); f.t(X - 6 if X < v.pt("B")[0] else X + 6, Y - 10, "120", 16.5, "red", True, "r" if X < v.pt("B")[0] else "l")
        X, Y = T("DB", 0); f.t(X + 6 if X > v.pt("B")[0] else X - 6, Y + 14, "120", 16.5, "red", True, "l" if X > v.pt("B")[0] else "r")
        X, Y = T("CE", 3, "l"); f.circle(X, Y, 5, "red", None); f.t(X, Y + 20, "120" if ok else "180", 18, "red", True)
        X, Y = T("AC", 4, "l"); f.hload(*v.pt("C"), 34, "P", size=17); f.load(v.pt("E")[0], v.pt("E")[1] - 3, 26, "P", size=17); f.t(v.pt("C")[0] - 10, Y + 25, "51.4" if ok else "120", 16.5, "red", True, "r")
        f.t(p.cx, 306, "どこも 120 以下 → 正しい" if ok else "中央が 120 を超える → 正しくない", 18, "teald" if ok else "red", True)
    F.append(f)


def f13():
    f = Fig("hkj13_jitsumu", 408, "梁の端に先にヒンジができると、変形が建物全体に分かれます。", "2つの階の高さが同じで、てっぺんの動きも同じなら、右のヒンジは左の2倍の角度まで回ります。")
    a, b = f.panels(["梁の端が先に降伏する", "1階の柱が先に降伏する"], ["t", "r"]); y0, H, B = 262, 78, 170
    for p, good in ((a, 1), (b, 0)):
        ox = p.cx - B / 2 - 14; d1, d2 = (17, 34) if good else (34, 34); xs = (ox, ox + B); f.curve([(xs[0], y0), (xs[0], y0 - 2 * H), (xs[1], y0 - 2 * H), (xs[1], y0)], "slate", 1.5, "6 5"); f.line(xs[0], y0 - H, xs[1], y0 - H, "slate", 1.5, "6 5")
        for x in xs: f.support("fix", x, y0, s=0.85); f.mem((x, y0), (x + d1, y0 - H), 6.5); f.mem((x + d1, y0 - H), (x + d2, y0 - 2 * H), 6.5)
        for d, y in ((d1, y0 - H), (d2, y0 - 2 * H)):
            f.mem((xs[0] + d, y), (xs[1] + d, y), 6.5); f.hload(xs[0] + d, y, 40)
            if good: f.phinge(xs[0] + d + 15, y); f.phinge(xs[1] + d - 15, y)
        for x in xs:
            f.phinge(x, y0)
            if not good: k = 15 / math.hypot(d1, H); f.phinge(x + d1 - d1 * k, y0 - H + H * k)
        f.t(p.cx, 306, "ヒンジ6か所に分かれる" if good else "1階の柱4か所に集中する", 18, "teald" if good else "red", True)
    f.t(a.x0 + 60, 134, "地震力", 16.5, "orange", True); f.t(b.x0 + 60, 134, "地震力", 16.5, "orange", True); F.append(f)


def f14():
    f = Fig("hkj14_machigai", 440, "中央の回転角、ヒンジの数、ピンの扱いの3つを最後に見直します。")
    ps = f.panels(["中央の回転角", "ヒンジの数", "ピン支点の扱い"])
    for p in ps: f.cross(p.x0 + 18, 86, 7); f.check(p.x0 + 18, 238, 9); f.line(p.x0 + 6, 216, p.x1 - 6, 216, "line", 1.3)
    for i, (p, (l, r, h1, h2)) in enumerate(zip(ps, (("pin", "roller", "C", "C"), ("fix", "fix", "C", "LCR"), ("fix", "pin", "LCR", "LC")))):
        X0, X1 = p.x0 + 56, p.x1 - 36
        for k, (y, h) in enumerate(((110, h1), (262, h2))):
            if i == 1 and k == 0:
                bm = Beam(6, [(0, "fix"), (6, "fix")], [("P", 3, 1)], hinges=[3]).solve(); m = max(abs(v) for v in bm.v); f.support("fix", X0, y, "l", s=0.7); f.support("fix", X1, y, "r", s=0.7); f.curve([(X0 + (X1 - X0) * x / 6, y - v / m * 14) for x, v in zip(bm.x, bm.v)], "navy", 6); xc = (X0 + X1) / 2; f.phinge(xc, y + 14, 6.5); f.load(xc, y + 10, 22)
            else:
                xc, _ = folded(f, X0, X1, y, 28, l, r, h, 0.7, 6)
                if i == 0: f.t(xc, y + 50, "θ" if k == 0 else "2θ", 18, "red", True)
                if i == 1: f.load(xc, y + 23, 22)
                if i == 2: f.t(X0 + 20, y + 26, "θ", 17, "red", True); f.t(xc, y + 50, "2θ", 17, "red", True); f.t(X1 + 16, y - 16, "θ" if k == 0 else "0", 17, "red" if k == 0 else "teald", True)
        f.t(p.cx, 192, ("片側の傾きだけを数える", "中央だけで計算する（動かない）", "ピンも数えて 4θ とする")[i], 15.5, "slate", maxw=p.w - 6); f.t(p.cx, 346, ("左右の傾きを足して 2θ", "3つそろって、はじめて動く", "ピンは M ＝ 0。合計は 3θ")[i], 16.5, "teald", True, maxw=p.w - 6)
    F.append(f)


def f15():
    f = Fig("hkj15_mondai", 290); f.panels("練習問題：両端固定梁の崩壊荷重 w_u を求めよう", ["o"], bottom=290); X0, X1, y = 210, 730, 168
    f.udl(X0 + 10, X1 - 10, y - 4, 38, "等分布荷重 w"); f.beam(X0, X1, y); f.support("fix", X0, y, "l"); f.support("fix", X1, y, "r"); f.t(470, 200, "M_p ＝ 200 kN・m", 19, "red", True); f.dim(X0, X1, 242, "8 m", ext=228); F.append(f)


def f16():
    f = Fig("hkj16_kaitou", 424, "崩壊荷重は w_u ＝ 50 kN/m です。", "等分布荷重の仕事は「w × 梁が下がった部分の面積（うすい橙の三角形）」で求めます。")
    a, b = f.panels(["崩壊した形", "崩壊時の M図"], ["n", "t"]); X0, X1, y = a.x0 + 62, a.x1 - 62, 146; xc = (X0 + X1) / 2
    f.poly([(X0, y), (X1, y), (xc, y + 52)], "#fbe3cf"); f.udl(X0 + 10, X1 - 10, y - 3, 26, "w_u"); xc, al = folded(f, X0, X1, y, 52); f.arrow(xc, y + 3, xc, y + 42, "slate", 1.6, 8, both=True); f.t(xc + 10, y + 18, "4θ", 17, "slate", a="l")
    arc(f, X0, y, 74, 0, al); arc(f, X1, y, 74, 180, 180 - al); f.t(X0 + 94, y + 13, "θ", 18, "red", True); f.t(X1 - 94, y + 13, "θ", 18, "red", True); f.t(xc, y + 78, "2θ", 18, "red", True)
    f.t(a.cx, 266, "荷重の仕事　w_u × (8 × 4θ ÷ 2) ＝ w_u × 16θ", 17, "orange", True, maxw=a.w - 6); f.t(a.cx, 302, "ヒンジの仕事　200 × 4θ ＝ 800θ", 17, "red", True)
    X0, X1, ym, sc = b.x0 + 62, b.x1 - 62, 178, 0.3; mdiag(f, QZ[1], X0, X1, ym, sc, 8.0)
    for x, s in ((X0, 1), (X1, -1)): f.phinge(x, ym - 60, 6.5); f.t(x + s * 34, ym - 62, "200", 17.5, "red", True)
    f.phinge(b.cx, ym + 60, 6.5); f.t(b.cx, ym + 82, "200 kN・m", 17.5, "red", True); f.t(b.cx, 302, "どこも M_p ＝ 200 を超えない", 17, "teald", True); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13, f14, f15, f16): fn()
if __name__ == "__main__":
    for n, s in dict(単純梁=SIM, 固定ピン=FP, 両端固定=FF, 等分布=FW, 練習=QZ, 門形固定=PFIX, 門形ピン=PPIN, 組合せ=PCMB).items(): print(n, [(round(l, 3), h) for l, h in s[0]])
    sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
