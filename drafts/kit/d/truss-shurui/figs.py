# -*- coding: utf-8 -*-
"""トラスの種類 — 図版（軸力はすべて節点法の連立方程式で求め、色分けする）"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *
import numpy as np
F = []; TF, PF = "#cfeae3", "#ded3ee"; GRAY = "#8a9db1"          # 引張（緑）・圧縮（紫）の塗り、目立たせない部材


class Fig(Fig):
    """数式の = と × の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("×", "\\,×\\,").replace("=", "\\,=\\,").replace("÷", "\\,÷\\,"), *a, **k)


# ───── モデルと解き方 ─────
def para(n, a, h, kind):
    """平行弦トラス。n=区画の数、a=区画の幅、h=高さ、kind: P=プラット H=ハウ。部材は 下弦 n → 上弦 n → 垂直 n+1 → 斜材 n の順"""
    nd = {f"B{i}": (a * i, 0) for i in range(n + 1)}; nd.update({f"T{i}": (a * i, h) for i in range(n + 1)})
    mm = [(f"B{i}", f"B{i+1}") for i in range(n)] + [(f"T{i}", f"T{i+1}") for i in range(n)] + [(f"B{i}", f"T{i}") for i in range(n + 1)]
    for i in range(n): mm.append((f"T{i}", f"B{i+1}") if (kind == "P") == (i < n / 2) else (f"B{i}", f"T{i+1}"))
    return nd, mm


def warren(n, a, h):
    """ワーレントラス。部材は 下弦 n → 上弦 n−1 → 斜材 2n（左から）の順"""
    nd = {f"B{i}": (a * i, 0) for i in range(n + 1)}; nd.update({f"T{i}": (a * (i - 0.5), h) for i in range(1, n + 1)}); mm = [(f"B{i}", f"B{i+1}") for i in range(n)] + [(f"T{i}", f"T{i+1}") for i in range(1, n)]
    for i in range(1, n + 1): mm += [(f"B{i-1}", f"T{i}"), (f"T{i}", f"B{i}")]
    return nd, mm


def solve(nd, mm, load, pin, rol):
    """節点法の連立方程式。戻り値 = 軸力の並び（引張＋）, 反力（ピンの水平, ピンの鉛直, ローラーの鉛直）"""
    ks = list(nd); m = len(mm); A = np.zeros((2 * len(ks), m + 3)); b = np.zeros(2 * len(ks)); ix = {k: i for i, k in enumerate(ks)}
    for j, (p, q) in enumerate(mm):
        dx, dy = nd[q][0] - nd[p][0], nd[q][1] - nd[p][1]; L = math.hypot(dx, dy)
        for k, s in ((p, 1), (q, -1)): A[2 * ix[k], j] += s * dx / L; A[2 * ix[k] + 1, j] += s * dy / L
    A[2 * ix[pin], m] = A[2 * ix[pin] + 1, m + 1] = A[2 * ix[rol] + 1, m + 2] = 1
    for k, (fx, fy) in load.items(): b[2 * ix[k]] -= fx; b[2 * ix[k] + 1] -= fy
    x = np.linalg.solve(A, b); return [0.0 if abs(v) < 1e-9 else float(v) for v in x[:m]], [float(v) for v in x[m:]]


DN = lambda ks, P=10: {k: (0, -P) for k in ks}
PN, PM = para(6, 2, 2, "P"); HN, HM = para(6, 2, 2, "H"); L5 = DN([f"T{i}" for i in range(1, 6)]); PV, PR = solve(PN, PM, L5, "B0", "B6"); HV, HR = solve(HN, HM, L5, "B0", "B6")
WN, WM = warren(4, 3, 2); WV, WR = solve(WN, WM, DN(["T1", "T2", "T3", "T4"]), "B0", "B4")
KN = {"A": (0, 0), "M": (3, 0), "B": (6, 0), "C": (3, 1.5)}; KM = [("A", "M"), ("M", "B"), ("A", "C"), ("C", "B"), ("M", "C")]; KV, KR = solve(KN, KM, {"C": (0, -10), "M": (0, -4)}, "A", "B")
QN, QM = para(4, 2, 1.5, "H"); QV, QR = solve(QN, QM, DN(["T1", "T2", "T3"], 30), "B0", "B4")


def space(nx, ny, a=2.0, h=1.5):
    """立体トラス（上の格子と、半分ずらした下の格子を斜材でつなぐ）。戻り値 節点, 上弦材, 下弦材, 斜材"""
    nd = {("t", i, j): (a * i, a * j, h) for i in range(nx + 1) for j in range(ny + 1)}; nd.update({("b", i, j): (a * (i + .5), a * (j + .5), 0) for i in range(nx) for j in range(ny)})
    lat = lambda k, p, q: [((k, i, j), (k, i + 1, j)) for i in range(p - 1) for j in range(q)] + [((k, i, j), (k, i, j + 1)) for i in range(p) for j in range(q - 1)]
    return nd, lat("t", nx + 1, ny + 1), lat("b", nx, ny), [(("b", i, j), ("t", i + u, j + v)) for i in range(nx) for j in range(ny) for u in (0, 1) for v in (0, 1)]


def solve3(nd, mm, load, sup):
    """立体トラスを剛性法で解く（断面はすべて同じとする）。sup={節点:(x,y,z を止めるか)}。戻り値 軸力の並び（引張＋）, 反力"""
    ks = list(nd); ix = {k: 3 * i for i, k in enumerate(ks)}; n = 3 * len(ks); K = np.zeros((n, n)); f = np.zeros(n); D = []
    for p, q in mm:
        d = np.array(nd[q], float) - np.array(nd[p], float); L = np.linalg.norm(d); u = d / L; g = np.concatenate([-u, u]); id_ = [ix[p] + k for k in range(3)] + [ix[q] + k for k in range(3)]; K[np.ix_(id_, id_)] += np.outer(g, g) / L; D.append((id_, g / L))
    for k, w in load.items(): f[ix[k] + 2] -= w
    fix = {ix[k] + c for k, s in sup.items() for c in range(3) if s[c]}; fr = [i for i in range(n) if i not in fix]; assert np.linalg.cond(K[np.ix_(fr, fr)]) < 1e9
    U = np.zeros(n); U[fr] = np.linalg.solve(K[np.ix_(fr, fr)], f[fr]); R = K @ U - f; return [float(g @ U[i]) for i, g in D], {k: R[ix[k]:ix[k] + 3] for k in sup}


SX, SY = 5, 4; SN, ST, SB, SW = space(SX, SY); SA = ST + SB + SW
def smodel():
    """周囲の上の節点を支え、内側の上の節点に下向き 1 ずつ"""
    ed = [k for k in SN if k[0] == "t" and (k[1] in (0, SX) or k[2] in (0, SY))]; sup = {k: (k in (("t", 0, 0),), k in (("t", 0, 0), ("t", SX, 0)), True) for k in ed}
    return solve3(SN, SA, {k: 1.0 for k in SN if k[0] == "t" and k not in ed}, sup)


# ───── 部品 ─────
def sk(f, nd, mm, ox, oy, s, N=None, hi=(), w=(4, 7), base=GRAY, r=4.6):
    """hi の番号の部材だけを軸力の色で太く描く（ほかは灰色）"""
    P = lambda k: (ox + s * nd[k][0], oy - s * nd[k][1])
    for i, (a, b) in enumerate(mm):
        if i not in hi: f.line(*P(a), *P(b), base, w[0])
    for i in hi: v = N[i]; f.line(*P(mm[i][0]), *P(mm[i][1]), TENS if v > 1e-9 else COMP if v < -1e-9 else ZERO, w[1])
    for k in nd: f.circle(*P(k), r, "white", "navy", 2.2)
    return P


def dview(f, ox, oy, s, w=(3.6, 3, 1.8), cols=("navy", "slate", GRAY), model=None, r=(3.4, 2.8)):
    """立体トラスの斜めから見た図。下の格子 → 斜材 → 上の格子の順に描く"""
    nd, top, bot, web = model or (SN, ST, SB, SW); P = lambda k: (ox + s * (nd[k][0] + 0.50 * nd[k][1]), oy - s * (0.36 * nd[k][1] + nd[k][2]))
    for ms, g in ((bot, 1), (web, 2), (top, 0)):
        for p, q in sorted(ms, key=lambda m: -(nd[m[0]][1] + nd[m[1]][1])): f.line(*P(p), *P(q), cols[g], w[g], cap="round")
    for k in nd: f.circle(*P(k), r[0] if k[0] == "t" else r[1], "white" if k[0] == "t" else "slate", "navy" if k[0] == "t" else None, 1.8)
    return P


def ng_ok(f, p, ng, ok, y=(222, 290), hh=(56, 64), size=17.5):
    f.rect(p.x0 + 6, y[0] - hh[0] / 2, p.w - 12, hh[0], "#fdf1ee"); f.rect(p.x0 + 6, y[1] - hh[1] / 2, p.w - 12, hh[1], "#e9f6f2"); f.cross(p.x0 + 30, y[0], 8); f.check(p.x0 + 30, y[1], 10)
    for (Y, ls, c) in ((y[0], ng, "red"), (y[1], ok, "teald")):
        ls = [ls] if isinstance(ls, str) else ls
        for i, s in enumerate(ls): f.t(p.x0 + 52, Y + (i - (len(ls) - 1) / 2) * 25, s, size, c, True, "l", maxw=p.w - 66)


# ───── 図 ─────
def f01():
    f = Fig("trc01_ichiran", 566, "トラスの種類は、全体の形と斜材の向きで見分けます。", "色は斜めの材の力です。両端で支え、下向きの荷重が左右均等にかかるときを示します。")
    def band(x0, x1, y, s): f.rect(x0, y, x1 - x0, 34, "navy"); f.t((x0 + x1) / 2, y + 17, s, 18.5, "white", True)
    band(0, 940, 0, "平行弦トラス：上と下の材が平行"); ps = f.panels(["プラット", "ハウ", "ワーレン"], ["n"] * 3, y=34, hh=40, bottom=268); s, oy = 30, 188
    for p, (nd, mm), txt, c, nm in ((ps[0], para(4, 2, 2, "P"), "斜材が中央へ下がる", "teald", "斜材は引張"), (ps[1], para(4, 2, 2, "H"), "斜材が中央へ上がる", "purple", "斜材は圧縮"), (ps[2], warren(3, 8 / 3, 2), "斜材が W の形", "navy", "圧縮と引張が交互")):
        tk = [k for k in nd if k[0] == "T" and 0 < nd[k][0] < 8]; N, _ = solve(nd, mm, DN(tk), "B0", [k for k in nd if k[0] == "B"][-1]); hi = [i for i, (a, b) in enumerate(mm) if nd[a][0] != nd[b][0] and nd[a][1] != nd[b][1]]
        ox = p.cx - 120; P = lambda k: (ox + s * nd[k][0], oy - s * nd[k][1]); [f.load(*P(k), 18, gap=7, w=3.4) for k in tk]; f.support("pin", ox, oy + 3, s=0.7); f.support("roller", ox + 240, oy + 3, s=0.7); sk(f, nd, mm, ox, oy, s, N, hi)
        f.t(p.cx, 224, txt, 16.5); f.t(p.cx, 249, nm, 18.5, c, True)
    band(0, 458, 278, "山形トラス：屋根の形に合わせる"); band(482, 940, 278, "立体トラス：三角形を立体に組む"); f.line(470, 318, 470, 476, "line", 1.6)
    s, ox, oy = 42, 229 - 126, 422; N, _ = solve(KN, KM, {"C": (0, -10)}, "A", "B"); f.load(ox + 3 * s, oy - 1.5 * s, 18, gap=7, w=3.4); f.support("pin", ox, oy + 3, s=0.7); f.support("roller", ox + 6 * s, oy + 3, s=0.7); sk(f, KN, KM, ox, oy, s, N, (2, 3)); f.t(229, 466, "キングポストトラスなど（斜めの材は圧縮）", 16.5)
    dview(f, 590, 438, 21, (3.6, 3, 1.7), model=space(4, 3, h=1.7)); f.t(711, 466, "スペースフレームとも呼ぶ", 16.5); F.append(f)


def f02():
    f = Fig("trc02_namae", 404, "上下の材が弦材、その間をつなぐ斜材と垂直材が腹材です。", "垂直材は、束材（つかざい）とも呼びます。部材どうしをつなぐ点が節点です。")
    a, b = f.panels(["トラスの部材の名前", "まとめた呼び方"], ["n", "t"], [2.3, 1]); nd, mm = para(6, 2, 2.6, "P"); s = 43; ox, oy = a.cx - 6 * s, 248; P = lambda k: (ox + s * nd[k][0], oy - s * nd[k][1]); top = oy - 2.6 * s
    f.support("pin", ox, oy + 4); f.support("roller", ox + 12 * s, oy + 4)
    for i in sorted(range(len(mm)), key=lambda i: i < 12): f.line(*P(mm[i][0]), *P(mm[i][1]), "navy" if i < 12 else "blue", 9 if i < 12 else 5)
    for k in nd: f.circle(*P(k), 6, "white", "navy", 2.6)
    f.t(P("T2")[0] - s, top - 24, "上弦材", 20, "navy", True); f.t(P("B3")[0], oy + 28, "下弦材", 20, "navy", True); f.t(P("T1")[0] + 58, top + 28, "斜材", 18, "blue", True); f.t(P("B2")[0] + 34, oy - 24, "垂直材", 17, "blue", True)
    x, y = P("T4"); f.leader(x + 40, top - 26, x + 4, top - 4); f.t(x + 46, top - 28, "節点", 18, "slate", True, "l")
    f.line(b.cx - 60, 92, b.cx + 60, 92, "navy", 9); f.t(b.cx, 120, "弦材（げんざい）", 19, "navy", True); f.t(b.cx, 149, "上弦材 ＋ 下弦材", 17, "slate"); f.line(b.x0 + 16, 184, b.x1 - 16, 184, "line", 1.5)
    f.line(b.cx - 60, 212, b.cx + 60, 212, "blue", 5); f.t(b.cx, 240, "腹材（ふくざい）", 19, "blue", True); f.t(b.cx, 269, "斜材 ＋ 垂直材", 17, "slate"); f.t(b.cx, 295, "ウェブ材ともいう", 16, "slate"); F.append(f)


def f03():
    f = Fig("trc03_hari", 418, "弦材はフランジ、腹材はウェブと同じ役目を持っています。", "両端で支え、下向きの荷重がかかる場合です。上側は押され、下側は引っ張られます。"); a, b = f.panels(["H形鋼の梁", "トラス"], ["n", "t"]); yt, yb = 134, 262
    X, B, t = a.x0 + 48, 66, 12; f.rect(X - B / 2, yt, B, t, PF, "purple", 2); f.rect(X - B / 2, yb - t, B, t, TF, "teal", 2); f.rect(X - 4, yt + t, 8, yb - yt - 2 * t, F_Q, "blue", 2); f.t(X, yb + 20, "断面", 16, "slate")
    x0, x1 = a.x0 + 112, a.x0 + 326; f.support("pin", x0 + 6, yb + 2); f.support("roller", x1 - 6, yb + 2); f.rect(x0, yt + t, x1 - x0, yb - yt - 2 * t, F_Q, "blue", 2); f.rect(x0, yt, x1 - x0, t, PF, "purple", 2); f.rect(x0, yb - t, x1 - x0, t, TF, "teal", 2)
    h = (yb - yt - 10) / 29; nd, mm = para(4, 2, h, "P"); s = 29; ox, oy = b.x0 + 34, yb - 5; P = lambda k: (ox + s * nd[k][0], oy - s * nd[k][1])
    f.support("pin", ox, oy + 5); f.support("roller", ox + 8 * s, oy + 5)
    for i in sorted(range(len(mm)), key=lambda i: i < 8): f.line(*P(mm[i][0]), *P(mm[i][1]), "teal" if i < 4 else "purple" if i < 8 else "blue", 9 if i < 8 else 4.5)
    for k in nd: f.circle(*P(k), 5.4, "white", "navy", 2.4)
    for i in (1, 2, 3): f.load(x0 + (x1 - x0) * i / 4, yt, 34, gap=5); f.load(*P(f"T{i}"), 34, gap=8)
    f.t((x0 + x1) / 2, 80, "荷重", 17, "#b24d0c", True); f.t(P("T2")[0], 80, "荷重", 17, "#b24d0c", True)
    for x, nm in ((x1 + 14, ("上フランジ", "ウェブ", "下フランジ")), (ox + 8 * s + 26, ("上弦材", "腹材", "下弦材"))):
        for y, m, q, c in ((yt + 6, nm[0], "圧縮（押される）", "purple"), ((yt + yb) / 2, nm[1], "せん断力", "blue"), (yb - 6, nm[2], "引張（引かれる）", "teald")): f.t(x, y - 10, m, 18, c, True, "l"); f.t(x, y + 12, q, 15 if x < 470 else 16, c, a="l", maxw=(a.x1 if x < 470 else b.x1) - x)
    f.t((x0 + x1) / 2, 312, "ウェブの板でつなぐ", 16.5, "slate"); f.t(P("B2")[0], 312, "腹材でつなぐ", 16.5, "slate"); F.append(f)


def f04():
    f = Fig("trc04_hikaku", 622, "同じ荷重でも、斜材の向きで引張と圧縮が入れ替わります。", "数字は軸力〔kN〕で、小数は四捨五入した値です。右半分は、左半分と左右対称です。"); s, ox = 56, 150
    for y0, nm, tone, nd, mm, N in ((0, "プラット：斜材は引張、垂直材は圧縮", "n", PN, PM, PV), (258, "ハウ：斜材は圧縮、垂直材は引張か 0", "n", HN, HM, HV)):
        f.panels(nm, [tone], y=y0, hh=42, bottom=y0 + 250); oy = y0 + 212; top = oy - 2 * s; lab = {}
        for i in range(3): lab[i] = (f"{abs(N[i]):.0f}", 0, 17); lab[6 + i] = (f"{abs(N[6 + i]):.0f}", 0, -17)
        for i in range(4): lab[12 + i] = (f"{abs(N[12 + i]):.0f}", 17, 30 if (nm[0] == "プ") == (i < 3) else -30)
        for i in range(3): lab[19 + i] = (f"{abs(N[19 + i]):.1f}", 16, -18 if nm[0] == "プ" else 18)
        f.support("pin", ox, oy + 4, s=0.9); f.support("roller", ox + 12 * s, oy + 4, s=0.9)
        for i in range(1, 6): f.load(ox + 2 * s * i, top, 26, "10 kN", gap=8, w=4, size=16)
        truss(f, nd, mm, ox, oy, s, N, labels=lab, size=17); f.react(ox - 38, oy - 34, None, 44); f.t(ox - 52, oy - 6, "25 kN", 17, "teal", True, "r"); f.react(ox + 12 * s + 38, oy - 34, None, 44); f.t(ox + 12 * s + 52, oy - 6, "25 kN", 17, "teal", True, "l")
    legend(f, 300, 526, [(TENS, "引張", 4.5), (COMP, "圧縮", 8), (ZERO, "力が 0", 3, "7 5")], 16.5); F.append(f)


def f05():
    f = Fig("trc05_miwake", 430, "左半分を見て、中央へ下がればプラット、上がればハウです。", "全体では、斜材がプラットは V の字、ハウは「ハ」の字に並びます。"); ps = f.panels(["プラット：中央へ向かって下がる", "ハウ：中央へ向かって上がる"], ["n", "n"]); s, oy = 34, 190
    for p, nd, mm, N, c, nm, q in ((ps[0], PN, PM, PV, "teal", "V の字", "斜材は引張"), (ps[1], HN, HM, HV, "purple", "ハ の字", "斜材は圧縮")):
        ox = p.cx - 6 * s; top = oy - 2 * s; f.rect(ox - 12, top - 14, 6 * s + 10, 2 * s + 28, "#fff6dd"); f.line(p.cx, top - 30, p.cx, oy + 22, "slate", 1.8, CHAIN); f.t(ox + 3 * s, top - 32, "左半分を見る", 16.5, "slate", True); f.t(p.cx + 8, top - 32, "中央", 16, "slate", a="l"); sk(f, nd, mm, ox, oy, s, N, range(22, 25), (3.6, 5))
        for i in (19, 20, 21): A, B_ = [(ox + s * nd[k][0], oy - s * nd[k][1]) for k in mm[i]]; f.arrow(A[0] + 5, A[1] + (5 if A[1] < B_[1] else -5), B_[0] - 5, B_[1] - (5 if A[1] < B_[1] else -5), c, 6, 15)
        y1, y2, X = 238, 304, p.cx - 86; d = 1 if nm[0] == "V" else -1
        for g in (-1, 1): f.line(X + g * (25 + 19 * d), y1, X + g * (25 - 19 * d), y2, c, 11, cap="round")
        f.t(p.cx - 6, 256, nm, 23, c, True, "l"); f.t(p.cx - 6, 289, q, 19, c, True, "l")
    F.append(f)


# 図6・check.py で使う寸法：1区画 120px の正方形を、左を上へ・右を下へ 合計 34px ずらす
QA, QD = 120, 34


def f06():
    f = Fig("trc06_naze", 452, "区画がずれるとき、伸びる向きの斜材は引張、縮む向きは圧縮です。", "左半分の1区画です。ずれは大きく描いています。破線が、ずれる前の形です。"); ps = f.panels(["斜材がないと、ひし形にずれる", "下がる向き：伸びる", "上がる向き：縮む"], ["n", "t", "n"], size=19.5); a, d, cy = QA, QD, 172
    for k, p in enumerate(ps):
        x0, x1 = p.cx - a / 2, p.cx + a / 2; yt, yb = cy - a / 2, cy + a / 2; TL, TR, BR, BL = (x0, yt - d / 2), (x1, yt + d / 2), (x1, yb + d / 2), (x0, yb - d / 2); f.rect(x0, yt, a, a, "none", "slate", 1.7, dash="6 5"); f.poly([TL, TR, BR, BL], "none", "navy", 5)
        if k: f.line(x0, yt if k == 1 else yb, x1, yb if k == 1 else yt, "slate", 1.7, "6 5"); P, Q = (TL, BR) if k == 1 else (BL, TR); f.line(*P, *Q, "teal" if k == 1 else "purple", 7 if k == 1 else 9)
        for q in (TL, TR, BR, BL): f.circle(*q, 5.4, "white", "navy", 2.4)
        if not k: f.arrow(x0 - 19, cy + 34, x0 - 19, cy - 42, "teal", 5); f.arrow(x1 + 19, cy - 34, x1 + 19, cy + 42, "orange", 5); f.lines(x0 - 30, cy - 14, ["支点が", "押し", "上げる"], 16, "teald", True, "r", 1.4); f.lines(x1 + 30, cy - 14, ["荷重が", "押し", "下げる"], 16, "#b24d0c", True, "l", 1.4); f.t(p.cx, 292, "左が上へ、右が下へずれる", 17, "navy", True); f.t(p.cx, 320, "節点が回り、形を保てない", 16, "slate"); continue
        c = "teal" if k == 1 else "purple"; L0 = math.hypot(a, a); L1 = math.hypot(a, a + d if k == 1 else a - d); X = p.cx - 74
        for y, s, L, col in ((284, "前", L0, "slate"), (316, "後", L1, c)): f.t(X - 14, y, s, 16.5, col, True, "r"); f.rect(X, y - 8, L, 16, {"slate": "#f4f7fa", "teal": TF, "purple": PF}[col], col, 1.8)
        f.line(X + L0, 270, X + L0, 330, "slate", 1.3, "4 3"); f.t(p.cx, 350, "長くなる → 引張" if k == 1 else "短くなる → 圧縮", 18.5, "teald" if k == 1 else "purple", True)
    F.append(f)


WD = "#ecd9b8"
def f07():
    f = Fig("trc07_tsukaiwake", 456, "長い斜材を引張にするか、圧縮にするかで、向く材料が変わります。", "左半分の1区画を大きく描いた模式図です。区画の幅と高さは、どちらも 2 m です。"); a, b = f.panels(["プラット：鉄骨に向く", "ハウ：木と鉄の棒の組み合わせ"], ["n", "n"]); q = 160; yt, yb = 104, 264
    x0 = a.cx - q / 2 - 4; x1 = x0 + q
    for y in (yt, yb): f.line(x0 - 34, y, x1 + 34, y, GRAY, 8)
    for x in (x0, x1): f.line(x, yt, x, yb, COMP, 12)
    f.line(x0, yt, x1, yb, TENS, 5); [f.circle(x, y, 6, "white", "navy", 2.6) for x in (x0, x1) for y in (yt, yb)]
    f.t(x0 - 24, 168, "垂直材", 17.5, "purple", True, "r"); f.t(x0 - 24, 192, "圧縮", 17.5, "purple", True, "r"); f.t(x0 - 24, 216, "2 m", 16, "slate", a="r"); f.t(x0 + 100, yt + 27, "斜材 引張", 17, "teald", True); f.t(x0 + 113, yt + 52, "約2.8 m", 16, "slate")
    f.t(a.cx, 306, "長い斜材は引張。細くできる", 17.5, "teald", True); f.t(a.cx, 334, "圧縮になる垂直材は短く、座屈しにくい", 16.5, "slate")
    x0 = b.cx - q / 2 - 4; x1 = x0 + q; hw = 12; u = math.sqrt(0.5) * 11; e = 10
    A, B_ = (x0 + hw + e, yb - hw - e), (x1 - hw - e, yt + hw + e); f.poly([(A[0] - u, A[1] - u), (B_[0] - u, B_[1] - u), (B_[0] + u, B_[1] + u), (A[0] + u, A[1] + u)], WD, "#8a6a36", 2)
    for y in (yt, yb): f.rect(x0 - 36, y - hw, q + 72, 2 * hw, WD, "#8a6a36", 2)
    f.poly([(x0 + 5, yb - hw), (A[0] + u + 2, yb - hw), (A[0] + u, A[1] + u), (A[0] - u, A[1] - u), (x0 + 5, A[1] - u - 2)], "#d8bd8c", "#8a6a36", 1.6); f.poly([(x1 - 5, yt + hw), (B_[0] - u - 2, yt + hw), (B_[0] - u, B_[1] - u), (B_[0] + u, B_[1] + u), (x1 - 5, B_[1] + u + 2)], "#d8bd8c", "#8a6a36", 1.6)
    for x in (x0, x1): f.line(x, yt - hw - 12, x, yb + hw + 12, TENS, 5); [f.rect(x - 11, y - 3.5, 22, 7, "teal") for y in (yt - hw - 4, yb + hw + 4)]
    m = ((A[0] + B_[0]) / 2, (A[1] + B_[1]) / 2); [f.arrow(m[0] - g * 52, m[1] + g * 52, m[0] - g * 20, m[1] + g * 20, "purple", 4, 12) for g in (-1, 1)]
    f.t(x0 - 24, 168, "鉄の棒", 17.5, "teald", True, "r"); f.t(x0 - 24, 192, "引張", 17.5, "teald", True, "r"); f.t(x0 + 116, yb - 58, "木の斜材", 16.5, "purple", True); f.t(x0 + 122, yb - 34, "圧縮", 16.5, "purple", True)
    f.t(b.cx, 306, "木は、突き当てて押す力を伝える", 17.5, "purple", True); f.t(b.cx, 334, "引く力は、鉄の棒とナットで受ける", 16.5, "slate"); F.append(f)


def f08():
    f = Fig("trc08_warren", 416, "ワーレンの斜材は、端から中央へ、圧縮と引張が交互に並びます。", "高さ 2 m の例で、数字は軸力〔kN〕です。右半分は左右対称で、中央の斜材2本は 0 になります。"); f.panels("ワーレントラス：斜材だけをたどると W の形", ["n"]); s, ox, oy = 56, 134, 232; lab = {}
    for i in range(2): lab[i] = (f"{WV[i]:.0f}", 0, 18); lab[4 + i] = (f"{abs(WV[4 + i]):g}", 0, -18)
    for i in range(4): lab[7 + i] = (f"{abs(WV[7 + i]):g}", (-19, -23, -25, -15)[i], (-14, 14)[i % 2])
    f.support("pin", ox, oy + 4); f.support("roller", ox + 12 * s, oy + 4)
    for i in range(1, 5): f.load(ox + s * WN[f"T{i}"][0], oy - 2 * s, 30, "10 kN", gap=8, w=4, size=16.5)
    truss(f, WN, WM, ox, oy, s, WV, labels=lab, size=17); f.react(ox - 38, oy - 34, None, 44); f.t(ox - 52, oy - 6, "20 kN", 17, "teal", True, "r"); f.react(ox + 12 * s + 38, oy - 34, None, 44); f.t(ox + 12 * s + 52, oy - 6, "20 kN", 17, "teal", True, "l")
    [f.dim(ox + 3 * s * i, ox + 3 * s * (i + 1), oy + 58, "3 m") for i in range(4)]
    legend(f, 312, 316, [(TENS, "引張", 4.5), (COMP, "圧縮", 8), (ZERO, "力が 0", 3, "7 5")], 16.5); F.append(f)


def f09():
    f = Fig("trc09_kingpost", 474, "真束は、棟を支える柱ではなく、下の材を吊る引張材です。", "左は軸力〔kN〕です。右は、棟と、下の中央の節点が受ける力を示します。"); a, b = f.panels(["キングポストトラスの軸力", "節点が受ける力"], ["n", "t"], [1.62, 1]); s = 70; ox, oy = a.cx - 3 * s, 250; P = lambda k: (ox + s * KN[k][0], oy - s * KN[k][1])
    f.support("pin", ox, oy + 4); f.support("roller", ox + 6 * s, oy + 4); f.load(*P("C"), 36, "10 kN", gap=9); truss(f, KN, KM, ox, oy, s, KV, w=(9, 5)); m = P("M"); f.arrow(m[0], m[1] + 9, m[0], m[1] + 50, "orange", 4.6); f.t(m[0] + 12, m[1] + 36, "4 kN（天井の重さ）", 17, "#b24d0c", True, "l")
    f.t(ox + 1.5 * s - 22, oy - 0.75 * s - 32, "合掌", 18, "purple", True, "r"); f.t(ox + 1.5 * s - 22, oy - 0.75 * s - 9, "圧縮 約15.7", 17, "purple", True, "r"); f.t(m[0] + 12, oy - 58, "真束", 18, "teald", True, "l"); f.t(m[0] + 12, oy - 35, "引張 4", 17, "teald", True, "l"); f.t(ox + 1.55 * s, oy + 20, "陸梁　引張 14", 17.5, "teald", True)
    f.dim(ox, ox + 3 * s, oy + 82, "3 m"); f.dim(ox + 3 * s, ox + 6 * s, oy + 82, "3 m"); X = ox + 6 * s + 26; f.vdim(X, oy - 1.5 * s, oy, "1.5 m", ext=X - 14); f.line(P("C")[0] + 14, oy - 1.5 * s, X - 14, oy - 1.5 * s, "slate", 1.1, "4 4")
    c = b.cx; y1, y2 = 152, 328; r2 = 1 / math.sqrt(5); f.t(b.x0 + 8, 82, "棟", 18, "navy", True, "l"); f.arrow(c, y1 - 66, c, y1 - 12, "orange", 4.6); f.t(c + 12, y1 - 48, "10", 17, "#b24d0c", True, "l"); f.arrow(c, y1 + 11, c, y1 + 46, "teal", 4.6); f.t(c, y1 + 60, "真束が引く 4", 16.5, "teald", True)
    for g in (-1, 1): f.arrow(c + g * (12 + 70) * 2 * r2, y1 + 82 * r2, c + g * 12 * 2 * r2, y1 + 12 * r2, "purple", 5.5, 14); f.t(c + g * 96, y1 + 34, "15.7", 16.5, "purple", True)
    f.circle(c, y1, 7.5, "white", "navy", 3); f.line(b.x0 + 12, 238, b.x1 - 12, 238, "line", 1.5); f.t(b.x0 + 8, 260, "下の中央", 18, "navy", True, "l"); f.arrow(c, y2 - 11, c, y2 - 54, "teal", 4.6); f.t(c + 12, y2 - 42, "真束が引く 4", 16.5, "teald", True, "l"); f.arrow(c, y2 + 11, c, y2 + 48, "orange", 4.6); f.t(c + 12, y2 + 38, "天井 4", 16.5, "#b24d0c", True, "l")
    for g in (-1, 1): f.arrow(c + g * 11, y2, c + g * 72, y2, "teal", 5, 14); f.t(c + g * 92, y2, "14", 17, "teald", True)
    f.circle(c, y2, 7.5, "white", "navy", 3); F.append(f)


def f10():
    f = Fig("trc10_gensai", 486, "平行弦トラスの弦材の力は、曲げモーメント ÷ 高さで求めます。", "左は図4のプラットを、中央の手前で切ったものです。スパンと荷重は、右の3つとも同じです。"); a, b = f.panels(["切って、赤い点のまわりのつり合いを見る", "高さと、中央の上弦材の力"], ["n", "t"], [1.18, 1], size=19.5); s = 50; ox, oy = a.x0 + 62, 258; P = lambda x, y: (ox + s * x, oy - s * y); cut = 5
    f.support("pin", ox, oy + 4); f.react(ox, oy + 34, "25 kN", 30)
    seg = [((0, 0), (2, 0), PV[0]), ((2, 0), (4, 0), PV[1]), ((4, 0), (cut, 0), PV[2]), ((0, 2), (2, 2), PV[6]), ((2, 2), (4, 2), PV[7]), ((4, 2), (cut, 2), PV[8]), ((0, 0), (0, 2), PV[12]), ((2, 0), (2, 2), PV[13]), ((4, 0), (4, 2), PV[14]), ((0, 2), (2, 0), PV[19]), ((2, 2), (4, 0), PV[20]), ((4, 2), (cut, 1), PV[21])]
    for p, q, N in seg: f.line(*P(*p), *P(*q), ZERO if abs(N) < 1e-6 else TENS if N > 0 else COMP, 3 if abs(N) < 1e-6 else 4.5 if N > 0 else 8, "7 5" if abs(N) < 1e-6 else None)
    for x in (0, 2, 4): [f.circle(*P(x, y), 5.5, "white", "navy", 2.6) for y in (0, 2)]
    for x in (2, 4): f.load(*P(x, 2), 34, "10 kN", gap=8, w=4, size=16.5)
    c = P(cut, 0)[0]; f.line(c, P(0, 2)[1] - 26, c, oy + 20, "red", 2, "8 5"); f.arrow(c + 50, P(0, 2)[1], c + 5, P(0, 2)[1], "purple", 6, 15); f.t(c + 58, P(0, 2)[1], "N ＝ 45 kN", 18, "purple", True, "l"); f.arrow(c + 5, oy, c + 38, oy, "teal", 4.6, 11); e = P(cut, 1); f.arrow(e[0] + 4, e[1] + 4, e[0] + 26, e[1] + 26, "teal", 4, 10); B3 = P(6, 0); f.circle(*B3, 7, "red", "white", 2)
    f.vdim(P(6, 0)[0] + 24, P(0, 2)[1] + 16, oy, "2 m", ext=None); f.t(B3[0] + 13, oy + 20, "この点のまわり", 16, "red", True, "l")
    for i, (x, t) in enumerate(((4, "2 m"), (2, "4 m"), (0, "6 m"))): f.dim(P(x, 0)[0], B3[0], (oy + 40, oy + 66, oy + 104)[i], t, size=15)
    for x in (2, 4, 6): f.line(P(x, 0)[0], oy + 12, P(x, 0)[0], oy + {6: 110, 4: 46, 2: 72}[x], "slate", 1, "3 3", op=0.6)
    for i, (h, n) in enumerate(((1.5, 60), (2, 45), (3, 30))):
        nd, mm = para(6, 2, h, "P"); N, _ = solve(nd, mm, L5, "B0", "B6"); s2 = 19; x, y = b.x0 + 62, (154, 246, 362)[i]; truss(f, nd, mm, x, y, s2, N, w=(3 + abs(N[8]) / 9, 2.6), nodeR=3.2); f.vdim(x - 14, y - h * s2, y, f"{h:g} m", side="l", size=15.5, ext=x - 3); f.t(x + 12 * s2 + 18, y - h * s2 / 2, f"{abs(N[8]):.0f} kN", 21, "purple", True, "l")
    F.append(f)


def f11():
    f = Fig("trc11_rittai", 482, "立体トラスを周囲で支えると、縦と横の2方向に力を流せます。", "左は、下向きの荷重を均等にかけた例です。右は屋根を真上から見た図で、■は柱です。"); a, b = f.panels(["立体トラスの形", "力の流れ方の違い"], ["n", "t"], [1.35, 1]); N, _ = smodel()
    P = dview(f, a.x0 + 44, 292, 34, (5, 4, 1.8), ("purple", "teal", GRAY)); f.t(a.x0 + 24, 90, "上の格子（圧縮）", 18, "purple", True, "l"); f.leader(a.x0 + 62, 104, *P(("t", 0, 3))); f.t(a.x0 + 140, 336, "下の格子（引張）", 18, "teald", True, "l"); f.leader(a.x0 + 212, 323, *[(u + v) / 2 for u, v in zip(P(("b", 1, 0)), P(("b", 2, 0)))]); f.t(a.x0 + 330, 336, "間をつなぐ斜材", 18, "slate", True, "l"); f.leader(a.x0 + 390, 323, *[(u + v) / 2 for u, v in zip(P(("b", 4, 0)), P(("t", 4, 0)))])
    X, w, h = b.cx - 82, 164, 96
    for y, two, nm in ((104, False, "平面のトラスを並べる：1方向"), (270, True, "立体トラス：2方向")):
        f.t(b.cx, y - (24 if not two else 38), nm, 17.5, "navy" if not two else "teald", True); f.rect(X, y, w, h, "#f4f7fa", "slate", 1.8)
        if two:
            for i in range(1, 6): f.line(X + w * i / 6, y, X + w * i / 6, y + h, GRAY, 1.8)
        for i in range(0, 5): f.line(X, y + h * i / 4, X + w, y + h * i / 4, "navy" if not two else GRAY, 3.6 if not two else 1.8)
        for g in (-1, 1):
            f.arrow(b.cx + g * 26, y + h / 2, b.cx + g * (w / 2 + 34), y + h / 2, "orange", 5)
            if two: f.arrow(b.cx, y + h / 2 + g * 12, b.cx, y + h / 2 + g * (h / 2 + 24), "orange", 5)
        for i in range(0, 5):
            for g in (0, 1): f.rect(X + w * g - 5, y + h * i / 4 - 5, 10, 10, "navy")
        if two:
            for i in range(1, 4):
                for g in (0, 1): f.rect(X + w * i / 4 - 5, y + h * g - 5, 10, 10, "navy")
    F.append(f)


def f12():
    f = Fig("trc12_machigai", 440, "見る場所、力の向き、荷重の位置を確かめてから判断します。", "色は斜材の力で、緑が引張、紫が圧縮です。"); ps = f.panels(["右半分の傾きで決める", "上向きの力でも同じと思う", "節点の間に荷重をかける"], ["r"] * 3, size=18.5); nd, mm = para(4, 2, 2.2, "P"); s, oy = 27, 158; T3 = ["T1", "T2", "T3"]; dia = range(13, 17)
    for k, p in enumerate(ps[:2]):
        N, _ = solve(nd, mm, DN(T3, 10 if k == 0 else -10), "B0", "B4"); ox = p.cx - 4 * s; P = lambda q: (ox + s * nd[q][0], oy - s * nd[q][1])
        if k == 0: f.rect(p.cx + 3, oy - 2.2 * s - 12, 4 * s + 8, 2.2 * s + 24, "#fff6dd"); f.t(p.cx + 2 * s + 4, 80, "右半分", 16, "slate", True)
        sk(f, nd, mm, ox, oy, s, N, dia, (3.6, 6)); f.support("pin", ox, oy + 3, s=0.7); f.support("roller", ox + 8 * s, oy + 3, s=0.7)
        if k == 1: [f.arrow(P(q)[0], P(q)[1] - 7, P(q)[0], P(q)[1] - 30, "orange", 4, 11) for q in T3]; f.t(P("T3")[0] + 14, 82, "吹き上げ", 16, "#b24d0c", True, "l", maxw=p.x1 - P("T3")[0] - 14)
    p = ps[2]; q = 100; x0, yt = p.cx - 100, oy - 62; 
    for i in range(2): f.line(x0 + q * i, yt, x0 + q * (i + 1), oy, GRAY, 3.6)
    f.line(x0, oy, x0 + 2 * q, oy, GRAY, 3.6); [f.line(x0 + q * i, yt, x0 + q * i, oy, GRAY, 3.6) for i in range(3)]; f.line(x0, yt, x0 + q, yt, "navy", 5)
    bend = [(x0 + q + q * t / 24, yt + 15 * (3 * (t / 24 if t <= 12 else 1 - t / 24) - 4 * (t / 24 if t <= 12 else 1 - t / 24) ** 3)) for t in range(25)]; f.line(x0 + q, yt, x0 + 2 * q, yt, "navy", 5); f.curve(bend, "orange", 3, "7 4"); f.load(x0 + 1.5 * q, yt, 28, gap=5); [f.circle(x0 + q * i, y, 4.6, "white", "navy", 2.2) for i in range(3) for y in (yt, oy)]; f.t(x0 + 1.5 * q + 12, 72, "途中の荷重", 16, "#b24d0c", True, "l", maxw=90)
    ng_ok(f, ps[0], "右上がりだからハウ", ["中央へ向かって下がるので", "プラット"]); ng_ok(f, ps[1], "プラットはいつも引張", ["上向きの力では、", "斜材は圧縮に変わる"]); ng_ok(f, ps[2], "途中に載せても軸力だけ", ["節点にかける。途中なら", "曲げも計算する"]); F.append(f)


def f13():
    f = Fig("trc13_mondai", 366); p, = f.panels("練習問題：トラスの名前と、弦材の力を答えよう", ["o"], bottom=366); s, oy = 66, 238; ox = p.cx - 4 * s; P = lambda k: (ox + s * QN[k][0], oy - s * QN[k][1])
    f.support("pin", ox, oy + 4); f.support("roller", ox + 8 * s, oy + 4)
    for i, (a, b) in enumerate(QM): f.line(*P(a), *P(b), "navy", 6)
    f.line(*P("B1"), *P("B2"), "red", 9); [f.circle(*P(k), 5.6, "white", "navy", 2.6) for k in QN]; [f.load(*P(f"T{i}"), 32, "30 kN", gap=8) for i in (1, 2, 3)]; f.t(ox + 3 * s, oy + 22, "A", 21, "red", True)
    f.dim(ox, ox + 4 * s, oy + 58, "2 m × 2"); f.dim(ox + 4 * s, ox + 8 * s, oy + 58, "2 m × 2"); X = ox + 8 * s + 34; f.vdim(X, oy - 1.5 * s, oy, "1.5 m", ext=X - 22); f.t(p.cx, 340, "（1）名前と、斜材の力の種類は？　（2）赤い下弦材 A の力は何 kN？", 19, "navy", True); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__":
    for nm, N, g in (("P", PV, 6), ("H", HV, 6)): print(nm, "下弦", [round(v, 2) for v in N[:g]], "上弦", [round(v, 2) for v in N[g:2 * g]], "垂直", [round(v, 2) for v in N[2 * g:3 * g + 1]], "斜材", [round(v, 2) for v in N[3 * g + 1:]])
    print("W", [round(v, 2) for v in WV], "K", [round(v, 3) for v in KV], "Q", [round(v, 2) for v in QV])
    sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
