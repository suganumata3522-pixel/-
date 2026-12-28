# -*- coding: utf-8 -*-
"""支点と節点 — 図版（M図・変形はすべて mech.py の計算結果から描く）"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from mech import Beam, Frame, val
S = [(0, "pin"), (6, "roller")]; UW = [("w", 0, 6, 10, "10 kN/m")]
F = []


def wavy_spring(f, x, y, c="purple", r=17):
    """回転ばねの記号（うず巻き）。(x,y)=うずの中心"""
    f.curve([(x + (3 + (r - 3) * k / 60) * math.cos(k / 60 * 4.2 * math.pi), y + (3 + (r - 3) * k / 60) * math.sin(k / 60 * 4.2 * math.pi)) for k in range(61)], c, 2.8)


def side_roller(f, x, y, c="navy"):
    """右の壁に当たるローラー（横だけ止める・縦に動ける）"""
    f.poly([(x, y), (x + 20, y - 13), (x + 20, y + 13)], "white", c, 2.4, join="miter")
    for d in (-6.5, 6.5): f.circle(x + 25.2, y + d, 4.2, "white", c, 2)
    f.hatch(x + 31, y, 60, c, side="r")


def bl(f, sp, X0, X1, y, h=24, s=0.8, w=6, size=17):
    """梁・支点・等分布荷重。固定端では荷重の絵を壁の線から少し離す"""
    ks = dict(sp); a = 9 if ks.get(0) == "fix" else 0; b = 9 if ks.get(6) == "fix" else 0
    f.udl(X0 + a, X1 - b, y - w / 2, h, "10 kN/m", size=size); f.beam(X0, X1, y, w)
    for x, k in sp:
        X = X0 if x == 0 else X1
        if k == "fix": f.support("fix", X, y, "l" if x == 0 else "r", s=s)
        else: f.support(k, X, y + w / 2, s=s)


def portal(pin):
    g = Frame().node("A", 0, 0).node("C", 0, 4).node("D", 6, 4).node("B", 6, 0).member("AC", "A", "C").member("CD", "C", "D", hinge_i=pin, hinge_j=pin).member("DB", "D", "B").support("A", "fix").support("B", "fix").udl("CD", 10); return g, g.solve()


def f01():
    f = Fig("sts01_toha", 432, "地面とつながる点が「支点」、部材どうしがつながる点が「節点」です。", "支点は骨組を外から支え、節点は骨組の中で力を受け渡します。")
    a, b = f.panels(["建物の骨組", "力学のモデル"], ["n", "t"])
    yt, yg = 128, 268; xl, xr = a.x0 + 118, a.x1 - 118
    f.hatch(a.cx, yg, a.w - 30)
    for x in (xl, xr): f.rect(x - 38, yg - 6, 76, 34, CONC, "slate", 2); f.rect(x - 14, yt + 15, 28, yg - yt - 21, CONC, "slate", 2)
    f.rect(xl - 14, yt - 15, xr - xl + 28, 30, CONC, "slate", 2)
    f.t(a.cx, yt, "梁", 18, "navy", True); f.t(xl + 34, 205, "柱", 18, "navy", True); f.t(xr - 34, 205, "柱", 18, "navy", True); f.t(xl, yg + 11, "基礎", 16, "navy", True); f.t(xr, yg + 11, "基礎", 16, "navy", True); f.t(a.cx, yg + 32, "地面", 16.5, "slate")
    g, r = portal(False); v = f.frame(g, b.cx - 105, 268, 35); v.members(); v.supports()
    for n in "CD": f.rigid(*v.pt(n)); f.circle(*v.pt(n), 21, "none", "orange", 2.6, )
    for n in "AB": f.circle(v.pt(n)[0], v.pt(n)[1] + 3, 31, "none", "teal", 2.6)
    f.t(b.cx, 166, "節点", 21, "orange", True); f.t(b.cx, 194, "柱と梁の接点", 16, "slate")
    f.line(b.cx - 28, 163, v.pt("C")[0] + 21, 141, "orange", 1.6); f.line(b.cx + 28, 163, v.pt("D")[0] - 21, 141, "orange", 1.6)
    f.t(b.cx, 262, "支点", 21, "teald", True); f.t(b.cx, 290, "骨組と地面の接点", 16, "slate"); f.line(b.cx - 28, 262, v.pt("A")[0] + 32, 268, "teal", 1.6); f.line(b.cx + 28, 262, v.pt("B")[0] - 32, 268, "teal", 1.6)
    F.append(f)


def f02():
    f = Fig("sts02_shurui", 520, "止めた動きの数が、そのまま反力の数になります。", "動きを止めるには、その向きに押し返す力（回転なら押し返すモーメント）が必要だからです。")
    ps = f.panels(["ローラー支点", "ピン支点", "固定支点"], ["n", "n", "n"])
    stop = ((0, 1, 0), (1, 1, 0), (1, 1, 1))
    for p, k, st in zip(ps, ("roller", "pin", "fix"), stop):
        if k == "fix": f.beam(p.cx - 48, p.cx + 66, 104); f.support("fix", p.cx - 48, 104, "l", s=0.9)
        else: f.beam(p.cx - 34, p.cx + 66, 88); f.support(k, p.cx - 34, 91)
        f.line(p.x0 + 8, 150, p.x1 - 8, 150, "line", 1.3); f.t(p.x0 + 10, 170, "支点の動き", 16, "slate", a="l"); f.line(p.x0 + 8, 278, p.x1 - 8, 278, "line", 1.3); f.t(p.x0 + 10, 298, "支点の反力", 16, "slate", a="l")
        for i, s in enumerate(st):
            x = p.cx + (i - 1) * 92; y = 212; c = "#b4c1cd" if s else "teal"
            if i == 0: f.arrow(x - 26, y, x + 26, y, c, 4, 12, both=True)
            elif i == 1: f.arrow(x, y - 26, x, y + 26, c, 4, 12, both=True)
            else: f.moment(x, y + 2, 20, True, c=c)
            if s: f.cross(x, y, 11)
            f.t(x, 257, ("横", "縦", "回転")[i] + ("×" if s else "○"), 17, "red" if s else "teald", True); y = 338
            if not s: f.t(x, y, "なし", 16, "slate"); continue
            if i == 0: f.arrow(x - 28, y, x + 28, y, "teal", 4.4, 13); f.t(x, 377, "H", 18, "teald", True)
            elif i == 1: f.arrow(x, y + 24, x, y - 24, "teal", 4.4, 13); f.t(x, 377, "V", 18, "teald", True)
            else: f.moment(x, y + 2, 20, False, c="teal"); f.t(x, 377, "M", 18, "teald", True)
        f.t(p.cx, 415, f"反力は {sum(st)} つ", 20, "navy", True)
    F.append(f)


def f03():
    f = Fig("sts03_jitsubutsu", 470, "実物を見て、「どの動きが止まるか」で記号を選びます。", "図は代表的な形の例です。同じ柱脚でも、つくり方と設計の考え方でモデルが変わります。")
    ps = f.panels(["橋の支承（可動側）", "鉄骨の露出柱脚", "鉄骨の埋込み柱脚"])
    p = ps[0]; f.rect(p.x0 + 26, 112, 236, 30, STEEL, "navy", 2.2); f.t(p.x0 + 150, 127, "橋桁", 17, "navy", True)
    x = p.x0 + 92; f.rect(x - 32, 142, 64, 7, "navy")
    for d in (-18, 0, 18): f.circle(x + d, 158, 8, "white", "navy", 2.4)
    f.rect(x - 32, 167, 64, 7, "navy"); f.poly([(x - 46, 174), (x + 46, 174), (x + 52, 262), (x - 52, 262)], CONC, "slate", 2); f.t(x, 220, "橋脚", 17, "navy", True); f.arrow(p.x1 - 118, 186, p.x1 - 38, 186, "teal", 4, 12, both=True); f.t(p.x1 - 78, 212, "伸び縮みを", 16, "teald"); f.t(p.x1 - 78, 235, "逃がす", 16, "teald")
    for i, p in enumerate(ps[1:]):
        x = p.cx - (30 if i == 0 else 48); top = 96; yb = 176 if i == 0 else 236
        if i: f.rect(x - 78, 164, 156, 98, CONC, "slate", 2)
        else: f.rect(x - 78, 190, 156, 72, CONC, "slate", 2); f.rect(x - 52, 184, 104, 6, "#a9b4bf")
        f.rect(x - 24, top, 48, yb - top, STEEL, "navy", 2); f.rect(x - 24, top, 7, yb - top, "navy"); f.rect(x + 17, top, 7, yb - top, "navy")
        f.rect(x - (56 if i == 0 else 36), yb, 112 if i == 0 else 72, 8, "navy")
        if i == 0:
            for d in (-42, 42): f.line(x + d, 164, x + d, 246, "orange", 4); f.rect(x + d - 7, 168, 14, 8, "orange")
            f.t(x + 116, 140, "アンカー", 16, "orange", True); f.t(x + 116, 162, "ボルト", 16, "orange", True); f.t(x, 226, "基礎", 17, "navy", True)
        else: f.t(x + 132, 196, "基礎の中へ", 16, "teald", True); f.t(x + 132, 219, "柱を埋める", 16, "teald", True); f.t(x - 52, 210, "基礎", 16, "navy", True)
        f.t(x + 46, 116, "柱", 17, "navy", True)
    for p in ps: f.line(p.x0 + 8, 278, p.x1 - 8, 278, "line", 1.3)
    x = ps[0].cx; f.beam(x - 40, x + 40, 298); f.support("roller", x, 301); f.t(x, 362, "ローラー支点", 18, "teald", True)
    p = ps[1]; f.line(p.cx - 66, 290, p.cx - 66, 314, "navy", 7); f.support("pin", p.cx - 66, 314, s=0.85); f.t(p.cx, 312, "または", 15.5, "slate"); f.line(p.cx + 66, 290, p.cx + 66, 314, "navy", 7); f.support("pin", p.cx + 66, 314, s=0.85); wavy_spring(f, p.cx + 95, 312, r=15); f.t(p.cx, 362, "ピン支点か回転ばね", 18, "teald", True)
    x = ps[2].cx; f.line(x, 290, x, 326, "navy", 7); f.support("fix", x, 326); f.t(x, 362, "固定支点に近い", 18, "teald", True)
    F.append(f)


def f04():
    f = Fig("sts04_setten", 478, "剛節点は角度を保ち、ピン節点は角度が変わります。", "同じ荷重を受けた骨組の変形です。角の動きが見えるように、変形を大きく描いています。")
    for p, pin in zip(f.panels(["剛節点（黒い四角）", "ピン節点（白い丸）"]), (False, True)):
        g, r = portal(pin); s = 44; v = f.frame(g, p.cx - 3 * s, 312, s); v.members(6, "#c3ced9", hinges=False); v.supports(); v.udl("CD", 26, "10 kN/m", 17); mag = 0.35; v.defl(r, mag, w=3.6, dash=None)
        a = math.atan(-r.info["CD"]["th"][0] * mag / s)       # 梁端の傾き（計算値×倍率）
        b = 0 if pin else a; x, y = v.pt("C"); e1 = (math.cos(a), math.sin(a)); e2 = (-math.sin(b), math.cos(b)); k = 22
        if pin:
            f.curve([(x + 34 * math.cos(t), y + 34 * math.sin(t)) for t in [a + (math.pi / 2 - a) * i / 20 for i in range(21)]], "red", 2.8)
            f.leader(x + 58, y + 92, x + 21, y + 29, "red"); f.t(x + 64, y + 96, "90° ではなくなる", 17.5, "red", True, "l")
            for n in "CD": f.node(*v.pt(n), 8)
        else:
            f.poly([(x + k * e1[0], y + k * e1[1]), (x + k * (e1[0] + e2[0]), y + k * (e1[1] + e2[1])), (x + k * e2[0], y + k * e2[1])], "none", "teal", 2.8, closed=False)
            f.leader(x + 58, y + 92, x + 11, y + 14, "teal"); f.t(x + 64, y + 96, "90° のまま", 17.5, "teald", True, "l")
            for n in "CD": f.rigid(*v.pt(n), 15)
        f.t(p.cx, 350, "梁だけが曲がり、柱は曲がらない" if pin else "梁が曲がると、柱もいっしょに曲がる", 18, "navy", True); f.t(p.cx, 376, "オレンジ：変形後　灰色：変形前", 15, "slate")
    F.append(f)


def f05():
    f = Fig("sts05_setten_m", 482, "剛節点は曲げを柱へ伝え、ピン節点は伝えません。", "数字は曲げモーメント（kN・m）。スパン6m・高さ4m・柱と梁の曲げにくさが同じ場合です。")
    for p, pin in zip(f.panels(["剛節点の骨組の M図", "ピン節点の骨組の M図"]), (False, True)):
        g, r = portal(pin); s = 44; sc = 1.15; v = f.frame(g, p.cx - 3 * s, 312, s); v.diag(r, "M", sc); v.members(6); v.supports(); f.t(p.cx, 82, "梁に 10 kN/m", 16.5, "orange", True)
        X, Y = v.tip(r, "CD", 3, "M", sc); f.t(X, Y + 18, f"{val(r, 'CD', 'M', 3):g}", 18, "red", True)
        if not pin:
            for n, m, sx in (("C", 0, -1), ("D", 6, 1)): x, y = v.pt(n); f.t(x + sx * 48, y - 18, "22.5", 18, "red", True); f.rigid(x, y, 13)
            xa, xb = v.pt("A")[0], v.pt("B")[0]; f.t(xa + 46, 297, "11.25", 17, "red", True); f.t(xb - 46, 297, "11.25", 17, "red", True)
        else:
            for n, sx in (("C", -1), ("D", 1)): f.t(v.pt(n)[0] + sx * 28, v.pt(n)[1], "0", 18, "red", True); f.t(v.pt(n)[0] + sx * 28, 230, "0", 18, "red", True)
        f.t(p.cx, 348, "柱に曲げは生じない" if pin else "柱にも曲げが生じる", 18, "navy", True); f.t(p.cx, 375, "梁は単純梁と同じ状態" if pin else "そのぶん、梁の中央の曲げは小さい", 16, "slate")
    F.append(f)


def f06():
    f = Fig("sts06_setten_jitsu", 442, "鉄骨の梁では、上下のフランジがつながっているかが見分けの目安です。", "床の重さを受ける梁の端では、曲げは主に、上の引張と下の圧縮の組で柱へ伝わります。")
    for p, ok in zip(f.panels(["剛節点とみなす例（柱と大梁）", "ピン節点とみなす例"], ["t", "n"]), (1, 0)):
        x = p.x0 + 92; yt, yb = 128, 252; f.rect(x - 34, 82, 68, 214, STEEL, "navy", 2.2); f.rect(x - 34, 82, 10, 214, "navy"); f.rect(x + 24, 82, 10, 214, "navy"); f.t(x, 104, "柱", 18, "navy", True)
        if ok:
            for y in (yt, yb - 11): f.rect(x - 24, y, 48, 11, "slate")
        xb = x + 34 + (0 if ok else 14); xe = p.x1 - 26; f.rect(xb, yt, xe - xb, yb - yt, "#f3f6f9", None); f.rect(xb, yt, xe - xb, 11, "navy"); f.rect(xb, yb - 11, xe - xb, 11, "navy"); f.line(xb, yt, xb, yb, "navy", 2)
        f.rect(x + 34, 156, 62, 68, "#c9d6e2", "slate", 1.8)
        for y in (172, 190, 208): f.circle(x + 78, y, 5.5, "orange", None)
        f.t(xe - 74, 190, "梁", 18, "navy", True)
        if ok:
            f.poly([(x + 34, yt), (x + 46, yt), (x + 34, yt + 11)], "red"); f.poly([(x + 34, yb - 11), (x + 46, yb - 11), (x + 34, yb)], "red")
            f.arrow(x + 62, 114, x + 132, 114, "red", 4, 12); f.t(x + 142, 112, "引張", 17, "red", True, "l"); f.arrow(x + 132, 266, x + 62, 266, "purple", 4, 12); f.t(x + 142, 267, "圧縮", 17, "purple", True, "l")
            f.t(p.cx, 318, "フランジは溶接、ウェブはボルト", 18, "teald", True)
        else: f.leader(x + 96, 104, x + 41, 133, "red"); f.t(x + 102, 100, "すき間がある", 17, "red", True, "l"); f.t(p.cx, 318, "ウェブだけをボルトで留める", 18, "navy", True)
        f.t(p.cx, 344, "赤い三角は溶接、オレンジの丸はボルト" if ok else "曲げはほとんど伝わらず、せん断力を伝える", 16, "slate")
    F.append(f)


CASES = [("単純梁", S), ("片持ち梁", [(0, "fix")]), ("両端固定", [(0, "fix"), (6, "fix")]), ("固定＋ローラー", [(0, "fix"), (6, "roller")])]


def f07():
    f = Fig("sts07_yottsu", 500, "支え方を変えるだけで、最大の曲げは 30 から 180 kN・m まで変わります。", "スパン6m・10 kN/m は共通で、M図の縮尺もそろえました。M図は引張側に描いています。")
    ps = f.panels([c[0] for c in CASES], ["n", "r", "t", "n"], gap=18, size=19); sc = 0.78
    for p, (nm, sp) in zip(ps, CASES):
        b = Beam(6, sp, [("w", 0, 6, 10, "10 kN/m")]).solve(); X0, X1 = p.x0 + 26, p.x1 - 26; X = lambda v: X0 + (X1 - X0) * v / 6; bl(f, sp, X0, X1, 128); y = 318
        f.beam_diag(b, X0, X1, y, 1, "M", labels=None, name=False, scale=sc)
        if nm == "片持ち梁": f.t(X0 + 12, y - 180 * sc + 4, "180", 20, "red", True, "l")
        else:
            (mx, xm), _ = b.peak("M"); f.t(X(xm), y + mx * sc + 18, f"{mx:.3g}", 19, "red", True)
            for x, k in sp:
                if k == "fix": m = abs(b.at("M", x, "r" if x < 3 else "l")); f.t(X(x) + (4 if x < 3 else -4), y - m * sc - 15, f"{m:g}", 19, "red", True, "m")
        f.t(p.cx, 400, {"単純梁": "中央が最大", "片持ち梁": "付け根が最大", "両端固定": "両端が最大", "固定＋ローラー": "固定端が最大"}[nm], 17, "navy", True)
    F.append(f)


def f08():
    f = Fig("sts08_katamochi", 430, "固定支点は、横・縦・回転の3つを、反力 H・V・M で受け止めます。", "支点がひとつしかなくても、反力が3つあるので梁を支えられます。")
    a, b = f.panels(["荷重を合力 60 kN にまとめる", "つり合い式を3つ立てる"], ["n", "t"], [1.25, 1])
    X0, X1, y = a.x0 + 130, a.x1 - 40, 206; X = lambda v: X0 + (X1 - X0) * v / 6
    f.udl(X0 + 9, X1, y - 3, 24, w=1.6, c="#e3b894"); f.beam(X0, X1, y); f.support("fix", X0, y, "l"); f.load(X(3), y - 3, 72, "合力 60 kN", w=5.4); f.t(X(5), y - 45, "10 kN/m", 16.5, "orange")
    f.moment(X0 - 46, y - 46, 23, False, c="teal"); f.t(X0 - 88, y - 50, "M", 20, "teald", True); f.react(X0, y + 34, "V", 34, size=20, lside="r"); f.arrow(X0 - 72, y, X0 - 18, y, "teal", 4.2, 12); f.t(X0 - 88, y, "H", 20, "teald", True); f.dim(X0, X(3), 304, "3 m", ext=294); f.dim(X0, X1, 330, "6 m", ext=320); f.t(X0 + 16, y + 20, "A", 19, "navy", True)
    for y, s, e in ((84, "横の力", "H = 0"), (152, "縦の力", "V - 60 = 0"), (250, "A点まわりの回転", "M - 60 \\times 3 = 0")):
        f.t(b.cx, y, s, 16.5, "slate"); f.eq(b.cx, y + 27, e, 20)
    f.eq(b.cx, 208, "V = 60\\,kN", 20, "teald"); f.eq(b.cx, 306, "M = 180\\,kN・m", 20, "teald"); F.append(f)


def f09():
    f = Fig("sts09_naze", 478, "端の回転を止めるために、固定端には曲げモーメントが生じます。", "回転の量と M図は、それぞれ足し算できます。3つの図で、変形も M図も縮尺をそろえています。")
    ps = f.panels(["① 端が自由に回る", "② 端を逆に回し戻す", "③ ①＋②＝両端固定"], ["n", "n", "t"], gap=36, divider=False)
    b1 = Beam(6, S, UW).solve(); b2 = Beam(6, S, [("M", 0, 30), ("M", 6, -30)]).solve(); b3 = Beam(6, [(0, "fix"), (6, "fix")], UW).solve(); yb = 154; mg = 0.3
    for i, (p, b) in enumerate(zip(ps, (b1, b2, b3))):
        X0, X1 = p.x0 + 44, p.x1 - 44
        if i != 1: f.udl(X0 + (9 if i else 0), X1 - (9 if i else 0), yb - 4, 22, "10 kN/m", size=16)
        f.beam(X0, X1, yb, 4, "#b4c1cd")
        f.curve([(X0 + (X1 - X0) * x / 6, yb - v * mg) for x, v in zip(b.x, b.v)], "orange", 3.6)
        if i < 2: f.support("pin", X0, yb + 2, s=0.8); f.support("roller", X1, yb + 2, s=0.8)
        else: f.support("fix", X0, yb, "l", s=0.8); f.support("fix", X1, yb, "r", s=0.8)
        if i == 1: f.moment(X0 - 14, yb, 21, False, c="teal", start=-20, span=200); f.moment(X1 + 14, yb, 21, True, c="teal", start=200, span=200); f.t(X0 + 4, yb - 38, "30", 18, "teald", True); f.t(X1 - 4, yb - 38, "30", 18, "teald", True)
        f.t(p.cx, 226, ("端が傾く", "①と同じ量だけ逆に傾く", "端は傾かない")[i], 17, "navy", True); y = 300
        f.beam_diag(b, X0, X1, y, 1, "M", labels=None, name=False, scale=1.1); f.t(p.x0 + 20, y, "M図", 16, "red", True)
        if i == 0: f.t(p.cx, y + 49.5 + 17, "45", 19, "red", True)
        if i == 1: f.t(p.cx, y - 33 - 15, "30（上側が引張）", 18, "red", True)
        if i == 2: f.t(p.cx, y + 16.5 + 17, "45 − 30 ＝ 15", 18, "red", True); f.t(X0 + 6, y - 48, "30", 19, "red", True); f.t(X1 - 6, y - 48, "30", 19, "red", True)
    f.t((ps[0].x1 + ps[1].x0) / 2, 226, "＋", 26, "navy", True); f.t((ps[1].x1 + ps[2].x0) / 2, 226, "＝", 26, "navy", True); F.append(f)


def f10():
    f = Fig("sts10_hankotei", 448, "実際の端部は、ピンと固定の「間」にあります。", "等分布荷重で左右の端が同じ条件なら、端と中央の値の合計は 45 kN・m のままです。")
    ps = f.panels(["ピン（自由に回る）", "回転ばね（少し回る）", "固定（回らない）"], ["n", "t", "n"]); bs = [Beam(6, S, UW).solve(), Beam(6, S, UW + [("M", 0, 15), ("M", 6, -15)]).solve(), Beam(6, [(0, "fix"), (6, "fix")], UW).solve()]
    for i, (p, b) in enumerate(zip(ps, bs)):
        X0, X1 = p.x0 + 44, p.x1 - 44; f.udl(X0 + (9 if i == 2 else 0), X1 - (9 if i == 2 else 0), 135, 24, "10 kN/m", size=17); f.beam(X0, X1, 138)
        if i < 2: f.support("pin", X0, 141, s=0.9); f.support("roller", X1, 141, s=0.9)
        else: f.support("fix", X0, 138, "l", s=0.85); f.support("fix", X1, 138, "r", s=0.85)
        if i == 1: wavy_spring(f, X0 - 24, 142, r=15); wavy_spring(f, X1 + 24, 142, r=15)
        y = 254; f.beam_diag(b, X0, X1, y, 1, "M", labels=None, name=False, scale=1.1); m = round(b.at("M", 3), 6); e = round(abs(b.at("M", 0)), 6); f.t(p.cx, y + m * 1.1 + 18, f"{m:g}", 19, "red", True)
        for x, d in ((X0, -4), (X1, 4)): f.t(x + d, y - e * 1.1 - 16, f"{e:g}", 19, "red", True)
        f.t(p.cx, 346, f"端 {e:g} ＋ 中央 {m:g} ＝ 45", 17.5, "navy", True)
    F.append(f)


def f11():
    f = Fig("sts11_kazu", 430, "平面の1本の梁なら、まず反力が3つあるかを数えます。", "3は、横・縦・回転のつり合い式の数です。この判定は、反力の並び方がよい場合です。")
    ps = f.panels(["反力2つ：不安定", "反力3つ：静定", "反力4つ：不静定"], ["r", "t", "n"])
    for i, (p, ks) in enumerate(zip(ps, (("roller", "roller"), ("pin", "roller"), ("pin", "pin")))):
        X0, X1, y = p.x0 + 62, p.x1 - 62, 128; f.beam(X0, X1, y)
        if i == 0: f.beam(X0 + 30, X1 + 30, y - 24, 4, "orange"); f.arrow(p.cx + 40, y - 42, p.cx + 104, y - 42, "orange", 4, 12); f.t(p.cx - 26, y - 44, "動いたあと", 16, "orange", True)
        n = 0; cs = "①②③④"
        for x, k in ((X0, ks[0]), (X1, ks[1])):
            lo = f.support(k, x, y + 3); f.react(x, 172, None, 32); lab = cs[n]; n += 1; f.t(x + 17, 196, lab, 20, "teald", True)
            if k == "pin":
                s = -1 if x == X0 else 1; f.arrow(x + s * 54, y + 0, x + s * 12, y, "teal", 4.2, 12); f.t(x + s * 34, y + 21, cs[n], 20, "teald", True); n += 1
        f.t(p.cx, 246, ("横に押すと動く", "動かない", "動かない")[i], 19, "red" if i == 0 else "teald", True)
        f.lines(p.cx, 280, (["横の動きを止める", "支点がない"], ["つり合い式3つで", "反力がすべて求まる"], ["式が1つ足りないので", "変形の条件も使う"])[i], 16.5, "slate")
    F.append(f)


def f12():
    f = Fig("sts12_narabi", 440, "反力が3つあっても、並び方が悪いと骨組は動いてしまいます。", "緑の点線は反力の作用線（力の矢印を延長した線）です。全部が平行、または1点で交わると危険です。", tone="r")
    a, b = f.panels(["3つとも平行", "3つともA点で交わる"], ["r", "r"]); y = 150
    X0, X1 = a.x0 + 80, a.x1 - 90
    for x in (X0, (X0 + X1) / 2, X1): f.line(x, 92, x, 262, "teal", 1.8, "7 5")
    f.beam(X0, X1, y); f.beam(X0 + 36, X1 + 36, y - 20, 4, "orange")
    for x in (X0, (X0 + X1) / 2, X1): f.support("roller", x, y + 3); f.react(x, y + 46, None, 36)
    f.arrow(X1 - 86, 108, X1 - 16, 108, "orange", 4, 12); f.t(X0 + 72, 107, "動いたあと", 16, "orange", True); f.t(a.cx, 292, "横に滑る", 20, "red", True); f.t(a.cx, 322, "横向きの反力がひとつもない", 17, "slate")
    X0, X1 = b.x0 + 90, b.x1 - 110; L = X1 - X0
    f.line(X0 - 80, y, X1 + 100, y, "teal", 1.8, "7 5"); f.line(X0, 84, X0, 262, "teal", 1.8, "7 5"); th = 0.24
    f.line(X0, y, X0 + L * math.cos(th), y + L * math.sin(th), "orange", 4.5); f.beam(X0, X1, y); f.t(X0 + 172, 226, "動いたあと", 16, "orange", True); f.load((X0 + X1) / 2, y - 3, 36, "荷重"); f.support("pin", X0, y + 3); side_roller(f, X1 + 1, y); f.react(X0, y + 36, None, 36); f.arrow(X0 - 62, y, X0 - 14, y, "teal", 4.2, 12)
    f.arrow(X1 + 94, y, X1 + 48, y, "teal", 4.2, 12); f.t(X0 - 20, y - 24, "A", 20, "navy", True); f.t(b.cx, 292, "A点を中心に回る", 20, "red", True); f.t(b.cx, 322, "A点まわりの回転を止める反力がない", 17, "slate"); F.append(f)


def f13():
    f = Fig("sts13_machigai", 470, "反力は、「止めた動き」の分だけ描きます。", "止めていない動きに反力を描くのも、止めた動きの反力を忘れるのも間違いです。")
    ps = f.panels(["ローラーの水平反力", "ピンのモーメント反力", "固定端のモーメント反力"]); y1, y2 = 120, 276
    for p in ps: f.cross(p.x0 + 20, 92, 7); f.check(p.x0 + 20, 240, 9); f.line(p.x0 + 6, 216, p.x1 - 6, 216, "line", 1.3)
    p = ps[0]; X0, X1 = p.x0 + 90, p.x1 - 78
    for y, bad in ((y1, 1), (y2, 0)):
        f.beam(X0, X1, y, 6); f.support("pin", X0, y + 3, s=0.85); f.support("roller", X1, y + 3, s=0.85); f.arrow(X1 + 6, y, X1 + 46, y, "orange", 4.2, 12); f.t(X1 + 58, y, "P", 17, "orange", True); f.arrow(X0 - 8, y, X0 - 50, y, "teal", 4, 11)
        if bad: f.arrow(X1 + 54, y + 26, X1 + 20, y + 26, "red", 4, 11)
        else: f.t(X0 - 64, y, "P", 17, "teald", True)
    f.t(p.cx, 192, "ローラーにも描いてしまう", 16, "slate"); f.t(p.cx, 354, "水平反力はピン側だけ", 17.5, "teald", True)
    p = ps[1]; X0, X1 = p.x0 + 92, p.x1 - 44
    for y, bad in ((y1, 1), (y2, 0)):
        f.beam(X0, X1, y, 6); f.support("pin", X0, y + 3, s=0.85)
        if bad: f.moment(X0 - 34, y, 21, False, c="red"); f.t(X0 - 34, y, "M", 16, "red", True)
        else: f.react(X0, y + 28, "V", 24, lside="r"); f.arrow(X0 - 54, y, X0 - 10, y, "teal", 4, 11); f.t(X0 - 66, y, "H", 17, "teald", True)
        f.line(X1, y - 14, X1, y + 14, "slate", 1.6, "4 3")
    f.t(p.cx, 192, "M を描いてしまう", 16, "slate"); f.t(p.cx, 354, "描くのは H と V だけ", 17.5, "teald", True)
    p = ps[2]; X0, X1 = p.x0 + 112, p.x1 - 36
    for y, bad in ((y1, 1), (y2, 0)):
        f.beam(X0, X1, y, 6); f.support("fix", X0, y, "l", s=0.75); f.load(X1 - 4, y - 3, 24, c="orange"); f.react(X0, y + 23, "V", 24, lside="r"); f.arrow(X0 - 60, y, X0 - 16, y, "teal", 4, 11); f.t(X0 - 72, y, "H", 17, "teald", True)
        if not bad: f.moment(X0 - 40, y - 32, 20, False, c="teal"); f.t(X0 - 40, y - 32, "M", 16, "teald", True)
    f.t(p.cx, 192, "H と V だけで済ませる", 16, "slate"); f.t(p.cx, 354, "H・V・M の3つを描く", 17.5, "teald", True); F.append(f)


def qframe():
    g = Frame().node("A", 0, 0).node("B", 6, 0).member("m", "A", "B").support("A", "pin").support("B", "roller").pload("m", 3, 20).nodal("B", fx=10); return g, g.solve()


def f14():
    f = Fig("sts14_mondai", 288); f.panels("練習問題：A点とB点の反力をすべて求めよう", ["o"], bottom=288); X0, X1, y = 240, 700, 164
    f.load(470, y - 3, 46, "20 kN"); f.beam(X0, X1, y); f.support("pin", X0, y + 3); f.support("roller", X1, y + 3); f.arrow(X1 + 8, y, X1 + 72, y, "orange", 4.6, 13); f.t(X1 + 82, y, "10 kN", 18, "orange", True, "l"); f.t(X0, y - 24, "A", 20, "navy", True); f.t(X1, y - 24, "B", 20, "navy", True)
    f.dim(X0, 470, 244, "3 m", ext=232); f.dim(470, X1, 244, "3 m", ext=232); F.append(f)


def f15():
    f = Fig("sts15_kaitou", 520, "横の力 10 kN はピンのA点だけが受け、縦の力は 10 kN ずつ分け合います。", "確かめ：横は 10 − 10 ＝ 0、縦は 10 ＋ 10 − 20 ＝ 0 で、つり合っています。")
    g, r = qframe(); X0, s, y = 240, 460 / 6, 86; X1 = 700; f.line(470, 96, 470, 380, "slate", 1.3, "5 5")
    f.load(470, y - 3, 40, "20 kN", lside="r"); f.beam(X0, X1, y); f.support("pin", X0, y + 3); f.support("roller", X1, y + 3); f.arrow(X1 + 8, y, X1 + 66, y, "orange", 4.6, 13); f.t(X1 + 76, y, "10 kN（荷重）", 17, "orange", True, "l"); f.t(X0 + 18, y - 20, "A", 20, "navy", True); f.t(X1 - 18, y - 20, "B", 20, "navy", True)
    f.react(X0, 122, "10 kN", 28); f.react(X1, 132, "10 kN", 28); f.arrow(X0 - 10, y, X0 - 66, y, "teal", 4.4, 13); f.t(X0 - 76, y, "10 kN", 17, "teald", True, "r")
    v = f.frame(g, X0, 262, s); v.diag(r, "N", 3); f.line(X0, 262, X1, 262, "navy", 2.6); f.t(X0 - 16, 247, "N図", 18, "purple", True, "r"); f.t(585, 247, "＋10 kN（引張）", 17, "purple", True)
    v = f.frame(g, X0, 336, s); v.diag(r, "M", 1.7); f.line(X0, 336, X1, 336, "navy", 2.6); f.t(X0 - 16, 336, "M図", 18, "red", True, "r"); f.t(470, 336 + 51 + 17, "10 × 3 ＝ 30 kN・m", 17, "red", True); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13, f14, f15): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
