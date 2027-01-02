# -*- coding: utf-8 -*-
"""溶接の種類 — 図版"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *; from ks import *
F = []
WC = "#b24d0c"; HOT = "#ff9a3c"; ARC = "#ffd84d"; SLAG = "#8d7b6a"; GASC = "#cfe6f5"; FLUX = "#d9c9a8"; WIRE = "#b9c5d1"


class Fig(Fig):
    """数式の記号の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("×", "\\,×\\,").replace("=", "\\,=\\,").replace("≒", "\\,≒\\,").replace("÷", "\\,÷\\,"), *a, **k)


def arc(f, x, y, h=16, w=13, rot=0):
    """アーク（放電）。(x,y)=電極の先、h=長さ、rot=向き(度。0で下向き)"""
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); R = lambda a, b: (x + a * c - b * s, y + a * s + b * c)
    f.poly([R(-w * .28, 0), R(w * .28, 0), R(w, h), R(-w, h)], ARC, "#e0a800", 1.2); [f.line(*R(d, h * .5), *R(d * 1.9, h * .85), "#e0a800", 1.5) for d in (-w * 1.0, w * 1.0)]


def rod(f, x, y, L, rot=0, w=9, coat=0, hold=False):
    """電極（棒・ワイヤ）。(x,y)=先端、上へ L、rot=傾き(度。正で右へ倒す)、coat=被覆の厚さ"""
    a = math.radians(rot); u, m = (math.sin(a), -math.cos(a)), (math.cos(a), math.sin(a)); R = lambda s, t: (x + u[0] * s + m[0] * t, y + u[1] * s + m[1] * t)
    if coat: [f.poly([R(4, k * w / 2), R(4, k * (w / 2 + coat)), R(L, k * (w / 2 + coat)), R(L, k * w / 2)], "#eadbb9", "navy", 1.4) for k in (-1, 1)]
    f.poly([R(0, -w / 2), R(0, w / 2), R(L + (14 if coat else 0), w / 2), R(L + (14 if coat else 0), -w / 2)], WIRE, "navy", 1.6)
    if hold: f.poly([R(L - 4, -13), R(L + 24, -13), R(L + 24, 13), R(L - 4, 13)], "#5b6b7c", "navy", 1.8); f.poly([R(L + 24, -8), R(L + 92, -8), R(L + 92, 8), R(L + 24, 8)], "#e6a15c", "navy", 1.8)
    return R


def nozzle(f, x, y, rot=0, s=1.0, L=78):
    """ガスを流すノズルとワイヤ。(x,y)=ワイヤの先端"""
    a = math.radians(rot); u, m = (math.sin(a), -math.cos(a)), (math.cos(a), math.sin(a)); R = lambda q, t: (x + s * (u[0] * q + m[0] * t), y + s * (u[1] * q + m[1] * t))
    f.poly([R(0, -2.6), R(0, 2.6), R(L + 20, 2.6), R(L + 20, -2.6)], WIRE, "navy", 1.3); [f.poly([R(20, k * 15), R(20, k * 21), R(L, k * 21), R(L, k * 15)], "#e6a15c", "navy", 1.6) for k in (-1, 1)]; f.poly([R(L, -21), R(L, 21), R(L + 34, 15), R(L + 34, -15)], "#5b6b7c", "navy", 1.8); f.poly([R(30, -7), R(30, 7), R(L, 7), R(L, -7)], "#c98a5a", "navy", 1.3)
    return R


def f01():
    f = Fig("yst01_toha", 446, "溶接は、鋼材の一部を溶かして、冷えて固まったときに1枚にするつなぎ方です。", "鉄骨でよく使う、アーク溶接の様子です。板の切り口を見ています。")
    ps = f.panels(["① 放電させる", "② 溶けて混ざる", "③ 冷えて1枚になる"], ["n", "o", "t"]); y, t = 196, 52
    for k, p in enumerate(ps):
        x = p.cx; L = 112
        if k < 2: groove(f, x, y, t, "V", L=L, gap=8, ang=32, face=4, weld=False)
        else: groove(f, x, y, t, "V", L=L, gap=8, ang=32, face=4)
        if k == 0: rod(f, x, y + 16, 94, 0, 10); arc(f, x, y + 17, 17, 11); f.t(x - 78, 104, "電極", 17, "navy", True); f.leader(x - 56, 106, x - 6, 118); f.t(x + 82, 156, "アーク", 18, WC, True); f.leader(x + 54, 164, x + 13, y + 24, WC)
        if k == 1: f.poly([(x - 5, y + t), (x + 5, y + t), (x + 25, y + 18), (x - 25, y + 18)], HOT, "#d9480f", 2); rod(f, x, y - 2, 76, 0, 10); arc(f, x, y - 1, 18, 11); f.circle(x + 3, y + 8, 4, "#ff7a1a", None); f.t(x, 276, "溶けた金属", 18, WC, True); f.leader(x, 265, x, y + 38, WC)
        if k == 2: f.t(x, 130, "溶接金属", 18, WC, True); f.leader(x, 141, x, y + 12, WC)
        f.t(x - 76, y + t / 2, "母材", 17, "navy", True); f.t(x + 76, y + t / 2, "母材", 17, "navy", True)
        f.t(x, 318, ("強い放電の熱で、鋼材を溶かす", "電極と母材が、溶けて一体になる", "固まると、力を伝えられる")[k], 16.5, "navy", True)
    F.append(f)


def f02():
    f = Fig("yst02_mikata", 440, "溶接の種類は、「方法」「継目」「継手」の3つの見方で分けます。", "例：半自動溶接（方法）で、T継手（継手）を、隅肉溶接（継目）でつなぐ。")
    a, b, c = f.panels(["方法", "継目（つぎめ）", "継手（つぎて）"], ["o", "t", "n"])
    f.rect(a.cx - 104, 216, 208, 22, STEEL, "navy", 2); f.poly([(a.cx - 104, 216), (a.cx - 104, 209), (a.cx - 4, 209), (a.cx + 8, 216)], WELD, WC, 1.5); nozzle(f, a.cx + 12, 200, 20, .92, 70); arc(f, a.cx + 12, 200, 15, 9); f.t(a.cx, 272, "どうやって溶かすか", 18, WC, True); f.t(a.cx, 304, "手溶接・半自動溶接", 16.5, "navy"); f.t(a.cx, 328, "自動溶接・スタッド溶接", 16.5, "navy")
    groove(f, b.cx - 72, 150, 34, "V", L=62, gap=6, ang=30, face=3); x = b.cx + 78; f.rect(x - 58, 184, 116, 20, STEEL, "navy", 2); f.rect(x - 10, 110, 20, 74, STEEL, "navy", 2); fillet(f, x + 10, 184, 22, "ne"); fillet(f, x - 10, 184, 22, "nw"); f.t(b.cx - 72, 226, "溝を満たす", 15.5, "slate"); f.t(x, 226, "隅に盛る", 15.5, "slate"); f.t(b.cx, 272, "どこを溶かして埋めるか", 18, "teald", True); f.t(b.cx, 304, "完全溶込み溶接", 16.5, "navy"); f.t(b.cx, 328, "部分溶込み溶接・隅肉溶接", 16.5, "navy")
    x = c.cx; f.rect(x - 130, 130, 56, 16, STEEL, "navy", 2); f.rect(x - 70, 130, 56, 16, "#dfe6ee", "navy", 2); f.rect(x + 12, 184, 104, 16, STEEL, "navy", 2); f.rect(x + 56, 116, 16, 68, "#dfe6ee", "navy", 2); f.rect(x - 130, 184, 76, 16, STEEL, "navy", 2); f.rect(x - 96, 168, 76, 16, "#dfe6ee", "navy", 2); f.t(c.cx, 272, "板をどう合わせるか", 18, "navy", True); f.t(c.cx, 304, "突合せ継手・T継手", 16.5, "navy"); f.t(c.cx, 328, "重ね継手・角継手", 16.5, "navy"); F.append(f)


def f03():
    f = Fig("yst03_teyousetsu", 484, "手溶接（被覆アーク溶接）では、棒の被覆が溶けて、ガスとスラグで守ります。", "「手溶接」と呼ばれるのは、棒を人の手で動かし、短くなったら取り替えるためです。")
    a, b = f.panels(["道具", "棒の先を拡大した図"], ["n", "o"], [1, 1.45]); y = 304; f.rect(a.cx - 128, y, 256, 24, STEEL, "navy", 2); f.poly([(a.cx - 128, y), (a.cx - 128, y - 7), (a.cx - 62, y - 7), (a.cx - 48, y)], WELD, WC, 1.5); rod(f, a.cx - 44, y - 8, 116, 30, 5, 3, hold=True); arc(f, a.cx - 44, y - 8, 9, 6, 0); f.t(a.cx - 68, 148, "溶接棒", 17.5, "navy", True); f.leader(a.cx - 44, 158, a.cx - 4, y - 74); f.t(a.cx + 126, 176, "ホルダー", 17.5, "navy", True); f.leader(a.cx + 92, 170, a.cx + 50, 150); f.t(a.cx, 360, "軽い道具で、場所を選ばない", 17, "navy", True)
    x, y = b.cx + 30, 290; f.rect(b.x0 + 24, y, b.w - 48, 50, STEEL, "navy", 2); f.ellipse(x - 2, y - 32, 84, 46, GASC, None); f.poly([(b.x0 + 24, y), (b.x0 + 24, y - 22), (x - 60, y - 22), (x - 34, y - 4), (x - 34, y)], SLAG, "navy", 1.4); f.poly([(b.x0 + 24, y + 10), (b.x0 + 24, y - 14), (x - 64, y - 14), (x - 36, y), (x - 40, y + 12)], WELD, WC, 1.5); f.path(f"M {x - 42} {y - 2} Q {x - 34} {y + 24} {x + 4} {y + 20} Q {x + 24} {y + 14} {x + 26} {y} Z", "#d9480f", 1.8, HOT)
    R = rod(f, x + 2, y - 22, 128, 22, 14, 12); arc(f, x + 2, y - 21, 20, 13, 0); f.circle(x + 1, y - 7, 4.4, "#ff7a1a", None)
    f.t(b.x1 - 62, 190, "被覆剤", 18, "navy", True); f.leader(b.x1 - 92, 192, *R(74, 15)); f.t(x - 20, 112, "心線（溶ける針金）", 17, "navy", True); f.leader(x + 2, 123, *R(104, -3)); f.t(x - 106, 200, "ガス", 18, "blue", True); f.leader(x - 86, 208, x - 62, y - 46, "blue"); f.t(x - 186, 236, "スラグ（固まったかす）", 16.5, "#6d5c4c", True); f.leader(x - 186, 247, x - 176, y - 20, "#6d5c4c"); f.t(x - 130, 366, "溶接金属", 17.5, WC, True); f.leader(x - 130, 355, x - 120, y, WC); f.t(x + 30, 366, "溶けた金属", 17.5, WC, True); f.leader(x + 26, 355, x + 4, y + 14, WC); F.append(f)


def f04():
    f = Fig("yst04_hanjidou", 480, "半自動溶接では、ワイヤが自動で出て、まわりに流すガスが溶けた金属を守ります。", "風でガスが飛ばされると、空気が入り、小さな穴（ブローホール）ができやすくなります。")
    a, b = f.panels(["風がないとき", "風が強いとき"], ["t", "r"])
    for k, p in enumerate((a, b)):
        x, y = p.cx - 10, 292; f.rect(p.x0 + 30, y, p.w - 60, 40, STEEL, "navy", 2)
        if k == 0: f.poly([(x - 20, y - 50), (x + 20, y - 50), (x + 62, y), (x - 62, y)], GASC, None)
        else: f.poly([(x - 20, y - 50), (x + 20, y - 50), (x - 58, y - 4), (x - 128, y - 22)], GASC, None, op=.9)
        f.poly([(p.x0 + 30, y + 8), (p.x0 + 30, y - 12), (x - 44, y - 12), (x - 22, y), (x - 26, y + 9)], WELD, WC, 1.5); f.path(f"M {x - 26} {y} Q {x - 20} {y + 20} {x + 2} {y + 17} Q {x + 18} {y + 12} {x + 20} {y} Z", "#d9480f", 1.8, HOT); nozzle(f, x, y - 22, 0, 1.3, 78); arc(f, x, y - 22, 19, 10)
        if k: [f.circle(u, v, 4.2, "white", "red", 2) for u, v in ((x - 62, y - 3), (x - 88, y + 1), (x - 112, y - 4), (x - 138, y))]; [f.arrow(x + 152, yy, x + 92, yy, "blue", 4, 12) for yy in (196, 222, 248)]; f.t(x + 124, 170, "風", 19, "blue", True); f.t(x - 130, 366, "ブローホール", 17.5, "red", True); f.leader(x - 124, 355, x - 112, y + 2, "red"); f.t(x + 86, 366, "ガスが流される", 17, "navy", True)
        else: f.t(x + 128, 244, "ワイヤ", 18, "navy", True); f.leader(x + 98, 246, x + 4, y - 36); f.t(x + 128, 190, "ノズル", 18, "navy", True); f.leader(x + 98, 192, x + 28, 204); f.t(x - 128, 196, "炭酸ガスなど", 17, "blue", True); f.leader(x - 84, 206, x - 30, y - 34, "blue"); f.t(x, 366, "ガスが空気をさえぎる", 17.5, "teald", True)
    F.append(f)


def f05():
    f = Fig("yst05_submerge", 490, "サブマージアーク溶接は、粉の中でアークを出しながら、機械が自動で進みます。", "「サブマージ」は、もぐるという意味です。まっすぐで長い溶接に向いています。")
    a, b = f.panels(["横から見た図", "使う所の例（切り口）"], ["n", "t"], [1.7, 1]); y = 312; x0, x1 = a.x0 + 24, a.x1 - 24; f.rect(x0, y, x1 - x0, 34, STEEL, "navy", 2); xa = a.cx + 40
    f.poly([(x0, y + 8), (x0, y - 10), (xa - 30, y - 10), (xa - 8, y + 2), (xa - 12, y + 9)], WELD, WC, 1.5); f.poly([(x0 + 76, y - 10), (x0 + 96, y - 18), (xa - 40, y - 18), (xa - 30, y - 10)], SLAG, "navy", 1.2); f.poly([(xa - 96, y - 18), (xa - 70, y - 42), (xa + 74, y - 42), (xa + 112, y), (xa + 22, y), (xa - 14, y - 2), (xa - 34, y - 16)], FLUX, "#a68f5f", 1.6); f.path(f"M {xa - 18} {y} Q {xa - 12} {y + 20} {xa + 6} {y + 17} Q {xa + 20} {y + 12} {xa + 22} {y} Z", "#d9480f", 1.6, HOT); arc(f, xa + 4, y - 15, 14, 9)
    f.rect(xa + 1, y - 128, 6, 114, WIRE, "navy", 1.4); f.rect(xa - 62, y - 168, 190, 62, "#dbe3ec", "navy", 2.2, 6); [f.circle(xa + d, y - 104, 9, "#5b6b7c", "navy", 1.6) for d in (-44, 110)]; f.circle(xa - 20, y - 190, 27, "white", "navy", 2.2); f.circle(xa - 20, y - 190, 9, WIRE, "navy", 1.6); f.path(f"M {xa + 6} {y - 184} Q {xa + 8} {y - 176} {xa + 4} {y - 168}", "navy", 2); f.poly([(xa + 48, y - 206), (xa + 104, y - 206), (xa + 86, y - 168), (xa + 66, y - 168)], FLUX, "navy", 1.8); f.rect(xa + 72, y - 106, 8, 62, FLUX, "navy", 1.3)
    f.arrow(xa + 148, y - 138, xa + 206, y - 138, "teal", 5.5, 15); f.t(xa + 176, y - 164, "自動で進む", 17, "teald", True); f.t(xa + 176, y - 200, "粉の入れ物", 16.5, "navy"); f.leader(xa + 134, y - 200, xa + 98, y - 194); f.t(xa - 104, y - 190, "ワイヤ", 17.5, "navy", True); f.leader(xa - 76, y - 190, xa - 46, y - 190); f.t(xa - 142, y - 74, "粉（フラックス）", 17, "#8a6d2f", True); f.leader(xa - 118, y - 63, xa - 62, y - 32, "#a68f5f"); f.t(x0 + 40, 374, "溶接金属", 17, WC, True); f.leader(x0 + 40, 363, x0 + 34, y, WC); f.t(xa + 20, 374, "アークは粉の中で見えない", 17, WC, True); f.leader(xa + 10, 363, xa + 5, y + 14, WC)
    cx, cy, H, B, tw, tf = b.cx, 206, 186, 150, 13, 18; f.rect(cx - B / 2, cy - H / 2, B, tf, STEEL, "navy", 2); f.rect(cx - B / 2, cy + H / 2 - tf, B, tf, STEEL, "navy", 2); f.rect(cx - tw / 2, cy - H / 2 + tf, tw, H - 2 * tf, "#dfe6ee", "navy", 2)
    for sx, q1, q2 in ((1, "se", "ne"), (-1, "sw", "nw")): fillet(f, cx + sx * tw / 2, cy - H / 2 + tf, 17, q1); fillet(f, cx + sx * tw / 2, cy + H / 2 - tf, 17, q2)
    f.t(b.cx, 336, "板を組み立てた", 17, "navy", True); f.t(b.cx, 361, "H形鋼の、4か所の隅", 17, "navy", True); f.leader(cx + 62, 180, cx + 22, cy - H / 2 + tf + 10, WC); f.t(cx + 68, 196, "溶接", 17, WC, True); F.append(f)


def f06():
    f = Fig("yst06_stud", 452, "スタッド溶接は、ピンの先と鋼材を一瞬で溶かし、押し込んでつなぎます。", "付け根の全周にできる盛り上がり（カラー）が、うまく付いた印です。")
    ps = f.panels(["① 当てる", "② 放電させる", "③ 押し込む", "④ 出来上がり"], ["n", "o", "o", "t"], size=19.5); y = 292
    for k, p in enumerate(ps):
        x = p.cx; f.rect(p.x0 + 14, y, p.w - 28, 24, STEEL, "navy", 2); up = (0, 20, -7, -5)[k]; yb = y - up; L = 92
        if k in (1, 2): f.path(f"M {x - 19} {y} Q {x} {y + 17} {x + 19} {y} Z", "#d9480f", 1.6, HOT)
        f.rect(x - 11, yb - L, 22, L - (0 if k < 2 else -2), "#dbe3ec", "navy", 2); f.rect(x - 20, yb - L - 15, 40, 15, "#dbe3ec", "navy", 2)
        if k == 1: f.poly([(x - 9, yb), (x + 9, yb), (x + 17, y + 2), (x - 17, y + 2)], ARC, "#e0a800", 1.3)
        if k < 3: [f.poly([(x + s * 17, y), (x + s * 31, y), (x + s * 31, y - 25), (x + s * 17, y - 25)], "#f3ead8", "#a68f5f", 1.8) for s in (-1, 1)]; f.rect(x - 26, 118, 52, yb - L - 118 + 20, "#5b6b7c", "navy", 2, 4)
        else: f.path(f"M {x - 23} {y} Q {x - 21} {y - 13} {x - 11} {y - 13} L {x + 11} {y - 13} Q {x + 21} {y - 13} {x + 23} {y} Z", WC, 1.6, WELD); f.t(x + 58, 232, "カラー", 17.5, WC, True); f.leader(x + 54, 243, x + 21, y - 6, WC); f.t(x, 156, "頭付きスタッド", 17, "navy", True); f.leader(x, 167, x, yb - L - 16)
        if k == 0: f.t(x - 66, 150, "溶接ガン", 16, "navy", True); f.leader(x - 33, 152, x - 27, 156); f.t(x - 66, 228, "囲いの輪", 16, "#8a6d2f", True); f.leader(x - 56, 239, x - 30, y - 16, "#a68f5f")
        if k == 1: f.arrow(x - 56, 232, x - 56, 196, "teal", 4.5, 12); f.t(x + 66, 246, "アーク", 17, WC, True); f.leader(x + 50, 256, x + 14, y - 6, WC)
        if k == 2: f.arrow(x - 56, 196, x - 56, 232, "teal", 4.5, 12)
        f.t(x, 342, ("ピンを鋼材に立てる", "少し浮かせて溶かす", "溶けた所へ押す", "輪を割って外す")[k], 16.5, "navy", True)
    F.append(f)


def tee(f, x, y, k, t=24, H=92, L=92, s=1.0):
    """T継手の切り口。k: 0=完全溶込み 1=部分溶込み 2=隅肉。(x,y)=立てた板の中心と、下の板の上面"""
    h = t; f.rect(x - L, y, 2 * L, 28 * s, STEEL, "navy", 2)
    if k == 0: f.poly([(x - h, y - 40 * s), (x, y - 13 * s), (x + h, y - 40 * s), (x + h, y - H), (x - h, y - H)], "#dfe6ee", "navy", 2); f.poly([(x - h, y - 40 * s), (x, y - 13 * s), (x + h, y - 40 * s), (x + h + 12 * s, y), (x - h - 12 * s, y)], WELD, WC, 1.7)
    elif k == 1:
        f.poly([(x - h, y - 23 * s), (x - 9 * s, y), (x + 9 * s, y), (x + h, y - 23 * s), (x + h, y - H), (x - h, y - H)], "#dfe6ee", "navy", 2)
        for q in (-1, 1): f.poly([(x + q * h, y - 23 * s), (x + q * 9 * s, y), (x + q * (h + 12 * s), y)], WELD, WC, 1.7)
        f.line(x - 9 * s, y, x + 9 * s, y, "red", 5)
    else: f.rect(x - h, y - H, 2 * h, H, "#dfe6ee", "navy", 2); fillet(f, x + h, y, 30 * s, "ne"); fillet(f, x - h, y, 30 * s, "nw"); f.line(x - h, y, x + h, y, "red", 5)


def f07():
    f = Fig("yst07_tsugime", 464, "継目の種類で、力が通る断面と、使ってよい場所が変わります。", "T継手の切り口です。赤い線は、溶けずに残った合わせ目です。")
    ps = f.panels(["完全溶込み溶接", "部分溶込み溶接", "隅肉溶接"], ["t", "n", "o"])
    for k, p in enumerate(ps):
        tee(f, p.cx, 214, k, 24, 104, 104, 1.1); f.t(p.cx, 274, ("板の厚さを、全部溶かす", "板の厚さの、一部を溶かす", "板を削らず、外側に盛る")[k], 17.5, ("teald", "navy", WC)[k], True); f.t(p.cx, 312, ("使う所", "使う所", "使う所")[k], 15.5, "slate"); f.t(p.cx, 340, ("梁のフランジと柱など", "圧縮が主な、厚い板など", "ウェブ、ガセットなど")[k], 17, "navy", True); f.t(p.cx, 364, ("大きな引張がかかる所", "大きな引張には向かない", "主にせん断がかかる所")[k], 16.5, "navy")
    F.append(f)


def f08():
    f = Fig("yst08_tsugite", 420, "継手の名前は、板と板の合わせ方で決まります。", "板の切り口です。オレンジ色の所が溶接です。")
    ps = f.panels(["突合せ継手", "T継手", "十字継手", "重ね継手", "角継手"], ["n"] * 5, size=18.5, gap=14); y = 196
    for k, p in enumerate(ps):
        x = p.cx
        if k == 0: groove(f, x, y - 14, 26, "V", L=72, gap=5, ang=30, face=3)
        if k == 1: f.rect(x - 64, y, 128, 22, STEEL, "navy", 2); f.rect(x - 11, y - 78, 22, 78, "#dfe6ee", "navy", 2); fillet(f, x + 11, y, 17, "ne"); fillet(f, x - 11, y, 17, "nw")
        if k == 2: f.rect(x - 10, y - 74, 20, 148, STEEL, "navy", 2); [f.rect(*q, "#dfe6ee", "navy", 2) for q in ((x - 70, y - 11, 60, 22), (x + 10, y - 11, 60, 22))]; [fillet(f, x + s * 10, y + v * 11, 15, d) for s, v, d in ((1, -1, "ne"), (1, 1, "se"), (-1, -1, "nw"), (-1, 1, "sw"))]
        if k == 3: f.rect(x - 66, y, 92, 20, STEEL, "navy", 2); f.rect(x - 26, y - 20, 92, 20, "#dfe6ee", "navy", 2); fillet(f, x - 26, y, 18, "nw"); fillet(f, x + 26, y, 18, "se")
        if k == 4: f.rect(x - 44, y - 62, 22, 106, STEEL, "navy", 2); f.rect(x - 22, y + 4, 82, 22, "#dfe6ee", "navy", 2); fillet(f, x - 22, y + 4, 17, "ne"); fillet(f, x - 22, y + 26, 17, "se")
        f.t(x, 292, ("2枚を1枚に延ばす", "直角に立てる", "両側から当てる", "重ねて留める", "L字に合わせる")[k], 16.5, "navy", True)
    F.append(f)


def f09():
    f = Fig("yst09_nagasa", 470, "同じ 100 kN を伝えるのに、隅肉溶接は、約3.7倍の長さが要ります。", "400 N/mm^2 級の鋼材、長期の場合です。隅肉溶接は、1本で受けるとしました。")
    f.panels("100 kN を伝えるのに必要な溶接の長さ", ["n"], divider=False); s, x0 = 1.9, 340
    for k, (nm, L, c, cc) in enumerate((("完全溶込み溶接", 72, "teal", "teald"), ("隅肉溶接", 265, "orange", WC))):
        y = 138 + k * 138; f.t(150, y - 32, nm, 19, cc, True); f.t(150, y - 6, ("板の厚さ 9 mm", "サイズ 6 mm")[k], 16.5, "navy"); f.t(150, y + 18, ("引張 156 N/mm^2", "せん断 90 N/mm^2")[k], 16.5, "slate"); f.rect(x0, y - 22, L * s, 44, "#f2a65a" if k else "#7cc8b8", cc, 2.2); f.dim(x0, x0 + L * s, y + 44, f"{L} mm", cc, 20); [f.arrow(x0 + L * s + 16, y, x0 + L * s + 62, y, "orange", 4.6, 13)]
    [f.t(x0 + L * s + 42, 138 + k * 138 - 24, "100 kN", 17.5, "orange", True) for k, L in enumerate((72, 265))]; F.append(f)


def f10():
    f = Fig("yst10_shisei", 458, "下向と水平は、溶けた金属が流れにくく、きれいに溶接しやすい姿勢です。", "向きの名前は、溶接する所と、手や機械の向きで決まります。")
    ps = f.panels(["下向", "水平", "横向", "立向", "上向"], ["t", "t", "n", "n", "r"], size=20, gap=14); y = 204
    for k, p in enumerate(ps):
        x = p.cx
        if k == 0: groove(f, x, y, 26, "V", L=72, gap=5, ang=32, face=3); rod(f, x, y - 12, 66, 0, 7); arc(f, x, y - 12, 9, 6)
        if k == 1: f.rect(x - 70, y + 12, 140, 22, STEEL, "navy", 2); f.rect(x - 32, y - 78, 22, 90, "#dfe6ee", "navy", 2); fillet(f, x - 10, y + 12, 22, "ne"); rod(f, x + 12, y - 12, 62, 45, 7); arc(f, x + 12, y - 12, 9, 6, 45)
        if k == 2:
            f.rect(x - 34, y - 92, 26, 84, "#dfe6ee", "navy", 2); f.poly([(x - 34, y - 2), (x - 8, y + 14), (x - 8, y + 72), (x - 34, y + 72)], STEEL, "navy", 2); f.poly([(x - 34, y - 8), (x - 3, y - 8), (x + 2, y + 6), (x - 5, y + 15), (x - 34, y - 2)], WELD, WC, 1.6); rod(f, x + 14, y + 2, 58, 90, 7); arc(f, x + 14, y + 2, 9, 6, 90); f.poly([(x - 2, y + 12), (x + 1, y + 30), (x - 6, y + 30)], HOT, WC, 1)
        if k == 3:
            f.rect(x - 52, y - 84, 48, 150, STEEL, "navy", 2); f.rect(x + 4, y - 84, 48, 150, "#dfe6ee", "navy", 2); f.rect(x - 8, y - 6, 16, 72, WELD, WC, 1.6); f.circle(x, y - 8, 9, HOT, "#d9480f", 1.6); f.arrow(x + 30, y + 40, x + 30, y - 24, "teal", 4.5, 12); [f.path(f"M {x - 8} {v} Q {x} {v - 7} {x + 8} {v}", WC, 1.3) for v in range(int(y + 8), int(y + 64), 9)]
        if k == 4: groove(f, x, y - 40, 26, "V", L=72, gap=5, ang=32, face=3, weld=False); f.poly([(x - 2, y - 40), (x + 2, y - 40)], WELD, None); rod(f, x, y + 14, 62, 180, 7); arc(f, x, y + 13, 24, 7, 180); [f.circle(x + d, v, 3.4, HOT, WC, 1) for d, v in ((22, y + 22), (30, y + 46))]
        f.t(x, 306, ("上から溶接する", "床に置いた隅", "壁を横に進む", "壁を上へ進む", "下から見上げる")[k], 16.5, "navy", True); f.t(x, 334, ("安定する", "安定する", "下へたれやすい", "たれやすい", "落ちやすい")[k], 16.5, ("teald", "teald", "red", "red", "red")[k], True)
    F.append(f)


def f11():
    f = Fig("yst11_dokoni", 560, "大きな引張がかかるフランジは完全溶込み溶接、ウェブや補強の板は隅肉溶接が基本です。", "角形鋼管の柱に、通しダイアフラムで梁をつなぐ例です。納まりは、建物ごとに違います。")
    f.panels("柱と梁のまわりで使う溶接", ["n"], divider=False); xc, B, y, H, tf, e, dt = 250, 112, 214, 150, 15, 15, 22; xr = xc + B / 2; face = xr + e; xe = 896
    f.rect(face + 190, y - 42, xe - face - 190 + 4, 42, CONC, None); [f.line(face + 190, yy, xe + 4, yy, "navy", 2) for yy in (y - 42, y)]; zig(f, face + 190, y - 42, y); colside(f, xc, 92, 452, B); hside(f, face, xe, y, H, tf, cutr=True)
    for yy in (y + tf / 2, y + H - tf / 2): f.rect(xc - B / 2 - e, yy - dt / 2, B + 2 * e, dt, "#aebfd0", "navy", 2); f.poly([(face, yy - tf / 2 - 4), (face + 14, yy - tf / 2 - 4), (face + 5, yy + tf / 2 + 2), (face, yy + tf / 2 + 2)], WELD, WC, 1.6); f.line(xc - B / 2 - 2, yy - dt / 2 - 1, xc + B / 2 + 2, yy - dt / 2 - 1, WC, 4); f.line(xc - B / 2 - 2, yy + dt / 2 + 1, xc + B / 2 + 2, yy + dt / 2 + 1, WC, 4)
    f.rect(xr, y + tf + 22, 7, H - 2 * tf - 44, WELD, WC, 1.5); px = 640; f.rect(px - 6, y + tf, 12, H - 2 * tf, PL, "navy", 2); [f.line(px + s * 9, y + tf + 2, px + s * 9, y + H - tf - 2, WC, 3.4) for s in (-1, 1)]
    for x in range(560, 890, 62): f.rect(x - 4, y - 28, 8, 28, "#dbe3ec", "navy", 1.6); f.rect(x - 8, y - 33, 16, 6, "#dbe3ec", "navy", 1.6); f.poly([(x - 9, y), (x + 9, y), (x + 5, y - 6), (x - 5, y - 6)], WELD, WC, 1)
    f.t(440, 122, "完全溶込み溶接", 18.5, "teald", True); f.t(440, 148, "梁のフランジとダイアフラム", 16, "navy"); f.leader(420, 160, face + 10, y - 2, "teal"); f.t(720, 122, "スタッド溶接", 18.5, "#7a4fa3", True); f.t(720, 148, "梁と床をつなぐピン", 16, "navy"); f.leader(704, 160, 687, y - 4, "purple")
    f.t(454, 424, "隅肉溶接", 18.5, WC, True); f.t(454, 450, "梁のウェブ", 16, "navy"); f.leader(434, 413, xr + 6, y + H - 44, WC); f.t(700, 424, "隅肉溶接", 18.5, WC, True); f.t(700, 450, "補強の板など", 16, "navy"); f.leader(684, 413, px + 11, y + H - 40, WC); f.t(104, 424, "完全溶込み溶接", 18, "teald", True); f.t(104, 450, "柱とダイアフラム", 16, "navy"); f.leader(128, 413, xc - B / 2 - 1, y + H + 6, "teal"); f.t(xc, 302, "柱", 19, "navy", True); f.t(800, 300, "梁（H形鋼）", 18, "navy", True); F.append(f)


def butt(f, x, y, t=40, L=84, k=0):
    """欠陥のある突合せ継手の切り口"""
    d = t * math.tan(math.radians(30)); g = 4; f.poly([(x - L, y), (x - g - d, y), (x - g, y + t), (x - L, y + t)], STEEL, "navy", 2); f.poly([(x + L, y), (x + g + d, y), (x + g, y + t), (x + L, y + t)], STEEL, "navy", 2)
    top = [(x - g - d - 3, y), (x - 14, y - 7), (x + 14, y - 7), (x + g + d + 3, y)]; low = [(x + g, y + t), (x - g, y + t)]
    if k == 4: low = [(x + g + 6, y + t - 13), (x - g - 6, y + t - 13)]
    f.poly(top + low, WELD, WC, 1.7)
    if k == 0: f.poly([(x - 2, y - 6), (x + 3, y + 6), (x - 3, y + 17), (x + 2, y + 31)], "none", "red", 3.4, closed=False)
    if k == 1: [f.circle(x + a, y + b, r, "white", "red", 2.2) for a, b, r in ((-9, 11, 4), (5, 7, 3.2), (8, 18, 4.4), (-3, 24, 3))]
    if k == 2: f.poly([(x - 10, y + 18), (x - 2, y + 13), (x + 9, y + 16), (x + 6, y + 22), (x - 6, y + 23)], "#5a4a3c", "red", 2)
    if k == 3: f.line(x + g + d * .92, y + 4, x + g + d * .3, y + t * .7, "red", 4.4)
    if k == 4: f.poly([(x - g, y + t), (x - g - 6, y + t - 13), (x + g + 6, y + t - 13), (x + g, y + t)], "white", "red", 2.4)
    if k == 5: f.poly([(x + g + d - 1, y - 2), (x + g + d + 12, y - 1), (x + g + d + 4, y + 10)], "white", "red", 2.4)
    if k == 6: f.poly([(x + g + d, y), (x + g + d - 8, y - 6), (x + g + d + 14, y - 7), (x + g + d + 19, y)], WELD, WC, 1.6); f.line(x + g + d + 2, y, x + g + d + 19, y, "red", 4)
    if k == 7: f.poly([(x - 5, y - 8), (x + 5, y - 8), (x + 3, y + 7), (x - 3, y + 7)], "white", "red", 2.2)


def f12():
    f = Fig("yst12_kekkan", 540, "表面の傷は目で、内部の傷は超音波で調べます。割れは、あってはいけない欠陥です。", "突合せ継手の切り口です。赤い所が欠陥です。")
    N = [("割れ", "冷えるときに裂ける"), ("ブローホール", "ガスが残った穴"), ("スラグ巻込み", "かすが中に残る"), ("融合不良", "母材と溶け合わない"), ("溶込み不良", "底まで溶けていない"), ("アンダーカット", "きわが、溝にえぐれる"), ("オーバーラップ", "のっているだけ"), ("ピット", "表面に開いた穴")]
    for row in (0, 1):
        ps = f.panels([n for n, _ in N[row * 4:row * 4 + 4]], ["r" if row * 4 + i == 0 else "n" for i in range(4)], y=row * 228, bottom=row * 228 + 216, size=18.5, hh=44, gap=16)
        for i, p in enumerate(ps): butt(f, p.cx, row * 228 + 98, k=row * 4 + i); f.t(p.cx, row * 228 + 178, N[row * 4 + i][1], 16.5, "navy", True)
    F.append(f)


def f13():
    f = Fig("yst13_mondai", 400, None); a, b = f.panels(["問1　継目の名前は？", "問2　必要な溶接の長さは？"], ["o", "o"], [1.35, 1])
    for i, k in enumerate((2, 0, 1)): x = a.x0 + 92 + i * 172; tee(f, x, 226, k, 17, 84, 72, .86); f.t(x, 290, "アイウ"[i], 21, WC, True)
    f.t(a.cx, 340, "赤い線は、溶けずに残った所", 16.5, "slate"); x, y = b.cx, 220; f.rect(x - 92, y, 184, 26, STEEL, "navy", 2); f.rect(x - 15, y - 96, 30, 96, "#dfe6ee", "navy", 2); fillet(f, x + 15, y, 32, "ne"); fillet(f, x - 15, y, 32, "nw"); f.t(x + 92, y - 46, "サイズ 8 mm", 17.5, "red", True); f.leader(x + 72, y - 35, x + 36, y - 10, "red"); f.arrow(x, 116, x, 84, "orange", 5, 14); f.t(x + 54, 92, "150 kN", 18, "orange", True); f.t(b.cx, 288, "両側に1本ずつ、合計2本", 17, "navy", True); f.t(b.cx, 340, "許容せん断応力度 90 N/mm^2（長期）", 16.5, "slate"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
