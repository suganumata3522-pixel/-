# -*- coding: utf-8 -*-
"""曲げ応力度 — 図版（応力度の分布はすべて計算値から描く）"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from kb import *
from mech import Beam
S = [(0, "pin"), (6, "roller")]; F = []
P_F, T_F = "#e6def2", "#d8efe9"                      # 圧縮＝紫、引張＝緑
U = "N/mm^{2}"
I_ = lambda b, h: b * h**3 / 12
Z_ = lambda b, h: b * h**2 / 6


def dist(f, x, yn, ht, hb, w, n=4, axis=True, aw=2.6, hi=0):
    """曲げ応力度の分布。x=切り口の線、yn=中立軸の y、ht/hb=中立軸から上・下の縁まで(px)、w=下縁の応力度(px)。上は同じ傾きで決まる。hi=青く目立たせる引張側の矢印の番号"""
    wt = w * ht / hb
    f.poly([(x, yn), (x, yn - ht), (x - wt, yn - ht)], P_F, "purple", 2); f.poly([(x, yn), (x, yn + hb), (x + w, yn + hb)], T_F, "teal", 2)
    for i in range(1, n + 1):
        for s, H, W0, c in ((-1, ht, wt, "purple"), (1, hb, w, "teal")):
            L = W0 * i / n
            on = s > 0 and i == hi
            if L > 14: f.arrow(x, yn + s * H * i / n, x + s * L, yn + s * H * i / n, "blue" if on else c, 4.6 if on else aw, 13 if on else 9)
    if axis: f.line(x, yn - ht, x, yn + hb, "navy", 3.2)
    return wt


def na(f, x1, x2, y, label=None, side="r"):
    f.line(x1, y, x2, y, "red", 1.8, "7 5")
    if label: f.t(x2 + 8 if side == "r" else x1 - 8, y, label, 16, "red", a="l" if side == "r" else "r")


def hd(f, x1, x2, y, ext):
    """文字なしの寸法線（途中を切らない）"""
    for x in (x1, x2): f.line(x, ext, x, y + (5 if y > ext else -5), "slate", 1.1, op=0.7)
    f.arrow(x1, y, x2, y, "slate", 1.6, 8, both=True)


def f01():
    f = Fig("mgo01_toha", 420, "M は断面全体で曲げに抵抗するはたらき、σ は 1 mm^{2} あたりの力です。", "ます目の色が濃いほど、1 mm^{2} あたりの力が大きいことを表します。")
    a, b = f.panels(["曲げモーメント M（断面全体）", "曲げ応力度 σ（1 mm^{2} あたり）"], ["n", "t"])
    x0, x1, y = a.x0 + 60, a.x0 + 290, 190
    f.udl(x0, x1, y - 22, 28, "荷重"); f.rect(x0, y - 22, x1 - x0, 44, WOOD, "#8a6a3a", 2.2); f.react(x0 + 8, y + 22, "反力", 34)
    f.line(x1, y - 40, x1, y + 40, "red", 2.4, "6 4"); f.moment(x1 + 48, y, 26, cw=False, c="red"); f.t(x1 + 98, y, "M", 21, "red", True)
    f.t(x1 + 4, y + 58, "切り口", 16.5, "red", True); f.t(a.cx, 96, "梁の左半分を取り出した図", 15.5, "slate"); f.t(a.cx, 292, "断面全体で曲げに抵抗するはたらき", 17, "navy", True); f.t(a.cx, 318, "単位は kN・m", 16.5, "slate")
    # ます目：中立軸からの距離に比例した濃さ
    cx, yc, bw, hh, n, m = b.x0 + 170, 178, 96, 192, 12, 6; s = hh / n; mix = lambda c, k: "#" + "".join("%02x" % round(255 + (int(c[i:i + 2], 16) - 255) * k) for i in (1, 3, 5))
    for r in range(n):
        yy = (r + 0.5 - n / 2) / (n / 2)
        for q in range(m): f.rect(cx - bw / 2 + q * s, yc - hh / 2 + r * s, s, s, mix(PURPLE if yy < 0 else TEAL, abs(yy) * 0.8), "#9fb0c0", 0.8)
    f.rect(cx - bw / 2, yc - hh / 2, bw, hh, "none", "navy", 2.4); na(f, cx - bw / 2 - 14, cx + bw / 2 + 14, yc); f.t(cx - bw / 2 - 20, yc, "中立軸", 16, "red", a="r")
    f.t(cx - bw / 2 - 14, yc - 80, "圧縮", 17, "purple", True, "r"); f.t(cx - bw / 2 - 14, yc + 80, "引張", 17, "teald", True, "r")
    f.rect(cx + bw / 2 - s, yc + hh / 2 - s, s, s, "none", "orange", 3.4); f.leader(cx + bw / 2 + 46, yc + 62, cx + bw / 2 - 2, yc + hh / 2 - s / 2, "orange")
    f.t(cx + bw / 2 + 50, yc + 26, "ます目1つ（1 mm^{2}）", 16.5, "orange", True, "l"); f.t(cx + bw / 2 + 50, yc + 50, "が受け持つ力 ＝ σ", 16.5, "orange", True, "l"); f.t(b.cx, 296, "ます目は実際より大きく描いています", 15.5, "slate"); f.t(b.cx, 320, "単位は " + U, 16.5, "slate"); F.append(f)


def f02():
    f = Fig("mgo02_bunpu", 452, "縁に近いほど大きく、中立軸では 0。最大になるのは上下の縁です。", "上下対称の断面で、軸力がないときの分布です。下側が引っ張られる向きに曲げています。")
    a, b = f.panels(["線を引いたスポンジを曲げると", "切り口の曲げ応力度の分布"], ["n", "t"])
    R, h, th = 330, 92, 0.47; cx = a.cx; yn = 196; oy = yn - R; Pt = lambda r, t: (cx + r * math.sin(t), oy + r * math.cos(t)); N = 30; ts = [-th + 2 * th * i / N for i in range(N + 1)]
    f.poly([Pt(R - h / 2, t) for t in ts] + [Pt(R + h / 2, t) for t in reversed(ts)], "#fbf0c4", "#a88a2a", 2.4)
    for i in range(9): t = -th + 2 * th * i / 8; f.line(*Pt(R - h / 2, t), *Pt(R + h / 2, t), "slate", 1.6)
    f.curve([Pt(R, t) for t in ts], "red", 2, "7 5"); f.curve([Pt(R - h / 2, t) for t in ts], "purple", 4.6); f.curve([Pt(R + h / 2, t) for t in ts], "teal", 4.6)
    f.t(cx, yn - h / 2 - 44, "上：縮む（圧縮）", 18, "purple", True); f.t(cx, yn + h / 2 + 22, "下：伸びる（引張）", 18, "teald", True)
    f.moment(a.x0 + 32, 158, 21, True, c="orange"); f.moment(a.x1 - 32, 158, 21, False, c="orange")
    f.t(cx, 304, "赤い点線：長さが変わらない所（中立軸）", 16, "red"); f.t(cx, 332, "線の間隔は、上で狭く、下で広くなる", 16, "slate")
    x, yn, H = b.x0 + 210, 206, 180; dist(f, x, yn, H / 2, H / 2, 104); na(f, x - 118, x + 118, yn); f.t(x + 126, yn, "中立軸：σ ＝ 0", 16, "red", a="l")
    f.t(x + 12, yn - 46, "圧縮", 18, "purple", True, "l"); f.t(x - 12, yn + 46, "引張", 18, "teald", True, "r")
    f.leader(x + 130, yn - 62, x + 2, yn - H / 2, "slate"); f.t(x + 134, yn - 62, "最外縁", 17, "navy", True, "l"); f.leader(x - 62, yn + H / 2 + 20, x - 2, yn + H / 2, "slate"); f.t(x - 66, yn + H / 2 + 20, "最外縁", 17, "navy", True, "r")
    hd(f, x - 104, x, yn - H / 2 - 20, yn - H / 2 - 4); f.t(x - 52, yn - H / 2 - 40, "縁応力度", 16.5, "purple", True); hd(f, x, x + 104, yn + H / 2 + 20, yn + H / 2 + 4); f.t(x + 52, yn + H / 2 + 38, "縁応力度", 16.5, "teald", True); F.append(f)


def f03():
    f = Fig("mgo03_koushiki", 448, "好きな高さなら σ ＝ M・y ÷ I、縁の最大値なら σ ＝ M ÷ Z です。", "y は中立軸からの距離。縁では y ＝ h/2 なので、I ÷ (h/2) を Z とまとめます。")
    a, b, c = f.panels(["断面", "曲げ応力度 σ の分布", "式にすると"], ["n", "n", "t"], [0.86, 1.1, 1.05]); yc, H, B = 208, 200, 96; yy = 0.6; yk = yc + H / 2 * yy
    cx = a.cx + 8; f.rect(cx - B / 2, yc - H / 2, B, H, WOOD, "#8a6a3a", 2.2); f.line(cx - B / 2, yk, cx + B / 2, yk, "blue", 2.6); f.line(cx - B / 2 - 12, yc, b.x1 - 6, yc, "red", 1.8, "7 5"); f.t(cx, yc - 16, "中立軸", 16, "red")
    f.vdim(cx - B / 2 - 24, yc - H / 2, yc + H / 2, "h", side="l", size=18, ext=cx - B / 2 - 4); f.vdim(cx + B / 2 + 18, yc, yk, "y", "blue", 19, ext=cx + B / 2 + 3); f.dim(cx - B / 2, cx + B / 2, yc + H / 2 + 22, "b", ext=yc + H / 2 + 4, size=18)
    x = b.cx - 14; w = 92; dist(f, x, yc, H / 2, H / 2, w, 5, hi=3); f.t(x + w * yy + 14, yk - 4, "σ", 19, "blue", True, "l")
    f.t(x + 10, yc - H / 2 + 12, "圧縮", 17, "purple", True, "l"); f.t(x - 10, yc + H / 2 - 12, "引張", 17, "teald", True, "r"); hd(f, x, x + w, yc + H / 2 + 20, yc + H / 2 + 4); f.t(x + w / 2, yc + H / 2 + 42, "σ_{max}", 18, "teald", True)
    f.t(c.cx, 92, "中立軸から y の高さ", 17, "blue", True); f.eq(c.cx, 136, r"\sigma = \frac{M \times y}{I}", 22, "blue"); f.line(c.x0 + 20, 180, c.x1 - 20, 180, "line", 1.4)
    f.t(c.cx, 204, "縁（y ＝ h/2）", 17, "teald", True); f.eq(c.cx, 246, r"Z = \frac{I}{h/2}", 20); f.eq(c.cx, 304, r"\sigma_{max} = \frac{M}{Z}", 23, "teal"); F.append(f)


def f04():
    f = Fig("mgo04_naze", 430, "伸び縮みが距離に比例するので、応力度も距離に比例し、圧縮と引張の組が M をつくります。", "③の C は圧縮の合計、T は引張の合計。長方形断面なら、2つの力の間隔は 2h/3 です。")
    a, b, c = f.panels(["① 断面は平らなまま傾く", "② 応力度も距離に比例する", "③ C と T が M をつくる"], ["n", "n", "t"], gap=18, size=19); yc, H = 200, 164
    x0, x1 = a.cx - 58, a.cx + 58; d = 26; f.rect(x0, yc - H / 2, x1 - x0, H, "none", "#9fb0c0", 1.8, dash="6 5"); f.poly([(x0 + d, yc - H / 2), (x1 - d, yc - H / 2), (x1 + d, yc + H / 2), (x0 - d, yc + H / 2)], "#fbf0c4", "#a88a2a", 2.4, op=0.85); f.line(x0 - 30, yc, x1 + 30, yc, "red", 1.8, "7 5")
    f.rect(x0, yc - H / 2, x1 - x0, H, "none", "#7f93a6", 1.6, dash="6 5")
    for k in (0.5, 1): f.arrow(x1, yc + H / 2 * k, x1 + d * k + 3, yc + H / 2 * k, "teal", 3, 8); f.arrow(x0, yc + H / 2 * k, x0 - d * k - 3, yc + H / 2 * k, "teal", 3, 8); f.arrow(x1, yc - H / 2 * k, x1 - d * k - 3, yc - H / 2 * k, "purple", 3, 8); f.arrow(x0, yc - H / 2 * k, x0 + d * k + 3, yc - H / 2 * k, "purple", 3, 8)
    f.t(a.cx, 100, "縮む", 17, "purple", True); f.t(a.cx, 302, "伸びる", 17, "teald", True); f.t(a.cx, 328, "中立軸から2倍離れると、伸びも2倍", 15.5, "slate", maxw=a.w - 6)
    x = b.cx; dist(f, x, yc, H / 2, H / 2, 86); na(f, x - 104, x + 104, yc); f.t(x + 12, yc - H / 2 + 10, "圧縮", 17, "purple", True, "l"); f.t(x - 12, yc + H / 2 - 10, "引張", 17, "teald", True, "r"); f.t(b.cx, 302, "応力度 ＝ E × ひずみ度", 17, "navy", True); f.t(b.cx, 328, "E は材料の変形しにくさ", 15.5, "slate")
    x = c.cx - 34; dist(f, x, yc, H / 2, H / 2, 66, n=0); L = 78
    f.arrow(x + L + 6, yc - H / 3, x + 5, yc - H / 3, "purple", 6, 15); f.arrow(x, yc + H / 3, x + L + 6, yc + H / 3, "teal", 6, 15); f.t(x + 40, yc - H / 3 - 22, "C", 20, "purple", True); f.t(x + 62, yc + H / 3 - 22, "T", 20, "teald", True)
    f.vdim(x + L + 20, yc - H / 3, yc + H / 3, "2h/3", size=17); f.t(c.cx, 302, "M ＝ C × 2h/3", 18, "red", True); f.t(c.cx, 328, "C と T は同じ大きさで逆向き", 15.5, "slate"); F.append(f)


def f05():
    f = Fig("mgo05_tani", 398, "M を N・mm、Z を mm^{3} にそろえて割ると、答えは N/mm^{2} です。", "早わざの1000は、1,000,000 ÷ 1,000 の答えです。")
    a, b, c = f.panels(["M：kN・m → N・mm", "Z：cm^{3} → mm^{3}", "早わざ"], ["n", "n", "t"], [1, 1, 1.05])
    x0, x1, y = a.x0 + 46, a.x1 - 46, 176; f.beam(x0, x1, y, 8); f.circle(x0, y, 8, "white", "navy", 3); f.arrow(x1, y - 52, x1, y - 6, "orange", 4.6); f.t(x1 + 30, y - 68, "1 kN ＝ 1000 N", 17, "orange", True, "r")
    f.dim(x0, x1, y + 34, "1 m ＝ 1000 mm", ext=y + 10, size=16.5); f.t(a.cx, 252, "1000 × 1000", 17, "slate"); f.t(a.cx, 286, "× 1,000,000", 22, "red", True)
    s = 96; X, Y = b.cx - 62, 206; g = box(f, X, Y, s, s, 46, "#eef3f8")
    for i in range(1, 10): f.line(X + s * i / 10, Y, X + s * i / 10, Y - s, "#9fb0c0", 0.9); f.line(X, Y - s * i / 10, X + s, Y - s * i / 10, "#9fb0c0", 0.9)
    f.t(X - 8, Y - s / 2, "1 cm", 16, "slate", a="r"); f.t(X + s / 2, Y + 17, "1 cm ＝ 10 mm", 16, "slate"); f.t(b.cx, 256, "10 × 10 × 10", 17, "slate"); f.t(b.cx, 286, "× 1,000", 22, "red", True)
    f.eq(c.cx, 116, r"\sigma = \frac{M \times 1000}{Z}", 25, "teal"); f.t(c.cx, 162, "M は kN・m、Z は cm^{3} のまま", 16, "slate"); f.line(c.x0 + 20, 186, c.x1 - 20, 186, "line", 1.4); f.t(c.cx, 210, "例：60 kN・m、481 cm^{3}", 16, "slate", maxw=c.w - 6); f.eq(c.cx, 246, r"60 \times 1000 \div 481", 20); f.t(c.cx, 284, "≒ 125 " + U, 22, "teald", True); F.append(f)


def f06():
    f = Fig("mgo06_reidai1", 432, "最大の曲げ応力度は、中央の断面の上下の縁で約7.8 N/mm^{2} です。", "中立軸から60 mm の高さは、縁までの120 mm の半分なので、応力度も半分です。")
    a, b = f.panels(["① 梁の中で M が最大の断面を探す", "② その断面の曲げ応力度"], ["n", "t"], [0.92, 1])
    bm = Beam(6, S, [("w", 0, 6, 2, "w ＝ 2 kN/m")]).solve(); X0, X1 = a.x0 + 62, a.x1 - 50; r = f.beam_load(bm, X0, X1, 142); X = r["X"]; f.line(X(3), 150, X(3), 226, "slate", 1.3, "5 5"); f.beam_diag(bm, X0, X1, 226, 48, "M", name=False); f.t(X0 - 10, 226, "M図", 17, "red", True, "r"); f.dim(X0, X1, 330, "6 m", ext=236)
    s = 0.8; yc = 200; B, H = 120 * s, 240 * s; cx = b.x0 + 118; f.rect(cx - B / 2, yc - H / 2, B, H, WOOD, "#8a6a3a", 2.2); f.dim(cx - B / 2, cx + B / 2, yc + H / 2 + 22, "120 mm", ext=yc + H / 2 + 4, size=15.5); f.vdim(cx - B / 2 - 16, yc - H / 2, yc + H / 2, "240", side="l", ext=cx - B / 2 - 4, size=15.5)
    M = max(bm.M); sg = M * 1e6 / Z_(120, 240); s60 = M * 1e6 * 60 / I_(120, 240); k = 9.6; x = b.x0 + 300; f.line(cx - B / 2, yc, x + 96, yc, "red", 1.8, "7 5"); f.t(cx, yc - 14, "中立軸", 15.5, "red"); dist(f, x, yc, H / 2, H / 2, sg * k, 4, hi=2)
    f.line(cx + B / 2, yc + 60 * s, x, yc + 60 * s, "blue", 1.3, "4 4"); f.vdim(cx + B / 2 + 24, yc, yc + 60 * s, "60", "blue", 15.5)
    f.t(x + s60 * k + 10, yc + 60 * s - 4, f"約{s60:.1f}", 18, "blue", True, "l"); f.t(x + sg * k + 10, yc + H / 2 - 6, f"約{sg:.1f}", 20, "teald", True, "l"); f.t(x - sg * k / 2, yc - H / 2 - 18, f"約{sg:.1f}", 20, "purple", True); f.t(x + 10, yc - H / 2 + 12, "圧縮", 16.5, "purple", True, "l"); f.t(x - 10, yc + H / 2 - 10, "引張", 16.5, "teald", True, "r"); f.t(x, yc + H / 2 + 24, "単位 " + U, 15.5, "slate"); F.append(f)


def f07():
    f = Fig("mgo07_hkou", 420, "縁の約125 N/mm^{2} は許容値156 より小さく、検定比は約0.80 です。", "検定比は「生じる応力度 ÷ 許容値」。156 は F ＝ 235 で、横座屈による低減がないときの例です。")
    a, b, c = f.panels(["H-300×150×6.5×9", "曲げ応力度の分布", "許容値と比べる"], ["n", "n", "t"], [0.92, 1.25, 0.9]); s = 0.66; yc = 200; H, B = 300 * s, 150 * s
    f.hsec(a.cx + 10, yc, H, B, 6.5 * s, 9 * s); f.vdim(a.cx + 10 - B / 2 - 18, yc - H / 2, yc + H / 2, "300", side="l", ext=a.cx + 10 - B / 2 - 4, size=16); f.dim(a.cx + 10 - B / 2, a.cx + 10 + B / 2, yc + H / 2 + 22, "150", ext=yc + H / 2 + 4, size=16)
    sg = 60e6 / 481e3; k = 0.82; x = b.cx; dist(f, x, yc, H / 2, H / 2, sg * k, 5); na(f, x - 150, x + 150, yc); f.t(x - 90, yc + 15, "中立軸", 15.5, "red")
    for q in (-1, 1): f.line(x + q * 156 * k, yc - H / 2 - 4, x + q * 156 * k, yc + H / 2 + 4, "orange", 2.6, "8 5"); f.t(x + q * 156 * k, yc + H / 2 + 20, "156", 17, "orange", True)
    f.t(x + 60, yc - H / 2 + 14, "圧縮 約125", 17, "purple", True); f.t(x - 60, yc + H / 2 - 14, "引張 約125", 17, "teald", True); f.t(x, yc + H / 2 + 20, "橙の線：許容値", 15.5, "slate")
    x0 = c.cx - 70; y0 = yc + H / 2; kk = H / 156
    for i, (v, col, fl, t1) in enumerate(((sg, "teal", T_F, "約125"), (156, "orange", "#fdefe3", "156"))): xx = x0 + i * 78; f.rect(xx, y0 - v * kk, 62, v * kk, fl, col, 2.2); f.t(xx + 31, y0 - v * kk + 18, t1, 16.5, "teald" if i == 0 else "#b24d0c", True, maxw=58); f.t(xx + 31, y0 + 18, ("縁の σ", "許容値")[i], 16, "slate")
    f.line(x0 - 8, y0, x0 + 148, y0, "navy", 2.4); F.append(f)


def f08():
    f = Fig("mgo08_sageru", 438, "同じ曲げモーメントなら、幅よりも高さを増やすほうがよく効きます。", "3つとも M ＝ 9 kN・m。応力度の横幅は、同じ縮尺で描いています。")
    ps = f.panels(["もとの梁", "高さを 300 mm にする", "寝かせて使う"], ["n", "t", "r"]); s = 0.46; yc = 182
    for p, (B, H, t, c) in zip(ps, ((120, 240, "約7.8 ", "navy"), (120, 300, "5.0 ", "teald"), (240, 120, "約15.6 ", "red"))):
        bx, hx = B * s, H * s; w_ = B == 240; cx = p.x0 + (104 if w_ else 82); f.rect(cx - bx / 2, yc - hx / 2, bx, hx, WOOD, "#8a6a3a", 2.2); f.dim(cx - bx / 2, cx + bx / 2, yc + hx / 2 + 18, str(B), ext=yc + hx / 2 + 4, size=15.5); f.vdim(cx - bx / 2 - 12, yc - hx / 2, yc + hx / 2, "", side="l"); f.t(cx - bx / 2 - 18, yc, str(H), 15.5, "slate", a="r")
        sg = 9e6 / Z_(B, H); x = p.x0 + (234 if w_ else 216); dist(f, x, yc, hx / 2, hx / 2, sg * 3.4, 4, aw=2.2); f.t(p.cx, 309, "σ ＝ " + t + U, 19.5, c, True); f.t(p.cx, 337, f"Z ＝ {Z_(B, H):,.0f} mm^{{3}}", 16, "slate")
    f.t(ps[0].x0 + 216, yc - 74, "圧縮", 15.5, "purple", True); f.t(ps[0].x0 + 216, yc + 74, "引張", 15.5, "teald", True); F.append(f)


def f09():
    f = Fig("mgo09_sendan", 486, "曲げは中央の断面の縁、せん断は支点近くの断面の真ん中が厳しくなります。", "長方形断面の単純梁に等分布荷重が載る例。τ の向きは、左の支点近くで切った左側の部分のものです。")
    a, b = f.panels(["曲げ応力度 σ：断面に垂直", "せん断応力度 τ：断面に沿う"], ["n", "n"]); bm = Beam(6, S, [("w", 0, 6, 2)]).solve(); yc, H = 154, 136
    for p, kd in ((a, "M"), (b, "Q")):
        x = p.cx - 40
        if kd == "M": dist(f, x, yc, H / 2, H / 2, 78); f.t(x + 100, yc + H / 2 - 4, "縁で最大", 17.5, "red", True, "l"); f.t(x + 12, yc - H / 2 + 8, "圧縮", 16, "purple", True, "l"); f.t(x - 12, yc + H / 2 - 8, "引張", 16, "teald", True, "r"); f.circle(x + 78, yc + H / 2, 8, "none", "red", 2.8); f.circle(x - 78, yc - H / 2, 8, "none", "red", 2.8)
        else:
            q = lambda e: 1.5 * (1 - e * e); W0 = 64; pts = [(x + W0 * q(e), yc + e * H / 2) for e in [-1 + i / 20 for i in range(41)]]; f.poly([(x, yc - H / 2)] + pts + [(x, yc + H / 2)], F_Q, "blue", 2.2); f.line(x, yc - H / 2, x, yc + H / 2, "navy", 3.2)
            for e in (-0.6, 0, 0.6): L = 34 * q(e) / 1.5; f.arrow(x - 16, yc + e * H / 2 - L / 2, x - 16, yc + e * H / 2 + L / 2, "blue", 3.2, 9)
            f.circle(x + W0 * 1.5, yc, 8, "none", "red", 2.8); f.t(x + W0 * 1.5 + 16, yc, "真ん中で最大", 17.5, "red", True, "l"); f.t(x - 30, yc, "τ の向き", 16, "blue", True, "r")
        X0, X1 = p.x0 + 96, p.x1 - 60; y = 280; f.beam(X0, X1, y, 6); f.support("pin", X0, y + 3, s=0.8); f.support("roller", X1, y + 3, s=0.8); X = lambda v: X0 + (X1 - X0) * v / 6
        f.beam_diag(bm, X0, X1, 336 if kd == "M" else 354, 32, kd, labels=None, signs=False)
        if kd == "M": f.circle(X(3), y, 13, "none", "red", 3); f.t(X(3), y - 25, "中央の断面", 16.5, "red", True)
        else:
            for v in (0, 6): f.circle(X(v), y, 13, "none", "red", 3)
            f.t(X(3), y - 25, "支点の近くの断面", 16.5, "red", True)
    F.append(f)


def hatch(f, x0, y0, x1, y1, d=11):
    """長方形の範囲に右上がりの薄い斜線を引く"""
    c = x0 + y0 + d
    while c < x1 + y1: xa, xb = max(x0, c - y1), min(x1, c - y0); f.line(xa, c - xa, xb, c - xb, "orange", 1.3, op=0.65); c += d


def f10():
    f = Fig("mgo10_tsukaenai", 440, "σ ＝ M/Z は、応力度の分布が中立軸から直線になるときの式です。", "T形は直線の分布ですが、縁までの距離が上下で違うため、Z を上と下で使い分けます。", tone="o")
    a, b, c = f.panels(["ひび割れた鉄筋コンクリート", "降伏した後の鋼材", "上下が非対称なT形"], ["r", "r", "o"], size=19); yc, H = 184, 168
    # RC：300×600、d=540、As=2027mm2、n=15 として中立軸を計算（形を描くためだけの値）
    Bm, Dm, dm, As, n = 300, 600, 540, 2027, 15; xn = (-n * As + math.sqrt((n * As)**2 + 2 * Bm * n * As * dm)) / Bm; k = H / Dm; cx = a.x0 + 74; bw = Bm * k; yt = yc - H / 2; yn = yt + xn * k; yd = yt + dm * k
    f.rect(cx - bw / 2, yt, bw, H, CONC, "slate", 2); hatch(f, cx - bw / 2, yn, cx + bw / 2, yt + H); f.rect(cx - bw / 2, yt, bw, H, "none", "slate", 2); [f.circle(cx + q * 24, yd, 5, "navy", None) for q in (-1, 0, 1)]
    x = a.x0 + 212; f.line(x, yt, x, yt + H, "navy", 3.2); f.poly([(x, yn), (x, yt), (x - 72, yt)], P_F, "purple", 2); f.arrow(x, yd, x + 68, yd, "teal", 5, 13); f.t(x + 7, yd - 20, "鉄筋の引張", 15.5, "teald", True, "l"); f.t(x + 38, yn + 14, "中立軸", 15, "red"); f.line(cx - bw / 2 - 8, yn, x + 62, yn, "red", 1.6, "7 5"); f.t(x + 38, yt + 12, "圧縮", 16, "purple", True); f.t(a.cx, 322, "コンクリートは引張を負担しない", 15.5, "slate", maxw=a.w - 4); f.t(a.x0 + 26, yc + H / 2 + 18, "斜線：ひびが入った範囲", 15.5, "#b24d0c", a="l")
    # 鋼材：縁から半分まで降伏（長方形断面）
    cx = b.x0 + 68; f.rect(cx - 26, yt, 52, H, STEEL, "navy", 2); x = b.x0 + 206; e = 0.45; w = 74
    f.poly([(x, yc), (x - w, yc - e * H / 2), (x - w, yt), (x, yt)], P_F, "purple", 2); f.poly([(x, yc), (x + w, yc + e * H / 2), (x + w, yt + H), (x, yt + H)], T_F, "teal", 2); f.line(x, yt, x, yt + H, "navy", 3.2); f.line(cx - 34, yc, x + 80, yc, "red", 1.6, "7 5"); f.t(x + 40, yc - 13, "中立軸", 15, "red"); f.t(x + 38, yt + 12, "圧縮", 16, "purple", True); f.t(x - 38, yt + H - 12, "引張", 16, "teald", True); f.t(b.cx, 322, "縁から頭打ちになり、折れ線になる", 15.5, "slate", maxw=b.w - 4)
    # T形：フランジ200×50、ウェブ50×200
    g = (200 * 50 * 225 + 50 * 200 * 100) / 20000; k = H / 250; ht, hb = (250 - g) * k, g * k; cx = c.x0 + 86; y0 = yc - H / 2; f.poly([(cx - 100 * k, y0), (cx + 100 * k, y0), (cx + 100 * k, y0 + 50 * k), (cx + 25 * k, y0 + 50 * k), (cx + 25 * k, y0 + H), (cx - 25 * k, y0 + H), (cx - 25 * k, y0 + 50 * k), (cx - 100 * k, y0 + 50 * k)], CONC2, "navy", 2, join="miter")
    x = c.x0 + 212; dist(f, x, y0 + ht, ht, hb, 72, 4, aw=2.2); f.line(cx - 78, y0 + ht, x + 80, y0 + ht, "red", 1.6, "7 5"); f.t(x + 40, y0 + ht - 13, "中立軸", 15, "red"); f.t(x + 38, y0 + 12, "圧縮", 16, "purple", True); f.t(x - 34, y0 + H - 12, "引張", 16, "teald", True); f.t(c.cx, 322, "遠いほうの縁（この図では下）が大きい", 15.5, "slate", maxw=c.w - 4)
    F.append(f)


def f11():
    f = Fig("mgo11_machigai", 452, "割る相手は Z、単位は N と mm、2乗するのは力の向きの高さです。", "例題1の木の梁で計算した値です。")
    ps = f.panels(["Z の代わりに I で割る", "単位をそろえない", "幅と高さを逆にする"], ["r", "r", "r"]); a, b, c = ps
    x = a.cx; dist(f, x, 148, 58, 58, 70); f.t(x + 82, 200, "縁の値", 16.5, "teald", True, "l"); f.t(x + 10, 98, "圧縮", 15.5, "purple", True, "l"); f.t(x - 10, 198, "引張", 15.5, "teald", True, "r"); f.line(x - 90, 148, x + 90, 148, "red", 1.6, "7 5"); f.t(x - 60, 162, "中立軸", 15, "red")
    x0, x1 = b.cx - 96, b.cx + 96; f.rect(x0 - 32, 122, 84, 44, HEAD_N, "slate", 1.8, 6); f.t(x0 + 10, 144, "9 kN・m", 17, "navy", True); f.arrow(x0 + 60, 144, x1 - 60, 144, "teal", 4, 12); f.rect(x1 - 52, 122, 92, 44, HEAD_T, "teal", 1.8, 6); f.t(x1 - 6, 144, "9×10^{6}", 17, "teald", True); f.t(b.cx, 100, "× 1,000,000", 16.5, "red", True); f.t(x1 - 6, 182, "N・mm", 15.5, "slate")
    s = 0.42; yb = 206; X = c.cx - 92; f.rect(X - 25, yb - 100, 50, 100, WOOD, "#8a6a3a", 2.2); f.load(X, yb - 100, 26); f.vdim(X + 34, yb - 100, yb, "h＝240", size=15.5); X2 = c.cx + 78; f.rect(X2 - 50, yb - 50, 100, 50, WOOD, "#8a6a3a", 2.2); f.load(X2, yb - 50, 26); f.vdim(X2 + 58, yb - 50, yb, "", size=15); f.t(X2, yb - 25, "h＝120", 15.5, "slate")
    f.line(20, 226, W - 20, 226, "line", 1.4)
    I0, Z0 = I_(120, 240), Z_(120, 240)
    for p, w1, w2, r1_, r2_ in ((a, "σ ＝ M ÷ I", f"→ 約{9e6 / I0:.3f}", "σ ＝ M ÷ Z", f"→ 約{9e6 / Z0:.1f}"), (b, "9 ÷ 1,152,000", "→ 約0.0000078", "9×10^{6} ÷ 1,152,000", f"→ 約{9e6 / Z0:.1f} {U}"), (c, "Z ＝ 240×120^{2}÷6", f"→ 約{9e6 / Z_(240, 120):.1f}（2倍）", "Z ＝ 120×240^{2}÷6", f"→ 約{9e6 / Z0:.1f}")):
        f.cross(p.x0 + 26, 260); f.t(p.x0 + 50, 248, w1, 17, "red", True, "l", maxw=p.w - 56); f.t(p.x0 + 50, 274, w2, 16.5, "red", a="l"); f.check(p.x0 + 26, 326); f.t(p.x0 + 50, 314, r1_, 17, "teald", True, "l", maxw=p.w - 56); f.t(p.x0 + 50, 340, r2_, 16.5, "teald", a="l")
    F.append(f)


def ques(f, p, yc=170):
    s = 0.9; B, H = 100 * s, 200 * s; cx = p.cx + 10; f.rect(cx - B / 2, yc - H / 2, B, H, WOOD, "#8a6a3a", 2.2); f.vdim(cx - B / 2 - 18, yc - H / 2, yc + H / 2, "200 mm", side="l", ext=cx - B / 2 - 4); f.dim(cx - B / 2, cx + B / 2, yc + H / 2 + 20, "100 mm", ext=yc + H / 2 + 4, size=15.5); return cx, B, H


def f12():
    f = Fig("mgo12_mondai", 310); a, b = f.panels(["梁の断面（上下対称・軸力なし）", "この断面に M ＝ 4 kN・m"], ["o", "o"], bottom=310); ques(f, a)
    x0, x1, y = b.cx - 120, b.cx + 120, 172; f.rect(x0, y - 34, x1 - x0, 68, WOOD, "#8a6a3a", 2.2); na(f, x0 - 8, x1 + 8, y); f.moment(x0 - 40, y, 25, True, c="red"); f.moment(x1 + 40, y, 25, False, c="red"); f.t(x0 - 40, y - 46, "4 kN・m", 17, "red", True); f.t(x1 + 40, y - 46, "4 kN・m", 17, "red", True)
    f.t(b.cx, y + 14, "中立軸", 15.5, "red"); f.t(b.cx, 238, "下側が引っ張られる向きの曲げ", 16.5, "slate"); f.t(b.cx, 268, "曲げ応力度の最大値は？", 18.5, "#b24d0c", True)
    F.append(f)


def f13():
    f = Fig("mgo13_kaitou", 392, "最大の曲げ応力度は 6.0 N/mm^{2} で、上下の縁に生じます。", "中立軸から50 mm の高さは、縁までの100 mm の半分なので、3.0 N/mm^{2} です。")
    a, b = f.panels(["断面", "曲げ応力度の分布"], ["n", "t"], [0.8, 1]); yc = 172; cx, B, H = ques(f, a, yc); I, Z = I_(100, 200), Z_(100, 200); sg, s50 = 4e6 / Z, 4e6 * 50 / I; k = 18; x = b.cx - 30
    f.line(cx - B / 2, yc, x + 128, yc, "red", 1.8, "7 5"); f.t(cx, yc - 14, "中立軸", 15.5, "red"); dist(f, x, yc, H / 2, H / 2, sg * k, 4, hi=2); yy = yc + 50 * 0.9; f.line(cx + B / 2, yy, x, yy, "blue", 1.3, "4 4"); f.vdim(cx + B / 2 + 30, yc, yy, "50 mm", "blue", 15.5)
    f.t(x + s50 * k + 14, yy, f"{s50:.1f}", 18, "blue", True, "l"); f.t(x + sg * k + 12, yc + H / 2 - 6, f"{sg:.1f}", 21, "teald", True, "l"); f.t(x - sg * k - 12, yc - H / 2 + 6, f"{sg:.1f}", 21, "purple", True, "r"); f.t(x + 12, yc - H / 2 + 10, "圧縮", 17, "purple", True, "l"); f.t(x - 12, yc + H / 2 - 10, "引張", 17, "teald", True, "r"); f.t(x, yc + H / 2 + 24, "単位 " + U, 15.5, "slate"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
