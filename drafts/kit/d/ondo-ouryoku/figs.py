# -*- coding: utf-8 -*-
"""温度応力 — 図版。長さ・応力度・変形は、すべて下の値から計算して描く"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from mech import Frame, val
F = []
HOT, HOTL, COLD, COLDL = "#fbdcc6", "#d35f14", "#d6e8f7", "#1f6fae"
E, AL, DT = 205000.0, 1.2e-5, 30.0          # 鋼。N/mm²、1/℃、℃


def bar(f, x0, x1, y, h=34, k="n"):
    """部材（側面）。y=中心。k: n=もとの温度 h=暖まった c=冷えた"""
    fl, c = {"n": (STEEL, "navy"), "h": (HOT, "navy"), "c": (COLD, "navy")}[k]
    f.rect(x0, y - h / 2, x1 - x0, h, fl, c, 2.2)


def wall(f, x, y, side, w=76): f.hatch(x, y, w, side=side)


def push(f, x0, x1, y, L=48, c="purple"):
    """壁が内向きに押し返す力（部材の中に描く）"""
    f.arrow(x0 + 4, y, x0 + 4 + L, y, c, 5, 14); f.arrow(x1 - 4, y, x1 - 4 - L, y, c, 5, 14)


def pull(f, x0, x1, y, L=48, c="purple"):
    """壁が外向きに引っ張る力（部材の中に描く）"""
    f.arrow(x0 + 8 + L, y, x0 + 6, y, c, 5, 14); f.arrow(x1 - 8 - L, y, x1 - 6, y, c, 5, 14)


def f01():
    f = Fig("ond01_toha", 372, "温度が変わっても、自由に伸び縮みできれば力は生じません。", "止めたとき部材の中に生じる力を「温度応力」といい、大きさは応力度で表します。伸びは大きく描いています。")
    a, b = f.panels(["自由に伸びられるとき", "伸びを止めたとき"], ["t", "r"])
    y = 160; X0, X1 = a.x0 + 60, a.x0 + 330
    wall(f, X0, y, "l"); bar(f, X0, X1 + 44, y, k="h"); f.line(X1, y - 38, X1, y + 38, "slate", 1.6, "5 4"); f.t(X1, y - 52, "もとの長さ", 16, "slate")
    f.arrow(X1 + 3, y + 34, X1 + 44, y + 34, "teal", 3.4, 11); f.t(X1 + 52, y + 54, "伸びる", 17, "teald", True); f.t((X0 + X1) / 2, y, "暖まった部材", 17, "orange", True)
    f.t(a.cx, 252, "力は生じない", 20, "teald", True)
    X0, X1 = b.x0 + 80, b.x1 - 80
    wall(f, X0, y, "l"); wall(f, X1, y, "r"); bar(f, X0, X1, y, k="h"); push(f, X0, X1, y); f.t(b.cx, y, "暖まった部材", 17, "orange", True)
    f.t(b.cx, y - 52, "両側の壁が、伸びようとする部材を押し返す", 16, "purple"); f.t(b.cx, y + 48, "長さは変わらない", 16, "slate")
    f.t(b.cx, 252, "部材の中に圧縮の力が生じる", 20, "red", True); F.append(f)


def f02():
    f = Fig("ond02_rail", 392, "線路のすき間は、暑い日にレールが伸びるための逃げ場です。", "逃げ場が足りないとレールが両側から押され、横に曲がるおそれがあります。伸びと曲がりは大きく描いています。")
    a, b, c = f.panels(["涼しいとき", "暑いとき", "すき間が足りないと"], ["n", "t", "r"])
    y = 176
    for p, g, k in ((a, 22, "n"), (b, 4, "h")):
        for i in range(6): f.rect(p.x0 + 26 + i * 44, y + 11, 24, 12, WOOD, "#8a6a3a", 1.6)
        fl = STEEL if k == "n" else HOT; m = p.cx
        f.rect(p.x0 + 10, y - 9, m - g / 2 - p.x0 - 10, 18, fl, "navy", 2.2); f.rect(m + g / 2, y - 9, p.x1 - 10 - m - g / 2, 18, fl, "navy", 2.2)
        f.hatch(p.cx, y + 24, p.w - 16, "slate")
        f.leader(m, 128, m, y - 6 if k == "n" else y - 12); f.t(m, 114, "すき間がある" if k == "n" else "すき間がせまくなる", 17, "ink" if k == "n" else "teald", True)
    f.arrow(b.cx - 74, y - 24, b.cx - 24, y - 24, "teal", 3.4, 11); f.arrow(b.cx + 74, y - 24, b.cx + 24, y - 24, "teal", 3.4, 11)
    f.t(a.cx, 240, "横から見た図", 16, "slate"); f.t(b.cx, 240, "伸びても力は小さい", 17, "teald", True)
    x0, x1 = c.x0 + 46, c.x1 - 46; L = x1 - x0; bump = lambda x: 24 * (1 - math.cos(2 * math.pi * (x - x0) / L)) / 2
    for i in range(6): f.rect(x0 + 2 + i * 40, 132, 14, 82, WOOD, "#8a6a3a", 1.6)
    for yy in (154, 192): f.curve([(x0 + L * i / 60, yy - 0 - bump(x0 + L * i / 60)) for i in range(61)], "navy", 5)
    f.arrow(x0 - 40, 173, x0 - 6, 173, "purple", 4, 12); f.arrow(x1 + 40, 173, x1 + 6, 173, "purple", 4, 12)
    f.t(c.cx, 106, "上から見た図", 16, "slate"); f.t(c.cx, 240, "押されて横に曲がる", 17, "red", True)
    F.append(f)


def f03():
    dl = AL * DT * 60000
    f = Fig("ond03_nobi", 414, "伸びる量は「材料の伸びやすさ × 温度の変化 × 長さ」です。", "温度の変化と材料が同じなら、長さが2倍になると伸びる量も2倍になります。伸びは大きく描いています。")
    a, b = f.panels(["伸びる量の式", "例題1：長さ60 m の鉄骨が30 ℃上がる"], ["n", "t"], [0.95, 1.05])
    y = 168
    for p, l1, l2 in ((a, "L", "ΔL"), (b, "60 m", "%.1f mm" % dl)):
        X0, X1 = p.x0 + 44, p.x1 - 90; wall(f, X0, y, "l", 60); bar(f, X0, X1 + 46, y, 28, "h"); f.line(X1, y - 44, X1, y + 40, "slate", 1.6, "5 4")
        f.dim(X0, X1, y - 34, l1); f.arrow(X1 + 2, y + 30, X1 + 46, y + 30, "teal", 3.4, 11)
        if p is a: f.eq(X1 + 24, y + 50, l2, 19, "teald")
        else: f.t(X1 + 24, y + 50, l2, 18, "teald", True)
    f.t(b.cx - 24, y, "α ＝ 1.2×10^{−5} /℃", 17, "orange", True); f.t(a.cx - 24, y, "温度が ΔT 上がる", 17, "orange", True)
    f.eq(a.cx, 254, "ΔL=\\alpha×ΔT×L", 24); f.t(a.cx, 300, "α（アルファ）：線膨張係数", 16, "slate")
    f.eq(b.cx, 254, "1.2×10^{-5}×30×60000", 20); f.eq(b.cx, 296, "=%.1f mm" % dl, 24, "teald"); F.append(f)


def f04():
    f = Fig("ond04_rc", 372, "鉄筋とコンクリートは、温度が上がるとほぼ同じだけ伸びます。", "伸び方が大きく違う材料どうしなら、温度が変わるたびに境目がずれようとします。")
    a, b = f.panels(["実際：伸び方がほぼ同じ", "もし、鉄筋だけ大きく伸びるなら"], ["t", "r"])
    y0, y1 = 112, 188
    for p, ok in ((a, 1), (b, 0)):
        X0, X1 = p.x0 + 46, p.x0 + 316; ec, es = (30, 36) if ok else (12, 62)
        f.rect(X0, y0, X1 + ec - X0, y1 - y0, CONC, "slate", 2.2)
        for yy in (y0 + 19, y1 - 19): f.line(X0, yy, X1 + es, yy, "navy", 7)
        f.hatch(X0, (y0 + y1) / 2, 100, side="l"); f.line(X1, y0 - 12, X1, y1 + 12, "slate", 1.6, "5 4")
        f.t((X0 + X1) / 2, (y0 + y1) / 2, "コンクリート", 17, "slate"); f.leader(X0 + 72, y1 + 30, X0 + 92, y1 - 18); f.t(X0 + 72, y1 + 42, "鉄筋", 17, "navy", True)
        f.t(X1, y0 - 24, "もとの端", 16, "slate"); f.arrow(X1 + 2, y1 + 22, X1 + (ec if ok else es), y1 + 22, "teal" if ok else "red", 3.4, 11)
    f.t(a.x1 - 120, y1 + 52, "ほぼそろって伸びる", 17, "teald", True); f.t(b.x1 - 120, y1 + 52, "鉄筋が抜け出そうとする", 17, "red", True)
    f.t(a.cx, 270, "1 m・30 ℃で 鉄筋 0.36 mm、コンクリート 0.30 mm", 16, "ink"); f.t(b.cx, 270, "境目（付着）に無理がかかる", 16, "ink"); F.append(f)


def f05():
    f = Fig("ond05_oshimodosu", 408, "止めるのは、「伸ばしてから元の長さに押し戻す」のと同じです。", "押し戻すのに必要な力 N が、部材の中に残る力です。")
    a, b, c = f.panels(["① 自由に伸ばす", "② 力 N で押し戻す", "③ 応力度にする"], ["n", "n", "t"])
    y = 158
    for p, k in ((a, 0), (b, 1)):
        X0, X1 = p.x0 + 34, p.x1 - 82; wall(f, X0, y, "l", 66); f.line(X1, y - 44, X1, y + 44, "slate", 1.6, "5 4")
        if k == 0: bar(f, X0, X1 + 40, y, 32, "h"); f.dim(X0, X1, y - 36, "L"); f.arrow(X1 + 2, y + 32, X1 + 40, y + 32, "teal", 3.4, 11); f.eq(X1 + 22, y + 53, "ΔL", 19, "teald")
        else: bar(f, X0, X1, y, 32, "h"); f.rect(X1, y - 16, 40, 32, "none", "slate", 1.6, dash="5 4"); f.arrow(X1 + 66, y, X1 + 4, y, "purple", 5, 14); f.t(X1 + 58, y - 28, "N", 20, "purple", True); f.t(X1 + 20, y + 53, "ΔL 縮める", 17, "purple", True)
    f.eq(a.cx, 262, "ΔL=\\alpha×ΔT×L", 20, "teald"); f.eq(b.cx, 262, "ΔL=\\frac{N×L}{E×A}", 20, "purple"); f.t(a.cx, 304, "温度で伸びる量", 16, "slate"); f.t(b.cx, 304, "力で縮む量", 16, "slate")
    f.t(c.cx, 86, "①と②の ΔL は等しい", 17, "ink", True); f.eq(c.cx, 136, "\\frac{N×L}{E×A}=\\alpha×ΔT×L", 20); f.t(c.cx, 186, "↓ 両辺を L で割り、E を掛ける", 16, "slate")
    f.eq(c.cx, 238, "\\sigma=\\frac{N}{A}=E×\\alpha×ΔT", 21, "red"); f.t(c.cx, 292, "L が消えた", 18, "red", True); F.append(f)


def f06():
    s = E * AL * DT; N = s * 4680
    f = Fig("ond06_h300", 398, "梁せい300 mm の鉄骨を完全に止めると、約345 kN の圧縮力が生じます。", "1トンの重さを約9.8 kN とすると、およそ35トンの重さにあたる力です。")
    a, b, c = f.panels(["両端を完全に止める", "断面", "計算"], ["n", "n", "t"], [1.15, 0.75, 1.25])
    y = 160; X0, X1 = a.x0 + 34, a.x1 - 34; wall(f, X0, y, "l", 90); wall(f, X1, y, "r", 90); f.rect(X0, y - 28, X1 - X0, 56, HOT, "navy", 2.2)
    for yy in (y - 23, y + 23): f.line(X0, yy, X1, yy, "navy", 1.8)
    push(f, X0, X1, y, 44); f.t(a.cx, y, "＋30 ℃", 19, "orange", True); f.t(a.cx, y + 58, "圧縮力 N", 18, "purple", True); f.t(a.cx, y + 98, "両側の壁が押し返す", 16, "slate")
    f.hsec(b.cx, y - 12, 132, 66, 4, 5); f.t(b.cx, y + 78, "H-300×150×6.5×9", 16, "navy", True, maxw=b.w - 4); f.t(b.cx, y + 108, "A ＝ 46.8 cm^2", 16, "slate"); f.t(b.cx, y + 132, "＝ 4680 mm^2", 16, "slate")
    f.eq(c.cx, 92, "\\sigma=E×\\alpha×ΔT", 20); f.eq(c.cx, 128, "=205000×1.2×10^{-5}×30", 18.5); f.eq(c.cx, 162, "=%.1f N/mm^2" % s, 21, "red")
    f.line(c.x0 + 20, 190, c.x1 - 20, 190, "line", 1.6); f.eq(c.cx, 218, "N=\\sigma×A", 20); f.eq(c.cx, 250, "=73.8×4680", 18); f.t(c.cx, 284, "≒ 345000 N ＝ 345 kN", 20, "red", True, maxw=c.w - 10); F.append(f)


def f07():
    f = Fig("ond07_nagasa", 414, "完全に止めたときの応力度は、部材が短くても長くても同じです。", "長いほど伸びる量は大きいのですが、押し縮める割合は変わらないからです。伸びは大きく描いています。")
    f.panels("鉄骨の温度が30 ℃上がったとき")
    x0 = 60; k = 6.0; g = 2.2
    for x, t in ((230, "自由に伸びたときの長さ"), (556, "伸びる量"), (690, "伸び ÷ 長さ"), (840, "止めたときの応力度")): f.t(x, 86, t, 16, "slate")
    for L, y in ((10, 150), (60, 250)):
        d = AL * DT * L * 1000; X1 = x0 + L * k; wall(f, x0, y, "l", 60); bar(f, x0, X1 + d * g, y, 30, "h"); f.line(X1, y - 24, X1, y + 24, "slate", 1.6, "5 4"); f.dim(x0, X1, y + 36, "%d m" % L)
        f.arrow(X1, y - 24, X1 + d * g, y - 24, "teal", 3, 6 if L == 10 else 10)
        f.t(556, y, "%.1f mm" % d, 20, "teald", True); f.t(690, y, "%.5f" % (d / L / 1000), 20, "ink", True); f.t(840, y, "%.1f N/mm^2" % (E * AL * DT), 20, "red", True)
    f.line(500, 200, 924, 200, "line", 1.6); f.t(556, 296, "6倍", 17, "teald", True); f.t(690, 296, "同じ", 17, "ink", True); f.t(840, 296, "同じ", 17, "red", True); F.append(f)


def f08():
    f = Fig("ond08_kijun", 424, "止められたとき、温度が上がると圧縮、下がると引張になります。", "温度の変化 ΔT は、伸び縮みを止めた時点（多くは施工時）の温度から測ります。温度は計算のための仮の値です。")
    a, b, c = f.panels(["施工時との差を見る", "夏：伸びたいのに伸びられない", "冬：縮みたいのに縮めない"], ["n", "r", "n"], [0.8, 1.1, 1.1])
    ax = a.x0 + 62; Y = lambda t: 268 - t * 4.6
    f.rect(ax - 9, Y(40), 18, Y(-4) - Y(40), "white", "slate", 2, rx=9); f.rect(ax - 4, Y(20), 8, Y(-3) - Y(20), "#e58a4e"); f.circle(ax, Y(-4) + 6, 13, "#e58a4e", "slate", 2)
    for t, lab, col in ((35, "夏 35 ℃", "red"), (20, "施工時 20 ℃", "ink"), (0, "冬 0 ℃", "blue")): f.line(ax + 9, Y(t), ax + 26, Y(t), "slate", 1.8); f.t(ax + 34, Y(t), lab, 17, col, True, "l")
    f.arrow(ax + 62, Y(20) - 13, ax + 62, Y(35) + 13, "red", 3.4, 11); f.t(ax + 74, Y(27.5), "＋15 ℃", 17, "red", True, "l"); f.arrow(ax + 62, Y(20) + 13, ax + 62, Y(0) - 13, "blue", 3.4, 11); f.t(ax + 74, Y(10), "−20 ℃", 17, "blue", True, "l")
    y = 160
    for p, k, dt in ((b, "h", 15), (c, "c", 20)):
        X0, X1 = p.x0 + 38, p.x1 - 38; wall(f, X0, y, "l"); wall(f, X1, y, "r"); bar(f, X0, X1, y, 36, k); (push if k == "h" else pull)(f, X0, X1, y)
        f.t(p.cx, y, "伸びたい" if k == "h" else "縮みたい", 17, "orange" if k == "h" else "blue", True); f.t(p.cx, y - 50, "壁が押し返す" if k == "h" else "壁が引っ張る", 16, "purple")
        f.t(p.cx, y + 58, "圧縮" if k == "h" else "引張", 24, "red" if k == "h" else "blue", True)
        f.t(p.cx, y + 98, "205000×1.2×10^{−5}×%d" % dt, 16, "slate"); f.t(p.cx, y + 126, "＝ %.1f N/mm^2" % (E * AL * dt), 19, "ink", True)
    F.append(f)


def tatemono(n=6, h=4.0):
    """60 m・柱7本。梁の温度上昇を、等価な節点力（両端を外へ EAαΔT で引く）に置き換えて解く。柱は梁の伸びを止めないほど弱いとする"""
    EA = 1e7; fr = Frame()
    for i in range(n + 1): fr.node(f"b{i}", 10 * i, 0).node(f"t{i}", 10 * i, h).member(f"c{i}", f"b{i}", f"t{i}", EI=1e-2).support(f"b{i}", "fix")
    for i in range(n): fr.member(f"g{i}", f"t{i}", f"t{i + 1}", EI=1e7, EA=EA)
    P = EA * AL * DT; fr.nodal("t0", fx=-P).nodal(f"t{n}", fx=P); return fr.solve()


def f09():
    r = tatemono(); d = [r.disp_node[f"t{i}"][0] * 1000 for i in range(7)]
    f = Fig("ond09_tatemono", 464, "左右対称な建物では中央がほとんど動かず、端の柱ほど大きく動かされます。", "柱が押し返す力を無視した値です。動きとは逆に、梁の軸力は中央ほど大きくなります。")
    f.panels("長さ60 m の建物の、梁の温度が30 ℃上がったとき"); X = lambda x: 86 + 128 * x / 10; yt, yb, s = 158, 272, 3.4
    for i in range(7):
        x = X(10 * i); I = r.info[f"c{i}"]; f.line(x, yt, x, yb, "#b7c3cf", 6); f.support("fix", x, yb, s=0.9)
        f.curve([(x - v * 1000 * s, yb - (yb - yt) * a / 4) for a, v in zip(I["x"], I["v"])], "navy", 5)
        if abs(d[i]) > .01: f.arrow(x, yt - 24, x + d[i] * s, yt - 24, "teal", 3.6, 10); 
        else: f.circle(x, yt - 24, 5, "teal", None)
        f.t(x + d[i] * s / 2, yt - 50, ("%.1f mm" % abs(d[i])) if abs(d[i]) > .01 else "0", 18, "teald", True)
    f.line(X(0), yt, X(60), yt, "#b7c3cf", 6); f.line(X(0) + d[0] * s, yt, X(60) + d[6] * s, yt, "orange", 7)
    f.t(X(15), 364, "オレンジ：暖まって伸びた梁", 16, "orange"); f.t(X(45), 364, "灰色：もとの位置", 16, "slate")
    [f.dim(X(q), X(q + 10), 306, "10 m") for q in range(0, 60, 10)]; f.dim(X(0), X(30), 336, "30 m"); f.dim(X(30), X(60), 336, "30 m"); F.append(f)


def f10():
    EI = 205000 * 20200e4 * 1e-9; dl = 0.0108   # kN・m²、m
    fr = Frame().node("B", 0, 0).node("T", 0, 4).member("c", "B", "T", EI=EI).support("B", "fix").support("T", "fix", ux=False); Q = 12 * EI * dl / 4 ** 3; fr.nodal("T", fx=Q); r = fr.solve()
    f = Fig("ond10_hashira", 428, "柱の頭が動かされると、柱には曲げモーメントが生じます。", "上下の端が回転しない柱として計算した、大きめの見積もりです。")
    a, b, c = f.panels(["右端の柱の変形", "M図（引張側に描く）", "柱を動かす力"], ["n", "n", "t"], [0.85, 0.85, 1.3])
    yt, yb = 116, 290; s = (yb - yt) / 4; I = r.info["c"]
    x = a.cx - 4; f.line(x, yt, x, yb, "#b7c3cf", 6); f.support("fix", x, yb); k = 44 / dl
    f.curve([(x - v * k, yb - q * s) for q, v in zip(I["x"], I["v"])], "navy", 6); f.line(x - 70, yt, x + 44, yt, "orange", 7); f.arrow(x, yt - 22, x + 44, yt - 22, "teal", 3, 10); f.t(x + 22, yt - 42, "δ ＝ 10.8 mm", 17, "teald", True); f.t(x - 74, yt - 20, "伸びる梁", 16, "orange", True); f.vdim(x - 38, yt + 6, yb, "h ＝ 4 m", side="l")
    f.arrow(x + 50, yt, x + 92, yt, "orange", 4.4); f.t(x + 104, yt, "Q", 20, "orange", True)
    x = b.cx; v = f.frame(fr, x, yb, s); v.diag(r, "M", 0.42); f.line(x, yt, x, yb, "navy", 7); f.support("fix", x, yb); f.t(x - 66, yb + 24, "168 kN・m", 16, "red", True) ; f.t(x + 62, yt - 18, "168 kN・m", 16, "red", True); f.t(x + 12, (yt + yb) / 2, "中央は 0", 15.5, "slate", a="l")
    f.t(c.cx, 86, "H-300×300×10×15（強軸まわり）", 16, "navy", True, maxw=c.w - 6); f.eq(c.cx, 138, "Q=\\frac{12×E×I×\\delta}{h^3}", 21); f.eq(c.cx, 210, "=\\frac{12×205000×20200×10^4×10.8}{4000^3}", 20)
    f.t(c.cx, 256, "≒ 83900 N ＝ 83.9 kN", 18, "red", True); f.eq(c.cx, 306, "M=\\frac{Q×h}{2}=168 kN・m", 18, "red"); F.append(f); return r


def f11():
    f = Fig("ond11_seitei", 446, "静定構造は伸び縮みの逃げ場があり、温度が一様に変わっても応力は生じません。", "不静定構造では余分な支えが伸び縮みを妨げるため、応力が生じることがあります。変形は大きく描いています。")
    a, b = f.panels(["静定構造：自由に伸びられる", "不静定構造：動きが妨げられる"], ["t", "r"])
    y = 116; X0, X1 = a.x0 + 80, a.x1 - 120; f.beam(X0, X1, y); f.support("pin", X0, y + 3); f.support("roller", X1, y + 3, c="#b4c1cd"); f.beam(X1, X1 + 36, y, 7, "teal"); f.support("roller", X1 + 36, y + 3, c="teal"); f.arrow(X1 + 2, y - 18, X1 + 36, y - 18, "teal", 3.2, 10)
    f.t(a.cx - 10, y + 52, "単純梁：ローラーが横に動く", 17, "teald", True)
    y = 232; X0, X1 = a.x0 + 80, a.x1 - 120; f.support("fix", X0, y, "l"); f.beam(X0, X1, y); f.beam(X1, X1 + 36, y, 7, "teal"); f.arrow(X1 + 2, y - 18, X1 + 36, y - 18, "teal", 3.2, 10); f.t(a.cx - 10, y + 52, "片持ち梁：先端が動く", 17, "teald", True)
    y = 116; X0, X1 = b.x0 + 96, b.x1 - 96; f.beam(X0, X1, y); f.support("pin", X0, y + 3); f.support("pin", X1, y + 3); f.arrow(X0 - 54, y, X0 - 8, y, "purple", 4.4); f.arrow(X1 + 54, y, X1 + 8, y, "purple", 4.4); f.t(b.cx, y + 52, "両端ピンの梁：圧縮力が生じる", 17, "red", True)
    EI, EA = 5e4, 1e6; P = EA * AL * DT; fr = Frame().node("A", 0, 0).node("C", 0, 3).node("D", 9, 3).node("B", 9, 0).member("AC", "A", "C", EI=EI, EA=EA).member("CD", "C", "D", EI=EI, EA=EA).member("DB", "D", "B", EI=EI, EA=EA).support("A", "fix").support("B", "fix").nodal("C", fx=-P).nodal("D", fx=P); r = fr.solve()
    v = f.frame(fr, b.cx - 9 * 26 / 2, 292, 26); v.members(6, "#b7c3cf"); v.supports(s=0.8); v.defl(r, 20 / r.disp_node["D"][0], w=3.2); f.t(b.cx, 266, "ラーメン：柱が曲げられる", 17, "red", True); f.t(b.cx, 334, "オレンジの破線：梁が暖まったときの変形", 15, "orange"); F.append(f); return r


def f12():
    f = Fig("ond12_ondosa", 426, "上面と下面に温度差があると部材は反り、反りを止めると曲げが生じます。", "厚さ200 mm・長さ6 m のスラブを、幅1 m の帯として計算しました。反りは大きく描いています。")
    a, b, c = f.panels(["自由なら：上に反る", "両端を止めると：曲げが生じる", "断面の中の応力度"], ["t", "r", "n"], [1.1, 1.1, 0.85])
    X0, X1 = a.x0 + 44, a.x1 - 44; Lx = X1 - X0; arc = lambda t, y: y - 4 * 52 * t * (1 - t); T = [i / 40 for i in range(41)]; y0 = 192
    up = [(X0 + Lx * t, arc(t, y0 - 10)) for t in T]; mid = [(X0 + Lx * t, arc(t, y0)) for t in T]; dn = [(X0 + Lx * t, arc(t, y0 + 10)) for t in T]
    f.poly(up + mid[::-1], HOT, None); f.poly(mid + dn[::-1], COLD, None); f.poly(up + dn[::-1], "none", "navy", 2.2)
    f.support("pin", X0 + 2, y0 + 12); f.support("roller", X1 - 2, y0 + 12); f.line(X0, y0, X1, y0, "slate", 1.4, "5 4"); f.arrow(a.cx, y0, a.cx, y0 - 52, "teal", 2.8, 9, both=True); f.t(a.cx + 9, y0 - 13, "4.5 mm", 16, "teald", True, "l"); f.t(a.cx, y0 + 16, "もとの中心線の位置", 16, "slate")
    f.t(a.cx, 112, "上面 ＋10 ℃：伸びる", 17, "orange", True); f.t(a.cx, 242, "下面 −10 ℃：縮む", 17, "blue", True); f.t(a.cx, 270, "中央が 4.5 mm 上がる", 18, "teald", True); f.t(a.cx, 300, "応力は生じない", 18, "teald", True)
    X0, X1 = b.x0 + 52, b.x1 - 52; y = 140; f.rect(X0, y - 10, X1 - X0, 10, HOT); f.rect(X0, y, X1 - X0, 10, COLD); f.rect(X0, y - 10, X1 - X0, 20, "none", "navy", 2.2); wall(f, X0, y, "l", 66); wall(f, X1, y, "r", 66)
    f.moment(X0 - 26, y, 17, True, None, "purple", 3.4, 210, 75); f.moment(X1 + 26, y, 17, False, None, "purple", 3.4, 210, 105); f.t(b.cx, 96, "壁が反りを押さえる", 16, "purple")
    yy = 212; f.rect(X0, yy, X1 - X0, 42, F_M, "red", 2.4); f.line(X0, yy, X1, yy, "navy", 3); f.t(b.cx, yy + 21, "15.3 kN・m（幅1 m）", 17, "red", True); f.t(b.cx, yy - 24, "M図", 17, "red", True); f.t(b.cx, 294, "下面が引張になる", 18, "red", True)
    x = c.cx; ya, yb_, w = 116, 244, 58; f.poly([(x, ya), (x - w, ya), (x, (ya + yb_) / 2)], F_N, "purple", 2.2); f.poly([(x, yb_), (x + w, yb_), (x, (ya + yb_) / 2)], F_T, "teal", 2.2); f.line(x, ya, x, yb_, "navy", 2.6)
    f.t(x - 30, ya - 18, "圧縮 2.3 N/mm^2", 16, "purple", True); f.t(x + 30, yb_ + 20, "引張 2.3 N/mm^2", 16, "teald", True); f.t(x + 12, ya + 14, "上面", 16, "slate", a="l"); f.t(x - 12, yb_ - 14, "下面", 16, "slate", a="r"); F.append(f)


def f13():
    f = Fig("ond13_taisaku", 402, "対策は「伸び縮みを逃がす」「温度の変化を小さくする」の2つです。", "①③④は伸び縮みを逃がす方法、②は温度の変化を小さくする方法です。")
    a, b, c, d = f.panels(["① 継ぎ目で切る", "② 断熱する", "③ すべらせる", "④ 固い壁を中央に"], "nnnn")
    def fr(x0, x1, yt, yb, n): 
        for i in range(n + 1): x = x0 + (x1 - x0) * i / n; f.line(x, yt, x, yb, "navy", 4.5)
        f.line(x0 - 2, yt, x1 + 2, yt, "navy", 6); f.hatch((x0 + x1) / 2, yb, x1 - x0 + 16, "slate")
    yt, yb = 142, 214
    fr(a.x0 + 14, a.cx - 13, yt, yb, 2); fr(a.cx + 13, a.x1 - 14, yt, yb, 2)
    for m in ((a.x0 + a.cx) / 2, (a.x1 + a.cx) / 2): f.arrow(m, yt - 16, m + 34, yt - 16, "teal", 3, 9); f.arrow(m, yt - 16, m - 34, yt - 16, "teal", 3, 9)
    f.leader(a.cx, 96, a.cx, yt); f.t(a.cx, 84, "すき間", 17, "teald", True); f.t(a.cx, 252, "1棟が短くなり、", 16); f.t(a.cx, 278, "伸び縮みも小さくなる", 16)
    X0, X1 = b.x0 + 24, b.x1 - 24; sx, sy = b.x0 + 44, 92; f.circle(sx, sy, 12, "#f3b36b", "orange", 2)
    for q in range(8): g = q * math.pi / 4; f.line(sx + 17 * math.cos(g), sy + 17 * math.sin(g), sx + 23 * math.cos(g), sy + 23 * math.sin(g), "orange", 2.2)
    f.rect(X0, 142, X1 - X0, 16, "#fff3c4", "#a98a2c", 2)
    for i in range(12): xx = X0 + 6 + i * 13.6; f.line(xx, 157, xx + 8, 143, "#a98a2c", 1.3)
    f.rect(X0, 158, X1 - X0, 26, CONC, "slate", 2.2); f.t(b.cx, 171, "屋根のスラブ", 16, "ink"); f.leader(b.cx + 44, 114, b.cx + 44, 149); f.t(b.cx + 44, 100, "断熱材", 17, "teald", True); f.t(b.cx, 210, "熱が伝わりにくい", 16, "slate"); f.t(b.cx, 252, "構造体の温度の", 16); f.t(b.cx, 278, "変化が小さくなる", 16)
    y = 158; f.rect(c.x0 + 12, y - 30, 120, 60, STEEL, "navy", 2.2); f.rect(c.x0 + 74, y - 22, 126, 44, "#eef2f6", "navy", 2.2)
    f.rect(c.x0 + 96, y - 11, 74, 22, "white", "navy", 2.2, rx=11); f.circle(c.x0 + 124, y, 9, "navy", None); f.arrow(c.x0 + 150, y + 38, c.x0 + 196, y + 38, "teal", 3, 9, both=True); f.leader(c.cx + 30, 104, c.x0 + 152, y - 8); f.t(c.cx + 26, 92, "細長い穴（長孔）", 17, "teald", True, maxw=170); f.t(c.x0 + 60, y + 48, "ボルト", 16, "navy"); f.line(c.x0 + 88, y + 42, c.x0 + 119, y + 7, "slate", 1.5)
    f.t(c.cx, 252, "長孔やすべり支承で、", 16); f.t(c.cx, 278, "ずれる余地を残す", 16)
    X0, X1 = d.x0 + 18, d.x1 - 18; fr(X0, X1, yt, yb, 4); f.rect(d.cx - 16, yt + 3, 32, yb - yt - 3, CONC2, "navy", 2.2); f.arrow(d.cx + 6, yt - 18, X1, yt - 18, "teal", 3, 9); f.arrow(d.cx - 6, yt - 18, X0, yt - 18, "teal", 3, 9); f.leader(d.cx + 0, 102, d.cx, yt + 30); f.t(d.cx, 88, "固い壁", 17, "teald", True)
    f.t(d.cx, 252, "両端が自由に", 16); f.t(d.cx, 278, "動きやすい", 16); F.append(f)


def f14():
    f = Fig("ond14_machigai", 478, "「長さは掛けない」「上がれば圧縮」「施工時との差」の3つを確かめます。", "どれも、完全に止めたときの応力度を計算する場合です。")
    a, b = f.panels(["よくある間違い", "正しい考え方"], ["r", "t"])
    for y in (186, 292): f.line(20, y, 920, y, "line", 1.6)
    for p, ok in ((a, 0), (b, 1)):
        for y in (126, 238, 344): (f.check if ok else f.cross)(p.x0 + 30, y)
        cx = p.cx + 20
        f.eq(cx, 112, "\\sigma=E×\\alpha×ΔT" + ("" if ok else "×L"), 21, "teald" if ok else "red"); f.t(cx, 152, "応力度の式に長さは入らない" if ok else "伸びる量の式と混ざっている", 16, "slate")
        X0, X1 = p.x0 + 96, p.x1 - 50; y = 226; wall(f, X0, y, "l", 54); wall(f, X1, y, "r", 54); bar(f, X0, X1, y, 32, "h"); (push if ok else pull)(f, X0, X1, y, 44, "teal" if ok else "red"); f.t((X0 + X1) / 2, y, "暖まる", 17, "orange", True); f.t(cx, 270, "伸びを押さえられるので「圧縮」" if ok else "伸びるのだから「引張」と考える", 16, "slate")
        f.t(cx, 330, "ΔT ＝ 35 − 20 ＝ 15 ℃" if ok else "ΔT ＝ 35 ℃", 20, "teald" if ok else "red", True); f.t(cx, 364, "施工時の部材の温度20 ℃との差を使う" if ok else "夏の部材の温度をそのまま使う", 16, "slate")
    F.append(f)


def f15():
    f = Fig("ond15_mondai", 350, "縮む量と、止めたときの応力度を求めてみましょう。", "α ＝ 1.0×10^{−5} /℃、E ＝ 23000 N/mm^2 とします。")
    a, b = f.panels(["（1）片方の端が自由に動くとき", "（2）両端を完全に止めたとき"], ["n", "n"])
    y = 158; X0, X1 = a.x0 + 56, a.x1 - 60; wall(f, X0, y, "l", 60); bar(f, X0, X1, y, 40, "c"); f.dim(X0, X1, y + 42, "40 m"); f.t((X0 + X1) / 2, y, "コンクリートの部材　−20 ℃", 17, "blue", True); f.t(a.cx, 240, "何 mm 縮む？", 20, "orange", True)
    X0, X1 = b.x0 + 60, b.x1 - 60; wall(f, X0, y, "l", 60); wall(f, X1, y, "r", 60); bar(f, X0, X1, y, 40, "c"); f.dim(X0, X1, y + 42, "40 m"); f.t(b.cx, y, "コンクリートの部材　−20 ℃", 17, "blue", True); f.t(b.cx, 240, "圧縮？ 引張？ 何 N/mm^2？", 20, "orange", True); F.append(f)


def f16():
    d = 1e-5 * 20 * 40000; s = 23000 * 1e-5 * 20
    f = Fig("ond16_kaitou", 402, "自由なら8 mm 縮み、完全に止めると4.6 N/mm^2 の引張が生じます。", "引張に弱いコンクリートでは、ひび割れにつながりやすい大きさです。縮みは大きく描いています。")
    a, b = f.panels(["（1）自由に縮む", "（2）止めると引張"], ["t", "r"])
    y = 146; X0, X1 = a.x0 + 56, a.x1 - 50; wall(f, X0, y, "l", 84); f.rect(X0, y - 20, X1 - X0, 40, "none", "slate", 1.6, dash="5 4"); bar(f, X0, X1 - 42, y, 40, "c"); f.t((X0 + X1) / 2 - 20, y, "−20 ℃", 18, "blue", True); f.arrow(X1, y + 36, X1 - 42, y + 36, "teal", 3.4, 11); f.t(X1 - 20, y + 58, "%.0f mm" % d, 18, "teald", True)
    f.t(a.cx, 234, "ΔL ＝ 1.0×10^{−5} × 20 × 40000", 18, "ink"); f.t(a.cx, 270, "＝ %.0f mm" % d, 22, "teald", True)
    X0, X1 = b.x0 + 60, b.x1 - 60; wall(f, X0, y, "l", 84); wall(f, X1, y, "r", 84); bar(f, X0, X1, y, 40, "c"); pull(f, X0, X1, y); xm = b.cx + 50; f.poly([(xm - 3, y - 20), (xm + 5, y - 7), (xm - 4, y + 6), (xm + 4, y + 20)], "none", "red", 2.6, closed=False); f.t(b.cx - 26, y, "−20 ℃", 18, "blue", True)
    f.leader(xm + 20, y + 44, xm + 1, y + 10, "red"); f.t(xm + 24, y + 56, "ひび割れやすい", 16, "red", True)
    f.t(b.cx, 234, "σ ＝ 23000 × 1.0×10^{−5} × 20", 18, "ink"); f.t(b.cx, 270, "＝ %.1f N/mm^2（引張）" % s, 22, "red", True); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13, f14, f15, f16): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
