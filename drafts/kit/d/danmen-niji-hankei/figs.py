# -*- coding: utf-8 -*-
"""断面二次半径 — 図版。断面・i の線・座屈形・曲線はすべて計算値から描く"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
F = []
R12 = math.sqrt(12)
IX, IY = math.sqrt(7210 / 46.8) * 10, math.sqrt(508 / 46.8) * 10      # H-300×150×6.5×9 の ix, iy〔mm〕
def i_box(B, b): return math.sqrt((B**4 - b**4) / 12 / (B**2 - b**2))


def iline(f, x0, x1, y, d, lab=None, side="r", c="teal", size=18, both=True):
    """軸 y から上下に d 離れた i の線。lab があれば片側に寸法"""
    for s in ((-1, 1) if both else (-1,)): f.line(x0, y + s * d, x1, y + s * d, c, 2.6, "7 4")
    if lab:
        xx = x1 + 8 if side == "r" else x0 - 8
        f.arrow(xx, y, xx, y - d, c, 1.8, 7, both=d > 20); f.t(xx + (8 if side == "r" else -8), y - d / 2, lab, size, "teald", True, "l" if side == "r" else "r")


def axis(f, x0, x1, y, lab=None, a="l"):
    f.line(x0, y, x1, y, "red", 1.8, "9 4 2 4")
    if lab: f.t(x1 + 6 if a == "l" else x0 - 6, y, lab, 15.5, "red", a=a)


def vaxis(f, x, y0, y1, lab=None):
    f.line(x, y0, x, y1, "red", 1.8, "9 4 2 4")
    if lab: f.t(x, y1 + 12, lab, 15.5, "red")


def box(f, x, y, B, b, fill=STEEL):
    f.rect(x - B / 2, y - B / 2, B, B, fill, "navy", 2.2); f.rect(x - b / 2, y - b / 2, b, b, "white", "navy", 1.8)


def hsec_rot(f, cx, cy, H, B, tw_, tf, fill=STEEL, c="navy", sw=2.2):
    """横に寝かせた H形断面（せいが横向き）"""
    p = [(-B/2, -H/2), (B/2, -H/2), (B/2, -H/2+tf), (tw_/2, -H/2+tf), (tw_/2, H/2-tf), (B/2, H/2-tf), (B/2, H/2), (-B/2, H/2), (-B/2, H/2-tf), (-tw_/2, H/2-tf), (-tw_/2, -H/2+tf), (-B/2, -H/2+tf)]
    f.poly([(cx + q, cy + r) for r, q in p], fill, c, sw, join="miter")


def side_roller(f, x, y, s=1, c="navy"):
    """横の移動だけを止める支え（上下には動ける）。s=1 右側に壁"""
    f.poly([(x, y), (x + s * 17, y - 11), (x + s * 17, y + 11)], "white", c, 2.2, join="miter")
    for d in (-6, 6): f.circle(x + s * 21.5, y + d, 3.8, "white", c, 1.8)
    f.hatch(x + s * 27, y, 34, c, side="r" if s > 0 else "l")


def column(f, x, yt, yb, w, amp=0, n=1, fill=STEEL, ghost=True, load="P", L=36):
    """両端ピンの柱。amp=たわみの最大(px)、n=半波の数（正弦曲線）。上端は横だけ止める"""
    if amp and ghost: f.line(x, yt, x, yb, "slate", 1.3, "5 5")
    N = 60; cl = [(x + amp * math.sin(n * math.pi * k / N), yt + (yb - yt) * k / N) for k in range(N + 1)]
    f.poly([(a - w / 2, b) for a, b in cl] + [(a + w / 2, b) for a, b in cl[::-1]], fill, "navy", 1.8)
    e = f.support("pin", x, yb, s=0.85); side_roller(f, x + 1, yt); f.circle(x, yt, 4.5, "white", "navy", 2.4)
    if load: f.load(x, yt - 3, L, load)
    return e


def f01():
    f = Fig("dnh01_toha", 396, "同じ量の材料でも、軸から離すほど断面二次半径 i は大きくなります。", "積み木1個の一辺を1とした値です。右をつなぐ細い線の面積は、計算に入れていません。")
    ps = f.panels(["軸の近くに集めた8個", "軸から離した8個"], ["n", "t"]); s = 28; y = 190
    for p, rows, c in ((ps[0], (-0.5, 0.5), "navy"), (ps[1], (-2.5, 2.5), "teal")):
        i = math.sqrt(sum(4 * (1 / 12 + r * r) for r in rows) / 8); x0 = p.cx - 2 * s
        if len(rows) and abs(rows[0]) > 1: f.line(p.cx, y - 2 * s, p.cx, y + 2 * s, "navy", 2.4)
        for r in rows:
            for k in range(4): f.rect(x0 + k * s, y + (r - 0.5) * s, s, s, WOOD if r else WOOD, "#8a6a3a", 1.8)
        axis(f, x0 - 62, x0 + 4 * s + 26, y); f.t(x0 - 70, y, "軸", 17, "red", True, "r")
        xx = x0 + 4 * s + 40
        for q in (-1, 1): f.line(x0 - 26, y + q * i * s, xx + 8, y + q * i * s, "teal", 2.4, "7 4")
        if i > 1: f.arrow(xx, y, xx, y - i * s, "teal", 2, 8, both=True); f.t(xx + 12, y - i * s / 2, f"i ＝ 約{i:.2f}", 19, "teald", True, "l")
        else: f.t(xx + 14, y, f"i ＝ 約{i:.2f}", 19, "teald", True, "l")
    f.t(ps[0].cx, 292, "積み木の中心は、軸から0.5", 16.5, "slate"); f.t(ps[1].cx, 292, "積み木の中心は、軸から2.5", 16.5, "slate"); F.append(f)


def f02():
    f = Fig("dnh02_imi", 424, "面積をすべて軸から i の位置へ集めても、断面二次モーメントは同じです。", "幅60mm・高さ240mmの長方形の例。i は約69.3mmで、式にすると I ＝ A × i^2 です。")
    a, b = f.panels(["もとの断面", "同じ I になる、置き換えた断面"], ["n", "t"]); k = 0.8; y = 188; i = 240 / R12 * k
    f.rect(a.cx - 24, y - 96, 48, 192, CONC, "slate", 2.2); axis(f, a.cx - 90, a.cx + 90, y); f.t(a.cx - 98, y, "軸", 17, "red", True, "r"); f.vdim(a.cx + 52, y - 96, y + 96, "", ext=a.cx + 28); f.t(a.cx + 62, y - 44, "240 mm", 16, "slate", a="l"); f.dim(a.cx - 24, a.cx + 24, 306, "60 mm", ext=290); f.t(a.cx - 36, y - 60, "面積 A", 18, "navy", True, "r")
    x = b.cx - 30; axis(f, x - 90, x + 128, y); f.t(x - 98, y, "軸", 17, "red", True, "r")
    for s in (-1, 1): f.rect(x - 68, y + s * i - 4, 136, 8, "teal", None); f.t(x, y + s * (i + 22), "面積 A の半分", 16.5, "teald", True)
    for s in (-1, 1): f.arrow(x + 96, y, x + 96, y + s * i, "teal", 1.9, 8, both=True); f.t(x + 106, y + s * i / 2, "i ＝ 約69.3 mm", 17, "teald", True, "l")
    F.append(f)


def person(f, x, y, wide):
    f.circle(x, y - 62, 11, CONC, "navy", 2.6); f.line(x, y - 50, x, y + 6, "navy", 7, cap="round")
    f.line(x, y + 6, x - 9, y + 52, "navy", 5, cap="round"); f.line(x, y + 6, x + 9, y + 52, "navy", 5, cap="round")
    for s in (-1, 1):
        if wide: f.line(x, y - 38, x + s * 48, y - 38, "orange", 5, cap="round")
        else: f.poly([(x, y - 38), (x + s * 15, y - 24), (x + s * 3, y - 10)], "none", "orange", 5, closed=False)


def f03():
    f = Fig("dnh03_skater", 414, "「軸から離れたものほど強く効く」という点が、2つの話の共通点です。", "スケートは重さと回転の話、断面二次半径は面積と曲げの話で、別の計算です。")
    a, b = f.panels(["スケート選手（重さと回転）", "柱の断面（面積と曲げ）"], ["n", "t"]); y = 176
    for x, wide in ((a.cx - 112, 0), (a.cx + 112, 1)):
        person(f, x, y, wide); f.path(f"M {x - 34} {y + 66} A 34 9 0 1 0 {x + 30} {y + 62}", "slate", 2.4); f.poly([(x + 38, y + 56), (x + 24, y + 58), (x + 33, y + 69)], "slate")
        f.t(x, 276, "腕を広げる" if wide else "腕を閉じる", 17.5, "navy", True); f.t(x, 302, "回る速さが落ちる" if wide else "速く回る", 16, "slate")
    for x, g in ((b.cx - 112, 9), (b.cx + 112, 60)):
        for s in (-1, 1): f.rect(x - 46, y + s * g - 9, 92, 18, STEEL, "navy", 2.2)
        if g > 20: f.line(x, y - g + 10, x, y + g - 10, "navy", 2.4)
        axis(f, x - 72, x + 72, y); f.t(x, 276, "軸から離す" if g > 20 else "軸に近づける", 17.5, "navy", True); f.t(x, 302, "曲がりにくい（i が大）" if g > 20 else "曲がりやすい（i が小）", 16, "slate")
    f.t(b.cx, y, "軸", 16, "red"); F.append(f)


def f04():
    f = Fig("dnh04_koushiki", 402, "断面二次半径は、断面の寸法だけで決まる長さです。", "緑の破線は、軸から i だけ離れた位置。円管の図は、内径 d が外径 D の0.8倍の例です。")
    ps = f.panels(["長方形", "正方形", "円", "円管"], gap=16, size=20); y = 156; h = 124
    ii = (h / R12, h / R12, h / 4, math.sqrt(h * h + (0.8 * h) ** 2) / 4); hw = (37, 62, 62, 62)
    ex = ("i = \\frac{h}{\\sqrt{12}}", "i = \\frac{a}{\\sqrt{12}}", "i = \\frac{d}{4}", "i = \\frac{\\sqrt{D^2+d^2}}{4}")
    for k, p in enumerate(ps):
        x = p.cx + 4
        if k == 0: f.rect(x - 37, y - 62, 74, 124, CONC, "slate", 2.2)
        elif k == 1: f.rect(x - 62, y - 62, 124, 124, CONC, "slate", 2.2)
        else:
            f.circle(x, y, 62, CONC, "slate", 2.2)
            if k == 3: f.circle(x, y, 62 * 0.8, "white", "slate", 2.2)
        axis(f, x - 74, x + 92, y); iline(f, x - 66, x + 76, y, ii[k]); f.arrow(x + 82, y, x + 82, y - ii[k], "teal", 1.8, 7, both=True); f.t(x + 90, y - ii[k] / 2, "i", 18, "teald", True, "l")
        if k < 2: f.vdim(x - 84, y - 62, y + 62, "", side="l", ext=x - hw[k] - 3); f.t(x - 90, y - 24, "ha"[k], 17, "slate", a="r")
        if k == 0: f.dim(x - 37, x + 37, y + 76, "b")
        if k == 2: f.dim(x - 62, x + 62, y + 76, "d")
        if k == 3: f.dim(x - 62, x + 62, y + 76, "D")
        f.eq(p.cx, 280, ex[k], 21, "teal")
    x = ps[3].cx + 4; f.arrow(x - 49.6, y + 12, x + 49.6, y + 12, "slate", 1.5, 7, both=True); f.t(x, y + 21, "d", 15, "slate"); F.append(f)


def f05():
    f = Fig("dnh05_takasa", 474, "長方形の i は、幅を2倍にしても変わらず、高さを2倍にすると2倍になります。", "i は I と A の比で決まるので、同じ割合で増えたときは変わりません。")
    ps = f.panels(["もとの断面", "幅を2倍", "高さを2倍"], ["n", "n", "t"]); k = 0.72; y = 170
    for p, bb, h, s1, s2, c in ((ps[0], 60, 120, "I ＝ 864 cm^4", "A ＝ 72 cm^2", "navy"), (ps[1], 120, 120, "I は2倍、A も2倍", "i は \\sqrt{2\\div 2} ＝ 1倍", "navy"), (ps[2], 60, 240, "I は8倍、A は2倍", "i は \\sqrt{8\\div 2} ＝ 2倍", "teald")):
        x = p.cx - 16; hw = bb * k / 2; hh = h * k / 2; f.rect(x - hw, y - hh, 2 * hw, 2 * hh, CONC, "slate", 2.2); axis(f, x - hw - 9, x + 84, y); f.t(x + 98, y + 8, "軸", 16, "red")
        i = h / R12 * k; iline(f, x - hw - 9, x + 66, y, i); f.arrow(x + 72, y, x + 72, y - i, "teal", 1.8, 7, both=True); f.t(x + 80, y - max(i / 2, 17), f"{h / R12:.1f} mm", 17, "teald", True, "l")
        f.dim(x - hw, x + hw, y + hh + 16, f"{bb} mm", ext=y + hh + 3)
        f.vdim(x - hw - 18, y - hh, y + hh, f"{h} mm", side="l", size=15, ext=x - hw - 3)
        f.t(p.cx, 318, s1, 17, "ink"); (f.t(p.cx, 343, s2, 17, "ink") if s2[0] == "A" else f.eq(p.cx, 344, s2, 17, "ink", b=False)); f.t(p.cx, 372, "i は約%.1f mm" % (h / R12), 18.5, c, True)
    F.append(f)


def f06():
    f = Fig("dnh06_onaji", 452, "断面積が同じでも、形と向きで断面二次半径は大きく変わります。", "断面積はどれも14400mm^2。緑の破線は、赤い軸から i だけ離れた位置です。")
    ps = f.panels(["正方形 120×120", "長方形 60×240", "角形鋼管 200×200×20"], ["n", "n", "t"], [1, 1.15, 1.1]); k = 0.74; y = 184
    p = ps[0]; w = 120 * k; f.rect(p.cx - w / 2, y - w / 2, w, w, CONC, "slate", 2.2); axis(f, p.cx - 80, p.cx + 80, y); iline(f, p.cx - 66, p.cx + 66, y, 120 / R12 * k)
    f.t(p.cx, 312, "i ＝ 約34.6 mm", 20, "navy", True); f.t(p.cx, 342, "縦・横の軸で同じ", 16, "slate")
    p = ps[1]
    for x, st in ((p.cx - 78, 1), (p.cx + 92, 0)):
        f.rect(x - 30 * k, y - 120 * k, 60 * k, 240 * k, CONC, "slate", 2.2)
        if st: axis(f, x - 56, x + 56, y); iline(f, x - 46, x + 46, y, 240 / R12 * k)
        else:
            vaxis(f, x, y - 104, y + 104); i = 60 / R12 * k
            for s in (-1, 1): f.line(x + s * i, y - 98, x + s * i, y + 98, "teal", 2.6, "7 4")
        f.t(x, 312, "強軸 約69.3 mm" if st else "弱軸 約17.3 mm", 18, "teald" if st else "red", True, maxw=158); f.t(x, 342, "横の軸のとき" if st else "縦の軸のとき", 16, "slate")
    p = ps[2]; box(f, p.cx, y, 200 * k, 160 * k); axis(f, p.cx - 104, p.cx + 104, y); iline(f, p.cx - 92, p.cx + 92, y, i_box(200, 160) * k); f.t(p.cx, 312, "i ＝ 約73.9 mm", 20, "teald", True); f.t(p.cx, 342, "縦・横の軸で同じ", 16, "slate"); F.append(f)


def f07():
    f = Fig("dnh07_kyoujaku", 426, "このH形鋼では、強軸と弱軸で断面二次半径が約3.8倍も違います。", "H-300×150×6.5×9 の例。弱軸まわりでは、材料が軸の近くに多く集まっています。")
    a, b = f.panels(["強軸まわり", "弱軸まわり"], ["t", "r"]); k = 0.66; y = 186
    f.hsec(a.cx - 60, y, 300 * k, 150 * k, 6.5 * k, 9 * k); axis(f, a.cx - 140, a.cx + 22, y); f.t(a.cx - 148, y, "強軸", 17, "red", True, "r"); iline(f, a.cx - 128, a.cx + 18, y, IX * k); f.arrow(a.cx + 26, y, a.cx + 26, y - IX * k, "teal", 1.9, 8, both=True); f.t(a.cx + 38, y - 42, "i_x ＝ 約124 mm", 18.5, "teald", True, "l"); f.t(a.cx + 38, y + 42, "I_x ＝ 7210 cm^4", 16.5, "slate", a="l"); f.t(a.cx + 38, y + 68, "A ＝ 46.8 cm^2", 16.5, "slate", a="l")
    x = b.cx - 60; f.hsec(x, y, 300 * k, 150 * k, 6.5 * k, 9 * k); vaxis(f, x, y - 112, y + 112, "弱軸"); i = IY * k
    for s in (-1, 1): f.line(x + s * i, y - 106, x + s * i, y + 106, "teal", 2.6, "7 4")
    f.leader(x + 94, y - 42, x + i, y - 42, "teal"); f.t(x + 100, y - 42, "i_y ＝ 約32.9 mm", 18.5, "teald", True, "l"); f.t(x + 100, y + 42, "I_y ＝ 508 cm^4", 16.5, "slate", a="l"); f.t(x + 100, y + 68, "A ＝ 46.8 cm^2", 16.5, "slate", a="l"); F.append(f)


def f08():
    f = Fig("dnh08_hosonagahi", 510, "細長比 λ は、長さと断面二次半径の両方で決まります。", "断面積はどれも14400mm^2です。両端ピンなので、座屈長さ＝柱の長さです。")
    ps = f.panels(["基準の柱", "長さを2倍にした柱", "i が小さい断面の柱"], ["n", "r", "r"]); m = 30; yb = 298
    for p, L, B, bi, i, sec in ((ps[0], 3, 200, 160, i_box(200, 160), ("角形鋼管", "200×200×20")), (ps[1], 6, 200, 160, i_box(200, 160), ("角形鋼管", "200×200×20")), (ps[2], 3, 120, 0, 120 / R12, ("正方形", "120×120"))):
        x = p.cx - 62; w = B / 1000 * m; column(f, x, yb - L * m, yb, w, 0, L=24); f.vdim(x - 26, yb - L * m, yb, f"{L} m", side="l")
        cx, cy, k = p.cx + 62, 236, 0.4
        if bi: box(f, cx, cy, B * k, bi * k)
        else: f.rect(cx - B * k / 2, cy - B * k / 2, B * k, B * k, CONC, "slate", 2.2)
        f.lines(cx, 290, list(sec), 15, "slate", lh=1.35); f.t(cx, 170, f"i ＝ 約{i:.1f} mm", 16.5, "teald", True)
        f.t(p.cx, 346, f"{L * 1000} ÷ {i:.1f}", 18, "ink"); f.t(p.cx, 378, f"λ ＝ 約{L * 1000 / i:.0f}", 23, "navy" if p is ps[0] else "red", True); f.t(p.cx, 408, {0: "", 1: "長さが2倍で λ も2倍", 2: "長さは同じでも λ は約2.1倍"}[ps.index(p)] or "比べる基準", 15.5, "slate")
    F.append(f)


def f09():
    f = Fig("dnh10_taore", 500, "同じ柱でも、細長比が大きい弱軸まわりのほうが先に座屈します。", "H-300×150×6.5×9、両端ピン、座屈長さ3000mm。曲がり方は大げさに描いています。")
    ps = f.panels(["強軸まわりに曲がる場合", "弱軸まわりに曲がる場合"], ["t", "r"]); yt, yb = 144, 334; m = 190 / 3000
    for p, w, hz, i, nm in ((ps[0], 300 * m, 1, IX, "強軸"), (ps[1], 150 * m, 0, IY, "弱軸")):
        x = p.x0 + 96; column(f, x, yt, yb, w, 26, L=34); f.vdim(x - 34, yt, yb, "3 m", side="l")
        cx, cy, k = p.x0 + 304, 172, 0.31
        (hsec_rot if hz else Fig.hsec)(f, cx, cy, 300 * k, 150 * k, 6.5 * k + 1, 9 * k + 1); vaxis(f, cx, cy - 62, cy + 62, nm)
        f.arrow(cx + 58, cy, cx + 104, cy, "orange", 4); f.t(cx + (90 if hz else 88), cy - (36 if hz else 20), "曲がり出す向き", 15.5, "orange", True)
        f.t(cx, 98, "上から見た断面", 15.5, "slate"); f.t(cx, 290, f"3000 ÷ {'124' if hz else '32.9'}", 18.5, "ink"); f.t(cx, 324, f"λ ＝ 約{3000 / i:.0f}", 25, "teald" if hz else "red", True); f.t(cx, 354, "曲がりにくい" if hz else "曲がりやすい", 16.5, "slate")
    f.t(ps[0].x0 + 110, 386, "見える幅は300mm", 15.5, "slate"); f.t(ps[1].x0 + 110, 386, "見える幅は150mm", 15.5, "slate"); F.append(f)


def f10():
    f = Fig("dnh09_euler", 466, "細長比 λ が2倍になると、オイラー座屈応力度は1/4に下がります。", "鋼材（E ＝ 205000 N/mm^2）の計算値。破線の範囲は降伏なども関わり、境目は鋼材の強さで変わります。")
    f.panels("オイラー座屈応力度と細長比の関係"); ox, oy = 150, 334; X = lambda v: ox + v * 2.4; Y = lambda s: oy - s * 0.9; S = lambda l: math.pi ** 2 * 205000 / l ** 2
    f.arrow(ox, oy, X(278), oy, "slate", 2, 10); f.arrow(ox, oy, ox, 78, "slate", 2, 10); f.t(X(278) + 8, oy, "細長比 λ", 17, "slate", True, "l"); f.t(ox + 14, 76, "座屈応力度 σ_{cr}〔N/mm^2〕", 17, "slate", True, "l")
    for v in (60, 120, 180, 240): f.line(X(v), oy, X(v), oy + 6, "slate", 1.5); f.t(X(v), oy + 20, v, 16, "slate")
    for v in (0, 100, 200): f.line(ox - 6, Y(v), ox, Y(v), "slate", 1.5); f.t(ox - 12, Y(v), v, 16, "slate", a="r")
    la = math.sqrt(math.pi ** 2 * 205000 / 235); f.curve([(X(la + (120 - la) * k / 30), Y(S(la + (120 - la) * k / 30))) for k in range(31)], "purple", 2.6, "7 6"); f.curve([(X(120 + 145 * k / 60), Y(S(120 + 145 * k / 60))) for k in range(61)], "purple", 3.6)
    for v, dx in ((120, 16), (240, 0)):
        f.line(X(v), oy, X(v), Y(S(v)), "slate", 1.3, "5 4"); f.line(ox, Y(S(v)), X(v), Y(S(v)), "slate", 1.3, "5 4"); f.circle(X(v), Y(S(v)), 6, "red", None)
    f.t(X(120) + 16, Y(S(120)) - 10, "λ ＝ 120 で 約140.5", 18, "red", True, "l"); f.t(X(240) - 10, Y(S(240)) - 24, "λ ＝ 240 で 約35.1", 18, "red", True, "l"); f.eq(X(205), 160, "\\sigma_{cr} = \\frac{\\pi^2 E}{\\lambda^2}", 25, "purple"); F.append(f)


def f11():
    f = Fig("dnh11_chukan", 494, "弱軸まわりの曲がりを中央で止めると、弱軸まわりの座屈長さと細長比は半分になります。", "オイラーの式では、λ が半分なら座屈応力度の計算値は4倍です。強軸まわりの λ は約24のままです。")
    ps = f.panels(["途中に支えがない柱", "中央の動きを止めた柱"], ["r", "t"]); yt, yb = 146, 346; w = 11
    for p, n in ((ps[0], 1), (ps[1], 2)):
        x = p.x0 + 128; column(f, x, yt, yb, w, 26 if n == 1 else 15, n, L=34)
        if n == 1: f.vdim(x - 40, yt, yb, "3000 mm", side="l")
        else:
            f.beam(x + 5, x + 62, 246, 6, "teal"); f.hatch(x + 62, 246, 44, "teal", side="r"); f.t(x + 100, 180, "弱軸まわりの", 16, "teald", True); f.t(x + 100, 201, "曲がりを止める支え", 16, "teald", True); f.vdim(x - 40, yt, 246, "1500 mm", side="l"); f.vdim(x - 40, 246, yb, "1500 mm", side="l"); f.circle(x, 246, 5, "white", "teal", 2.6)
        cx, cy, k = p.x0 + 346, 158, 0.27; f.t(cx, 92, "上から見た断面", 15.5, "slate"); f.hsec(cx, cy, 300 * k, 150 * k, 6.5 * k + 1, 9 * k + 1); vaxis(f, cx, cy - 50, cy + 50, "弱軸")
        if n == 1: f.arrow(cx + 32, cy, cx + 78, cy, "orange", 4); f.t(cx + 64, cy - 36, "曲がり出す", 15.5, "orange", True); f.t(cx + 64, cy - 17, "向き", 15.5, "orange", True)
        else: f.beam(cx + 3, cx + 72, cy, 6, "teal"); f.hatch(cx + 72, cy, 44, "teal", side="r"); f.t(cx + 46, cy - 18, "支え", 16, "teald", True)
        f.t(cx, 262, "3000 ÷ 32.9" if n == 1 else "1500 ÷ 32.9", 18.5, "ink"); f.t(cx, 296, "λ ＝ 約91" if n == 1 else "λ ＝ 約46", 25, "red" if n == 1 else "teald", True); f.t(cx, 328, "弱軸まわり", 16, "slate")
    F.append(f)


def f12():
    f = Fig("dnh12_tsukaimichi", 418, "圧縮力を受ける細長い部材では、断面二次半径と細長比を必ず確かめます。", "紫が圧縮、灰色が引張の部材です。紺色の部材は、力の種類の表示を省いています。")
    ps = f.panels(["柱", "ブレース", "トラスの圧縮材"]); y = 270; g = "#a9b8c6"
    p = ps[0]; x0, x1 = p.cx - 70, p.cx + 70; f.udl(x0, x1, 126, 24, "床の重さ"); f.beam(x0 - 3, x1 + 3, 132, 7)
    for x in (x0, x1): f.line(x, 136, x, y, "purple", 8); f.support("fix", x, y)
    f.t(p.cx, 204, "柱が圧縮", 17, "purple", True); f.t(p.cx, 310, "上の重さを支える", 16, "slate")
    p = ps[1]; x0, x1 = p.cx - 56, p.cx + 84; f.line(x0, y, x1, 132, g, 6); f.line(x0, 132, x1, y, "purple", 7); f.beam(x0, x1, 132, 6)
    for x in (x0, x1): f.line(x, 129, x, y, "navy", 6); f.support("pin", x, y, s=0.85); f.node(x, 132)
    f.hload(x0, 132, 42); f.t(x0 - 36, 156, "地震力", 16.5, "orange", True); f.t(p.cx + 14, 104, "斜材の片方が圧縮", 16, "purple", True); f.t(p.cx, 310, "横からの力に抵抗する", 16, "slate")
    p = ps[2]; k = 56; x0 = p.cx - 2 * k; yb = 222; yt = yb - 1.2 * k; B = [(x0, yb), (x0 + 2 * k, yb), (x0 + 4 * k, yb)]; T = [(x0 + k, yt), (x0 + 3 * k, yt)]
    for q, r, c in ((B[0], B[1], g), (B[1], B[2], g), (T[0], B[1], g), (T[1], B[1], g), (B[0], T[0], "purple"), (T[0], T[1], "purple"), (T[1], B[2], "purple")): f.mem(q, r, 6 if c == g else 7, c)
    for q in B + T: f.node(*q)
    f.support("pin", *B[0], s=0.85); f.support("roller", *B[2], s=0.85); f.arrow(B[1][0], yb + 10, B[1][0], yb + 46, "orange", 4.4); f.t(B[1][0] + 12, yb + 34, "P", 18, "orange", True, "l"); f.t(p.cx, yt - 26, "上弦材と外側の斜材が圧縮", 16, "purple", True); f.t(p.cx, 310, "棒ごとに押すか引くか", 16, "slate"); F.append(f)


def f13():
    f = Fig("dnh13_machigai", 542, "I と i の違い、軸の向き、単位を見直します。", "座屈荷重 N_k の比較には、I を使います。")
    ps = f.panels(["I だけで λ を判断する", "強軸の i だけを使う", "mm と cm を混ぜる"])
    for p in ps: f.cross(p.x0 + 18, 84, 7); f.check(p.x0 + 18, 274, 9); f.line(p.x0 + 6, 254, p.x1 - 6, 254, "line", 1.3)
    p = ps[0]; k = 0.52
    for y, top in ((132, 1), (322, 0)):
        for x, sol in ((p.cx - 62, 1), (p.cx + 66, 0)):
            if sol: f.rect(x - 60 * k, y - 60 * k, 120 * k, 120 * k, CONC, "slate", 2.2)
            else: box(f, x, y, 120 * k, 108 * k)
            f.t(x, y + 48, ("1728 cm^4" if sol else "594 cm^4") if top else ("34.6 mm" if sol else "46.6 mm"), 17, ("ink" if top else "teald"), True)
            if top: f.t(x, y + 69, "中実" if sol else "厚さ6mm", 15.5, "slate")
        f.t(p.x0 + 34, y - 48, "I を比べる" if top else "i を比べる", 15.5, "slate", a="l")
    f.t(p.cx, 228, "外側は120mm角", 16, "slate"); f.eq(p.cx, 410, "i = \\sqrt{I\\div A}", 18, "teal")
    p = ps[1]; k = 0.29
    for y, top in ((136, 1), (326, 0)):
        x = p.cx - 60; f.hsec(x, y, 300 * k, 150 * k, 3, 4)
        if top: axis(f, x - 44, x + 44, y)
        else: vaxis(f, x, y - 54, y + 54)
        f.t(x + 118, y - 14, "3000 ÷ 124" if top else "3000 ÷ 32.9", 17, "ink"); f.t(x + 118, y + 16, "λ ＝ 約24" if top else "λ ＝ 約91", 19, "red" if top else "teald", True)
    f.t(p.cx, 222, "弱軸を忘れた", 16, "slate"); f.t(p.cx, 408, "弱軸も計算する", 16.5, "teald", True)
    p = ps[2]
    for y, top in ((136, 1), (326, 0)):
        x = p.cx - 92; f.rect(x - 5, y - 46, 10, 92, STEEL, "navy", 1.8); f.vdim(x + 20, y - 46, y + 46, "3000 mm", size=15)
        f.t(p.cx + 62, y - 26, "i ＝ 3.29 cm" if top else "i ＝ 32.9 mm", 17, "red" if top else "teald", True); f.t(p.cx + 62, y + 28, "λ ＝ 約912" if top else "λ ＝ 約91", 19, "red" if top else "teald", True)
    f.t(p.cx, 222, "cm のまま割る", 16, "slate"); f.t(p.cx, 408, "mm で割る", 16.5, "teald", True)
    F.append(f)


def f14():
    f = Fig("dnh14_mondai", 372); a, b = f.panels(["練習問題：柱の条件", "柱の断面"], ["o", "o"], bottom=372)
    x = a.cx; column(f, x, 142, 318, 12, 0, L=36, fill=WOOD); f.vdim(x - 40, 142, 318, "3 m", side="l"); f.t(x + 44, 142, "ピン（横に動かない）", 17, "teald", True, "l"); f.t(x + 44, 330, "ピン", 17, "teald", True, "l")
    w = 150 * 0.95; y = 188; f.rect(b.cx - w / 2, y - w / 2, w, w, WOOD, "#8a6a3a", 2.4); axis(f, b.cx - 104, b.cx + 104, y); f.t(b.cx - 112, y, "軸", 17, "red", True, "r"); f.dim(b.cx - w / 2, b.cx + w / 2, 290, "150 mm", ext=264); f.vdim(b.cx + w / 2 + 48, y - w / 2, y + w / 2, "", ext=b.cx + w / 2 + 3); f.t(b.cx + w / 2 + 58, y - 34, "150 mm", 16, "slate", a="l"); F.append(f)


def f15():
    f = Fig("dnh15_kaitou", 414, "i ＝ 約43.3mm、λ ＝ 約69.3。中央を支えると、λ は約34.6になります。", "（3）は紙面と直角の向きにも、同じように支えています。片方だけなら、もう一方の λ は約69.3のままです。")
    ps = f.panels(["（1）i を求める", "（2）λ を求める", "（3）中央を支える"], ["t", "t", "t"])
    p = ps[0]; w = 150 * 0.8; y = 158; x = p.cx - 28; i = 150 / R12 * 0.8; f.rect(x - w / 2, y - w / 2, w, w, WOOD, "#8a6a3a", 2.2); axis(f, x - 80, x + 74, y); iline(f, x - 72, x + 72, y, i); f.arrow(x + 80, y, x + 80, y - i, "teal", 1.8, 7, both=True); f.t(x + 90, y - i / 2, "i", 19, "teald", True, "l")
    f.eq(p.cx, 254, "150\\div \\sqrt{12}", 18, "ink", b=False); f.t(p.cx, 292, "i ＝ 約43.3 mm", 21, "teald", True)
    for p, n, s1, s2 in ((ps[1], 1, "3000 ÷ 43.3", "λ ＝ 約69.3"), (ps[2], 2, "1500 ÷ 43.3", "λ ＝ 約34.6")):
        x = p.cx; column(f, x, 122, 206, 8, 14 if n == 1 else 9, n, load="P", L=20, fill=WOOD)
        if n == 1: f.vdim(x - 30, 122, 206, "3 m", side="l")
        else: f.vdim(x - 30, 122, 164, "1.5 m", side="l"); f.vdim(x - 30, 164, 206, "1.5 m", side="l"); f.beam(x + 4, x + 40, 164, 5, "teal"); f.hatch(x + 40, 164, 36, "teal", side="r"); f.circle(x, 164, 4.5, "white", "teal", 2.4)
        f.t(p.cx, 254, s1, 18, "ink"); f.t(p.cx, 292, s2, 21, "teald", True)
    F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13, f14, f15): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
