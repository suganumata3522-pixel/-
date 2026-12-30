# -*- coding: utf-8 -*-
"""剛性 — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from kb import *
from mech import Beam, Frame
F = []
S4 = [(0, "pin"), (4, "roller")]            # 例題1・2の梁：スパン 4 m、中央に 5 kN
EW, ES = 7000, 205000                        # N/mm²（スギ・鋼）
IW1, IW2, IH = 120 * 240 ** 3 / 12, 240 * 120 ** 3 / 12, 1840e4      # mm⁴
KNM2 = 1e-9                                  # N·mm² → kN·m²
# 図2の3つの部材（架空）。[(変形 mm, 力 kN)]
MA, MB, MC = [(0, 0), (1, 60)], [(0, 0), (3, 90), (4, 90)], [(0, 0), (2, 40), (12, 40)]
WL = "#8a6a3a"


def beam(EI, L=4, P=5): return Beam(L, [(0, "pin"), (L, "roller")], [("P", L / 2, P, "5 kN")], EI=EI).solve()


def f01():
    f = Fig("gse01_toha", 456, "剛性は傾き、強度は高さ、靭性は頭打ちから壊れるまでの変形で読み取ります。", "強度が同じくらいなら、靭性が大きいほど、線の下の面積（吸収できるエネルギー）も大きくなります。")
    f.panels(["1つの部材に力を加えていったときのグラフ"])
    P = axes(f, 190, 340, 560, 196, "変形", "力", (0, 10), (0, 10)); pts = [(0, 0), (2.4, 8), (9.2, 8)]
    f.poly([P(*q) for q in pts] + [P(9.2, 0)], "#e6f3f0"); f.line(*P(0, 8), *P(2.4, 8), "red", 1.6, "6 5")
    f.curve([P(*q) for q in pts], "navy", 4.4); x, y = P(9.2, 8); f.cross(x, y, 8); f.t(x + 18, y - 4, "壊れる", 18, "red", True, "l")
    a, b = P(0.75, 2.5), P(1.8, 6); f.curve([a, (b[0], a[1]), b], "blue", 2.4); f.t(P(2.4, 0)[0] + 12, (a[1] + b[1]) / 2 - 14, "傾き ＝ 剛性", 20, "blue", True, "l"); f.t(P(2.4, 0)[0] + 12, (a[1] + b[1]) / 2 + 14, "変形しにくいほど急になる", 16, "slate", a="l")
    f.arrow(172, P(0, 0)[1], 172, P(0, 8)[1], "red", 3, 10, both=True); f.t(158, P(0, 4)[1] - 12, "高さ", 20, "red", True, "r"); f.t(158, P(0, 4)[1] + 16, "＝ 強度", 20, "red", True, "r")
    f.arrow(P(2.4, 0)[0], 320, P(9.2, 0)[0], 320, "teal", 3, 10, both=True); f.t(P(5.8, 0)[0], 298, "頭打ちから壊れるまでの変形 ＝ 靭性", 18.5, "teald", True)
    f.line(*P(9.2, 8), *P(9.2, 0), "teal", 1.6, "6 5"); f.line(P(2.4, 0)[0], 320, *P(2.4, 8), "teal", 1.6, "6 5"); F.append(f)


def f02():
    f = Fig("gse02_hikaku", 468, "傾きが急でも、強いとは限らず、ねばるとも限りません。", "3本の線は、違いを見やすくするための架空の部材です。")
    a, b = f.panels(["3つの部材を同じグラフに並べる", "いちばん大きいもの"], ["n", "t"], [2.1, 1])
    P = axes(f, a.x0 + 62, 346, 480, 194, "変形（mm）", "力（kN）", (0, 13), (0, 100), xt=[(1, "1"), (2, "2"), (3, "3"), (4, "4"), (10, "10")], yt=[(40, "40"), (60, "60"), (90, "90")])
    for pts, c, s, dx, dy in ((MC, "teal", "C", 6, -26), (MB, "red", "B", 24, 0), (MA, "blue", "A", -4, -26)):
        f.curve([P(*q) for q in pts], c, 4.4); x, y = P(*pts[-1]); f.cross(x, y, 6, c, 3.6); f.t(x + dx, y + dy, s, 22, c, True)
    f.t(P(7, 0)[0], P(0, 40)[1] + 24, "低い力のまま、大きく変形できる", 16, "teald")
    f.t(P(4.9, 0)[0], P(0, 90)[1], "大きな力に耐える", 16, "red", a="l"); f.leader(P(3.4, 0)[0] + 32, P(0, 63)[1], P(0.9, 0)[0], P(0, 54)[1], "blue"); f.t(P(3.4, 0)[0] + 38, P(0, 63)[1], "少しの変形で大きな力になる", 16, "blue", a="l")
    for i, (s, k, v, c) in enumerate((("A", "剛性", "60 ÷ 1 ＝ 60 kN/mm", "blue"), ("B", "強度", "最大 90 kN", "red"), ("C", "靭性", "頭打ち後に 10 mm", "teald"))):
        y = 112 + i * 92; f.t(b.x0 + 46, y, s, 30, c, True); f.t(b.x0 + 84, y - 12, k + "が最大", 20, c, True, "l"); f.t(b.x0 + 84, y + 16, v, 16.5, "slate", a="l")
        if i < 2: f.line(b.x0 + 16, y + 46, b.x1 - 16, y + 46, "line", 1.4)
    F.append(f)


def f03():
    f = Fig("gse03_mijika", 408, "変形しにくさと、壊れにくさと、ねばり強さは、別々に決まります。", "ガラス板・輪ゴム・針金を手で曲げたり引いたりする場面を思い浮かべてください。")
    a, b, c = f.panels(["ガラス板", "輪ゴム", "針金"])
    # ガラス板：ほとんどたわまずに割れる
    for y, w in ((128, 0), (222, 1)):
        x0, x1 = a.x0 + 46, a.x1 - 46; f.support("pin", x0 + 10, y + 5, s=0.7); f.support("roller", x1 - 10, y + 5, s=0.7)
        if not w: f.rect(x0, y - 5, x1 - x0, 10, GLASS, "blue", 1.8); f.load(a.cx, y - 6, 26)
        else:
            m = a.cx; f.poly([(x0, y - 5), (m - 8, y + 8), (m - 14, y + 13), (m - 6, y + 18), (x0, y + 5)], GLASS, "blue", 1.8); f.poly([(x1, y - 5), (m + 6, y + 8), (m, y + 13), (m + 9, y + 18), (x1, y + 5)], GLASS, "blue", 1.8)
    f.t(a.cx + 14, 95, "ほとんどたわまない", 15.5, "slate", a="l", maxw=128); f.t(a.cx, 186, "↓ 力を増やす", 15.5, "slate"); f.t(a.cx, 270, "いきなり割れる", 17, "red", True)
    # 輪ゴム
    def band(x0, x1, y, h): f.path(f"M {x0 + h:.1f} {y - h:.1f} H {x1 - h:.1f} A {h} {h} 0 0 1 {x1 - h:.1f} {y + h:.1f} H {x0 + h:.1f} A {h} {h} 0 0 1 {x0 + h:.1f} {y - h:.1f} Z", "#b88a2e", 5)
    band(b.cx - 34, b.cx + 34, 128, 15); band(b.cx - 86, b.cx + 86, 222, 9); f.arrow(b.cx - 90, 222, b.cx - 128, 222, "orange", 4); f.arrow(b.cx + 90, 222, b.cx + 128, 222, "orange", 4); f.t(b.cx, 186, "↓ 軽く引く", 15.5, "slate"); f.t(b.cx, 270, "弱い力で大きく伸びる", 17, "red", True)
    # 針金
    f.line(c.cx - 84, 128, c.cx + 84, 128, "slate", 5, cap="round"); f.path(f"M {c.cx - 62} 212 L {c.cx - 12} 240 Q {c.cx} 246 {c.cx + 12} 240 L {c.cx + 62} 212", "slate", 5); f.moment(c.cx - 96, 222, 17, cw=True, c="orange", w=3.4); f.moment(c.cx + 96, 222, 17, cw=False, c="orange", w=3.4)
    f.t(c.cx, 186, "↓ 両手で曲げる", 15.5, "slate"); f.t(c.cx, 270, "曲がっても切れない", 17, "teald", True)
    for p, s, col in ((a, "剛性は高いが、靭性がない", "navy"), (b, "剛性が低い", "navy"), (c, "靭性が高い", "navy")): f.t(p.cx, 304, s, 18.5, col, True, maxw=p.w - 8)
    F.append(f)


def f04():
    f = Fig("gse04_bane", 418, "剛性は「1 mm 変形させるのに必要な力」で表します。", "伸びは大きく描いています。破線は、おもりを付ける前のばねの下端です。")
    a, b = f.panels(["同じ 10 kN のおもりを吊るす", "力 ÷ 変形で比べる"], ["n", "t"], [1.15, 1])
    y0, L0, m = 84, 86, 17; f.hatch(a.cx, y0, a.w - 90, side="t"); f.line(a.x0 + 40, y0 + L0, a.x1 - 40, y0 + L0, "slate", 1.6, "6 5")
    for x, d, c, s in ((a.x0 + 130, 2, "blue", "ばねA"), (a.x1 - 150, 5, "orange", "ばねB")):
        spring(f, x, y0, x, y0 + L0 + d * m, 7, 13, c, 3.2); weight(f, x, y0 + L0 + d * m + 46, "10 kN", 76, 46); f.vdim(x + 56, y0 + L0, y0 + L0 + d * m, f"{d} mm", c, 18); f.t(x - 24, y0 + 46, s, 18, c, True, "r")
    f.eq(b.cx, 116, "\\frac{10\\,kN}{2\\,mm} = 5\\,kN/mm", 22, "blue"); f.t(b.cx, 160, "ばねA：1 mm 伸ばすのに 5 kN 必要", 17, "slate"); f.line(b.x0 + 24, 186, b.x1 - 24, 186, "line", 1.4)
    f.eq(b.cx, 226, "\\frac{10\\,kN}{5\\,mm} = 2\\,kN/mm", 22, "#b24d0c"); f.t(b.cx, 270, "ばねB：1 mm 伸ばすのに 2 kN で足りる", 17, "slate"); f.t(b.cx, 306, "剛性が高いのは、ばねA", 19, "teald", True); F.append(f)


def f05():
    f = Fig("gse05_shurui", 420, "どの剛性も「材料のかたさ × 断面の形」の掛け算です。", "破線が変形後の形です（大きく描いています）。E・G は材料、A・I・J は断面で決まります。")
    ps = f.panels(["軸剛性", "曲げ剛性", "せん断剛性", "ねじり剛性"], gap=16, size=20)
    G1, G2 = "#e3ebf1", "orange"
    p = ps[0]; x0, y = p.x0 + 26, 160; f.hatch(x0, y, 62, side="l"); f.rect(x0, y - 14, 112, 28, G1, "navy", 2.2); f.rect(x0, y - 12, 134, 24, "none", G2, 2.2, dash="6 4"); f.arrow(x0 + 138, y, x0 + 180, y, "orange", 4)
    p = ps[1]; X0, X1 = p.x0 + 24, p.x1 - 24; b = beam(1.0); f.load(p.cx, 146, 34); f.beam(X0, X1, 150, 7); f.support("pin", X0, 153, s=0.75); f.support("roller", X1, 153, s=0.75); f.beam_defl(b, X0, X1, 153, 38)
    p = ps[2]; x, w, h, s = p.cx - 48, 84, 84, 26; f.poly([(x, 198), (x + w, 198), (x + w, 198 - h), (x, 198 - h)], G1, "navy", 2.2); f.poly([(x, 198), (x + w, 198), (x + w + s, 198 - h), (x + s, 198 - h)], "none", G2, 2.4, dash="6 4"); f.hatch(x + w / 2, 200, 116); f.arrow(x + 4, 100, x + 74, 100, "orange", 4)
    p = ps[3]; x0, x1, y, r = p.x0 + 30, p.x1 - 66, 158, 26; f.hatch(x0, y, 78, side="l"); f.rect(x0, y - r, x1 - x0, 2 * r, G1, None); f.line(x0, y - r, x1, y - r, "navy", 2.2); f.line(x0, y + r, x1, y + r, "navy", 2.2); f.ellipse(x1, y, 10, r, "#cfdbe5", "navy", 2.2)
    f.line(x0, y, x1 - 10, y, "slate", 1.8); al = math.radians(48); f.curve([(x0 + (x1 - 10 * math.cos(al * t / 20) - x0) * t / 20, y - r * math.sin(al * t / 20)) for t in range(21)], "orange", 2.4, "6 4"); f.moment(x1 + 32, y, 20, cw=True, c="orange", w=3.6)
    for p, k, e, u in zip(ps, ("伸び縮みのしにくさ", "曲がりにくさ", "ずれにくさ", "ねじれにくさ"), ("E \\times A", "E \\times I", "G \\times A", "G \\times J"), ("E A が大きい → 伸びない", "", "", "")):
        f.t(p.cx, 248, k, 18, "navy", True, maxw=p.w - 6); f.eq(p.cx, 290, e, 24, "teal")
    F.append(f)


def f06():
    f = Fig("gse06_tate", 480, "同じ角材でも、立てて使うと曲げ剛性は4倍、たわみは1/4になります。", "スギ（E ＝ 7,000 N/mm^{2}）・スパン 4 m・中央に 5 kN。たわみは同じ倍率で大きく描いています。")
    m = 2.35
    for p, b, h, I, s in zip(f.panels(["立てて使う", "寝かせて使う"], ["t", "r"]), (120, 240), (240, 120), (IW1, IW2), ("138.24", "34.56")):
        k = 0.36; cx = p.x0 + 86; yb = 172; f.rect(cx - b * k / 2, yb - h * k, b * k, h * k, WOOD, WL, 2.2); f.dim(cx - b * k / 2, cx + b * k / 2, yb + 17, str(b), size=15, ext=yb + 3); f.vdim(cx + b * k / 2 + 14, yb - h * k, yb, str(h), size=15)
        f.t(p.x0 + 192, 104, f"I ＝ {s} × 10^{{6}} mm^{{4}}", 17.5, "navy", a="l"); EI = EW * I * KNM2; f.t(p.x0 + 192, 138, f"E I ＝ 約{EI:.0f} kN・m^{{2}}", 19.5, "teald" if h > b else "red", True, "l")
        bm = beam(EI); X0, X1 = p.x0 + 44, p.x1 - 44; y = 290; d = max(abs(v) for v in bm.v) * 1000; f.load(p.cx, y - 3, 30, "5 kN"); f.beam(X0, X1, y, 6); f.support("pin", X0, y + 3, s=0.8); f.support("roller", X1, y + 3, s=0.8); f.beam_defl(bm, X0, X1, y, d * m)
        if h > b: f.t(p.cx, y + d * m + 22, f"たわみ 約{d:.1f} mm", 18, "#b24d0c", True)
        else: f.t(p.cx, y + d * m + 18, f"たわみ 約{d:.1f} mm", 18, "#b24d0c", True)
    F.append(f)


def f07():
    f = Fig("gse07_zairyou", 440, "E は約29倍、I は約1/7.5。掛け合わせると、曲げ剛性は約3.9倍です。", "2つの断面は同じ縮尺で描いています。寸法の単位は mm です。")
    a, b, c = f.panels(["スギの角材", "H形鋼", "曲げ剛性 E I"], ["n", "n", "t"], [1, 1, 1.15]); k = 0.5; y = 146
    f.rect(a.cx - 30, y - 60, 60, 120, WOOD, WL, 2.2); f.dim(a.cx - 30, a.cx + 30, y + 80, "120", size=15, ext=y + 64); f.vdim(a.cx + 46, y - 60, y + 60, "240", size=15)
    f.hsec(b.cx, y, 100, 50, 2.75, 4); f.dim(b.cx - 25, b.cx + 25, y + 80, "100", size=15, ext=y + 54); f.vdim(b.cx + 41, y - 50, y + 50, "200", size=15)
    for p, e, i in ((a, "E ＝ 7,000 N/mm^{2}", "I ＝ 13,824 cm^{4}"), (b, "E ＝ 205,000 N/mm^{2}", "I ＝ 1,840 cm^{4}")): f.t(p.cx, 278, e, 18, "navy", True); f.t(p.cx, 310, i, 18, "navy", True)
    base = 290; f.line(c.x0 + 26, base, c.x1 - 26, base, "slate", 2); top = ES * IH * KNM2
    for x, v, s, col, fl, n in ((c.cx - 74, EW * IW1 * KNM2, "約968", WL, WOOD, "スギ"), (c.cx + 74, top, "約3,770", "teal", "#d8efe9", "H形鋼")):
        h = v / top * 160; f.rect(x - 42, base - h, 84, h, fl, col, 2.2); f.t(x, base - h - 16, s, 20, "navy", True); f.t(x, base + 18, n, 17, "navy", True)
    f.t(c.cx - 74, 84, "単位 kN・m^{2}", 15.5, "slate"); f.t(c.cx - 74, 196, "約3.9倍 →", 18, "teald", True); F.append(f)


def f08():
    f = Fig("gse08_nagasa", 408, "断面と材料が同じなら、棒は長いほど伸びやすくなります。", "E A は3本とも同じです。長さ L で割った E A/L が、棒1本の剛性になります。")
    f.panels(["直径 20 mm の鋼棒を、同じ 16.1 kN で引く（伸びは大きく描いています）"]); EA = ES * math.pi * 400 / 4 / 1000; x0, s, m = 90, 42, 32
    f.t(620, 78, "伸び", 17, "slate", True); f.t(790, 78, "E A/L（棒の剛性）", 17, "slate", True)
    for i, L in enumerate((2, 4, 8)):
        y = 116 + i * 74; k = EA / (L * 1000); d = 16.1 / k; x1 = x0 + L * s; f.t(20, y, f"{L} m", 20, "navy", True, "l"); f.hatch(x0, y, 48, side="l"); f.rect(x0, y - 8, x1 - x0, 16, STEEL, "navy", 2); f.rect(x1, y - 8, d * m, 16, "#fbe3cf", "orange", 2); f.arrow(x1 + d * m + 4, y, x1 + d * m + 46, y, "orange", 4)
        f.t(620, y, f"約{d:.1f} mm", 19, "#b24d0c", True); f.t(790, y, ("約32.2 kN/mm", "約16.1 kN/mm", "約8.1 kN/mm")[i], 19, "teald", True)
        if i < 2: f.line(560, y + 37, 900, y + 37, "line", 1.3)
    F.append(f)


def f09():
    f = Fig("gse09_goutai", 424, "剛体は、計算を簡単にするために「変形しない」とみなした物です。", "変形しない物は実際にはありません。変形が結果に影響しないときだけ使えます。")
    a, b, c = f.panels(["実際の物", "剛床仮定（床を上から見た図）", "転倒の計算"], ["n", "t", "t"], [1, 1.2, 1])
    x, y = a.cx, 238; w = 130; f.poly([(x - 78, y), (x + 78, y), (x + 65, y - 86), (x - 65, y - 86)], "#eef2f5", None)
    n = 20; L = [(x - 65 - 13 * math.sin(math.pi * i / n), y - 86 * i / n) for i in range(n + 1)]; R = [(2 * x - q[0], q[1]) for q in L[::-1]]
    f.poly([(x - 65, y), (x - 65, y - 104), (x + 65, y - 104), (x + 65, y)], "white", "#9aa8b6", 2, dash="6 5"); f.poly(L + R, CONC, "navy", 2.4); f.load(x, y - 88, 40, "力"); ground(f, a.x0 + 30, a.x1 - 30, y); f.t(a.cx, 276, "わずかに縮み、ふくらむ", 17, "navy", True); f.t(a.cx, 304, "破線：力をかける前の形", 15.5, "slate")
    # 剛床：平行四辺形にゆがまず、四角いまま動いて回る
    x0, y0, bw, bh = b.x0 + 66, 116, 190, 104; f.rect(x0, y0, bw, bh, "none", "#9aa8b6", 2, dash="6 5"); th = math.radians(5); cx, cy = x0 + bw / 2 + 32, y0 + bh / 2 + 2
    q = [(cx + u * math.cos(th) - v * math.sin(th), cy + u * math.sin(th) + v * math.cos(th)) for u, v in ((-bw / 2, -bh / 2), (bw / 2, -bh / 2), (bw / 2, bh / 2), (-bw / 2, bh / 2))]; f.poly(q, "#d8efe9", "teal", 2.6, op=0.85)
    for px, py in q: f.rigid(px, py, 12)
    f.t(cx, cy, "床", 20, "teald", True); f.arrow(b.x0 + 12, cy, b.x0 + 56, cy, "orange", 4.4); f.t(b.x0 + 34, cy - 20, "地震力", 15.5, "orange", True); f.t(b.cx, 276, "四角のまま、動いて回る", 17, "teald", True); f.t(b.cx, 304, "黒い四角は柱", 15.5, "slate")
    # 転倒：形を変えずに角を中心に回る
    x, y = c.cx + 34, 238; w, h = 70, 116; ground(f, c.x0 + 24, c.x1 - 24, y); f.rect(x - w, y - h, w, h, "none", "#9aa8b6", 2, dash="6 5"); t = math.radians(14); R = lambda u, v: (x + u * math.cos(t) - v * math.sin(t), y + u * math.sin(t) + v * math.cos(t)); f.poly([R(0, 0), R(-w, 0), R(-w, -h), R(0, -h)], "#d8efe9", "teal", 2.6)
    g = R(-w, -h * 0.72); f.hload(g[0], g[1], 44, "力", right=True); f.circle(x, y, 5.5, "red", "white", 2); f.t(c.cx, 276, "角を中心に、形のまま回る", 17, "teald", True); f.t(c.cx, 304, "赤い点が回転の中心", 15.5, "slate"); F.append(f)


def model10():
    fr = Frame().node("A", 0, 0).node("a", 0, 4).node("B", 5, 0).node("b", 5, 4).node("C", 10, 2).node("c", 10, 4).member("Aa", "A", "a", EA=1e9).member("Bb", "B", "b", EA=1e9).member("Cc", "C", "c", EA=1e9)
    fr.member("ab", "a", "b", EI=1e6, EA=1e9).member("bc", "b", "c", EI=1e6, EA=1e9).support("A", "fix").support("B", "fix").support("C", "fix").nodal("a", fx=100); return fr


def f10():
    f = Fig("gse10_mijikai", 470, "同じ階では、変形しにくい短い柱に力が集まります。", "柱の断面は同じです。破線は変形後の形で、大きく描いています。曲げによる変形だけを考えた計算です。")
    f.panels(["100 kN の水平力を、3本の柱で受ける（床は変形しないとみなす）"]); fr = model10(); r = fr.solve(); s = 40; v = f.frame(fr, 276, 326, s); X = lambda q: v.P(q, 0)[0]
    x0, x1 = X(8.7), X(11.3); f.rect(x0, v.P(0, 2)[1], x1 - x0, 2 * s, "#d9dfe5", "slate", 2); f.t(x1 + 12, v.P(0, 1)[1] - 12, "腰壁", 18, "slate", True, "l"); f.t(x1 + 12, v.P(0, 1)[1] + 14, "柱の下半分を固める", 15.5, "slate", a="l")
    f.line(X(0), v.P(0, 4)[1], X(10), v.P(0, 4)[1], "navy", 13)
    for n in "ABC": x, y = v.pt(n); f.line(x, y, x, v.P(0, 4)[1], "navy", 9)
    for n in "AB": f.hatch(*v.pt(n), 66)
    f.hatch(X(10), v.P(0, 0)[1], 120); mx = max(abs(q[0]) for q in r.disp_node.values()); v.defl(r, 26 / mx, w=3)
    f.hload(*v.pt("a"), 62, "100 kN")
    for n, q, h, c in (("A", 10, "4 m", "blue"), ("B", 10, "4 m", "blue"), ("C", 80, "2 m", "red")):
        x, y = v.pt(n); f.t(x, 118, f"{q} kN", 24 if q > 20 else 19, c, True); f.arrow(x - (52 if q > 20 else 22), 140, x + (52 if q > 20 else 22), 140, c, 8 if q > 20 else 3.4, 18 if q > 20 else 11); f.t(x, 92, "柱が負担する力", 15, "slate")
    for x, a_, b_, s_ in ((X(0) - 34, 0, 4, "4 m"), (X(10) + 44, 2, 4, "2 m")): f.vdim(x, v.P(0, b_)[1], v.P(0, a_)[1], s_, size=17, side="l" if a_ == 0 else "r")
    F.append(f)


def f11():
    f = Fig("gse11_machigai", 486, "傾きと高さ、材料と断面、剛性と変形の関係を取り違えないようにします。", "右の図は、同じ荷重・同じスパンで比べています。")
    ps = f.panels(["剛性が高い ＝ 強い？", "鋼なら曲がりにくい？", "剛性2倍なら、たわみは？"], size=20)
    for p, x, o in zip(ps, ("急な線 A のほうが強い", "材料の E だけで比べる", "たわみも2倍になる"), ("高く届く B のほうが強い", "断面も掛けて E I で比べる", "たわみは半分になる")):
        f.cross(p.x0 + 18, 86, 7); f.check(p.x0 + 18, 252, 9); f.line(p.x0 + 6, 228, p.x1 - 6, 228, "line", 1.3); f.t(p.x0 + 36, 86, x, 17, "red", True, "l", maxw=p.w - 40); f.t(p.x0 + 36, 252, o, 17, "teald", True, "l", maxw=p.w - 40)
    p = ps[0]
    for y0, ok in ((194, 0), (366, 1)):
        P = lambda u, v: (p.x0 + 92 + u * 17, y0 - v * 8); f.arrow(*P(0, 0), P(0, 0)[0] + 160, y0, "slate", 2, 9); f.arrow(*P(0, 0), P(0, 0)[0], y0 - 88, "slate", 2, 9); f.t(P(0, 0)[0] + 180, y0, "変形", 15, "slate"); f.t(P(0, 0)[0] - 14, y0 - 78, "力", 15, "slate", a="r")
        for q, c, n in (((1.2, 5), "blue", "A"), ((6, 9), "red", "B")): f.curve([P(0, 0), P(*q)], c, 4); f.cross(*P(*q), 4, c, 3); f.t(P(*q)[0] + 18, P(*q)[1], n, 17, c, True)
        if ok: f.line(P(0, 0)[0], P(0, 9)[1], P(6, 9)[0] - 8, P(0, 9)[1], "teal", 1.8, "5 4")
    p = ps[1]
    for y0, ok in ((178, 0), (344, 1)):
        for x, h, fl, c, n, e in ((p.x0 + 76, 6, STEEL, "navy", "鋼板 100×6", ("205,000 N/mm^{2}", "約0.37 kN・m^{2}")), (p.x1 - 76, 30, WOOD, WL, "スギ板 100×30", ("7,000 N/mm^{2}", "約1.58 kN・m^{2}"))):
            f.rect(x - 50, y0 - 24 - h, 100, h, fl, c, 2)
            if ok: f.t(x, y0 - 4, n, 15, "slate")
            f.t(x, y0 + (26 if ok else 2), e[ok], 16, "navy", True, maxw=140)
    p = ps[2]; X0, X1 = p.x0 + 40, p.x1 - 40
    for y, ds, ok in ((116, (30, 60), 0), (284, (60, 30), 1)):
        for EI, d, c, dash in zip((1, 2), ds, ("#7f90a1", "orange"), ("3 5", "8 6")): f.beam_defl(beam(EI), X0, X1, y, d, c, 3, dash)
        f.beam(X0, X1, y, 5); f.support("pin", X0, y + 3, s=0.7); f.support("roller", X1, y + 3, s=0.7); f.t(p.cx, y + 45, "もとの梁" if ok else "剛性2倍", 15, "slate" if ok else "#b24d0c"); f.t(p.cx, y + 15, "剛性2倍" if ok else "もとの梁", 15, "#b24d0c" if ok else "slate")
    F.append(f)


def f12():
    f = Fig("gse12_mondai", 340); ps = f.panels(["（1）断面はそのまま、強い鋼に替える", "（2）幅はそのまま、高さを2倍にする"], ["o", "o"], bottom=340)
    a, b = ps
    for x, fl, s, n in ((a.x0 + 110, STEEL, "普通の鋼", "降伏点 235"), (a.x1 - 110, "#f3d9c9", "強い鋼", "降伏点 325")): f.hsec(x, 160, 130, 66, 8, 11, fl); f.t(x, 250, s, 18, "navy", True); f.t(x, 278, n + " N/mm^{2}", 16, "slate")
    f.arrow(a.cx - 34, 160, a.cx + 34, 160, "slate", 4); f.t(a.cx, 316, "弾性範囲の剛性は上がるか", 18, "#b24d0c", True)
    yb = 226
    for x, h in ((b.x0 + 120, 66), (b.x1 - 130, 132)): f.rect(x - 26, yb - h, 52, h, CONC, "navy", 2.2); f.dim(x - 26, x + 26, yb + 18, "b", size=17, ext=yb + 4); f.vdim(x + 44, yb - h, yb, "h" if h < 100 else "2h", size=18)
    f.arrow(b.cx - 34, 170, b.cx + 34, 170, "slate", 4); f.t(b.cx, 316, "曲げ剛性は何倍になるか", 18, "#b24d0c", True); F.append(f)


def f13():
    f = Fig("gse13_kaitou", 452, "（1）弾性範囲の剛性はほぼ変わらない　（2）曲げ剛性は8倍になる", "（1）は傾きが同じで高さが違うグラフ、（2）は高さを3回掛ける式から分かります。")
    a, b = f.panels(["（1）傾きは同じ、高さが違う", "（2）I は高さの3乗に比例する"], ["t", "t"])
    P = axes(f, a.x0 + 76, 318, 300, 178, "ひずみ度", "応力度（N/mm^{2}）", (0, 0.006), (0, 360), yt=[(235, "235"), (325, "325")])
    for fy, c, s, dy in ((325, "red", "強い鋼", -18), (235, "blue", "普通の鋼", 20)):
        e = fy / ES; f.curve([P(0, 0), P(e, fy), P(0.0055, fy)], c, 4.2); f.t(P(0.0042, 0)[0], P(0, fy)[1] + dy, s, 18, c, True)
    f.leader(P(0.0017, 0)[0], P(0, 95)[1], P(0.0005, 0)[0], P(0, 0.0005 * ES)[1], "slate"); f.t(P(0.0018, 0)[0], P(0, 95)[1], "最初の傾き E は同じ", 17.5, "navy", True, "l")
    f.eq(b.cx, 106, "\\frac{b(2h)^3}{12} = 8 \\times \\frac{bh^3}{12}", 23, "teal"); base = 316; f.line(b.x0 + 60, base, b.x1 - 60, base, "slate", 2)
    for x, v, s, n, fl, c in ((b.cx - 90, 1, "1", "高さ h", CONC, "navy"), (b.cx + 90, 8, "8倍", "高さ 2h", "#d8efe9", "teal")): h = v * 16; f.rect(x - 38, base - h, 76, h, fl, c, 2.2); f.t(x, base - h - 15, s, 20, "navy", True); f.t(x, base + 18, n, 17, "navy", True)
    f.t(b.cx - 90, 220, "曲げ剛性 E I", 17, "slate"); f.t(b.cx - 90, 246, "（E は同じ）", 15.5, "slate"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
