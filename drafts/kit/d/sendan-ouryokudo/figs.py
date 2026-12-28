# -*- coding: utf-8 -*-
"""せん断応力度 — 図版。分布・たわみ・矢印の長さはすべて計算値から描く"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from mech import Beam
S4 = [(0, "pin"), (4, "roller")]
F = []
F_C = "#e6def2"      # 圧縮の塗り


# ───── 計算 ─────
def rect_tau(b, h, Q): return lambda y: 1.5 * Q / (b * h) * (1 - (2 * y / h) ** 2)          # y=中立軸からの距離
def circ_tau(r, Q): return lambda y: Q * (2 / 3 * (r * r - y * y) ** 1.5) / (math.pi * r ** 4 / 4 * 2 * math.sqrt(max(r * r - y * y, 1e-9)))


class HS:
    """H形断面（フィレット無視）の τ＝QS/(Ib)"""
    def __init__(s, H, B, tw, tf): s.H, s.B, s.tw, s.tf = H, B, tw, tf; s.hw = H - 2 * tf; s.I = (B * H ** 3 - (B - tw) * s.hw ** 3) / 12; s.A = 2 * B * tf + tw * s.hw
    def S(s, y):
        y = abs(y); a = s.hw / 2; H2 = s.H / 2
        return s.B / 2 * (H2 ** 2 - y ** 2) if y >= a else s.B / 2 * (H2 ** 2 - a ** 2) + s.tw / 2 * (a ** 2 - y ** 2)
    def tau(s, y, Q, side="web"): return Q * s.S(y) / (s.I * (s.tw if side == "web" else s.B))
    def pts(s, Q, n=60):
        """上端→下端の (y上向き, τ)。幅が変わる所は段差になる"""
        a, H2 = s.hw / 2, s.H / 2; up = [(H2 - (H2 - a) * i / 6, s.tau(H2 - (H2 - a) * i / 6, Q, "fl")) for i in range(7)]
        return up + [(a - 2 * a * i / n, s.tau(a - 2 * a * i / n, Q)) for i in range(n + 1)] + [(-y, t) for y, t in reversed(up)]


H300 = HS(300, 150, 6.5, 9)


def dist(f, x, y0, y1, pts, sc, fill=F_Q, c="blue"):
    """分布図。pts=[(y上向き, 値)]。x=基線, y0..y1=上端..下端の画面座標"""
    H = pts[0][0] - pts[-1][0]; Y = lambda y: y0 + (y1 - y0) * (pts[0][0] - y) / H; P = [(x + v * sc, Y(y)) for y, v in pts]
    f.poly([(x, y0)] + P + [(x, y1)], fill, c, 2.4); f.line(x, y0 - 6, x, y1 + 6, "navy", 2.6); return Y


def fn_pts(fn, h, n=60): return [(h / 2 - h * i / n, fn(h / 2 - h * i / n)) for i in range(n + 1)]


def layers(f, p, n, t, dmax, P=1.0, EI=1.0, single=False, y=150, fill=WOOD, c="#8a6a3a", load_label="P"):
    """板 n 枚の重ね梁（single=True なら接着）。中央集中荷重のたわみ曲線から、断面が回転する様子まで描く。dmax=基準たわみ(px)/単位"""
    X0, X1 = p.x0 + 58, p.x1 - 58; b = Beam(4, S4, [("P", 2, P)], EI=EI).solve(); k = dmax; L = X1 - X0; m = 48
    xs = [4 * i / m for i in range(m + 1)]; V = [-b.at("v", x) * k for x in xs]; X = [X0 + L * x / 4 for x in xs]
    sl = [(V[min(i + 1, m)] - V[max(i - 1, 0)]) / (X[min(i + 1, m)] - X[max(i - 1, 0)]) for i in range(m + 1)]; tot = n * t
    def pt(i, z, zc): return (X[i] - (z if not single else zc + z - tot / 2) * sl[i], y + V[i] + zc + z)
    for j in range(n):
        zc = (j + 0.5) * t; top = [pt(i, -t / 2, zc) for i in range(m + 1)]; bot = [pt(i, t / 2, zc) for i in range(m + 1)]; f.poly(top + bot[::-1], fill, c, 1.9)
    yb = y + tot; f.support("pin", X0, yb + 2, s=0.9); f.support("roller", X1, yb + 2, s=0.9); f.load(p.cx, y + V[m // 2], 40, load_label); return dict(X0=X0, X1=X1, y=y, V=V, X=X, bottom=yb, dm=max(V), pt=pt)


# ───── 図 ─────
def f01():
    f = Fig("sot01_toha", 404, "ずらそうとする力の、1 mm^2 あたりの大きさがせん断応力度 τ です。", "τ は「タウ」と読みます。単位は N/mm^2 です。")
    a, b = f.panels(["はさみが紙を切るとき", "梁の切り口でも同じことが起きる"], ["n", "t"], [1, 1.35])
    x, y = a.cx, 188; f.rect(x - 128, y - 9 + 5, 126, 18, "#ffffff", "slate", 2); f.rect(x + 2, y - 9 - 5, 126, 18, "#ffffff", "slate", 2)
    f.poly([(x - 2, y - 5), (x - 2, y - 58), (x - 52, y - 58), (x - 40, y - 34)], STEEL, "navy", 2.2); f.poly([(x + 2, y + 5), (x + 2, y + 58), (x + 52, y + 58), (x + 40, y + 34)], STEEL, "navy", 2.2)
    f.arrow(x - 26, y - 102, x - 26, y - 64, "orange", 4.6); f.arrow(x + 26, y + 102, x + 26, y + 64, "orange", 4.6); f.t(x - 66, y - 46, "上の刃", 16.5, "navy", True, "r"); f.t(x + 66, y + 46, "下の刃", 16.5, "navy", True, "l"); f.t(x + 106, y - 34, "紙", 16.5, "slate")
    f.lines(x - 84, y + 52, ["すれ違う力で", "紙が切れる"], 16.5, "red", True)
    # 梁の左側の切れ端：左の支点から上向きの反力、切り口に下向きの Q
    X0, X1 = b.x0 + 46, b.x0 + 196; f.rect(X0, 130, X1 - X0, 84, CONC, "slate", 2.2); f.support("pin", X0 + 12, 215, s=0.8); f.react(X0 + 12, 239, "反力", 30, size=16); f.line(X1, 118, X1, 226, "red", 2.6, "7 5"); f.t(X1, 104, "切り口", 16.5, "red", True)
    f.arrow(X1 + 20, 136, X1 + 20, 208, "blue", 5, 14); f.t(X1 + 34, 172, "Q", 21, "blue", True, "l"); f.t((X0 + X1) / 2, 172, "梁の左側", 16.5, "slate")
    x0, x1 = b.x1 - 172, b.x1 - 76; f.t((x0 + x1) / 2, 88, "切り口を正面から見る", 16, "slate"); f.rect(x0, 108, x1 - x0, 140, CONC, "slate", 2.2)
    for i in range(5):
        for j in range(5): cx, cy = x0 + 16 + 16 * i, 122 + 26 * j; f.arrow(cx, cy, cx, cy + 17, "blue", 1.8, 7)
    f.t(x1 + 12, 178, "面積 A", 16.5, "slate", a="l"); f.eq((x0 + x1) / 2, 286, "平均の\\ \\tau = \\frac{Q}{A}", 20, "blue"); F.append(f)


def f02():
    f = Fig("sot02_bunpu", 402, "せん断応力度は上下の端で 0、真ん中で最大になります。", "長方形断面の最大値は平均の1.5倍。どちらの分布も、合計すると同じ Q です。")
    a, b, c = f.panels(["長方形の断面", "平均で考えると", "実際の分布"], ["n", "n", "t"]); y0, y1 = 100, 276; ym = (y0 + y1) / 2; m = 74; fn = rect_tau(1, 1, 1)
    f.rect(a.cx - 44, y0, 88, y1 - y0, CONC, "slate", 2.2); f.line(a.cx - 62, ym, a.cx + 62, ym, "red", 1.7, "8 5"); f.t(a.cx + 68, ym, "中立軸", 16.5, "red", a="l"); f.arrow(a.cx, y0 + 18, a.cx, y0 + 72, "blue", 5, 14); f.t(a.cx + 18, y0 + 44, "Q", 19, "blue", True, "l")
    x = b.cx - 50; f.rect(x, y0, m, y1 - y0, F_Q, "blue", 2.4); f.line(x, y0 - 6, x, y1 + 6, "navy", 2.6)
    for i in range(6): yy = y0 + 16 + i * (y1 - y0 - 32) / 5; f.arrow(x, yy, x + m, yy, "blue", 1.8, 8)
    f.eq(x + m + 14, ym, "\\frac{Q}{A}", 22, "blue", "l"); f.t(b.cx, 296, "どの高さも同じ", 16.5, "slate")
    x = c.cx - 70; dist(f, x, y0, y1, fn_pts(fn, 1), m); f.line(x + m, y0 - 4, x + m, y1 + 4, "slate", 1.6, "6 5"); f.arrow(x, ym, x + 1.5 * m, ym, "blue", 2.6, 10); f.eq(x + 1.5 * m + 12, ym, "1.5\\frac{Q}{A}", 22, "blue", "l"); f.t(x + 12, y0 - 6, "0", 18, "blue", True, "l"); f.t(x + 12, y1 + 8, "0", 18, "blue", True, "l"); f.t(x + m + 8, y1 + 8, "平均", 16, "slate", a="l"); F.append(f)


def f03():
    f = Fig("sot03_kasane", 420, "板どうしのすべりを止める力が、横向きのせん断です。", "同じ荷重・同じ板3枚。たわみは計算値の比（9：1）で、大きく拡大して描いています。")
    a, b = f.panels(["板を3枚重ねただけ", "接着して1本にする"], ["r", "t"]); t = 26; y = 148
    unit = Beam(4, S4, [("P", 2, 1.0)], EI=3).solve(); k = 46 / -min(unit.v)
    r = layers(f, a, 3, t, k, EI=3, y=y); q = r["pt"](0, t / 2, t * 0.5); f.leader(a.x0 + 26, 112, q[0] - 1, q[1], "red"); f.t(a.x0 + 10, 98, "端が階段のようにずれる", 17, "red", True, "l"); f.t(a.cx, 284, "板どうしがすべり、1枚ずつ曲がる", 17, "red", True); f.t(a.cx, 310, "まとまって抵抗できず、たわみが大きい", 16.5, "slate")
    r = layers(f, b, 3, t, k, EI=27, single=True, y=y); L = r["X1"] - r["X0"]
    for j in (1, 2):
        yy = y + t * j
        for i in (8, 16): X = r["X"][i]; v = r["V"][i]; f.arrow(X - 13, yy + v - 7, X + 13, yy + v - 7, "blue", 2.4, 8); f.arrow(X + 13, yy + v + 7, X - 13, yy + v + 7, "blue", 2.4, 8)
        for i in (32, 40): X = r["X"][i]; v = r["V"][i]; f.arrow(X + 13, yy + v - 7, X - 13, yy + v - 7, "blue", 2.4, 8); f.arrow(X - 13, yy + v + 7, X + 13, yy + v + 7, "blue", 2.4, 8)
    f.t(b.cx, 284, "接着した面が、すべりを止めている", 17, "blue", True); f.t(b.cx, 310, "すべらないので、たわみも小さい", 16.5, "teald", True); F.append(f)


def sig_arrows(f, x, y0, y1, tip, sc, left, n=9, c1="purple", c2="teal", half=False):
    """曲げ応力度の矢印。上側圧縮（面を押す）・下側引張（面を引く）。tip=端の値, left=左の面か"""
    ym = (y0 + y1) / 2; s = -1 if left else 1; pts = []
    for i in range(n):
        yy = y0 + (y1 - y0) * i / (n - 1); v = tip * (ym - yy) / (ym - y0)
        if half and yy > ym - 1: break
        w = abs(v) * sc
        if w > 6: f.arrow(*((x + s * w, yy, x, yy) if v > 0 else (x, yy, x + s * w, yy)), c1 if v > 0 else c2, 2, min(8, w * 0.6))
    f.line(x + s * tip * sc, y0, x, ym, c1, 1.8)
    if not half: f.line(x, ym, x + s * tip * sc, y1, c2, 1.8)


def f04():
    f = Fig("sot04_kiridashi", 452, "左右の押す力の差を、切り口のせん断が受け止めています。", "断面 120 × 300 mm。この 100 mm の間に荷重はなく、Q ＝ 24 kN で一定とします。")
    ps = f.panels(["① 100 mm だけ取り出す", "② 曲げ応力度に差が出る", "③ 上半分だけ切り出す"], ["n", "n", "t"], size=19); M1, M2 = 6.0, 6.0 + 24 * 0.1; Z = 1.8; s1, s2 = M1 / Z, M2 / Z; sc = 14.5; y0, y1 = 122, 290; ym = (y0 + y1) / 2
    p = ps[0]; x0, x1 = p.cx - 34, p.cx + 34; f.rect(x0, y0, x1 - x0, y1 - y0, WOOD, "#8a6a3a", 2.2); f.arrow(x0 - 14, ym + 32, x0 - 14, ym - 32, "blue", 4.4, 12); f.arrow(x1 + 14, ym - 32, x1 + 14, ym + 32, "blue", 4.4, 12)
    f.moment(x0 - 52, ym, 22, True, c="red"); f.moment(x1 + 52, ym, 22, False, c="red"); f.t(x0 - 54, ym - 42, "M", 18, "red", True); f.t(x1 + 64, ym - 64, "M ＋ 2.4", 17, "red", True); f.t(x1 + 64, ym - 42, "kN・m", 17, "red", True); f.t(x0 - 30, ym + 50, "24 kN", 16.5, "blue", True); f.t(x1 + 30, ym + 50, "24 kN", 16.5, "blue", True)
    f.dim(x0, x1, y1 + 20, "100 mm", ext=y1 + 6); f.t(p.cx, 346, "24 × 0.1 ＝ 2.4 kN・m 増える", 16.5, "red", True)
    p = ps[1]; x0, x1 = p.cx - 34, p.cx + 34; f.rect(x0, y0, x1 - x0, y1 - y0, WOOD, "#8a6a3a", 2.2); sig_arrows(f, x0, y0, y1, s1, sc, True); sig_arrows(f, x1, y0, y1, s2, sc, False); f.line(x0 - 60, ym, x1 + 70, ym, "red", 1.5, "7 5")
    f.t(p.x0 + 8, y0 + 40, "圧縮", 16, "purple", True, "l"); f.t(p.x0 + 8, y1 - 40, "引張", 16, "teald", True, "l"); f.t(p.x1 - 4, ym - 14, "中立軸", 15, "red", a="r"); f.t(p.cx, 346, "M の大きい右側が、強く押す", 16.5, "slate", True)
    p = ps[2]; x0, x1 = p.cx - 34, p.cx + 34; f.rect(x0, y0, x1 - x0, ym - y0, WOOD, "#8a6a3a", 2.2); sig_arrows(f, x0, y0, y1, s1, sc, True, half=True); sig_arrows(f, x1, y0, y1, s2, sc, False, half=True)
    f.t(x0 - 34, y0 - 18, "C", 18, "purple", True); f.t(x1 + 34, y0 - 18, "C ＋ 12 kN", 17, "purple", True)
    for i in range(4): X = x0 + 2 + i * 17; f.arrow(X, ym + 11, X + 15, ym + 11, "blue", 2.4, 8)
    f.t(p.cx, ym + 34, "切り口のせん断 12 kN", 17, "blue", True); f.eq(p.cx, 284, "\\tau = \\frac{12000}{120 \\times 100}", 20, "blue"); f.eq(p.cx, 336, "= 1.0\\,N/mm^2", 20, "blue"); F.append(f)


def f05():
    f = Fig("sot05_takasa", 436, "受け止める差は、上下の端で 0、中立軸で切ると最大です。", "青い矢印は、切り出した側の下面に働くせん断。三角の左に出た部分と右に出た部分は、逆向きの力です。")
    ps = f.panels(["上の端で切る", "上から 1/4 で切る", "真ん中で切る", "上から 3/4 で切る"], ["n", "n", "t", "n"], gap=16, size=18); y0, y1 = 86, 246; h = y1 - y0; ym = (y0 + y1) / 2; dm = 2.4 / 1.8; sc = 38
    for p, k, s1, s2 in zip(ps, (0, 0.25, 0.5, 0.75), ("差は 0", "差は 9 kN", "差は 12 kN", "12 − 3 ＝ 9 kN"), ("0", "0.75", "1.0", "0.75")):
        x = p.x0 + 18; w = 70; yc = y0 + h * k; f.rect(x, y0, w, h, "#faf4e8", "#c9b58f", 1.6)
        if k: f.rect(x, y0, w, yc - y0, WOOD, "#8a6a3a", 2.2)
        bx = x + w + 14 + dm * sc; X = lambda yy: bx - dm * (ym - yy) / (ym - y0) * sc      # 圧縮の差（左向き）は軸の左、引張の差（右向き）は軸の右
        f.poly([(bx, y0), (X(y0), y0), (bx, ym)], "none", "#b9a9d6", 1.4); f.poly([(bx, ym), (X(y1), y1), (bx, y1)], "none", "#9ccbc4", 1.4)
        if k:
            ye = min(yc, ym); f.poly([(bx, y0), (X(y0), y0), (X(ye), ye), (bx, ye)], F_C, "purple", 2)
            if yc > ym: f.poly([(bx, ym), (X(yc), yc), (bx, yc)], F_T, "teal", 2)
        f.line(bx, y0 - 5, bx, y1 + 5, "navy", 2); f.line(p.x0 + 6, yc, bx + dm * sc + 6, yc, "red", 2, "7 5")
        F_ = {0: 0, 0.25: 9, 0.5: 12, 0.75: 9}[k]
        if F_: L = F_ * 5; f.arrow(x + w / 2 - L / 2, yc - 12, x + w / 2 + L / 2, yc - 12, "blue", 3.6, 11)      # 切り出した側の下面に働く力 → 濃い部分の内側の下端
        if k == 0.75: f.t(bx + 8, y0 + 20, "12", 17, "purple", True, "l"); f.t(bx + 8, y0 + 40, "左向き", 15, "purple", a="l"); f.t(bx - 8, ym + 9, "3", 17, "teald", True, "r"); f.t(bx - 8, ym + 26, "右向き", 15, "teald", a="r")
        f.t(p.cx, 274, s1, 17, "purple", True); f.eq(p.cx, 312, "\\tau = " + s2, 21, "blue"); f.t(p.cx, 338, "N/mm^2", 15, "slate")
    F.append(f)


def f06():
    f = Fig("sot06_kyouyaku", 420, "縦のせん断があるところには、同じ大きさの横のせん断が必ずあります。", "この関係を「共役（きょうやく）せん断応力度」といいます。式の t は奥行きの厚さです。")
    a, b, c = f.panels(["縦の組だけだと回る", "横の組も加わるとつり合う", "式で確かめる"], ["r", "t", "n"], size=19); y0, y1 = 122, 232; ym = 177; g = 13
    for p, two in ((a, 0), (b, 1), (c, 1)):
        x0, x1 = p.cx - 55, p.cx + 55; f.rect(x0, y0, 110, 110, CONC, "slate", 2.2); f.arrow(x0 - g, y1 - 14, x0 - g, y0 + 14, "blue", 4.4, 13); f.arrow(x1 + g, y0 + 14, x1 + g, y1 - 14, "blue", 4.4, 13)
        if two: f.arrow(x1 - 14, y0 - g, x0 + 14, y0 - g, "teal", 4.4, 13); f.arrow(x0 + 14, y1 + g, x1 - 14, y1 + g, "teal", 4.4, 13)
    f.moment(a.cx, ym, 28, True, c="red"); f.t(a.cx, 276, "右回りに回り続けてしまう", 17, "red", True); f.t(a.cx, 304, "小さな四角は止まっているはず", 15.5, "slate")
    f.moment(b.cx, ym, 34, True, c="blue", w=3); f.moment(b.cx, ym, 17, False, c="teal", w=3); f.t(b.cx, 276, "横の組が左回りに打ち消す", 17, "teald", True); f.t(b.cx, 304, "縦の組と横の組はいつもペア", 15.5, "slate")
    x0, x1 = c.cx - 55, c.cx + 55; f.eq(x0 - g - 9, ym, "\\tau_1", 20, "blue", "r"); f.eq(c.cx, y0 - g - 19, "\\tau_2", 20, "teal"); f.vdim(x1 - 20, y0 + 3, y1 - 3, "高さ d", side="l", size=15.5); f.arrow(x0 + 4, y1 - 12, x1 - 28, y1 - 12, "slate", 1.6, 8, both=True); f.t(x0 + 28, y1 - 28, "幅 c", 15.5, "slate")
    f.eq(c.cx, 278, "(\\tau_1 d t) \\times c = (\\tau_2 c t) \\times d", 19); f.eq(c.cx, 314, "\\tau_1 = \\tau_2", 21, "teal"); F.append(f)


def f07():
    f = Fig("sot07_koushiki", 470, "S は「切る位置より外側の面積 × 中立軸からその重心までの距離」です。", "S ＝ 断面一次モーメント、I ＝ 断面二次モーメント、b ＝ 切る位置の幅です。")
    a, b, c = f.panels(["式に出てくるもの", "真ん中で切ったときの S", "長方形に当てはめる"], ["n", "n", "t"], size=19); y0, y1 = 88, 268; ym = (y0 + y1) / 2; w = 100
    x0 = a.cx - 62; yc = y0 + 44; f.rect(x0, y0, w, y1 - y0, "#f4f7f9", "slate", 2.2); f.rect(x0, y0, w, yc - y0, "#bfe0da", "teal", 2.2); f.line(x0 - 14, ym, x0 + w + 14, ym, "red", 1.7, "8 5"); f.t(x0 + w + 20, ym, "中立軸", 16, "red", a="l"); f.t(x0 + w + 12, y0 + 12, "この部分", 16, "teald", True, "l"); f.t(x0 + w + 12, y0 + 34, "の S", 16, "teald", True, "l")
    f.arrow(x0 + 3, yc + 13, x0 + w - 3, yc + 13, "slate", 1.8, 8, both=True); f.t(x0 + w / 2, yc + 28, "幅 b", 15.5, "slate"); f.t(x0 - 10, yc, "切る", 16, "blue", True, "r"); f.line(x0 - 6, yc, x0 + w + 6, yc, "blue", 2.6)
    f.eq(a.cx, 330, "\\tau = \\frac{QS}{I b}", 27, "blue")
    x0 = b.cx - 62; f.rect(x0, y0, w, y1 - y0, "#f4f7f9", "slate", 2.2); f.rect(x0, y0, w, ym - y0, "#bfe0da", "teal", 2.2); f.line(x0 - 14, ym, x0 + w + 14, ym, "red", 1.7, "8 5"); yg = (y0 + ym) / 2; f.circle(x0 + w / 2, yg, 5, "teald", None); f.t(x0 + w / 2, yg - 18, "重心", 15.5, "teald", True); f.vdim(x0 + w + 16, yg, ym, "h/4", ext=x0 + w / 2 + 6); f.vdim(x0 - 16, y0, y1, "h", side="l"); f.t(x0 + w / 2, y1 + 17, "b", 17, "slate")
    f.eq(b.cx, 330, "S = \\frac{bh}{2} \\times \\frac{h}{4} = \\frac{bh^2}{8}", 21, "teal")
    f.eq(c.cx, 102, "I = \\frac{bh^3}{12} ,\\ S = \\frac{bh^2}{8}", 20); f.eq(c.cx, 176, "\\tau_{max} = \\frac{Q \\times bh^2/8}{(bh^3/12) \\times b}", 20, "blue"); f.eq(c.cx, 256, "= \\frac{12}{8} \\times \\frac{Q}{bh}", 20, "blue"); f.eq(c.cx, 330, "= 1.5\\,\\frac{Q}{A}", 26, "blue", bg="#e0f1eb"); F.append(f)


def f08():
    f = Fig("sot08_reidai1", 452, "平均は約 0.67、最大は 1.0 N/mm^2 です。", "断面の寸法は mm、τ の単位は N/mm^2。赤い点線は中立軸です。")
    a, b, c = f.panels(["木の梁", "断面", "支点ぎわの τ の分布"], ["n", "n", "t"], [1.35, 0.8, 1.05]); bm = Beam(4, S4, [("w", 0, 4, 12, "12 kN/m")]).solve(); X0, X1 = a.x0 + 44, a.x1 - 44; r = f.beam_load(bm, X0, X1, 144, react="num", w_h=30, react_L=26)
    f.beam_diag(bm, X0, X1, 284, 26, "Q", labels=[(0, "24 kN", 34, -14), (4, "−24 kN", -36, 15)], name=False, signs=False); f.t(a.cx - 6, 258, "Q図", 17, "blue", True, "l"); f.dim(X0, X1, 346, "4 m", ext=290)
    y0, y1 = 96, 296; ym = 196; w = 200 * 120 / 300; x0 = b.cx - w / 2 + 14; f.rect(x0, y0, w, y1 - y0, WOOD, "#8a6a3a", 2.2); f.vdim(x0 - 18, y0, y1, "300", side="l"); f.dim(x0, x0 + w, 314, "120", ext=302); f.line(x0 - 8, ym, x0 + w + 8, ym, "red", 1.7, "8 5")
    x = c.x0 + 74; sc = 120; dist(f, x, y0, y1, fn_pts(rect_tau(120, 300, 24e3), 300), sc); xa = x + 24e3 / 36000 * sc; f.line(xa, y0 - 4, xa, y1 + 4, "slate", 1.7, "6 5"); f.arrow(x, ym, x + sc, ym, "blue", 2.6, 10); f.t(x + sc + 10, ym, "1.0", 21, "blue", True, "l"); f.t(xa + 2, y1 + 18, "平均 約0.67", 16, "slate"); f.t(x - 10, y0, "0", 18, "blue", True, "r"); f.t(x - 10, y1, "0", 18, "blue", True, "r"); F.append(f)


def f09():
    f = Fig("sot09_hkei", 446, "H形断面のせん断力は、約97%をウェブが受け持ちます。", "幅が 150 mm から 6.5 mm に変わる境目で、τ は約23倍に跳ね上がります。")
    a, b = f.panels(["H-300×150×6.5×9", "τ の分布（Q ＝ 60 kN）"], ["n", "t"], [0.85, 1.15]); y0, y1 = 88, 328; s = (y1 - y0) / 300; ym = (y0 + y1) / 2; cx = a.cx + 4
    f.hsec(cx, ym, 300 * s, 150 * s, 6.5 * s, 9 * s); f.line(cx - 84, ym, cx + 84, ym, "red", 1.7, "8 5"); f.t(cx + 90, ym, "中立軸", 16, "red", a="l"); f.leader(cx + 66, 146, cx + 40, y0 + 4, "slate"); f.t(cx + 70, 158, "フランジ", 16, "navy", True, "l"); f.t(cx + 70, 180, "幅 150", 15.5, "slate", a="l"); f.leader(cx - 52, 254, cx, 240, "slate"); f.t(cx - 58, 250, "ウェブ", 16, "navy", True, "r"); f.t(cx - 58, 272, "厚さ 6.5", 15.5, "slate", a="r")
    x = b.x0 + 118; sc = 6.6; P = H300.pts(60e3); dist(f, x, y0, y1, P, sc); T = lambda v: x + v * sc; tm, tt, tf_ = H300.tau(0, 60e3), H300.tau(141, 60e3), H300.tau(141, 60e3, "fl"); ap = 60e3 / (6.5 * 282)
    f.line(T(ap), y0 - 2, T(ap), y1 + 2, "orange", 2.2, "7 5"); f.t(T(ap) + 9, y0 + 3, "略算 約32.7", 16, "#b24d0c", True, "l"); f.arrow(x, ym, T(tm), ym, "blue", 2.6, 10); f.t(T(tm) + 9, ym, "最大 約34.8", 19, "blue", True, "l"); yf = y0 + 9 * s; f.leader(T(tt) - 34, y0 + 36, T(tt), yf); f.t(T(tt) - 40, y0 + 40, "ウェブ上端", 15.5, "blue", True, "r"); f.t(T(tt) - 40, y0 + 62, "約26.2", 16.5, "blue", True, "r"); f.leader(x - 24, y0 + 33, T(tf_), yf); f.t(x - 9, y0 + 44, "フランジ下端", 15.5, "blue", True, "r"); f.t(x - 9, y0 + 66, "約1.1", 16.5, "blue", True, "r"); f.t(x - 9, y0 - 1, "0", 18, "blue", True, "r"); f.t(x - 9, y1 + 1, "0", 18, "blue", True, "r"); f.t(x - 9, ym, "ウェブ", 15, "slate", a="r"); f.t(T(tm) + 10, ym + 26, "単位 N/mm^2", 15, "slate", a="l"); F.append(f)


def f10():
    f = Fig("sot10_katachi", 414, "最大値が平均の何倍になるかは、断面の形で変わります。", "点線が平均（Q ÷ 全断面積）。3つとも平均が同じ長さになるように描いています。")
    ps = f.panels(["長方形", "円形", "H-300×150×6.5×9"], ["n", "n", "n"]); y0, y1 = 96, 256; ym = 176; av = 42; h = y1 - y0
    A = H300.A; data = (fn_pts(rect_tau(1, 1, 1), 1), None, [(y, t * A) for y, t in H300.pts(1.0)]); r = 0.5; Ac = math.pi * r * r; cp = [(r * math.cos(math.pi * i / 60), 4 / 3 * (1 - math.cos(math.pi * i / 60) ** 2)) for i in range(61)]
    fnc = circ_tau(r, 1.0); assert all(abs(fnc(y) * Ac - v) < 1e-6 for y, v in cp[1:-1])
    for p, P, s, k in zip(ps, (data[0], cp, data[2]), ("1.5倍", "4/3倍", "約2.6倍"), "rch"):
        cx = p.x0 + 62; x = p.x0 + 134
        if k == "r": f.rect(cx - 34, y0, 68, h, CONC, "slate", 2.2)
        elif k == "c": f.circle(cx, ym, h / 2 * 0.62, CONC, "slate", 2.2); y0_, y1_ = ym - h / 2 * 0.62, ym + h / 2 * 0.62
        else: f.hsec(cx, ym, h, h / 2, 6.5 * h / 300, 9 * h / 300)
        a, b = (y0_, y1_) if k == "c" else (y0, y1); f.line(p.x0 + 12, ym, x + 30, ym, "red", 1.5, "7 5"); dist(f, x, a, b, P, av); f.line(x + av, a - 8, x + av, b + 8, "slate", 1.7, "6 5"); m = max(v for _, v in P); f.arrow(x, ym, x + m * av, ym, "blue", 2.4, 9)
        f.t(p.cx, 296, "最大 ＝ 平均の " + s, 18.5, "blue", True); f.t(x + av, a - 18, "平均", 15, "slate")
    F.append(f)


def f11():
    f = Fig("sot11_ittai", 448, "すべりを止めるだけで、曲がりにくさ I は4倍になります。", "I は断面二次モーメント。断面の右の三角は、同じ曲げモーメントでの曲げ応力度です。")
    a, b, c = f.panels(["重ねただけ", "接着して一体", "曲がりにくさ I の比較"], ["r", "t", "n"]); y0 = 100; h = 78; w = 72; u = 26      # 一体 σ=M/(b(2h)²/6)=1.5M/(bh²)、重ね σ=(M/2)/(bh²/6)=3M/(bh²)
    ONE, TWO = 1.5 * u, 3.0 * u
    for p, one in ((a, 0), (b, 1)):
        x0 = p.x0 + 42; f.rect(x0, y0, w, h, WOOD, "#8a6a3a", 2.2); f.rect(x0, y0 + h, w, h, WOOD, "#8a6a3a", 2.2); f.line(x0, y0 + h, x0 + w, y0 + h, "teal" if one else "#8a6a3a", 5 if one else 2.2); f.t(x0 - 10, y0 + h / 2, "h", 17, "slate", a="r"); f.t(x0 - 10, y0 + 1.5 * h, "h", 17, "slate", a="r"); f.t(x0 + w / 2, y0 + 2 * h + 16, "b", 17, "slate")
        x = p.x1 - 90
        for yt, hh, m in (((y0, 2 * h, ONE),) if one else ((y0, h, TWO), (y0 + h, h, TWO))):
            f.poly([(x, yt), (x - m, yt), (x, yt + hh / 2)], F_C, "purple", 2); f.poly([(x, yt + hh), (x + m, yt + hh), (x, yt + hh / 2)], F_T, "teal", 2)
        f.line(x, y0 - 5, x, y0 + 2 * h + 5, "navy", 2.4)
    f.t(a.cx, 292, "板が別々に曲がる", 17, "red", True); f.eq(a.cx, 338, "I = \\frac{bh^3}{12} \\times 2", 20); f.t(b.cx, 292, "高さ 2h の1本として曲がる", 17, "teald", True); f.eq(b.cx, 338, "I = \\frac{b(2h)^3}{12} = \\frac{bh^3}{12} \\times 8", 20.5)
    base = 300; f.line(c.x0 + 30, base, c.x1 - 30, base, "slate", 2)
    for x, v, s, fl, cc in ((c.cx - 58, 2, "重ね", "#fbe3cf", "orange"), (c.cx + 58, 8, "一体", F_T, "teal")): H = v * 22; f.rect(x - 34, base - H, 68, H, fl, cc, 2); f.t(x, base - H - 16, f"{v}", 20, "teald" if v == 8 else "#b24d0c", True); f.t(x, base + 18, s, 17, "navy", True)
    f.t(c.cx, 346, "板1枚の I を 1 とする", 15.5, "slate"); F.append(f)


def f12():
    f = Fig("sot12_hikaku", 470, "曲げ応力度とせん断応力度は、厳しい場所が入れ替わります。", "例題1の梁での値です。σ は中央の断面、τ は支点ぎわの断面で描いています。")
    a, b = f.panels(["梁の長さ方向", "断面の高さ方向"], ["n", "n"], [1.15, 1]); bm = Beam(4, S4, [("w", 0, 4, 12)]).solve(); X0, X1 = a.x0 + 72, a.x1 - 84; f.beam_load(bm, X0, X1, 112, w_h=24); f.beam_diag(bm, X0, X1, 220, 34, "Q", labels=[(0, "24 kN", 34, -14), (4, "−24 kN", -36, 15)], signs=False); f.beam_diag(bm, X0, X1, 304, 46, "M", labels=[(2, "24 kN・m", 0, 16)])
    f.t(X1 + 10, 214, "支点側で", 16, "blue", True, "l"); f.t(X1 + 10, 236, "τ が最大", 16, "blue", True, "l"); f.t(X1 + 10, 312, "中央で", 16, "red", True, "l"); f.t(X1 + 10, 334, "σ が最大", 16, "red", True, "l")
    y0, y1 = 120, 310; ym = 215; x = b.x0 + 112; m = 60; f.t(x, 90, "曲げ応力度 σ", 17, "red", True); f.poly([(x, y0), (x - m, y0), (x, ym)], F_C, "purple", 2.2); f.poly([(x, y1), (x + m, y1), (x, ym)], F_T, "teal", 2.2); f.line(x, y0 - 6, x, y1 + 6, "navy", 2.6); f.t(x + 10, y0 + 4, "圧縮 約13.3", 16, "purple", True, "l"); f.t(x - 10, y1 - 4, "引張 約13.3", 16, "teald", True, "r"); f.t(x + 14, ym, "0", 18, "red", True, "l")
    x = b.x1 - 134; f.t(x + 44, 90, "せん断応力度 τ", 17, "blue", True); dist(f, x, y0, y1, fn_pts(rect_tau(120, 300, 24e3), 300), 76); f.arrow(x, ym, x + 76, ym, "blue", 2.4, 9); f.t(x + 86, ym, "1.0", 19, "blue", True, "l"); f.t(x + 12, y0 - 6, "0", 18, "blue", True, "l"); f.t(x + 12, y1 + 8, "0", 18, "blue", True, "l"); f.t(b.cx, 348, "単位は N/mm^2。2つの図の横の縮尺は別です", 15, "slate"); F.append(f)


def f13():
    f = Fig("sot13_ware", 404, "木は繊維に沿って水平に、コンクリートは斜めに割れます。", "どちらも、せん断力の大きい支点の近くで起きやすい壊れ方です。")
    a, b = f.panels(["木の梁：せん断割れ", "RCの梁：斜めひび割れ"], ["n", "n"])
    for p, wood in ((a, 1), (b, 0)):
        X0, X1 = p.x0 + 34, p.x1 - 34; y0, y1 = 142, 220; f.udl(X0, X1, y0, 26, "荷重"); f.rect(X0, y0, X1 - X0, y1 - y0, WOOD if wood else CONC, "#8a6a3a" if wood else "slate", 2.2); xs = (X0 + 20, X1 - 20)
        f.support("pin", xs[0], y1 + 2, s=0.9); f.support("roller", xs[1], y1 + 2, s=0.9)
        if wood:
            for dy in (13, 26, 52, 65): f.line(X0 + 4, y0 + dy, X1 - 4, y0 + dy, "#cdb386", 1.2)
            ym = (y0 + y1) / 2
            for s, x in ((1, X0), (-1, X1)): f.poly([(x, ym - 3), (x + s * 40, ym + 1), (x + s * 74, ym - 1), (x + s * 112, ym)], "none", "red", 3.4, closed=False)
            f.t(p.cx, 262, "真ん中の高さで、水平に裂ける", 17, "red", True); f.t(p.cx, 290, "木は繊維どうしのずれに弱い", 15.5, "slate")
        else:
            for k in range(3):
                for s, x in ((1, xs[0]), (-1, xs[1])): q = x + s * (18 + 32 * k); f.poly([(q, y1 - 8), (q + s * 18, y1 - 28), (q + s * 37, y1 - 45), (q + s * 56, y1 - 64)], "none", "red", 2.8, closed=False)
            f.t(p.cx, 260, "支点の近くで、下のほうから", 17, "red", True); f.t(p.cx, 284, "梁の中央寄りの上へ、斜めに割れる", 17, "red", True); f.t(p.cx, 310, "コンクリートは斜め方向の引張に弱い", 15.5, "slate")
    F.append(f)


def f14():
    f = Fig("sot14_machigai", 460, "分布の形・S をとる範囲・b の幅の3つを、最後に見直します。"); ps = f.panels(["最大値の求め方", "S をとる範囲", "b に入れる幅"])
    for p in ps: f.cross(p.x0 + 18, 86, 7); f.check(p.x0 + 18, 244, 9); f.line(p.x0 + 6, 224, p.x1 - 6, 224, "line", 1.3)
    p = ps[0]; x = p.cx - 50
    for y0, y1, ok_ in ((82, 172, 0), (240, 330, 1)):
        ym = (y0 + y1) / 2; dist(f, x, y0, y1, fn_pts(rect_tau(1, 1, 1), 1) if ok_ else [(0.5, 1.0), (-0.5, 1.0)], 58); f.eq(x + (87 if ok_ else 58) + 12, ym, "1.5\\frac{Q}{A}" if ok_ else "\\frac{Q}{A}", 19, "teal" if ok_ else "red", "l")
    f.t(p.cx, 200, "平均を最大値と思い込む", 16, "slate"); f.t(p.cx, 358, "長方形なら 1.5 倍する", 16.5, "teald", True)
    p = ps[1]; x = p.cx - 62
    for y0, ok_ in ((82, 0), (240, 1)):
        f.rect(x, y0, 58, 90, "#f4f7f9", "slate", 2); f.rect(x, y0, 58, 45 if ok_ else 90, "#bfe0da" if ok_ else "#f6cfc6", "teal" if ok_ else "red", 2.2); f.line(x - 12, y0 + 45, x + 70, y0 + 45, "red", 1.6, "7 5"); f.eq(x + 82, y0 + 45 if not ok_ else y0 + 45, "S = \\frac{bh^2}{8}" if ok_ else "S = 0", 20, "teal" if ok_ else "red", "l")
    f.t(p.cx, 200, "断面全体でとってしまう", 16, "slate"); f.t(p.cx, 358, "切る位置より外側だけ", 16.5, "teald", True)
    p = ps[2]; x = p.cx - 40
    for y0, ok_ in ((82, 0), (240, 1)):
        ym = y0 + 45; f.hsec(x, ym, 90, 62, 5, 7); f.line(x - 44, ym, x + 44, ym, "red", 1.6, "7 5")
        if ok_: f.arrow(x - 30, ym + 14, x - 3, ym + 14, "teal", 2, 8); f.arrow(x + 30, ym + 14, x + 3, ym + 14, "teal", 2, 8)
        else: f.arrow(x - 31, ym + 14, x + 31, ym + 14, "red", 2, 8, both=True)
        f.t(x + 54, ym - 12, "b ＝ 6.5" if ok_ else "b ＝ 150", 17, "teald" if ok_ else "red", True, "l"); f.t(x + 54, ym + 13, "τ ＝ 約34.8" if ok_ else "τ ＝ 約1.5", 17, "teald" if ok_ else "red", True, "l")
    f.t(p.cx, 200, "フランジの幅を入れる", 16, "slate"); f.t(p.cx, 358, "切る位置の厚さを入れる", 16.5, "teald", True); F.append(f)


def sec200(f, cx, y0, y1, shade=False):
    """200×400 の断面（縮尺どおり）"""
    w = (y1 - y0) / 2; x0 = cx - w / 2; ym = (y0 + y1) / 2; f.rect(x0, y0, w, y1 - y0, CONC, "slate", 2.2)
    if shade: f.rect(x0, y0, w, (y1 - y0) / 4, "#bfe0da", "teal", 2.2)
    f.line(x0 - 10, ym, x0 + w + 10, ym, "red", 1.7, "8 5"); f.vdim(x0 - 20, y0, y1, "400", side="l"); f.dim(x0, x0 + w, y1 + 17, "200", ext=y1 + 6); return x0, w, ym


def f15():
    f = Fig("sot15_mondai", 326); a, b = f.panels(["練習問題：断面とせん断力", "τ の分布はどうなる？"], ["o", "o"], bottom=326); y0, y1 = 86, 278
    x0, w, ym = sec200(f, a.cx - 20, y0, y1); f.arrow(x0 + w / 2, y0 + 16, x0 + w / 2, y0 + 78, "blue", 5, 14); f.t(x0 + w + 18, y0 + 40, "Q ＝ 80 kN", 19, "blue", True, "l"); f.t(x0 + w + 18, ym, "中立軸", 16, "red", a="l")
    x = b.cx - 60; f.line(x, y0 - 6, x, y1 + 6, "navy", 2.6); f.line(x - 14, ym, x + 150, ym, "red", 1.7, "8 5"); f.line(x - 14, y0 + 48, x + 150, y0 + 48, "teal", 1.7, "4 4"); f.t(x + 60, ym + 40, "？", 34, "orange", True); f.vdim(x + 128, y0 + 48, ym, "100", ext=None); f.t(x + 158, y0 + 48, "（3）", 16, "teald", True, "l"); f.t(x + 158, ym, "（2）", 16, "red", True, "l"); F.append(f)


def f16():
    f = Fig("sot16_kaitou", 420, "平均は 1.0、最大は 1.5 N/mm^2 です。", "中立軸から 100 mm 上では約1.1 N/mm^2。端に近づくほど小さくなります。")
    a, b = f.panels(["（3）で使う S の範囲", "τ の分布"], ["n", "t"]); y0, y1 = 92, 284; x0, w, ym = sec200(f, a.cx - 50, y0, y1, True); yg = y0 + 24; f.circle(x0 + w / 2, yg, 4.5, "teald", None); f.vdim(x0 + w + 20, yg, ym, "150", ext=x0 + w / 2 + 6); f.t(x0 + w + 12, y0 + 4, "外側 200 × 100", 16.5, "teald", True, "l")
    fn = rect_tau(200, 400, 80e3); sc = 100; x = b.cx - 80; dist(f, x, y0, y1, fn_pts(fn, 400), sc); f.line(x + sc, y0 - 4, x + sc, y1 + 4, "slate", 1.7, "6 5"); f.arrow(x, ym, x + fn(0) * sc, ym, "blue", 2.6, 10); f.arrow(x, y0 + 48, x + fn(100) * sc, y0 + 48, "teal", 2.4, 9); f.t(x + 162, ym, "最大 1.5", 19, "blue", True, "l"); f.t(x + 128, y0 + 46, "約1.1", 18, "teald", True, "l"); f.t(x + sc, y1 + 19, "平均 1.0", 16.5, "slate"); f.vdim(x - 16, y0 + 48, ym, "100", side="l"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13, f14, f15, f16): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
