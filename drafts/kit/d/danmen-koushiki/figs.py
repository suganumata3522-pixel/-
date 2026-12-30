# -*- coding: utf-8 -*-
"""断面性能の公式一覧 — 図版"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..")); sys.path.insert(0, HERE)
from kf import *
from kb import *
import sec
F = []
AX = "red"
cm4 = lambda v: f"{v / 1e4:,.0f}"
cm3 = lambda v: f"{v / 1e3:,.0f}"


def axis(f, x0, x1, y, w=2.2): f.line(x0, y, x1, y, AX, w, "10 4 2 4")


def tee(f, x, y, B, H, tw_, tf, fill=STEEL, c="navy", sw=2.2):
    """T形。(x,y)=上フランジの中心・上端"""
    f.poly([(x - B / 2, y), (x + B / 2, y), (x + B / 2, y + tf), (x + tw_ / 2, y + tf), (x + tw_ / 2, y + H), (x - tw_ / 2, y + H), (x - tw_ / 2, y + tf), (x - B / 2, y + tf)], fill, c, sw, join="miter")


def chan(f, cx, cy, H, B, tw_, tf, fill=STEEL, c="navy", sw=2.2):
    """溝形（コの字。右側が開く）"""
    x0, x1, y0, y1 = cx - B / 2, cx + B / 2, cy - H / 2, cy + H / 2
    f.poly([(x0, y0), (x1, y0), (x1, y0 + tf), (x0 + tw_, y0 + tf), (x0 + tw_, y1 - tf), (x1, y1 - tf), (x1, y1), (x0, y1)], fill, c, sw, join="miter")


def f01():
    f = Fig("dmk01_shikaku_maru", 452, "四角形と円は、幅・高さ・直径の記号に合わせて公式を選びます。", "赤い線は、断面の図心を通る横の軸です。I も Z も、この軸まわりの値です。")
    ps = f.panels(["長方形", "正方形", "円", "パイプ（円管）"], "nnnn", gap=16, size=20); cy = 152
    for i, p in enumerate(ps):
        cx = p.cx + (14 if i in (0, 1) else 0)
        if i == 0:
            f.rect(cx - 32, cy - 58, 64, 116, STEEL, "navy", 2.2); f.vdim(cx - 58, cy - 58, cy + 58, "h", side="l", ext=cx - 36, size=18); f.dim(cx - 32, cx + 32, cy + 78, "b", size=18, ext=cy + 62); axis(f, cx - 48, cx + 62, cy)
        elif i == 1:
            f.rect(cx - 46, cy - 46, 92, 92, STEEL, "navy", 2.2); f.vdim(cx - 70, cy - 46, cy + 46, "a", side="l", ext=cx - 50, size=18); f.dim(cx - 46, cx + 46, cy + 78, "a", size=18, ext=cy + 50); axis(f, cx - 60, cx + 72, cy)
        else:
            f.circle(cx, cy, 56, STEEL, "navy", 2.2)
            if i == 3: f.circle(cx, cy, 40, "white", "navy", 2.2)
            f.dim(cx - 56, cx + 56, cy + 78, "D", size=18, ext=cy + 8); axis(f, cx - 74, cx + 74, cy)
        if i == 3:
            a = math.radians(-60); q = (40 * math.cos(a), 40 * math.sin(a)); f.arrow(cx - q[0], cy - q[1], cx + q[0], cy + q[1], "slate", 1.6, 8, both=True); f.t(cx - 13, cy - 19, "d", 18, "slate")
        f.eq(p.cx, 282, [r"I=\frac{bh^3}{12}", r"I=\frac{a^4}{12}", r"I=\frac{πD^4}{64}", r"I=\frac{π(D^4-d^4)}{64}"][i], 20, "teald")
        f.eq(p.cx, 342, [r"Z=\frac{bh^2}{6}", r"Z=\frac{a^3}{6}", r"Z=\frac{πD^3}{32}", r"Z=\frac{π(D^4-d^4)}{32D}"][i], 20, "blue")
    F.append(f)


def f02():
    f = Fig("dmk02_sankaku_h", 512, "三角形は Z が2つあり、箱形とH形は大きい長方形からの引き算です。", "三角形の軸は高さの真ん中ではなく、底辺から h/3 の位置にあります。")
    a, b, c = f.panels(["三角形", "箱形（角形の管）", "H形（強軸）"], "nnn", gap=18, size=20); cy = 158
    x, t, h, w = a.cx + 6, cy - 63, 126, 104; f.poly([(x, t), (x + w / 2, t + h), (x - w / 2, t + h)], STEEL, "navy", 2.2); g = t + h * 2 / 3
    f.vdim(x - 80, t, t + h, "h", side="l", ext=x - 56, size=18); f.dim(x - w / 2, x + w / 2, t + h + 20, "b", size=18, ext=t + h + 4); axis(f, x - 66, x + 78, g); f.vdim(x + 86, g, t + h, "h/3", size=17, ext=x + 56)
    x = b.cx + 4; B, H, bb, hh = 92, 126, 64, 98; f.rect(x - B / 2, cy - H / 2, B, H, STEEL, "navy", 2.2); f.rect(x - bb / 2, cy - hh / 2, bb, hh, "white", "navy", 2)
    f.vdim(x - 78, cy - 63, cy + 63, "H", side="l", ext=x - 50, size=18); f.dim(x - 46, x + 46, cy + 83, "B", size=18, ext=cy + 67); axis(f, x - 64, x + 66, cy)
    f.vdim(x + 74, cy - 49, cy + 49, "h", ext=x + 36, size=18); f.arrow(x - 32, cy + 32, x + 32, cy + 32, "slate", 1.6, 8, both=True); f.t(x, cy + 17, "b", 18, "slate")
    x = c.cx + 2; f.hsec(x, cy, 126, 98, 12, 16); f.vdim(x - 78, cy - 63, cy + 63, "H", side="l", ext=x - 53, size=18); f.dim(x - 49, x + 49, cy + 83, "B", size=18, ext=cy + 67); axis(f, x - 64, x + 66, cy)
    f.leader(x + 34, cy + 24, x + 3, cy + 24); f.t(x + 38, cy + 24, "t_w", 18, "slate", a="l"); f.leader(x + 66, cy - 44, x + 44, cy - 55); f.t(x + 70, cy - 38, "t_f", 18, "slate", a="l")
    f.eq(a.cx, 284, r"I=\frac{bh^3}{36}", 20, "teald"); f.t(a.cx - 44, 340, "上の頂点側", 17, "blue", True); f.eq(a.cx + 62, 340, r"Z=\frac{bh^2}{24}", 20, "blue"); f.t(a.cx - 44, 394, "底辺側", 17, "blue", True); f.eq(a.cx + 62, 394, r"Z=\frac{bh^2}{12}", 20, "blue")
    f.eq(b.cx, 290, r"I=\frac{BH^3-bh^3}{12}", 20, "teald"); f.eq(b.cx, 360, r"Z=\frac{BH^3-bh^3}{6H}", 20, "blue")
    f.eq(c.cx, 290, r"I=\frac{BH^3-(B-t_w)(H-2t_f)^3}{12}", 20, "teald"); f.eq(c.cx, 360, r"Z=I÷\frac{H}{2}", 20, "blue")
    F.append(f)


def f03():
    f = Fig("dmk03_muki", 404, "同じ角材でも、縦に使うと横に使うときの4倍の I になります。", "計算に使う軸は、曲がる向きに直角な軸です。h には、曲がる向きの寸法を入れます。")
    for p, (b, h), nm in zip(f.panels(["縦に使う（b＝100、h＝200）", "横に使う（b＝200、h＝100）"], ["t", "n"]), ((100, 200), (200, 100)), "tb"):
        s = 0.72; cx, cy = p.x0 + 138, 192; W2, H2 = b * s / 2, h * s / 2
        f.load(cx, cy - H2, 34, None); f.t(cx + 14, cy - H2 - 26, "荷重", 17, "orange", True, a="l"); f.rect(cx - W2, cy - H2, 2 * W2, 2 * H2, WOOD, "#8a6a3a", 2.2); axis(f, cx - W2 - 24, cx + W2 + 30, cy)
        f.vdim(cx - W2 - 34, cy - H2, cy + H2, "h", side="l", ext=cx - W2 - 5, size=18); f.dim(cx - W2, cx + W2, cy + H2 + 22, "b", size=18, ext=cy + H2 + 5)
        A, I, Z = sec.rect(b, h); x = p.x0 + 340
        f.t(x, 132, "I ＝ " + cm4(I) + " cm^4", 21, "teald" if h == 200 else "navy", True); f.t(x, 164, "Z ＝ " + cm3(Z) + " cm^3", 21, "teald" if h == 200 else "navy", True)
        f.t(x, 222, "赤い線：計算に使う軸", 15.5, "red"); f.arrow(x - 66, 246, x - 66, 284, "slate", 2.6, 9, both=True); f.t(x - 52, 265, "曲がる向き（上下）", 15.5, "slate", a="l")
    F.append(f)


def f04():
    f = Fig("dmk04_takasa200", 470, "パイプは、円の約19％の断面積で、約34％の I を持ちます。", "棒の長さは、円を100％としたときの割合です。数字は A が cm²、I が cm⁴ です。")
    ps = f.panels(["長方形 100×200", "円 φ200", "パイプ φ200（厚さ10）", "三角形 底辺100"], ["n", "n", "t", "n"], gap=16, size=18); s, cy = 0.6, 150
    dat = [sec.rect(100, 200), sec.circ(200), sec.pipe(200, 180), sec.tri(100, 200)]; A0, I0 = dat[1][:2]; base = 346; H = 82
    for i, p in enumerate(ps):
        x, r = p.cx, 100 * s
        if i == 0: f.rect(x - 30, cy - r, 60, 2 * r, STEEL, "navy", 2.2)
        elif i == 3: f.poly([(x, cy - r), (x + 30, cy + r), (x - 30, cy + r)], STEEL, "navy", 2.2)
        else:
            f.circle(x, cy, r, STEEL, "navy", 2.2)
            if i == 2: f.circle(x, cy, 90 * s, "white", "navy", 2)
        axis(f, x - 74, x + 74, cy + r / 3 if i == 3 else cy)
        if i == 0: f.vdim(x - 86, cy - r, cy + r, "", ext=x - 34)
        for k, (v, v0, col, lab) in enumerate(((dat[i][0] / 100, A0 / 100, "#9fb1c2", "A"), (dat[i][1] / 1e4, I0 / 1e4, TEAL, "I"))):
            bx = x - 58 + k * 64; q = v / v0; f.rect(bx, base - H * q, 52, H * q, col); f.t(bx + 26, base - H * q - 13, f"{q * 100:.0f}％", 16, "slate" if k == 0 else "teald", True)
            f.t(bx + 26, base + 16, f"{lab} {v:,.0f}" if not (i == 2 and k == 0) else f"{lab} {v:.1f}", 15.5, "slate" if k == 0 else "teald")
        f.line(x - 70, base, x + 70, base, "slate", 1.6)
    F.append(f)


def f05():
    f = Fig("dmk05_obi", 432, "軸から遠い帯ほど、I に大きく効きます。", "高さを10等分すると、いちばん上と下の2枚だけで、全体の約49％を受け持ちます。")
    a, b = f.panels(["薄い帯に切り、軸からの距離を測る", "10等分した帯が I を受け持つ割合"], ["n", "t"]); y0, y1 = 82, 312; hh = (y1 - y0) / 10; cy = (y0 + y1) / 2 
    x0, x1 = a.x0 + 92, a.x0 + 222; f.rect(x0, y0, x1 - x0, y1 - y0, STEEL, "navy", 2.2); yb = 124
    f.rect(x0, yb, x1 - x0, 14, "orange"); axis(f, x0 - 26, x1 + 74, cy); f.vdim(x0 - 40, y0, y1, "h", side="l", ext=x0 - 5, size=18); f.dim(x0, x1, y1 + 20, "b", size=18, ext=y1 + 5)
    f.vdim(x1 + 24, yb + 7, cy, "距離 y", size=17, ext=x1 + 5); f.t(x1 + 24, 108, "帯の面積 b × dy", 17, "orange", True, "l"); f.leader(x1 + 20, 114, x1 - 12, yb + 7, "orange")
    f.t(x1 + 24, 238, "帯1枚ぶんの I", 16, "slate", a="l"); f.t(x1 + 24, 266, "b × dy × y^2", 20, "teald", True, "l")
    sh = [((0.5 - 0.1 * k)**3 - (0.4 - 0.1 * k)**3) / 0.25 for k in range(5)]; sh = sh + sh[::-1]; X = b.x0 + 126
    f.rect(b.x0 + 30, y0, 76, y1 - y0, STEEL, "navy", 2.2)
    for k, q in enumerate(sh):
        y = y0 + k * hh; f.rect(X, y + 2, q * 960, hh - 4, "teal" if k in (0, 9) else "#8fc7bf"); f.t(X + q * 960 + 9, y + hh / 2, f"{q * 100:.1f}％", 15.5, "teald" if k in (0, 9) else "slate", k in (0, 9), "l")
        if k: f.line(b.x0 + 30, y, b.x0 + 106, y, "navy", 1.1)
    axis(f, b.x0 + 14, b.x0 + 336, cy); f.t(b.x0 + 344, cy, "軸", 16, "red", True, "l"); F.append(f)


def f06():
    f = Fig("dmk06_sankaku_z", 420, "三角形は軸から縁までの距離が上下で違うため、Z も2つあります。", "距離が2倍ある上の頂点側は、Z が半分になり、曲げ応力度は2倍になります。")
    a, b, c = f.panels(["軸から縁までの距離", "曲げ応力度の分布", "Z を求める"], ["n", "n", "t"], [1.05, 0.85, 1.2]); t, h = 98, 200; g = t + h * 2 / 3; x = a.cx - 14
    f.poly([(x, t), (x + 62, t + h), (x - 62, t + h)], STEEL, "navy", 2.2); axis(f, x - 74, x + 88, g); f.circle(x, g, 4.5, "red", None); f.t(x - 80, g - 16, "図心", 16, "red", True)
    f.vdim(x + 80, t, g, "2h/3", ext=x + 6, size=18); f.vdim(x + 80, g, t + h, "h/3", ext=x + 66, size=18); f.dim(x - 62, x + 62, t + h + 18, "b", size=18, ext=t + h + 4)
    X = b.cx + 14; u = 42; f.poly([(X, g), (X, t), (X - 2 * u, t)], F_N, "purple", 2.2); f.poly([(X, g), (X, t + h), (X + u, t + h)], F_T, "teal", 2.2); f.line(X, t, X, t + h, "navy", 3); axis(f, X - 92, X + 66, g)
    f.t(X + 12, 130, "圧縮", 17, "purple", True, "l"); f.t(X - 12, t + h - 18, "引張", 17, "teald", True, "r")
    f.t(b.cx, t + h + 24, "下側が引張になる曲げ", 15, "slate", maxw=b.w - 6)
    f.t(c.cx, 100, "上の頂点側", 17, "purple", True); f.eq(c.cx, 146, r"Z=\frac{bh^3}{36}÷\frac{2h}{3}=\frac{bh^2}{24}", 20, "navy"); f.line(c.x0 + 30, 200, c.x1 - 10, 200, "line", 1.6)
    f.t(c.cx, 228, "底辺側", 17, "teald", True); f.eq(c.cx, 274, r"Z=\frac{bh^3}{36}÷\frac{h}{3}=\frac{bh^2}{12}", 20, "navy"); F.append(f)


def f07():
    f = Fig("dmk07_hikizan", 412, "H形も溝形も、大きい長方形から抜けた部分を引いて I を求めます。", "抜けた部分の幅は合計で B−t_w、高さは H−2t_f。H形と溝形で同じ式になります。")
    cy, H, B, tw_, tf = 156, 132, 104, 14, 16; a, b, c = f.panels(["大きい長方形", "抜けた部分", "H形・溝形（コの字）"], ["n", "o", "t"], [0.8, 1.25, 1.35], gap=36)
    for x, s in ((a.x1 + 18, "−"), (b.x1 + 18, "＝")): f.rect(x - 15, cy - 20, 30, 40, "white"); f.t(x, cy, s, 32, "navy", True)
    x = a.cx + 10; f.rect(x - B / 2, cy - H / 2, B, H, STEEL, "navy", 2.2); axis(f, x - B / 2 - 14, x + B / 2 + 14, cy); f.vdim(x - B / 2 - 20, cy - H / 2, cy + H / 2, "H", side="l", size=18, ext=x - B / 2 - 4); f.dim(x - B / 2, x + B / 2, cy + H / 2 + 20, "B", size=18, ext=cy + H / 2 + 4)
    h2, w2 = H - 2 * tf, (B - tw_) / 2
    for x, kind in ((b.cx - 62, "H"), (b.cx + 82, "C")):
        f.rect(x - B / 2, cy - H / 2, B, H, "none", "#9fb1c2", 1.8, dash="6 5"); xs = [(x - B / 2, w2), (x + tw_ / 2, w2)] if kind == "H" else [(x - B / 2 + tw_, B - tw_)]
        for u, w in xs: f.rect(u, cy - h2 / 2, w, h2, "#fbe3d2", "orange", 2.2)
        axis(f, x - B / 2 - 10, x + B / 2 + 10, cy); f.t(x, cy + H / 2 + 20, "H形の場合" if kind == "H" else "溝形の場合", 16, "slate")
    f.hsec(c.cx - 72, cy, H, B, tw_, tf); chan(f, c.cx + 72, cy, H, B, tw_, tf); axis(f, c.cx - 72 - 62, c.cx - 72 + 62, cy); axis(f, c.cx + 72 - 62, c.cx + 72 + 62, cy); f.t(c.cx - 72, cy + H / 2 + 20, "H形", 16, "slate"); f.t(c.cx + 72, cy + H / 2 + 20, "溝形", 16, "slate")
    f.eq(a.cx, 288, r"\frac{BH^3}{12}", 21, "navy"); f.eq(b.cx, 288, r"\frac{(B-t_w)(H-2t_f)^3}{12}", 21, "orange"); f.eq(c.cx, 288, r"I=\frac{BH^3-(B-t_w)(H-2t_f)^3}{12}", 20, "teald")
    F.append(f)


def f08():
    f = Fig("dmk08_z_hikizan", 452, "I は引き算できますが、Z は引けません。引いた I を H/2 で割ります。", "図心を通る軸の位置がそろっているので、I は引けます。")
    I1, I2 = sec.rect(200, 300)[1], sec.rect(160, 260)[1]; Z1, Z2 = sec.rect(200, 300)[2], sec.rect(160, 260)[2]; Zb = sec.boxs(200, 300, 160, 260)[2]
    a, b, c = f.panels(["軸から縁までの距離", "Z どうしを引く", "I を引いて割る"], ["n", "r", "t"], [1.2, 0.95, 0.95]); s = 0.68; cx, cy = a.x0 + 164, 200
    f.rect(cx - 100 * s, cy - 150 * s, 200 * s, 300 * s, STEEL, "navy", 2.2); f.rect(cx - 80 * s, cy - 130 * s, 160 * s, 260 * s, "white", "navy", 2); axis(f, cx - 86, cx + 116, cy)
    f.vdim(cx + 104, cy - 150 * s, cy, "150", ext=cx + 100 * s + 4, size=17); f.vdim(cx + 4, cy - 130 * s, cy, "130", size=17); f.vdim(cx - 100 * s - 24, cy - 150 * s, cy + 150 * s, "300", side="l", size=17, ext=cx - 100 * s - 4); f.dim(cx - 100 * s, cx + 100 * s, cy + 150 * s + 20, "200", size=17, ext=cy + 150 * s + 4); f.t(cx, cy + 40, "厚さ 20", 16, "slate")
    f.t(cx, 344, "単位は mm", 15, "slate")
    f.t(b.cx, 102, "外側の Z ＝ " + cm3(Z1), 17.5, "navy"); f.t(b.cx, 134, "内側の Z ＝ " + cm3(Z2), 17.5, "navy"); f.t(b.cx, 186, f"{cm3(Z1)} − {cm3(Z2)}", 19, "navy", True); f.t(b.cx, 222, "＝ " + cm3(Z1 - Z2) + " cm^3", 21, "red", True); f.cross(b.cx, 264, 13)
    f.lines(b.cx, 308, ["縁までの距離が 130 と", "150 でそろわない。"], 15.5, "red")
    f.t(c.cx, 102, "外側の I ＝ " + cm4(I1), 17.5, "navy"); f.t(c.cx, 134, "内側の I ＝ " + cm4(I2), 17.5, "navy"); f.t(c.cx, 186, f"{cm4(I1 - I2)} ÷ 15", 19, "navy", True); f.t(c.cx, 222, "＝ " + cm3(Zb) + " cm^3", 21, "teald", True); f.check(c.cx, 264, 13)
    f.lines(c.cx, 308, ["I は同じ軸からの距離で", "測るので、引ける。"], 15.5, "teald"); F.append(f)


def f09():
    f = Fig("dmk09_45do", 430, "正方形を45度回すと、I は同じでも Z は約0.71倍に減ります。", "断面は同じでも、軸から縁までの距離が約1.41倍に伸びるためです。")
    s = 1.24; cy = 190; I = sec.rect(100, 100)[1]
    for p, r, ton in zip(f.panels(["そのまま使う", "45度回して使う"], ["t", "r"]), (0, 1), "tr"):
        cx = p.x0 + 128; e = 50 * (2**0.5 if r else 1); k = e * s
        f.poly([(cx, cy - k), (cx + k, cy), (cx, cy + k), (cx - k, cy)] if r else [(cx - k, cy - k), (cx + k, cy - k), (cx + k, cy + k), (cx - k, cy + k)], STEEL, "navy", 2.2, join="miter"); axis(f, cx - 104, cx + 124, cy)
        f.vdim(cx + 104, cy - k, cy, "50 mm" if not r else "約71 mm", ext=cx + 5 if r else cx + k + 4, size=17, c="slate" if not r else "red"); f.t(cx, cy + 116, "一辺 100 mm", 16.5, "slate")
        x = p.x0 + 374; f.t(x, 126, "I ＝ " + cm4(I) + " cm^4", 19, "navy", True); f.t(x, 254, "Z ＝ " + cm3(I / e) + " cm^3", 21, "teald" if not r else "red", True)
        f.t(x, 226, f"{cm4(I)} ÷ " + ("5" if not r else "7.07"), 16.5, "slate"); f.t(x, 98, "同じ", 15.5, "slate")
    F.append(f)


def f10():
    f = Fig("dmk10_tani", 420, "1 cm^4 は 10,000 mm^4、1 cm^3 は 1,000 mm^3 です。", "1 cm ＝ 10 mm なので、cm の右肩の数だけ 10 を掛けます。", )
    ps = f.panels(["長さ", "面積 A", "断面係数 Z", "断面二次モーメント I"], ["n", "n", "t", "t"], [0.9, 0.9, 1.0, 1.35], gap=16, size=19); cy = 168
    p = ps[0]; ruler(f, p.cx - 60, cy - 14, 120, 1, ["0", "10"], h=34, sub=10); f.t(p.cx, cy + 44, "目盛りは 1 mm", 15, "slate")
    p = ps[1]; s = 100; x, y = p.cx - s / 2, cy - s / 2; f.rect(x, y, s, s, F_Q, "navy", 2.2)
    for k in range(1, 10): f.line(x + k * s / 10, y, x + k * s / 10, y + s, "#8fb3d1", 1); f.line(x, y + k * s / 10, x + s, y + k * s / 10, "#8fb3d1", 1)
    f.t(p.cx, cy + 72, "1 mm 角が100個", 15, "slate")

    def cube(x, y, s, n=10):
        d = s * 0.42; box(f, x, y, s, s, d, F_T, "teal", 2.0); q = math.radians(38); dx, dy = d * math.cos(q), d * math.sin(q)
        if n:
            for k in range(1, n): u = k * s / n; e = k / n; f.line(x + u, y - s, x + u, y, "#9ccfc6", 1); f.line(x, y - u, x + s, y - u, "#9ccfc6", 1); f.line(x + u, y - s, x + u + dx, y - s - dy, "#9ccfc6", 1); f.line(x + dx * e, y - s - dy * e, x + s + dx * e, y - s - dy * e, "#9ccfc6", 1); f.line(x + s, y - u, x + s + dx, y - u - dy, "#9ccfc6", 1); f.line(x + s + dx * e, y - dy * e, x + s + dx * e, y - s - dy * e, "#9ccfc6", 1)
    p = ps[2]; cube(p.cx - 56, cy + 52, 84); f.t(p.cx, cy + 72, "1 mm 角の立方体が1,000個ぶん", 14.5, "slate", maxw=p.w)
    p = ps[3]
    for r in range(2):
        for k in range(5): cube(p.x0 + 14 + k * 52, cy - 4 + r * 54, 30, 0)
    f.t(p.cx, cy + 72, "その数の、さらに10倍", 15, "slate")
    for p, u, v in zip(ps, ("1 cm", "1 cm^2", "1 cm^3", "1 cm^4"), ("10 mm", "100 mm^2", "1,000 mm^3", "10,000 mm^4")): f.t(p.cx, 278, u + " ＝", 18, "navy", True); f.t(p.cx, 308, v, 20, "teald" if p in ps[2:] else "navy", True)
    F.append(f)


def f11():
    f = Fig("dmk11_t_l", 402, "T形とL形は、図心が高さの真ん中にないため、先に図心を求めます。", "T形は幅160・高さ200、L形は幅160・高さ160で、厚さはどれも40（単位 mm）です。")
    a, b = f.panels(["T形（高さ200 mm）", "L形（高さ160 mm）"], ["n", "n"]); s = 1.05; y0 = 88
    _, g, _ = sec.built([(160, 40, 180), (40, 160, 80)]); cx = a.cx - 40; tee(f, cx, y0, 160 * s, 200 * s, 40 * s, 40 * s); yg, ym = y0 + (200 - g) * s, y0 + 100 * s
    f.line(cx - 100, ym, cx + 100, ym, "slate", 1.8, "5 5"); axis(f, cx - 100, cx + 100, yg); f.circle(cx, yg, 5, "red", None); f.t(cx + 108, yg, "図心を通る軸", 16, "red", True, "l"); f.t(cx + 108, ym, "高さの真ん中", 16, "slate", a="l"); f.vdim(cx - 108, yg, y0 + 200 * s, f"{g:.0f}", side="l", size=17, ext=cx - 96)
    _, g, _ = sec.built([(40, 160, 80), (120, 40, 20)]); h, k = 160 * s, 40 * s; x0, yt = b.cx - 134, y0 + 24; f.poly([(x0, yt), (x0 + k, yt), (x0 + k, yt + h - k), (x0 + h, yt + h - k), (x0 + h, yt + h), (x0, yt + h)], STEEL, "navy", 2.2, join="miter"); yg, ym = yt + h - g * s, yt + h / 2
    f.line(x0 - 16, ym, x0 + h + 14, ym, "slate", 1.8, "5 5"); axis(f, x0 - 16, x0 + h + 14, yg); f.circle(x0 + g * s, yg, 5, "red", None); f.t(x0 + h + 20, yg, "図心を通る軸", 16, "red", True, "l"); f.t(x0 + h + 20, ym, "高さの真ん中", 16, "slate", a="l"); f.vdim(x0 - 24, yg, yt + h, f"約{g:.0f}", side="l", size=17, ext=x0 - 12)
    F.append(f)


def f12():
    f = Fig("dmk12_machigai", 470, "代入の前に、向き・引き算の相手・直径の3つを確かめます。", None, "o")
    ps = f.panels(["b と h を逆にする", "Z どうしを引く", "半径を D に入れる"], "nnn", gap=20, size=20); m = 238
    for p in ps: f.line(p.x0 + 6, m, p.x1 - 6, m, "line", 1.6); f.t(p.x0 + 26, 84, "誤", 19, "red", True); f.t(p.x0 + 26, m + 26, "正", 19, "teald", True); f.cross(p.x0 + 26, 116, 10); f.check(p.x0 + 26, m + 58, 10)
    p = ps[0]
    for y, ok in ((144, 0), (322, 1)):
        x = p.x0 + 108; f.rect(x - 24, y - 48, 48, 96, WOOD, "#8a6a3a", 2.2); axis(f, x - 34, x + 34, y); f.t(x, y + 63, "h" if not ok else "b", 17, "red" if not ok else "teald", True); f.t(x + 46, y, "b" if not ok else "h", 17, "red" if not ok else "teald", True)
        f.t(p.x0 + 226, y - 14, "I ＝ " + cm4(sec.rect(*((200, 100) if not ok else (100, 200)))[1]), 18, "red" if not ok else "teald", True); f.t(p.x0 + 226, y + 14, "cm^4", 17, "slate")
    p = ps[1]
    for y, ok in ((144, 0), (322, 1)):
        c = "teald" if ok else "red"; x = p.x0 + 92; u = "I" if ok else "Z"
        f.rect(x - 28, y - 42, 56, 84, STEEL, "navy", 2.2); f.line(x + 41, y, x + 61, y, "navy", 5); f.rect(x + 72, y - 36, 44, 72, "#fbe3d2", "orange", 2.2); f.t(x, y + 58, u, 17, c, True); f.t(x + 94, y + 58, u, 17, c, True)
        f.t(p.x0 + 252, y - 12, "÷ H/2" if ok else "のまま", 17, c, True); f.t(p.x0 + 252, y + 14, "が Z" if ok else "引く", 17, c, True)
    p = ps[2]
    for y, ok in ((144, 0), (322, 1)):
        c = "teald" if ok else "red"; x = p.x0 + 116; f.circle(x, y, 48, STEEL, "navy", 2.2); axis(f, x - 60, x + 60, y); f.circle(x, y, 3.5, "navy", None)
        yy = y + 18; f.arrow(x if not ok else x - 44, yy, x + 44, yy, c, 2.4, 9, both=True); f.t(x + (22 if not ok else 0), yy + 14, "D", 16, c, True)
        f.t(p.x0 + 238, y - 14, "I は正しい" if ok else "I は正解の", 16.5, c, True); f.t(p.x0 + 238, y + 14, "値になる" if ok else "1/16", 16.5 if ok else 20, c, True)
    F.append(f)


def f13():
    f = Fig("dmk13_mondai", 330); a, b = f.panels(["（1）丸鋼：I と Z は？", "（2）長方形：I と Z は？"], "oo", bottom=330); s = 0.62; cy = 176
    f.circle(a.cx, cy, 50 * 1.3, STEEL, "navy", 2.2); axis(f, a.cx - 92, a.cx + 92, cy); f.dim(a.cx - 65, a.cx + 65, 274, "直径 100 mm", ext=cy + 6)
    f.rect(b.cx - 75 * s, cy - 150 * s, 150 * s, 300 * s, STEEL, "navy", 2.2); axis(f, b.cx - 76, b.cx + 76, cy); f.vdim(b.cx + 92, cy - 150 * s, cy + 150 * s, "300 mm", ext=b.cx + 52); f.dim(b.cx - 75 * s, b.cx + 75 * s, 290, "150 mm", ext=274)
    F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
