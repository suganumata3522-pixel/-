# -*- coding: utf-8 -*-
"""勾配の計算 — 図版。色の約束：水平＝緑、高さ＝橙、斜め＝紺"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *
F = []; DRAWN = []                      # DRAWN：図に描いた勾配（図の名前, 表している勾配, 水平px, 高さpx）。check.py で照合する
ORD, SKY = "#b24d0c", "#e6f0f8"          # 橙の文字、雪の塗り
deg = lambda s: math.degrees(math.atan(s))


class Fig(Fig):
    """数式の = と × の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("\\approx ", "≒").replace("×", "\\,×\\,").replace("=", "\\,=\\,").replace("≒", "\\,≒\\,"), *a, **k)


def tri(f, x, y, run, s, right=True, fill="#eef3f8", w=(4.5, 4.5, 4.5), cd="navy", sq=True):
    """勾配 s の直角三角形。(x,y)=低いほうの角、run=水平の長さ px。水平＝緑、高さ＝橙、斜め＝cd。戻り値=高いほうの角"""
    d = 1 if right else -1; X, Y = x + d * run, y - run * s; f.poly([(x, y), (X, y), (X, Y)], fill)
    if sq: q = min(13, run * s * 0.35); f.path(f"M {X - d * q:.1f} {y:.1f} V {y - q:.1f} H {X:.1f}", "slate", 1.5)
    f.line(x, y, X, y, "teal", w[0], cap="round"); f.line(X, y, X, Y, "orange", w[1], cap="round"); f.line(x, y, X, Y, cd, w[2], cap="round"); DRAWN.append((f.name, s, run, run * s)); return X, Y


def mark(f, x, y, L, s, left=False, size=16.5, w=2.2):
    """屋根勾配の記号。(x,y)=横の辺の、棟に近い端。L=横の辺（10 にあたる）の px。left=True は左下がりの屋根用"""
    d = -1 if left else 1; B, C = (x + d * L, y), (x + d * L, y + L * s); f.poly([(x, y), B, C], "white", "navy", w, join="miter")
    f.t(x + d * L / 2, y - size * 0.85, "10", size, "teald", True); f.t(x + d * (L + 8), y + L * s / 2, f"{s * 10:g}", size, ORD, True, "r" if left else "l"); DRAWN.append((f.name, s, L, L * s))


def ngok(f, p, y, ng, ok, size=19, h=56, gap=10):
    """誤り（×）と正しい例（○）の2段"""
    f.rect(p.x0 + 6, y, p.w - 12, h, "#fdf1ee", None); f.rect(p.x0 + 6, y + h + gap, p.w - 12, h, "#e9f6f2", None); f.cross(p.x0 + 32, y + h / 2, 8); f.check(p.x0 + 32, y + h * 1.5 + gap, 10)
    f.t(p.x0 + 56, y + h / 2, ng, size, "red", True, "l", maxw=p.w - 70); f.t(p.x0 + 56, y + h * 1.5 + gap, ok, size, "teald", True, "l", maxw=p.w - 70)


def f01():
    f = Fig("kbi01_toha", 430, "勾配は「高さ ÷ 水平の長さ」で計算します。", "斜めの長さで割った 0.6 は、勾配とは別の値です。")
    a, b = f.panels(["坂を横から見ると、直角三角形になる", "水平に 4 m 進むと 3 m 上がる坂"], ["n", "t"], [1.12, 1]); k = 66; x, y = 122, 300
    ground(f, 22, 104, y + 1); person(f, 62, y, 1.6 * k); X, Y = tri(f, x, y, 4 * k, 0.75)
    f.t((x + X) / 2, y + 24, "水平の長さ 4 m", 18, "teald", True); f.t(X + 10, (y + Y) / 2, "高さ 3 m", 18, ORD, True, "l"); t = math.radians(deg(0.75)); f.t((x + X) / 2 - 19 * math.sin(t), (y + Y) / 2 - 19 * math.cos(t), "斜めの長さ 5 m", 17, "navy", True, rot=-deg(0.75), halo=True)
    for y0, bg, c, s, q in ((80, "#e9f6f2", "teald", "水平の長さで割る", "勾配=\\frac{3}{4}=0.75\\,（75\\,%）"), (212, "#fdf1ee", "red", "斜めの長さで割る", "\\frac{3}{5}=0.6")):
        f.rect(b.x0 + 8, y0, b.w - 16, 120, bg, None); (f.check if c == "teald" else f.cross)(b.x0 + 34, y0 + 26, 10 if c == "teald" else 8); f.t(b.x0 + 56, y0 + 26, s, 18, c, True, "l"); f.eq(b.cx, y0 + 78, q, 23, c)
    F.append(f)


def f02():
    f = Fig("kbi02_kakikata", 446, "1/2、50 %、5寸勾配、約26.6° は、どれも同じ傾きです。", "水平をいくつと見るかで、高さの数字が変わります。")
    a, b = f.panels(["同じ三角形に、3組の数字を書き込む", "4つの書き方"], ["n", "t"], [1.5, 1]); x, y, L = 70, 244, 310; X, Y = tri(f, x, y, L, 0.5, w=(3.5, 3.5, 5))
    for (v, h), n, yy, xx, c in ((("2", "1"), "分数", 272, X + 26, "teal"), (("100", "50"), "％", 302, X + 70, "blue"), (("10", "5"), "寸", 332, X + 122, "purple")):
        f.dim(x, X, yy, v, c, 18, ext=y + 8); f.t(x - 10, yy, n, 15.5, c, True, "r"); f.vdim(xx, Y, y, h, c, 18, ext=X + 8); f.t(xx, Y - 14, n, 15.5, c, True)
    angle(f, x, y, 66, 0, deg(0.5), None, "red", 3); f.t(x + 128, y - 27, "約26.6°", 18, "red", True)
    for i, (n, v, s, c) in enumerate((("分数", "1/2", "水平 2 に対して 1", "teal"), ("％", "50 %", "水平 100 に対して 50", "blue"), ("寸", "5寸勾配", "水平 10 に対して 5", "purple"), ("角度", "約26.6°", "水平な線との間の角", "red"))):
        yy = 98 + i * 66; f.rect(b.x0 + 14, yy - 22, 74, 44, c, None, rx=5); f.t(b.x0 + 51, yy, n, 18, "white", True); f.t(b.x0 + 106, yy - 11, v, 21, c, True, "l"); f.t(b.x0 + 106, yy + 15, s, 15.5, "slate", a="l")
    F.append(f)


def f03():
    f = Fig("kbi03_kakudo", 440, "30 % は約16.7°、30° は約58 % で、別の傾きです。", "高さと水平の長さが同じ 100 % の勾配は 45° です。90° ではありません。")
    a, b = f.panels(["実際の角度で描いた勾配", "電卓で直す順番"], ["n", "t"], [1.18, 1]); x, y, R = 40, 320, 300; f.line(x, y, x + 336, y, "slate", 2.4); f.t(x + 346, y, "水平", 16.5, "slate", a="l")
    for s, lb, c, w, r in ((0.1, "10 %（約5.7°）", "slate", 3, 0), (0.3, "30 %（約16.7°）", "teal", 5, 176), (math.tan(math.radians(30)), "30°（約58 %）", "red", 5, 128), (1.0, "100 %（45°）", "navy", 3.4, 78)):
        t = math.atan(s); q = (x + R * math.cos(t), y - R * math.sin(t)); f.line(x, y, *q, c, w, cap="round"); f.t(q[0] + 10, q[1] - 2, lb, 17.5, "teald" if c == "teal" else c, True, "l"); DRAWN.append((f.name, s, R * math.cos(t), R * math.sin(t)))
        if r: angle(f, x, y, r, 0, deg(s), None, c, 2.4)
    f.circle(x, y, 4, "slate", None)
    for y0, tt, c, bx, ar in ((92, "パーセント → 角度", "teal", ("30 %", "0.3", "約16.7°"), ("÷ 100", "tan^{-1}")), (226, "角度 → パーセント", "red", ("30°", "0.577", "約58 %"), ("tan", "× 100"))):
        f.t(b.x0 + 14, y0, tt, 18, "teald" if c == "teal" else c, True, "l"); W1, g = 92, 60; X = b.x0 + 14
        for i, s in enumerate(bx):
            f.rect(X, y0 + 42, W1, 46, "white" if i < 2 else (HEAD_T if c == "teal" else HEAD_R), c, 2.2, rx=6); f.t(X + W1 / 2, y0 + 65, s, 18.5, "navy" if i < 2 else ("teald" if c == "teal" else c), True); X += W1
            if i < 2: f.arrow(X + 6, y0 + 65, X + g - 6, y0 + 65, "slate", 3, 10); f.t(X + g / 2, y0 + 41, ar[i], 16, "navy", True); X += g
    F.append(f)


def f04():
    f = Fig("kbi04_sun", 484, "水平 10 に対する高さが、そのまま「○寸勾配」の数字になります。", "左の線も右の屋根も、実際の角度で描いています。")
    a, b = f.panels(["1マスを1寸として、水平に10寸進む", "屋根にすると"], ["n", "t"], [1.3, 1]); u = 25.5; x, y = 54, 352; X = x + 10 * u
    for i in range(11): f.line(x + u * i, y, x + u * i, y - 10 * u, "line", 1.1); f.line(x, y - u * i, X, y - u * i, "line", 1.1)
    for k, c, w in ((2, "slate", 2.6), (3, "teal", 4.6), (4, "red", 4.6), (5, "blue", 3.6), (6, "purple", 3.6), (10, "navy", 3.6)): s = k / 10; f.line(x, y, X, y - 10 * u * s, c, w, cap="round"); f.t(X + 14, y - 10 * u * s, f"{k}寸勾配（{'約' if k < 10 else ''}{deg(s):.{0 if k == 10 else 1}f}°）", 17, "teald" if c == "teal" else c, True, "l"); DRAWN.append((f.name, s, 10 * u, 10 * u * s))
    f.dim(x, X, y + 24, "水平 10寸", "teal", 17, ext=y + 4)
    for (k, cx, yy) in ((3, b.x0 + 104, 196), (4, b.x0 + 296, 196), (6, b.x0 + 104, 352), (10, b.x0 + 296, 352)):
        w = 116; house(f, cx - w / 2, yy, w, 46, w / 2 * k / 10, 15, win=1); f.t(cx, yy + 21, f"{k}寸勾配", 17, "navy", True); DRAWN.append((f.name, k / 10, w / 2, w / 2 * k / 10))
    F.append(f)


def f05():
    f = Fig("kbi05_kigou", 424, "10 が水平、4 が高さ。この記号は4寸勾配を表します。", "数字が 10 と 3 なら3寸勾配、10 と 5 なら5寸勾配です。")
    a, b = f.panels(["屋根の図面に出てくる三角の記号", "記号を大きくすると"], ["n", "t"], [1.2, 1]); x, y, w, h, s = 84, 318, 300, 96, 0.4; ground(f, 20, a.x1 - 14, y + 1); house(f, x, y, w, h, w / 2 * s, 40, win=2); DRAWN.append((f.name, s, w / 2, w / 2 * s))
    rx, ry = x + w / 2, y - h - w / 2 * s; mx = rx + 52; mark(f, mx, ry + 52 * s - 18, 100, s, size=18, w=2.6); f.t(rx + 118, 98, "屋根勾配の記号", 17, "navy", True); f.line(rx + 118, 110, rx + 108, 130, "slate", 1.5)
    x, y = b.x0 + 48, 134; L = 250; f.poly([(x, y), (x + L, y), (x + L, y + L * s)], "#e9f6f2"); f.line(x, y, x + L, y, "teal", 5, cap="round"); f.line(x + L, y, x + L, y + L * s, "orange", 5, cap="round"); f.line(x, y, x + L, y + L * s, "navy", 4.4, cap="round"); DRAWN.append((f.name, s, L, L * s))
    f.path(f"M {x + L - 13} {y} V {y + 13} H {x + L}", "slate", 1.5); f.t(x + L / 2, y - 22, "水平 10", 20, "teald", True); f.t(x + L + 12, y + L * s / 2, "高さ 4", 20, ORD, True, "l"); angle(f, x, y, 84, 0, -deg(s), None, "red", 2.6); f.t(x + 134, y + 23, "約21.8°", 17, "red", True)
    g = 26; f.line(x - 24, y + g - 24 * s, x + L + 10, y + g + (L + 10) * s, "#8fa3b8", 8); t = math.radians(deg(s)); f.t(x + L / 2 - 22 * math.sin(t) - 6, y + g + L / 2 * s + 22 * math.cos(t), "屋根の線と平行", 17, "slate", True, rot=deg(s), halo=True); F.append(f)


def f06():
    f = Fig("kbi06_reidai", 446, "高さは水平 × 勾配、斜めの長さは三平方の定理で求めます。", "軒の出（柱より外に出る部分）は、計算に含めていません。")
    a, b = f.panels(["切妻屋根の片側（4寸勾配）", "順番に計算する"], ["n", "t"], [1.3, 1]); s = 0.4; x, y, L = 62, 250, 330
    f.rect(x - 8, y, 16, 64, CONC2, "navy", 1.8); f.line(x + L, y - L * s, x + L + 100, y - L * s + 100 * s, "#9fb3c6", 6, cap="round"); f.line(x, y, x - 34, y + 34 * s, "#9fb3c6", 6, cap="round"); X, Y = tri(f, x, y, L, s); f.line(X, Y - 22, X, 318, "slate", 1.5, CHAIN)
    f.t(X, Y - 34, "棟", 17, "slate", True); f.dim(x, X, 338, "水平 3,640 mm", "teal", 17, ext=320); f.t(X + 12, (y + Y) / 2 + 22, "高さ ？", 19, ORD, True, "l"); t = math.radians(deg(s)); m = 0.64; f.t(x + L * m - 20 * math.sin(t), y - L * m * s - 20 * math.cos(t), "斜めの長さ ？", 18.5, "navy", True, rot=-deg(s), halo=True); mark(f, x + 104, y - 104 * s - 16, 78, s, left=True)
    for y0, tt, q, c, dy in ((82, "① 勾配を小数にする", "\\frac{4}{10}=0.4", "teal", 42), (178, "② 高さを求める", "3640\\times 0.4=1456\\,mm", "orange", 36), (262, "③ 斜めの長さを求める", "\\sqrt{3640^2+1456^2}\\approx 3920\\,mm", "navy", 44)): f.t(b.x0 + 16, y0, tt, 18, {"teal": "teald", "orange": ORD}.get(c, c), True, "l"); f.eq(b.cx, y0 + dy, q, 20.5, {"teal": "teald", "orange": ORD}.get(c, c))
    f.line(b.x0 + 16, 158, b.x1 - 10, 158, "line", 1.4); f.line(b.x0 + 16, 242, b.x1 - 10, 242, "line", 1.4); F.append(f)


def f07():
    f = Fig("kbi07_nobiritsu", 440, "4寸勾配では、斜めの長さが水平の長さの約 1.077 倍になります。", "この倍率が「勾配伸び率」です。急な勾配ほど大きくなります。")
    a, b = f.panels(["斜めの線を、水平に倒して比べる（4寸勾配）", "水平を 1 としたときの斜めの長さ"], ["n", "t"], [1.12, 1]); s = 0.4; x, y, L = 44, 256, 344; D = L * math.hypot(1, s); X, Y = tri(f, x, y, L, s)
    f.t(X - 12, (y + Y) / 2 + 20, "0.4", 18, ORD, True, "r"); A = [deg(s) * (1 - i / 30) for i in range(31)]; f.curve([(x + D * math.cos(math.radians(v)), y - D * math.sin(math.radians(v))) for v in A[:-2]], "red", 2.4, "7 5"); f.arrow(x + D + 0.3, y - 13, x + D, y - 1, "red", 2.4, 10); f.line(X + 3, y, x + D, y, "red", 5)
    f.dim(x, X, y + 30, "水平 1", "teal", 18, ext=y + 6); f.dim(x, x + D, y + 62, "斜め 1.077", "red", 18, ext=y + 6); t = math.radians(deg(s)); f.t(x + L * 0.5 - 19 * math.sin(t), y - L * 0.5 * s - 19 * math.cos(t), "斜めの長さ", 17.5, "navy", True, rot=-deg(s), halo=True)
    X1, U = b.x0 + 74, 206; f.line(X1 + U, 76, X1 + U, 314, "slate", 1.5, "5 4"); f.t(X1 + U, 330, "1.000", 16, "slate"); f.line(X1, 76, X1, 314, "navy", 2)
    for i, k in enumerate((3, 4, 5, 6, 10)): v = math.hypot(1, k / 10); yy = 98 + i * 48; f.t(X1 - 12, yy, f"{k}寸", 18, "navy", True, "r"); f.rect(X1, yy - 14, U, 28, STEEL, "navy", 1.8); f.rect(X1 + U, yy - 14, U * (v - 1), 28, "#f3c9bf", "red", 1.8); f.t(X1 + U * v + 9, yy, f"{v:.3f}", 18, "red", True, "l")
    F.append(f)


def f08():
    f = Fig("kbi08_menseki", 446, "屋根の面積 ＝ 真上から見た面積 × 勾配伸び率 です。", "どの面も同じ勾配の屋根なら、面積も同じ倍率で増えます。")
    a, b = f.panels(["4寸勾配の切妻屋根と、真上から見た形", "屋根の面積を求める"], ["n", "t"], [1.32, 1]); s = 28; x, y = 38, 330; v = (10 * 0.5 * s * math.cos(math.radians(42)), -10 * 0.5 * s * math.sin(math.radians(42))); W8, up, R = 8 * s, 106, 1.6 * s
    P = lambda Y, d, z: (x + Y * s + v[0] * d, y + v[1] * d - z); f.poly([P(0, 0, 0), P(8, 0, 0), P(8, 1, 0), P(0, 1, 0)], "#d8efe9", "teal", 2.2)
    for q in ((0, 0), (8, 0), (8, 1)): f.line(*P(q[0], q[1], 0), *P(q[0], q[1], up), "slate", 1.4, "5 4")
    f.poly([P(0, 0, up), P(4, 0, up + R), P(4, 1, up + R), P(0, 1, up)], "#b9c9d8", "navy", 2.2); f.poly([P(8, 0, up), P(4, 0, up + R), P(4, 1, up + R), P(8, 1, up)], "#c9d6e2", "navy", 2.2); f.poly([P(0, 0, up), P(4, 0, up + R), P(8, 0, up)], "#f7f3ea", "navy", 2.2); DRAWN.append((f.name, 0.4, 4 * s, R))
    c = P(3.5, 0.5, 0); f.t(c[0], c[1] - 10, "真上から見た面積", 16.5, "teald", True); f.t(c[0], c[1] + 14, "80 m^2", 20, "teald", True); f.dim(x, x + W8, y + 16, "8 m", "slate", 16); q = P(8, 0.5, 0); f.t(q[0] + 14, q[1] + 8, "10 m", 16, "slate", a="l")
    q = P(6.4, 0.72, up + R * 0.4); f.leader(x + 344, 96, *q); f.t(x + 350, 88, "屋根の2面", 17, "navy", True, "l"); f.t(x + 350, 114, "約 86.2 m^2", 20, "red", True, "l")
    for yy, tt, eq, c, z in ((88, "真上から見た面積", "10\\times 8=80\\,m^2", "teald", 21), (176, "勾配伸び率（4寸勾配）", "1.077", "red", 23), (264, "屋根の面積", "80\\times 1.077=86.16\\,m^2", "navy", 21)): f.t(b.x0 + 16, yy, tt, 18, c, True, "l"); f.eq(b.cx, yy + 36, eq, z, c)
    f.line(b.x0 + 16, 150, b.x1 - 10, 150, "line", 1.4); f.line(b.x0 + 16, 238, b.x1 - 10, 238, "line", 1.4); f.t(b.cx, 334, "約 86.2 m^2", 21, "red", True); F.append(f)


def f09():
    f = Fig("kbi09_mizukoubai", 432, "1/100 の水勾配で 5 m 流すと、高さの差は 50 mm です。", "1 m ごとに 10 mm ずつ下がります。実際の傾きは、ほとんど水平に見えます。")
    f.panels("屋上の床を横から見た図（水平 5 m）", ["n"]); x, L, y, k = 176, 600, 118, 12; X = x + L; dp = L / 100 * k
    f.dim(x, X, 90, "水平の長さ 5 m", "teal", 17, ext=112); f.poly([(x, y), (X, y + dp), (X, y + dp + 44), (x, y + dp + 44)], CONC, "navy", 2); f.line(x, y, X, y, "slate", 1.6, "6 5"); f.curve([(x, y - 2), (X + 4, y + dp - 2), (X + 16, y + dp + 6)], "blue", 4); f.arrow(X + 16, y + dp + 4, X + 16, y + dp + 48, "blue", 4, 12)
    for i in range(1, 6):
        XX = x + L * i / 5; d = dp * i / 5; f.line(XX, y, XX, y + d - 5, "orange", 3)
        if i < 5: f.t(XX, y + d + 16, f"{10 * i} mm", 16.5, ORD, True)
    f.t(X + 10, y + dp / 2 - 6, "50 mm", 21, ORD, True, "l"); f.t(X + 30, y + dp - 6, "水下（低い側）", 16.5, "navy", True, "l"); f.t(X + 30, y + dp + 32, "排水口へ", 16.5, "blue", True, "l"); f.t(x - 12, y, "水上（高い側）", 16.5, "navy", True, "r"); f.t(x - 12, y + 52, "傾きを", 16, "slate", a="r"); f.t(x - 12, y + 75, "12倍に強調", 16, "slate", a="r")
    y2 = 292; f.poly([(x, y2), (X, y2 + L / 100), (X, y2 + 24), (x, y2 + 24)], CONC, "navy", 1.8); f.line(x, y2, X, y2, "slate", 1.4, "6 5"); f.t(x - 12, y2 + 12, "実際の傾き", 16.5, "navy", True, "r"); f.t(X + 10, y2 + 12, "1/100（約0.57°）", 16.5, "navy", True, "l"); DRAWN.append((f.name, 0.01, L, L / 100)); F.append(f)


def f10():
    f = Fig("kbi10_slope", 436, "同じ高さを上がるとき、1/12 は 1/8 の 1.5倍の長さが必要です。", "移動等円滑化経路でも、高さ 16 cm 以下なら 1/8 まで認められています。")
    a, b = f.panels(["1/8 まで：階段に代わる傾斜路", "1/12 まで：移動等円滑化経路の傾斜路"], ["n", "t"], [0.84, 1.16]); k = 0.1; y = 278
    for p, n, x, c, law in ((a, 8, a.x0 + 22, "navy", "建築基準法施行令第26条"), (b, 12, b.x0 + 26, "teal", "バリアフリー法施行令第19条")):
        L, H = 300 * n * k, 300 * k; X = x + L; e = p.x1 - 14; f.poly([(x, y), (X, y - H), (e, y - H), (e, y)], CONC, "navy", 2); f.line(x, y, X, y - H, c, 5, cap="round"); person(f, (X + e) / 2, y - H - 1, 1600 * k); f.t((X + e) / 2, y - H / 2, "高さ 300 mm", 15.5, ORD, True, maxw=e - X - 6); f.line(X, y - H, X, y, "orange", 2.6); f.line(p.x0 + 6, y, e, y, "slate", 2.6); DRAWN.append((f.name, 1 / n, L, H))
        f.dim(x, X, y + 26, f"水平 {300 * n:,} mm", "teal", 17, ext=y + 4); s = 1 / n; f.t(x + L * 0.46, 178, f"1/{n} ＝ {'約 8.3' if n == 12 else '12.5'} %", 20, "teald" if c == "teal" else c, True); f.t(x + L * 0.46, 206, f"（約{deg(s):.1f}°）", 16.5, "slate"); f.t(p.cx, 336, law, 17, "teald" if c == "teal" else c, True)
    F.append(f)


def f11():
    f = Fig("kbi11_yuki", 436, "急な屋根ほど雪が滑り落ちやすく、雪の荷重を小さくできる場合があります。", "雪止めのある屋根では、雪が滑り落ちないので小さくできません。")
    a, b = f.panels(["ゆるい屋根（2寸勾配）：雪が残りやすい", "急な屋根（10寸勾配）：雪が滑り落ちやすい"], ["n", "t"]); w, h, y, o = 190, 84, 316, 24
    for p, s in ((a, 0.2), (b, 1.0)):
        x = p.cx - w / 2; wy = y - h; ground(f, p.x0 + 14, p.x1 - 14, y + 1); house(f, x, y, w, h, w / 2 * s, o, win=2); DRAWN.append((f.name, s, w / 2, w / 2 * s)); R = lambda X, up=0: (X, wy - w / 2 * s + abs(X - p.cx) * s - up)
        if s < 0.5: t = 34; f.poly([R(x - o, 1.5), R(x - o + 5, t - 7), R(x - o + 16, t), R(p.cx, t), R(x + w + o - 16, t), R(x + w + o - 5, t - 7), R(x + w + o, 1.5), R(p.cx, 1.5)], SKY, "blue", 2.2); f.t(p.cx, wy - w / 2 * s - t - 20, "雪がほぼ残る", 18, "blue", True)
        else:
            t = 13; f.poly([R(p.cx - 38, 1.5), R(p.cx - 30, t), R(p.cx, t + 4), R(p.cx + 30, t), R(p.cx + 38, 1.5), R(p.cx, 1.5)], SKY, "blue", 2.2)
            for d in (-1, 1):
                q0, q1 = R(p.cx + d * 60, 20), R(p.cx + d * 112, 20); f.arrow(*q0, *q1, "blue", 4.4, 12); gx = p.cx + d * (w / 2 + o + 38); f.curve([(gx - 48, y - 1)] + [(gx + 48 * math.cos(math.pi - math.pi * i / 20), y - 1 - 40 * math.sin(math.pi * i / 20)) for i in range(21)], "blue", 2.2); f.poly([(gx + 48 * math.cos(math.pi - math.pi * i / 20), y - 1 - 40 * math.sin(math.pi * i / 20)) for i in range(21)], SKY)
            f.t(p.cx - 166, 146, "滑り落ちる", 18, "blue", True)
    F.append(f)


def f12():
    f = Fig("kbi12_machigai", 440, "水平の長さで割り、％ と ° を見分け、分母の 0 の数を確かめます。", "迷ったら「1/100 は 1 m で 10 mm」に戻ると、桁の間違いに気づけます。")
    a, b, c = f.panels(["斜めの長さで割る", "30 % を 30° と思う", "1/100 と 1/10 の桁"], ["r", "r", "r"], size=19)
    x, y, L = a.x0 + 82, 176, 118; X, Y = tri(f, x, y, L, 0.75, w=(3.6, 3.6, 3.6)); f.t((x + X) / 2, y + 17, "4 m", 16.5, "teald", True); f.t(X + 9, (y + Y) / 2, "3 m", 16.5, ORD, True, "l"); f.t((x + X) / 2 - 16, (y + Y) / 2 - 14, "5 m", 16.5, "navy", True)
    x, y, R = b.x0 + 36, 176, 172; f.line(x, y, x + 190, y, "slate", 2)
    for s, lb, cc, r in ((0.3, "30 %", "teal", 96), (math.tan(math.radians(30)), "30°", "red", 62)): t = math.atan(s); q = (x + R * math.cos(t), y - R * math.sin(t)); f.line(x, y, *q, cc, 4.4, cap="round"); f.t(q[0] + 9, q[1], lb, 17.5, "teald" if cc == "teal" else cc, True, "l"); angle(f, x, y, r, 0, deg(s), None, cc, 2.2); DRAWN.append((f.name, s, R * math.cos(t), R * math.sin(t)))
    x, y, L = c.x0 + 24, 104, 196; f.line(x, y, x + L, y, "slate", 1.5, "5 4")
    for s, lb, cc, dy in ((0.01, "1/100", "teal", -3), (0.1, "1/10", "red", 5)): f.line(x, y, x + L, y + L * s, cc, 3.4, cap="round"); f.t(x + L + 9, y + L * s + dy, lb, 17, "teald" if cc == "teal" else cc, True, "l"); DRAWN.append((f.name, s, L, L * s))
    f.dim(x, x + L, 158, "5 m", "slate", 16.5, ext=132)
    for p, ng, ok in ((a, "3 ÷ 5 ＝ 0.6", "3 ÷ 4 ＝ 0.75"), (b, "30 % ＝ 30°", "30 % ≒ 16.7°"), (c, "1/100 で 500 mm", "1/100 で 50 mm")): ngok(f, p, 208, ng, ok)
    F.append(f)


def f13():
    f = Fig("kbi13_mondai", 306); a, b = f.panels(["（1）スロープの勾配は？", "（2）屋根の高さと斜めの長さは？"], ["o", "o"], bottom=306)
    x, y, L = a.x0 + 24, 208, 312; s = 1 / 12; X = x + L; f.poly([(x, y), (X, y - L * s), (X + 84, y - L * s), (X + 84, y)], CONC, "navy", 2); f.line(x, y, X, y - L * s, "navy", 5, cap="round"); f.line(X, y - L * s, X, y, "orange", 3); person(f, X + 46, y - L * s - 1, 84); f.t(X - 8, y - L * s - 18, "0.5 m", 18, ORD, True, "r"); f.dim(x, X, y + 28, "水平 6 m", "teal", 17, ext=y + 5); f.t(a.cx, 276, "分数とパーセントで答える", 17.5, "navy", True); DRAWN.append((f.name, s, L, L * s))
    x, y, L, s = b.x0 + 62, 226, 280, 0.3; X, Y = tri(f, x, y, L, s); f.dim(x, X, y + 28, "水平 4,550 mm", "teal", 17, ext=y + 6); f.t(X + 11, (y + Y) / 2, "高さ ？", 18, ORD, True, "l"); t = math.radians(deg(s)); f.t(x + L * 0.66 - 20 * math.sin(t), y - L * 0.66 * s - 20 * math.cos(t), "斜めの長さ ？", 17.5, "navy", True, rot=-deg(s), halo=True); mark(f, x + 96, y - 96 * s - 15, 74, s, left=True); f.t(b.cx, 284, "3寸勾配の屋根の片側", 17.5, "navy", True); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
