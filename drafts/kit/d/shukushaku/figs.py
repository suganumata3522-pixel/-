# -*- coding: utf-8 -*-
"""縮尺の計算 — 図版（長さはすべて縮尺から計算した比で描く）"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from kb import *
F = []


def room(f, x, y, s, w=6.0, h=4.0):
    """部屋の平面。(x,y)=左上の壁の芯（px）、s=px/m。壁の芯で w×h（m）"""
    t = max(3.0, 0.18 * s); X, Y = x + s * w, y + s * h
    f.rect(x, y, X - x, Y - y, "#f8fafc", "navy", t)
    a, b = x + s * 1.0, x + s * 1.9; f.line(a, Y, b, Y, "white", t + 1.5); r = b - a          # 出入口（幅0.9 m）
    f.line(a, Y, a, Y - r, "orange", 2); f.path(f"M {a:.1f} {Y - r:.1f} A {r:.1f} {r:.1f} 0 0 1 {b:.1f} {Y:.1f}", "orange", 1.4)
    c, d = x + s * 2.2, x + s * 4.2; f.line(c, y, d, y, "white", t + 0.5); f.line(c, y, d, y, "blue", 2.4)   # 窓（幅2 m）


def grid(f, x, y, sx, sy, xs, ys, c=7):
    """柱と通り芯だけの平面。(x,y)=左上の柱芯"""
    X, Y = [x + sx * v for v in xs], [y + sy * v for v in ys]
    for v in Y: f.line(X[0], v, X[-1], v, "#9fb3c6", max(2, c * 0.45))
    for v in X: f.line(v, Y[0], v, Y[-1], "#9fb3c6", max(2, c * 0.45))
    for u in X:
        for v in Y: f.rect(u - c / 2, v - c / 2, c, c, "navy")


def ruler(f, x, y, L, n, labels, h=30, sub=1):
    """定規（両端の数字が縁に触れないよう、余白を広くとったもの）"""
    f.rect(x - 15, y, L + 30, h, "#fff8e6", "slate", 1.6)
    for i in range(n * sub + 1): g = i % sub == 0; u = x + L * i / (n * sub); f.line(u, y, u, y + h * (0.40 if g else 0.22), "slate", 1.8 if g else 1.1)
    for i, t in enumerate(labels): f.t(x + L * i / n, y + h * 0.70, t, 14.5, "slate")


def rule(f, x, y, k, mm, sub, step=10, unit="mm", h=30):
    """mm 目盛りの定規。k=px/mm"""
    n = mm // step; ruler(f, x, y, k * mm, n, [str(i * step) for i in range(n + 1)], h, sub); f.t(x + k * mm + 21, y + h / 2, unit, 14.5, "slate", a="l")


def f01():
    f = Fig("sks01_hayami", 416, "図面の 1 cm は、縮尺の分母が大きいほど、実際の長い距離を表します。", "人の身長と比べると、1/100 の 1 cm（実際の 1 m）の長さがつかめます。")
    a, b = f.panels(["図面の上では", "実際の長さでは"], ["n", "t"], [1, 2.7]); s = 88
    for i, (n, m) in enumerate(((20, 0.2), (50, 0.5), (100, 1), (200, 2), (500, 5))):
        y = 92 + i * 52; k = n == 100; f.t(a.x0 + 74, y, f"1/{n}", 20, "teald" if k else "navy", True); f.arrow(a.x0 + 132, y, a.x0 + 168, y, "slate", 2, 8, both=True); f.t(a.x0 + 178, y, "1 cm", 16, "slate", a="l")
        assert abs(n * 10 / 1000 - m) < 1e-9
        f.rect(b.x0 + 16, y - 11, s * m, 22, "#8fcabc" if k else "#c9d9e8", "teal" if k else "navy", 1.8); f.t(b.x0 + 16 + s * m + 11, y, f"{m:g} m", 19, "teald" if k else "navy", True, "l")
    ground(f, b.x1 - 142, b.x1 - 34, 262); person(f, b.x1 - 100, 261, s * 1.7); f.vdim(b.x1 - 62, 261 - s * 1.7, 261, "1.7 m", size=15.5)
    F.append(f)


def f02():
    f = Fig("sks02_toha", 412, "1/100 の図は、1/50 の図の縦横が半分、面積は 1/4 になります。", "図の大きさの比は正確ですが、画面で見る長さは実際の縮尺どおりではありません。")
    a, b = f.panels(["1/50 で描いた部屋", "1/100 で描いた部屋"], ["n", "n"]); k = 2.05                       # k=px/紙の mm
    for p, n in ((a, 50), (b, 100)):
        s = k * 1000 / n; w, h = 6 * s, 4 * s; x = p.cx - w / 2 - 12; y = 118
        room(f, x, y, s); f.dim(x, x + w, y - 26, f"{6000 // n} mm", ext=y - 6); f.vdim(x + w + 22, y, y + h, f"{4000 // n} mm", ext=x + w + 6); f.t(x + w / 2, y + h * 0.5, "6 m × 4 m", 19 if n == 50 else 16, "navy", True)
    f.t(b.cx - 12, 238, "同じ部屋", 17, "teald", True); f.t(b.cx - 12, 264, "橙＝ドア　青＝窓", 15.5, "slate"); F.append(f)


def real(f, cx, y, m, s, label):
    """実際の柱の間隔（立面）。y=地面、s=px/m"""
    x0, x1 = cx - m * s / 2, cx + m * s / 2; H = 3.0 * s; ground(f, x0 - 26, x1 + 26, y)
    for x in (x0, x1): f.rect(x - 0.3 * s, y - H, 0.6 * s, H, CONC2, "navy", 1.8)
    f.rect(x0 - 0.3 * s, y - H - 0.6 * s, m * s + 0.6 * s, 0.6 * s, CONC, "navy", 1.8); person(f, cx, y - 1, 1.7 * s); f.dim(x0, x1, y + 30, label)


def sheetline(f, cx, y, mm, k, tot, sub, step=10):
    """図面上の柱2本と、その間隔を測る定規"""
    x0 = cx - tot * k / 2; x1 = x0 + mm * k; f.line(x0, y, x1, y, "#9fb3c6", 5)
    for x in (x0, x1): f.rect(x - 6, y - 6, 12, 12, "navy")
    for x in (x0, x1): f.line(x, y + 8, x, y + 21, "red", 1.6)
    rule(f, x0, y + 22, k, tot, sub, step); return x0, x1


def f03():
    f = Fig("sks03_keisan", 494, "図面から実際は「分母を掛ける」、実際から図面は「分母で割る」です。", "mm のまま計算し、最後に 1,000 で割って m に直します。")
    a, b = f.panels(["図面 → 実際（1/200 の図面）", "実際 → 図面（1/100 で描く）"], ["n", "t"]); k, s = 3.3, 26
    x0, x1 = sheetline(f, a.cx - 10, 104, 45, k, 60, 2); f.t((x0 + x1) / 2, 84, "図面では 45 mm", 17, "navy", True)
    f.arrow(a.x0 + 82, 174, a.x0 + 82, 228, "orange", 4); f.t(a.x0 + 104, 188, "45 × 200 ＝ 9,000 mm", 19, "orange", True, "l"); f.t(a.x0 + 104, 216, "9,000 ÷ 1,000 ＝ 9.0 m", 18, "navy", True, "l"); real(f, a.cx, 352, 9.0, s, "実際は 9.0 m")
    real(f, b.cx, 178, 7.2, s, "実際は 7.2 m ＝ 7,200 mm"); f.arrow(b.x0 + 82, 234, b.x0 + 82, 284, "orange", 4); f.t(b.x0 + 104, 259, "7,200 ÷ 100 ＝ 72 mm", 19, "orange", True, "l")
    x0, x1 = sheetline(f, b.cx - 10, 338, 72, k, 80, 5); f.t((x0 + x1) / 2, 316, "図面では 72 mm", 17, "navy", True); F.append(f)


def f04():
    f = Fig("sks04_menseki", 396, "面積は「分母 × 分母」倍になるので、長さとは別に計算します。", "1/200 の 1 cm は 2 m。正方形の面積は 2 m × 2 m ＝ 4 m^2 です。")
    a, b = f.panels(["1/100 の図面", "1/200 の図面"], ["n", "t"]); k, s = 30, 68                    # k=px/紙の cm、s=px/実際の m
    for p, m in ((a, 1), (b, 2)):
        yc = 176; x = p.x0 + 66; f.rect(x, yc - k / 2, k, k, "#fbe3d2", "orange", 2.4); f.t(x + k / 2, yc - 34, "1 cm 角", 16, "slate"); f.t(x + k / 2, yc + 36, "1 cm^2", 18, "orange", True)
        f.arrow(x + 58, yc, x + 108, yc, "slate", 3.4, 11); X = x + 168 + (0 if m == 2 else 34)
        for i in range(m):
            for j in range(m): f.rect(X + i * s, yc - m * s / 2 + j * s, s, s, "#d8efe9", "teal", 1.8); f.t(X + (i + .5) * s, yc - m * s / 2 + (j + .5) * s, "1 m^2", 17, "teald", True)
        f.dim(X, X + m * s, yc - m * s / 2 - 20, f"{m} m", ext=yc - m * s / 2 - 4); f.vdim(X + m * s + 18, yc - m * s / 2, yc + m * s / 2, f"{m} m", ext=X + m * s + 4)
        f.t(p.cx, 286, f"図面の 1 cm^2 ＝ 実際の {m * m} m^2", 20, "teald" if m == 2 else "navy", True)
    F.append(f)


def f05():
    f = Fig("sks05_bairitsu", 446, "拡大・縮小の倍率は「もとの分母 ÷ 新しい分母」です。", "図面に描かれた 6 m の壁の長さを比べても、同じ倍率になります。")
    ps = f.panels(["もとの図面 1/100", "1/100 を 1/50 にする", "1/100 を 1/200 にする"], ["n", "t", "t"], [1, 1.3, 1], size=19); k = 2.0
    for p, n in zip(ps, (100, 50, 200)):
        s = k * 1000 / n; w, h = 6 * s, 4 * s; x = p.cx - w / 2; y = 108; room(f, x, y, s); mm = 6000 // n
        if mm > 50: f.dim(x, x + w, y - 24, f"{mm} mm", ext=y - 6)
        else: f.arrow(x, y - 14, x + w, y - 14, "slate", 1.6, 8, both=True); f.t(p.cx, y - 28, f"{mm} mm", 16, "slate")
    a, b, c = ps; f.t(a.cx, 214, "6 m の壁が 60 mm", 17, "navy", True); f.t(a.cx, 242, "これを 100 % とする", 16, "slate")
    f.t(b.cx, 200, "6 m の壁が 120 mm", 17, "navy", True); f.t(c.cx, 180, "6 m の壁が 30 mm", 17, "navy", True)
    for p, e, g, z in ((b, "100 ÷ 50 ＝ 2", "200 %", "120 ÷ 60 ＝ 2 倍"), (c, "100 ÷ 200 ＝ 0.5", "50 %", "30 ÷ 60 ＝ 0.5 倍")):
        y = 306; f.t(p.cx, y - 2, e + f" → {g}", 19, "teald", True, maxw=p.w - 8); f.t(p.cx, y + 30, "壁の長さ " + z, 16, "slate", maxw=p.w - 6)
    F.append(f)


def f06():
    f = Fig("sks06_youshi", 436, "A1 で 1/100 の図面は、A3 に縮小すると 1/200 になります。", "長さの目盛り（スケールバー）は一緒に縮むので、縮小後もそのまま使えます。")
    a, b = f.panels(["A1 で 1/100", "A3 に縮小（50 %）→ 1/200"], ["n", "t"], [1.35, 1]); k = 0.4
    for p, (W1, H1), n in ((a, (841, 594), 100), (b, (420, 297), 200)):
        w, h = W1 * k, H1 * k; x, y = p.cx - w / 2 - (8 if n == 100 else 0), 98; s = k * 1000 / n; f.rect(x + 4, y + 4, w, h, "#dfe6ec"); f.rect(x, y, w, h, "white", "slate", 2)
        gx, gy = x + w * 0.12, y + h * 0.14; grid(f, gx, gy, s, s, range(0, 65, 8), range(0, 33, 8), 10 * 100 / n)
        yb = gy + 32 * s + h * 0.15; f.rect(gx, yb, 10 * s, 6 * 100 / n + 1, "navy"); f.rect(gx + 10 * s, yb, 10 * s, 6 * 100 / n + 1, "white", "navy", 1.4); f.t(gx + 20 * s + 10, yb + 3, "20 m", 16 if n == 100 else 14.5, "navy", a="l")
        f.t(p.cx - (8 if n == 100 else 0), y - 16, f"横 {W1} mm × 縦 {H1} mm", 15.5, "slate")
    f.t(b.cx, 254, "図面の 1 cm は", 17, "slate"); f.t(b.cx, 282, "1 m から 2 m に変わる", 19, "teald", True); f.t(b.cx, 316, "420 ÷ 841 ＝ 約 0.5", 17, "navy"); F.append(f)


def f07():
    f = Fig("sks07_wakaranai", 440, "書かれた寸法 ÷ 測った長さ ＝ 縮尺の分母。この図面は 1/150 です。", "縦と横で同じ値になれば、図面がゆがまずに印刷されていると確かめられます。")
    a, b = f.panels(["寸法が書いてある所を測る", "割り算で分母を出す"], ["n", "t"], [1.25, 1]); k = 5.0
    x, y = a.x0 + 178, 120; w, h = 40 * k, 30 * k; grid(f, x, y, w, h, (0, 1), (0, 1), 16); f.dim(x, x + w, y - 28, "6,000", ext=y - 10); f.vdim(x + w + 28, y, y + h, "4,500", ext=x + w + 10)
    rule(f, x, y + h + 26, k, 50, 2)
    for u in (x, x + w): f.line(u, y + h + 10, u, y + h + 25, "red", 1.6)
    xr = x - 62; f.rect(xr, y - 8, 36, 40 * k + 16, "#fff8e6", "slate", 1.6)                       # 縦の定規（右端に目盛り）
    for i in range(9): v = y + i * 5 * k; g = i % 2 == 0; f.line(xr + 36 - (13 if g else 7), v, xr + 36, v, "slate", 1.8 if g else 1.1); g and f.t(xr + 12, v + (0 if 0 < i < 8 else 0), str(i * 5), 14.5, "slate")
    for v in (y, y + h): f.line(x - 25, v, x - 10, v, "red", 1.6)
    f.t(x + w / 2, y + h - 30, "横 40 mm", 17, "red", True); f.t(x + 58, y + h / 2 - 12, "縦 30 mm", 17, "red", True)
    f.t(xr - 10, y + 75, "定規", 16, "slate", a="r"); f.t(xr - 10, y + 97, "（mm）", 14.5, "slate", a="r")
    for i, (h1, e) in enumerate((("横の寸法で計算", "6000 ÷ 40 ＝ 150"), ("縦の寸法で確かめ", "4500 ÷ 30 ＝ 150"))): Y = 100 + i * 82; f.t(b.cx, Y, h1, 16.5, "slate"); f.t(b.cx, Y + 32, e, 22, "navy", True)
    f.line(b.x0 + 30, 250, b.x1 - 30, 250, "line", 1.6); f.t(b.cx, 282, "2か所とも 150", 18, "teald", True); f.t(b.cx, 316, "縮尺は 1/150", 23, "teald", True); F.append(f)


def f08():
    f = Fig("sks08_sankaku", 470, "図面の縮尺と同じ面を当てると、目盛りの数字がそのまま m になります。", "同じ 60 mm でも、1/200 の図面なら実際は 12 m です。")
    a, b = f.panels(["三角スケール", "同じ 60 mm の線を3つの面で読むと"], ["n", "t"], [1, 2.35], size=20); k = 6.0
    # 三角柱の定規（斜めに見た図）
    x, y = a.x0 + 44, 236; tri = [(x, y), (x + 60, y), (x + 30, y - 52)]; dx, dy = 142, -82
    P = lambda q, t: (q[0] + dx * t, q[1] + dy * t); f.poly([tri[2], P(tri[2], 1), P(tri[1], 1), tri[1]], "#fff8e6", "slate", 2); f.poly(tri, "#efe2bd", "slate", 2)
    for i in range(1, 20):
        t = i / 20; L = 0.24 if i % 5 == 0 else 0.13
        for u, v in ((tri[2], tri[1]), (tri[1], tri[2])): p = P(u, t); q = (p[0] + (v[0] - u[0]) * L, p[1] + (v[1] - u[1]) * L); f.line(*p, *q, "slate", 1.5 if i % 5 == 0 else 1.0)
    f.t(a.cx, 278, "面ごとに、ちがう縮尺の", 16, "slate"); f.t(a.cx, 302, "目盛りが付いた定規", 16, "slate")
    X = b.x0 + 112; y0 = 92; f.line(X, y0, X + 60 * k, y0, "navy", 7); f.t(X - 14, y0, "図面の線", 16.5, "navy", True, "r")
    for u in (X, X + 60 * k): f.line(u, y0 + 8, u, 284, "red", 1.5, "5 4")
    for i, n in enumerate((100, 200, 300)):
        y = 122 + i * 56; g = n // 100; assert abs(60 * n / 1000 - 6 * g) < 1e-9
        ruler(f, X, y, 60 * k, 6, [str(j * g) for j in range(7)], 36, 5 if g != 2 else 4); f.t(X - 21, y + 18, f"1/{n} の面", 16.5, "teald", True, "r"); f.t(X + 60 * k + 22, y + 18, f"→ {6 * g} m", 20, "teald", True, "l")
    f.t(b.cx, 310, "1/100 の面で 6 と読んだとき", 16, "slate"); f.t(b.cx, 344, "1/10 の図面は 6 ÷ 10 ＝ 0.6 m　　1/1,000 の図面は 6 × 10 ＝ 60 m", 16.5, "navy", True, maxw=b.w - 10); F.append(f)


def f09():
    f = Fig("sks09_daishou", 446, "分母が小さい 1/50 が「大縮尺」、分母が大きい 1/500 が「小縮尺」です。", "大縮尺は狭い範囲をくわしく、小縮尺は広い範囲をまとめて描きます。")
    a, b = f.panels(["大縮尺（1/50）", "小縮尺（1/500）"], ["t", "n"]); L = 220                                   # どちらも紙の 100 mm 角
    y = 92
    for p, n in ((a, 50), (b, 500)):
        x = p.x0 + 26; s = L / (100 * n / 1000); f.rect(x, y, L, L, "white", "slate", 1.8); R = lambda u, v, w, h, fl, c="navy", sw=1.6: f.rect(x + u * s, y + v * s, w * s, h * s, fl, c, sw)
        if n == 50:                                                             # 5 m 角：柱0.6 m・壁0.2 m・ドア0.9 m
            R(0.8, 0.9, 4.2, 0.2, CONC2); R(0.7, 0.8, 0.2, 4.2, CONC2); R(0.5, 0.7, 0.6, 0.6, "navy"); R(2.2, 0.86, 1.6, 0.28, "white", "blue", 2); f.line(x + 2.2 * s, y + 1.0 * s, x + 3.8 * s, y + 1.0 * s, "blue", 2)
            f.rect(x + 0.64 * s, y + 3.0 * s, 0.32 * s, 0.9 * s, "white"); f.line(x + 0.9 * s, y + 3.0 * s, x + 1.8 * s, y + 3.0 * s, "orange", 2.4); f.path(f"M {x + 1.8 * s:.1f} {y + 3.0 * s:.1f} A {0.9 * s:.1f} {0.9 * s:.1f} 0 0 1 {x + 0.9 * s:.1f} {y + 3.9 * s:.1f}", "orange", 1.5)
            q = x + L + 14
            for lb, ly, tx, ty in (("窓", 126, 3.75, 0.98), ("ドア", 226, 1.72, 3.35)): f.line(q, ly, x + tx * s, y + ty * s, "slate", 1.4); f.circle(x + tx * s, y + ty * s, 3, "slate", None); f.t(q + 6, ly, lb, 17, "navy", True, "l")
            f.leader(x + 82, y + 84, x + 40, y + 50); f.t(x + 88, y + 90, "柱", 17, "navy", True, "l"); f.t(q + 6, 278, "壁の厚さや", 15.5, "slate", a="l"); f.t(q + 6, 300, "窓の枠まで描ける", 15.5, "slate", a="l")
        else:                                                                   # 50 m 角：道路6 m・敷地・建物24×16 m
            R(0, 41, 50, 6, "#e4e8ec", "slate", 1.2); f.rect(x + 5 * s, y + 6 * s, 40 * s, 35 * s, "none", "slate", 1.8, dash="9 4 2 4"); R(12, 13, 24, 16, "#c9d9e8"); f.rect(x + 11.3 * s, y + 12.2 * s, 5 * s, 5 * s, "#f8dfd8", "red", 2)
            q = x + L + 14
            for lb, ly, tx, ty, c in (("左の図の範囲", 114, 14.5, 14.5, "red"), ("建物", 160, 32, 21, "navy"), ("敷地の境界線", 210, 45, 32, "navy"), ("道路", 262, 46, 44, "navy")): f.line(q, ly, x + tx * s, y + ty * s, "red" if c == "red" else "slate", 1.4); f.circle(x + tx * s, y + ty * s, 3, c if c == "red" else "slate", None); f.t(q + 6, ly, lb, 17, c, True, "l")
        f.dim(x, x + L, y + L + 22, f"紙の 100 mm ＝ {n / 10:g} m")
    F.append(f)


def f10():
    f = Fig("sks10_machigai", 450, "答えが、ありえる大きさか確かめます。", "寸法は、書かれた数字を読みます。", "o")
    a, b, c = f.panels(["掛け算と割り算が逆", "面積に分母を1回だけ", "縮小コピーを測る"], ["r", "r", "r"], size=18.5); y = 212
    def pair(p, e1, e2, g1, g2):
        f.cross(p.x0 + 20, y + 18, 8); f.check(p.x0 + 20, y + 100); f.line(p.x0 + 8, y + 62, p.x1 - 8, y + 62, "line", 1.4)
        for m, u, v, c in ((y + 18, e1, e2, "red"), (y + 100, g1, g2, "teald")):
            f.t(p.x0 + 42, m - (13 if v else 0), u, 18, c, True, "l", maxw=p.w - 44); v and f.t(p.x0 + 42, m + 14, v, 16, "slate", a="l", maxw=p.w - 44)
    k = 3.3; x0, x1 = sheetline(f, a.cx - 14, 128, 50, k, 60, 4, 20); f.t(a.cx, 90, "1/100 で 50 mm", 16.5, "navy", True); pair(a, "50 ÷ 100 ＝ 0.5 mm", None, "50 × 100 ＝ 5,000 mm", "実際は 5 m")
    g = 30; X, Y = b.cx - 1.5 * g, 110
    for i in range(3):
        for j in range(2): f.rect(X + i * g, Y + j * g, g, g, "#fbe3d2", "orange", 1.8)
    f.t(b.cx, 90, "1/100 で 3 cm × 2 cm", 16.5, "navy", True); f.t(X + 3 * g + 14, Y + g, "6 cm^2", 17, "orange", True, "l"); pair(b, "6 × 100 ＝ 600 cm^2", "0.06 m^2", "3 m × 2 m ＝ 6 m^2", None)
    k = 3.3; w = 30 * k; X = c.cx - 20 * k - 4; f.line(X, 146, X + w, 146, "#9fb3c6", 5); [f.rect(u - 6, 140, 12, 12, "navy") for u in (X, X + w)]; f.dim(X, X + w, 122, "6,000", ext=138); [f.line(u, 153, u, 162, "red", 1.6) for u in (X, X + w)]; rule(f, X, 163, k, 40, 4, 20, h=28); f.t(c.cx, 90, "A3 に縮小した図面で 30 mm", 16.5, "navy", True, maxw=c.w - 8)
    pair(c, "30 × 100 ＝ 3,000 mm", "実際の半分になる", "書かれた 6,000 を読む", None); F.append(f)


def f11():
    f = Fig("sks11_mondai", 330, "掛けるのか割るのかを、先に決めてから計算しましょう。", None, "o")
    a, b = f.panels(["問題（1）　実際の長さは？", "問題（2）　コピーの倍率は？"], ["o", "o"]); x0, x1 = sheetline(f, a.cx - 10, 158, 84, 3.5, 90, 5); f.t(a.cx, 96, "1/50 の図面で、柱の間隔が 84 mm", 17.5, "navy", True); f.t(a.cx, 240, "実際の間隔は何 m か", 17.5, "orange", True)
    k = 2.0; s = k * 1000 / 200; X, Y = b.x0 + 72, 130; room(f, X, Y, s, 8, 6); f.t(X + 4 * s, 212, "1/200", 18, "navy", True); f.arrow(X + 112, 160, X + 176, 160, "orange", 4); f.t(X + 144, 136, "何 %？", 18, "orange", True)
    s *= 2; X2 = X + 206; room(f, X2, 100, s, 8, 6); f.t(X2 + 4 * s, 156, "1/100", 18, "navy", True); F.append(f)


def f12():
    f = Fig("sks12_kaitou", 410, "答えは、（1）が 4.2 m、（2）が 200 % です。", "（2）は、同じ 8 m の部屋の幅が 40 mm から 80 mm になることでも確かめられます。")
    a, b = f.panels(["解答（1）　分母を掛ける", "解答（2）　もとの分母 ÷ 新しい分母"], ["t", "t"], size=20); real(f, a.cx, 206, 4.2, 34, "実際は 4.2 m"); f.t(a.cx, 276, "84 × 50 ＝ 4,200 mm", 20, "teald", True); f.t(a.cx, 306, "4,200 ÷ 1,000 ＝ 4.2 m", 18, "navy", True)
    k = 1.9; s = k * 1000 / 200; X, Y = b.x0 + 72, 142; room(f, X, Y, s, 8, 6); f.arrow(X, Y - 14, X + 8 * s, Y - 14, "slate", 1.6, 8, both=True); f.t(X + 4 * s, Y - 30, "40 mm", 16, "slate"); f.t(X + 4 * s, 222, "1/200", 17, "navy", True); f.arrow(X + 108, 166, X + 168, 166, "orange", 4); f.t(X + 138, 144, "200 %", 18, "orange", True)
    s *= 2; X2 = X + 200; room(f, X2, 116, s, 8, 6); f.dim(X2, X2 + 8 * s, 92, "80 mm", ext=110); f.t(X2 + 4 * s, 172, "1/100", 17, "navy", True); f.t(b.cx, 276, "200 ÷ 100 ＝ 2 → 200 %", 20, "teald", True); f.t(b.cx, 306, "80 ÷ 40 ＝ 2 倍で一致", 17, "slate"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
