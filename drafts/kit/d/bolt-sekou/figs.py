# -*- coding: utf-8 -*-
"""高力ボルトの締付け — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *; from ks import *
F = []; TF, PF, BAD = "#cfeae3", "#ded3ee", "#f6cfc6"; RUST = "#c98a63"; MK = "#e0218a"      # 引張・圧縮・悪い所の塗り、赤さび、マークの線の色


class Fig(Fig):
    """数式の = と × の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("×", "\\,×\\,").replace("=", "\\,=\\,"), *a, **k)


def stack(f, x0, x1, y, hs, fills=None, sw=2.0):
    """重ねた板の断面。戻り値=下面の y"""
    for i, h in enumerate(hs): f.rect(x0, y, x1 - x0, h, (fills or [STEEL, PL, STEEL])[i], "navy", sw); y += h
    return y


def pt(x, y, r, a):
    """真上を 0°、時計回りを＋とした向きの点"""
    return x + r * math.sin(math.radians(a)), y - r * math.cos(math.radians(a))


def nutview(f, x, y, r, nut=0, wash=0, bolt_=0, plate_=True, mark=True, box=None, w=5):
    """ナットの側から見た図。r=ナットの角までの半径。nut・wash・bolt_=一次締めの後から回った角度（時計回り＋、度）。桃色の線がマーク"""
    R = r * 1.36; b = r * 0.46; s = box or R * 1.62
    if plate_: f.rect(x - s, y - s, 2 * s, 2 * s, STEEL, "navy", 2)
    f.circle(x, y, R, "#dfe6ee", "navy", 1.8); f.poly([pt(x, y, r, 60 * i + 30 + nut) for i in range(6)], BOLT, "navy", 2); f.circle(x, y, b, "#dbe3ec", "navy", 1.8)
    if mark:
        for u, v, a in ((0, b - 1, bolt_), (b + 1, r * 0.87 - 1, nut), (r * 0.87 + 1, R - 1, wash), (R + 1, s - 3, 0)): f.line(*pt(x, y, u, a), *pt(x, y, v, a), MK, w)


def arc(f, x, y, r, a0, a1, c="orange", w=3.4, head=11):
    """真上から時計回りの角度 a0→a1 の円弧の矢印"""
    n = 40; da = math.degrees(head * 0.75 / r); f.curve([pt(x, y, r, a0 + (a1 - da - a0) * i / n) for i in range(n + 1)], c, w); q = pt(x, y, r, a1); d = math.radians(a1 - da * 0.5); u = (math.cos(d), math.sin(d)); v = (-u[1], u[0])
    f.poly([q, (q[0] - head * u[0] + head * 0.58 * v[0], q[1] - head * u[1] + head * 0.58 * v[1]), (q[0] - head * u[0] - head * 0.58 * v[0], q[1] - head * u[1] - head * 0.58 * v[1])], c)


def sector(f, x, y, r0, r1, a0, a1, fill, c=None, sw=2):
    n = 30; f.poly([pt(x, y, r1, a0 + (a1 - a0) * i / n) for i in range(n + 1)] + [pt(x, y, r0, a1 - (a1 - a0) * i / n) for i in range(n + 1)], fill, c, sw)


def f01():
    f = Fig("bls01_nagare", 416, "一次締め → マーキング → 本締めの順番を守ると、締め終わりを目で確かめられます。", "③〜⑤は、ナットの側から見た図です。桃色の線が、一次締めの後に引いたマークです。")
    ps = f.panels(["① 仮ボルト", "② 一次締め", "③ マーキング", "④ 本締め", "⑤ 検査"], "nntot", gap=18, size=19, divider=False)
    for p, q in zip(ps, ps[1:]): f.arrow(p.x1 + 1, 178, q.x0 - 1, 178, "slate", 3, 10)
    for i, p in enumerate(ps):
        x = p.cx
        if i < 2:
            y2 = stack(f, p.x0 + 16, p.x1 - 16, 134, (18, 20, 18)); bolt(f, x, 134, y2, 26, "hex" if i == 0 else "tor", tail=i == 1, gap=3)
            if i == 1:      # ナットを回す矢印（ナットの手前を左から右へ。ナットの側から見ると時計回り）
                E = lambda a: (x + 40 * math.cos(math.radians(a)), 197 + 13 * math.sin(math.radians(a))); f.curve([E(168 - 138 * k / 30) for k in range(31)], "orange", 3.6); q, u = E(12), math.radians(-34); f.poly([q, (q[0] - 12 * math.cos(u) + 6 * math.sin(u), q[1] - 12 * math.sin(u) - 6 * math.cos(u)), (q[0] - 12 * math.cos(u) - 6 * math.sin(u), q[1] - 12 * math.sin(u) + 6 * math.cos(u))], "orange")
        else:
            nutview(f, x, 178, 36, nut=0 if i == 2 else 120, box=70)
            if i == 3: arc(f, x, 178, 57, 8, 116)
            if i == 4: f.circle(x + 20, 190, 38, "none", "teal", 5); f.line(x + 48, 218, x + 70, 240, "teal", 8, cap="round")
        f.t(x, 278, ("板どうしを", "中央から外へ", "ボルトから板まで", "ナットだけを", "マークのずれと")[i], 16, "navy"); f.t(x, 301, ("密着させる", "軽く締める", "1本の線を引く", "決めた量まで回す", "回転量を見る")[i], 16, "navy")
    F.append(f)


def f02():
    f = Fig("bls02_shikumi", 450, "ナットを回すと軸が伸び、縮もうとする力で板をはさみます。", "緑は引っ張られる軸、紫は押される板です。この力が、板どうしの摩擦を生みます。")
    ps = f.panels(["① ナットを回す", "② 軸が伸び、板をはさむ", "③ 摩擦が力を伝える"], ["n", "o", "t"]); d = 38
    for i, p in enumerate(ps):
        x = p.cx; x0, x1 = p.x0 + 52, p.x1 - 52; y = 144; y2 = y + 76
        for k, (yy, fl) in enumerate(((y, STEEL), (y + 38, PL))): s = 0 if i < 2 else (-16 if k == 0 else 16); f.rect(x0 + s, yy, x1 - x0, 38, fl, "navy", 2.2)
        bolt(f, x, y, y2, d, "tor", gap=5)
        if i == 0: f.moment(x, y2 + 52, 30, False, None, "orange", 4, span=140, start=160); f.t(x, 334, "回すほど、頭とナットの間が詰まる", 16, "slate"); f.t(x + 70, y2 + 40, "回す", 17, "#b24d0c", True)
        if i == 1:
            f.rect(x - d / 2, y + 1, d, 74, TF, "teal", 2.2); f.arrow(x, y + 34, x, y + 6, "teal", 4, 11); f.arrow(x, y + 42, x, y + 70, "teal", 4, 11)
            for q in (-1, 1): f.arrow(x + q * 56, y - 40, x + q * 56, y - 3, "purple", 4.4, 12); f.arrow(x + q * 56, y2 + 40, x + q * 56, y2 + 3, "purple", 4.4, 12)
            f.t(x + 104, y - 30, "はさむ力", 16.5, "purple", True); f.t(x, 334, "軸を引く力（張力）＝板をはさむ力", 16, "slate")
        if i == 2:
            f.line(x0 + 16, y + 38, x - d / 2 - 5, y + 38, "teal", 6); f.line(x + d / 2 + 5, y + 38, x1 - 16, y + 38, "teal", 6); f.arrow(x0 - 20, y + 19, x0 - 52, y + 19, "orange", 5, 12); f.arrow(x1 + 20, y + 57, x1 + 52, y + 57, "orange", 5, 12)
            f.line(x0 + 36, y + 42, x0 + 20, y2 + 34, "teal", 1.6); f.t(x0 + 26, y2 + 46, "摩擦の面", 16.5, "teald", True); f.t(x, 334, "板を引いても、ずれない", 16, "slate")
    F.append(f)


def f03():
    f = Fig("bls03_karibolt", 412, "仮ボルトは、1群のボルト数の 1/3 以上で、しかも2本以上を入れます。", "オレンジが仮ボルト、白が空いている孔です。端数は切り上げます。")
    a, b = f.panels(["8本の群", "4本の群"], ["n", "n"])
    for p, cols, on, q, r in ((a, 4, {(0, 0), (2, 1), (3, 0)}, "\\frac{8}{3}=2.67", "3 本"), (b, 2, {(0, 0), (1, 1)}, "\\frac{4}{3}=1.33", "2 本")):
        w = cols * 54 + 26; x0 = p.cx - w / 2; f.rect(x0 - 50, 96, w + 100, 108, STEEL, "navy", 2.2); f.rect(x0, 84, w, 132, PL, "navy", 2.2)
        for i in range(cols):
            for j in range(2):
                X, Y = x0 + 40 + 54 * i, 122 + 56 * j
                if (i, j) in on: f.circle(X, Y, 18, "#fdefe3", "orange", 2); f.poly([(X + 13 * math.cos(math.radians(60 * k + 30)), Y + 13 * math.sin(math.radians(60 * k + 30))) for k in range(6)], "orange", "#b24d0c", 1.6)
                else: f.circle(X, Y, 10, "white", "navy", 2)
        f.eq(p.cx - 78, 272, q, 23, "navy"); f.arrow(p.cx + 4, 272, p.cx + 44, 272, "slate", 3, 10); f.t(p.cx + 92, 272, r, 27, "#b24d0c", True)
    F.append(f)


def f04():
    f = Fig("bls04_junjo", 466, "群の中央から外へ締めると、すき間が外へ逃げて、板が密着しやすくなります。", "数字は締める順番です。下の断面の、板の反りとすき間は大きく描いています。")
    ps = f.panels(["中央から外へ締める", "端から中央へ締める"], ["t", "r"]); st = 66
    for p, od, good in zip(ps, ((3, 2, 1, 2, 3), (1, 2, 3, 2, 1)), (True, False)):
        x = p.cx; c = "teal" if good else "red"; f.rect(x - 178, 86, 356, 112, PL, "navy", 2.2)
        for i, k in enumerate(od):
            for yy in (114, 170): X = x + (i - 2) * st; f.circle(X, yy, 17, "white", c, 2.4); f.t(X, yy, str(k), 18, "teald" if good else "red", True)
        for q in (-1, 1): f.arrow(x + q * (24 if good else 154), 142, x + q * (154 if good else 24), 142, c, 4, 12)
        y = 284; H = 24; g = 0 if good else 26; N = 40; wv = [(x - 178 + 356 * i / N, y - g * (0.5 - 0.5 * math.cos(2 * math.pi * i / N))) for i in range(N + 1)]
        f.rect(x - 178, y, 356, 24, STEEL, "navy", 2.2); f.poly(wv + [(a, b - H) for a, b in reversed(wv)], PL, "navy", 2.2)
        if not good: f.poly(wv, BAD, "red", 2)
        for i in (0, 4) if not good else range(5): bolt(f, x + (i - 2) * st, y - H, y + 24, 15, "tor", sw=1.5)
        if good: f.t(x, 356, "すき間なく密着する", 17.5, "teald", True)
        else: f.line(x, y - 10, x + 30, y - 58, "red", 1.6); f.t(x + 60, y - 66, "すき間が残る", 16.5, "red", True); f.t(x, 356, "中央が浮いたままになりやすい", 17.5, "red", True)
    F.append(f)


def f05():
    f = Fig("bls05_marking", 432, "正しく締まれば、ずれるのはナットの線だけです。", "ナットの側から見た図です。桃色の線がマーク、矢印が一次締めの後に回った所です。")
    ps = f.panels(["一次締めの後", "正しい本締め", "共回り", "軸回り"], "ntrr", gap=16, size=19.5)
    for p, kw, t1, t2, c in zip(ps, (dict(), dict(nut=120), dict(nut=120, wash=120), dict(nut=120, bolt_=120)), ("4つの線がそろう", "ナットの線だけ", "座金も一緒に", "ボルトも一緒に"), ("（ここから回す）", "回っている", "回っている", "回っている"), ("navy", "teald", "red", "red")):
        nutview(f, p.cx, 176, 48, box=98, w=6, **kw)
        if kw: arc(f, p.cx, 176, 78, 8, 116, "orange" if c == "teald" else "red")
        f.t(p.cx, 300, t1, 17.5, c, True); f.t(p.cx, 326, t2, 17, c)
    x = ps[0].cx
    for s, dx, dy, ux, uy in (("板", -74, -80, None, None), ("ボルト", 68, -84, 8, -12), ("ナット", 68, 84, 22, 26), ("座金", -74, 84, -42, 36)):
        f.t(x + dx, 176 + dy, s, 15.5, "navy", True)
        if ux is not None: f.line(x + dx - (18 if dx > 0 else -12), 176 + dy + (10 if dy < 0 else -10), x + ux, 176 + uy, "slate", 1.5)
    F.append(f)


def f06():
    f = Fig("bls06_torushia", 470, "専用レンチは、外側でナットを回し、内側で先端のピンテールを押さえます。", "ねじる力が決まった大きさになると、細い首で切れます。切れた時点で、本締めは終わりです。")
    a, b = f.panels(["本締めの途中（レンチの中のようす）", "本締めの終わり"], ["o", "t"], [1.35, 1]); d = 46
    x = a.cx; y = 118; y2 = stack(f, x - 150, x + 150, y, (26, 26), [STEEL, PL]); tip = bolt(f, x, y, y2, d, "tor", tail=True, gap=4); nk = tip - 0.86 * d
    for q in (-1, 1): f.rect(x + q * 47 - 6, y2 + 14, 12, tip - y2 + 12, "#fbd9bf", "orange", 2); f.rect(x + q * 26 - 4, tip - 0.72 * d, 8, 0.72 * d + 12, "#cfe2f3", "blue", 2)
    f.rect(x - 58, tip + 26, 116, 38, "#fdefe3", "orange", 2.4, rx=6); f.t(x, tip + 45, "専用レンチ", 17, "#b24d0c", True)
    f.line(x + 56, y2 + 42, x + 88, y2 + 42, "orange", 1.7); f.t(x + 92, y2 + 32, "外側の筒が", 16.5, "#b24d0c", True, "l"); f.t(x + 92, y2 + 55, "ナットを回す", 16.5, "#b24d0c", True, "l")
    f.line(x - 31, tip - 8, x - 88, tip - 2, "blue", 1.7); f.t(x - 92, tip - 14, "内側の筒が", 16.5, "blue", True, "r"); f.t(x - 92, tip + 9, "先端を押さえる", 16.5, "blue", True, "r"); f.line(x - 14, nk + 2, x - 88, nk - 36, "red", 1.7); f.t(x - 92, nk - 40, "ここで切れる", 16.5, "red", True, "r")
    x = b.cx; y2 = stack(f, x - 110, x + 110, y, (26, 26), [STEEL, PL]); tip = bolt(f, x, y, y2, d, "tor", gap=4); f.line(x - 30, tip + 18, x + 30, tip + 18, "red", 2.4, "6 5"); yy = tip + 34; f.rect(x - 0.28 * d, yy, 0.56 * d, 7, "#dbe3ec", "navy", 1.8); f.rect(x - 0.4 * d, yy + 7, 0.8 * d, 0.77 * d, BOLT, "navy", 1.8)
    f.line(x + 22, yy + 24, x + 62, yy + 24, "slate", 1.5); f.t(x + 66, yy + 24, "ピンテール", 16.5, "navy", True, "l"); f.t(x, 352, "この後、マークのずれも確かめる", 16.5, "teald", True); F.append(f)


def f07():
    f = Fig("bls07_nut120", 456, "ナット回転法では、一次締めの位置から 120° 回します。90〜150° が合格の範囲です。", "ナットの側から見た図です（M12 を除く）。共回り・軸回りがないことも条件です。")
    a, b = f.panels(["目標は 120°、許される幅は ±30°", "マークの向きで見分ける"], ["t", "n"], [1, 1.15]); x, y = a.cx, 224; r = 52
    f.circle(x, y, 112, "#f4f7fa", "slate", 1.6); sector(f, x, y, 72, 112, 90, 150, TF, "teal", 2.4); nutview(f, x, y, r, nut=120, plate_=False, w=6); f.line(*pt(x, y, 73, 0), *pt(x, y, 111, 0), MK, 6); f.line(*pt(x, y, 73, 120), *pt(x, y, 116, 120), "teal", 3, "6 4"); arc(f, x, y, 94, 5, 86, "orange", 4)
    f.t(x, 98, "0°（マークの位置）", 16.5, "slate"); f.t(x + 118, y, "90°", 17.5, "teald", True, "l"); q = pt(x, y, 122, 120); f.t(q[0] + 2, q[1] + 8, "120°", 19, "teald", True, "l"); q = pt(x, y, 126, 150); f.t(q[0] + 14, q[1] + 6, "150°", 17.5, "teald", True)
    for i, (ang, t, c) in enumerate(((60, "回し足りない", "red"), (120, "合格", "teald"), (170, "回しすぎ", "red"))):
        X = b.x0 + b.w * (0.18 + 0.32 * i); sector(f, X, 196, 54, 70, 90, 150, TF, "teal", 1.6); nutview(f, X, 196, 36, nut=ang, plate_=False, w=5); f.line(*pt(X, 196, 52, 0), *pt(X, 196, 70, 0), MK, 5); f.t(X, 296, f"{ang}°", 21, c, True); f.t(X, 326, t, 17, c, True)
    F.append(f)


def f08():
    f = Fig("bls08_torque", 446, "M20 を 182 kN の張力で締めるトルクは、k＝0.13 の例で約 473 N・m です。", "k はトルク係数で、0.13 は例です。実際は、使うボルトのセットの検査値で決めます。")
    a, b = f.panels(["トルク ＝ 力 × 腕の長さ", "張力から、トルクを計算する"], ["n", "t"], [1.15, 1]); x, y = a.x0 + 96, 200
    f.path(f"M {x + 30} {y - 15} H {x + 330} Q {x + 344} {y} {x + 330} {y + 15} H {x + 30} Z", "navy", 2.2, "#e6edf4"); f.circle(x, y, 54, "#e6edf4", "navy", 2.2); f.poly([pt(x, y, 38, 60 * i) for i in range(6)], BOLT, "navy", 2.2); f.circle(x, y, 19, "#dbe3ec", "navy", 2)
    arc(f, x, y, 72, -52, 62, "orange", 4.4, 13); f.t(x + 30, 104, "ナットを回す強さ（トルク）", 17, "#b24d0c", True, "l"); f.arrow(x + 316, y - 72, x + 316, y - 20, "orange", 6, 15); f.t(x + 306, y - 56, "約 473 N", 19, "#b24d0c", True, "r")
    f.line(x, y, x, 288, "slate", 1.1, "4 4"); f.line(x + 316, y + 16, x + 316, 288, "slate", 1.1, "4 4"); f.dim(x, x + 316, 280, "腕の長さ 1 m なら", size=17); f.t(a.cx, 326, "473 N は、約 48 kg の物の重さと同じ大きさ", 16, "slate")
    f.eq(b.cx, 92, "T=k×d×N", 27, "navy"); [f.t(b.cx, 132 + 25 * i, s, 16, "slate") for i, s in enumerate(("k：トルク係数（例 0.13）", "d：ボルトの径 20 mm", "N：張力 182 kN"))]; f.line(b.x0 + 24, 206, b.x1 - 24, 206, "line", 1.5)
    f.eq(b.cx, 238, "0.13×20×182=473.2", 22, "teal"); f.t(b.cx, 296, "約 473 N・m", 26, "red", True); F.append(f)


def f09():
    f = Fig("bls09_kensa", 452, "4つの所を順に見て、1つでも外れたら合格にしません。", "トルシア形の例です。①は必要な強さまで締めた印、②〜④は正しく回ったかの確認です。")
    ps = f.panels(["① 先端", "② マーク", "③ 回転量", "④ 余長"], "tttt", gap=16, size=19.5)
    x = ps[0].cx; y2 = stack(f, ps[0].x0 + 26, ps[0].x1 - 26, 190, (22, 22), [PL, STEEL]); bolt(f, x, y2, 190, 32, "tor"); f.line(x - 24, 136, x + 24, 136, "red", 2.4, "6 5"); f.t(x + 32, 124, "切れた跡", 16, "red", True, "l")
    nutview(f, ps[1].cx, 176, 42, nut=110, box=80, w=6)
    x = ps[2].cx; sector(f, x, 176, 62, 84, 80, 140, TF, "teal", 2); nutview(f, x, 176, 42, nut=110, plate_=False, w=6); f.line(*pt(x, 176, 60, 0), *pt(x, 176, 84, 0), MK, 5); f.t(x + 66, 264, "±30°", 17, "teald", True)
    x = ps[3].cx; y = 236; f.rect(ps[3].x0 + 26, y, ps[3].w - 52, 26, STEEL, "navy", 2); f.rect(x - 42, y - 8, 84, 8, BOLT, "navy", 1.8); f.rect(x - 35, y - 48, 70, 40, BOLT, "navy", 2); [f.line(x + k * 17, y - 48, x + k * 17, y - 8, "navy", 1.2) for k in (-1, 1)]
    n = 3; h = 14; T = y - 48; L = [(x - 20, T)]; R = [(x + 20, T)]
    for i in range(n): L += [(x - 26, T - h * (i + 0.5)), (x - 20, T - h * (i + 1))]; R += [(x + 26, T - h * (i + 0.5)), (x + 20, T - h * (i + 1))]
    f.poly(L + R[::-1], TF, "teal", 2.2); [f.t(x + 38, T - h * (i + 0.5), str(i + 1), 14.5, "teald", True, "l") for i in range(n)]; f.t(x, 100, "出たねじの山を数える", 15.5, "slate")
    for p, t1, t2 in zip(ps, ("ピンテールが", "ずれているのは", "群の平均から", "ねじの山が"), ("切れている", "ナットの線だけ", "±30° の範囲", "1〜6 山出ている")): f.t(p.cx, 302, t1, 16.5, "navy"); f.t(p.cx, 327, t2, 17, "teald", True)
    F.append(f)


def f10():
    f = Fig("bls10_masatsu", 460, "板の表面は、汚れを取ってざらつかせ、すき間と傾きをなくしてから締めます。", "数値は、国土交通省「公共建築工事標準仕様書（令和7年版）」7章の値です。")
    ps = f.panels(["良い面", "悪い面", "すき間があるとき", "傾いているとき"], "trnn", gap=16, size=19)
    for i, p in enumerate(ps):
        x = p.cx; L, R = p.x0 + 24, p.x1 - 24
        if i < 2:
            f.rect(L, 150, R - L, 60, STEEL, None); f.line(L, 210, R, 210, "navy", 2); f.line(L, 150, L, 210, "navy", 2); f.line(R, 150, R, 210, "navy", 2); n = 34
            pts = [(L + (R - L) * k / n, 150 - (7 if k % 2 else 0)) for k in range(n + 1)]; f.poly(pts + [(R, 158), (L, 158)], RUST if i == 0 else "#aebfd0", "#8a5a3c" if i == 0 else "navy", 1.4)
            if i == 1: f.poly([(L + 12, 144), (L + 18, 130), (L + 44, 126), (L + 62, 134), (L + 66, 144)], "#b5532c", "#7d3517", 1.6); f.ellipse(x + 44, 143, 34, 9, "#e8c65a", "#a07d14", 1.6); f.t(L + 38, 110, "浮き錆", 16, "red", True); f.t(x + 46, 118, "油", 16, "red", True)
            else: f.t(x, 118, "一様にざらざら", 16.5, "teald", True)
            f.t(x, 246, ("赤く均一に錆びさせる", "手でこすると落ちる錆")[i], 16, "navy"); f.t(x, 271, ("または、ブラスト処理", "油・塗料・ほこり")[i], 16, "navy"); f.t(x, 318, ("すべり係数 0.45 以上", "すべりやすい")[i], 17, ("teald", "red")[i], True); f.t(x, 344, ("を確保する", "取り除いてから組む")[i], 16, "slate")
        if i == 2:
            f.rect(L + 10, 138, R - L - 20, 14, PL, "navy", 2); f.rect(L, 168, x - 3 - L, 22, STEEL, "navy", 2); f.rect(x + 3, 152, R - x - 3, 38, STEEL, "navy", 2); f.rect(L + 10, 190, R - L - 20, 14, PL, "navy", 2); f.rect(L + 10, 152, x - 3 - L - 10, 16, "#fdefe3", "orange", 2.4); f.line(L + 44, 162, L + 44, 230, "orange", 1.6); f.t(L + 62, 242, "フィラープレート", 16, "#b24d0c", True); f.t(x, 108, "板厚の差で段差ができる", 16, "slate"); f.t(x, 318, "1 mm を超えたら", 17, "navy", True); f.t(x, 344, "薄い板をはさむ", 16, "slate"); f.t(x, 271, "すき間を埋める板", 16, "navy")
        if i == 3:
            f.poly([(L, 150), (R, 176), (R, 206), (L, 206)], STEEL, "navy", 2.2); s = 26 / (R - L); X = x + 6; yl, yr = 150 + s * (X - 34 - L), 150 + s * (X + 34 - L); f.poly([(X - 34, yl - 5), (X + 34, yl - 5), (X + 34, yr), (X - 34, yl)], "#fdefe3", "orange", 2.2); f.rect(X - 24, yl - 31, 48, 26, BOLT, "navy", 2); [f.line(X + k * 12, yl - 31, X + k * 12, yl - 5, "navy", 1.1) for k in (-1, 1)]; f.rect(X - 13, yl - 42, 26, 11, "#dbe3ec", "navy", 1.8)
            f.line(X + 30, yl + 4, X + 60, yl - 26, "orange", 1.6); f.t(R + 8, yl - 38, "勾配座金", 16, "#b24d0c", True, "r"); f.t(x, 246, "くさび形の座金で", 16, "navy"); f.t(x, 271, "ナットを水平に", 16, "navy"); f.t(x, 318, "傾き 1/20 以上なら", 17, "navy", True); f.t(x, 344, "勾配座金を使う", 16, "slate")
    F.append(f)


def f11():
    f = Fig("bls11_yousetsu", 458, "溶接と高力ボルトを同じ接合部で使うときは、高力ボルトを先に締めます。", "溶接の熱で板がひずむと、後からボルトを締めても密着しにくくなります。")
    a, b = f.panels(["高力ボルト → 溶接", "溶接 → 高力ボルト"], ["t", "r"])
    for p, good in ((a, True), (b, False)):
        x = p.cx; y = 190; xl, xr = x - 176, x + 176; N = 30; bend = 0 if good else 34
        f.rect(xl, y, 352, 28, STEEL, "navy", 2.2); U = [(xl + 60 + 210 * i / N, y - bend * (1 - i / N) ** 2) for i in range(N + 1)]; f.poly(U + [(u, v - 26) for u, v in reversed(U)], PL, "navy", 2.2)
        if not good: f.poly(U + [(xl + 60, y)], BAD, "red", 1.8)
        fillet(f, xl + 270, y, 24, "ne"); bx = xl + 112
        if good: bolt(f, bx, y - 26, y + 28, 24, "tor")
        else:
            yb = y - bend * (1 - 52 / 210) ** 2; f.rect(bx - 14, yb - 30, 28, 34, "white", "navy", 1.5, dash="4 3"); f.rect(bx - 14, y, 28, 28, "white", "navy", 1.5, dash="4 3")
        f.t(xl + 300, y - 62, "溶接", 17, "#b24d0c", True); f.line(xl + 294, y - 50, xl + 284, y - 18, "orange", 1.6); f.t(xl + 318, y - 88, "②" if good else "①", 21, "#b24d0c", True); f.t(bx, y - 88, "①" if good else "②", 21, "teald" if good else "red", True); f.t(bx, y - 64, "本締め", 17, "teald" if good else "red", True)
        if good: f.t(x, 292, "密着したまま溶接できる", 18, "teald", True); f.t(x, 324, "板を押さえた後なので、反りにくい", 16, "slate")
        else: f.line(xl + 76, y - 8, xl + 40, y + 54, "red", 1.6); f.t(xl + 58, y + 66, "すき間", 17, "red", True); f.t(x, 292, "熱で反り、板が浮く", 18, "red", True); f.t(x, 324, "孔もずれて、ボルトが入りにくい", 16, "slate")
    F.append(f)


def f12():
    f = Fig("bls12_machigai", 492, "マークを忘れる・端から締める・使い回す。この3つは、後から見つけにくい間違いです。", "上が誤り、下が正しいやり方です。")
    ps = f.panels(["一次締めの後", "締める順番", "外したボルト"], ["n", "n", "n"]); ym = 238
    for p in ps: f.line(p.x0 + 10, ym, p.x1 - 10, ym, "line", 1.5); f.cross(p.x0 + 20, 86, 9); f.check(p.x0 + 20, ym + 26)
    p = ps[0]
    for y, m, t1, t2, c in ((86, False, "マークを付けずに本締め", "回った量がわからない", "red"), (ym + 26, True, "マークを付けてから本締め", "ずれで回転量がわかる", "teald")): f.t(p.cx + 14, y, t1, 16.5, c, True); nutview(f, p.cx, y + 58, 26, nut=120 if m else 40, box=42, mark=m, w=4.4); f.t(p.cx, y + 120, t2, 16, c)
    p = ps[1]
    for y, od, t1, t2, c in ((86, "123", "端から順に締める", "すき間が残りやすい", "red"), (ym + 26, "212", "中央から外へ締める", "板が密着する", "teald")):
        f.t(p.cx + 14, y, t1, 16.5, c, True); f.rect(p.cx - 104, y + 26, 208, 64, PL, "navy", 2)
        for i, k in enumerate(od): X = p.cx + (i - 1) * 64; f.circle(X, y + 58, 17, "white", "red" if c == "red" else "teal", 2.2); f.t(X, y + 58, k, 18, c, True)
        f.t(p.cx, y + 120, t2, 16, c)
    p = ps[2]
    for y, t1, t2, c in ((86, "もう一度使う", "一度伸びたので、張力が不確か", "red"), (ym + 26, "新しいセットに替える", "ボルト・ナット・座金ごと", "teald")):
        f.t(p.cx + 14, y, t1, 16.5, c, True); X, Y = p.cx - 62, y + 56; fl = "#c9b8a8" if c == "red" else BOLT
        f.path(f"M {X} {Y - 18} Q {X - 22} {Y - 18} {X - 22} {Y} Q {X - 22} {Y + 18} {X} {Y + 18} Z", "navy", 1.9, fl); f.rect(X, Y - 11, 78, 22, "#e6dcd2" if c == "red" else "#dbe3ec", "navy", 1.9); [f.line(X + 50 + 6 * k, Y - 11, X + 50 + 6 * k, Y + 11, "navy", 1) for k in range(5)]
        if c != "red": f.rect(X + 78, Y - 6, 7, 12, "#dbe3ec", "navy", 1.6); f.rect(X + 85, Y - 9, 20, 18, fl, "navy", 1.6)
        q = X + 134; f.circle(q, Y, 22, "#dfe6ee", "navy", 1.6); f.poly([(q + 16 * math.cos(math.radians(60 * k + 30)), Y + 16 * math.sin(math.radians(60 * k + 30))) for k in range(6)], fl, "navy", 1.8); f.circle(q, Y, 8.5, "white", "navy", 1.6); f.t(p.cx, y + 120, t2, 16, c, maxw=p.w - 12)
    F.append(f)


def f13():
    f = Fig("bls13_mondai", 432, "（1）は仮ボルトの本数、（2）は回転量の合否を考えましょう。", "（2）の図は、ナットの側から見た図です。マークの線は、時計回りに 85° ずれています。")
    a, b = f.panels(["（1）12本の群に、仮ボルトは何本？", "（2）ナット回転法で 85° 回っていた"], ["n", "n"]); x = a.cx; f.rect(x - 200, 118, 400, 156, STEEL, "navy", 2.2); f.rect(x - 154, 104, 308, 184, PL, "navy", 2.2); [f.circle(x + (i - 1.5) * 72, 196 + (j - 1) * 56, 12, "white", "navy", 2.2) for i in range(4) for j in range(3)]; f.t(x, 324, "1/3 以上、かつ2本以上", 17, "slate")
    x, y = b.cx, 196; nutview(f, x, y, 56, nut=85, box=106, w=7); arc(f, x, y, 91, 6, 80, "orange", 4); f.t(x + 118, y - 60, "85°", 23, "#b24d0c", True, "l"); f.t(x, 330, "一次締めの後の線は、真上にそろっていた", 16, "slate"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
