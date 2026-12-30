# -*- coding: utf-8 -*-
"""ひずみ — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *
from mech import Frame, Beam
F = []; E = 205000


class Fig(Fig):
    """数式の = と × の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("\\approx ", "≒").replace("×", "\\,×\\,").replace("=", "\\,=\\,").replace("≒", "\\,≒\\,"), *a, **k)



TF, PF = "#cfeae3", "#ded3ee"          # 引張（緑）・圧縮（紫）の塗り


def f01():
    f = Fig("hzm01_toha", 430, "ひずみは「もとの長さに対して、どれだけ変形したか」という割合です。", "同じ 1 mm の伸びでも、もとの長さが10倍なら、ひずみは10分の1になります。")
    p, = f.panels("2本の棒を同じ縮尺で並べる（伸びの 1 mm だけは大きく描いています）", ["n"]); x0 = 60; s = 0.7
    for y, L, tag in ((96, 100, "100 mm"), (214, 1000, "1000 mm（1 m）")):
        X = x0 + L * s; f.hatch(x0, y + 14, 52, side="l"); f.rect(x0, y, L * s, 28, STEEL, "navy", 2); f.rect(X, y, 18, 28, TF, "teal", 2.4)
        f.dim(x0, X, y + 50, tag, ext=y + 32)
    f.t(152 + 12, 110, "1 mm 伸びた", 17, "teald", True, "l"); f.t(792, 228, "1 mm 伸びた", 17, "teald", True, "l")
    f.eq(600, 112, "\\frac{1\\,mm}{100\\,mm}=\\frac{1}{100}=0.01", 23, "red"); f.t(402, 112, "ひずみ", 18, "red", True)
    f.t(402, 308, "ひずみ", 18, "red", True); f.eq(600, 308, "\\frac{1\\,mm}{1000\\,mm}=\\frac{1}{1000}=0.001", 23, "red"); F.append(f)


def f02():
    f = Fig("hzm02_koushiki", 388, "変形した量 ΔL を、もとの長さ L で割るとひずみ ε になります。", "伸びたときを＋、縮んだときを−として、向きを符号で表します。")
    a, b = f.panels(["引っ張る → 伸びる（＋）", "押す → 縮む（−）"], ["n", "n"])
    for p, d in ((a, 1), (b, -1)):
        x0, L = p.x0 + 62, 270; c = "teal" if d > 0 else "purple"; dl = 34; X = x0 + L
        f.t(x0 - 34, 96, "前", 17, "slate", True); f.rect(x0, 82, L, 28, "#f4f7fa", "slate", 1.8); f.dim(x0, X, 128, "L ＝ 1000 mm", ext=112)
        f.t(x0 - 34, 184, "後", 17, "navy", True); f.hatch(x0, 184, 50, side="l"); f.line(X, 112, X, 208, "slate", 1.3, "5 4")
        if d > 0: f.rect(x0, 170, L, 28, STEEL, "navy", 2); f.rect(X, 170, dl, 28, TF, c, 2.2); f.arrow(X + dl + 4, 184, X + dl + 52, 184, "orange", 4.4)
        else: f.rect(x0, 170, L - dl, 28, STEEL, "navy", 2); f.rect(X - dl, 170, dl, 28, "#f3eef9", c, 1.8, dash="5 4"); f.arrow(X + 40, 184, X - dl + 2, 184, "orange", 4.4)
        f.t(X + (dl / 2 if d > 0 else -dl / 2 - 24), 226, "ΔL ＝ ＋0.5 mm" if d > 0 else "ΔL ＝ −0.5 mm", 17, c, True)
        f.eq(p.cx, 270, "ε=\\frac{ΔL}{L}=\\frac{%s0.5}{1000}=%s0.0005" % (("+", "+") if d > 0 else ("−", "−")), 21, c)
    F.append(f)


def f03():
    f = Fig("hzm03_tani", 366, "1/1000 ＝ 0.001 ＝ 0.1 % ＝ 1000μ。どれも同じ大きさのひずみです。", "μ（マイクロ）は100万分の1を表します。1μ ＝ 0.000001 です。")
    f.panels("同じひずみを、3つの書き方の目盛りで読む", ["n"]); x0, L = 220, 620; X = lambda k: x0 + L * k / 4
    f.rect(X(2) - 40, 76, 80, 196, "#fdefe3", "orange", 1.8, rx=8)
    for y, nm, ls, c in ((102, "小数", ["0", "0.0005", "0.001", "0.0015", "0.002"], "navy"), (170, "％（パーセント）", ["0", "0.05", "0.1", "0.15", "0.2"], "teal"), (238, "μ（マイクロ）", ["0", "500", "1000", "1500", "2000"], "purple")):
        f.t(30, y, nm, 18, c, True, "l"); f.line(x0, y, x0 + L, y, c, 3)
        for i in range(21): f.line(x0 + L * i / 20, y, x0 + L * i / 20, y - (13 if i % 5 == 0 else 7), c, 2 if i % 5 == 0 else 1.2)
        for i, s in enumerate(ls): f.t(X(i), y + 18, s, 17.5, c, i == 2)
    F.append(f)


def frame():
    fr = Frame(); [fr.node(n, x, y) for n, x, y in (("A", 0, 0), ("B", 0, 4), ("C", 7, 4), ("D", 7, 0))]
    fr.member("AB", "A", "B", EI=1.0).member("BC", "B", "C", EI=1.0).member("CD", "D", "C", EI=1.0); fr.support("A", "fix").support("D", "fix")
    fr.udl("BC", 10); fr.nodal("B", fx=20); return fr


def f04():
    f = Fig("hzm04_kotoba", 456, "変位とたわみは動いた量〔mm〕、ひずみは変形の割合です。", "オレンジの破線は計算した変形です。実際より大きく描いています。")
    a, b = f.panels(["骨組に、横の力と床の重さがかかる", "丸の所の、梁の下側を拡大"], ["n", "t"], [1.75, 1]); fr = frame(); r = fr.solve(); v = f.frame(fr, 112, 340, 44); mag = 0.62
    v.udl("BC", 24); v.members(6, "#8fa3b8"); v.supports(); f.hload(*v.pt("B"), 56, "横の力", lpos="above", size=16); v.defl(r, mag, w=3.4)
    # 節点 C の変位（部材 BC の端から読む）
    J = r.info["BC"]; uC, vC = J["ux"][-1] * mag, J["v"][-1] * mag; C = v.pt("C"); f.line(C[0], C[1] - 46, C[0], C[1] - 8, "slate", 1.4); f.line(C[0] + uC, C[1] - 46, C[0] + uC, C[1] - 8, "slate", 1.4)
    f.arrow(C[0], C[1] - 36, C[0] + uC, C[1] - 36, "blue", 3, 10); f.circle(*C, 5, "white", "navy", 2.4); f.circle(C[0] + uC, C[1] - vC, 5, "orange", None)
    f.t(C[0] + uC + 10, C[1] - 44, "変位〔mm〕", 17.5, "blue", True, "l"); f.t(C[0] + uC + 10, C[1] - 20, "点が動いた量", 15, "slate", a="l")
    k = max(range(len(J["x"])), key=lambda i: -J["v"][i]); xm = J["x"][k]; M = v.P(xm, 4); M = (M[0] + J["ux"][k] * mag, M[1]); vm = -J["v"][k] * mag
    f.arrow(M[0] - 0, M[1] + 2, M[0], M[1] + vm - 1, "red", 3, 10); f.t(M[0] + 14, M[1] + vm + 22, "たわみ〔mm〕", 17.5, "red", True); f.t(M[0] + 14, M[1] + vm + 45, "点が荷重の向きに動いた量", 15, "slate")
    f.t(v.P(3.5, 0)[0] + 4, 322, "変形", 17.5, "#b24d0c", True); f.t(v.P(3.5, 0)[0] + 4, 345, "骨組の形が変わること（その量も）", 15, "slate")
    k2 = min(range(len(J["x"])), key=lambda i: abs(J["x"][i] - xm + 1.0)); Z = v.P(J["x"][k2], 4); Z = (Z[0] + J["ux"][k2] * mag, Z[1] - J["v"][k2] * mag); f.circle(*Z, 11, "none", "teal", 2.6); f.line(Z[0], Z[1] - 11, Z[0], Z[1] - 24, "teal", 1.8); f.t(Z[0] + 2, Z[1] - 34, "右で拡大", 15.5, "teald", True)
    x, L, d, y = b.cx - 75, 150, 34, 120
    f.t(b.cx, 86, "変形する前", 16, "slate"); f.rect(x, y - 18, L, 30, "#f4f7fa", "slate", 1.8); f.dim(x, x + L, y + 30, "L", ext=y + 14)
    f.t(b.cx, 186, "変形した後", 16, "navy"); f.rect(x, 202, L, 30, STEEL, "navy", 2); f.rect(x + L, 202, d, 30, TF, "teal", 2.4); f.dim(x, x + L, 250, "L", ext=234); f.t(x + L + d / 2, 252, "ΔL", 17, "teal", True)
    f.eq(b.cx - 0, 304, "ひずみ\\ ε=\\frac{ΔL}{L}", 23, "teal"); f.t(b.cx, 350, "割合なので、単位なし", 16.5, "teald", True); F.append(f)


def f05():
    f = Fig("hzm05_tateyoko", 420, "引っ張ると、力の向きに伸び、直角の向きには縮みます。", "ポアソン比は、縦ひずみに対する横ひずみの大きさの比です。鋼では約0.3です。")
    a, b = f.panels(["引っ張った板の変形（大きく描いています）", "鋼の板のひずみの例"], ["n", "t"], [1.25, 1])
    k = 0.36; w, h = 240, 150; w2, h2 = w * (1 + k), h * (1 - 0.3 * k); cx, cy = a.cx, 176
    f.rect(cx - w2 / 2, cy - h2 / 2, w2, h2, STEEL, "navy", 2.4); f.rect(cx - w / 2, cy - h / 2, w, h, "none", "slate", 1.8, dash="6 5")
    f.arrow(cx + w2 / 2 + 6, cy, cx + w2 / 2 + 56, cy, "orange", 5); f.arrow(cx - w2 / 2 - 6, cy, cx - w2 / 2 - 56, cy, "orange", 5)
    [(f.arrow(cx + s * w / 2, cy, cx + s * (w2 / 2 - 2), cy, "teal", 3.4, 11), f.t(cx + s * 84, cy - 1, "伸びる", 17, "teald", True)) for s in (-1, 1)]
    for s in (-1, 1): f.arrow(cx, cy + s * (h / 2 + 25), cx, cy + s * (h2 / 2 + 1), "purple", 3.4, 10); f.t(cx + 14, cy + s * (h / 2 + 18), "縮む", 17, "purple", True, "l")
    f.line(cx - 150, 300, cx - 116, 300, "slate", 1.8, "6 5"); f.t(cx - 108, 300, "もとの形", 15.5, "slate", a="l"); f.rect(cx + 24, 292, 34, 16, STEEL, "navy", 1.8); f.t(cx + 66, 300, "引っ張った後", 15.5, "slate", a="l")
    z = b.x0 + 110; q = 0.36; f.line(z, 84, z, 236, "slate", 1.8); f.t(z, 252, "0", 15.5, "slate")
    f.rect(z, 116, 600 * q, 30, TF, "teal", 2.2); f.rect(z - 180 * q, 190, 180 * q, 30, PF, "purple", 2.2); f.t(z + 10, 98, "縦ひずみ（力の向き）", 16.5, "teald", True, "l"); f.t(z + 108, 131, "＋600μ", 19, "teald", True)
    f.t(z + 10, 205, "横ひずみ（直角の向き）", 16.5, "purple", True, "l"); f.t(z - 90 * q, 205, "−180μ", 17, "purple", True); f.eq(b.cx, 298, "\\frac{180}{600}=0.3", 21); f.t(b.cx - 62, 298, "ポアソン比", 16.5, "navy", True, "r"); F.append(f)


def f06():
    f = Fig("hzm06_sendan", 428, "せん断ひずみ γ は、直角だった角がどれだけ変わったかを表します。", "上の辺がずれた量を、高さで割って求めます。ずれは大きく描いています。")
    a, b = f.panels(["四角がひし形にずれる", "高さ 3000 mm の壁が 3 mm ずれたら"], ["n", "t"])
    s = 150; x, y = a.cx - s / 2 - 16, 288; d = 42
    f.poly([(x, y), (x + d, y - s), (x + d + s, y - s), (x + s, y)], STEEL, "navy", 2.4); f.rect(x, y - s, s, s, "none", "slate", 1.8, dash="6 5")
    f.arrow(x + d + 20, y - s - 13, x + d + s - 8, y - s - 13, "orange", 4.4); f.arrow(x + s - 20, y + 13, x + 8, y + 13, "orange", 4.4)
    u = math.atan2(s, d); cu, su = math.cos(u), math.sin(u); f.arrow(x + s + 14 + 22 * cu, y - 22 * su, x + s + 14 + 136 * cu, y - 136 * su, "orange", 4.4); f.arrow(x - 14 + 136 * cu, y - 136 * su, x - 14 + 22 * cu, y - 22 * su, "orange", 4.4)
    f.t(x + d + s / 2, y - s - 36, "ずらす力", 17, "#b24d0c", True); th = 90 - math.degrees(u); angle(f, x + s, y, 104, 90, 90 - th, None, "red", 3); f.t(x + s - 16, y - 96, "γ", 24, "red", True)
    H = 176; W0 = 150; X, Y = b.cx - 118, 284; D = 36; f.poly([(X, Y), (X + D, Y - H), (X + D + W0, Y - H), (X + W0, Y)], "#eef3f8", "navy", 2.4); f.rect(X, Y - H, W0, H, "none", "slate", 1.6, dash="6 5"); f.hatch(X + W0 / 2, Y + 1, W0 + 50); angle(f, X, Y, 104, 90, 90 - math.degrees(math.atan2(D, H)), None, "red", 3); f.t(X + 38, Y - 100, "γ", 22, "red", True)
    f.arrow(X + W0, Y - H - 14, X + W0 + D, Y - H - 14, "red", 3, 9); f.t(X + W0 + D + 8, Y - H - 14, "3 mm", 18, "red", True, "l"); f.vdim(X - 22, Y - H, Y, "3000 mm", side="l", ext=X - 4)
    f.eq(b.x1 - 78, 206, "γ=\\frac{3}{3000}", 22, "red"); f.eq(b.x1 - 78, 262, "=\\frac{1}{1000}", 22, "red"); F.append(f)


def f07():
    f = Fig("hzm07_mage", 474, "曲げのひずみは、中立軸で 0、上下の縁でいちばん大きくなります。", "梁の下側が伸びる曲げの例。軸力がなく、上下対称の断面の場合です。")
    a, b = f.panels(["短い区間を取り出すと、上は縮み、下は伸びる", "断面のひずみは直線になる"], ["n", "t"], [1.12, 1]); cx = a.cx
    L, h = 230, 84; y0 = 76
    f.t(a.x0 + 34, y0 + h / 2, "前", 17, "slate", True); f.rect(cx - L / 2, y0, L, h, "#f4f7fa", "slate", 2)
    for i in range(1, 4): f.line(cx - L / 2 + L * i / 4, y0, cx - L / 2 + L * i / 4, y0 + h, "slate", 1.2)
    f.line(cx - L / 2, y0 + h / 2, cx + L / 2, y0 + h / 2, "slate", 1.6, CHAIN)
    R = 330; th = L / R; yb = 262; Cx, Cy = cx, yb - R; P = lambda t, v: (Cx + (R + v) * math.sin(t), Cy + (R + v) * math.cos(t)); T = [-th / 2 + th * i / 40 for i in range(41)]
    f.poly([P(t, -h / 2) for t in T] + [P(t, h / 2) for t in reversed(T)], STEEL, "navy", 2.2)
    for i in range(1, 4): t = -th / 2 + th * i / 4; f.line(*P(t, -h / 2), *P(t, h / 2), "slate", 1.2)
    f.curve([P(t, 0) for t in T], "slate", 1.8, CHAIN); f.curve([P(t, -h / 2) for t in T], "purple", 5); f.curve([P(t, h / 2) for t in T], "teal", 5)
    f.t(a.x0 + 34, 236, "後", 17, "navy", True); f.t(cx, yb - h / 2 - 20, "縮む", 18, "purple", True); f.t(cx, yb + h / 2 + 22, "伸びる", 18, "teald", True)
    for s in (-1, 1): q = P(s * th / 2, 0); f.moment(q[0] + s * 14, q[1] + 2, 34, s < 0, None, "orange", 4, span=170, start=(105 if s < 0 else 75))
    f.t(cx, 356, "一点鎖線：長さが変わらない所", 15.5, "slate"); f.t(cx, 379, "（中立軸を通る線）", 15.5, "slate")
    H, B = 200, 78; sx = b.x0 + 78; yc = 208; f.hsec(sx, yc, H, B, 9, 13); f.t(sx, yc - H / 2 - 18, "断面", 16, "slate"); z = b.x0 + 268; k = 0.155
    f.line(sx - 56, yc, z + 116, yc, "slate", 1.6, CHAIN); f.poly([(z, yc - H / 2), (z - 600 * k, yc - H / 2), (z, yc)], PF, "purple", 2.4); f.poly([(z, yc + H / 2), (z + 600 * k, yc + H / 2), (z, yc)], TF, "teal", 2.4); f.line(z, yc - H / 2, z, yc + H / 2, "navy", 2.4)
    for g in (0.5,):
        f.line(z, yc + H / 2 * g, z + 600 * k * g, yc + H / 2 * g, "teal", 2)
    f.t(z - 40, yc - H / 2 - 18, "−600μ（縮み）", 17, "purple", True); f.t(z + 44, yc + H / 2 + 20, "＋600μ（伸び）", 17, "teald", True); f.t(z + 600 * k * 0.5 + 9, yc + H / 4, "＋300μ", 16, "teald", True, "l")
    f.t(z + 58, yc - 16, "中立軸 0", 16.5, "navy", True); f.t(b.cx, 368, "中立軸までの距離が半分なら、ひずみも半分", 16, "slate", maxw=b.w - 8); F.append(f)


def f08():
    f = Fig("hzm08_oryokudo", 424, "弾性の範囲なら、ひずみに E を掛けると応力度がわかります。", "降伏点 235 N/mm^2 の鋼を単純にしたグラフです。降伏した後は、この式を使えません。")
    a, b = f.panels(["応力度とひずみのグラフ（鋼）", "計算してみると"], ["n", "t"], [1.35, 1]); ey = 235 / E * 1e6
    P = axes(f, a.x0 + 86, 292, 372, 180, "ひずみ ε", "応力度 σ〔N/mm^2〕", (0, 1800), (0, 260), xt=[(0, "0"), (600, "600μ"), (1000, "1000μ")], yt=[(123, "123"), (205, "205"), (235, "235")])
    for e in (600, 1000): s = E * e / 1e6; q = P(e, s); f.line(q[0], q[1], q[0], 292, "slate", 1.4, "5 4"); f.line(P(0, s)[0], q[1], q[0], q[1], "slate", 1.4, "5 4")
    f.curve([P(0, 0), P(ey, 235)], "red", 4); f.curve([P(ey, 235), P(1750, 235)], "red", 3, "8 6")
    for e in (600, 1000): f.circle(*P(e, E * e / 1e6), 6.5, "red", "white", 2)
    f.circle(*P(ey, 235), 6, "white", "red", 2.6); f.t(P(1480, 0)[0], P(0, 235)[1] + 20, "降伏", 17, "red", True); f.t(P(1080, 0)[0], P(0, 80)[1], "直線の傾き ＝ E", 18, "navy", True, "l"); f.line(P(1060, 0)[0], P(0, 80)[1], P(440, 0)[0], P(0, 88)[1], "slate", 1.4)
    f.eq(b.cx, 92, "σ=E\\times ε", 25, "navy"); f.t(b.cx, 122, "鋼の E ＝ 205,000 N/mm^2", 16.5, "slate"); f.line(b.x0 + 20, 144, b.x1 - 20, 144, "line", 1.5)
    f.t(b.cx, 166, "ひずみ → 応力度", 17, "teald", True); f.eq(b.cx, 196, "205000\\times 0.001=205\\,N/mm^2", 19.5, "teal"); f.line(b.x0 + 20, 222, b.x1 - 20, 222, "line", 1.5); f.t(b.cx, 244, "応力度 → ひずみ", 17, "teald", True); f.eq(b.cx, 288, "\\frac{123}{205000}=0.0006\\,（600μ）", 19.5, "teal"); F.append(f)


def f09():
    f = Fig("hzm09_reidai", 456, "0.6 mm の縮みから、柱にかかる力は約 260 kN とわかります。", "上から順に、ひずみ → 応力度 → 軸力。弾性の範囲で、力が柱全体に一様な場合です。")
    a, b, c = f.panels(["縮んだ柱", "柱の断面", "順番に計算する"], ["n", "n", "t"], [1, 0.9, 1.6])
    x, yt, yb = a.cx + 16, 138, 344; f.rect(x - 15, yt, 30, 14, "#f3eef9", "purple", 1.8, dash="4 3"); f.rect(x - 15, yt + 14, 30, yb - yt - 14, STEEL, "navy", 2.2); f.hatch(x, yb + 1, 90); f.load(x, yt + 18, 54, "N ＝ ？")
    f.vdim(x - 46, yt, yb, "3 m", side="l", ext=x - 18); f.line(x + 18, yt, x + 40, yt, "purple", 1.4); f.line(x + 18, yt + 14, x + 40, yt + 14, "purple", 1.4); f.t(x + 44, yt + 7, "0.6 mm", 17, "purple", True, "l"); f.t(x + 44, yt + 29, "縮んだ", 15.5, "purple", a="l")
    s = 0.68; X = b.cx - 14; f.hsec(X, 176, 200 * s, 200 * s, 8 * s, 12 * s); f.dim(X - 100 * s, X + 100 * s, 266, "200", ext=250); f.vdim(X + 100 * s + 14, 176 - 100 * s, 176 + 100 * s, "200", ext=X + 100 * s + 3); f.t(b.cx, 306, "H-200×200×8×12", 16.5, "navy", True); f.t(b.cx, 334, "断面積 A ＝ 6350 mm^2", 16, "slate")
    for i, (t, q, col) in enumerate((("① ひずみ", "ε=\\frac{0.6}{3000}=0.0002\\,（200μ）", "purple"), ("② 応力度", "σ=205000\\times 0.0002=41\\,N/mm^2", "red"), ("③ 軸力", "N=41\\times 6350=260350\\,N", "orange"))):
        y = 82 + i * 98; f.t(c.x0 + 14, y, t, 18, col, True, "l"); f.eq(c.cx + 4, y + 38, q, 19.5, col)
        if i < 2: f.arrow(c.cx + 4, y + 68, c.cx + 4, y + 90, "slate", 3, 10)
    f.t(c.cx + 4, 350, "約 260 kN", 21, "#b24d0c", True); F.append(f)


def f10():
    f = Fig("hzm10_ookisa", 398, "鋼の降伏やコンクリートのひび割れは、1 % よりずっと小さいひずみで起きます。", "コンクリートの2つは目安の値です。伸び・縮みの符号は付けず、大きさだけで比べています。")
    f.panels("材料の状態が変わるときのひずみ", ["n"]); x0 = 330; k = 480 / 0.2; ey = 235 / E * 100
    for v in (0, 0.05, 0.1, 0.15, 0.2): X = x0 + v * k; f.line(X, 74, X, 270, "line", 1.4); f.t(X, 288, "0" if not v else f"{v:g} %", 15.5, "slate")
    for y, n1, n2, v, lab, c, fl in ((96, "コンクリートがひび割れる", "引張", 0.01, "約 0.01 %（100μ）", "teal", TF), (164, "鋼が降伏し始める", "降伏点 235 N/mm^2 の場合", ey, "約 0.115 %（1150μ）", "navy", STEEL), (232, "コンクリートの強さが最大", "圧縮", 0.2, "約 0.2 %（2000μ）", "purple", PF)):
        f.t(x0 - 16, y - 11, n1, 17.5, c, True, "r"); f.t(x0 - 16, y + 13, n2, 15, "slate", a="r"); f.rect(x0, y - 17, v * k, 34, fl, c, 2.4)
        if v < 0.05: f.rect(x0 + v * k + 8, y - 14, tw(lab, 18, True) + 8, 28, "white"); f.t(x0 + v * k + 12, y, lab, 18, c, True, "l")
        else: f.t(x0 + v * k / 2, y, lab, 18, c, True)
    f.line(x0, 70, x0, 270, "navy", 2.4); F.append(f)


def gauge(f, x, y, w, h, n=6, c="orange", lw=3.4, base=True, lead=26):
    """ひずみゲージ。(x,y)=格子の左上、w×h=格子の大きさ、n=線の本数（偶数）"""
    if base: f.rect(x - 18, y - 14, w + 34, h + 28, "#fff3dc", "#b98a3a", 1.8, rx=5)
    st = h / (n - 1); pts = [(x - lead, y)]
    for i in range(n): r = i % 2 == 0; pts += [(x if r else x + w, y + st * i), (x + w if r else x, y + st * i)]
    pts.append((x - lead, y + h)); f.poly(pts, "none", c, lw, closed=False, join="miter")


def f11():
    f = Fig("hzm11_gauge", 404, "貼った所が伸び縮みすると、電気抵抗が変わることを利用します。", "電気抵抗の変化を測定器で読み取り、ひずみの値に直します。")
    a, b = f.panels(["鋼の部材に貼ったひずみゲージ", "部材が伸びると、箔も一緒に伸びる"], ["n", "t"])
    f.rect(a.x0 + 30, 108, a.w - 60, 128, STEEL, "navy", 2.2); gauge(f, a.cx - 50, 142, 120, 60, 6, lead=88); f.circle(a.cx - 138, 142, 5, "navy", None); f.circle(a.cx - 138, 202, 5, "navy", None)
    f.leader(a.cx + 90, 264, a.cx + 40, 203); f.t(a.cx + 96, 276, "折り返した金属の箔", 16.5, "#b24d0c", True); f.t(a.cx - 120, 276, "測定器へつなぐ端", 16, "slate"); f.leader(a.cx - 138, 264, a.cx - 138, 204)
    f.arrow(a.cx - 4, 90, a.cx + 88, 90, "teal", 3.4, 10, both=True); f.t(a.cx - 14, 90, "ひずみを測る向き", 16.5, "teald", True, "r")
    x = b.x0 + 82
    for y, w, h, lw, s in ((104, 190, 50, 4.2, "前"), (204, 238, 47, 3.1, "後")): f.t(b.x0 + 26, y + h / 2, s, 17, "navy" if s == "後" else "slate", True); gauge(f, x, y, w, h, 6, lw=lw, lead=30)
    f.line(x + 190, 172, x + 190, 186, "slate", 1.4); f.line(x + 238, 172, x + 238, 186, "slate", 1.4); f.arrow(x + 190, 179, x + 238, 179, "teal", 3, 9); f.t(x + 248, 179, "伸びた分", 16, "teald", True, "l"); f.t(b.cx, 290, "細く長くなり、電流が流れにくくなる", 18, "teald", True); F.append(f)


def f12():
    f = Fig("hzm12_machigai", 428, "単位は付けず、もとの長さで割り、% と μ の桁をそろえます。", "0.1 % は 1000μ です。% の数字を 10000 倍すると、μ の数字になります。")
    a, b, c = f.panels(["mm を付けてしまう", "変形後の長さで割る", "% と μ の桁を間違える"], ["r", "r", "r"], size=19)
    x, L = a.x0 + 46, 180; f.rect(x, 82, L, 24, STEEL, "navy", 2); f.rect(x + L, 82, 22, 24, TF, "teal", 2.2); f.dim(x, x + L, 126, "2000 mm", ext=108); f.t(x + L + 14, 128, "1 mm", 16, "teald", True, "l", maxw=60); f.hatch(x, 94, 44, side="l")
    x = b.x0 + 46; f.rect(x, 82, L, 24, STEEL, "navy", 2); f.rect(x + L, 82, 22, 24, TF, "teal", 2.2); f.hatch(x, 94, 44, side="l"); f.dim(x, x + L, 126, "前 100 mm", ext=108); f.dim(x, x + L + 22, 152, "後 101 mm", ext=108, c="red")
    x = c.x0 + 30; w = c.w - 72; f.line(x, 96, x + w, 96, "navy", 3)
    for i in range(11): f.line(x + w * i / 10, 96, x + w * i / 10, 96 - (13 if i % 10 == 0 else 7), "navy", 1.8)
    for i, (u, v) in enumerate((("0 %", "0μ"), ("0.1 %", "1000μ"))): f.t(x + w * i, 114, u, 16, "teald", True); f.t(x + w * i, 140, v, 16, "purple", True)
    rows = ((a, "ε ＝ 0.0005 mm", "ε ＝ 0.0005（500μ）"), (b, None, None), (c, "0.1 % ＝ 100μ", "0.1 % ＝ 1000μ"))
    for p, ng, ok in rows:
        f.rect(p.x0 + 6, 182, p.w - 12, 62, "#fdf1ee", None); f.rect(p.x0 + 6, 256, p.w - 12, 66, "#e9f6f2", None); f.cross(p.x0 + 32, 213, 8); f.check(p.x0 + 32, 289, 10)
        if ng: f.t(p.x0 + 56, 213, ng, 19, "red", True, "l"); f.t(p.x0 + 56, 289, ok, 19, "teald", True, "l", maxw=p.w - 70)
    f.eq(b.x0 + 60, 213, "ε=\\frac{1}{101}", 20, "red", a="l"); f.eq(b.x0 + 60, 289, "ε=\\frac{1}{100}=0.01", 20, "teal", a="l"); F.append(f)


def f13():
    f = Fig("hzm13_mondai", 268); f.panels("練習問題：ひずみと応力度を求めよう", ["o"], bottom=268); x, L, y = 170, 520, 118
    f.hatch(x, y + 16, 66, side="l"); f.rect(x, y, L, 32, STEEL, "navy", 2.4); f.rect(x + L, y, 26, 32, TF, "teal", 2.4); f.arrow(x + L + 34, y + 16, x + L + 94, y + 16, "orange", 5); f.t(x + L + 102, y + 16, "引く力", 17, "#b24d0c", True, "l")
    f.dim(x, x + L, y + 62, "もとの長さ 2 m", ext=y + 36); f.t(x + L + 13, y - 20, "1 mm 伸びた", 18, "teald", True); f.t(470, 226, "（1）ひずみは？　　（2）材料が鋼なら、応力度は？", 19, "navy", True); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
