# -*- coding: utf-8 -*-
"""柱脚の種類 — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *; from ks import *
from mech import Frame
F = []; MORT = "#d9d3c4"; TF, PF = "#cfeae3", "#ded3ee"


class Fig(Fig):
    """数式の = と × の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("×", "\\,×\\,").replace("=", "\\,=\\,"), *a, **k)


def roshutsu(f, x, yF, B, top, fw, fd, d=6, emb=82, pw=None, bx=None, nuts=2, conc=True):
    """露出柱脚。yF=基礎の上面、top=柱の上端、fw×fd=基礎の幅と深さ、emb=埋込み長さ(px)。戻り値=(ベースプレートの上面, ボルトの x の並び)"""
    if conc: concrete(f, x - fw / 2, yF, fw, fd)
    pw = pw or B * 2.0; tp = max(7, round(1.3 * d)); tm = max(5, round(0.8 * d)); yb = yF - tm - tp; bx = bx or (pw / 2 - 1.9 * d)
    f.rect(x - pw / 2 - 3, yF - tm, pw + 6, tm, MORT, "navy", 1.4); f.rect(x - pw / 2, yb, pw, tp, PL, "navy", 1.9); colside(f, x, top, yb, B, cutb=False)
    for s in (-1, 1): anchor(f, x + s * bx, yb, yF + emb, d, "plate", nuts, proj=d)
    return yb, (x - bx, x + bx)


def nemaki(f, x, yF, B, top, fw, fd, hn, cov=20, dep=70, plate_=True, hoops=6, conc=True, bar=3.4):
    """根巻き柱脚。hn=根巻きの高さ、cov=柱の外の根巻きの厚さ、dep=主筋を基礎へ入れる深さ。戻り値=根巻きの上端 y"""
    if conc: concrete(f, x - fw / 2, yF, fw, fd)
    yt = yF - hn; w = B + 2 * cov; concrete(f, x - w / 2, yt, w, hn, "#eef2f5")
    for i in range(hoops): y = yt + 14 + (hn - 24) * i / max(1, hoops - 1); f.line(x - w / 2 + 5, y, x + w / 2 - 5, y, REBAR, 1.6)
    colside(f, x, top, yF - 7, B, cutb=False)
    if plate_: f.rect(x - B / 2 - 7, yF - 7, B + 14, 7, PL, "navy", 1.6)
    for s in (-1, 1): X = x + s * (B / 2 + cov * 0.62); rebar(f, [(X - s * 9, yt + 16), (X - s * 9, yt + 7), (X, yt + 7), (X, yF + dep)], bar)
    return yt


def umekomi(f, x, yF, B, top, fw, fd, he, conc=True):
    """埋込み柱脚。he=埋込みの深さ（ベースプレートの下面まで）"""
    if conc: concrete(f, x - fw / 2, yF, fw, fd)
    colside(f, x, top, yF + he - 7, B, cutb=False); f.rect(x - B / 2 - 7, yF + he - 7, B + 14, 7, PL, "navy", 1.6)
    for s in (-1, 1): f.line(x + s * (B / 2 + 8), yF, x + s * fw / 2, yF, "navy", 2)


def f01():
    f = Fig("cks01_toha", 452, "柱脚は、柱が受けた力を基礎へ伝える所です。", "押す力だけでなく、引き抜く力・横ずれの力・曲げも伝えます。")
    a, b = f.panels(["柱脚は、柱の根元の部分", "柱脚が基礎へ伝える、4つの力"], ["n", "t"], [1, 1.75]); g = 292; xs = (a.cx - 84, a.cx + 84)
    f.rect(xs[0], g + 6, 168, 20, CONC, "navy", 1.8)
    for x in xs: f.rect(x - 15, g, 30, 34, CONC, "navy", 1.8); f.rect(x - 34, g + 34, 68, 15, CONC, "navy", 1.8)
    for x in xs: f.rect(x - 7, 96, 14, g - 100, COLF, "navy", 2); f.rect(x - 14, g - 5, 28, 5, PL, "navy", 1.6)
    for y in (96, 188): f.rect(xs[0] + 7, y, 154, 15, STEEL, "navy", 2)
    f.line(a.x0 + 14, g + 8, xs[0] - 16, g + 8, "slate", 2.4); f.line(xs[1] + 16, g + 8, a.x1 - 14, g + 8, "slate", 2.4)
    for x in xs: f.circle(x, g - 4, 23, "none", "orange", 3.2)
    f.t(a.cx, 236, "柱脚", 21, "#b24d0c", True); f.t(a.cx, 261, "ちゅうきゃく", 15.5, "#b24d0c")
    for s, x in ((-1, xs[0]), (1, xs[1])): f.line(a.cx + s * 50, 260, x - s * 19, g - 18, "#b24d0c", 1.6)
    f.t(a.cx, 152, "柱と梁", 16, "slate"); f.t(a.cx, g + 41, "基礎", 16.5, "slate", True)
    for i, (n1, n2) in enumerate((("押す力", "圧縮"), ("引き抜く力", "引張"), ("横ずれの力", "せん断力"), ("回そうとする力", "曲げ"))):
        x = b.x0 + b.w * (i + 0.5) / 4; roshutsu(f, x, 262, 34, 160, 104, 50, 5, 34, 74, nuts=1)
        if i == 0: f.arrow(x, 92, x, 146, "orange", 4.8)
        elif i == 1: f.arrow(x, 146, x, 92, "orange", 4.8)
        elif i == 2: f.arrow(x - 72, 200, x - 22, 200, "orange", 4.8)
        else: f.moment(x, 150, 34, True, None, "orange", 4.4, span=170, start=-175)
        f.t(x, 330, n1, 18, "navy", True, maxw=b.w / 4 - 4); f.t(x, 354, f"（{n2}）", 16, "slate")
    F.append(f)


def f02():
    f = Fig("cks02_shurui", 498, "露出・根巻き・埋込みは、柱と基礎のつなぎ方が違います。", "同じ柱と同じ基礎を、同じ縮尺で並べた断面図です。")
    a, b, c = f.panels(["露出柱脚", "根巻き柱脚", "埋込み柱脚"], "nnn"); yF, B, fw, fd = 236, 52, 196, 136
    yb, bx = roshutsu(f, a.cx, yF, B, 88, fw, fd, 6, 82, 112); nemaki(f, b.cx, yF, B, 78, fw, fd, 130, 22, 92); umekomi(f, c.cx, yF, B, 88, fw, fd, 104)
    f.leader(a.cx + 78, 172, a.cx + 54, yb + 3); f.lines(a.cx + 52, 132, ["ベース", "プレート"], 16, "slate", a="l")
    f.leader(a.cx - 84, 172, bx[0], yF - 24); f.lines(a.x0 + 8, 132, ["アンカー", "ボルト"], 16, "slate", a="l")
    f.leader(b.cx + 76, 152, b.cx + 46, 172); f.lines(b.cx + 62, 112, ["根巻き", "部分"], 16, "slate", a="l")
    for p in (a, b, c): f.rect(p.cx - 92, yF + 104, 40, 24, CONC); f.t(p.cx - 72, yF + 116, "基礎", 16, "slate", True)
    f.t(a.cx, 396, "鋼の板とボルトで、基礎の上に留める", 16.5, "navy", True, maxw=a.w - 4); f.t(b.cx, 396, "足元を鉄筋コンクリートで巻く", 16.5, "navy", True, maxw=b.w - 4); f.t(c.cx, 396, "柱を基礎の中まで埋め込む", 16.5, "navy", True, maxw=c.w - 4)
    F.append(f)


def ct(f, x, y, s, size=16, c="slate", b=True, a="m", fill=CONC):
    """コンクリートの上に置く文字（砂利の点を消してから書く）"""
    w = tw(s, size, b); x0 = {"m": x - w / 2, "l": x, "r": x - w}[a]; f.rect(x0 - 4, y - size * 0.66, w + 8, size * 1.32, fill); f.t(x, y, s, size, c, b, a)


def dw(f, x0, x1, y, s, ext, size=16, c="slate"):
    """幅の狭い所の寸法（文字は矢印の上）"""
    for X in (x0, x1): f.line(X, ext, X, y - 5, c, 1.1, op=0.7)
    f.arrow(x0, y, x1, y, c, 1.6, 8, both=True); f.t((x0 + x1) / 2, y - 14, s, size, c)


def f03():
    f = Fig("cks03_roshutsu", 484, "露出柱脚は、ボルトの引張とコンクリートの圧縮の組で曲げを受けます。", "軸力がない場合の図です。軸力があると、引張 T と圧縮 C の大きさは同じになりません。")
    a, b = f.panels(["曲げが来ると、片側が引っ張られる", "引張と圧縮の組が、曲げに抵抗する"], ["n", "t"]); x, yF = a.cx + 6, 246
    yb, bx = roshutsu(f, x, yF, 84, 112, 360, 144, 10, 106, 210); f.line(bx[0], yb - 4, bx[0], yF + 100, "teal", 6)
    f.moment(x, 122, 58, True, None, "orange", 4.8, span=150, start=-165); f.t(x + 76, 88, "曲げ M", 18, "orange", True, "l")
    f.poly([(x + 28, yF), (x + 105, yF), (x + 105, yF + 44)], PF, "purple", 1.8, op=0.85); f.arrow(x + 100, yF + 78, x + 100, yF + 46, "purple", 4, 12); f.arrow(x + 58, yF + 54, x + 58, yF + 22, "purple", 4, 12)
    ct(f, bx[0] + 14, yF + 84, "引っ張られる", 16.5, "teald", a="l"); ct(f, x + 112, yF + 62, "押される", 16.5, "purple", a="l"); f.t(x - 176, 176, "アンカーボルト", 16, "slate", a="l"); f.leader(x - 118, 188, bx[0] - 9, yb - 12)
    X, Y = b.cx - 8, 226; colside(f, X, 112, Y - 14, 84, cutb=False); f.rect(X - 105, Y - 14, 210, 14, PL, "navy", 2); f.moment(X, 122, 58, True, None, "orange", 4.8, span=150, start=-165); f.t(X + 76, 88, "曲げ M", 18, "orange", True, "l")
    f.arrow(X - 86, Y + 2, X - 86, Y + 66, "teal", 5.4, 15); f.arrow(X + 86, Y + 66, X + 86, Y + 2, "purple", 5.4, 15); f.t(X - 100, Y + 40, "引張 T", 18, "teald", True, "r"); f.t(X + 100, Y + 40, "圧縮 C", 18, "purple", True, "l")
    f.dim(X - 86, X + 86, Y + 88, "間の距離 j", ext=Y + 70); f.eq(X, Y + 134, "M=T\\times j", 24, "navy"); f.t(X, Y + 164, "（軸力がないとき、T ＝ C）", 15.5, "slate"); F.append(f)


def f04():
    f = Fig("cks04_nemaki", 484, "根巻き柱脚は、鉄筋コンクリートの短い柱が曲げを受けます。", "根巻き部分は、基礎から立つ片持ちの柱と同じように働きます。")
    a, b = f.panels(["鉄骨の柱が、根巻きの上のほうを横へ押す", "根巻き部分だけを取り出す"], ["n", "t"]); x, yF, B, hn, cov = a.cx, 306, 64, 160, 28
    nemaki(f, x, yF, B, 100, 300, 82, hn, cov, 62); f.moment(x, 112, 46, True, None, "orange", 4.8, span=150, start=-165); f.t(x + 64, 88, "曲げ M", 18, "orange", True, "l")
    f.arrow(x + B / 2 - 4, yF - hn + 28, x + B / 2 + 62, yF - hn + 28, "orange", 5.4, 15); f.t(x + 104, yF - hn + 28, "押す", 18, "orange", True, "l"); f.t(x - 74, yF - 104, "立上り主筋", 16, "slate", a="r"); f.leader(x - 72, yF - 100, x - 51, yF - 92); f.t(x - 74, yF - 44, "帯筋", 16, "slate", a="r"); f.leader(x - 72, yF - 42, x - 56, yF - 38)
    X, w = b.cx, B + 2 * cov; concrete(f, X - 150, yF, 300, 82); concrete(f, X - w / 2, yF - hn, w, hn, "#eef2f5"); f.arrow(X - w / 2 - 72, yF - hn + 28, X - w / 2 - 4, yF - hn + 28, "orange", 5.4, 15); f.t(X - w / 2 - 58, yF - hn + 2, "柱が押す力", 17, "orange", True)
    q = X - w / 2 + 11; f.line(q, yF - hn + 10, q, yF + 62, "teal", 5.5); f.line(X + w / 2 - 11, yF - hn + 10, X + w / 2 - 11, yF + 62, REBAR, 3.4); f.poly([(X + 12, yF), (X + w / 2, yF), (X + w / 2, yF - 26)], PF, "purple", 1.8)
    f.arrow(X + w / 2 - 4, yF + 44, X + w / 2 - 4, yF + 3, "purple", 4.6, 13); f.t(X - w / 2 - 12, yF - 62, "主筋が", 16.5, "teald", True, "r"); f.t(X - w / 2 - 12, yF - 38, "引っ張られる", 16.5, "teald", True, "r"); f.t(X + w / 2 + 12, yF - 62, "コンクリートが", 16.5, "purple", True, "l"); f.t(X + w / 2 + 12, yF - 38, "押される", 16.5, "purple", True, "l"); F.append(f)


def f05():
    f = Fig("cks05_umekomi", 484, "埋込み柱脚は、上と下で逆向きに押さえる力の組が曲げを受けます。", "右の2つは、同じ曲げ M を受けるときの比較です。矢印の長さが、力の大きさを表します。")
    a, b = f.panels(["コンクリートが、柱を横から押さえる", "深く埋めるほど、押さえる力は小さくなる"], ["n", "t"], [1, 1.25]); x, yF, B = a.cx, 206, 64
    umekomi(f, x, yF, B, 110, 330, 182, 160); f.moment(x, 122, 46, True, None, "orange", 4.8, span=150, start=-165); f.t(x + 64, 92, "曲げ M", 18, "orange", True, "l")
    f.arrow(x + B / 2 + 66, yF + 28, x + B / 2 + 3, yF + 28, "purple", 5.4, 15); f.arrow(x - B / 2 - 66, yF + 128, x - B / 2 - 3, yF + 128, "purple", 5.4, 15); ct(f, x + 103, yF + 56, "上は右側から", 16.5, "purple"); ct(f, x - 103, yF + 100, "下は左側から", 16.5, "purple"); ct(f, x - 118, yF + 20, "基礎", 16)
    for X, he, L, s, s2 in ((b.x0 + 130, 76, 84, "浅い", "押さえる力が大きい"), (b.x1 - 128, 152, 42, "深い", "押さえる力が小さい")):
        w = 44; concrete(f, X - 118, yF, 236, 172); colside(f, X, 110, yF + he, w, cutb=False); f.moment(X, 122, 38, True, None, "orange", 4.6, span=150, start=-165); f.t(X + 52, 96, "M", 18, "orange", True, "l")
        d = he / 4; f.arrow(X + w / 2 + L + 3, yF + d, X + w / 2 + 3, yF + d, "purple", 5, 14); f.arrow(X - w / 2 - L - 3, yF + he - d, X - w / 2 - 3, yF + he - d, "purple", 5, 14); ct(f, X - 84 if he < 100 else X - 86, yF + 148 if he < 100 else yF + 20, s, 18, "navy")
        f.t(X, 392, s2, 16.5, "purple", True)
    F.append(f)


def f06():
    f = Fig("cks06_kokuji_r", 512, "露出柱脚の寸法は、アンカーボルトの径 d を基準に決まります。", "イ〜ヘは、平成12年建設省告示第1456号の第一号に並ぶ順番です。")
    a, b = f.panels(["横から見た断面", "上から見たベースプレート"], ["n", "n"], [1.3, 1]); x, yF = a.x0 + 292, 186
    yb, bx = roshutsu(f, x, yF, 100, 84, 320, 208, 9, 180, 216); f.vdim(a.x0 + 118, yF, yF + 181, "", ext=bx[0] - 18); f.lines(a.x0 + 106, yF + 60, ["ハ", "定着長さ", "20d 以上"], 17, "teald", True, "r"); 
    f.lines(a.x0 + 8, 92, ["ロ 二重ナット", "などの戻り止め"], 16.5, "teald", True, "l"); f.leader(a.x0 + 130, 118, bx[0] - 8, yb - 14)
    f.lines(a.x1 - 6, 92, ["ホ 板の厚さ", "1.3d 以上"], 16.5, "teald", True, "r"); f.leader(a.x1 - 50, 130, x + 106, yb + 6); f.t(a.x1 - 24, 262, "径 d", 17, "navy", True); f.leader(a.x1 - 42, 262, bx[1] + 3, 262)
    f.t(x, 412, "先端は、かぎ状に曲げるか定着金物を付ける", 16.5, "teald", True)
    X, Y, h = b.cx - 26, 190, 92; f.rect(X - h, Y - h, 2 * h, 2 * h, PL, "navy", 2.2); boxsec(f, X, Y, 96, 96, 8); f.line(X - h - 14, Y, X + h + 14, Y, "teal", 1.5, CHAIN); f.line(X, Y - h - 14, X, Y + h + 14, "teal", 1.5, CHAIN)
    for sx in (-1, 1):
        for sy in (-1, 1): f.circle(X + sx * 66, Y + sy * 66, 12, "white", "navy", 1.8); f.circle(X + sx * 66, Y + sy * 66, 9, BOLT, "navy", 1.6)
    f.line(X + 66, Y - 66, X + 66, Y - h - 18, "red", 1.4); f.line(X + h, Y - h, X + h, Y - h - 18, "red", 1.4); f.arrow(X + 66, Y - h - 11, X + h, Y - h - 11, "red", 1.8, 7, both=True); f.lines(X + h + 8, Y - h - 12, ["ヘ 縁端", "距離"], 16.5, "teald", True, "l")
    f.leader(X - 84, 304, X - 70, Y + 77); f.t(b.cx, 316, "ヘ 孔の径は d＋5 mm 以下", 16.5, "teald", True); f.t(b.cx, 348, "イ 中心に対して均等に配置", 16.5, "teald", True)
    f.t(b.cx, 384, "ニ ボルトの断面積の合計は、", 16.5, "teald", True); f.t(b.cx, 410, "柱の断面積の 20 % 以上", 16.5, "teald", True); F.append(f)


def f07():
    f = Fig("cks07_kokuji_nu", 488, "根巻きと埋込みの寸法は、柱幅 B を基準に決まります。", "B は、2方向の見付け幅の大きいほうです。平成12年建設省告示第1456号の規定です。")
    a, b, c = f.panels(["根巻き：高さ 2.5B 以上", "埋込み：深さ 2B 以上", "埋込み：側柱を上から見る"], "nnn", [1, 1, 1.05], size=19); B = 56; T = 104
    x, yF = a.cx + 10, 284; nemaki(f, x, yF, B, T, 190, 94, 140, 24, 78); f.dim(x - B / 2, x + B / 2, T - 18, "B", ext=T - 6); f.vdim(x + 74, yF - 140, yF, "2.5B", ext=x + B / 2 + 26, c="red", size=17)
    f.lines(x - 66, 186, ["立上り主筋", "4本以上"], 16, "slate", a="r"); f.leader(x - 64, 192, x - 45, 200); f.t(x - 66, 252, "帯筋", 16, "slate", a="r"); f.leader(x - 64, 252, x - 48, 248)
    x, yF = b.cx - 16, 212; umekomi(f, x, yF, B, T, 200, 166, 112); f.dim(x - B / 2, x + B / 2, T - 18, "B", ext=T - 6); f.vdim(x + 118, yF, yF + 112, "2B", ext=x + B / 2 + 10, c="red", size=17); ct(f, x - 72, yF + 146, "基礎", 16)
    X, Y = c.x0 + 40 + B * 1.5, 226; x0 = X - B * 1.5; concrete(f, x0, Y - B * 1.5, c.x1 - 34 - x0, B * 3); f.rect(c.x1 - 36, Y - B * 1.5 - 3, 12, B * 3 + 6, "white"); zig(f, c.x1 - 36, Y - B * 1.5, Y + B * 1.5)
    boxsec(f, X, Y, B, B, 5); r = 40
    f.path(f"M {c.x1 - 62} {Y - r} H {X - 26} Q {X - r - 4} {Y - r} {X - r - 4} {Y - r + 18} V {Y + r - 18} Q {X - r - 4} {Y + r} {X - 26} {Y + r} H {c.x1 - 62}", REBAR, 4)
    dw(f, x0, X - B / 2, Y - B * 1.5 - 16, "B以上", Y - B * 1.5 - 3, 15.5, "red"); f.vdim(X + B / 2 + 22, Y - B * 1.5, Y - B / 2, "", ext=X + B / 2 + 2, c="red"); ct(f, X + B / 2 + 32, Y - B - 0, "B以上", 15.5, "red", False, "l")
    f.t(x0 - 14, Y, "外", 17, "navy", True); f.t(c.x1 - 12, Y, "内", 17, "navy", True); f.leader(X + 56, 338, X + 40, Y + r + 1); f.lines(c.cx + 16, 352, ["径 9 mm 以上の", "U字形の補強筋"], 16.5, "teald", True); F.append(f)


def f08():
    f = Fig("cks08_rei", 534, "告示の寸法では、300 mm 角の柱の根巻きは 750 mm 以上、埋込みは 600 mm 以上です。", "図の寸法の単位は mm です。左の 475 と 760 は、立上り主筋 D19 に必要な定着長さです。")
    a, b = f.panels(["根巻き柱脚", "埋込み柱脚（左は横から、右は上から）"], ["n", "n"], [1, 1.45]); k = 0.19; B = 300 * k
    x, yF = a.cx + 4, 262; h = 750 * k; nemaki(f, x, yF, B, 104, 190, 176, h, 24, 760 * k); dw(f, x - B / 2, x + B / 2, 90, "300", 100); f.vdim(x + 72, yF - h, yF, "750", ext=x + B / 2 + 26, c="red", size=17.5)
    q = x - 74; f.vdim(q, yF - 475 * k, yF, "475", side="l", ext=x - B / 2 - 14, c="teal", size=17.5); f.vdim(q - 34, yF, yF + 760 * k, "760", side="l", ext=x - B / 2 - 14, c="teal", size=17.5)
    f.leader(a.x0 + 62, 124, x - 44, 134); f.t(a.x0 + 34, 116, "D19", 17, "slate", True)
    x, yF, he = b.x0 + 136, 216, 600 * k; umekomi(f, x, yF, B, 114, 200, 176, he); dw(f, x - B / 2, x + B / 2, 100, "300", 108); f.vdim(x + 114, yF, yF + he, "600", ext=x + B / 2 + 10, c="red", size=17.5)
    X, Y, w = b.x1 - 132, 252, 900 * k; concrete(f, X - w / 2, Y - w / 2, w, w); boxsec(f, X, Y, B, B, 5); f.dim(X - w / 2, X + w / 2, Y - w / 2 - 22, "900", ext=Y - w / 2 - 4, c="red", size=17.5)
    for i in range(3): f.t(X - w / 2 + B * (i + 0.5), Y + w / 2 + 34, "300", 16, "slate")
    f.arrow(X - w / 2 + 2, Y + w / 2 + 14, X - B / 2 - 1, Y + w / 2 + 14, "slate", 1.6, 8, both=True); f.arrow(X - B / 2 + 1, Y + w / 2 + 14, X + B / 2 - 1, Y + w / 2 + 14, "slate", 1.6, 8, both=True); f.arrow(X + B / 2 + 1, Y + w / 2 + 14, X + w / 2 - 2, Y + w / 2 + 14, "slate", 1.6, 8, both=True)
    f.t(X, Y + w / 2 + 62, "かぶり＋柱幅＋かぶり", 16, "slate"); F.append(f)


def portal(kind):
    fr = Frame(); [fr.node(n, u, v) for n, u, v in (("A", 0, 0), ("B", 0, 4), ("C", 6, 4), ("D", 6, 0))]
    fr.member("AB", "A", "B").member("BC", "B", "C").member("CD", "C", "D").support("A", kind).support("D", kind); fr.nodal("B", fx=60); return fr


def f09():
    f = Fig("cks09_mage", 452, "この骨組では、柱脚を固定にすると、曲げが柱頭と柱脚に分かれます。", "高さ 4 m・スパン 6 m、柱と梁は同じ断面です。曲げの単位は kN・m です。")
    ps = f.panels(["柱脚がピン", "柱脚が固定", "横に動く量の比較"], ["n", "n", "t"]); s = 30; oy = 282; sc = 0.42; res = {}
    for p, kind in zip(ps, ("pin", "fix")):
        fr = portal(kind); r = fr.solve(); res[kind] = r; v = f.frame(fr, p.cx - 84, oy, s); v.members(6).supports(); v.diag(r, "M", sc, w=2.4); v.members(6); f.hload(*v.pt("B"), 46, "60 kN", lpos="above", size=16.5)
        x0, y0 = v.pt("B"); x1, _ = v.pt("C"); m = abs(r.info["BC"]["M"][0]); f.t((x0 + x1) / 2, y0 - 38, f"柱頭 {m:.0f}", 18, "red", True); xa, ya = v.pt("A"); xd, _ = v.pt("D"); mb = abs(r.info["AB"]["M"][0]); f.t(p.cx + 6, oy - (38 if kind == "fix" else 26), "柱脚 0" if mb < 1 else f"柱脚 {mb:.0f}", 18, "red", True)
    p = ps[2]; x0 = p.cx - 100; mg = 0.045; fr = portal("pin"); v = f.frame(fr, x0, oy, s); v.members(6, "#c3cfda"); v.defl(res["pin"], mg, "red", 3); v.defl(res["fix"], mg, "teal", 3, None); f.hatch(x0, oy + 4, 40); f.hatch(x0 + 180, oy + 4, 40)
    legend(f, p.cx - 126, 330, [("#c3cfda", "前", 6), ("red", "ピン", 3, "8 6"), ("teal", "固定", 3)]); f.t(p.cx, 108, "変形は、実際より大きく描いています", 15.5, "slate"); F.append(f)


def f10():
    f = Fig("cks10_pin", 470, "露出柱脚は、ピンと固定の間で、少しだけ回ります。", "左の図の動きは、実際より大きく描いています。右のグラフは、考え方を示す模式図です。")
    a, b = f.panels(["アンカーボルトが伸びて、柱脚が少し回る", "曲げと、柱脚が回る角度の関係"], ["n", "t"]); x, yF = a.cx - 6, 258; tm, tp = 8, 14; pw, B = 210, 80; ph = math.radians(5.5); px, py = x + pw / 2, yF - tm
    R = lambda u, w: (px + (u - pw) * math.cos(ph) + w * math.sin(ph), py + (u - pw) * math.sin(ph) - w * math.cos(ph))      # u=板の左端から、w=板の下面から上へ
    concrete(f, x - 170, yF, 340, 124); f.rect(x - pw / 2 - 3, yF - tm, pw + 6, tm, MORT, "navy", 1.4)
    f.poly([R(0, 0), R(pw, 0), R(pw, tp), R(0, tp)], PL, "navy", 2); c0 = pw / 2 - B / 2; f.poly([R(c0, tp), R(c0 + B, tp), R(c0 + B, 134), R(c0, 134)], COLF, "navy", 2.4)
    for u, e in ((22, True), (pw - 22, False)):
        q = R(u, tp); X = x - pw / 2 + u; f.rect(X - 5, q[1] - 34, 10, yF + 96 - q[1] + 34, "#dbe3ec", "navy", 1.6); f.rect(X - 18, yF + 92, 36, 6, BOLT, "navy", 1.6)
        for i in range(2): f.rect(X - 9, q[1] - 5 - (i + 1) * 9, 18, 8, BOLT, "navy", 1.4)
        f.rect(X - 12, q[1] - 5, 24, 5, BOLT, "navy", 1.4)
        if e: f.line(X, q[1], X, yF + 88, "teal", 5.5); f.t(X - 16, q[1] - 58, "ボルトが伸びる", 17, "teald", True); XL = X
    ct(f, x - 14, yF + 50, "基礎", 16.5); q = R(pw / 2, 134); f.moment(q[0], q[1] + 12, 52, True, None, "orange", 4.6, span=140, start=-160); f.t(q[0] + 74, q[1] - 16, "曲げ M", 18, "orange", True, "l")
    f.t(x + 116, yF - 40, "少し回る", 17, "#b24d0c", True, "l"); f.leader(x + 114, yF - 38, R(pw - 40, tp)[0], R(pw - 40, tp)[1] - 1)
    P = axes(f, b.x0 + 84, 330, 300, 214, "回転する角度", "曲げ M", (0, 1), (0, 1)); O = P(0, 0); f.line(*O, *P(0, 0.94), "teal", 5); f.line(*O, *P(0.94, 0), "red", 5); f.line(*O, *P(0.62, 0.86), "orange", 5, cap="round")
    f.t(O[0] + 14, P(0, 0.9)[1], "固定", 19, "teald", True, "l"); f.t(P(0.78, 0)[0], O[1] - 18, "ピン", 19, "red", True); f.t(P(0.5, 0)[0] + 10, P(0, 0.5)[1], "露出柱脚の例", 18, "#b24d0c", True, "l"); f.t(P(0.5, 0)[0] + 10, P(0, 0.5)[1] + 25, "傾き ＝ 回りにくさ", 16, "slate", a="l"); F.append(f)


def f11():
    f = Fig("cks11_erabu", 494, "工期を短くしたいなら露出、変形を小さくしたいなら根巻き・埋込みが候補です。", "人の身長を約 1.6 m とした、おおよその大きさの比較です。")
    ps = f.panels(["露出柱脚", "根巻き柱脚", "埋込み柱脚"], "nnn"); g = 280; B = 30
    for i, p in enumerate(ps):
        x = p.cx - 38; person(f, x + 104, g, 160)
        if i == 0: roshutsu(f, x, g, B, 88, 130, 92, 3, 60, 62)
        elif i == 1: nemaki(f, x, g, B, 88, 130, 92, 78, 17, 76, hoops=5, bar=2.6)
        else:
            umekomi(f, x, g, B, 88, 130, 92, 62)
            for y in (g + 14, g + 78): f.line(x - 65, y, x + 65, y, REBAR, 3) if y > g + 70 else [f.line(x + q0, y, x + q1, y, REBAR, 3) for q0, q1 in ((-65, -B / 2 - 2), (B / 2 + 2, 65))]
        f.line(p.x0 + 10, g, x - 66, g, "slate", 2.2); f.line(x + 66, g, p.x1 - 10, g, "slate", 2.2)
    a, b, c = ps
    f.lines(c.cx + 38, g + 34, ["基礎梁の", "鉄筋"], 16, REBAR, True, "l"); f.leader(c.cx + 36, g + 32, c.cx + 14, g + 15); f.leader(c.cx + 36, g + 62, c.cx + 14, g + 77)
    for p, l1 in ((a, "つくりが単純で、工事を進めやすい"), (b, "足元が太くなる"), (c, "基礎梁の鉄筋とぶつかりやすい")): f.t(p.cx, 392, l1, 17, "navy", True, maxw=p.w - 6)
    F.append(f)


def f12():
    f = Fig("cks12_machigai", 500, "高さは基礎の上面から測り、柱幅は大きいほうでとり、曲げを忘れない。", "真ん中は、見付け幅が 300 mm と 150 mm の、H形鋼の柱を上から見た例です。")
    a, b, c = f.panels(["高さを基礎の下から測る", "柱幅を小さいほうでとる", "曲げを考えない"], "rrr", size=19)
    x, yF, h = a.cx, 214, 96; nemaki(f, x, yF, 40, 88, 130, 62, h, 17, 44, hoops=5, bar=2.8); f.vdim(x - 86, yF - h, yF + 62, "×", side="l", ext=x - 40, c="red", size=20); f.vdim(x + 86, yF - h, yF, "○", ext=x + 40, c="teal", size=20)
    k = 0.42; H, w = 300 * k, 150 * k; f.hsec(b.cx, 160, H, w, 4, 6); f.vdim(b.cx + w / 2 + 22, 160 - H / 2, 160 + H / 2, "300", ext=b.cx + w / 2 + 4, c="teal", size=17); f.dim(b.cx - w / 2, b.cx + w / 2, 160 + H / 2 + 20, "150", ext=160 + H / 2 + 4, c="red", size=16.5)
    x, yF = c.cx, 218; yb, bx = roshutsu(f, x, yF, 48, 128, 190, 60, 6, 44, 124); f.moment(x, 134, 38, True, None, "orange", 4.4, span=150, start=-165); f.t(x + 54, 106, "M", 18, "orange", True, "l"); f.line(bx[0], yb - 2, bx[0], yF + 40, "teal", 4.5); f.t(bx[0] - 12, 176, "引張", 17, "teald", True, "r")
    for p, ng, ok in ((a, "基礎の下から測る", "基礎の上面から測る"), (b, "150×2.5 ＝ 375 mm", "300×2.5 ＝ 750 mm"), (c, "露出なら曲げは 0", "生じる曲げも確かめる")):
        f.rect(p.x0 + 4, 298, p.w - 8, 48, "#fdf1ee"); f.rect(p.x0 + 4, 356, p.w - 8, 48, "#e9f6f2"); f.cross(p.x0 + 28, 322, 8); f.check(p.x0 + 28, 380, 10); f.t(p.x0 + 52, 322, ng, 18, "red", True, "l", maxw=p.w - 62); f.t(p.x0 + 52, 380, ok, 18, "teald", True, "l", maxw=p.w - 62)
    F.append(f)


def f13():
    f = Fig("cks13_mondai", 364); f.panels("練習問題：250 mm 角の柱の、根巻きの高さと埋込みの深さは？", ["o"], bottom=364); k = 0.19; B = 250 * k
    x, yF = 270, 246; h = 625 * k; nemaki(f, x, yF, B, 106, 210, 92, h, 24, 74); dw(f, x - B / 2, x + B / 2, 92, "250", 102); f.vdim(x + 72, yF - h, yF, "（1）何 mm 以上？", ext=x + B / 2 + 26, c="red", size=18)
    x, yF, he = 640, 186, 500 * k; umekomi(f, x, yF, B, 106, 210, 152, he); dw(f, x - B / 2, x + B / 2, 92, "250", 102); f.vdim(x + 122, yF, yF + he, "（2）何 mm 以上？", ext=x + B / 2 + 10, c="red", size=18); f.t(100, 290, "根巻き", 18, "navy", True); f.t(478, 290, "埋込み", 18, "navy", True); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
