# -*- coding: utf-8 -*-
"""構造形式 — 図版（骨組の変形・軸力は計算結果から、アーチ・ケーブル・曲面は式から描く）"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *
from mech import Frame, Beam, val
import numpy as np
F = []; TF, PF = "#cfeae3", "#ded3ee"; GRAY, PALE = "#8a9db1", "#b9c7d5"
MAT = {"RC": (CONC2, "#5f7385", 11), "S": ("#a9bfd6", "#2f5378", 7), "W": (WOOD, "#8a6a36", 8)}


class Fig(Fig):
    """数式の = と × の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("×", "\\,×\\,").replace("=", "\\,=\\,").replace("÷", "\\,÷\\,").replace("≒", "\\,≒\\,"), *a, **k)


# ───── モデルと計算 ─────
def portal(kind, L=6.0, H=3.5, P=100.0, EI=1.2e5, EA=2.4e6, EAb=4.1e5):
    """1階建て・1スパンの骨組。足元はピン。kind: rahmen=角を剛に / brace=角はピンで両方向の斜材 / tie=角はピンで斜材1本。単位 kN, m"""
    f = Frame().node("A", 0, 0).node("B", 0, H).node("C", L, H).node("D", L, 0); pin = kind != "rahmen"
    f.member("AB", "A", "B", EI, EA, hinge_j=False).member("BC", "B", "C", EI, EA, hinge_i=pin, hinge_j=pin).member("DC", "D", "C", EI, EA)
    if pin: f.member("AC", "A", "C", EI, EAb, True, True)
    if kind == "brace": f.member("BD", "B", "D", EI, EAb, True, True)
    f.support("A", "pin").support("D", "pin"); f.nodal("B", fx=P); return f


def drift(kind): r = portal(kind).solve(); return r, r.disp_node["B"][0]


def para(n, a, h):
    """プラットの平行弦トラス。部材は 下弦 → 上弦 → 垂直 → 斜材"""
    nd = {f"B{i}": (a * i, 0) for i in range(n + 1)}; nd.update({f"T{i}": (a * i, h) for i in range(n + 1)}); mm = [(f"B{i}", f"B{i+1}") for i in range(n)] + [(f"T{i}", f"T{i+1}") for i in range(n)] + [(f"B{i}", f"T{i}") for i in range(n + 1)]
    return nd, mm + [(f"T{i}", f"B{i+1}") if i < n / 2 else (f"B{i}", f"T{i+1}") for i in range(n)]


def solve(nd, mm, load, pin, rol):
    """節点法の連立方程式。戻り値 = 軸力（引張＋）, 反力"""
    ks = list(nd); m = len(mm); A = np.zeros((2 * len(ks), m + 3)); b = np.zeros(2 * len(ks)); ix = {k: i for i, k in enumerate(ks)}
    for j, (p, q) in enumerate(mm):
        dx, dy = nd[q][0] - nd[p][0], nd[q][1] - nd[p][1]; L = math.hypot(dx, dy)
        for k, s in ((p, 1), (q, -1)): A[2 * ix[k], j] += s * dx / L; A[2 * ix[k] + 1, j] += s * dy / L
    A[2 * ix[pin], m] = A[2 * ix[pin] + 1, m + 1] = A[2 * ix[rol] + 1, m + 2] = 1
    for k, (fx, fy) in load.items(): b[2 * ix[k]] -= fx; b[2 * ix[k] + 1] -= fy
    x = np.linalg.solve(A, b); return [0.0 if abs(v) < 1e-9 else float(v) for v in x[:m]], [float(v) for v in x[m:]]


TN, TM = para(6, 2, 2); TV, TR = solve(TN, TM, {f"T{i}": (0, -10) for i in range(1, 6)}, "B0", "B6")
para_y = lambda x, h: 4 * h * x * (1 - x)          # 放物線（x は 0〜1）


# ───── 部品 ─────
def fbar(f, p, q, t, fill, edge, sw=1.4):
    L = math.hypot(q[0] - p[0], q[1] - p[1]); nx, ny = -(q[1] - p[1]) / L * t / 2, (q[0] - p[0]) / L * t / 2; f.poly([(p[0] + nx, p[1] + ny), (q[0] + nx, q[1] + ny), (q[0] - nx, q[1] - ny), (p[0] - nx, p[1] - ny)], fill, edge, sw, join="miter")


def icon(f, x, y, w, h, kind, mat, k=1.0):
    """小さな骨組の絵。(x,y)=左下、kind: rahmen / brace / wall、mat: RC / S / W"""
    fl, ed, t = MAT[mat]; t *= k; f.line(x - 14, y + 1, x + w + 14, y + 1, "slate", 2.2)
    if kind == "wall":
        if mat == "RC": f.rect(x, y - h, w, h, fl, ed, 1.8); f.rect(x + w * 0.16, y - h * 0.66, w * 0.17, h * 0.66, "white", ed, 1.4); f.rect(x + w * 0.52, y - h * 0.7, w * 0.3, h * 0.36, "white", ed, 1.4)
        else:
            f.rect(x, y - h, w, h, "#f8f1e4" if mat == "W" else "#eef3f8", ed, 1.6); u = 4.4 * k
            for i in range(9): f.rect(x + (w - u) * i / 8, y - h, u, h, fl, ed, 0.9)
            for yy in (y - h, y - u): f.rect(x, yy, w, u, fl, ed, 1.2)
        return
    if kind == "brace":
        b = MAT["S" if mat == "RC" else mat]; [fbar(f, p, q, b[2] * k * 0.72, b[0], b[1]) for p, q in (((x + t, y - 2), (x + w - t, y - h + t)), ((x + t, y - h + t), (x + w - t, y - 2)))]
    for X in (x, x + w - t): f.rect(X, y - h, t, h, fl, ed, 1.5)
    f.rect(x, y - h, w, t, fl, ed, 1.5)


def win(f, x, y, w, h, n=2):
    f.rect(x, y, w, h, GLASS, "#7f93a8", 1.6); [f.line(x + w * i / n, y, x + w * i / n, y + h, "#7f93a8", 1.3) for i in range(1, n)]


def surf(f, P, fn, n=8, fill="#dfe9f1", c="navy", w=1.2, edge=2.6, pale="#c9d8e4"):
    """曲面の網。fn(u,v)=(x,y,z)、u,v=0〜1。奥の縁 → 面（奥から） → 手前の縁 の順に描く"""
    G = [[fn(i / n, j / n) for j in range(n + 1)] for i in range(n + 1)]; m = 24; E = lambda g: f.curve([P(*g(k / m)) for k in range(m + 1)], c, edge); E(lambda t: fn(t, 1)); E(lambda t: fn(0, t))
    for j in range(n - 1, -1, -1):
        for i in range(n): f.poly([P(*G[i][j]), P(*G[i + 1][j]), P(*G[i + 1][j + 1]), P(*G[i][j + 1])], fill if (i + j) % 2 else pale, c, w * 0.7)
    E(lambda t: fn(t, 0)); E(lambda t: fn(1, t))


def shell(f, cx, y, s, h=0.62, n=8):
    """四隅で支える曲面（楕円放物面）。y=四隅の高さ"""
    P = lambda a, b, z: (cx + s * (a + 0.42 * b), y - s * (0.34 * b + z)); [f.line(P(a, b, 0)[0], P(a, b, 0)[1], P(a, b, 0)[0], P(a, b, 0)[1] + 0.30 * s, "slate", 5) for a, b in ((-1, 1), (1, 1))]
    surf(f, P, lambda u, v: (2 * u - 1, 2 * v - 1, h * (2 - (2 * u - 1) ** 2 - (2 * v - 1) ** 2)), n); [f.line(P(a, b, 0)[0], P(a, b, 0)[1], P(a, b, 0)[0], P(a, b, 0)[1] + 0.30 * s, "slate", 6) for a, b in ((-1, -1), (1, -1))]; return P


def zigzag(x, y, w, n, hz): return [(x + w * i / (2 * n), y - (hz if i % 2 else 0)) for i in range(2 * n + 1)]


def folded(f, x, y, w, n, hz, d=(26, -46)):
    """折った板を手前から見た図。(x,y)=手前の左下、w=幅、n=山の数、hz=山の高さ、d=奥行きの向き"""
    Z = zigzag(x, y, w, n, hz)
    for i in range(2 * n): p, q = Z[i], Z[i + 1]; f.poly([p, q, (q[0] + d[0], q[1] + d[1]), (p[0] + d[0], p[1] + d[1])], "#eef3f8" if i % 2 == 0 else "#bccddb", "navy", 1.5)
    f.curve(Z, "navy", 3.6)


def memb(f, cx, y, R, H, r0=0.10, k=0.30, nr=5, nt=20, pull=26):
    """中央の柱で持ち上げ、まわりへ引っ張って張った膜（懸垂面）。y=すその中心の高さ、R=すその半径、H=高さ"""
    c = r0 * 0.96; z = lambda r: H * (math.acosh(1 / c) - math.acosh(r / c)) / (math.acosh(1 / c) - math.acosh(r0 / c)); P = lambda r, t: (cx + R * r * math.cos(t), y - z(r) - k * R * r * math.sin(t)); rs = [r0 + (1 - r0) * (i / nr) ** 1.5 for i in range(nr + 1)]; f.line(cx, y + k * R * 0.2, cx, y - H - 8, "slate", 6)
    for back in (True, False):
        for i in range(nr - 1, -1, -1):
            for j in range(nt):
                t0, t1 = 2 * math.pi * j / nt, 2 * math.pi * (j + 1) / nt
                if (math.sin((t0 + t1) / 2) > 0) == back: f.poly([P(rs[i], t0), P(rs[i + 1], t0), P(rs[i + 1], t1), P(rs[i], t1)], "#f4faf8" if (i + j) % 2 else "#dcefe9", "teal", 0.9)
    f.curve([P(1, 2 * math.pi * i / 60) for i in range(61)], "teal", 2.6); f.line(cx, y - z(r0) - 1, cx, y - H - 10, "slate", 6)
    for t in (0.0, math.pi, -math.pi * 0.28, -math.pi * 0.72): p = P(1, t); u = (math.cos(t), -k * math.sin(t) * 1.6); L = math.hypot(*u); pull and f.arrow(p[0] + 4 * u[0] / L, p[1] + 4 * u[1] / L, p[0] + (4 + pull) * u[0] / L, p[1] + (4 + pull) * u[1] / L, "orange", 3.6, 10)


def ng_ok(f, p, ng, ok, y=(226, 294), hh=(56, 64), size=17.5):
    f.rect(p.x0 + 6, y[0] - hh[0] / 2, p.w - 12, hh[0], "#fdf1ee"); f.rect(p.x0 + 6, y[1] - hh[1] / 2, p.w - 12, hh[1], "#e9f6f2"); f.cross(p.x0 + 30, y[0], 8); f.check(p.x0 + 30, y[1], 10)
    for (Y, ls, c) in ((y[0], ng, "red"), (y[1], ok, "teald")):
        ls = [ls] if isinstance(ls, str) else ls
        for i, s in enumerate(ls): f.t(p.x0 + 52, Y + (i - (len(ls) - 1) / 2) * 25, s, size, c, True, "l", maxw=p.w - 66)


# ───── 図 ─────
def f01():
    f = Fig("kzk01_ichiran", 706, "構造形式の種類は、力への抵抗のしかたで分けると整理できます。", "緑は引っ張られる材、紫は押される材です。下向きの荷重がかかる場合の例です。")
    def band(y, s): f.rect(0, y, 940, 32, "navy"); f.t(470, y + 16, s, 18, "white", True)
    for y, s, nms, subs in ((0, "柱・梁・壁で組む形：ふつうの建物に多い", ("ラーメン構造", "ブレース構造", "壁式構造"), ("角を固めて、曲げで抵抗", "斜めの材で抵抗", "壁の面で抵抗")), (208, "線の材で、大きな空間を架け渡す形", ("トラス構造", "アーチ構造", "ケーブル構造"), ("三角形に組む", "上にふくらませて押し合う", "吊って引っ張る")), (416, "面で支える形", ("シェル構造", "折板構造", "膜構造"), ("曲面の薄い板で支える", "折って曲がりにくくする", "膜を引っ張って張る"))):
        band(y, s); [f.line(X, y + 44, X, y + 198, "line", 1.5) for X in (309, 631)]
        for cx, nm, sb in zip((148.5, 470, 791.5), nms, subs): f.t(cx, y + 160, nm, 19, "navy", True); f.t(cx, y + 185, sb, 16, "slate")
    y = 138; icon(f, 78, y, 140, 78, "rahmen", "S", 1.3); [f.rigid(X, y - 78 + 5, 15) for X in (83, 213)]; icon(f, 400, y, 140, 78, "brace", "S", 1.2); icon(f, 721, y, 140, 78, "wall", "RC")
    s, ox, oy = 16, 52, 330; truss(f, TN, TM, ox, oy, s, TV, w=(5, 3.4), nodeR=3); f.support("pin", ox, oy + 3, s=0.7); f.support("roller", ox + 12 * s, oy + 3, s=0.7)
    ox, L, h = 374, 192, 62; f.curve([(ox + L * i / 40, 336 - para_y(i / 40, h)) for i in range(41)], "purple", 8); f.support("pin", ox, 338, s=0.7); f.support("pin", ox + L, 338, s=0.7)
    ox = 696; f.line(ox, 340, ox, 262, GRAY, 6); f.line(ox + L, 340, ox + L, 262, GRAY, 6); f.curve([(ox + L * i / 40, 262 + para_y(i / 40, 40)) for i in range(41)], "teal", 5); f.line(ox - 16, 341, ox + L + 16, 341, "slate", 2.2); [f.line(ox + g * L, 262, ox + g * L + (g * 2 - 1) * 26, 340, "teal", 3) for g in (0, 1)]
    shell(f, 140, 526, 54, 0.42, 7); folded(f, 390, 554, 152, 4, 24, (8, -50)); memb(f, 791, 536, 78, 72, pull=20); F.append(f)


def f02():
    f = Fig("kzk02_shubetsu", 506, "構造種別は材料、構造形式は組み方。2つを組み合わせて呼びます。", "例「RC造のラーメン構造」。マスの中の文字は、当てはまる建物や工法の例です。"); x0, cw, y0, rh = 124, 272, 72, 114
    f.rect(x0, 0, 816, 30, "navy"); f.t(x0 + 408, 15, "構造形式（組み方）", 17.5, "white", True); f.rect(0, 0, x0 - 8, y0 - 6, "#5f7385"); f.t(58, 24, "構造種別", 17, "white", True); f.t(58, 48, "（材料）", 16, "white", True)
    for j, nm in enumerate(("ラーメン構造", "ブレース構造", "壁式構造")): f.rect(x0 + cw * j + 2, 34, cw - 4, 32, HEAD_N); f.t(x0 + cw * (j + 0.5), 50, nm, 18, "navy", True)
    ex = {"RC": ("事務所・集合住宅", "補強で鉄骨を足す例", "低層の集合住宅"), "S": ("事務所ビル", "工場・倉庫", "薄板軽量形鋼造"), "W": ("木質ラーメン", "筋かいのある住宅", "枠組壁工法の住宅")}
    for i, (m, a, b) in enumerate((("RC", "RC造", "コンクリート"), ("S", "S造", "鉄骨"), ("W", "木造", "木"))):
        y = y0 + rh * i; f.rect(0, y + 2, x0 - 8, rh - 4, {"RC": "#e6edf2", "S": "#dbe6f1", "W": "#f5ead6"}[m]); f.t(58, y + 42, a, 20, "navy", True); f.t(58, y + 70, b, 15.5, "slate")
        for j, k in enumerate(("rahmen", "brace", "wall")): f.rect(x0 + cw * j + 2, y + 2, cw - 4, rh - 4, "white", "line", 1.4); icon(f, x0 + cw * j + 24, y + 78, 84, 52, k, m, 0.78); f.t(x0 + cw * j + 128, y + 52, ex[m][j], 15.5, "navy", a="l", maxw=cw - 134)
    F.append(f)


def f03():
    f = Fig("kzk03_teikou", 442, "横の力への抵抗は、曲げ・軸力・せん断の3つに大きく分けられます。", "破線は変形した形で、大きく描いています。白丸は自由に回るつなぎ目、■は固めた角です。"); ps = f.panels(["つなぐだけ", "角を固める", "斜材を入れる", "壁でふさぐ"], ["r", "n", "n", "n"]); w, h, yb = 118, 104, 244; s = w / 6; H = h / s
    for k, p in enumerate(ps):
        x0 = p.cx - w / 2 + 8; x1 = x0 + w; yt = yb - h
        if k == 3: f.rect(x0, yt, w, h, "#e1e9ee")
        if k == 1:
            fr = portal("rahmen", 6, H); r = fr.solve(); mag = 26 / r.disp_node["B"][0]; v = f.frame(fr, x0, yb, s); v.members(6, "#8fa3b8", hinges=False); v.supports(s=0.8); v.defl(r, mag, w=3.2, dash="7 5"); [f.rigid(X, yt, 14) for X in (x0, x1)]
        else:
            [f.support("pin", X, yb + 3, s=0.8) for X in (x0, x1)]; [f.line(*a, *b, "#8fa3b8", 6) for a, b in (((x0, yb), (x0, yt)), ((x0, yt), (x1, yt)), ((x1, yt), (x1, yb)))]; d = {0: 44, 2: 8, 3: 7}[k]; f.curve([(x0, yb), (x0 + d, yt + (d * d / 2 / h)), (x1 + d, yt + (d * d / 2 / h)), (x1, yb)], "orange", 3.2, "7 5")
            if k == 2: f.line(x0, yb, x1, yt, TENS, 6)
            [f.circle(X, Y, 5.4, "white", "navy", 2.4) for X in (x0, x1) for Y in ((yt, yb) if k != 3 else (yb,))]
        f.arrow(x0 - 46, yt, x0 - 9, yt, "orange", 5)
        if k == 3: q = 12; [f.arrow(a, b, c, d_, "blue", 3.4, 10) for a, b, c, d_ in ((x0 + 18, yt + q, x1 - 18, yt + q), (x1 - 18, yb - q, x0 + 18, yb - q), (x0 + q, yt + 18, x0 + q, yb - 18), (x1 - q, yb - 18, x1 - q, yt + 18))]
        a, b, c = (("倒れてしまう", "形を保てない", "red"), ("曲げで抵抗", "ラーメン構造", "navy"), ("軸力で抵抗", "ブレース構造", "teald"), ("せん断で抵抗", "壁式構造など", "blue"))[k]; f.t(p.cx, 294, a, 19, c, True); f.t(p.cx, 324, b, 17, "slate")
    F.append(f)


SQ, SL_, SG = 50, 1000, 200          # 50 mm 角・長さ 1 m の棒、応力度の上限（仮の値）200 N/mm²
def f04():
    f = Fig("kzk04_muda", 474, "軸力なら断面の全部が働き、曲げでは縁だけが目いっぱい働きます。", "50 mm 角、長さ 1 m の鋼の棒の例です。200 N/mm^2 は、比べるための仮の上限です。"); a, b = f.panels(["曲げて使う", "引っ張って使う"], ["n", "t"]); q = 96; cy = 256
    y = 116; x0, x1 = a.x0 + 92, a.x0 + 322; f.hatch(x0, y, 60, side="l"); g = lambda t: 26 * (3 * t * t - t ** 3) / 2; up = [(x0 + (x1 - x0) * i / 30, y - 10 + g(i / 30)) for i in range(31)]; f.poly(up + [(X, Y + 20) for X, Y in reversed(up)], STEEL, "navy", 2); f.load(x1 - 4, y + 14, 34, None, gap=4); f.t(x1 + 14, 100, "約 4.2 kN", 20, "#b24d0c", True, "l")
    x0, x1 = b.x0 + 92, b.x0 + 312; f.hatch(x0, y, 60, side="l"); f.rect(x0, y - 10, x1 - x0, 20, STEEL, "navy", 2); f.arrow(x1 + 4, y, x1 + 48, y, "orange", 5); f.t(x1 + 56, y, "500 kN", 20, "#b24d0c", True, "l")
    for p, ax in ((a, 0), (b, 1)):
        sx, z = p.x0 + 104, p.x0 + 262; k = 0.42; T, B = cy - q / 2, cy + q / 2; W_ = SG * k
        if ax: f.rect(sx - q / 2, T, q, q, TF, "navy", 2.2)
        else:
            n = 24
            for i in range(n): v = abs(1 - 2 * (i + 0.5) / n); col = (207, 234, 227) if i < n / 2 else (222, 211, 238); c = tuple(round(255 - (255 - m) * v) for m in col); f.rect(sx - q / 2, T + q * i / n, q, q / n + 0.6, "#%02x%02x%02x" % c)
            f.rect(sx - q / 2, T, q, q, "none", "navy", 2.2)
        f.t(sx, T - 20, "断面", 16.5, "slate"); f.t(z + (W_ / 2 if ax else 0), T - 20, "応力度の分布", 16.5, "slate")
        if ax: f.rect(z, T, W_, q, TF, "teal", 2.4); f.line(z, T, z, B, "navy", 2.6); [f.arrow(z + 4, T + q * t, z + W_ - 3, T + q * t, "teal", 2, 8) for t in (0.12, 0.31, 0.5, 0.69, 0.88)]; f.t(z + W_ + 12, cy, "200", 17, "teald", True, "l"); f.t(p.cx, 360, "どこも同じだけ働く", 18.5, "teald", True)
        else: f.poly([(z, T), (z + W_, T), (z, cy)], TF, "teal", 2.4); f.poly([(z, B), (z - W_, B), (z, cy)], PF, "purple", 2.4); f.line(z, T, z, B, "navy", 2.6); f.t(z + W_ + 10, T + 6, "200 引張", 16.5, "teald", True, "l"); f.t(z - W_ - 0, B + 18, "200 圧縮", 16.5, "purple", True); f.leader(z + 78, cy + 22, z + 4, cy + 2); f.t(z + 84, cy + 24, "中央は 0", 16.5, "slate", True, "l"); f.t(p.cx, 360, "真ん中の材料が余る", 18.5, "navy", True)
    F.append(f)


def f05():
    f = Fig("kzk05_rahmen", 436, "ラーメン構造は、柱と梁のつなぎ目を固め、曲げで抵抗します。", "壁や斜めの材に頼らないので、窓や間取りを自由に決めやすい形です。変形は大きく描いています。"); a, b, c = f.panels(["角の直角を保つ", "柱と梁が曲がる", "広い窓がとれる"], ["n", "n", "t"], [1, 1.15, 1.15])
    x, y, th, L = a.cx - 40, 146, 11, 118; R = lambda u, v, t: (x + u * math.cos(math.radians(t)) - v * math.sin(math.radians(t)), y + u * math.sin(math.radians(t)) + v * math.cos(math.radians(t)))
    f.line(x, y, x + L, y, PALE, 11); f.line(x, y - 5, x, y + L, PALE, 11); f.line(*R(-6, 0, th), *R(L, 0, th), "navy", 11); f.line(*R(0, 0, th), *R(0, L, th), "navy", 11); right_angle(f, *R(6, 6, th), 22, 1, 1, "red", 3, rot=th); f.t(x + 70, y + 66, "90°", 20, "red", True); f.moment(x - 8, y - 6, 30, True, None, "orange", 4, span=150, start=-175)
    f.t(a.cx, 296, "回っても、角は90°のまま", 17, "navy", True, maxw=a.w - 10); f.t(a.cx, 324, "（剛接合）", 16.5, "slate")
    fr = portal("rahmen", 6, 4); r = fr.solve(); s = 30; v = f.frame(fr, b.cx - 74, 262, s); v.members(6, "#8fa3b8", hinges=False); v.supports(s=0.85); v.diag(r, "M", 36 / max(abs(val(r, "BC", "M", 0.001)), 1)); v.members(6, "navy", hinges=False); v.defl(r, 20 / r.disp_node["B"][0], w=3, dash="7 5"); [f.rigid(*v.pt(n), 14) for n in "BC"]; q = v.pt("B"); f.arrow(q[0] - 56, q[1], q[0] - 10, q[1], "orange", 5); f.t(q[0] - 34, q[1] - 24, "横の力", 16.5, "#b24d0c", True); f.t(b.cx, 316, "赤は曲げモーメント図", 16.5, "red", True)
    X, Y, w, h = c.cx - 116, 280, 232, 180; f.line(X - 18, Y + 1, X + w + 18, Y + 1, "slate", 2.4)
    for i in range(2):
        for j in range(2): win(f, X + 9 + j * (w - 9) / 2 + 4, Y - (i + 1) * h / 2 + 15, (w - 9) / 2 - 17, h / 2 - (17 if i else 15), 3)
    for i in range(3): f.rect(X + i * (w - 9) / 2, Y - h, 9, h, "#a9bfd6", "#2f5378", 1.5)
    for i in (1, 2): f.rect(X, Y - i * h / 2, w, 12, "#a9bfd6", "#2f5378", 1.5)
    person(f, X + 68, Y - 1, 56); person(f, X + 172, Y - 1, 56); f.t(c.cx, 316, "柱の間を大きく開けられる", 17, "teald", True); F.append(f)


R_RA, D_RA = drift("rahmen"); R_BR, D_BR = drift("brace")
def f06():
    f = Fig("kzk06_brace", 446, "ブレースを入れると、骨組の横への変形が小さくなります。", "左の2つは、同じ柱と梁に、同じ横の力をかけた計算例です。変形は、同じ倍率で大きく描いています。"); a, b, c = f.panels(["ラーメン構造", "ブレース構造", "出入口の置き方"], ["n", "t", "n"], [1, 1, 1.05]); s = 30; mag = 46 / D_RA
    for p, kd, r in ((a, "rahmen", R_RA), (b, "brace", R_BR)):
        fr = portal(kd); v = f.frame(fr, p.cx - 3 * s, 246, s)
        for n, m in fr.members.items():
            N = val(r, n, "N", 0.01); br = n in ("AC", "BD"); f.line(*v.pt(m["i"]), *v.pt(m["j"]), (TENS if N > 0 else COMP) if br else "#8fa3b8", 5 if br else 7)
        v.supports(s=0.85); v.defl(r, mag, w=3.2, dash="7 5"); B, C = v.pt("B"), v.pt("C"); [f.rigid(*q, 14) if kd == "rahmen" else f.circle(*q, 5.6, "white", "navy", 2.4) for q in (B, C)]; f.arrow(B[0] - 46, B[1], B[0] - 10, B[1], "orange", 5)
        d = (D_RA if kd == "rahmen" else D_BR) * mag; X = C[0]; f.line(X, C[1] - 12, X, C[1] - 40, "slate", 1.4); f.line(X + d, C[1] - 12, X + d, C[1] - 40, "slate", 1.4)
        if kd == "rahmen": f.arrow(X, C[1] - 30, X + d, C[1] - 30, "red", 3, 9, both=True); f.t(X + d / 2 - 6, C[1] - 54, "大きい", 18, "red", True)
        else: f.arrow(X - 26, C[1] - 30, X - 2, C[1] - 30, "teal", 3, 9); f.arrow(X + d + 26, C[1] - 30, X + d + 2, C[1] - 30, "teal", 3, 9); f.t(X + d / 2, C[1] - 54, f"約 1/{round(D_RA / D_BR)}", 18, "teald", True)
        f.t(p.cx, 306, "柱と梁の曲げで抵抗" if kd == "rahmen" else "緑は引張、紫は圧縮", 17, "navy" if kd == "rahmen" else "slate", kd == "rahmen"); f.t(p.cx, 334, "角を固める" if kd == "rahmen" else "斜めの材の軸力で抵抗", 16.5 if kd == "rahmen" else 17, "slate" if kd == "rahmen" else "teald", kd != "rahmen")
    X, Y, w, h = c.cx - 128, 246, 256, 112; f.line(X - 14, Y + 1, X + w + 14, Y + 1, "slate", 2.4); m = X + w * 0.5
    for p_, q_, cc in (((X + 6, Y), (m - 6, Y - h + 6), TENS), ((X + 6, Y - h + 6), (m - 6, Y), COMP)): f.line(*p_, *q_, cc, 5)
    f.rect(m + 34, Y - 82, 60, 82, "#d8c39a", "#8a6a36", 1.8); person(f, m + 64, Y - 1, 62)
    for x in (X, m, X + w): f.rect(x - 4, Y - h, 8, h, "#a9bfd6", "#2f5378", 1.5)
    f.rect(X - 4, Y - h, w + 8, 9, "#a9bfd6", "#2f5378", 1.5); f.cross(X + w * 0.25, 296, 9); f.check(X + w * 0.75, 296, 11); f.t(X + w * 0.25, 326, "通れない", 17, "red", True); f.t(X + w * 0.75, 326, "通れる", 17, "teald", True); F.append(f)


def room(f, cx, y0, y1, col):
    """部屋の中を正面から見た一点透視図。col=True で柱型と梁型を描く。部屋は幅4 m × 奥行4 m × 高さ2.6 m"""
    W_, D_, H_ = 4.0, 4.0, 2.6; dist = 5.2; k = (y1 - y0) / H_ * dist; P = lambda x, y, z: (cx + k * (x - W_ / 2) / (y + dist), (y0 + (y1 - y0) * 0.52) - k * (z - H_ * 0.48) / (y + dist)); q = lambda pts, c, sw=1.6: f.poly([P(*p) for p in pts], c, "navy", sw)
    q([(0, 0, 0), (W_, 0, 0), (W_, D_, 0), (0, D_, 0)], "#e9dcc4"); q([(0, 0, H_), (W_, 0, H_), (W_, D_, H_), (0, D_, H_)], "#f7f9fb"); q([(0, 0, 0), (0, D_, 0), (0, D_, H_), (0, 0, H_)], "#edf1f5"); q([(W_, 0, 0), (W_, D_, 0), (W_, D_, H_), (W_, 0, H_)], "#edf1f5"); q([(0, D_, 0), (W_, D_, 0), (W_, D_, H_), (0, D_, H_)], "#f3f6f9")
    q([(1.35, D_, 0.9), (2.65, D_, 0.9), (2.65, D_, 1.9), (1.35, D_, 1.9)], GLASS)
    if col:
        t, b, d = 0.62, 0.42, 0.55; c1, c2, c3 = "#b9c9d6", "#a7bac9", "#cad7e1"
        for s in (0, 1):                                   # 側面の壁に沿う梁（手前から奥へ）
            X, I = (0, b) if s == 0 else (W_, W_ - b); q([(I, 0, H_ - d), (I, D_ - b, H_ - d), (I, D_ - b, H_), (I, 0, H_)], c1); q([(X, 0, H_ - d), (I, 0, H_ - d), (I, D_ - b, H_ - d), (X, D_ - b, H_ - d)], c2); q([(X, 0, H_ - d), (I, 0, H_ - d), (I, 0, H_), (X, 0, H_)], "#8fa6bb")
        q([(0, D_ - b, H_ - d), (W_, D_ - b, H_ - d), (W_, D_ - b, H_), (0, D_ - b, H_)], c3)
        for s in (0, 1): X, I = (0, t) if s == 0 else (W_, W_ - t); q([(X, D_ - t, 0), (I, D_ - t, 0), (I, D_ - t, H_), (X, D_ - t, H_)], c3); q([(I, D_ - t, 0), (I, D_, 0), (I, D_, H_), (I, D_ - t, H_)], c2)
    (xa, ya), (xb, yb_) = P(0, 0, H_), P(W_, 0, 0); t = 13; cut = "#8fa6bb"          # 切り口：床と天井の板。壁式は左右の壁も構造
    if not col: [f.rect(X, ya - t, t, yb_ - ya + 2 * t, cut, "navy", 1.8) for X in (xa - t, xb)]
    [f.rect(xa - (0 if not col else t), Y, xb - xa + (0 if not col else 2 * t), t, cut, "navy", 1.8) for Y in (ya - t, yb_)]
    return P


def f07():
    f = Fig("kzk07_kabeshiki", 466, "壁式構造は、壁と床で支えるので、柱や梁の出っ張りがほとんどありません。", "濃い灰色は、建物を支える部分の切り口です。壁式では、左右の壁も建物を支えます。"); a, b = f.panels(["ラーメン構造の部屋", "壁式構造の部屋"], ["n", "t"]); P = room(f, a.cx, 86, 296, True); q = P(0.31, 3.38, 1.1); f.leader(a.x0 + 60, 326, *q); f.t(a.x0 + 60, 341, "柱の出っ張り", 16.5, "navy", True); q = P(3.79, 1.2, 2.2); f.leader(a.x1 - 70, 326, *q); f.t(a.x1 - 76, 341, "梁の出っ張り", 16.5, "navy", True)
    P = room(f, b.cx, 86, 296, False); q = P(4, 1.6, 1.2); f.leader(b.x1 - 92, 326, *q); f.t(b.cx, 341, "隅まで平ら。壁そのものが建物を支える", 17, "teald", True); F.append(f)


KW, KR = 80, 20          # 図8：硬さの比 壁4：ラーメン1、合計 100 kN
def f08():
    f = Fig("kzk08_taishinheki", 440, "床が一体で動くと、硬い壁のほうに、横の力が多く集まります。", "硬さの比を、ラーメン 1：壁 4 と仮に決めた例です。オレンジの矢印が、受け持つ力の大きさです。"); a, b = f.panels(["ラーメンの一部を壁で固めた骨組", "同じだけ動かすのに要る力"], ["n", "t"], [1.25, 1]); s = 104; x0, yb, h = a.cx - 1.5 * s + 14, 274, 124; yt = yb - h; d = 16
    f.poly([(x0 + s, yb), (x0 + s + d, yt), (x0 + 2 * s + d, yt), (x0 + 2 * s, yb)], "#cfdae2", "#5f7385", 2); f.line(x0 - 18, yb + 1, x0 + 3 * s + 18, yb + 1, "slate", 2.6)
    for i in range(4): f.line(x0 + s * i, yb, x0 + s * i, yt, PALE, 2, "6 5"); c = [(x0 + s * i + d * (3 * t * t - 2 * t ** 3), yb - h * t) for t in [k / 16 for k in range(17)]] if i in (0, 3) else [(x0 + s * i, yb), (x0 + s * i + d, yt)]; f.curve(c, "navy", 9)
    f.line(x0 + d - 5, yt, x0 + 3 * s + d + 5, yt, "navy", 13); f.arrow(x0 - 62, yt, x0 + d - 12, yt, "orange", 6, 16); f.t(x0 - 30, yt - 26, "地震の力", 17, "#b24d0c", True); f.t(x0 + s * 1.5 + 8, yb - 56, "壁", 24, "navy", True); f.t(x0 + s * 0.5 + 6, yb - 56, "柱と梁", 17, "slate"); f.t(x0 + s * 2.5 + 6, yb - 56, "柱と梁", 17, "slate"); X = x0 + 3 * s; f.line(X, yt - 14, X, yt - 40, "slate", 1.3); f.line(X + d, yt - 14, X + d, yt - 40, "slate", 1.3); f.arrow(X - 24, yt - 30, X - 2, yt - 30, "slate", 2, 8); f.arrow(X + d + 24, yt - 30, X + d + 2, yt - 30, "slate", 2, 8); f.t(X + 8, yt - 54, "どこも同じだけ動く", 16.5, "navy", True); f.t(a.cx, 316, "床は、柱と壁の頭をまとめて動かす", 17, "slate")
    x, k = b.x0 + 116, 2.5
    for y, nm, v, c in ((146, "ラーメン", KR, PALE), (236, "壁", KW, "#cfdae2")): f.t(x - 14, y, nm, 18, "navy", True, "r"); f.arrow(x, y, x + v * k, y, "orange", 16, 26); f.t(x + v * k + 10, y, f"{v} kN", 20, "#b24d0c", True, "l", maxw=b.x1 - x - v * k - 10)
    f.line(x, 104, x, 278, "navy", 2.4); f.t(b.cx, 316, "合計 100 kN のうち、壁が 80 kN", 17.5, "navy", True); F.append(f)


def f09():
    f = Fig("kzk09_daikukan", 432, "トラス・アーチ・ケーブルは、軸力を使って大きな空間を架け渡します。", "緑は引張、紫は圧縮です。緑の太い矢印は、支点が押し返す力や引き留める力（反力）です。"); a, b, c = f.panels(["トラス", "アーチ", "ケーブル"], ["n"] * 3); L = 192
    s = 16; ox, oy = a.cx - 6 * s, 226; P = truss(f, TN, TM, ox, oy, s, TV, w=(6, 3.6), nodeR=3.2); [f.load(*P(f"T{i}"), 24, gap=6, w=3.2) for i in range(1, 6)]; f.support("pin", ox, oy + 3, s=0.75); f.support("roller", ox + 12 * s, oy + 3, s=0.75); [f.react(ox + g * 12 * s, oy + 30, None, 28) for g in (0, 1)]
    ox, oy, h = b.cx - L / 2, 226, 74; A = lambda t: (ox + L * t, oy - para_y(t, h)); f.curve([A(i / 40) for i in range(41)], "purple", 9); f.support("pin", ox, oy + 4, s=0.75); f.support("pin", ox + L, oy + 4, s=0.75); [f.arrow(A(i / 8)[0], 116, A(i / 8)[0], A(i / 8)[1] - 8, "orange", 3.2, 9) for i in range(1, 8)]; f.line(ox + L / 8, 116, ox + L * 7 / 8, 116, "orange", 2.6); [f.react(ox + g * L, oy + 24, None, 28) for g in (0, 1)]; f.arrow(ox - 48, oy + 6, ox - 14, oy + 6, "teal", 5, 13); f.arrow(ox + L + 48, oy + 6, ox + L + 14, oy + 6, "teal", 5, 13)
    ox, y0, h = c.cx - L / 2, 150, 54; B_ = lambda t: (ox + L * t, y0 + para_y(t, h)); f.curve([B_(i / 40) for i in range(41)], "teal", 5); [f.arrow(B_(i / 8)[0], 104, B_(i / 8)[0], B_(i / 8)[1] - 6, "orange", 3.2, 9) for i in range(1, 8)]; f.line(ox + L / 8, 104, ox + L * 7 / 8, 104, "orange", 2.6); [f.support("pin", ox + g * L, y0 + 3, s=0.75) for g in (0, 1)]; [f.react(ox + g * L, y0 + 24, None, 28) for g in (0, 1)]; f.arrow(ox - 10, y0, ox - 46, y0, "teal", 5, 13); f.arrow(ox + L + 10, y0, ox + L + 46, y0, "teal", 5, 13)
    for p, t, u in ((a, "三角形に組んで支える", "上は圧縮、下は引張"), (b, "押し合って支える", "足元が開かないように押し返す"), (c, "引っ張って支える", "両端を外へ引き留める")): f.t(p.cx, 310, t, 17.5, "navy", True, maxw=p.w - 8); f.t(p.cx, 336, u, 16, "slate", maxw=p.w - 8)
    F.append(f)


def f10():
    f = Fig("kzk10_men", 436, "薄い面でも、曲面にする・折る・引っ張ると、広い屋根を支えられます。", "どれも形で力に抵抗します。形を保つための縁や端のつくりが大切です。"); a, b, c = f.panels(["シェル（曲面）", "折板（折る）", "膜（引っ張る）"], ["n"] * 3)
    shell(f, a.cx, 222, 90, 0.40, 10); f.t(a.cx, 304, "貝殻のような曲面の板", 17.5, "navy", True); f.t(a.cx, 332, "面に沿った力で支える", 16.5, "slate")
    x0, x1 = b.cx - 108, b.cx + 72; g = lambda u: 30 * 16 / 5 * (u - 2 * u ** 3 + u ** 4)          # 等分布荷重を受ける単純梁のたわみの形
    for y in (128, 238): [f.rect(x - 15, y, 30, 24, "#d8c39a", "#8a6a36", 1.6) for x in (x0, x1)]
    f.curve([(x0 + (x1 - x0) * i / 40, 126 + g(i / 40)) for i in range(41)], "navy", 3.4); [f.line(X, 126, X + e, 126 - 5, "navy", 3.4, cap="round") for X, e in ((x0, -13), (x1, 13))]; f.t(b.cx, 90, "平らな紙は、重さで垂れる", 16.5, "red", True)
    f.rect(x0 - 15, 222, x1 - x0 + 30, 16, "#dfe9f1", "navy", 2); f.rect((x0 + x1) / 2 - 24, 197, 48, 24, "#fbe3d2", "orange", 2); f.t((x0 + x1) / 2, 209, "重り", 15.5, "#b24d0c", True); f.t(b.cx, 180, "折った紙は、重りを支える", 16.5, "teald", True)
    Z = zigzag(x1 + 32, 238, 44, 3, 16); f.curve(Z, "navy", 3); f.t(x1 + 54, 256, "断面", 15, "slate"); f.t(b.cx, 304, "折ると、高さが生まれる", 17.5, "navy", True); f.t(b.cx, 332, "同じ紙でも曲がりにくい", 16.5, "slate")
    memb(f, c.cx, 226, 104, 118, pull=28); f.t(c.cx, 304, "強く引っ張って張った膜", 17.5, "teald", True); f.t(c.cx, 332, "軽く、光を通すものもある", 16.5, "slate"); F.append(f)


def tower(f, x, y, w, h, n, m, core=False):
    """高層ビルの立面。n=階の数、m=柱の間の数"""
    f.rect(x, y - h, w, h, "#f4f8fb", "navy", 2)
    if core: f.rect(x + w * 0.34, y - h, w * 0.32, h, "#8fa6bb")
    for i in range(1, n): f.line(x, y - h * i / n, x + w, y - h * i / n, GRAY if core else "navy", 1.2 if core else 2)
    for i in range(1, m): f.line(x + w * i / m, y, x + w * i / m, y - h, GRAY if core else "navy", 1.2 if core else 2.6)
    f.line(x - 14, y + 1, x + w + 14, y + 1, "slate", 2.4)


def f11():
    f = Fig("kzk11_kousou", 446, "高い建物では、中心のコアや外周の骨組を固めて、横の力に抵抗します。", "左の列は正面から見た形、右の列は1つの階を上から見た平面です。濃い所が、おもに抵抗する部分です。"); a, b = f.panels(["コアを固める", "外周を固める（チューブ）"], ["n", "n"]); yb = 288
    for p, core in ((a, True), (b, False)):
        x = p.x0 + 40; tower(f, x, yb, 104, 204, 12, 4 if core else 10, core); f.t(x + 52, 312, "正面", 16, "slate"); q = 176; X, Y = p.x0 + 222, 96; f.rect(X, Y, q, q, "#f4f8fb", "slate", 1.6)
        if core:
            f.rect(X + q * 0.32, Y + q * 0.32, q * 0.36, q * 0.36, "#c4d2de", "navy", 7); f.t(X + q * 0.5, Y + q * 0.5, "コア", 18, "navy", True); [f.rect(X + q * i / 4 - 4, Y + q * j / 4 - 4, 8, 8, GRAY) for i in range(5) for j in range(5) if i in (0, 4) or j in (0, 4)]
        else: f.rect(X, Y, q, q, "none", "navy", 4); n = 11; [f.rect(X + q * i / (n - 1) - 5, Y + q * j / (n - 1) - 5, 10, 10, "navy") for i in range(n) for j in range(n) if i in (0, n - 1) or j in (0, n - 1)]; f.t(X + q / 2, Y + q / 2, "広く使える", 17, "teald", True)
        f.t(X + q / 2, 296, "平面", 16, "slate"); f.t(p.cx, 340, "エレベーターや階段のまわりの壁" if core else "細かく並べた柱と梁の筒", 17.5, "navy", True)
    F.append(f)


def f12():
    f = Fig("kzk12_machigai", 444, "材料の名前と組み方の名前を分け、支えている部材を確かめましょう。", "間仕切り壁は、部屋を分けるだけの壁です。耐力壁は、地震などの力に抵抗する壁です。"); ps = f.panels(["RC造を形式の名前と思う", "壁があれば壁式と思う", "ラーメンなら壁を取れる"], ["r"] * 3, size=18.5); y = 176
    p = ps[0]; icon(f, p.x0 + 30, y, 96, 72, "rahmen", "RC"); icon(f, p.x0 + 170, y, 96, 72, "wall", "RC"); f.t(p.x0 + 78, 86, "RC造", 16.5, "navy", True); f.t(p.x0 + 218, 86, "RC造", 16.5, "navy", True)
    p = ps[1]; x, w = p.cx - 84, 168; f.rect(x, y - 80, w, 80, "#fbf6ec"); [f.line(x + w * t, y - 80, x + w * t, y, "#c9ae7c", 3.4) for t in (0.33, 0.62)]; f.line(x - 14, y + 1, x + w + 14, y + 1, "slate", 2.2); [f.rect(X, y - 80, 13, 80, CONC2, "#5f7385", 1.5) for X in (x - 6, x + w - 7)]; f.rect(x - 6, y - 80, w + 12, 13, CONC2, "#5f7385", 1.5); f.t(p.cx, 82, "間仕切り壁は、支えない", 16, "#8a6a36", True)
    p = ps[2]; x, w = p.cx - 96, 192; f.rect(x + w / 2, y - 80, w / 2, 80, "#b7c7d4", "#5f7385", 1.6); f.t(x + w * 0.75, y - 34, "耐力壁", 16.5, "navy", True); f.line(x - 14, y + 1, x + w + 14, y + 1, "slate", 2.2); [f.rect(x + w * t - 6, y - 80, 13, 80, CONC2, "#5f7385", 1.5) for t in (0, 0.5, 1)]; f.rect(x - 6, y - 80, w + 13, 13, CONC2, "#5f7385", 1.5)
    ng_ok(f, ps[0], "構造形式は RC造", ["RC造は材料の種別。", "形式はラーメンや壁式"]); ng_ok(f, ps[1], "壁が多いから壁式", ["固くつないだ柱と梁で", "支えるならラーメン"]); ng_ok(f, ps[2], "どの壁も取ってよい", ["耐力壁もある。構造図で", "確かめてから"]); F.append(f)


def f13():
    f = Fig("kzk13_mondai", 330); ps = f.panels(["A", "B", "C", "D"], ["o"] * 4, bottom=286); y = 236; w = 150
    x = ps[0].cx - w / 2; win(f, x + 10, y - 84, w - 20, 84, 4); icon(f, x, y, w, 100, "rahmen", "S", 1.3); [f.rigid(X, y - 95, 16) for X in (x + 5, x + w - 5)]
    x = ps[1].cx - w / 2; icon(f, x, y, w, 100, "brace", "S", 1.2)
    x = ps[2].cx - w / 2; f.curve([(x + w * i / 40, y - 4 - para_y(i / 40, 84)) for i in range(41)], "navy", 10); f.line(x - 20, y + 1, x + w + 20, y + 1, "slate", 2.4); [f.rect(X - 15, y - 8, 30, 16, CONC2, "#5f7385", 1.6) for X in (x, x + w)]
    x = ps[3].cx - w / 2; icon(f, x, y, w, 100, "wall", "RC"); f.t(470, 304, "A〜D の構造形式は？　おもに軸力で抵抗するのはどれ？", 19.5, "navy", True); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__":
    print("変形 mm：ラーメン", round(D_RA * 1000, 2), "ブレース", round(D_BR * 1000, 2), "比", round(D_RA / D_BR, 2)); sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
