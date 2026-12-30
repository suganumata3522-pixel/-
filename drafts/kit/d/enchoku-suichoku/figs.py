# -*- coding: utf-8 -*-
"""鉛直と垂直の違い — 図版。色の約束：鉛直＝橙、垂直＝紫、水平＝青"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *
from mech import Beam
F = []; DRAWN = []                      # DRAWN：図に描いた向き（図の名前, 何の線か, dx, dy(上向き＋), 期待する角度°）。check.py で照合する
ORD = "#b24d0c"; EN, SU, HO = "orange", "purple", "blue"      # 鉛直・垂直・水平の線の色
C, S = lambda a: math.cos(math.radians(a)), lambda a: math.sin(math.radians(a))


class Fig(Fig):
    """数式の = と × の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("\\approx ", "≒").replace("×", "\\,×\\,").replace("=", "\\,=\\,").replace("≒", "\\,≒\\,"), *a, **k)


def ray(f, x, y, L, a, c, w=4.0, dash=None, head=None, what=None):
    """(x,y) から角度 a（度。右が0、反時計回り＋）へ長さ L の線。head を渡すと矢印。戻り値=先端"""
    q = (x + L * C(a), y - L * S(a)); f.arrow(x, y, *q, c, w, head, dash) if head else f.line(x, y, *q, c, w, dash, cap="round")
    if what: DRAWN.append((f.name, what, q[0] - x, y - q[1], a % 360))
    return q


def face(f, x, y, L1, L2, a, c="navy", w=6):
    """(x,y) を通る面の線。左へ L1、右へ L2、傾き a 度（右上がり＋）"""
    p, q = (x - L1 * C(a), y + L1 * S(a)), (x + L2 * C(a), y - L2 * S(a)); f.line(*p, *q, c, w, cap="round"); DRAWN.append((f.name, "面", q[0] - p[0], p[1] - q[1], a % 360)); return p, q


def ngok(f, p, y, ng, ok, size=18.5, h=54, gap=10):
    f.rect(p.x0 + 6, y, p.w - 12, h, "#fdf1ee", None); f.rect(p.x0 + 6, y + h + gap, p.w - 12, h, "#e9f6f2", None); f.cross(p.x0 + 30, y + h / 2, 8); f.check(p.x0 + 30, y + h * 1.5 + gap, 10)
    f.t(p.x0 + 52, y + h / 2, ng, size, "red", True, "l", maxw=p.w - 64); f.t(p.x0 + 52, y + h * 1.5 + gap, ok, size, "teald", True, "l", maxw=p.w - 64)


def plumb(f, x, y0, y1, r=11, w=3):
    """下げ振り：y0 から吊った糸と、先のとがったおもり（先端が y1）"""
    f.line(x, y0, x, y1 - r * 2.4, EN, w); f.poly([(x - r, y1 - r * 2.4), (x + r, y1 - r * 2.4), (x + r * 0.7, y1 - r * 1.1), (x, y1), (x - r * 0.7, y1 - r * 1.1)], "#fbe3d2", EN, 2.2); DRAWN.append((f.name, "糸", 0, y1 - y0, 90))


def f01():
    f = Fig("ens01_toha", 440, "鉛直は重力の向き、垂直は相手の線や面と 90° になる向きです。", "鉛直の向きは変わりません。垂直な線は、相手が傾けば一緒に傾きます。")
    a, b = f.panels(["鉛直：重力の向き", "垂直：相手と 90° になる向き"], ["o", "n"], [0.78, 1.22]); x = a.cx - 26; f.hatch(x, 90, 120, side="t"); plumb(f, x, 90, 312, 15, 3.6)
    f.t(x - 16, 190, "糸の向き", 18, ORD, True, "r"); f.arrow(x + 58, 130, x + 58, 250, EN, 5, 14); f.t(x + 76, 178, "重力", 18, ORD, True, "l"); f.t(x + 76, 204, "の向き", 18, ORD, True, "l"); f.t(x + 24, 292, "おもり", 16.5, "slate", a="l")
    y = 296; x1 = b.x0 + 122; ground(f, x1 - 92, x1 + 92, y + 3); DRAWN.append((f.name, "面", 184, 0, 0)); ray(f, x1, y, 160, 90, SU, 5, what="垂直"); right_angle(f, x1, y, 18, 1, -1, "red", 2.6); f.t(x1 + 26, y - 30, "90°", 18, "red", True, "l"); f.t(x1, 114, "床に垂直な線", 17.5, SU, True); f.t(x1, 332, "水平な床", 17, "navy", True)
    x2, y2 = b.x0 + 394, 246; face(f, x2, y2, 108, 108, 30); ray(f, x2, y2, 160, 120, SU, 5, what="垂直"); right_angle(f, x2, y2, 18, 1, -1, "red", 2.6, rot=-30); f.t(x2 + 14, y2 - 40, "90°", 18, "red", True, "l"); f.t(x2 - 6, 92, "板に垂直な線", 17.5, SU, True); f.t(x2, 332, "30° 傾けた板", 17, "navy", True); F.append(f)


def f02():
    f = Fig("ens02_suihei", 440, "容器を傾けても、糸の向き（鉛直）と水面の向き（水平）は変わりません。", "鉛直と水平は、いつも 90° の関係です。水面は、揺れていないときで考えます。")
    a, b = f.panels(["容器をまっすぐ置いたとき", "容器を 15° 傾けたとき"], ["n", "t"]); W, H, yt = 176, 128, 300
    for p, t in ((a, 0), (b, 15)):
        x0 = p.x0 + 50; f.rect(p.x0 + 14, yt + 3, p.w - 28, 9, "#d8c39a", "navy", 1.6); m, k = 0.6 * H, math.tan(math.radians(t))
        Q = lambda u, v: (x0 + 33 * (t > 0) + u * C(t) - v * S(t), yt - u * S(t) - v * C(t)); l, r = Q(0, m + k * W / 2), Q(W, m - k * W / 2); f.poly([Q(0, 0), Q(W, 0), r, l], WATER); xs = p.x1 - 66
        f.line(*l, *r, HO, 4); f.line(r[0] + 4, r[1], xs, r[1], HO, 1.8, "6 5"); f.curve([Q(0, H), Q(0, 0), Q(W, 0), Q(W, H)], "navy", 4); DRAWN.append((f.name, "水面", r[0] - l[0], l[1] - r[1], 0)); q0, q1 = Q(0, 0), Q(W, 0); DRAWN.append((f.name, "容器の底", q1[0] - q0[0], q0[1] - q1[1], t))
        f.hatch(xs, 84, 84, side="t"); plumb(f, xs, 84, 282, 12); right_angle(f, xs, r[1], 13, -1, -1, "red", 2.4); f.t((l[0] + r[0]) / 2, r[1] + 26, "水面 ＝ 水平", 18, HO, True); f.t(xs - 12, 116, "糸 ＝ 鉛直", 18, ORD, True, "r"); f.t(xs - 20, r[1] - 26, "90°", 17, "red", True, "r")
        if t: hb = 146 * math.tan(math.radians(t)) - 2; f.rect(q0[0] + 146, yt + 2 - hb, 24, hb, CONC2, "navy", 1.6); angle(f, *q0, 96, 0, 15, None, "red", 2.4); f.t(q0[0] + 121, yt - 13, "15°", 17, "red", True)
    F.append(f)


def f03():
    f = Fig("ens03_onaji", 440, "相手が水平なら鉛直と垂直は同じ向き、傾いていればずれます。", "ずれの角度は、面の傾きと同じです。傾きが 30° なら、ずれも 30° です。")
    a, b = f.panels(["水平な床に垂直な柱：鉛直でもある", "30° の屋根に垂直な線：鉛直ではない"], ["t", "o"]); y = 312; x = a.cx - 40; ground(f, a.x0 + 40, a.x1 - 40, y); f.rect(x - 14, y - 200, 28, 198, "#e6def2", SU, 2.4); DRAWN.append((f.name, "柱", 0, 200, 90)); right_angle(f, x + 14, y - 1, 17, 1, -1, "red", 2.4); f.t(x + 40, y - 26, "90°", 17.5, "red", True, "l"); f.t(x - 26, 178, "床に垂直", 18, SU, True, "r")
    f.hatch(x + 88, 100, 60, side="t"); plumb(f, x + 88, 100, 268, 11); f.t(x + 106, 170, "鉛直", 18, ORD, True, "l"); f.t(x + 50, 200, "平行", 16.5, "slate", True)
    x, y = b.cx + 10, 262; face(f, x, y, 140, 150, 30, "#8fa3b8", 9); ray(f, x, y, 168, 90, EN, 4.4, "9 6", what="鉛直"); ray(f, x, y, 168, 120, SU, 5, what="垂直"); right_angle(f, x, y, 17, -1, -1, "red", 2.4, rot=-30); angle(f, x, y, 104, 90, 120, None, "red", 3); f.t(x - 34, y - 127, "30°", 19, "red", True); f.t(x + 12, 94, "鉛直", 18, ORD, True, "l"); f.t(x - 96, 122, "屋根に垂直", 18, SU, True, "r", maxw=130)
    px, py = x - 140 * C(30), y + 140 * S(30); f.line(px, py, px + 200, py, "slate", 1.8, "6 5"); angle(f, px, py, 74, 0, 30, None, "red", 2.6); f.t(px + 102, py - 17, "30°", 18, "red", True); f.t(px + 210, py, "水平", 16.5, HO, True, "l"); F.append(f)


def f04():
    f = Fig("ens04_yukikaze", 440, "雪の重さは鉛直の向き、風の圧力は屋根の面に垂直な向きに働きます。", "風の圧力は、面を押すことも、面から引きはがす向きになることもあります。")
    a, b = f.panels(["雪の重さ：屋根が傾いていても鉛直", "風の圧力：屋根の面に垂直"], ["o", "n"]); w, h, y, o, t = 220, 84, 318, 26, 30; R0 = w / 2 * math.tan(math.radians(t))
    for p in (a, b): ground(f, p.x0 + 20, p.x1 - 20, y + 1); house(f, p.cx - w / 2, y, w, h, R0, o, win=2); DRAWN.append((f.name, "屋根", w / 2, R0, t))
    top = lambda p, X, up=0: y - h - R0 + abs(X - p.cx) * math.tan(math.radians(t)) - up; e = w / 2 + o; f.poly([(a.cx - e, top(a, a.cx - e, 2)), (a.cx - e + 7, top(a, a.cx - e, 16)), (a.cx - e + 16, top(a, a.cx - e + 16, 19)), (a.cx, top(a, a.cx, 19)), (a.cx + e - 16, top(a, a.cx + e - 16, 19)), (a.cx + e - 7, top(a, a.cx + e, 16)), (a.cx + e, top(a, a.cx + e, 2)), (a.cx, top(a, a.cx, 2))], "#e6f0f8", "blue", 2)
    for i in range(-2, 3): X = a.cx + i * 52; ty = top(a, X, 24); f.arrow(X, ty - 50, X, ty, EN, 4.4, 13); DRAWN.append((f.name, "雪の力", 0, -50, 270))
    f.t(a.x0 + 14, 92, "雪の重さ（鉛直）", 18, ORD, True, "l"); f.t(a.cx - e - 6, top(a, a.cx - e, 12) + 2, "雪", 17, "blue", True, "r")
    for d in (-1, 1):
        for i in range(3):
            X = b.cx + d * (30 + 40 * i); nx, ny = d * S(t), C(t); q = (X, top(b, X)); g0, g1 = (56, 5) if d < 0 else (6, 57); f.arrow(q[0] + nx * g0, q[1] - ny * g0, q[0] + nx * g1, q[1] - ny * g1, SU, 4.4, 13); DRAWN.append((f.name, "風の力", nx * (g1 - g0), ny * (g1 - g0), 300 if d < 0 else 60))
    f.arrow(b.x0 + 16, 262, b.x0 + 76, 262, HO, 5, 14); f.t(b.x0 + 46, 240, "風", 19, HO, True); f.t(b.cx - 132, 138, "押す", 18, SU, True, "r"); f.t(b.cx + 134, 138, "引く", 18, SU, True, "l")
    X = b.cx + 30; right_angle(f, X, top(b, X) - 1, 13, 1, -1, "red", 2.4, rot=30); f.t(b.x1 - 10, 92, "赤い印は 90°", 16, "red", True, "r"); F.append(f)


def f05():
    f = Fig("ens05_bunkai", 456, "30° の屋根では、鉛直の力 10 kN が 8.66 kN と 5.0 kN に分かれます。", "矢印の長さは、力の大きさに合わせて描いています。")
    a, b = f.panels(["屋根にかかる鉛直の力を、2つの向きに分ける", "三角比で計算する"], ["n", "t"], [1.32, 1]); k = 17.5; x, y = a.cx + 22, 158; t = 30; face(f, x, y, 226, 150, t, "#b6c4d2", 10)
    p = (x + 86.6 / 10 * k * S(t), y + 86.6 / 10 * k * C(t)); q = (x - 50 / 10 * k * C(t), y + 50 / 10 * k * S(t)); G = (x, y + 10 * k); f.line(*p, *G, "slate", 1.6, "6 5"); f.line(*q, *G, "slate", 1.6, "6 5")
    ray(f, x, y, 10 * k, 270, EN, 5.4, head=15, what="鉛直の力"); ray(f, x, y, 10 * k * C(t), 270 + t, SU, 5.4, head=15, what="屋根に垂直な成分"); ray(f, x, y, 10 * k * S(t), 180 + t, "teal", 5.4, head=15, what="屋根に沿う成分"); f.circle(x, y, 5, "navy", None)
    angle(f, x, y, 76, 270, 300, None, "red", 2.8); f.t(x + 25, y + 98, "30°", 17.5, "red", True); f.t(x - 2, G[1] + 14, "10 kN（鉛直）", 18, ORD, True); f.t(p[0] + 12, p[1] + 2, "8.66 kN", 18.5, SU, True, "l"); f.t(p[0] + 12, p[1] + 26, "（屋根に垂直）", 16, SU, True, "l"); f.t(q[0] - 6, q[1] - 36, "5.0 kN", 18.5, "teald", True, "r"); f.t(q[0] - 6, q[1] - 60, "（屋根に沿う）", 16, "teald", True, "r")
    px, py = x - 226 * C(t), y + 226 * S(t); f.line(px, py, px + 120, py, "slate", 1.8, "6 5"); angle(f, px, py, 62, 0, t, None, "red", 2.6); f.t(px + 88, py - 15, "30°", 17.5, "red", True)
    for yy, tt, q, c in ((86, "屋根に垂直な成分", "10\\times cos30°\\approx 8.66\\,kN", SU), (170, "屋根に沿う成分", "10\\times sin30°=5.0\\,kN", "teald"), (256, "確かめ（三平方の定理）", "\\sqrt{8.66^2+5.0^2}\\approx 10\\,kN", "navy")): f.t(b.x0 + 16, yy, tt, 18, c, True, "l"); f.eq(b.cx, yy + 38, q, 20.5, c)
    f.line(b.x0 + 16, 148, b.x1 - 10, 148, "line", 1.4); f.line(b.x0 + 16, 234, b.x1 - 10, 234, "line", 1.4); f.t(b.cx, 340, "30° は、屋根の傾きと同じ角度", 16.5, "red", True); F.append(f)


def f06():
    f = Fig("ens06_touei", 452, "斜めに 6 m の屋根でも、真上から見た長さは約 5.2 m です。", "積雪荷重は水平投影面積で計算します（建築基準法施行令第86条）。")
    a, b = f.panels(["傾き 30° の屋根を、真上から水平に投影する", "水平の長さを求める"], ["n", "t"], [1.4, 1]); k = 60; t = 30; x, y = a.x0 + 84, 290; L = 6 * k; X, Y = x + L * C(t), y - L * S(t)
    for i in range(7): u = L * C(t) * i / 6; f.line(x + u, y - u * math.tan(math.radians(t)) + 6, x + u, y, "slate", 1.4, "5 5") if i else None
    for i in range(6): u = L * C(t) * (i + 0.5) / 6; ty = y - u * math.tan(math.radians(t)) - 9; f.arrow(x + u, ty - 36, x + u, ty, EN, 4, 12)
    f.line(x, y, X, Y, "#8fa3b8", 10, cap="round"); DRAWN.append((f.name, "屋根", X - x, y - Y, t)); f.line(x, y, X, y, HO, 6, cap="round"); angle(f, x, y, 78, 0, t, None, "red", 2.8); f.t(x + 130, y - 19, "30°", 18, "red", True); f.dim(x, X, y + 32, "水平に投影した長さ 約5.2 m", HO, 17.5, ext=y + 8)
    f.t(x + 60, 92, "雪の重さ（鉛直）", 17.5, ORD, True); m = 0.6; f.t(x + L * m * C(t) + 24 * S(t), y - L * m * S(t) + 24 * C(t), "斜めの長さ 6 m", 17.5, "navy", True, rot=-t, halo=True)
    f.eq(b.cx, 104, "6\\times cos30°\\approx 5.196", 21.5, HO); f.t(b.cx, 138, "→ 約 5.2 m", 20, HO, True); ngok(f, b, 176, "斜めの 6 m で面積を出す", "水平の約 5.2 m で面積を出す", 17.5, 60); f.t(b.cx, 336, "6 m で計算すると、約 1.15 倍になる", 16.5, "slate", True, maxw=b.w - 6); F.append(f)


def f07():
    f = Fig("ens07_chokkaku", 432, "垂直は「関係」、直角は「角の大きさ」、直交は「交わり方」です。", "どれも 90° に関係しますが、文の中での使い方が違います。")
    a, b, c = f.panels(["垂直：2つの関係", "直角：角の大きさ", "直交：交わり方"], ["n", "n", "n"]); y = 262; x = a.cx - 40; ground(f, a.x0 + 24, a.x1 - 24, y); f.rect(x, 96, 24, y - 98, "#e6def2", SU, 2.4); right_angle(f, x + 24, y - 1, 18, 1, -1, "red", 2.6); f.t(x + 38, 160, "壁", 18, SU, True, "l"); f.t(a.x1 - 60, y - 18, "床", 18, "navy", True)
    x, y = b.cx - 86, 252; f.poly([(x, y), (x + 172, y), (x, y - 140)], "#fff8e6", "navy", 3); right_angle(f, x, y, 24, 1, -1, "red", 3.4); f.t(x + 32, y - 36, "90°", 20, "red", True, "l"); f.t(b.cx + 44, 150, "三角定規", 16.5, "slate", a="l")
    x, y = c.cx + 14, 172; f.line(c.x0 + 60, y, c.x1 - 30, y, "teal", 2.4, CHAIN); f.line(x, 84, x, 240, "teal", 2.4, CHAIN); f.rect(x - 11, y - 11, 22, 22, "navy", None); bubble(f, c.x0 + 42, y, "Y1", 18); bubble(f, x, 258, "X1", 18); right_angle(f, x + 11, y - 11, 17, 1, -1, "red", 2.6); f.t(x + 36, y - 38, "90°", 17.5, "red", True, "l"); f.t(c.x0 + 24, 98, "平面図の通り芯", 16, "slate", a="l")
    for p, s in ((a, "壁は床に垂直だ。"), (b, "この角は直角だ。"), (c, "2本の線が直交する。")): f.rect(p.x0 + 10, 294, p.w - 20, 40, HEAD_N, None, rx=6); f.t(p.cx, 314, s, 18, "navy", True)
    F.append(f)


def f08():
    f = Fig("ens08_heikou", 432, "平行は2つの物の関係、水平は1つだけで決まる向きです。", "平行な2本の線でも、水平とは限りません。階段の手すりが、その例です。")
    a, b = f.panels(["平行：手すりと階段の傾き", "水平：机の面と水面"], ["n", "n"]); x, y, T, R, n = a.x0 + 58, 316, 50, 31, 6; pts = [(x, y)]
    for i in range(n): pts += [(x + T * i, y - R * (i + 1)), (x + T * (i + 1), y - R * (i + 1))]
    f.poly(pts + [(x + T * n, y)], CONC, "navy", 2.2); g = 58; s = math.degrees(math.atan2(R, T))
    for i in (0, 2, 4): f.line(x + T * (i + 0.5), y - R * (i + 1), x + T * (i + 0.5), y - R * (i + 1) - g, "slate", 3)
    H = lambda i: (x + T * (i + 0.5), y - R * (i + 1) - g); f.line(H(-0.35)[0], H(-0.35)[1], H(4.4)[0], H(4.4)[1], SU, 6, cap="round"); f.line(x - T * 0.0, y - R, x + T * (n - 1), y - R * n, SU, 3, "9 6"); DRAWN.append((f.name, "手すり", H(4.4)[0] - H(-0.35)[0], H(-0.35)[1] - H(4.4)[1], s)); DRAWN.append((f.name, "段の先を結ぶ線", T * (n - 1), R * (n - 1), s))
    f.t(H(1.6)[0] - 30, H(1.6)[1] - 30, "手すり", 18, SU, True, "r"); f.t(x + 176, y - 44, "段の先を結ぶ線と平行", 16.5, SU, True, maxw=200)
    x, y = b.x0 + 60, 236; W = 330; f.rect(x, y, W, 14, "#d8c39a", "navy", 2); [f.rect(u, y + 14, 14, 66, "#d8c39a", "navy", 2) for u in (x + 22, x + W - 36)]; tank(f, x + 40, y - 1, 120, 96, 0.62); f.line(x + 176, y - 60, x + W + 20, y - 60, HO, 2, "6 5"); f.t(x + 184, y - 80, "水面：水平", 18, HO, True, "l"); f.line(x - 30, y, x + W + 30, y, HO, 3.4); f.t(x + 206, y - 20, "机の面：水平", 18, HO, True, "l"); f.t(b.cx, 100, "相手がなくても、向きが決まる", 17, "navy", True); ground(f, b.x0 + 14, b.x1 - 14, 318); F.append(f)


def f09():
    f = Fig("ens09_kajuu", 452, "重さによる荷重は鉛直下向き、建物を横へ押す荷重は水平の向きです。", "地震では上下の揺れもあり、その力は鉛直震度を使って表します。")
    a, b = f.panels(["鉛直荷重：自重・積載・雪", "水平荷重：地震・風"], ["o", "n"]); s = 23
    for p in (a, b): ground(f, p.x0 + 60, p.x1 - 24, 322); P = frame_section(f, p.x0 + 128, 322 - s * 0.3, [6, 6], [3.6, 3.6], s, gl=0.3, found=False)
    P = lambda p, u, v: (p.x0 + 128 + s * u, 322 - s * 0.3 - s * v)
    for v, lb in ((7.2, "雪"), (3.6, "積載"), ):
        for i in range(8): q = P(a, 1.0 + i * 10 / 7, v); f.arrow(q[0], q[1] - 42, q[0], q[1] - 4, EN, 3.8, 12)
        f.t(P(a, 0, v)[0] - 24, P(a, 0, v)[1] - 24, lb, 18, ORD, True, "r")
    q = P(a, 6, 9.6); f.t(q[0], 80, "建物そのものの重さ（自重）も鉛直荷重", 16.5, ORD, True)
    for v, L in ((7.2, 74), (3.6, 56)): q = P(b, -0.25, v - 0.3); f.arrow(q[0] - 6 - L, q[1], q[0] - 6, q[1], HO, 6, 16)
    f.t(P(b, -0.3, 7.2)[0] - 44, P(b, 0, 7.2)[1] - 22, "地震・風", 18, HO, True); f.t(P(b, 6, 0)[0], 104, "左右どちらの向きもある", 16.5, HO, True); DRAWN.append((f.name, "鉛直荷重", 0, -38, 270)); DRAWN.append((f.name, "水平荷重", 74, 0, 0)); F.append(f)


BM = Beam(6, [(0, "pin"), (6, "roller")], [("P", 3, 20, "20 kN")]).solve()


def f10():
    f = Fig("ens10_muki", 436, "この梁では、荷重は鉛直下向き、支える反力は鉛直上向きに働きます。", "20 kN の荷重を、左右の支点が 10 kN ずつ支えています。")
    a, b = f.panels(["両端を支えた梁の荷重と反力", "向きの言い方"], ["n", "t"], [1.5, 1]); f.beam_load(BM, a.x0 + 92, a.x1 - 92, 180, react="num", P_len=62, react_L=42); f.t(a.cx + 16, 126, "鉛直下向き", 18, ORD, True, "l"); f.t(a.x0 + 110, 250, "鉛直上向き", 18, "teald", True, "l"); f.t(a.x1 - 110, 250, "鉛直上向き", 18, "teald", True, "r"); f.t(a.cx, 322, "真ん中に 20 kN がかかり、梁の自重は考えない場合", 15.5, "slate", maxw=a.w - 10)
    x, y = b.cx, 206; f.circle(x, y, 5, "navy", None); ray(f, x, y - 12, 72, 90, "teal", 5, head=15, what="鉛直上向き"); ray(f, x, y + 12, 72, 270, EN, 5, head=15, what="鉛直下向き"); ray(f, x + 12, y, 62, 0, HO, 5, head=15, what="水平"); ray(f, x - 12, y, 62, 180, HO, 5, head=15, what="水平左"); f.t(x, 102, "鉛直上向き", 18, "teald", True); f.t(x, 312, "鉛直下向き", 18, ORD, True); f.t(x + 80, y, "水平右向き", 16.5, HO, True, "l", maxw=100); f.t(x - 80, y, "水平左向き", 16.5, HO, True, "r", maxw=100); F.append(f)


def f11():
    f = Fig("ens11_sagefuri", 460, "上と下で糸までの距離を測り、その差から柱の傾きを求めます。", "柱の傾きは大きく描いています。実際の 1/1000 は、見た目ではほとんどわかりません。")
    a, b = f.panels(["下げ振りで柱を見る（寸法は例）", "傾きを計算する"], ["n", "t"], [1.2, 1]); x, y0, y1, e, w = a.cx - 70, 322, 92, 26, 34; ground(f, a.x0 + 70, a.x1 - 60, y0 + 1); f.poly([(x, y0), (x + w, y0), (x + w + e, y1), (x + e, y1)], WOOD, "navy", 2.4); f.line(x, y0, x, y1 - 4, "slate", 1.6, "6 5")
    xs = x + w + e + 70; f.line(x + w + e, y1 + 6, xs + 4, y1 + 6, "slate", 4); plumb(f, xs, y1 + 6, y0 - 8, 11); u = lambda yy: x + w + e * (y0 - yy) / (y0 - y1)
    for yy, s in ((118, "上 50 mm"), (276, "下 53 mm")): f.arrow(u(yy) + 2, yy, xs - 2, yy, "red", 2.2, 9, both=True); f.t(xs + 14, yy, s, 19, "red", True, "l")
    f.t(xs + 14, 200, "糸 ＝ 鉛直", 17.5, ORD, True, "l"); f.vdim(x - 40, 118, 276, "3 m", side="l", size=18, ext=x - 4); f.t(x - 49, 172, "高さの差", 16.5, "slate", a="r"); f.t(x + w * 0.5 + 12, 210, "柱", 18, "navy", True)
    for yy, tt, q, c in ((88, "糸までの距離の差", "53-50=3\\,mm", "red"), (176, "高さの差を mm に直す", "3\\,m=3000\\,mm", "navy"), (262, "柱の傾き", "\\frac{3}{3000}=\\frac{1}{1000}", "teald")): f.t(b.x0 + 16, yy, tt, 18, c, True, "l"); f.eq(b.cx, yy + (38 if yy < 250 else 46), q, 21.5, c)
    f.line(b.x0 + 16, 154, b.x1 - 10, 154, "line", 1.4); f.line(b.x0 + 16, 240, b.x1 - 10, 240, "line", 1.4); F.append(f)


def f12():
    f = Fig("ens12_machigai", 446, "「垂直」が出てきたら、何に対して 90° なのかを確かめます。", "垂直応力度は、断面に垂直な応力度です。横向きの梁や棒では、水平を向きます。")
    a, b, c = f.panels(["屋根に垂直な線を鉛直と思う", "斜めの長さで雪を計算する", "垂直応力度の向き"], ["r", "r", "r"], size=18.5)
    x, y = a.cx + 2, 166; face(f, x, y, 66, 84, 30, "#8fa3b8", 8); ray(f, x, y, 92, 90, EN, 3.6, "8 5", what="鉛直"); ray(f, x, y, 92, 120, SU, 4.6, what="垂直"); right_angle(f, x, y, 14, -1, -1, "red", 2.2, rot=-30); f.t(x + 10, 86, "鉛直", 16.5, ORD, True, "l"); f.t(x - 54, 92, "屋根に垂直", 16.5, SU, True, "r", maxw=88, minsize=14)
    k = 32; x, y = b.x0 + 48, 178; X, Y = x + 6 * k * C(30), y - 6 * k * S(30); f.line(x, y, X, Y, "#8fa3b8", 8, cap="round"); DRAWN.append((f.name, "屋根", X - x, y - Y, 30)); f.line(x, y, X, y, HO, 5, cap="round"); f.line(X, Y + 5, X, y, "slate", 1.4, "5 4"); f.t(x + 62, 112, "6 m", 17, "navy", True); f.t((x + X) / 2, y + 17, "約5.2 m", 16.5, HO, True); angle(f, x, y, 52, 0, 30, None, "red", 2.2); f.t(x + 78, y - 17, "30°", 16, "red", True)
    x, y, h = c.x0 + 48, 108, 56; f.hatch(x, y + h / 2, 84, side="l"); f.rect(x, y, 142, h, STEEL, "navy", 2.2); f.line(x + 142, y - 14, x + 142, y + h + 14, "red", 2.4)
    for i in range(4): yy = y + h * (i + 0.5) / 4; f.arrow(x + 144, yy, x + 188, yy, SU, 3.6, 11)
    DRAWN.append((f.name, "垂直応力度", 44, 0, 0)); f.t(x + 142, y - 24, "断面", 16.5, "red", True); f.t(x + 196, y + h / 2, "引く", 16, SU, True, "l"); f.t(x + 71, y + h + 20, "横向きの棒", 16, "navy", True)
    for p, ng, ok in ((a, "屋根に垂直 ＝ 鉛直", "屋根に垂直 ＝ 屋根と 90°"), (b, "斜めの 6 m を使う", "水平の約 5.2 m を使う"), (c, "いつも上下の向き", "断面に垂直な向き")): ngok(f, p, 212, ng, ok)
    F.append(f)


def f13():
    f = Fig("ens13_mondai", 316); a, b = f.panels(["（1）坂道に立つ電柱は、A と B のどちら？", "（2）20 kN の鉛直力を、2つの向きに分ける"], ["o", "o"], bottom=316, size=20); t = 14
    x, y = a.cx + 6, 246; face(f, x, y, 190, 190, t, "#8fa3b8", 9); ray(f, x - 74 * C(t), y + 74 * S(t), 140, 90 + t, "navy", 7, what="坂に垂直"); ray(f, x + 84 * C(t), y - 84 * S(t), 140, 90, "navy", 7, what="鉛直"); f.t(x - 74 * C(t) - 140 * S(t) - 24, y + 74 * S(t) - 140 * C(t) + 8, "A", 24, "navy", True, "r"); f.t(x + 84 * C(t) + 20, y - 84 * S(t) - 128, "B", 24, "navy", True, "l"); f.t(a.x0 + 88, 254, "坂道", 17, "slate", True)
    k = 7; x, y = b.cx + 16, 168; face(f, x, y, 190, 120, 30, "#b6c4d2", 10); ray(f, x, y, 20 * k * 0.86, 270, EN, 5.4, head=15, what="鉛直の力"); f.circle(x, y, 5, "navy", None); f.t(x + 14, y + 104, "20 kN（鉛直）", 18, ORD, True, "l"); px, py = x - 190 * C(30), y + 190 * S(30); f.line(px, py, px + 110, py, "slate", 1.8, "6 5"); angle(f, px, py, 60, 0, 30, None, "red", 2.6); f.t(px + 86, py - 15, "30°", 17.5, "red", True); f.t(b.x0 + 14, 96, "屋根に垂直な成分は？", 17, "navy", True, "l"); f.t(b.x0 + 14, 124, "屋根に沿う成分は？", 17, "navy", True, "l"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
