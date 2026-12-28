# -*- coding: utf-8 -*-
"""水平剛性 — 図版（変形・M図・力の分担はすべて models.py の計算結果から描く）"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from models import *
GH = "#b4c1cd"          # 動く前の位置
F = []


# ───────── この記事用の部品 ─────────
def spring(f, x0, x1, y, amp=13, n=6, w=3.2, c="navy", lead=14):
    d = (x1 - x0 - 2 * lead) / n; pts = [(x0, y), (x0 + lead, y)] + [(x0 + lead + d * (i + 0.5), y + (amp if i % 2 else -amp)) for i in range(n)] + [(x1 - lead, y), (x1, y)]
    f.curve(pts, c, w)


def slab(f, x, y, w=76, t=14, ghost=0):          # 柱頭につながるかたい梁（回転しない）
    f.rect(x - w / 2, y - t / 2, w, t, "#ffffff" if ghost else "navy", GH if ghost else None, 1.8, dash="5 4" if ghost else None)


def col(f, cx, yb, px, h, base, mag, free=False, sw=76):
    """柱1本（Q=90 kN）の動く前と動いた後。戻り値 (変位px, 上端y, 結果)"""
    fr, r = column(h, base, top_rot=free); v = f.frame(fr, cx, yb, px); yt = yb - px * h; d = r.disp_node["B"][0] * mag
    if not free: slab(f, cx, yt, sw, ghost=1)
    f.mem((cx, yb), (cx, yt), 6, GH); f.support(base, cx, yb + (3 if base == "pin" else 0)); v.defl(r, mag, dash=None, w=5)
    if free: f.circle(cx + d, yt, 5, "orange", None)
    else: slab(f, cx + d, yt, sw)
    return d, yt, r


def mark(f, x0, x1, y, label, ext, side="r"):     # 変位δの寸法
    f.line(x0, ext, x0, y - 5, "slate", 1.1); f.line(x1, ext, x1, y - 5, "slate", 1.1); f.arrow(x0, y, x1, y, "orange", 3, 10); f.t(x1 + 9 if side == "r" else x0 - 9, y, label, 18, "orange", True, "l" if side == "r" else "r")


def base_shear(f, x, y, L, s, side=1):           # 柱が受け持つ水平力（柱脚で地面が押し返す力＝左向き）
    f.arrow(x + 12 + L, y, x + 12, y, "teal", 4.4, 12); f.t(x + 20 + L, y, s, 18, "teald", True, "l")


def f01():
    f = Fig("sgs01_toha", 420, "水平剛性 K は、上端を水平に 1 だけ動かすのに必要な力です。", "K が大きいほど、押しても動きにくい柱です。")
    a, b = f.panels(["ばねを引っ張ると", "柱の上端を水平に押すと"], ["n", "t"])
    y = 184; x0 = a.x0 + 50; f.hatch(x0, y, 92, side="l"); f.rect(x0 + 150, y - 26, 46, 52, "none", GH, 2, dash="5 4"); spring(f, x0, x0 + 196, y, 15, 8, 3.4)
    f.rect(x0 + 196, y - 26, 46, 52, CONC2, "navy", 2.4); f.arrow(x0 + 246, y, x0 + 304, y, "orange", 4.6); f.t(x0 + 316, y, "力 Q", 19, "orange", True, "l")
    mark(f, x0 + 150, x0 + 196, 118, "伸び δ", 156); f.t(x0 + 92, 226, "ばね定数 K", 17.5, "navy", True)
    d, yt, _ = col(f, b.x0 + 200, 276, 34, 4, "fix", 46 / 0.015)
    f.hload(b.x0 + 200 + d - 38, yt, 52, "力 Q"); mark(f, b.x0 + 200, b.x0 + 200 + d, 104, "動き δ", yt - 8); f.t(b.x0 + 250, 208, "柱の水平剛性 K", 17.5, "navy", True, "l")
    for p in (a, b): f.eq(p.cx, 312, "Q = K \\times \\delta", 23, "teald")
    F.append(f)


def f02():
    f = Fig("sgs02_katachi", 466, "同じ力で押すと、片方がピンの柱は4倍動きます。", "高さ h と断面が同じ柱の比較です。4倍動きやすいので、K は4分の1になります。")
    for p, base, d_, e, s1, s2 in zip(f.panels(["上下とも回転しない柱（両端固定）", "柱脚がピンの柱"], ["n", "n"]), ("fix", "pin"), ("δ", "4δ"), ("\\frac{12EI}{h^3}", "\\frac{3EI}{h^3}"), ("柱頭は回転しない", "柱頭は回転しない"), ("柱脚も回転しない", "柱脚は自由に回転")):
        cx = p.x0 + 190; d, yt, _ = col(f, cx, 284, 38, 4, base, 1340)
        f.hload(cx + d - 38, yt, 80, "Q"); mark(f, cx, cx + d, 100, d_, yt - 8)
        f.vdim(cx - 62, yt + 12, 284, "h", side="l"); f.t(cx + d + 50, yt + 1, s1, 16, "slate", a="l"); f.t(cx + 42, 272, s2, 16, "teald", True, "l")
        f.eq(p.cx, 348, "K = " + e, 23, "teald")
    F.append(f)


def f03():
    f = Fig("sgs03_katamochi", 466, "柱脚がピンの柱は、片持ち梁をひっくり返した形と同じです。", "回転しない端から見た曲がり方が同じなので、同じ力に対する動き δ も同じです。")
    a, b = f.panels(["片持ち梁を立てた形", "柱脚がピンの柱"], ["n", "t"])
    cx = a.x0 + 176; d, yt, _ = col(f, cx, 284, 38, 4, "fix", 1340, free=True); f.hload(cx + d - 6, yt, 80, "Q"); mark(f, cx, cx + d, 100, "δ", yt - 8); f.t(cx + d + 16, yt + 2, "先端は自由", 16, "slate", a="l"); f.t(cx + 42, 272, "柱脚が回転しない", 16, "teald", True, "l"); f.vdim(cx - 62, yt + 12, 284, "h", side="l")
    f.eq(a.cx, 348, "\\delta = \\frac{Qh^3}{3EI}", 22, "orange")
    cx = b.x0 + 176; d, yt, _ = col(f, cx, 284, 38, 4, "pin", 1340); f.hload(cx + d - 38, yt, 80, "Q"); mark(f, cx, cx + d, 100, "δ", yt - 8); f.t(cx + d + 50, yt, "柱頭が回転しない", 16, "teald", True, "l"); f.t(cx + 42, 272, "ピンは自由に回転", 16, "slate", a="l"); f.vdim(cx - 62, yt + 12, 284, "h", side="l")
    f.eq(b.cx, 348, "K = \\frac{Q}{\\delta} = \\frac{3EI}{h^3}", 22, "teald"); F.append(f)


def f04():
    f = Fig("sgs04_ryoutan", 470, "両端固定の柱は、高さが半分の片持ち梁を2本つないだ形です。", "中央では曲げモーメントが 0 なので、そこで切ると上も下も片持ち梁になります。")
    a, b, c = f.panels(["両端固定の柱", "中央で切り離す", "式にすると"], ["n", "n", "t"], [1, 1, 1.05]); px, mag = 52, 5200; _, r = column(4, "fix"); I = r.info["AB"]; yb = 344; D = r.disp_node["B"][0] * mag
    cx = a.x0 + 118; d, yt, _ = col(f, cx, yb, px, 4, "fix", mag); f.hload(cx + d - 38, yt, 80, "Q"); ym = yb - 2 * px; mark(f, cx, cx + d, 102, "δ", yt - 8)
    f.circle(cx + d / 2, ym, 6, "red", "white", 1.6); f.t(cx + d / 2 + 16, ym + 10, "中央：M ＝ 0", 16, "red", True, "l"); f.vdim(cx - 60, yt + 12, yb, "h", side="l")
    cx = b.x0 + 84; pts = [(cx - v * mag, x) for x, v in zip(I["x"], I["v"])]; lo = [(X, yb - x * px) for X, x in pts if x <= 2.0001]; up = [(X, yb - 34 - x * px) for X, x in pts if x >= 1.9999]
    f.line(cx, yb, cx, ym, GH, 3, "5 4"); f.curve(lo, "orange", 5); f.support("fix", cx, yb); f.curve(up, "orange", 5); slab(f, up[-1][0], up[-1][1], 50); xm = lo[-1][0]; f.line(xm, up[0][1], xm, up[-1][1] + 8, GH, 3, "5 4")
    f.arrow(xm - 52, lo[-1][1], xm - 6, lo[-1][1], "orange", 4.2, 12); f.t(xm - 60, lo[-1][1], "Q", 18, "orange", True, "r"); f.arrow(xm + 48, up[0][1], xm + 8, up[0][1], "orange", 4.2, 12); f.t(xm + 54, up[0][1], "Q", 18, "orange", True, "l")
    x = cx + 124; f.vdim(x, up[-1][1], up[0][1], "h/2"); f.vdim(x, ym, yb, "h/2")
    for q in ((ym + yb) / 2, (up[-1][1] + up[0][1]) / 2): f.t(x + 11, q + 24, "動き δ/2", 15.5, "orange", True, "l")
    f.t(c.cx, 90, "1本ぶんの動き", 16.5, "slate"); f.eq(c.cx, 136, "\\frac{Q(h/2)^3}{3EI} = \\frac{Qh^3}{24EI}", 20, "orange"); f.t(c.cx, 186, "2本ぶんを足す", 16.5, "slate"); f.eq(c.cx, 232, "\\delta = \\frac{Qh^3}{12EI}", 21, "orange"); f.t(c.cx, 284, "K ＝ Q ÷ δ なので", 16.5, "slate"); f.eq(c.cx, 332, "K = \\frac{12EI}{h^3}", 23, "teald")
    F.append(f)


EX1 = [(4, "fix"), (4, "fix"), (4, "pin")]


def f05():
    f = Fig("sgs05_bunpai", 430, "梁がかたく、床がねじれずに動くなら、力は K の比で分かれます。", "同じだけ伸ばすなら、かたいばねほど大きな力が要るのと同じです。")
    a, b = f.panels(["3本の柱が、同じだけ動く", "ばねに置きかえると"], ["n", "t"], [1.12, 1])
    fr, r = row(EX1, 90, L=4.5); px = 34; ox, oy = a.x0 + 106, 280; v = f.frame(fr, ox, oy, px); mag = 34 / r.disp_node["t0"][0]; yt = oy - 4 * px
    v.members(6, GH); v.supports()
    v.defl(r, mag, dash=None, w=5); f.rect(ox + 34 - 8, yt - 7, 9 * px + 16, 14, "navy"); f.hload(ox + 26, yt, 58, "P")
    for k, x in enumerate((0, 4.5, 9)): X = ox + x * px; mark(f, X, X + 34, 108, "δ", yt - 8); f.t(X, 332, ("固定", "固定", "ピン")[k], 16.5, "slate")
    f.t(ox + 2.25 * px + 16, yt + 28, "かたい梁と床", 16, "navy", True)
    xw, xb = b.x0 + 62, b.x0 + 262; f.hatch(xw, 204, 214, side="l")
    for y, s, q, w, am, L in ((128, "K 大", "力も大きい", 4.6, 16, 62), (204, "K 大", "力も大きい", 4.6, 16, 62), (280, "K 小", "力は小さい", 2.0, 11, 18)):
        spring(f, xw, xb, y, am, 7, w); f.t(xw + 100, y + 30, s, 16.5, "navy", True)
    f.rect(xb, 104, 14, 200, "navy"); f.arrow(xb + 18, 204, xb + 78, 204, "orange", 4.6); f.t(xb + 88, 204, "P", 19, "orange", True, "l")
    f.t(xb + 26, 130, "大きな力で引く", 16, "teald", True, "l"); f.t(xb + 26, 280, "小さな力で引く", 16, "teald", True, "l")
    F.append(f)


def frame_base(f, fr, ox, oy, px, w=7, bw=12):
    v = f.frame(fr, ox, oy, px); v.members(w); xs = [v.pt(n) for n in fr.nodes if n[0] == "t"]; f.line(xs[0][0], xs[0][1], xs[-1][0], xs[-1][1], "navy", bw, cap="round"); v.supports(); return v


def f06():
    f = Fig("sgs06_reidai", 380, "梁は十分かたく、3本の柱の高さと断面は同じとします。"); p = f.panels("例題1：水平力 90 kN を、3本の柱で分ける", ["o"])
    fr, r = row(EX1, 90); v = frame_base(f, fr, 236, 268, 38); v.loads({"t0": "90 kN"}, 54); f.vdim(800, 124, 268, "h ＝ 4 m")
    for k, s in enumerate(("柱1", "柱2", "柱3")): x = 236 + k * 228; f.t(x + 14, 190, s, 18, "navy", True, "l"); f.t(x + 36, 258, ("固定", "固定", "ピン")[k], 16.5, "teald", True, "l")
    f.t(464, 90, "梁は十分かたい", 16.5, "slate"); f.t(722, 90, "柱の EI ＝ 32000 kN・m^2", 16.5, "slate", a="l", maxw=190); F.append(f)


def f07():
    f = Fig("sgs07_futan", 430, "水平力 90 kN は、K の比 4：4：1 で 40・40・10 kN に分かれます。", "動きは3本とも同じで、90 ÷ 13500 ＝ 0.00667 m、約 6.7 mm です。")
    a, b = f.panels(["① 水平剛性 K を比べる〔kN/m〕", "② 負担する力〔kN〕"], ["n", "t"], [1, 1.25]); _, r = row(EX1, 90)
    base = 286; f.line(a.x0 + 26, base, a.x1 - 26, base, "slate", 2); f.t(a.x0 + 28, base + 43, "比", 16.5, "slate")
    for k, K in enumerate((6000, 6000, 1500)):
        x = a.cx + (k - 1) * 118; h = K / 6000 * 150; f.rect(x - 32, base - h, 64, h, CONC2, "navy", 2); f.t(x, base - h - 17, f"{K}", 18, "navy", True); f.t(x, base + 19, f"柱{k+1}", 16.5, "navy", True); f.t(x, base + 43, ("4", "4", "1")[k], 18, "teald", True)
    ox, px = b.x0 + 100, 26; yt = 124; f.rect(ox - 10, yt - 7, 12 * px + 20, 14, "navy"); f.hload(ox - 8, yt, 58, "90", gap=5)
    for k in range(3):
        x = ox + k * 6 * px; q = shear(r, f"c{k}"); L = q * 1.6; f.line(x, yt, x, yt + 62, "navy", 7); f.line(x - 16, yt + 70, x + 16, yt + 70, "red", 2, "5 4"); f.arrow(x + 8 + L, yt + 54, x + 8, yt + 54, "teal", 4.4, 11); f.t(x + 16 + L, yt + 54, f"{q:.0f}", 19, "teald", True, "l")
        f.line(x, yt + 78, x, 268, GH, 6); f.support("pin" if k == 2 else "fix", x, 268 + (2 if k == 2 else 0), c=GH); f.t(x + 14, 240, f"柱{k+1}", 16.5, "slate", a="l")
    f.t(b.cx, 328, "右向き 90 ＝ 左向き 40 ＋ 40 ＋ 10", 18, "teald", True); F.append(f)


def f08():
    f = Fig("sgs08_mzu", 470, "両端固定の柱は上下の端、柱脚ピンの柱は柱頭で、曲げが最大です。", "色の付いた側が、引っ張られる側です。図は柱の曲げモーメントだけを示しています。")
    a, b = f.panels(["柱の曲げモーメント図〔kN・m〕", "柱1を中央で切ると"], ["t", "n"], [1.75, 1]); fr, r = row(EX1, 90); px = 48; ox, oy = a.x0 + 96, 320; v = f.frame(fr, ox, oy, 34); sc = 0.62
    v = f.frame(row(EX1, 90, L=4.2)[0], ox, oy, px); r = row(EX1, 90, L=4.2)[1]; yt = oy - 4 * px; f.line(ox, yt, ox + 8.4 * px, yt, GH, 11, cap="round"); v.diag(r, "M", sc, ["c0", "c1", "c2"])
    for k in range(3): x = ox + k * 4.2 * px; f.mem((x, oy), (x, yt), 6); f.t(x, 366, f"柱{k+1}", 16.5, "navy", True)
    v.supports()
    for k in range(2):
        x = ox + k * 4.2 * px; f.t(x + 56, yt + 24, "80", 19, "red", True, "l"); f.t(x - 56, oy - 18, "80", 19, "red", True, "r"); f.circle(x, oy - 2 * px, 5, "red", "white", 1.6); f.t(x + 14, oy - 2 * px + 8, "中央は 0", 16, "red", a="l")
    x = ox + 8.4 * px; f.t(x + 32, yt + 24, "40", 19, "red", True, "l"); f.t(x + 20, oy - 10, "0", 19, "red", True, "l")
    cx = b.x0 + 112; y0 = 292; s = 60; f.poly([(cx, y0 - 2 * s), (cx - 80 * 0.8, y0), (cx, y0)], F_M, "red", 2.6); f.mem((cx, y0), (cx, y0 - 2 * s), 7); f.support("fix", cx, y0); f.hload(cx, y0 - 2 * s, 44, "40 kN"); f.vdim(cx + 34, y0 - 2 * s, y0, "2 m")
    f.t(cx - 30, y0 + 28, "80", 19, "red", True); f.t(cx + 4, y0 - 2 * s - 24, "M ＝ 0", 17, "red", True, "l"); f.t(b.cx, 364, "40 × 2 ＝ 80 kN・m", 19, "red", True); F.append(f)


def step_ground(f, xs, ys, xl, xr):
    """高さの違う地面（段差）"""
    xm = (xs[0] + xs[1]) / 2; f.poly([(xl, ys[0]), (xm, ys[0]), (xm, ys[1]), (xr, ys[1]), (xr, max(ys) + 18), (xl, max(ys) + 18)], "#eef1f0"); f.curve([(xl, ys[0]), (xm, ys[0]), (xm, ys[1]), (xr, ys[1])], "slate", 2.2)


def split2(f, cols, P, ox, oy, px, L, dpx, labs, xl, xr, arrow=0.62, amin=16, hl=None):
    """高さの違う2本の柱。変形と、柱脚で受け持つ水平力"""
    fr, r = row(cols, P, L=L); v = f.frame(fr, ox, oy, px); H = max(h for h, _ in cols); xs = [ox, ox + L * px]; ys = [oy - (H - h) * px for h, _ in cols]; yt = oy - H * px; step_ground(f, xs, ys, xl, xr); d = r.disp_node["t0"][0]
    v.members(6, GH)
    if dpx: v.defl(r, dpx / d, dash=None, w=5)
    f.rect(ox + dpx - 10, yt - 7, L * px + 20, 14, "navy"); f.hload(ox + dpx - 10, yt, 48, f"{P:.0f} kN")
    for k in range(2): q = shear(r, f"c{k}"); base_shear(f, xs[k], ys[k] - 12, max(amin, q * arrow), labs[k])
    if hl:
        for k in range(2): f.vdim(xs[k] - 24, yt + 9, ys[k], hl[k], side="l")
    return fr, r, xs, ys, yt


def f09():
    f = Fig("sgs09_mijikai", 450, "高さが半分になると K は8倍になり、力は短い柱に集まります。", "同じ断面で、どちらも両端固定の柱です。右の緑の矢印は、柱が受け持つ水平力です。")
    a, b = f.panels(["柱の高さと水平剛性 K", "例題2：高さ 4 m と 2 m の柱"], ["n", "r"]); x0, y0 = a.x0 + 70, 306; X = lambda h: x0 + h * 58; Y = lambda K: y0 - K / 48000 * 176
    f.arrow(x0, y0, a.x1 - 14, y0, "slate", 2, 9); f.arrow(x0, y0, x0, 78, "slate", 2, 9); f.t(x0 + 10, 84, "K〔kN/m〕", 16, "slate", a="l")
    f.curve([(X(h), Y(12 * EI / h**3)) for h in [1.93 + i * 0.0341 for i in range(91)]], "teal", 3.4)
    for h in (0, 1, 2, 3, 4, 5): f.line(X(h), y0 - 4, X(h), y0 + 4, "slate", 1.6); f.t(X(h), y0 + 18, f"{h}", 16, "slate")
    f.t(X(5) + 56, y0 + 18, "高さ〔m〕", 16, "slate")
    for h, s, c in ((2, "48000（8倍）", "red"), (4, "6000", "navy")): f.circle(X(h), Y(12 * EI / h**3), 6, c, "white", 1.6); f.t(X(h) + (14 if h == 2 else 0), Y(12 * EI / h**3) - (0 if h == 2 else 20), s, 18, c, True, "l" if h == 2 else "m")
    f.t(X(3.7), 200, "h の3乗に反比例", 17, "teald", True)
    split2(f, [(4, "fix"), (2, "fix")], 90, b.x0 + 130, 310, 47, 3.9, 26, ["10 kN", "80 kN"], b.x0 + 14, b.x1 - 6, hl=["4 m", "2 m"]); F.append(f)


def f10():
    f = Fig("sgs10_koshikabe", 470, "腰壁が付くと、柱の動ける長さが短くなり、力が集まります。", "腰壁が柱と一体で、壁の部分では柱が曲がらないと考えた模式図です。", tone="r")
    for p, h, s, k in zip(f.panels(["腰壁のない柱", "腰壁の付いた柱"], ["n", "r"]), (4.0, 2.0), ("動ける長さ h", "h/2"), (1, 8)):
        cx, yb, px, d, w = p.x0 + 196, 326, 50, 26, 44; yt = yb - 4 * px; y0 = yt + h * px; fr, r = column(h, "fix"); I = r.info["AB"]; D = r.disp_node["B"][0]
        ax = [(cx - v / D * d, y0 - x * px) for x, v in zip(I["x"], I["v"])]
        if h == 2:
            for x1, x2 in ((p.x0 + 16, cx - w / 2), (cx + w / 2, p.x0 + 400)): f.rect(x1, y0, x2 - x1, yb - y0, "#f1e7da", "#a08a6a", 2)
            f.rect(cx - w / 2, y0, w, yb - y0, CONC, "navy", 2.2)
        f.poly([(x - w / 2, y) for x, y in ax] + [(x + w / 2, y) for x, y in reversed(ax)], CONC, "navy", 2.4)
        f.rect(p.x0 + 24 + d, yt - 26, 372, 28, CONC2, "navy", 2.4); f.hatch(p.x0 + 208, yb, 392); f.t(cx + d, yt - 12, "梁", 16.5, "navy", True)
        if h == 2:
            ym = (yt + y0) / 2; mid = lambda y: min(ax, key=lambda q: abs(q[1] - y))[0]          # その高さでの柱の中心
            for sg in (1, -1):                                                                          # 柱の輪郭の内側に収める
                f.curve([(mid(ym + t * 28) - sg * t * 16 + j, ym + t * 28) for t, j in ((1, 0), (0.55, 2.5), (0.3, -2), (-0.25, 2), (-0.5, -2), (-1, 0))], "red", 2)
            f.leader(p.x0 + 124, ym + 2, mid(ym + 15) - 9, ym + 15, "red")
            f.t(p.x0 + 88, yb - 50, "腰壁", 18, "#7a6440", True); f.t(p.x0 + 86, ym - 10, "せん断の", 16, "red", True); f.t(p.x0 + 86, ym + 13, "ひび割れ", 16, "red", True)
        f.vdim(cx + 62, yt + 6, y0 - 4, s); f.t(cx + 72, (yt + y0) / 2 + 28, "もとの K" if k == 1 else "K は8倍", 18, "teald" if k == 1 else "red", True, "l")
        f.t(p.cx, 356, "上から下まで、ゆるやかに曲がる" if k == 1 else "短い区間に、曲げとせん断が集まる", 16.5, "slate")
    F.append(f)


def f11():
    f = Fig("sgs11_danmen", 400, "正方形の一辺が2倍なら、断面積は4倍、K は16倍になります。", "柱の高さと材料が同じ場合です。K は断面二次モーメント I に比例します。")
    a, b = f.panels(["断面を比べる", "何倍になるか"], ["n", "t"]); base = 268
    for x, s, l in ((a.x0 + 126, 64, "a"), (a.x0 + 310, 128, "2a")): f.rect(x - s / 2, base - s, s, s, CONC2, "navy", 2.6); f.dim(x - s / 2, x + s / 2, base + 22, l, ext=base + 6)
    f.line(b.x0 + 20, base, b.x1 - 20, base, "slate", 2)
    for x, v, fl, c, s in ((b.x0 + 72, 1, CONC2, "navy", "もと"), (b.x0 + 148, 4, CONC2, "navy", "2倍角"), (b.x0 + 302, 1, F_T, "teal", "もと"), (b.x0 + 378, 16, F_T, "teal", "2倍角")):
        h = v * 10.2; f.rect(x - 27, base - h, 54, h, fl, c, 2.2); f.t(x, base - h - 15, f"{v}", 19, c, True)
    f.t(b.x0 + 110, base + 22, "断面積", 18, "navy", True); f.t(b.x0 + 340, base + 22, "I（＝K の比）", 18, "teald", True); F.append(f)


def f12():
    f = Fig("sgs12_hari", 420, "梁も曲がると、柱の端が少し回転し、水平剛性は小さくなります。", "計算例：高さ 4 m、スパン 6 m、梁の I が柱の I の1.5倍のとき、K は7割になりました。")
    for p, bm, s, K, c in zip(f.panels(["梁が十分かたいとき", "梁も変形するとき"], ["n", "t"]), (BIG_I, 1.5 * EI), ("柱頭は回転しない", "柱頭が少し回転する"), (12000, 8400), ("navy", "teald")):
        fr, r = row([(4, "fix"), (4, "fix")], 90, beam=bm); ox, oy, px = p.x0 + 150, 272, 40; yt = oy - 4 * px; v = f.frame(fr, ox, oy, px); v.members(6, GH); v.supports(); v.defl(r, 4600, dash=None, w=5); d = r.disp_node["t0"][0] * 4600
        if bm == BIG_I: f.rect(ox + d - 8, yt - 7, 6 * px + 16, 14, "navy")
        f.hload(ox - 6 + (d if bm == BIG_I else d - 4), yt, 60, "90 kN"); f.t(ox + 3 * px + 20, yt + 46, s, 17, c, True); f.t(p.cx, 312, f"K ＝ {K} kN/m", 20, c, True)
        mark(f, ox + 6 * px, ox + 6 * px + d, 94, f"約 {r.disp_node['t0'][0] * 1000:.1f} mm" if bm != BIG_I else "7.5 mm", yt - 8, "l")
    F.append(f)


def f13():
    f = Fig("sgs13_kasanari", 480, "各階の変形は、その階のせん断力 ÷ その階の K で求めます。", "K は階の柱の合計です。1階の柱は2階から来た力も受けます。屋根の動きは 5 ＋ 6 ＝ 11 mm です。")
    a, b = f.panels(["2階建ての骨組", "ばねを直列につないだ形"], ["n", "t"], [1.12, 1]); fr, r = two_story(); ox, oy, px = a.x0 + 112, 338, 28; v = f.frame(fr, ox, oy, px); mag = 6000; oy2 = lambda lv: oy - lv * 4 * px
    v.members(6, GH); v.supports(); v.defl(r, mag, dash=None, w=5); u = [0, r.disp_node["n10"][0] * mag, r.disp_node["n20"][0] * mag]
    for lv, s in ((1, "40 kN"), (2, "60 kN")): f.rect(ox + u[lv] - 8, oy2(lv) - 6, 6 * px + 16, 12, "navy"); f.hload(ox + u[lv] - 8, oy2(lv), 44 if lv == 1 else 60, s, size=17)
    xr = ox + 6 * px
    for lv, s1, s2 in ((2, "2階：60 kN", "K ＝ 10000 kN/m"), (1, "1階：60＋40＝100 kN", "K ＝ 20000 kN/m")): y = oy2(lv) + 2 * px; f.t(xr + 68 if lv == 2 else xr + 50, y - 12, s1, 16, "blue", True, "l", maxw=a.x1 - xr - (68 if lv == 2 else 50)); f.t(xr + 68 if lv == 2 else xr + 50, y + 14, s2, 15, "slate", a="l", maxw=a.x1 - xr - (68 if lv == 2 else 50))
    y = 196; xw = b.x0 + 34; f.hatch(xw, y, 88, side="l"); x1, x2 = xw + 142, xw + 318; spring(f, xw, x1, y, 17, 6, 4.6); f.rect(x1, y - 24, 34, 48, CONC2, "navy", 2.4); spring(f, x1 + 34, x2, y, 13, 6, 2.8); f.rect(x2, y - 24, 34, 48, CONC2, "navy", 2.4)
    f.arrow(x1 + 17, y - 42, x1 + 17 + 48, y - 42, "orange", 4.2, 12); f.t(x1 + 17, y - 66, "40 kN", 17, "orange", True); f.arrow(x2 + 17, y - 42, x2 + 17 + 50, y - 42, "orange", 4.2, 12); f.t(x2 + 26, y - 66, "60 kN", 17, "orange", True)
    f.line(x1 + 17, y - 42, x1 + 17, y - 25, "orange", 2); f.line(x2 + 17, y - 42, x2 + 17, y - 25, "orange", 2)
    for xa, xb, s, q, m in ((xw, x1, "1階のばね", "\\frac{100}{20000}", "0.005 m ＝ 5 mm"), (x1 + 34, x2, "2階のばね", "\\frac{60}{10000}", "0.006 m ＝ 6 mm")): x = (xa + xb) / 2; f.t(x, y + 42, s, 17, "navy", True); f.eq(x, y + 88, q, 20, "blue"); f.t(x, y + 136, m, 18, "teald", True)
    F.append(f)


def pair(f, p, y, P, qs, mode, c, dims):
    """間違い図の小さな骨組：柱2本と、それぞれの負担"""
    xs = [p.x0 + 78, p.x0 + 186]; yt = y - 74; f.rect(xs[0] - 8, yt - 5, xs[1] - xs[0] + 16, 10, "navy"); f.hload(xs[0] - 8, yt, 26, None, w=4)
    for k in range(2): f.t(xs[k] - 13, y - (36 if mode == "s" or k == 0 else 53), dims[k], 15.5, "slate", a="r")
    for k in range(2):
        yb = y if (mode == "s" or k == 0) else y - 37; w = 6 if mode == "h" else (7, 14)[k]; f.line(xs[k], yt, xs[k], yb, "navy", w); f.support("fix", xs[k], yb, s=0.75); f.t(xs[k] + (34 if k else 12), yb - (20 if mode == "s" else 16), f"{qs[k]} kN", 17, c, True, "l") if not k else f.t(xs[k] + 14, yb - 16, f"{qs[k]} kN", 17, c, True, "l")


def f14():
    f = Fig("sgs14_machigai", 482, "高さは3乗、断面は I、端の支え方は 12 か 3 を確かめます。"); ps = f.panels(["短い柱の負担", "太い柱の負担", "柱脚ピンの柱"])
    for p in ps: f.cross(p.x0 + 20, 90, 7); f.check(p.x0 + 20, 262, 9); f.line(p.x0 + 6, 240, p.x1 - 6, 240, "line", 1.3)
    p = ps[0]; pair(f, p, 184, 90, (18, 72), "h", "slate", ("4 m", "2 m")); f.t(p.cx, 216, "h^2 の逆比 1：4 で分ける", 16, "slate"); pair(f, p, 358, 90, (10, 80), "h", "teald", ("4 m", "2 m")); f.t(p.cx, 394, "h^3 の逆比 1：8 で分ける", 16.5, "teald", True); f.t(p.x0 + 40, 90, "全体で 90 kN", 15.5, "slate", a="l")
    p = ps[1]; pair(f, p, 184, 85, (17, 68), "s", "slate", ("一辺 a", "2a")); f.t(p.cx, 216, "断面積の比 1：4 で分ける", 16, "slate"); pair(f, p, 358, 85, (5, 80), "s", "teald", ("一辺 a", "2a")); f.t(p.cx, 394, "I の比 1：16 で分ける", 16.5, "teald", True); f.t(p.x0 + 40, 90, "全体で 85 kN、高さは同じ", 15.5, "slate", a="l")
    p = ps[2]
    for y, e, s, c in ((172, "\\frac{12EI}{h^3}", "上下とも固定の式を使う", "slate"), (346, "\\frac{3EI}{h^3}", "片方がピンの式を使う", "teald")):
        cx = p.x0 + 82; col(f, cx, y, 17.5, 4, "pin", 420, sw=44); f.eq(p.x0 + 204, y - 56, e, 21, "red" if c == "slate" else c); f.t(p.x0 + 204, y - 10, "例題1の柱1の負担", 14.5, "slate"); f.t(p.x0 + 204, y + 12, "30 kN" if c == "slate" else "40 kN", 17, "slate" if c == "slate" else "teald", True); f.t(p.cx, y + 44 if c == "slate" else y + 48, s, 16 if c == "slate" else 16.5, c, c != "slate")
    F.append(f)


Q2 = [(3, "fix"), (6, "fix")]


def two(f, ox, oy, px, L, P=60):
    fr, r = row(Q2, P, L=L); xs = [ox, ox + L * px]; ys = [oy - 3 * px, oy]; step_ground(f, xs, ys, ox - 70, ox + L * px + 80); return frame_base(f, fr, ox, oy, px), r, xs, ys, oy - 6 * px


def f15():
    f = Fig("sgs15_mondai", 344); f.panels("練習問題：60 kN を2本の柱で分けよう", ["o"], bottom=344); v, r, xs, ys, yt = two(f, 372, 300, 32, 6.6); v.loads({"t0": "60 kN"}, 54)
    f.vdim(xs[0] - 22, yt + 8, ys[0], "3 m", side="l"); f.vdim(xs[1] + 24, yt + 8, ys[1], "6 m"); f.t(xs[0] + 14, yt + 52, "柱A", 18, "navy", True, "l"); f.t(xs[1] - 14, yt + 96, "柱B", 18, "navy", True, "r"); f.t(xs[1] + 100, yt + 36, "2本とも両端固定", 16.5, "slate", a="l"); f.t(xs[1] + 100, yt + 62, "断面は同じ", 16.5, "slate", a="l"); f.t(xs[1] + 100, yt + 88, "梁は十分かたい", 16.5, "slate", a="l"); F.append(f)


def f16():
    f = Fig("sgs16_kaitou", 452, "K の比は 8：1 なので、短い柱Aが 60 kN のうち約 53.3 kN を負担します。", "端の曲げモーメントは、柱Aが 80 kN・m、柱Bが 20 kN・m です。")
    a, b = f.panels(["負担する水平力", "柱の曲げモーメント図〔kN・m〕"], ["t", "t"])
    v, r, xs, ys, yt = two(f, a.x0 + 134, 318, 35, 5.2); v.loads({"t0": "60 kN"}, 46); base_shear(f, xs[0], ys[0] - 14, 50, "約 53.3 kN"); base_shear(f, xs[1], ys[1] - 14, 14, "約 6.7 kN"); f.t(xs[0] + 14, yt + 40, "柱A", 17, "navy", True, "l"); f.t(xs[1] + 14, yt + 80, "柱B", 17, "navy", True, "l")
    fr, r = row(Q2, 60, L=5.2); ox, oy, px = b.x0 + 134, 318, 35; xs = [ox, ox + 5.2 * px]; ys = [oy - 3 * px, oy]; step_ground(f, xs, ys, ox - 96, xs[1] + 80); v = f.frame(fr, ox, oy, px); f.line(xs[0], yt, xs[1], yt, GH, 11, cap="round"); v.diag(r, "M", 0.62, ["c0", "c1"])
    for k in range(2): f.mem((xs[k], ys[k]), (xs[k], yt), 6)
    v.supports(); f.t(xs[0] + 56, yt + 22, "80", 19, "red", True, "l"); f.t(xs[0] - 56, ys[0] - 16, "80", 19, "red", True, "r"); f.t(xs[1] + 20, yt + 22, "20", 19, "red", True, "l"); f.t(xs[1] - 22, ys[1] - 16, "20", 19, "red", True, "r"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13, f14, f15, f16): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
