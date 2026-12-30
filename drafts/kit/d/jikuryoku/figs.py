# -*- coding: utf-8 -*-
"""軸力 — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from kb import *
from mech import Frame, val
F = []
NM2 = "\\,N/mm^2"


# ── この草案だけの部品 ──
def bar(f, x0, x1, y, h=26, cut="", fill=STEEL):
    """横向きの部材。cut に 'l' 'r' を入れると、その端を切り口（赤い線）にする"""
    f.rect(x0, y - h / 2, x1 - x0, h, fill, "navy", 2.2)
    for k, x in (("l", x0), ("r", x1)):
        if k in cut: f.line(x, y - h / 2 - 5, x, y + h / 2 + 5, "red", 3)


def sdim(f, x0, x1, y, ext, c="slate"):
    """文字を外に出す短い寸法線"""
    for x in (x0, x1): f.line(x, ext, x, y + 5, c, 1.1, op=0.7)
    f.arrow(x0, y, x1, y, c, 1.6, 8, both=True)


def puller(f, x, y, s, h=92, c="slate"):
    """綱を引く人。(x,y)=足元、s=-1 なら左へ体を倒す。戻り値=手の位置"""
    w = h * 0.08; hip, sh, hd = (x + s * h * 0.2, y - h * 0.42), (x + s * h * 0.36, y - h * 0.7), (x + s * h * 0.42, y - h * 0.87); hand = (x - s * h * 0.02, y - h * 0.62)
    f.circle(*hd, round(h * 0.1, 1), "slate", None); f.line(*sh, *hip, c, w * 1.7, cap="round"); f.line(*hip, x - s * h * 0.02, y - w * 0.4, c, w, cap="round"); f.line(*hip, x + s * h * 0.2, y - w * 0.4, c, w, cap="round"); f.line(*sh, *hand, c, w, cap="round")
    return hand


def buckled(f, x, yt, yb, w, amp, fill=STEEL, c="navy"):
    """両端を横に動かないようにした柱が座屈した形（正弦の半波）"""
    n = 40; H = yb - yt; L, R = [], []
    for i in range(n + 1):
        s = i / n; X = x + amp * math.sin(math.pi * s); k = amp * math.pi / H * math.cos(math.pi * s); q = math.hypot(1, k)
        L.append((X - w / 2 / q, yt + H * s + w / 2 * k / q)); R.append((X + w / 2 / q, yt + H * s - w / 2 * k / q))
    f.poly(L + R[::-1], fill, c, 2.2)


def pinned(f, x, yt, yb, w, amp, s=1.0, r=7):
    """下端の中心をピン支点、上端をローラー（横だけ止める）で支えた柱。支点・材軸・上端の中心は同じ鉛直線上。amp=0 なら真っすぐ"""
    H = yb - yt; k = amp * math.pi / H; q = math.hypot(1, k); f.support("pin", x, yb, s=s)
    if amp: f.line(x, yt, x, yb, "slate", 1.8, "7 5"); buckled(f, x, yt, yb, w, amp)
    else: f.rect(x - w / 2, yt, w, H, STEEL, "navy", 2.2)
    f.node(x, yb, 6 * s); X = x - w / 2 / q - r - 1.5; Y = yt + w / 2 * k / q + (0 if amp else r); f.circle(X, Y, r, "white", "navy", 2); f.hatch(X - r - 1, Y, 36 * s, side="l")


def tower():
    """3階建ての柱。上から 屋根・3階の床・2階の床 で 200 kN ずつ載る"""
    fr = Frame()
    for k in range(4): fr.node(str(k), 0, k)
    for k in range(3): fr.member(f"c{k + 1}", str(k), str(k + 1)); fr.nodal(str(k + 1), fy=-200)
    fr.support("0", "fix"); return fr.solve()


TN = {"A": (0, 0), "B": (2, 0), "C": (4, 0), "D": (6, 0), "p": (1, 1.5), "q": (3, 1.5), "r": (5, 1.5)}
TM = [("A", "B"), ("B", "C"), ("C", "D"), ("p", "q"), ("q", "r"), ("A", "p"), ("p", "B"), ("B", "q"), ("q", "C"), ("C", "r"), ("r", "D")]
def trussN():
    fr = Frame()
    for k, (x, y) in TN.items(): fr.node(k, x, y)
    for i, (a, b) in enumerate(TM): fr.member(str(i), a, b, hinge_i=True, hinge_j=True)
    fr.support("A", "pin").support("D", "roller")
    for k in "pqr": fr.nodal(k, fy=-10)
    r = fr.solve(); return [val(r, str(i), "N", 0.5) for i in range(len(TM))]


def f01():
    f = Fig("jkr01_toha", 474, "部材の長さ方向に働く力が「軸力」です。引けば引張力、押せば圧縮力です。", "一点鎖線は材軸（部材の中心を通る、長さ方向の線）です。軸力は、この線に沿って働きます。")
    a, b = f.panels(["綱引きの綱は「引張力」", "椅子の脚は「圧縮力」"], ["t", "n"]); y = 200
    f.hatch(a.cx, y, a.w - 40); p = puller(f, a.x0 + 100, y - 2, -1); q = puller(f, a.x1 - 100, y - 2, 1); f.line(*p, *q, "#b08a4a", 6, cap="round"); f.t(a.cx, p[1] - 24, "綱は引き伸ばされる", 17, "teald", True)
    y = 292; f.t(a.cx, 244, "綱の一部を取り出すと", 16, "slate"); bar(f, a.cx - 110, a.cx + 110, y); f.line(a.cx - 140, y, a.cx + 140, y, "slate", 1.5, CHAIN)
    f.arrow(a.cx - 146, y, a.cx - 206, y, "teal", 5); f.arrow(a.cx + 146, y, a.cx + 206, y, "teal", 5); f.t(a.cx - 176, y - 26, "引張力", 18, "teald", True); f.t(a.cx + 176, y - 26, "引張力", 18, "teald", True); f.t(a.cx, y + 38, "外へ引かれる → 伸びる", 17, "teald", True)
    x = b.x0 + 130; f.hatch(x, 330, 200)
    for xx in (x - 62, x + 48): f.rect(xx, 208, 14, 121, WOOD, "#8a6a3a", 2)
    f.rect(x - 78, 192, 156, 16, WOOD, "#8a6a3a", 2.2); f.rect(x - 40, 132, 80, 59, "#fbe3d2", "orange", 2.2); f.t(x, 161, "荷物", 17, "#b24d0c", True); f.load(x, 130, 34, "重さ")
    x2 = b.x1 - 96; f.line(b.x0 + 206, 270, x2 - 30, 226, "slate", 1.4, "5 5"); f.t(x2, 84, "脚を取り出すと", 16, "slate"); f.rect(x2 - 13, 168, 26, 100, STEEL, "navy", 2.2); f.line(x2, 156, x2, 280, "slate", 1.5, CHAIN)
    f.arrow(x2, 108, x2, 156, "purple", 5); f.arrow(x2, 328, x2, 280, "purple", 5); f.t(x2 + 14, 128, "圧縮力", 18, "purple", True, "l"); f.t(x2 + 14, 308, "圧縮力", 18, "purple", True, "l"); f.t(x2 - 24, 194, "縮む", 17, "purple", True, "r"); F.append(f)


def f02():
    f = Fig("jkr02_kirikuchi", 566, "部材側の切り口から離れる矢印は引張力、切り口を押す矢印は圧縮力です。", "左右どちらの部材を見ても、答えは同じになります。符号は、引張を＋、圧縮を−とするのが一般的です。")
    for p, ten, c, cc in zip(f.panels(["引張力（＋）", "圧縮力（−）"], ["t", "n"]), (1, 0), ("teal", "purple"), ("teald", "purple")):
        y = 122; bar(f, p.x0 + 90, p.x1 - 90, y); f.line(p.cx, y - 36, p.cx, y + 36, "red", 2.4, "6 5"); f.t(p.cx + 10, y + 32, "ここで切る", 16, "red", True, "l")
        for s, x in ((-1, p.x0 + 84), (1, p.x1 - 84)): f.arrow(*((x, y, x + s * 50, y) if ten else (x + s * 50, y, x, y)), "orange", 4.6); f.t(x + s * 26, y - 24, "P", 18, "orange", True)
        y = 244; bar(f, p.x0 + 78, p.x0 + 162, y, cut="r"); bar(f, p.x1 - 162, p.x1 - 78, y, cut="l")
        for s, x in ((-1, p.x0 + 72), (1, p.x1 - 72)): f.arrow(*((x, y, x + s * 50, y) if ten else (x + s * 50, y, x, y)), "orange", 4.6); f.t(x + s * 26, y - 24, "P", 18, "orange", True)
        for s, x in ((1, p.x0 + 167), (-1, p.x1 - 167)): f.arrow(*((x, y, x + s * 48, y) if ten else (x + s * 48, y, x, y)), c, 5.2); f.t(x + s * 26, y - 25, "N", 20, c, True)
        f.t(p.x0 + 118, y + 34, "左側の部材", 15.5, "slate"); f.t(p.x1 - 118, y + 34, "右側の部材", 15.5, "slate")
        f.t(p.cx, 324, "N は、切り口から離れる向き" if ten else "N は、切り口を押す向き", 18.5, cc, True)
        f.line(p.x0 + 20, 352, p.x1 - 20, 352, "line", 1.3); f.t(p.cx, 376, "節点側で描くと（トラスの図など）", 16, "slate"); y = 414; X0, X1 = p.x0 + 90, p.x1 - 90; f.mem((X0, y), (X1, y), 3, "#9fb3c6")
        for s, x in ((1, X0), (-1, X1)): f.arrow(*((x + s * 9, y, x + s * 66, y) if ten else (x + s * 66, y, x + s * 9, y)), c, 5); f.node(x, y); f.t(x - s * 14, y, "節点", 15, "navy", a="r" if s > 0 else "l")
        f.t(p.cx, 452, "矢印は、節点を引く向き" if ten else "矢印は、節点を押す向き", 17, cc, True)
    F.append(f)


def f03():
    f = Fig("jkr03_nzu", 494, "柱の軸力は、上の階の荷重が足されて、下の階ほど大きくなります。", "柱の自重は省いています。N図の − は圧縮を表し、図の横幅が力の大きさです。")
    a, b = f.panels(["各階から 200 kN ずつ載る柱", "軸力図（N図）"], ["n", "t"]); r = tower(); x = a.cx - 20; ys = [138, 217, 296, 375]
    f.line(x, ys[0], x, ys[3], "navy", 9)
    for i, y in enumerate(ys[:3]):
        f.line(x - 74, y, x + 74, y, "navy", 7)
        for s in (-1, 1): f.load(x + s * 46, y, 26, w=4, gap=5)
        f.t(x + 88, y - 12, "200 kN", 18, "orange", True, "l"); f.t(x + 88, y + 11, "（左右の合計）" if i == 0 else ("（3階の床から）" if i == 1 else "（2階の床から）"), 14.5, "slate", a="l"); f.t(x - 14, y + 24, f"{3 - i}階の柱", 16, "navy", True, "r")
    f.t(x + 88, ys[0] - 36, "屋根から", 14.5, "slate", a="l"); f.support("fix", x, ys[3])
    xb = b.x0 + 100; k = 200 / 600; N = [val(r, f"c{3 - i}", "N", 0.5) for i in range(3)]; pts = [(xb, ys[0])]
    for i, v in enumerate(N): pts += [(xb - v * k, ys[i]), (xb - v * k, ys[i + 1])]
    f.poly(pts + [(xb, ys[3])], F_N, "purple", 2.4); f.line(xb, ys[0], xb, ys[3], "navy", 5)
    for i, v in enumerate(N):
        f.t(xb - 14, (ys[i] + ys[i + 1]) / 2, f"{3 - i}階の柱", 16, "navy", True, "r"); f.t(xb - v * k + 12, (ys[i] + ys[i + 1]) / 2 - 12, f"−{abs(v):.0f} kN", 19, "purple", True, "l"); f.t(xb - v * k + 12, (ys[i] + ys[i + 1]) / 2 + 14, ("200", "200 ＋ 200", "400 ＋ 200")[i], 15.5, "slate", a="l")
        if i: f.line(xb, ys[i], xb - N[i - 1] * k, ys[i], "purple", 1.2, "4 4")
    f.t(xb + 100, 100, "すべて圧縮", 17, "purple", True); F.append(f)


def f04():
    f = Fig("jkr04_suichoku", 408, "軸力を 1 mm^2 あたりに直すと、垂直応力度 σ（シグマ）になります。", "「垂直」は断面に対する向きのことです。地面に対する向き（鉛直）ではありません。")
    a, b, c = f.panels(["軸力 N", "垂直応力度 σ", "「垂直」の意味"], ["n", "t", "n"]); y = 162
    bar(f, a.x0 + 30, a.x0 + 156, y, 78, "r"); f.arrow(a.x0 + 162, y, a.x0 + 246, y, "teal", 8, 20); f.t(a.x0 + 204, y - 32, "N", 21, "teal", True); f.t(a.x0 + 156, 100, "切り口", 16, "red", True); f.t(a.cx, 244, "切り口全体の合計", 18, "navy", True); f.t(a.cx, 276, "単位は kN", 17, "slate")
    bar(f, b.x0 + 30, b.x0 + 156, y, 78, "r")
    for i in range(6): f.arrow(b.x0 + 161, y - 32.5 + 13 * i, b.x0 + 220, y - 32.5 + 13 * i, "teal", 2.6, 9)
    f.t(b.x0 + 246, y, "σ", 24, "teal", True); f.t(b.cx, 244, "1 mm^2 あたりの力", 18, "teald", True); f.t(b.cx, 276, "単位は N/mm^2", 17, "slate")
    th = math.radians(35); u, v = (math.cos(th), -math.sin(th)), (math.sin(th), math.cos(th)); O = (c.x0 + 160, 152); h, L = 26, 128; P = lambda s, t: (O[0] + u[0] * s + v[0] * t, O[1] + u[1] * s + v[1] * t)
    f.poly([P(0, -h), P(0, h), P(-L, h), P(-L, -h)], STEEL, "navy", 2.2); f.line(*P(0, -h - 5), *P(0, h + 5), "red", 3)
    for t in (-19.5, -6.5, 6.5, 19.5): f.arrow(*P(5, t), *P(56, t), "teal", 2.6, 9)
    f.curve([P(0, h + 5), P(0, h + 24)], "red", 1.6, "4 3"); f.curve([P(11, h + 5), P(11, h + 16), P(0, h + 16)], "red", 2); f.line(*P(0, h + 5), *P(30, h + 5), "red", 1.6, "4 3"); f.t(P(30, h + 14)[0] + 8, P(30, h + 14)[1] + 8, "直角", 16, "red", True, "l")
    f.t(c.cx, 264, "斜めの部材でも", 17, "slate"); f.t(c.cx, 290, "断面に対して垂直に働く", 17, "navy", True); F.append(f)


def f05():
    f = Fig("jkr05_reidai", 506, "引張も圧縮も、軸力を断面積で割れば応力度が求められます。", "1 kN ＝ 1000 N に直して割ります。柱の値は、鉄筋の負担を無視した平均です。")
    a, b = f.panels(["例1　丸鋼を引く（引張応力度）", "例2　柱を押す（圧縮応力度）"], ["t", "n"]); y = 124
    bar(f, a.x0 + 100, a.x1 - 100, y, 14); f.arrow(a.x0 + 94, y, a.x0 + 38, y, "orange", 5); f.arrow(a.x1 - 94, y, a.x1 - 38, y, "orange", 5); f.t(a.x0 + 66, y - 26, "40 kN", 18, "orange", True); f.t(a.x1 - 66, y - 26, "40 kN", 18, "orange", True); f.t(a.cx, y - 26, "丸鋼（丸い棒）", 16, "slate")
    f.circle(a.cx, 208, 38, STEEL, "navy", 2.4); sdim(f, a.cx - 38, a.cx + 38, 266, 212); f.t(a.cx, 286, "直径 20 mm", 16, "slate"); f.t(a.cx - 54, 208, "断面", 16, "navy", True, "r")
    f.eq(a.cx, 326, "A = \\frac{3.14 \\times 20 \\times 20}{4} = 314\\,mm^2", 19); f.eq(a.cx, 382, "\\sigma = \\frac{40000}{314} \\approx 127" + NM2, 21, "teal")
    x = b.x0 + 130; f.load(x, 136, 32, "2160 kN"); f.rect(x - 22, 138, 44, 132, CONC, "navy", 2.4); f.hatch(x, 271, 120); f.t(x - 34, 204, "柱", 17, "navy", True, "r")
    X = b.x1 - 170; f.rect(X - 38, 142, 76, 76, CONC, "navy", 2.4); f.t(X, 120, "断面", 16, "navy", True); sdim(f, X - 38, X + 38, 244, 224); f.t(X, 264, "600 mm", 16, "slate"); f.vdim(X + 58, 142, 218, "600 mm", ext=X + 42)
    f.eq(b.cx, 326, "A = 600 \\times 600 = 360000\\,mm^2", 19); f.eq(b.cx, 382, "\\sigma = \\frac{2160000}{360000} = 6.0" + NM2, 21, "purple"); F.append(f)


def plate(f, x0, x1, yc, cutx, h=100):
    f.rect(x0, yc - h / 2, x1 - x0, h, STEEL, "navy", 2.2); xc = (x0 + x1) / 2; f.circle(xc, yc, 11, "white", "navy", 2.2)
    f.arrow(x0 - 6, yc, x0 - 52, yc, "orange", 5); f.arrow(x1 + 6, yc, x1 + 52, yc, "orange", 5); f.line(cutx, yc - h / 2 - 12, cutx, yc + h / 2 + 12, "red", 2.6, "7 5"); return xc


def f06():
    f = Fig("jkr06_ana", 506, "引張材は、いちばん断面が小さくなる「孔の位置」で応力度を確かめます。", "同じ 90 kN を、残る部分だけで受けます。σ は、切った断面の平均の値です。")
    a, b = f.panels(["孔のない位置で切る", "孔の位置で切る"], ["n", "o"]); s = 2.4
    for p, hole in ((a, 0), (b, 1)):
        x0, x1 = p.x0 + 76, p.x1 - 76; xc = (x0 + x1) / 2; plate(f, x0, x1, 156, xc if hole else x0 + 60); f.t(p.x0 + 36, 128, "90 kN", 16.5, "orange", True); f.t(p.x1 - 36, 128, "90 kN", 16.5, "orange", True)
        if not hole: f.t(xc + 20, 156, "直径 22 mm の孔", 15, "slate", a="l")
        X = p.cx - 50 * s; y = 254; hh = 9 * s
        f.t(p.cx, 230, "切り口の形", 16, "red", True)
        for u, v in (((0, 39), (61, 100)) if hole else ((0, 100),)): f.rect(X + u * s, y, (v - u) * s, hh, STEEL, "navy", 2.2)
        f.vdim(X + 100 * s + 14, y, y + hh, "9 mm", size=15.5)
        if hole: f.dim(X, X + 39 * s, y + 42, "39 mm", ext=y + hh + 4, size=15.5); sdim(f, X + 39 * s, X + 61 * s, y + 42, y + hh + 4); f.t(X + 50 * s, y + 60, "22 mm", 15.5, "slate"); f.dim(X + 61 * s, X + 100 * s, y + 42, "39 mm", ext=y + hh + 4, size=15.5)
        else: f.dim(X, X + 100 * s, y + 42, "100 mm", ext=y + hh + 4, size=15.5)
        f.eq(p.cx, 344, "A = (100 - 22) \\times 9 = 702\\,mm^2" if hole else "A = 100 \\times 9 = 900\\,mm^2", 19); f.eq(p.cx, 390, "\\sigma = \\frac{90000}{702} \\approx 128" + NM2 if hole else "\\sigma = \\frac{90000}{900} = 100" + NM2, 20, "orange" if hole else "navy")
    F.append(f)


def f07():
    f = Fig("jkr07_zakutsu", 484, "細長い圧縮材は、材料の強さに達する前に、横へ曲がって壊れることがあります。", "この現象が座屈（ざくつ）です。同じ断面でも、長いほど起こりやすくなります。")
    a, b = f.panels(["短い柱", "細長い柱"], ["n", "r"]); yb = 361; w = 24
    x = a.x0 + 150; f.rect(x - w / 2, yb - 76, w, 76, STEEL, "navy", 2.2); f.hatch(x, yb, 130); f.load(x, yb - 77, 46, "N", "purple", 5.2); f.lines(a.x0 + 236, 232, ["材料の強さで", "決まりやすい"], 18, "navy", True, "l"); f.t(a.x0 + 236, 294, "σ ＝ N/A で確かめる", 16, "slate", a="l")
    x = b.x0 + 150; yt = 126; yb = 340; pinned(f, x, yt, yb, w, 38); f.t(x - 42, yt + 6, "横へ動かない", 15, "slate", a="r"); f.t(x + 34, yb + 12, "ピン支点（回転できる）", 15, "slate", a="l"); f.load(x, yt - 1, 34, "N", "purple", 5.2, lside="r"); f.arrow(x + 58, (yt + yb) / 2, x + 92, (yt + yb) / 2, "red", 4)
    f.lines(b.x0 + 256, 224, ["横に曲がって", "壊れる（座屈）"], 18, "red", True, "l"); f.t(b.x0 + 256, 286, "点線：もとの位置", 16, "slate", a="l")
    for p, xx in ((a, a.x1 - 60), (b, b.x1 - 60)): f.rect(xx - 12, 112, 24, 24, STEEL, "navy", 2.2); f.t(xx - 24, 124, "断面は同じ", 16, "slate", a="r")
    F.append(f)


def f08():
    f = Fig("jkr08_nobi", 422, "伸びは δ ＝ NL/(EA) で求めます。長さ 4 m の鋼の棒で、約 2.5 mm です。", "図の伸びは、見やすいように大きく描いています。圧縮のときは、同じ式で縮む量が求められます。")
    a, b = f.panels(["40 kN で引く前と、引いたあと", "伸びの計算"], ["n", "t"], [1.2, 1]); X0, X1 = a.x0 + 46, a.x0 + 346; d = 40
    for y in (112, 230): f.hatch(X0, y, 52, side="l")
    bar(f, X0, X1, 112, 16); f.t((X0 + X1) / 2, 84, "引く前", 16.5, "navy", True); f.dim(X0, X1, 154, "L ＝ 4 m", ext=126)
    bar(f, X0, X1 + d, 230, 14, fill="#d8efe9"); f.t((X0 + X1) / 2, 202, "引いたあと", 16.5, "teald", True); f.arrow(X1 + d + 6, 230, X1 + d + 62, 230, "orange", 5); f.t(X1 + d + 36, 204, "40 kN", 18, "orange", True)
    f.line(X1, 122, X1, 284, "slate", 1.4, "5 5"); sdim(f, X1, X1 + d, 272, 242, "red"); f.t(X1 + d / 2, 298, "伸び δ", 18, "red", True); f.t(X0 + 4, 272, "直径 20 mm の丸鋼", 16, "slate", a="l")
    f.eq(b.cx, 112, "\\delta = \\frac{NL}{EA}", 24, "teal"); f.eq(b.cx, 200, "\\delta = \\frac{40000 \\times 4000}{205000 \\times 314}", 21); f.eq(b.cx, 268, "\\delta \\approx 2.5\\,mm", 23, "teal"); f.t(b.cx, 306, "力は N、長さは mm にそろえる", 16, "slate"); F.append(f)


def f09():
    f = Fig("jkr09_buzai", 420, "柱・ブレース・トラス・アーチ・ケーブルは、軸力を主に受ける部材です。", "紫＝圧縮、緑＝引張。形が荷重に合ったアーチとケーブルを描いています。荷重が変われば力も変わります。")
    a, b, c, d = f.panels(["柱とブレース", "トラス", "アーチ", "ケーブル"], gap=16, size=19); yb = 236
    x0, x1, yt = a.x0 + 66, a.x1 - 30, 142; f.udl(x0, x1, yt - 6, 20); f.mem((x0, yb), (x0, yt), 9, "purple"); f.mem((x1, yb), (x1, yt), 9, "purple"); f.mem((x0, yb), (x1, yt), 5, "teal"); f.mem((x0, yt), (x1, yt), 7)
    f.hload(x0, yt, 34, None)
    for x in (x0, x1): f.support("pin", x, yb, s=0.85)
    f.t(a.x0 + 29, yt + 24, "水平力", 14.5, "orange", True); f.t(a.cx, 88, "紺の梁は曲げが主役", 15, "navy", True); f.t(a.cx, 282, "柱は圧縮", 16.5, "purple", True); f.t(a.cx, 308, "図のブレースは引張", 16.5, "teald", True)
    s = 26; ox = b.cx - 3 * s; P = truss(f, TN, TM, ox, 212, s, trussN(), w=(7, 4.5), nodeR=5); f.support("pin", *P("A"), s=0.8); f.support("roller", *P("D"), s=0.8)
    for k in "pqr": f.load(*P(k), 34, w=4)
    f.t(b.cx, 88, "斜めの材は位置で変わる", 15, "slate"); f.t(b.cx, 282, "上弦材（上側）は圧縮", 16.5, "purple", True); f.t(b.cx, 308, "下弦材（下側）は引張", 16.5, "teald", True)
    for p, sg, col in ((c, 1, "purple"), (d, -1, "teal")):
        X0, X1 = p.x0 + 26, p.x1 - 26; n = 40; h = 74; Y0 = 212 if sg > 0 else 128; g = lambda t: Y0 - sg * 4 * h * t * (1 - t); f.curve([(X0 + (X1 - X0) * i / n, g(i / n)) for i in range(n + 1)], col, 8 if sg > 0 else 5)
        for t in (0.17, 0.335, 0.5, 0.665, 0.83): f.load(X0 + (X1 - X0) * t, g(t), 22, w=3.4, gap=6)
        for x, sd in ((X0, "l"), (X1, "r")):
            if sg > 0: f.support("pin", x, Y0, s=0.85)
            else: f.hatch(x, Y0, 44, side=sd)
        f.t(p.cx, 282, "全体が圧縮" if sg > 0 else "全体が引張", 16.5, "purple" if sg > 0 else "teald", True); f.t(p.cx, 308, "上に凸の曲線" if sg > 0 else "下に垂れた曲線", 15.5, "slate")
    F.append(f)


def f10():
    f = Fig("jkr10_hanryoku", 486, "軸力は部材の中の力（内力）、反力は支点が支える力（外力）です。", "この柱では、軸力も反力も 600 kN です。大きさが同じでも、働く場所と意味が違います。")
    a, b = f.panels(["柱を途中で切ると、軸力が見える", "支点を見ると、反力が見える"], ["n", "t"]); yt, yb = 130, 340
    x = a.x0 + 130; f.load(x, yt, 34, "600 kN"); f.rect(x - 15, yt, 30, 96, STEEL, "navy", 2.2); f.line(x - 24, yt + 97, x + 24, yt + 97, "red", 3); f.arrow(x, yt + 148, x, yt + 102, "purple", 5.2); f.rect(x - 15, yt + 154, 30, yb - yt - 154, "#f3f6f8", "#aebccb", 1.8, dash="5 4"); f.hatch(x, yb, 110, "#aebccb")
    f.t(x + 40, yt + 97, "切り口", 16, "red", True, "l"); f.t(x + 40, yt + 126, "軸力 N ＝ 600 kN（圧縮）", 18, "purple", True, "l"); f.t(x + 40, yt + 154, "下の部分が押し返す力", 16, "slate", a="l"); f.t(x + 40, yt + 180, "符号を付ければ −600 kN", 16, "slate", a="l"); f.t(x + 40, yt + 40, "取り出した上の部分", 16, "navy", a="l")
    x = b.x0 + 130; f.load(x, yt, 34, "600 kN"); f.rect(x - 15, yt, 30, 150, STEEL, "navy", 2.2); e = f.support("pin", x, yt + 150); f.react(x, e, None, 40); f.t(x + 40, e + 14, "反力 R ＝ 600 kN", 18, "teald", True, "l"); f.t(x + 40, e + 42, "地盤や基礎が支える力", 16, "slate", a="l"); f.t(x + 40, yt + 162, "支点（柱脚）", 16, "navy", True, "l"); F.append(f)


def f11():
    f = Fig("jkr11_machigai", 482, "矢印の見る側・孔の引き忘れ・座屈の3つを、最後に見直します。")
    ps = f.panels(["矢印の読み方", "引張材の断面積", "圧縮材の確かめ方"])
    for p in ps: f.cross(p.x0 + 18, 86, 7); f.check(p.x0 + 18, 252, 9); f.line(p.x0 + 6, 232, p.x1 - 6, 232, "line", 1.3)
    p = ps[0]; y = 134; X0, X1 = p.x0 + 50, p.x1 - 50; f.mem((X0, y), (X1, y), 3, "#9fb3c6"); f.arrow(X0 + 8, y, X0 + 62, y, "teal", 4.6); f.arrow(X1 - 8, y, X1 - 62, y, "teal", 4.6)
    for x in (X0, X1): f.node(x, y)
    f.t(p.cx, 98, "節点を引く矢印（引張材）", 15.5, "slate"); f.t(p.cx, 176, "向かい合う矢印を", 16, "slate"); f.t(p.cx, 200, "「圧縮」と読んでしまう", 16, "red", True)
    y = 304; bar(f, p.cx - 64, p.cx + 64, y, 24, "lr"); f.arrow(p.cx - 70, y, p.cx - 118, y, "teal", 5); f.arrow(p.cx + 70, y, p.cx + 118, y, "teal", 5); f.t(p.cx, 264, "部材側の切り口で見る", 15.5, "slate"); f.t(p.cx, 356, "外へ離れる矢印 ＝ 引張", 16.5, "teald", True); f.t(p.cx, 382, "どちら側の図かを確かめる", 15.5, "slate")
    p = ps[1]; s = 2.1; X = p.cx - 50 * s; f.rect(X, 122, 100 * s, 9 * s, STEEL, "navy", 2.2); f.t(p.cx, 98, "孔を忘れた断面", 15.5, "slate"); f.t(p.cx, 176, "100 × 9 ＝ 900 mm^2", 16.5, "slate"); f.t(p.cx, 200, "応力度が小さく出てしまう", 16, "red", True)
    for u in (0, 61): f.rect(X + u * s, 289, 39 * s, 9 * s, STEEL, "navy", 2.2)
    f.t(p.cx, 264, "孔を除いた断面", 15.5, "slate"); sdim(f, X + 39 * s, X + 61 * s, 324, 312); f.t(p.cx + 28, 326, "孔 22 mm", 14.5, "slate", a="l"); f.t(p.cx, 356, "(100 − 22) × 9 ＝ 702 mm^2", 16.5, "teald", True); f.t(p.cx, 382, "残る部分だけで受ける", 15.5, "slate")
    p = ps[2]; x = p.x0 + 76; f.load(x, 112, 22, None, "purple", 4.2); pinned(f, x, 112, 198, 12, 0, 0.75, 5); f.lines(p.x0 + 120, 124, ["σ ＝ N/A だけで", "十分と考える"], 16, "red", True, "l"); f.t(p.x0 + 120, 178, "長さを見ていない", 15.5, "slate", a="l")
    f.load(x, 288, 22, None, "purple", 4.2); pinned(f, x, 288, 372, 11, 17, 0.75, 5); f.lines(p.x0 + 120, 304, ["長さと断面から", "座屈も確かめる"], 16.5, "teald", True, "l"); f.t(p.x0 + 120, 360, "横に曲がらないか", 15.5, "slate", a="l"); F.append(f)


def f12():
    f = Fig("jkr12_mondai", 330); a, b = f.panels(["問1　圧縮応力度を求めよう", "問2　引張応力度と伸びを求めよう"], ["o", "o"], bottom=330)
    x = a.x0 + 130; f.load(x, 136, 32, "150 kN"); f.rect(x - 16, 138, 32, 130, STEEL, "navy", 2.4); f.hatch(x, 269, 110); X = a.x1 - 150; f.rect(X - 36, 142, 72, 72, STEEL, "navy", 2.4); f.t(X, 120, "断面", 16, "navy", True); sdim(f, X - 36, X + 36, 240, 220); f.t(X, 260, "50 mm", 16, "slate"); f.vdim(X + 54, 142, 214, "50 mm", ext=X + 40); f.t(x - 28, 200, "角棒", 16, "navy", True, "r")
    y = 150; X0, X1 = b.x0 + 60, b.x1 - 100; f.hatch(X0, y, 56, side="l"); bar(f, X0, X1, y, 18); f.arrow(X1 + 6, y, X1 + 62, y, "orange", 5); f.t(X1 + 36, y - 26, "82 kN", 18, "orange", True); f.dim(X0, X1, 196, "3 m", ext=164); f.t(b.cx, 240, "断面積 A ＝ 1000 mm^2", 17, "navy", True); f.t(b.cx, 272, "鋼のヤング係数 E ＝ 205000 N/mm^2", 16, "slate"); F.append(f)


def f13():
    f = Fig("jkr13_kaitou", 442, "問1は 60 N/mm^2、問2は 82 N/mm^2 で伸びは 1.2 mm です。", "力を N、長さを mm にそろえてから代入します。図の伸びは、大きく描いています。")
    a, b = f.panels(["問1の解答（圧縮）", "問2の解答（引張）"], ["t", "t"]); x = a.cx; yc = 180
    f.rect(x - 45, 118, 90, 62, STEEL, "navy", 2.2); f.line(x - 52, yc, x + 52, yc, "red", 3); f.load(x, 118, 28, None, "orange", 5)
    for i in range(6): f.arrow(x - 37.5 + 15 * i, yc + 48, x - 37.5 + 15 * i, yc + 6, "purple", 2.6, 9)
    f.t(x + 16, 92, "150 kN", 17, "orange", True, "l"); f.t(x + 62, yc, "切り口", 16, "red", True, "l"); f.t(x + 62, yc + 30, "圧縮応力度 σ", 17, "purple", True, "l"); f.eq(x, 262, "A = 50 \\times 50 = 2500\\,mm^2", 19); f.eq(x, 318, "\\sigma = \\frac{150000}{2500} = 60" + NM2, 21, "purple")
    y = 116; X0, X1, d = b.x0 + 60, b.x1 - 150, 34; f.hatch(X0, y, 50, side="l"); bar(f, X0, X1, y, 18); f.rect(X1, y - 9, d, 18, F_T, "teal", 2.2); f.arrow(X1 + d + 6, y, X1 + d + 58, y, "orange", 5); f.t(X1 + d + 36, y - 26, "82 kN", 17, "orange", True); f.dim(X0, X1, 162, "3 m", ext=130); sdim(f, X1, X1 + d, 162, 130, "red"); f.t(X1 + d / 2, 184, "1.2 mm", 17, "red", True)
    f.eq(b.cx, 238, "\\sigma = \\frac{82000}{1000} = 82" + NM2, 20, "teal"); f.eq(b.cx, 308, "\\delta = \\frac{82000 \\times 3000}{205000 \\times 1000} = 1.2\\,mm", 20, "teal"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
