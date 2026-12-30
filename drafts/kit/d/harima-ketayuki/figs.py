# -*- coding: utf-8 -*-
"""梁間方向と桁行方向 — 図版。立体は平行投影の式で、平面は m からの縮尺で描く"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *
F = []; ORD = "#b24d0c"; GRY = "#b4c0cc"; OL, TL = "#fbe3d2", "#cfeae3"
# 色の約束：梁間＝オレンジ  桁行＝緑
cH, cK = "orange", "teal"


class V3:
    """斜めから見た図（平行投影）。x=桁行（右奥へ）、y=梁間（左奥へ）、z=上〔m〕。A=水平の回転、el=見下ろす角度〔度〕"""
    def __init__(self, f, ox, oy, s, A=38, el=24): self.f, self.ox, self.oy, self.s = f, ox, oy, s; a, e = math.radians(A), math.radians(el); self.k = (math.cos(a), math.sin(a), math.sin(e), math.cos(e))
    def __call__(self, x, y, z=0.0): c, s, se, ce = self.k; return self.ox + self.s * (x * c - y * s), self.oy - self.s * (z * ce + (x * s + y * c) * se)
    def line(self, p, q, c="navy", w=2.0, dash=None): self.f.line(*self(*p), *self(*q), c, w, dash, cap="round" if not dash else "butt")
    def poly(self, pts, fill="none", c=None, sw=2.0, op=1, dash=None): self.f.poly([self(*p) for p in pts], fill, c, sw, op=op, dash=dash)
    def arrow(self, p, q, c="orange", w=4.0, head=13, both=False): self.f.arrow(*self(*p), *self(*q), c, w, head, both=both)


L, B, H, R = 8.0, 5.0, 2.9, 1.5              # 家：桁行・梁間・軒の高さ・屋根の立ち上がり〔m〕


def f01():
    f = Fig("hrk01_toha", 494, "小屋梁を架け渡す向きが梁間、桁や棟木が通る向きが桁行です。", "切妻屋根（山形の屋根）の木造の例です。灰色の細い線は、屋根の板を受ける垂木です。")
    a, b = f.panels(["骨組を斜めから見る", "屋根を外して、真上から見る"], ["n", "t"], [1.3, 1]); v = V3(f, 214, 356, 37); xs = [0, 2, 4, 6, 8]
    v.poly([(0, 0), (L, 0), (L, B), (0, B)], "#f1f4f7", GRY, 1.4)
    for x in xs: v.line((x, B, 0), (x, B, H), "#8fa3b8", 4.5)
    v.line((0, B, H), (L, B, H), cK, 6)
    for i in range(17): x = i * 0.5; v.line((x, B, H), (x, B / 2, H + R), GRY, 1.3)
    for x in xs[::-1]: v.line((x, 0, H), (x, B, H), cH, 6); v.line((x, B / 2, H), (x, B / 2, H + R), "slate", 3)
    v.line((0, B / 2, H + R), (L, B / 2, H + R), cK, 5)
    for i in range(17): x = i * 0.5; v.line((x, 0, H), (x, B / 2, H + R), GRY, 1.3)
    for x in xs: v.line((x, 0, 0), (x, 0, H), "#6f879e", 5)
    v.line((0, 0, H), (L, 0, H), cK, 6); v.arrow((-0.9, 0, 0), (-0.9, B, 0), cH, 3.6, 12, True); v.arrow((0, -0.9, 0), (L, -0.9, 0), cK, 3.6, 12, True)
    p = v(-0.9, B / 2); f.t(p[0] - 34, p[1] + 26, "梁間方向", 19, ORD, True); p = v(L / 2, -0.9); f.t(p[0] + 40, p[1] + 28, "桁行方向", 19, "teald", True)
    p = v(3, B / 2, H + R); f.leader(p[0] - 18, 96, *p); f.t(p[0] - 22, 84, "棟木（むなぎ）", 16.5, "teald", True); p = v(0, 3.6, H); f.leader(66, 178, *p); f.t(70, 166, "小屋梁", 17, ORD, True); p = v(7, 0, H); f.leader(p[0] + 34, p[1] + 40, *p); f.t(p[0] + 38, p[1] + 52, "桁", 17, "teald", True, "l")
    s = 34; x0, y0 = b.x0 + 88, 296; X = lambda x: x0 + s * x; Y = lambda y: y0 - s * y; f.rect(X(0), Y(B), L * s, B * s, "#f7fafc")
    for x in xs: f.line(X(x), Y(0), X(x), Y(B), cH, 6)
    f.line(X(0), Y(B / 2), X(L), Y(B / 2), cK, 4.5)
    for y in (0, B): f.line(X(0) - 3, Y(y), X(L) + 3, Y(y), cK, 6); [f.rect(X(x) - 6, Y(y) - 6, 12, 12, "#6f879e", "navy", 1.2) for x in xs]
    f.arrow(X(0) - 26, Y(0), X(0) - 26, Y(B), cH, 3.6, 12, both=True); f.t(X(0) - 40, Y(B / 2) - 12, "梁間", 18, ORD, True, "r"); f.t(X(0) - 40, Y(B / 2) + 13, "方向", 18, ORD, True, "r"); f.arrow(X(0), Y(0) + 28, X(L), Y(0) + 28, cK, 3.6, 12, both=True); f.t(X(L / 2), Y(0) + 52, "桁行方向", 19, "teald", True)
    f.t(X(1), Y(B) - 38, "小屋梁", 16.5, ORD, True); f.line(X(1) + 12, Y(B) - 27, X(2) - 1, Y(B) + 22, "slate", 1.4); f.t(X(5.2), Y(B) - 38, "棟木", 16.5, "teald", True); f.line(X(5.2), Y(B) - 27, X(5.2), Y(B / 2) - 4, "slate", 1.4); f.t(X(7.2), Y(B) - 26, "桁", 16.5, "teald", True); F.append(f)


def solid(f, ox, oy, s, wall1=OL, wall2=TL):
    """切妻の家（面で描く）。妻面=オレンジ、平の面=緑"""
    v = V3(f, ox, oy, s); o = 0.45; d = o * R / (B / 2); v.poly([(0, 0, 0), (0, B, 0), (0, B, H), (0, B / 2, H + R), (0, 0, H)], wall1, "navy", 2); v.poly([(0, 0, 0), (L, 0, 0), (L, 0, H), (0, 0, H)], wall2, "navy", 2)
    v.poly([(0, 1.6, 0), (0, 2.5, 0), (0, 2.5, 2), (0, 1.6, 2)], "#d8c39a", "navy", 1.4)
    for x in (1.2, 3.4, 5.6): v.poly([(x, 0, 0.9), (x + 1.3, 0, 0.9), (x + 1.3, 0, 2.0), (x, 0, 2.0)], GLASS, "navy", 1.4)
    v.poly([(-o, -o, H - d), (L + o, -o, H - d), (L + o, B / 2, H + R), (-o, B / 2, H + R)], "#9fb3c6", "navy", 2); v.poly([(-o, B / 2, H + R), (-o, B + o, H - d), (-o + 0.02, B + o, H - d - 0.14), (-o, B / 2, H + R - 0.16), (-o, -o, H - d - 0.14), (-o, -o, H - d)], "#7f97ae", "navy", 1.4); return v


def f02():
    f = Fig("hrk02_tsuma", 432, "三角の屋根形が見えるのが妻面で、そこに梁間の長さが現れます。", "3つとも同じ家です。オレンジが妻面、緑が平（ひら）の面です。")
    a, b, c = f.panels(["斜めから見る", "妻面（つまめん）", "平の面（ひらのめん）"], ["n", "o", "t"], [1.25, 0.9, 1.15]); v = solid(f, 128, 308, 26); p = v(0, 2.6, 0); f.t(p[0] - 22, p[1] + 26, "妻面", 18, ORD, True); p = v(4, 0, 0); f.t(p[0] + 6, p[1] + 26, "平の面", 18, "teald", True)
    s = 27; y = 286; w = B * s; x = b.cx - w / 2; house(f, x, y, w, H * s, R * s, over=11, door=False, win=0, fill=OL); f.rect(x + (B - 2.5) * s, y - 2 * s, 0.9 * s, 2 * s, "#d8c39a", "navy", 1.4); f.line(x - 20, y, x + w + 20, y, "slate", 3); f.dim(x, x + w, y + 32, "梁間 5 m", c=ORD, size=17, ext=y + 5)
    w = L * s; x = c.cx - w / 2; f.rect(x, y - H * s, w, H * s, TL, "navy", 2.2); [f.rect(x + (1.2 + 2.2 * i) * s, y - 2.0 * s, 1.3 * s, 1.1 * s, GLASS, "navy", 1.4) for i in range(3)]; d = 0.41 * R / (B / 2); f.rect(x - 11, y - (H + R) * s, w + 22, (R + d) * s, "#9fb3c6", "navy", 2.2); f.line(x - 20, y, x + w + 20, y, "slate", 3); f.dim(x, x + w, y + 32, "桁行 8 m", c="teald", size=17, ext=y + 5)
    f.t(b.cx, 86, "三角の屋根形が見える", 16.5, ORD, True, maxw=b.w - 8); f.t(c.cx, 86, "屋根の面が見える", 16.5, "teald", True); F.append(f)


def f03():
    f = Fig("hrk03_nagate", 462, "梁間・桁行は、長さの長短ではなく、梁を架ける向きで決まります。", "どちらも 8 m × 6 m の建物です。オレンジが屋根を支える梁、緑が桁を表します。")
    a, b = f.panels(["短いほうに架ける（多い形）", "長いほうに架ける（逆の例）"], ["n", "o"]); s = 33; W, D = 8, 6
    for p, rev in ((a, 0), (b, 1)):
        x0, y0 = p.x0 + 136, 304; X = lambda x: x0 + s * x; Y = lambda y: y0 - s * y; f.rect(X(0), Y(D), W * s, D * s, "#f7fafc"); bx, ky = (cH, cK)
        if not rev:
            [f.line(X(x), Y(0), X(x), Y(D), cH, 6) for x in range(0, 9, 2)]; [f.line(X(0) - 3, Y(y), X(W) + 3, Y(y), cK, 6) for y in (0, D)]
        else:
            [f.line(X(0), Y(y), X(W), Y(y), cH, 6) for y in range(0, 7, 2)]; [f.line(X(x), Y(0) + 3, X(x), Y(D) - 3, cK, 6) for x in (0, W)]
        f.arrow(X(0), y0 + 30, X(W), y0 + 30, cH if rev else cK, 3.4, 12, both=True); f.t(X(W / 2), y0 + 56, "長手 8 m ＝ " + ("梁間" if rev else "桁行"), 18, ORD if rev else "teald", True)
        f.arrow(x0 - 28, Y(0), x0 - 28, Y(D), cK if rev else cH, 3.4, 12, both=True); f.t(x0 - 42, Y(D / 2) - 14, "短手 6 m", 18, "teald" if rev else ORD, True, "r"); f.t(x0 - 42, Y(D / 2) + 14, "＝ " + ("桁行" if rev else "梁間"), 18, "teald" if rev else ORD, True, "r")
        f.t(X(W / 2), 84, "上から見た図", 15.5, "slate")
    F.append(f)


def f04():
    f = Fig("hrk04_xy", 492, "X・Y は図面での呼び名です。どちらが梁間かは、図面ごとに確かめます。", "同じ建物を、向きを変えて描いた例です。オレンジが梁間方向の梁、緑が桁行方向の梁や桁です。")
    a, b = f.panels(["図面 A：横長に描いた", "図面 B：縦長に描いた"], ["n", "n"]); s = 22; bay = [0, 3, 6, 9]
    for p, ox, oy, xs, ys in ((a, a.x0 + 146, 214, bay, [0, 5]), (b, b.x0 + 92, 316, [0, 5], bay)):
        X = lambda x: ox + s * x; Y = lambda y: oy - s * y; long_x = len(xs) > 2; hz, vt = (cK, cH) if long_x else (cH, cK)
        for x in xs: f.line(X(x), Y(ys[0]), X(x), Y(ys[-1]), vt, 5.5)
        for y in ys: f.line(X(xs[0]), Y(y), X(xs[-1]), Y(y), hz, 5.5)
        for i, x in enumerate(xs): f.line(X(x), Y(0) + 8, X(x), Y(0) + 24, "slate", 1.5); bubble(f, X(x), Y(0) + 40, f"X{i + 1}", 16, "slate")
        for i, y in enumerate(ys): f.line(X(0) - 24, Y(y), X(0) - 8, Y(y), "slate", 1.5); bubble(f, X(0) - 40, Y(y), f"Y{i + 1}", 16, "slate")
        for x in xs: [f.rect(X(x) - 6, Y(y) - 6, 12, 12, "navy") for y in ys]
        cx, cy = (p.x0 + 128, 374) if long_x else (p.x0 + 262, 244); xn, yn = ("桁行", "梁間") if long_x else ("梁間", "桁行"); col = {"桁行": ("teal", "teald"), "梁間": ("orange", ORD)}
        f.arrow(cx, cy, cx + 58, cy, col[xn][0], 3.6, 12); f.arrow(cx, cy, cx, cy - 52, col[yn][0], 3.6, 12); f.t(cx + 66, cy, "X方向 ＝ " + xn, 18, col[xn][1], True, "l", maxw=p.x1 - cx - 66); f.t(cx + 12, cy - 50, "Y方向 ＝ " + yn, 18, col[yn][1], True, "l", maxw=p.x1 - cx - 14)
    F.append(f)


def f05():
    f = Fig("hrk05_honegumi", 482, "2つの向きで骨組のつくり方を変える建物は、よく見られます。", "ラーメンは柱と梁を固く組んだ骨組、ブレースは斜めの材、耐震壁は地震に抵抗する壁です。")
    a, b = f.panels(["鉄骨の工場の例", "マンションの例（上から見た図）"], ["n", "n"]); BB, LL, HH, RR = 12, 15, 6, 1.2; v = V3(f, 176, 352, 17.6); xs = [0, 5, 10, 15]; v.poly([(0, 0), (LL, 0), (LL, BB), (0, BB)], "#f1f4f7", GRY, 1.2)
    for y in (BB,): v.line((0, y, HH), (LL, y, HH), "#8fa3b8", 3); [(v.line((x, y, 0), (x + 5, y, HH), "#8cc4ba", 2.2), v.line((x + 5, y, 0), (x, y, HH), "#8cc4ba", 2.2)) for x in (0, 10)]
    for x in xs[::-1]: [v.line(p, q, cH, 5.5) for p, q in (((x, BB, 0), (x, BB, HH)), ((x, BB, HH), (x, BB / 2, HH + RR)), ((x, BB / 2, HH + RR), (x, 0, HH)), ((x, 0, HH), (x, 0, 0)))]
    v.line((0, BB / 2, HH + RR), (LL, BB / 2, HH + RR), "#8fa3b8", 3); v.line((0, 0, HH), (LL, 0, HH), "#8fa3b8", 3)
    for x in (0, 10): v.line((x, 0, 0), (x + 5, 0, HH), cK, 3.6); v.line((x + 5, 0, 0), (x, 0, HH), cK, 3.6)
    v.arrow((-2, 0, 0), (-2, BB, 0), cH, 3.2, 11, True); v.arrow((0, -2, 0), (LL, -2, 0), cK, 3.2, 11, True); p = v(-2, BB / 2); f.t(8, p[1] + 47, "梁間：ラーメン", 17, ORD, True, "l"); p = v(LL / 2, -2); f.t(p[0] + 60, p[1] + 28, "桁行：ブレース", 17, "teald", True)
    s = 12.6; n = 5; x0, y0 = b.x0 + 42, 278; X = lambda x: x0 + s * x; Y = lambda y: y0 - s * y; f.rect(X(0), Y(11.6), 30 * s, 1.6 * s, "#eef2f6", GRY, 1.2); f.rect(X(0), Y(0), 30 * s, 2.0 * s, "#eef2f6", GRY, 1.2); f.rect(X(0), Y(10), 30 * s, 10 * s, "#f9fbfc")
    for y in (0, 10): f.line(X(0), Y(y), X(30), Y(y), cK, 5)
    for i in range(n + 1): f.line(X(6 * i), Y(0), X(6 * i), Y(10), cH, 7); [f.rect(X(6 * i) - 6, Y(y) - 6, 12, 12, "navy") for y in (0, 10)]
    for i in range(n): f.t(X(6 * i + 3), Y(5), "住戸", 16.5, "navy")
    f.t(X(15), Y(10) - 40, "住戸の間の壁（耐震壁）", 17, ORD, True); f.line(X(12), Y(10) - 28, X(12), Y(10) - 9, "orange", 1.5); f.t(X(15), Y(0) + 42, "柱と梁のラーメン", 17, "teald", True); f.line(X(15), Y(0) + 31, X(15), Y(0) + 5, "teal", 1.5); f.t(X(3), Y(11.6) + 10, "廊下", 14.5, "slate"); f.t(X(3.1), Y(0) + 14.5, "バルコニー", 14.5, "slate"); f.t(X(4), Y(0) + 76, "↕ 梁間：壁", 18, ORD, True, "l"); f.t(X(17), Y(0) + 76, "↔ 桁行：ラーメン", 18, "teald", True, "l"); F.append(f)


VW = ((0, 0, 2), (0, 3, 5), (4, 1.5, 3.5), (8, 0, 2), (8, 3, 5)); HW = ((0, 1, 3), (0, 5, 7), (5, 1, 3), (5, 5, 7))      # 縦の壁 (x, y0, y1)、横の壁 (y, x0, x1)


def f06():
    f = Fig("hrk06_jishin", 460, "地震の力に効くのは、力の向きに平行な壁です。", "上から見た図です。灰色の壁は、力を面に直角に受けるので、ほとんど抵抗できません。")
    a, b = f.panels(["梁間方向に揺れるとき", "桁行方向に揺れるとき"], ["n", "n"]); s = 34; t = 11
    for p, hor in ((a, 0), (b, 1)):
        x0, y0 = p.x0 + 134, 300; X = lambda x: x0 + s * x; Y = lambda y: y0 - s * y; f.rect(X(0), Y(5), 8 * s, 5 * s, "#f7fafc", GRY, 1.6)
        for x, u, v in VW: f.rect(X(x) - t / 2, Y(v), t, (v - u) * s, GRY if hor else "orange", "slate" if hor else "#8c3c08", 1.4)
        for y, u, v in HW: f.rect(X(u), Y(y) - t / 2, (v - u) * s, t, "teal" if hor else GRY, "#00544c" if hor else "slate", 1.4)
        if hor: f.arrow(X(1.6), Y(5) - 46, X(6.4), Y(5) - 46, "teal", 5, 15, both=True); f.t(X(4), Y(5) - 24, "揺れる向き", 16.5, "teald", True); f.t(X(6), Y(4.3), "効く", 17, "teald", True); f.t(X(2.4), Y(2.5) - 11, "ほとんど", 16, "slate"); f.t(X(2.4), Y(2.5) + 12, "効かない", 16, "slate")
        else: f.arrow(X(0) - 58, Y(0.4), X(0) - 58, Y(4.6), "orange", 5, 15, both=True); f.t(X(0) - 74, Y(2.5) - 12, "揺れる", 16.5, ORD, True, "r"); f.t(X(0) - 74, Y(2.5) + 12, "向き", 16.5, ORD, True, "r"); f.t(X(4) + 14, Y(2.5), "効く", 17, ORD, True, "l"); f.t(X(0) + 16, Y(4.35), "ほとんど効かない", 16, "slate", a="l")
        f.t(X(4), y0 + 34, "梁間に平行な壁が抵抗する" if not hor else "桁行に平行な壁が抵抗する", 17.5, ORD if not hor else "teald", True)
    F.append(f)


WL, WB, WH = 12, 6, 3


def f07():
    f = Fig("hrk07_kaze", 456, "桁行が長い建物では、梁間方向の風を、広い桁行側の面で受けます。", "屋根の分を省いた箱形の例。12 × 3 ＝ 36 m^2 と 6 × 3 ＝ 18 m^2 で、受ける面積は2倍違います。")
    a, b = f.panels(["風が梁間方向に吹く", "風が桁行方向に吹く"], ["n", "n"]); s = 23.5
    for p, g in ((a, 0), (b, 1)):
        v = V3(f, p.x0 + 142, 312, s); f1, f2 = (TL if not g else "#eef2f6"), (OL if g else "#eef2f6")
        v.poly([(0, 0, 0), (WL, 0, 0), (WL, 0, WH), (0, 0, WH)], f1, "navy", 2.2); v.poly([(0, 0, 0), (0, WB, 0), (0, WB, WH), (0, 0, WH)], f2, "navy", 2.2); v.poly([(0, 0, WH), (WL, 0, WH), (WL, WB, WH), (0, WB, WH)], "#ffffff", "navy", 2.2)
        q = v(WL / 2, WB, WH); f.t(q[0] - 22, q[1] - 18, "桁行 12 m", 17, "teald", True); q = v(WL, WB / 2, WH); f.t(q[0] + 10, q[1] - 12, "梁間 6 m", 17, ORD, True, "l"); q0, q1 = v(WL, 0, 0), v(WL, 0, WH); f.vdim(q0[0] + 14, q1[1], q0[1], "3 m", size=16.5)
        if not g:
            q = v(5.4, 0, WH / 2); f.t(q[0], q[1], "36 m^2", 25, "teald", True); f.t(p.cx, 82, "緑の「桁行側の面」で受ける", 17, "teald", True)
            for x in (1.8, 8.0, 10.6): v.arrow((x, -4.2, 0.8), (x, -0.5, 0.8), "orange", 5, 14)
            q = v(5, -4.2, 0.4); f.t(q[0], q[1] + 6, "風", 21, ORD, True)
        else:
            q = v(0, 3, WH / 2); f.t(q[0], q[1], "18 m^2", 21, ORD, True); f.t(p.cx, 82, "オレンジの「妻面」で受ける", 17, ORD, True)
            for y in (1.2, 3, 4.8): v.arrow((-3.4, y, 0.7), (-0.5, y, 0.7), "teal", 5, 14)
            q = v(-3.4, 1.2, 0.7); f.t(q[0] - 20, q[1] + 18, "風", 21, "teald", True)
    F.append(f)


def f08():
    f = Fig("hrk08_mennai", 462, "壁は、面に沿った力には強く、面に直角の力には弱い部材です。", "床に固定した壁の上を押した図です。破線は、押す前の形。変形は大きく描いています。")
    a, b = f.panels(["面内：面に沿って押す", "面外：面に直角に押す"], ["t", "r"]); s = 58; W, T, HT = 3.0, 0.16, 3.0; N = 24
    for p, out in ((a, 0), (b, 1)):
        v = V3(f, p.x0 + (178 if not out else 176), 338, s, A=30, el=20); v.poly([(-0.8, -1.0), (W + 0.7, -1.0), (W + 0.7, 1.5), (-0.8, 1.5)], "#eef2f6", GRY, 1.2)
        d = 1.0 if out else 0.05; g = lambda z: d * (3 * (z / HT) ** 2 - (z / HT) ** 3) / 2; Z = [HT * i / N for i in range(N + 1)]
        box0 = [((0, 0, 0), (0, 0, HT)), ((W, 0, 0), (W, 0, HT)), ((0, 0, HT), (W, 0, HT))]
        if out:
            v.poly([(0, g(z), z) for z in Z] + [(W, g(z), z) for z in Z[::-1]], "#f8dfd8", "navy", 2.2); v.poly([(0, g(HT), HT), (W, g(HT), HT), (W, g(HT) + T, HT), (0, g(HT) + T, HT)], "#f1c9bd", "navy", 1.6); v.poly([(0, g(z), z) for z in Z] + [(0, g(z) + T, z) for z in Z[::-1]], "#eab8a9", "navy", 1.6)
            [v.line(p0, q0, "slate", 1.6, "6 5") for p0, q0 in box0]; v.arrow((W / 2, -1.55, HT - 0.12), (W / 2, -0.06, HT - 0.12), "orange", 6, 16)
            q = v(W / 2, -1.55, HT - 0.12); f.t(q[0] + 40, q[1] + 14, "押す", 18, ORD, True, "l"); f.t(p.cx + 6, 84, "大きく曲がる", 19, "red", True)
        else:
            v.poly([(g(z), 0, z) for z in Z] + [(W + g(z), 0, z) for z in Z[::-1]], TL, "navy", 2.2); v.poly([(g(HT), 0, HT), (W + g(HT), 0, HT), (W + g(HT), T, HT), (g(HT), T, HT)], "#a9d8cd", "navy", 1.6); v.poly([(g(z), 0, z) for z in Z] + [(g(z), T, z) for z in Z[::-1]], "#8cc4ba", "navy", 1.6)
            [v.line(p0, q0, "slate", 1.6, "6 5") for p0, q0 in box0]; v.arrow((-1.75, 0.08, HT - 0.12), (-0.1, 0.08, HT - 0.12), "orange", 6, 16); q = v(-1.75, 0, HT - 0.12); f.t(q[0] - 2, q[1] - 22, "押す", 18, ORD, True); f.t(p.cx + 30, 84, "ほとんど動かない", 19, "teald", True)
        q = v(W / 2, 0 if not out else g(HT * 0.45), HT * 0.45); f.t(q[0], q[1], "壁", 19, "navy", True)
    F.append(f)


def f09():
    f = Fig("hrk09_hashira", 478, "H形鋼の柱は、強い向きをラーメンの梁間方向に合わせることが多くあります。", "左の柱は、向きがわかるように大きく描いています。右は H-400×200 の断面です。")
    a, b = f.panels(["鉄骨の工場を、上から見る", "柱を1本だけ拡大"], ["n", "t"], [1.2, 1]); s = 16.5; x0, y0 = a.x0 + 130, 308; X = lambda x: x0 + s * x; Y = lambda y: y0 - s * y; f.rect(X(0), Y(12), 15 * s, 12 * s, "#f7fafc")
    for x in (0, 5, 10, 15): f.line(X(x), Y(0), X(x), Y(12), cH, 5)
    for y in (0, 12): f.line(X(0), Y(y), X(15), Y(y), "#8fa3b8", 2.4); [f.line(X(x) + 10, Y(y), X(x + 5) - 10, Y(y), cK, 6) for x in (0, 10)]; [f.hsec(X(x), Y(y), 30, 20, 3.4, 4.6, "#ffffff", sw=1.8) for x in (0, 5, 10, 15)]
    f.arrow(X(0) - 34, Y(0), X(0) - 34, Y(12), cH, 3.4, 12, both=True); f.t(X(0) - 48, Y(6) - 12, "梁間", 18, ORD, True, "r"); f.t(X(0) - 48, Y(6) + 13, "方向", 18, ORD, True, "r"); f.arrow(X(0), y0 + 34, X(15), y0 + 34, cK, 3.4, 12, both=True); f.t(X(7.5), y0 + 58, "桁行方向", 18, "teald", True)
    f.t(X(7.5), Y(6) - 12, "ラーメン", 16, ORD, True); f.t(X(7.5), Y(6) + 11, "の梁", 16, ORD, True); f.t(X(7.5), Y(12) - 28, "ブレース（緑の太線）", 16, "teald", True)
    k = 0.44; cx, cy = b.cx - 14, 222; HH, BB = 400 * k, 200 * k; f.hsec(cx, cy, HH, BB, 8 * k + 1.5, 13 * k + 1); f.line(cx - 92, cy, cx + 96, cy, "red", 2.2, CHAIN); f.t(cx + 102, cy, "強軸", 18, "red", True, "l"); f.line(cx, cy - HH / 2 - 14, cx, cy + HH / 2 + 18, "slate", 1.6, CHAIN); f.t(cx, cy + HH / 2 + 32, "弱軸", 16.5, "slate")
    f.arrow(cx - 118, cy - 74, cx - 118, cy + 74, "orange", 5, 15, both=True); f.t(cx - 134, cy - 12, "梁間", 17, ORD, True, "r"); f.t(cx - 134, cy + 12, "の力", 17, ORD, True, "r"); f.t(b.cx, 372, "強軸のまわりに曲がる ＝ 曲がりにくい", 16.5, "red", True, maxw=b.w - 6); F.append(f)


EX = dict(L=10, B=6, h=3, V=[("A", 0, 0, 2), ("B", 0, 4, 6), ("C", 10, 0, 2), ("D", 10, 4, 6)], Hz=[("E", 0, 4, 6), ("F", 6, 4, 6)])


def f10():
    f = Fig("hrk10_reidai", 486, "先に小屋梁の向きを見つければ、妻面と効く壁が順にわかります。", "オレンジの破線が小屋梁、緑の破線が棟木です。壁 A〜F の長さは、1枚 2 m です。")
    a, b = f.panels(["平面図（小屋梁を破線で重ねた例）", "読み取れること"], ["n", "t"], [1.4, 1]); s = 35; x0, y0 = a.x0 + 104, 316; X = lambda x: x0 + s * x; Y = lambda y: y0 - s * y; t = 11; f.rect(X(0), Y(6), 10 * s, 6 * s, "#f7fafc", GRY, 1.6)
    for x in (2, 4, 6, 8): f.line(X(x), Y(0) - 8, X(x), Y(6) + 8, cH, 3, "10 6")
    f.line(X(0) + 8, Y(3), X(10) - 8, Y(3), cK, 3, "10 6")
    for n, x, u, v in EX["V"]: f.rect(X(x) - t / 2, Y(v), t, (v - u) * s, "orange", "#8c3c08", 1.4); f.t(X(x) + (20 if x == 0 else -20), Y((u + v) / 2), n, 19, ORD, True)
    for n, y, u, v in EX["Hz"]: f.rect(X(u), Y(y) - t / 2, (v - u) * s, t, "teal", "#00544c", 1.4); f.t(X((u + v) / 2) + 14, Y(y) + (-22 if y == 0 else 22), n, 19, "teald", True)
    f.dim(X(0), X(10), Y(6) - 34, "10 m", size=17, ext=Y(6) - 8); f.vdim(X(0) - 34, Y(6), Y(0), "6 m", side="l", size=17, ext=X(0) - 9); f.arrow(X(0), Y(0) + 38, X(0) + 60, Y(0) + 38, "slate", 2.6, 10); f.t(X(0) + 68, Y(0) + 38, "X", 18, "slate", True, "l"); f.arrow(X(0), Y(0) + 38, X(0), Y(0) + 10, "slate", 2.6, 10); f.t(X(0) - 14, Y(0) + 24, "Y", 18, "slate", True); f.t(X(5), Y(0) + 38, "壁は1枚 2 m", 16.5, "slate")
    for i, (h, c, l1, l2) in enumerate((("梁間", ORD, "Y方向の 6 m", "小屋梁が架かる向き"), ("妻面", "navy", "左の面と右の面", "梁間の長さが見える面"), ("梁間の地震に効く", ORD, "A・B・C・D", "2 × 4 ＝ 8 m"), ("桁行の地震に効く", "teald", "E・F", "2 × 2 ＝ 4 m"))):
        y = 74 + i * 81; f.rect(b.x0 + 8, y, b.w - 16, 72, "#fdf6f0" if c == ORD else ("#eef7f4" if c == "teald" else "#f1f5f9")); f.t(b.x0 + 22, y + 21, h, 17, c, True, "l"); f.t(b.x0 + 22, y + 50, l1, 17.5, "navy", True, "l"); f.t(b.x1 - 20, y + 50, l2, 15.5, "slate", a="r")
    F.append(f)


def f11():
    f = Fig("hrk11_machigai", 480, "風は受ける面、地震は壁の向き、梁間は梁の向きで考えます。", "左は箱形、中央と右は上から見た図です。矢印は、風と揺れの向きを表します。")
    a, b, c = f.panels(["風を受ける面を取り違える", "効く壁の向きを取り違える", "短いほうが必ず梁間？"], ["r", "r", "r"], size=19)
    v = V3(f, a.x0 + 96, 214, 13.4); v.poly([(0, 0, 0), (WL, 0, 0), (WL, 0, WH), (0, 0, WH)], TL, "navy", 2); v.poly([(0, 0, 0), (0, WB, 0), (0, WB, WH), (0, 0, WH)], "#f6d9cf", "navy", 2); v.poly([(0, 0, WH), (WL, 0, WH), (WL, WB, WH), (0, WB, WH)], "#ffffff", "navy", 2); [v.arrow((x, -4.6, 0.6), (x, -0.6, 0.6), "orange", 4, 12) for x in (3.4, 8.6)]
    q = v(6, 0, 1.5); f.check(q[0], q[1], 9); q = v(0, 3, 1.5); f.cross(q[0], q[1], 7); f.t(a.x1 - 6, 226, "梁間方向の風", 16, ORD, True, "r"); f.t(a.x0 + 60, 92, "妻面", 16, "navy", True); q = v(0, 4.6, WH); f.line(a.x0 + 60, 103, q[0] + 4, q[1] + 12, "slate", 1.3)
    s = 19; x0, y0 = b.x0 + 104, 214; X = lambda x: x0 + s * x; Y = lambda y: y0 - s * y; f.rect(X(0), Y(5), 8 * s, 5 * s, "#f7fafc", GRY, 1.4); [f.rect(X(x) - 4, Y(4), 8, 3 * s, "teal", "#00544c", 1.2) for x in (0, 8)]; [f.rect(X(2.5), Y(y) - 4, 3 * s, 8, "#e2a08f", "#bf3a22", 1.2) for y in (0, 5)]
    f.arrow(X(0) - 40, Y(0.2), X(0) - 40, Y(4.8), "orange", 4, 13, both=True); f.t(X(0) - 52, Y(2.5) - 11, "揺れる", 15.5, ORD, True, "r"); f.t(X(0) - 52, Y(2.5) + 11, "向き", 15.5, ORD, True, "r"); f.check(X(0) + 24, Y(2.5), 9); f.check(X(8) - 24, Y(2.5), 9); f.cross(X(4), Y(4), 7); f.cross(X(4), Y(1), 7)
    s = 18; x0, y0 = c.x0 + 82, 200; X = lambda x: x0 + s * x; Y = lambda y: y0 - s * y; f.rect(X(0), Y(6), 8 * s, 6 * s, "#f7fafc"); [f.line(X(0), Y(y), X(8), Y(y), cH, 5) for y in (0, 2, 4, 6)]; [f.line(X(x), Y(0) + 2, X(x), Y(6) - 2, cK, 5) for x in (0, 8)]; f.arrow(X(0), y0 + 20, X(8), y0 + 20, cH, 3, 11, both=True); f.t(X(4), y0 + 42, "8 m が梁間", 16.5, ORD, True); f.t(X(0) - 14, Y(3), "6 m", 16.5, "slate", a="r"); f.t(X(4), Y(6) - 16, "梁を長いほうに架けた例", 15.5, "slate")
    for p, ng, good in ((a, "妻面で受ける", "長い桁行側の面で受ける"), (b, "揺れに直角の壁が効く", "揺れに平行な壁が効く"), (c, "短いほうなので 6 m", "梁の架かる向きの 8 m")):
        f.rect(p.x0 + 6, 264, p.w - 12, 52, "#fdf1ee"); f.rect(p.x0 + 6, 326, p.w - 12, 52, "#e9f6f2"); f.cross(p.x0 + 32, 290, 8); f.check(p.x0 + 32, 352, 10); f.t(p.x0 + 56, 290, ng, 18, "red", True, "l", maxw=p.w - 72); f.t(p.x0 + 56, 352, good, 18, "teald", True, "l", maxw=p.w - 72)
    F.append(f)


def f12():
    f = Fig("hrk12_mondai", 402); f.panels("練習問題：梁間・桁行・妻面・効く壁を答えよう", ["o"], bottom=402); s = 33; x0, y0 = 112, 320; X = lambda x: x0 + s * x; Y = lambda y: y0 - s * y; t = 11; W, D = 9, 6; f.rect(X(0), Y(D), W * s, D * s, "#f7fafc", GRY, 1.6)
    for y in (2, 4): f.line(X(0) + 8, Y(y), X(W) - 8, Y(y), "slate", 3, "10 6")
    f.line(X(4.5), Y(0) - 8, X(4.5), Y(D) + 8, "slate", 1.8, "3 5")
    for n, x, u, v in (("ア", 0, 2, 4), ("イ", W, 2, 4)): f.rect(X(x) - t / 2, Y(v), t, (v - u) * s, "navy"); f.t(X(x) + (20 if x == 0 else -20), Y(3), n, 19, "navy", True)
    for n, y, u, v in (("ウ", D, 1, 3.5), ("エ", 0, 5.5, 8)): f.rect(X(u), Y(y) - t / 2, (v - u) * s, t, "navy"); f.t(X((u + v) / 2), Y(y) + (22 if y == D else -22), n, 19, "navy", True)
    f.dim(X(0), X(W), Y(D) - 34, "9 m", size=17, ext=Y(D) - 8); f.vdim(X(W) + 26, Y(D), Y(0), "6 m", size=17, ext=X(W) + 9); f.arrow(X(0), y0 + 40, X(0) + 60, y0 + 40, "slate", 2.6, 10); f.t(X(0) + 68, y0 + 40, "X", 18, "slate", True, "l"); f.arrow(X(0), y0 + 40, X(0), y0 + 12, "slate", 2.6, 10); f.t(X(0) - 14, y0 + 26, "Y", 18, "slate", True)
    q = 520; f.line(q, 92, q + 44, 92, "slate", 3, "10 6"); f.t(q + 54, 92, "小屋梁", 17, "slate", a="l"); f.line(q + 140, 92, q + 184, 92, "slate", 1.8, "3 5"); f.t(q + 194, 92, "棟木", 17, "slate", a="l"); f.rect(q + 268, 86, 40, 12, "navy"); f.t(q + 318, 92, "壁", 17, "slate", a="l")
    for i, t_ in enumerate(("（1）梁間方向は、X と Y のどちら？", "（2）桁行は、何 m？", "（3）妻面は、上下の面と", "　　　左右の面のどちら？", "（4）梁間方向の地震力に", "　　　効く壁は、ア〜エのどれ？")): f.t(q, 146 + i * 36, t_, 19, "navy", True, "l", maxw=400)
    F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
