# -*- coding: utf-8 -*-
"""ばね定数 — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *
from mech import Beam, Frame
F = []; E = 205000; OR = "#b24d0c"; WARM = "#fbe3d2"
I1, I2 = 1.84e7, 7.21e7                                   # H-200×100×5.5×8、H-300×150×6.5×9 の断面二次モーメント〔mm4〕


class Fig(Fig):
    """数式の = と × の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("×", "\\,×\\,").replace("=", "\\,=\\,"), *a, **k)


def hang(f, x, y0, L, c="slate", w=3.2, n=7, amp=13): spring(f, x, y0, x, y0 + L, n, amp, c, w)      # 天井から下げたばね


# ───── モデル（図と check.py で共用） ─────
def cantilever(P=10): return Beam(2, [(0, "fix")], [("P", 2, P, "10 kN")], EI=E * I1 / 1e9).solve()             # 単位 kN, m（EI は kN・m2）
def simple(P=10): return Beam(6, [(0, "pin"), (6, "roller")], [("P", 3, P, "10 kN")], EI=E * I2 / 1e9).solve()
def fixed(P=10): return Beam(6, [(0, "fix"), (6, "fix")], [("P", 3, P, "10 kN")], EI=E * I2 / 1e9).solve()


def floor1():
    """1層：硬い床でつながった3本の柱"""
    fr = Frame(); [fr.node(f"b{i}", 3 * i, 0).node(f"t{i}", 3 * i, 4).support(f"b{i}", "fix") for i in range(3)]
    for i, k in enumerate((1, 2, 1)): fr.member(f"c{i}", f"b{i}", f"t{i}", EI=k)
    fr.member("g0", "t0", "t1", EI=1e5).member("g1", "t1", "t2", EI=1e5); fr.nodal("t0", fx=1); return fr


def floor2():
    """2層：屋根だけを横に押す"""
    fr = Frame(); [fr.node(f"{'LR'[i]}{j}", 3.4 * i, 3 * j) for i in range(2) for j in range(3)]; fr.support("L0", "fix").support("R0", "fix")
    for s in "LR": fr.member(s + "a", s + "0", s + "1", EI=1).member(s + "b", s + "1", s + "2", EI=1)
    for j in (1, 2): fr.member(f"g{j}", f"L{j}", f"R{j}", EI=1e5)
    fr.nodal("L2", fx=1); return fr


# ───── 図 ─────
def f01():
    f = Fig("bnt01_toha", 436, "ばね定数は、ばねを 1 mm 伸び縮みさせるのに必要な力です。", "このばねは 1000 N ÷ 5 mm ＝ 200 N/mm。伸びは大きく描いています。")
    a, b = f.panels(["1 kN で 5 mm 伸びるばね", "1 mm あたりの力に直す"], ["n", "t"], [1.12, 1]); y0, L = 88, 122; xa, xb = a.x0 + 122, a.x0 + 286; yn, ye = y0 + L, y0 + L + 55
    f.hatch((xa + xb) / 2, y0, 300, side="t"); hang(f, xa, y0, L); hang(f, xb, y0, L + 55, "teal", 3.6); weight(f, xb, ye + 48, "1 kN", 76, 48, size=18); f.line(xa - 26, yn, xb + 104, yn, "slate", 1.5, "6 5"); f.line(xb + 34, ye, xb + 104, ye, "slate", 1.5, "6 5")
    f.vdim(xb + 88, yn, ye, "5 mm 伸びた", c="teal", size=17); f.t(xa, yn + 22, "力をかける前", 16.5, "slate"); f.t(xb - 52, ye + 26, "かけた後", 16.5, "teald", True, "r"); f.t(xb + 48, ye + 28, "1000 N", 17, OR, True, "l")
    x, w, h, y = b.x0 + 34, 150, 44, 88
    for i in range(5): f.rect(x, y + h * i, w, h, "#e0f1eb" if i % 2 == 0 else "#f0f8f5", "teal", 1.8); f.t(x + w / 2, y + h * i + h / 2, "1 mm に 200 N", 17, "teald", True)
    f.vdim(x + w + 18, y, y + 5 * h, "", size=16); f.t(x + w + 32, y + 2.5 * h - 72, "合わせて", 16.5, "slate", a="l"); f.t(x + w + 32, y + 2.5 * h - 46, "5 mm で 1000 N", 17.5, "navy", True, "l"); f.eq(x + w + 32, y + 2.5 * h + 26, "\\frac{1000\\,N}{5\\,mm}", 23, "teal", a="l"); f.t(x + w + 32, y + 2.5 * h + 82, "＝ 200 N/mm", 20, "teald", True, "l"); F.append(f)


def f02():
    f = Fig("bnt02_hooke", 446, "力と伸びのグラフでは、直線の傾きがばね定数です。", "傾きが急なほど、硬いばねです。力を除くと元に戻る範囲（弾性の範囲）で成り立ちます。")
    a, b = f.panels(["力と伸びのグラフ（F ＝ kx）", "同じ 1000 N をかけると"], ["t", "n"], [1.3, 1]); P = axes(f, a.x0 + 84, 300, 372, 188, "", "力 F〔N〕", (0, 6.8), (0, 1300), xt=[(0, "0"), (2, "2"), (5, "5")], yt=[(1000, "1000")])
    f.line(*P(0, 1000), *P(5, 1000), "slate", 1.4, "5 4"); [f.line(*P(x, 1000), *P(x, 0), "slate", 1.4, "5 4") for x in (2, 5)]; f.curve([P(0, 0), P(6.2, 1240)], "blue", 4); f.curve([P(0, 0), P(2.48, 1240)], "teal", 4)
    p, q, r = P(2.6, 520), P(3.6, 520), P(3.6, 720); f.poly([p, q, r], "#d9e8f5", "blue", 1.8); f.t((p[0] + q[0]) / 2 + 4, p[1] + 15, "1 mm", 16, "blue", True); f.t(q[0] + 8, (q[1] + r[1]) / 2 + 4, "200 N", 16, "blue", True, "l"); [f.circle(*P(x, 1000), 6, c, "white", 2) for x, c in ((2, "teal"), (5, "blue"))]
    f.t(P(2.62, 0)[0], P(0, 1240)[1], "硬いばね 500 N/mm", 17, "teald", True, "l"); f.t(P(5.2, 0)[0], P(0, 700)[1], "軟らかいばね", 17, "blue", True, "l"); f.t(P(5.2, 0)[0], P(0, 700)[1] + 25, "200 N/mm", 17, "blue", True, "l"); f.t(P(3.4, 0)[0], 340, "伸び x〔mm〕", 16.5, "slate", True)
    y0, L, s = 88, 116, 11; f.hatch(b.cx, y0, 300, side="t"); yn = y0 + L; f.line(b.cx - 150, yn, b.cx + 150, yn, "slate", 1.5, "6 5")
    for x, k, c, w, tc in ((b.cx - 82, 200, "blue", 3, "blue"), (b.cx + 74, 500, "teal", 4.6, "teald")): e = 1000 / k * s; hang(f, x, y0, L + e, c, w); weight(f, x, yn + e + 44, "1000 N", 84, 44, size=16.5); f.vdim(x + 50, yn, yn + e, f"{1000 / k:g} mm", c=c, size=17); f.t(x, 330, f"{k} N/mm", 18, tc, True)
    F.append(f)


def f03():
    f = Fig("bnt03_tani", 400, "200 N/mm と 200 kN/m は、同じばね定数です。", "長さも力も1000倍になるので、割った値は変わりません。三角形は縮尺どおりではありません。")
    a, b = f.panels(["1 mm 伸ばすのに 200 N", "1 m 伸ばすのに 200 kN（計算の上で）"], ["n", "t"], [1, 1.45]); g = 0.8; al = math.degrees(math.atan(g))
    for p, x, y, w, lx, ly, c, tc in ((a, a.x0 + 92, 236, 118, "1 mm", "200 N", "blue", "blue"), (b, b.x0 + 96, 276, 238, "1 m（1000倍）", "200 kN（1000倍）", "teal", "teald")):
        f.poly([(x, y), (x + w, y), (x + w, y - g * w)], "#d9e8f5" if c == "blue" else "#d8efe9", None); f.line(x, y, x + w, y, "slate", 2); f.line(x + w, y, x + w, y - g * w, "slate", 2); f.line(x, y, x + w, y - g * w, c, 4.4, cap="round"); angle(f, x, y, 34 if c == "blue" else 48, 0, al, None, "red", 2.6)
        f.t(x + w / 2, y + 20, lx, 17.5, "slate", True); f.t(x + w + 10, y - g * w / 2, ly, 17.5, OR, True, "l")
    f.t(a.x0 + 92 + 40, 122, "傾き 200 N/mm", 18, "blue", True); f.t(b.x0 + 96 + 66, 106, "傾き 200 kN/m", 18, "teald", True); f.t(a.cx, 290, "赤い印の角度は、左右で同じ", 16, "red", True); F.append(f)


def f04():
    f = Fig("bnt04_heiretsu", 474, "並列では、同じだけ伸びて、力を分け合います。ばね定数は足し算です。", "10 kN を 4 kN と 6 kN（ばね定数の比 2：3）で分けます。棒が傾かない位置に力をかけます。")
    a, b = f.panels(["2本をいっしょに伸ばす", "1本に置き換えると"], ["n", "t"], [1.5, 1]); y0, L, e = 88, 130, 20 * 1.1; xl, xr = a.x0 + 178, a.x0 + 378; yn, ye = y0 + L, y0 + L + e; xp = xl + 0.6 * (xr - xl)
    f.hatch((xl + xr) / 2, y0, 280, side="t"); f.line(xl - 58, yn, xr + 84, yn, "slate", 1.5, "6 5"); hang(f, xl, y0, L + e, "blue", 3); hang(f, xr, y0, L + e, "teal", 4.2); f.line(xl - 26, ye + 5, xr + 26, ye + 5, "navy", 10); f.arrow(xp, ye + 12, xp, ye + 72, "orange", 5, 14); f.t(xp, ye + 90, "10 kN", 19, OR, True)
    f.t(xl - 28, 132, "200 N/mm", 18, "blue", True, "r"); f.t(xl - 28, 160, "4 kN", 21, "blue", True, "r"); f.t(xr + 28, 132, "300 N/mm", 18, "teald", True, "l"); f.t(xr + 28, 160, "6 kN", 21, "teald", True, "l"); f.vdim(xr + 66, yn, ye, "20 mm", c="navy", size=17); f.t(a.cx, 366, "どちらの伸びも 20 mm", 19, "navy", True)
    x = b.cx - 10; f.hatch(x, y0, 130, side="t"); f.line(x - 50, yn, x + 72, yn, "slate", 1.5, "6 5"); hang(f, x, y0, L + e, "navy", 5.2, amp=15); f.line(x - 24, ye + 5, x + 24, ye + 5, "navy", 10); f.arrow(x, ye + 12, x, ye + 72, "orange", 5, 14); f.t(x, ye + 90, "10 kN", 19, OR, True); f.vdim(x + 54, yn, ye, "20 mm", c="navy", size=17); f.t(x + 28, 146, "500 N/mm", 18, "navy", True, "l"); f.t(b.cx, 366, "200 ＋ 300 ＝ 500 N/mm", 19, "teald", True); F.append(f)


def f05():
    f = Fig("bnt05_chokuretsu", 506, "直列では、同じ力がかかり、伸びを足します。全体は、どちらのばねよりも軟らかくなります。", "1/200 ＋ 1/300 ＝ 1/120 なので、全体のばね定数は 120 N/mm です。")
    a, b, c = f.panels(["かける前", "10 kN をかけた後", "1本に置き換えると"], ["n", "n", "t"], [0.78, 1.45, 1]); y0, L, s = 88, 80, 1.1; e1, e2 = 50 * s, 100 / 3 * s; y1, y2 = y0 + L, y0 + 2 * L; z1, z2 = y1 + e1, y2 + e1 + e2
    def two(x, p, q): hang(f, x, y0, p - y0, "blue", 3, 6); hang(f, x, p, q - p, "teal", 4.2, 6); f.circle(x, p, 5, "white", "navy", 2.4); f.circle(x, q, 5, "white", "navy", 2.4)
    x = a.x0 + 72; f.hatch(x, y0, 100, side="t"); two(x, y1, y2); f.t(x + 24, (y0 + y1) / 2, "200 N/mm", 17, "blue", True, "l"); f.t(x + 24, (y1 + y2) / 2, "300 N/mm", 17, "teald", True, "l")
    x = b.x0 + 184; f.hatch(x, y0, 130, side="t"); two(x, z1, z2); f.arrow(x, z2 + 6, x, z2 + 56, "orange", 5, 14); f.t(x, z2 + 72, "10 kN", 19, OR, True)
    f.line(x + 14, y1, x + 104, y1, "slate", 1.5, "6 5"); f.line(x + 10, z1, x + 104, z1, "slate", 1.5, "6 5"); f.vdim(x + 74, y1, z1, "50 mm", c="blue", size=17)
    f.t(x - 26, (y0 + z1) / 2 - 12, "上のばね", 16.5, "blue", True, "r"); f.t(x - 26, (y0 + z1) / 2 + 13, "50 mm 伸びる", 16.5, "blue", True, "r"); f.t(x - 26, (z1 + z2) / 2 - 12, "下のばね", 16.5, "teald", True, "r"); f.t(x - 26, (z1 + z2) / 2 + 13, "約 33.3 mm 伸びる", 16.5, "teald", True, "r")
    f.line(x + 10, z2, x + 104, z2, "slate", 1.5, "6 5"); f.vdim(x + 74, y2, z2, "合計 約 83.3 mm", c="navy", size=17); f.line(x + 24, y2, x + 104, y2, "slate", 1.5, "6 5")
    x = c.cx - 26; f.hatch(x, y0, 120, side="t"); hang(f, x, y0, z2 - y0, "navy", 2.6, 10); f.circle(x, z2, 5, "white", "navy", 2.4); f.arrow(x, z2 + 6, x, z2 + 56, "orange", 5, 14); f.t(x, z2 + 72, "10 kN", 19, OR, True); f.line(x + 24, y2, x + 74, y2, "slate", 1.5, "6 5"); f.line(x + 10, z2, x + 74, z2, "slate", 1.5, "6 5"); f.vdim(x + 56, y2, z2, "約 83.3 mm", c="navy", size=17); f.t(x + 26, 150, "120 N/mm", 18, "navy", True, "l"); F.append(f)


def f06():
    f = Fig("bnt06_miwake", 474, "見た目の並びではなく、「動く量が同じか、力が同じか」で見分けます。", "どちらも、200 と 300 N/mm のばねに 10 kN をかけた場合です。")
    a, b = f.panels(["ばねの間に力をかける", "ばねの端に力をかける"], ["n", "n"]); s, y1, y2, W, H = 1.15, 128, 226, 54, 50
    def mass(x, y, on): f.rect(x - W / 2, y - H / 2, W, H, WARM if on else "#f4f7fa", "orange" if on else "slate", 2.2); f.t(x, y, "物", 17, OR if on else "slate", True)
    xl, xr, d = a.x0 + 24, a.x1 - 24, 20 * s; xc = a.cx
    for y, dx, on in ((y1, 0, 0), (y2, d, 1)): f.hatch(xl, y, 62, side="l"); f.hatch(xr, y, 62, side="r"); spring(f, xl, y, xc + dx - W / 2, y, 8, 12, "teal" if on else "slate", 3); spring(f, xc + dx + W / 2, y, xr, y, 8, 12, "purple" if on else "slate", 4.2); mass(xc + dx, y, on)
    f.t((xl + xc - W / 2) / 2, y1 - 28, "200 N/mm", 17, "slate", True); f.t((xr + xc + W / 2) / 2, y1 - 28, "300 N/mm", 17, "slate", True); f.arrow(xc + d - 24, y2 - 40, xc + d + 36, y2 - 40, "orange", 5, 14); f.t(xc + d + 44, y2 - 41, "10 kN", 18, OR, True, "l")
    f.t((xl + xc) / 2 - 8, y2 + 36, "20 mm 伸びる", 17.5, "teald", True); f.t((xl + xc) / 2 - 8, y2 + 62, "4 kN で引き戻す", 16.5, "teald"); f.t((xr + xc) / 2 + 18, y2 + 36, "20 mm 縮む", 17.5, "purple", True); f.t((xr + xc) / 2 + 18, y2 + 62, "6 kN で押し戻す", 16.5, "purple"); f.t(a.cx, 352, "動く量が同じ → 並列（500 N/mm）", 19, "navy", True)
    x0, L = b.x0 + 24, 100; e1, e2 = 50 * s, 100 / 3 * s
    for y, u, v, on in ((y1, 0, 0, 0), (y2, e1, e2, 1)): f.hatch(x0, y, 62, side="l"); xj = x0 + L + u; xm = xj + L + v; spring(f, x0, y, xj, y, 6, 12, "teal" if on else "slate", 3); spring(f, xj, y, xm, y, 6, 12, "teal" if on else "slate", 4.2); f.circle(xj, y, 5, "white", "navy", 2.4); mass(xm + W / 2, y, on)
    f.t(x0 + L / 2, y1 - 28, "200 N/mm", 17, "slate", True); f.t(x0 + 1.5 * L, y1 - 28, "300 N/mm", 17, "slate", True); f.arrow(xm + W + 4, y2, xm + W + 50, y2, "orange", 5, 14); f.t(xm + W + 20, y2 - 41, "10 kN", 18, OR, True)
    f.t(x0 + (L + e1) / 2 - 4, y2 + 36, "50 mm 伸びる", 17.5, "teald", True); f.t(x0 + (L + e1) / 2 - 4, y2 + 62, "力は 10 kN", 16.5, "teald"); f.t(xj + (L + e2) / 2 + 8, y2 + 36, "約 33.3 mm 伸びる", 17.5, "teald", True); f.t(xj + (L + e2) / 2 + 8, y2 + 62, "力は 10 kN", 16.5, "teald"); f.t(b.cx, 352, "力が同じ → 直列（120 N/mm）", 19, "navy", True); F.append(f)


def f07():
    f = Fig("bnt07_tatemono", 446, "建物も、柱・階・地盤を、ばねに置き換えて考えられます。", "床が硬い場合です。直列と見るのは、屋根だけを押すように、各階の力が同じときです。")
    a, b, c = f.panels(["同じ階の柱 → 並列", "重なる階 → 直列", "地盤と杭"], ["n", "n", "n"]); base = 292
    fr = floor1(); r = fr.solve(); u = r.info["c0"]; top = abs(u["v"][-1]); v = f.frame(fr, a.x0 + 74, base, 30); v.members(6, "#8fa3b8", hinges=False); v.supports(); mg = 30 / top; v.defl(r, mg, w=3.4); f.hload(*v.pt("t0"), 46, "押す力", lpos="above", size=16.5)
    for i in range(3): x, y = v.pt(f"t{i}"); f.arrow(x, y - 17, x + 30, y - 17, "blue", 3, 9)
    f.t(v.P(3, 4)[0] + 20, base - 158, "どの柱も同じ量だけ動く", 16.5, "blue", True); f.t(a.cx, 334, "ばね定数を足せる", 18, "navy", True)
    fr = floor2(); r = fr.solve(); v = f.frame(fr, b.x0 + 72, base, 29.5); d1, d2 = r.info["La"]["v"][-1], r.info["Lb"]["v"][-1]; mg = 50 / abs(d2); v.members(6, "#8fa3b8", hinges=False); v.supports(); v.defl(r, mg, w=3.4); f.hload(*v.pt("L2"), 44, "押す力", lpos="above", size=16.5)
    X = v.P(3.4, 0)[0]; u1, u2 = abs(d1) * mg, abs(d2) * mg; y1, y2 = v.P(0, 3)[1], v.P(0, 6)[1]; [f.arrow(X, y - 16, X + u1, y - 16, "blue", 3, 9) for y in (y1, y2)]; f.arrow(X + u1, y2 - 16, X + u2, y2 - 16, "teal", 3, 9); f.t(X + u1 + 8, y1 - 16, "1階の分", 16, "blue", True, "l"); f.t(X + u1 + 4, y2 - 34, "1階の分", 16, "blue", True, "r"); f.t(X + u1 + 10, y2 - 34, "＋2階の分", 16, "teald", True, "l"); f.t(b.cx, 334, "動く量を足す", 18, "navy", True)
    x, g = c.cx - 26, 122; f.rect(c.x0 + 6, g, c.w - 12, 170, SOIL); f.line(c.x0 + 6, g, c.x1 - 6, g, "slate", 2.4); f.rect(x - 11, g - 18, 22, 176, CONC, "navy", 2.2); [spring(f, x + 12, y, x + 92, y, 5, 8, "blue", 2.6) for y in (146, 180, 214, 248, 276)]; f.hatch(x + 92, 211, 154, side="r"); f.hload(x - 12, g - 8, 50, "押す力", lpos="above", size=16.5); f.t(x - 22, 200, "杭", 18, "navy", True, "r"); f.t(x + 60, g - 18, "地盤のばね", 16.5, "blue", True); f.t(c.cx, 334, "地盤が杭を支える", 18, "navy", True); F.append(f)


def f08():
    f = Fig("bnt08_bou", 440, "棒のばね定数は EA/L です。短いほど、太いほど硬くなります。", "E は鋼のヤング係数 205,000 N/mm^2、A は断面積、L は棒の長さです。")
    a, b = f.panels(["平鋼を引っ張る（長さ 3 m）", "長さと断面積を変えると"], ["n", "t"], [1.2, 1]); x, L, y = a.x0 + 52, 280, 96; f.hatch(x, y + 14, 56, side="l"); f.rect(x, y, L, 28, STEEL, "navy", 2.4); f.arrow(x + L + 5, y + 14, x + L + 62, y + 14, "orange", 5, 14); f.t(x + L + 34, y - 10, "引く力", 17, OR, True); f.dim(x, x + L, y + 50, "L ＝ 3000 mm", ext=y + 32)
    f.hatch(x, 196, 56, side="l"); spring(f, x, 196, x + L, 196, 14, 12, "teal", 4); f.arrow(x + L + 5, 196, x + L + 62, 196, "orange", 5, 14); f.t(x + L / 2, 228, "ばねに置き換える", 16.5, "teald", True); X, Y = a.x0 + 88, 284; f.rect(X - 46, Y - 5, 92, 9, STEEL, "navy", 1.8); f.t(X, Y - 22, "断面 100 × 9 mm", 16, "slate"); f.t(X, Y + 23, "A ＝ 900 mm^2", 16.5, "navy", True)
    f.t(a.x0 + 194, Y - 4, "k ＝", 19, "teald", True, "r"); f.eq(a.x0 + 194, Y - 4, "\\frac{205000×900}{3000}", 20, "teal", a="l"); f.t(a.x0 + 334, Y - 16, "＝ 61500 N/mm", 18, "teald", True, "l"); f.t(a.x0 + 334, Y + 12, "＝ 61.5 kN/mm", 18, "teald", True, "l")
    x, u = b.x0 + 30, 66
    for i, (l, h, t1, k) in enumerate(((3, 14, "長さ 3 m（もとの棒）", "61.5"), (1.5, 14, "長さを半分", "123"), (3, 28, "断面積を2倍", "123"))):
        y = 118 + i * 82; f.hatch(x, y, 44, side="l"); f.rect(x, y - h / 2, l * u, h, STEEL if i == 0 else "#d8efe9", "navy" if i == 0 else "teal", 2.2); f.t(x + 4, y - 32, t1, 16.5, "navy" if i == 0 else "teald", True, "l"); f.t(x + 3 * u + 22, y, k + " kN/mm", 19, "navy" if i == 0 else "teald", True, "l")
        if i: f.t(x + 3 * u + 22, y + 24, "2倍", 16.5, "teald", True, "l")
    F.append(f)


def f09():
    f = Fig("bnt09_hari", 480, "梁のばね定数は「力 P ÷ たわみ δ」です。支え方で大きく変わります。", "10 kN をかけたときのたわみを、3つとも同じ倍率で描いています。")
    ps = f.panels(["片持ち梁（先端に力）", "単純梁（中央に力）", "両端固定梁（中央に力）"], ["n", "n", "t"], [1, 1.22, 1.22], size=20); s = 6.0; m = 39
    for p, bm, L, q, k, dl, sec in ((ps[0], cantilever(), 2, "k=\\frac{3EI}{L^3}", "約 1.41 kN/mm", "約 7.1 mm", "H-200×100×5.5×8"), (ps[1], simple(), 6, "k=\\frac{48EI}{L^3}", "約 3.28 kN/mm", "約 3.0 mm", "H-300×150×6.5×9"), (ps[2], fixed(), 6, "k=\\frac{192EI}{L^3}", "約 13.1 kN/mm", "約 0.76 mm", "中央と同じ梁")):
        x0, x1, y = p.cx - L * m / 2 - (22 if L == 2 else 0), p.cx + L * m / 2 - (22 if L == 2 else 0), 162; f.beam_load(bm, x0, x1, y, P_len=44, w=6); d = max(-t for t in bm.v) * 1000; f.beam_defl(bm, x0, x1, y, d * s, w=3.2); X = x1 if L == 2 else p.cx
        if L == 2: f.vdim(X + 16, y, y + d * s, dl, c="orange", size=16.5)
        else: f.t(X, y + d * s + 21, dl, 16.5, OR, True)
        f.t(p.cx, 240, f"L ＝ {L} m", 16.5, "slate"); f.t(p.cx, 263, sec, 16, "slate"); f.eq(p.cx, 310, q, 25, "navy"); f.t(p.cx, 366, k, 21, "teald", True)
    F.append(f)


def f10():
    f = Fig("bnt10_shuki", 446, "質量が同じなら、ばねが硬いほど速く揺れ、固有周期は短くなります。", "質量 20 t の場合です。ばね定数が4倍になると、固有周期は半分になります。揺れが弱まる働きは省いています。")
    a, b = f.panels(["質量とばねのモデル", "1往復にかかる時間を比べる"], ["n", "t"], [0.8, 1.5]); x, y0, L, d = a.cx, 312, 150, 46; f.hatch(x, y0, 110)
    sh = lambda s: [(x + s * d * (3 * (t / 40) ** 2 - (t / 40) ** 3) / 2, y0 - L * t / 40) for t in range(41)]
    for s in (-1, 1): f.curve(sh(s), "#8fa3b8", 2.6, "8 6"); f.rect(x + s * d - 34, y0 - L - 25, 68, 50, "none", "#8fa3b8", 2, dash="6 5")
    f.line(x, y0, x, y0 - L, "navy", 7); f.rect(x - 34, y0 - L - 25, 68, 50, WARM, "navy", 2.6); f.t(x, y0 - L, "20 t", 19, "navy", True); f.arrow(x - 62, 98, x + 62, 98, "blue", 3.6, 12, both=True); f.t(x + 12, 258, "ばね定数 k", 17, "navy", True, "l"); f.t(x + 12, 282, "（柱の硬さ）", 16, "slate", a="l")
    ox, oy, w, h = b.x0 + 40, 210, 480, 74; X = lambda t: ox + w * t / 0.82; T1, T2 = (2 * math.pi * math.sqrt(20000 / k) for k in (2e7, 5e6)); Yv = lambda t, T: oy - h * math.cos(2 * math.pi * t / T)
    f.arrow(ox, oy, ox + w + 18, oy, "slate", 2, 9); f.line(ox, oy - h - 20, ox, oy + h + 20, "slate", 2); f.t(ox + w + 14, oy + 20, "時間", 16, "slate", True); f.t(ox - 12, oy - h, "右", 15.5, "slate", a="r"); f.t(ox - 12, oy + h, "左", 15.5, "slate", a="r")
    f.curve([(X(t / 500), Yv(t / 500, T2)) for t in range(0, 401)], "orange", 3.2, "9 6"); f.curve([(X(t / 500), Yv(t / 500, T1)) for t in range(0, 401)], "teal", 4)
    yb = oy + h + 22; [f.line(X(t), oy - h, X(t), z, "slate", 1.2, "4 4") for t, z in ((T1, yb + 8), (T2, yb + 40))]; f.arrow(X(0), yb, X(T1), yb, "teal", 2.4, 9, both=True); f.t(X(T1) + 10, yb, "約 0.20 秒", 17.5, "teald", True, "l"); f.arrow(X(0), yb + 32, X(T2), yb + 32, "orange", 2.4, 9, both=True); f.t(X(T2) + 10, yb + 32, "約 0.40 秒", 17.5, OR, True, "l")
    legend(f, ox + 24, 84, [("teal", "k ＝ 20 kN/mm（硬い）", 5), ("orange", "k ＝ 5 kN/mm（軟らかい）", 4, "9 6")], size=16.5); F.append(f)


def f11():
    f = Fig("bnt11_reidai", 440, "機械を載せたこの梁は、軽く揺らすと1秒間に約 8.5 回揺れます。", "ばね定数 約 1.41 kN/mm から求めます。梁の重さと、揺れが弱まる働きは省いています。")
    a, b = f.panels(["例題：片持ち梁の先端に機械を載せる", "軽く揺らして手を離した後の1秒間"], ["o", "t"], [1, 1.12]); x0, x1, y = a.x0 + 74, a.x0 + 324, 214; f.hatch(x0, y, 92, side="l"); f.rect(x0, y - 10, x1 - x0, 20, STEEL, "navy", 2.2); [f.line(x0, y + q, x1, y + q, "navy", 1.4) for q in (-6, 6)]
    f.rect(x1 - 66, y - 84, 74, 73, WARM, "orange", 2.6, rx=4); f.t(x1 - 29, y - 58, "機械", 18, OR, True); f.t(x1 - 29, y - 32, "500 kg", 18, OR, True); f.arrow(x1 + 36, y - 50, x1 + 36, y + 50, "blue", 3.6, 12, both=True); f.t(x1 + 48, y + 2, "揺れる", 17, "blue", True, "l"); f.dim(x0, x1 - 29, y + 48, "L ＝ 2 m", ext=y + 14, size=17); f.line(x1 - 29, y - 11, x1 - 29, y + 14, "slate", 1.2, "4 4"); f.t((x0 + x1) / 2 - 10, y + 88, "H-200×100×5.5×8", 17, "navy", True); f.t((x0 + x1) / 2 - 10, y + 114, "I ＝ 1840 cm^4", 16.5, "slate")
    fq = math.sqrt(3 * E * I1 / 2000**3 * 1000 / 500) / (2 * math.pi); ox, oy, w, h = b.x0 + 34, 204, 408, 62; X = lambda t: ox + w * t; Y = lambda t: oy + h * math.cos(2 * math.pi * fq * t)
    f.arrow(ox, oy, ox + w + 26, oy, "slate", 2, 9); f.line(ox, oy - h - 16, ox, oy + h + 16, "slate", 2); f.curve([(X(t / 600), Y(t / 600)) for t in range(601)], "teal", 3.4); f.line(X(1), oy - h - 10, X(1), oy + h + 34, "slate", 1.6, "5 4"); f.arrow(X(0), oy + h + 30, X(1), oy + h + 30, "navy", 2.4, 10, both=True)
    for i in range(1, 9): t = i / fq; f.rect(X(t) - 10.5, Y(t) - 10.5, 21, 21, "white", "teal", 2, rx=10.5); f.t(X(t), Y(t), i, 14.5, "teald", True)
    T = 1 / fq; f.arrow(X(T), oy - h - 18, X(2 * T), oy - h - 18, "orange", 2.2, 8, both=True); f.t(X(1.5 * T) - 28, oy - h - 40, "1往復 約 0.118 秒", 17, OR, True, "l"); f.t(ox + w / 2, oy + h + 56, "1秒間に約 8.5 回", 20, "navy", True); F.append(f)


def f12():
    f = Fig("bnt12_machigai", 468, "式を選ぶ前に「何が同じか」を確かめ、単位と長さもそろえます。", "並列なら全体は硬く、直列なら全体は軟らかくなります。")
    a, b, c = f.panels(["直列と並列の式を逆にする", "N/m と N/mm の取り違え", "切っても同じだと思う"], ["r", "r", "r"], size=19)
    x, y0 = a.cx, 84; f.hatch(x, y0, 170, side="t"); hang(f, x - 52, y0, 84, "blue", 3, 6, 11); hang(f, x + 52, y0, 84, "teal", 4.2, 6, 11); f.line(x - 74, y0 + 88, x + 74, y0 + 88, "navy", 9); f.arrow(x + 10, y0 + 94, x + 10, y0 + 128, "orange", 4.6, 13); f.t(x - 74, y0 + 42, "200", 18, "blue", True, "r"); f.t(x + 74, y0 + 42, "300", 18, "teald", True, "l")
    x, w = b.x0 + 34, b.w - 68; f.rect(x, 112, w, 30, "#fff8e6", "slate", 1.8); [f.line(x + w * i / 20, 112, x + w * i / 20, 112 + (15 if i % 10 == 0 else 8), "slate", 1.4) for i in range(21)]; f.arrow(x, 92, x + w, 92, "slate", 1.8, 9, both=True); f.t(b.cx, 76, "1 m ＝ 1000 mm", 17, "navy", True); f.t(b.cx, 186, "1 m 伸ばす力は1000倍", 18, "navy", True)
    x = c.cx - 104; spring(f, x, 100, x + 208, 100, 12, 12, "blue", 3); f.t(c.cx, 74, "200 N/mm", 17, "blue", True); f.arrow(c.cx, 122, c.cx, 146, "slate", 3, 11); f.t(c.cx + 14, 133, "半分に切る", 16, "slate", a="l"); [spring(f, X, 174, X + 104, 174, 6, 12, "teal", 3) for X in (x - 14, x + 118)]; [f.t(X + 52, 204, "400 N/mm", 17, "teald", True) for X in (x - 14, x + 118)]
    for p, ng, ok in ((a, ("1/k の式を使って", "120 N/mm"), ("足し算で", "500 N/mm")), (b, ("200 N/mm ＝", "200 N/m"), ("200 N/mm ＝", "200,000 N/m")), (c, ("半分に切っても", "200 N/mm"), ("半分に切ると", "400 N/mm"))):
        f.rect(p.x0 + 6, 224, p.w - 12, 70, "#fdf1ee"); f.rect(p.x0 + 6, 304, p.w - 12, 70, "#e9f6f2"); f.cross(p.x0 + 34, 259, 9); f.check(p.x0 + 34, 339, 11)
        for i in (0, 1): f.t(p.x0 + 62, 247 + 25 * i, ng[i], 18, "red", True, "l", maxw=p.w - 74); f.t(p.x0 + 62, 327 + 25 * i, ok[i], 18, "teald", True, "l", maxw=p.w - 74)
    F.append(f)


def f13():
    f = Fig("bnt13_mondai", 300); a, b = f.panels(["（1）押すと縮むばね", "（2）400 N/mm のばねを2本"], ["o", "o"], [1, 1.25], bottom=300); x, fl, L, e = a.cx - 84, 268, 132, 40; f.hatch(a.cx, fl, 320)
    spring(f, x, fl, x, fl - L, 7, 13, "slate", 3); X = a.cx + 40; spring(f, X, fl, X, fl - L + e, 7, 13, "purple", 3.4); f.line(X - 26, fl - L + e - 5, X + 26, fl - L + e - 5, "navy", 9); f.arrow(X, fl - L + e - 58, X, fl - L + e - 12, "orange", 5, 14); f.t(X, fl - L + e - 76, "2.5 kN", 19, OR, True); f.line(x + 24, fl - L, X + 92, fl - L, "slate", 1.5, "6 5"); f.line(X + 30, fl - L + e, X + 92, fl - L + e, "slate", 1.5, "6 5"); f.vdim(X + 76, fl - L, fl - L + e, "5 mm", c="purple", size=17); f.t(a.x0 + 14, 84, "ばね定数は？", 18, "navy", True, "l")
    x = b.x0 + 118; f.hatch(x, 78, 100, side="t"); [hang(f, x, y, 74, "blue", 3, 6, 11) for y in (78, 152)]; f.circle(x, 152, 5, "white", "navy", 2.4); f.arrow(x, 228, x, 268, "orange", 4.6, 13); f.t(x + 26, 140, "直列", 19, "navy", True, "l"); f.t(x + 26, 168, "全体は？", 18, "navy", True, "l")
    x = b.x0 + 336; f.hatch(x, 78, 150, side="t"); [hang(f, x + s * 40, 78, 96, "blue", 3, 7, 11) for s in (-1, 1)]; f.line(x - 60, 179, x + 60, 179, "navy", 9); f.arrow(x, 186, x, 232, "orange", 4.6, 13); f.t(x + 72, 116, "並列", 19, "navy", True, "l"); f.t(x + 72, 144, "全体は？", 18, "navy", True, "l"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
