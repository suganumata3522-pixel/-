# -*- coding: utf-8 -*-
"""鉄筋の断面積一覧 — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *; from ks import *
F = []; RB, RBL, RBK = REBAR, "#e3c7b2", "#7a4a2c"      # 鉄筋の線・塗り・文字
TF, RF = "#cfeae3", "#f7d3ca"
# 公称値: 呼び名, 公称直径 mm, 公称断面積 mm2, 単位質量 kg/m, 公称周長 mm
DATA = [("D6", 6.35, 31.67, 0.249, 20), ("D10", 9.53, 71.33, 0.560, 30), ("D13", 12.7, 126.7, 0.995, 40), ("D16", 15.9, 198.6, 1.56, 50), ("D19", 19.1, 286.5, 2.25, 60), ("D22", 22.2, 387.1, 3.04, 70), ("D25", 25.4, 506.7, 3.98, 80),
        ("D29", 28.6, 642.4, 5.04, 90), ("D32", 31.8, 794.2, 6.23, 100), ("D35", 34.9, 956.6, 7.51, 110), ("D38", 38.1, 1140, 8.95, 120), ("D41", 41.3, 1340, 10.5, 130), ("D51", 50.8, 2027, 15.9, 160)]
A = {n: a for n, _, a, _, _ in DATA}; DD = {n: d for n, d, *_ in DATA}; U = {n: u for n, *_, u in DATA}


def bar(f, x, y, r, sw=2.0, fill=RBL): f.circle(x, y, r, fill, RB, sw)


def dbar(f, x0, x1, y, d, p=20, cut=True):
    """異形鉄筋を横から見た形。d=太さ(px)、p=節の間隔(px)"""
    f.rect(x0, y - d / 2, x1 - x0, d, RBL, RB, 2)
    n = int((x1 - x0 - 8) / p); s = (x1 - x0 - (n - 1) * p) / 2
    for i in range(n):
        x = x0 + s + i * p; f.rect(x - 3.2, y - d / 2 - 4, 6.4, d / 2 - 3 + 1, "#cfa588", RB, 1.5, rx=2); f.rect(x - 3.2, y + 6, 6.4, d / 2 - 3 + 1, "#cfa588", RB, 1.5, rx=2)
    f.rect(x0, y - 5, x1 - x0, 10, "#d8b299", RB, 1.5)


def f01():
    f = Fig("tdm01_toha", 330, "呼び名が大きくなると、断面積は大きく増えます。", "円は公称直径で描いています。数字は、鉄筋1本の公称断面積〔mm^2〕です。")
    f.panels("D6〜D51 の太さを、同じ縮尺で比べる", ["n"]); x0, w, s = 128, 61.5, 1.17; yb = 164
    f.line(100, yb, 926, yb, "line", 1.6); f.t(16, 186, "呼び名", 16, "slate", True, "l"); f.t(16, 214, "断面積", 16, "slate", True, "l")
    for i, (n, d, a, _, _) in enumerate(DATA): x = x0 + i * w; r = d * s / 2; bar(f, x, yb - r - 1, r); f.t(x, 186, n, 16.5, "navy", True); f.t(x, 214, f"{a:,.0f}" if a >= 1000 else f"{a:g}", 15.5, RBK, True)
    F.append(f)


def f02():
    f = Fig("tdm02_koushou", 392, "公称直径は、同じ質量の丸い棒に置き換えたときの直径です。", "D13 の公称直径は 12.7 mm です。呼び名の「13」は、直径そのものではありません。")
    a, b = f.panels(["実物の異形鉄筋 D13", "置き換えた丸い棒"], ["n", "t"]); y = 168; L = 300
    x = a.cx - L / 2; dbar(f, x, x + L, y, 48, 25); f.leader(a.cx - 74, 104, a.cx - 74, y - 18); f.t(a.cx - 74, 90, "節（ふし）", 17, RBK, True); f.leader(a.cx + 62, 104, a.cx + 62, y); f.t(a.cx + 62, 90, "リブ", 17, RBK, True); f.t(a.cx, 222, "長さ 1 m で 0.995 kg", 18, "navy", True)
    x = b.x0 + 126; f.rect(x, y - 22, 290, 44, TF, "teal", 2.4); f.circle(b.x0 + 62, y, 22, TF, "teal", 2.4); f.line(b.x0 + 62, y - 22, x, y - 22, "teal", 1.2, "4 4"); f.line(b.x0 + 62, y + 22, x, y + 22, "teal", 1.2, "4 4"); f.vdim(b.x0 + 30, y - 22, y + 22, "", ext=b.x0 + 62, c="red"); f.t(b.x0 + 60, 90, "直径 12.7 mm", 17, "red", True, "m"); f.line(b.x0 + 40, 102, b.x0 + 30, y - 24, "red", 1.4); f.t(b.cx + 26, 222, "長さ 1 m で 0.995 kg", 18, "navy", True)
    f.t(a.cx, 270, "断面積は、場所によって変わる", 19, RBK, True); f.t(b.cx, 270, "断面積は、どこでも 126.7 mm^2", 19, "teald", True); F.append(f)


def f03():
    f = Fig("tdm03_sotogawa", 450, "実際の外側の寸法は、節の分だけ公称直径より大きくなります。", "かぶり厚さや鉄筋のあきは、法令と採用する規準に沿って、外側の寸法も確かめます。")
    a, b = f.panels(["鉄筋の断面（節を大きめに描いています）", "コンクリートの中での測り方"], ["n", "n"])
    cx, cy = a.x0 + 158, 202; ro, rn, rc = 88, 74, 66; f.circle(cx, cy, ro, "#ecd8c9", RB, 2.2); f.circle(cx, cy, rc, RBL, RB, 2); f.circle(cx, cy, rn, "none", "red", 2.6, dash="8 5")
    f.dim(cx - ro, cx + ro, cy + ro + 24, "外側の寸法", ext=cy, c=RBK); X = cx + ro + 26; f.leader(X, 130, cx + rn * math.cos(0.72), cy - rn * math.sin(0.72), "red"); f.t(X + 6, 118, "公称直径", 18, "red", True, "l"); f.leader(X, 200, cx + (ro + rn) / 2, cy, RBK); f.t(X + 6, 200, "節", 18, RBK, True, "l"); f.leader(X, 266, cx + 34, cy + 36, RBK); f.t(X + 6, 270, "節と節の間", 17, RBK, True, "l")
    x, y, w, h = b.x0 + 60, 92, 300, 200; f.rect(x, y, w, h, CONC, None); f.line(x, y + h, x + w, y + h, "navy", 2.6); zig(f, x, y, y + h); zig(f, x + w, y, y + h)
    for q in (0, 1): X = x + 76 + q * 148; Y = y + 104; f.circle(X, Y, 34, "#ecd8c9", RB, 2.2); f.circle(X, Y, 26, RBL, RB, 1.8)
    xa, Y = x + 76, y + 104; f.dim(xa + 34, xa + 148 - 34, y + 34, "あき", ext=Y, c="blue", size=17); f.vdim(xa, Y + 34, y + h, "かぶり厚さ", c="blue", size=17); f.t(b.cx - 10, y + h + 24, "コンクリートの表面", 16, "slate"); f.t(b.cx - 10, y + h + 50, "節の分だけ、公称直径での計算より狭い", 17, "navy", True); F.append(f)


def f04():
    f = Fig("tdm04_keisan", 446, "公称直径 12.7 mm から、断面積・重さ・周長を順に計算できます。", "0.785 は、鋼の密度 7.85 g/cm^3 から決まる係数です。")
    a, b = f.panels(["D13 の円", "公称直径からの計算"], ["n", "t"], [0.7, 1.3]); cx, cy, r = a.cx, 188, 84; bar(f, cx, cy, r, 5, RBL); f.arrow(cx - r + 3, cy, cx + r - 3, cy, "red", 2, 9, both=True); f.t(cx, cy - 20, "12.7 mm", 20, "red", True); f.t(cx, cy + 34, "断面積", 17, RBK, True); f.leader(cx + 66, 312, cx + 48, cy + 71, RB); f.t(cx + 30, 326, "周長（まわりの長さ）", 16.5, RBK, True)
    y = 92; f.t(b.x0 + 16, y, "① 断面積", 18, "teald", True, "l"); f.eq(b.cx + 40, y + 34, "\\frac{π}{4}×\\,12.7^2\\,=\\,126.7\\,mm^2", 23, "red")
    y = 184; f.t(b.x0 + 16, y, "② 1 m の重さ", 18, "teald", True, "l"); f.t(b.cx + 30, y + 32, "126.7 mm^2 ＝ 1.267 cm^2", 19, "navy", True); f.t(b.cx + 30, y + 62, "1.267 × 0.785 ≒ 0.995 kg/m", 22, "red", True)
    y = 288; f.t(b.x0 + 16, y, "③ 周長", 18, "teald", True, "l"); f.t(b.cx + 30, y + 34, "π × 12.7 ＝ 39.9 → 約40 mm", 22, "red", True); F.append(f)


def f05():
    f = Fig("tdm05_bairitsu", 442, "断面積は公称直径の2乗で増えるので、D25 は D10 の約7倍です。", "呼び名の数字は2.5倍でも、断面積は約7.1倍になります。")
    a, b = f.panels(["D10 の断面積を 1 としたとき", "D25 1本は、D10 の約7本分"], ["n", "t"], [1.3, 1]); x0, yb, k = a.x0 + 44, 306, 27.5
    for i, n in enumerate(("D10", "D13", "D16", "D19", "D22", "D25")):
        v = A[n] / A["D10"]; x = x0 + i * 80; f.rect(x, yb - v * k, 50, v * k, RBL if n not in ("D25",) else TF, RB if n != "D25" else "teal", 2.2); f.t(x + 25, yb - v * k - 16, f"{v:.1f}" if i else "1", 18.5, "navy" if n != "D25" else "teald", True); f.t(x + 25, yb + 20, n, 17, "slate", True)
    f.line(a.x0 + 24, yb, a.x1 - 14, yb, "navy", 2.4); s = 3.6; bar(f, b.x0 + 84, 180, DD["D25"] * s / 2, 2.4); f.t(b.x0 + 84, 180, "D25", 18, RBK, True); f.t(b.x0 + 84, 262, "506.7 mm^2", 17, "navy", True); f.t(b.x0 + 164, 180, "≒", 30, "navy")
    cx, cy, r = b.x0 + 268, 180, DD["D10"] * s / 2; bar(f, cx, cy, r); [bar(f, cx + 2.35 * r * math.cos(math.radians(60 * i)), cy + 2.35 * r * math.sin(math.radians(60 * i)), r) for i in range(6)]; f.t(cx, 262, "71.33 × 7", 17, "navy", True); f.t(cx, 286, "≒ 499 mm^2", 17, "navy", True); F.append(f)


def beamsec(f, x, y, w, h, bots, tops, r, cov=22, rr=None):
    """梁の断面。(x,y)=左上。bots/tops=下端筋・上端筋の x（0〜1）、r=鉄筋の半径 px"""
    f.rect(x, y, w, h, CONC, "navy", 2.4); f.rect(x + cov, y + cov, w - 2 * cov, h - 2 * cov, "none", RB, 2.4, rx=6); yb = y + h - cov - r - 2; yt = y + cov + r + 2; X = lambda t: x + cov + r + 2 + (w - 2 * cov - 2 * r - 4) * t
    for t in tops: bar(f, X(t), yt, r, 1.6, "white")
    for t in bots: bar(f, X(t), yb, r, 2, "#c98a62")
    return yb, X


def f06():
    f = Fig("tdm06_hari", 462, "鉄筋の断面積は「1本の断面積 × 本数」で求め、比率で多さを表します。", "d は有効せいで、圧縮される側の縁から引張鉄筋の中心までの距離です。")
    a, b = f.panels(["梁の断面（下側が引っ張られる位置）", "4-D22 の断面積と引張鉄筋比"], ["n", "t"], [1, 1.2]); s = 0.36; x, y, w, h = a.cx - 78, 84, 400 * s, 700 * s; yb, X = beamsec(f, x, y, w, h, (0, 1 / 3, 2 / 3, 1), (0, 1), 8, 14.5); f.vdim(x + w + 26, y, yb, "d ＝ 640", ext=x + w + 3); f.line(X(1) + 10, yb, x + w + 32, yb, "slate", 1.2, "4 4"); f.dim(x, x + w, y + h + 22, "b ＝ 400", ext=y + h + 3); f.leader(x - 26, yb - 34, X(0) - 2, yb - 2, RBK); f.t(x - 32, yb - 46, "4-D22", 18, RBK, True, "r")
    f.t(b.x0 + 14, 92, "引張鉄筋の断面積", 17.5, "teald", True, "l"); f.t(b.cx, 126, "387.1 × 4 ≒ 1,548 mm^2", 22, "navy", True); f.line(b.x0 + 14, 160, b.x1 - 14, 160, "line", 1.5); f.t(b.x0 + 14, 186, "引張鉄筋比（ひっぱりてっきんひ）", 17.5, "teald", True, "l"); f.eq(b.cx, 238, "p_t\\,=\\,\\frac{1548}{400×640}\\,≒\\,0.0060", 23, "navy"); f.t(b.cx, 304, "約 0.60 %", 26, "red", True); f.t(b.cx, 344, "断面積 ÷（幅 b × 有効せい d）", 17, "slate"); F.append(f)


def f07():
    f = Fig("tdm07_at200", 446, "@200 は 200 mm 間隔のことです。1 m あたりの本数は 1000 ÷ 200 ＝ 5本です。", "交互配筋は、2 m の中に D10 と D13 が5本ずつ入るので、平均して求めます。")
    f.panels("床や壁の断面で、並んだ鉄筋を数える", ["n"])
    s = 0.62; x, y, h = 40, 104, 62; f.t(x, 82, "D13@200", 18, "navy", True, "l"); f.rect(x, y, 1000 * s, h, CONC, "navy", 2)
    for i in range(5):
        X = x + (100 + 200 * i) * s; bar(f, X, y + 34, 8, 1.8, "#c98a62")
        if i: f.line(x + 200 * i * s, y, x + 200 * i * s, y + h, "slate", 1.3, "5 4")
    f.dim(x + 100 * s, x + 300 * s, y + 13, "200", size=15); f.dim(x, x + 1000 * s, y + h + 22, "1 m（1000 mm）", ext=y + h + 3)
    f.t(800, 108, "126.7 × 5本", 18.5, "navy", True); f.t(800, 144, "＝ 633.5 mm^2/m", 21, "red", True)
    s = 0.31; x, y, h = 40, 254, 50; f.t(x, 232, "D10・D13 交互 @200", 18, "navy", True, "l"); f.rect(x, y, 2000 * s, h, CONC, "navy", 2)
    for i in range(10): X = x + (100 + 200 * i) * s; bar(f, X, y + 26, 5.6 if i % 2 == 0 else 8, 1.8, "white" if i % 2 == 0 else "#c98a62")
    f.line(x + 1000 * s, y, x + 1000 * s, y + h, "slate", 1.3, "5 4"); f.dim(x, x + 2000 * s, y + h + 22, "2 m", ext=y + h + 3); f.t(800, 254, "（71.33 ＋ 126.7）÷ 2 × 5本", 18.5, "navy", True); f.t(800, 290, "≒ 495.1 mm^2/m", 21, "red", True); f.circle(700, 336, 5.6, "white", RB, 1.8); f.t(712, 336, "D10", 16, "slate", a="l"); f.circle(780, 336, 8, "#c98a62", RB, 1.8); f.t(794, 336, "D13", 16, "slate", a="l"); F.append(f)


def f08():
    f = Fig("tdm08_kyoyou", 430, "許容引張力は「許容引張応力度 × 公称断面積」で求めます。", "主筋として引っ張られる場合の値です。長期はふだん、短期は地震や台風のときです。")
    a, b = f.panels(["D22（SD345）1本を引っ張る", "長期と短期の許容引張力"], ["n", "t"], [0.9, 1.1]); y = 158; x = a.x0 + 86; L = a.w - 172; dbar(f, x, x + L, y, 44, 24); f.arrow(x - 8, y, x - 62, y, "teal", 5.5); f.arrow(x + L + 8, y, x + L + 62, y, "teal", 5.5); f.t(a.cx, 96, "公称断面積 387.1 mm^2", 18, RBK, True)
    f.t(a.cx, 232, "1 mm^2 あたり何 N まで？", 17, "slate"); f.t(a.cx, 264, "長期 215 N/mm^2", 19, "navy", True); f.t(a.cx, 296, "短期 345 N/mm^2", 19, "navy", True)
    x0, k = b.x0 + 72, 2.62
    for yy, nm, q, v, c, fl in ((116, "長期", "215 × 387.1", 83.2, "teal", TF), (228, "短期", "345 × 387.1", 133.5, "orange", "#fde3cf")): f.t(x0 - 14, yy + 22, nm, 19, c if c == "teal" else "#b24d0c", True, "r"); f.rect(x0, yy, v * k, 44, fl, c, 2.4); f.t(x0 + 12, yy + 22, f"約{v} kN", 21, "teald" if c == "teal" else "#b24d0c", True, "l"); f.t(x0 + 4, yy - 16, q, 17, "slate", a="l")
    f.line(x0, 88, x0, 290, "navy", 2.4); f.t(b.cx, 322, "1 kN ＝ 1,000 N", 16, "slate"); F.append(f)


def f09():
    f = Fig("tdm09_honsuu", 442, "計算した本数の小数は切り上げ、断面積が足りることを確かめます。", "1,200 ÷ 286.5 ＝ 4.19 なので、4本では足りず、5本にします。")
    f.panels("必要な断面積 1,200 mm^2 を、D19 で満たす", ["n"]); x0, yb, k = 240, 322, 0.142
    for i, m in enumerate((3, 4, 5)):
        v = A["D19"] * m; x = x0 + i * 190; good = v >= 1200; [f.rect(x, yb - A["D19"] * (j + 1) * k, 96, A["D19"] * k, TF if good else RF, "teal" if good else "red", 1.8) for j in range(m)]; f.t(x + 48, yb + 20, f"{m}本", 18, "navy", True); f.t(x + 48, yb - v * k - 17, f"{v:,.1f}".replace(".0", ""), 18, "teald" if good else "red", True)
        f.check(x + 122, yb - 30, 11) if good else f.cross(x + 122, yb - 30, 9)
    yq = yb - 1200 * k; f.line(200, yq, x0 + 184, yq, "orange", 3, "9 6"); f.line(x0 + 286 + 4, yq, x0 + 380 - 4, yq, "orange", 3, "9 6"); f.line(x0 + 476 + 4, yq, 800, yq, "orange", 3, "9 6"); f.t(190, yq - 14, "必要な断面積", 17, "#b24d0c", True, "r"); f.t(190, yq + 12, "1,200 mm^2", 18, "#b24d0c", True, "r"); f.line(180, yb, 800, yb, "navy", 2.4); f.t(812, yb - 100, "1箱が D19", 16, "slate", a="l"); f.t(812, yb - 76, "1本分", 16, "slate", a="l"); f.t(812, yb - 52, "286.5 mm^2", 16, "slate", a="l"); F.append(f)


def f10():
    f = Fig("tdm10_shuuchou", 420, "断面積がほぼ同じなら、細い鉄筋を多く使うほうが周長は長くなります。", "青い棒の長さは、周長の合計です。周長が長いほど、コンクリートと触れ合う面が広くなります。")
    a, b = f.panels(["D25 を 2本", "D16 を 5本"], ["n", "t"]); s = 2.35; y = 134
    for p, n, m, gp, q1, q2 in ((a, "D25", 2, 96, "506.7 × 2 ≒ 1,013 mm^2", "80 × 2 ＝ 160 mm"), (b, "D16", 5, 72, "198.6 × 5 ＝ 993 mm^2", "50 × 5 ＝ 250 mm")):
        f.rect(p.x0 + 30, 84, p.w - 60, 100, CONC, None)
        for i in range(m): x = p.cx + (i - (m - 1) / 2) * gp; f.circle(x, y, DD[n] * s / 2, RBL, "blue", 5)
        f.t(p.x0 + 28, 214, "断面積", 17, RBK, True, "l"); f.t(p.x0 + 112, 214, q1, 18.5, "navy", True, "l"); f.t(p.x0 + 28, 248, "周長", 17, "blue", True, "l"); f.t(p.x0 + 112, 248, q2, 18.5, "blue", True, "l")
        f.rect(p.x0 + 28, 284, U[n] * m * 1.3, 24, "#d9e8f5", "blue", 2.2); f.t(p.x0 + 28 + U[n] * m * 1.3 + 10, 296, f"{U[n] * m} mm", 17, "blue", True, "l")
    F.append(f)


def f11():
    f = Fig("tdm11_omosa", 440, "D13 を縦横 @200 で並べると、床 1 m^2 あたり約 9.95 kg になります。", "鉄筋の重なり（継手）や端の折り曲げは含まない、並べた分だけの重さです。")
    a, b = f.panels(["1 m × 1 m の範囲（上から見る）", "鉄筋の長さを合計する"], ["n", "t"]); s = 218; x, y = a.cx - s / 2 - 10, 84; f.rect(x, y, s, s, CONC, "navy", 2)
    for i in range(5): u = x + s * (0.1 + 0.2 * i); f.line(u, y - 7, u, y + s + 7, "blue", 5)
    for i in range(5): v = y + s * (0.1 + 0.2 * i); f.line(x - 7, v, x + s + 7, v, "#b8693c", 5)
    f.dim(x, x + s, y + s + 26, "1 m", ext=y + s + 9); f.vdim(x + s + 22, y + s * 0.1, y + s * 0.3, "200", ext=x + s + 9); f.vdim(x - 24, y, y + s, "1 m", side="l", ext=x - 9)
    for i, (k, q, c, cc) in enumerate((("縦の鉄筋", "1 m × 5本 ＝ 5 m", "blue", "navy"), ("横の鉄筋", "1 m × 5本 ＝ 5 m", "#a3562c", "navy"), ("重さ", "0.995 × 10 ＝ 9.95 kg", "teald", "red"))): f.t(b.x0 + 20, 92 + i * 86, k, 18, c, True, "l"); f.t(b.cx + 14, 126 + i * 86, q, 21, cc, True)
    f.t(b.cx, 332, "0.995 kg/m は、D13 の単位質量", 16, "slate"); F.append(f)


def f12():
    f = Fig("tdm12_machigai", 440, "公称直径・1 m あたりの本数・切り上げの3つを確かめます。", "左と右は、断面積が足りないまま見過ごすおそれがある間違いです。")
    a, b, c = f.panels(["D13 を 13 mm で計算", "@200 を4本と数える", "本数を切り捨てる"], ["r", "r", "r"], size=19)
    x, y = a.cx, 128; f.circle(x, y, 47, "none", "red", 2, dash="6 5"); bar(f, x, y, 42, 2.4); f.t(x, y, "12.7", 19, RBK, True); f.leader(x + 72, y - 32, x + 41, y - 23, "red"); f.t(x + 78, y - 36, "13", 18, "red", True, "l")
    x, w, y = b.x0 + 22, b.w - 44, 106; f.rect(x, y, w, 46, CONC, "navy", 2)
    for i in range(5): bar(f, x + w * (0.1 + 0.2 * i), y + 23, 7.5, 1.8, "#c98a62"); f.t(x + w * (0.1 + 0.2 * i), y - 16, str(i + 1), 16, "slate", True)
    f.dim(x, x + w, y + 68, "1 m", ext=y + 49)
    x, y = c.cx - 66, 128
    for i in range(5): bar(f, x + i * 33, y, 13, 2, "#c98a62" if i < 4 else "white")
    f.leader(c.cx + 66, 90, x + 4 * 33, y - 4, "red"); f.t(c.cx + 60, 80, "足りない1本", 16, "red", True); f.t(c.cx, 168, "4.19本 必要", 17, "slate", True)
    for p, n1, n2, o1, o2 in ((a, "π/4 × 13^2", "＝ 132.7 mm^2", "π/4 × 12.7^2", "＝ 126.7 mm^2"), (b, "126.7 × 4", "＝ 506.8 mm^2", "126.7 × 5", "＝ 633.5 mm^2"), (c, "4本 ＝ 1,146 mm^2", "1,200 に足りない", "5本 ＝ 1,432.5 mm^2", "1,200 を満たす")):
        f.rect(p.x0 + 4, 206, p.w - 8, 64, "#fdf1ee", None); f.rect(p.x0 + 4, 280, p.w - 8, 64, "#e9f6f2", None); f.cross(p.x0 + 27, 238, 8); f.check(p.x0 + 27, 312, 9.5)
        for y0, q1, q2, col in ((238, n1, n2, "red"), (312, o1, o2, "teald")): f.t(p.x0 + 50, y0 - 14, q1, 18, col, True, "l"); f.t(p.x0 + 50, y0 + 14, q2, 18, col, True, "l")
    F.append(f)


def f13():
    f = Fig("tdm13_mondai", 312); a, b = f.panels(["（1）D16@150 の 1 m あたり", "（2）8-D25 の合計"], ["o", "o"], [1.15, 1], bottom=312)
    x, w, y = a.x0 + 26, a.w - 52, 132; k = w / 1085; f.rect(x, y, w, 66, CONC, None); f.line(x, y, x + w, y, "navy", 2); f.line(x, y + 66, x + w, y + 66, "navy", 2); zig(f, x, y, y + 66); zig(f, x + w, y, y + 66); X = [75 + 150 * i for i in range(7)]; [bar(f, x + q * k, y + 34, 9, 1.8, "#c98a62") for q in X]; f.dim(x + 75 * k, x + 225 * k, y - 18, "150", ext=y + 20, size=14.5); f.dim(x, x + 1000 * k, y + 92, "1 m（1000 mm）", ext=y + 69); f.line(x + 1000 * k, y, x + 1000 * k, y + 66, "slate", 1.3, "5 4"); f.t(a.cx, 266, "断面積は何 mm^2？", 19, "navy", True)
    x, y, w, h = b.cx - 96, 78, 192, 158; f.rect(x, y, w, h, CONC, None); f.line(x, y, x, y + h, "navy", 2.4); f.line(x + w, y, x + w, y + h, "navy", 2.4); f.line(x, y + h, x + w, y + h, "navy", 2.4); zigh(f, x, x + w, y); f.poly([(x + 18, y + 14), (x + 18, y + h - 18), (x + w - 18, y + h - 18), (x + w - 18, y + 14)], "none", RB, 2.6, closed=False)
    for r in range(2):
        for i in range(4): bar(f, x + 35 + i * (w - 70) / 3, y + h - 33 - r * 38, 12.5, 2, "#c98a62")
    f.t(b.cx, 266, "断面積の合計は何 mm^2？", 19, "navy", True); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
