# -*- coding: utf-8 -*-
"""張り出し梁とゲルバー梁 — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from mech import Beam
S = [(0, "pin"), (6, "roller")]                                                   # 例題1・2：A(0) B(6) C(8)
ex1 = Beam(8, S, [("P", 8, 12, "12 kN")]).solve()
ex2 = Beam(8, S, [("w", 0, 6, 10, "10 kN/m"), ("P", 8, 12, "12 kN")]).solve()
ex2w = Beam(8, S, [("w", 0, 6, 10, "10 kN/m")]).solve()
G = [(0, "pin"), (6, "roller"), (11.5, "roller")]                                 # 例題3：A(0) B(6) D(7.5) C(11.5)
ex3 = Beam(11.5, G, [("w", 7.5, 11.5, 10, "10 kN/m")], hinges=[7.5]).solve()
T = [(0, "pin"), (8, "roller"), (16, "roller")]                                   # 8m + 8m
qz = Beam(6, [(0, "pin"), (4, "roller")], [("w", 0, 6, 6, "6 kN/m")]).solve()
F = []


def names(f, pts, dy=0, size=19):
    for x, y, s in pts: f.t(x, y + dy, s, size, "navy", True)


def f01():
    f = Fig("hdg01_toha", 400, "支点の外側まで伸びた部分をもつ梁を「張り出し梁」といいます。", "先端に力がかかると、反対側の端は浮き上がろうとします。")
    a, b = f.panels(["身近なもの：飛び込み板", "力学のモデル"], ["n", "t"])
    y = 168; xa, xb, xc = a.x0 + 60, a.x0 + 262, a.x1 - 44
    f.rect(a.x0 + 14, y + 40, xb - a.x0 + 14, 84, CONC, "slate", 2); f.rect(a.x0 + 30, y, xc - a.x0 - 30, 11, WOOD, "#8a6a3a", 2.2)
    f.rect(xa - 5, y - 9, 10, 49, "#9fb0bf", "slate", 1.8); f.rect(xa - 15, y - 15, 30, 9, "#9fb0bf", "slate", 1.8); f.circle(xb, y + 26, 13, "#9fb0bf", "slate", 2)
    f.curve([(xb + 30 + i * 2, 280 + 4 * math.sin(i / 5)) for i in range(0, int((a.x1 - xb - 36) / 2))], "blue", 2.6)
    f.load(xc - 12, y, 44, "人の重さ"); f.t(xa + 24, 128, "押さえの金具", 16, "slate"); f.t((xa + xb) / 2, 250, "台", 17, "slate"); f.t((xb + xc) / 2 + 12, 300, "水面", 15.5, "blue")
    bm = Beam(8, S, [("P", 8, 12, "荷重")]).solve(); X0, X1 = b.x0 + 44, b.x1 - 40; r = f.beam_load(bm, X0, X1, 172, P_len=42); X = r["X"]
    names(f, [(X(0) - 24, 172, "A"), (X(6), 148, "B"), (X(8) + 22, 172, "C")]); f.dim(X(0), X(6), 246, "支点の間", ext=234); f.dim(X(6), X(8), 246, "張り出し", ext=234, c="orange"); f.t(b.cx, 290, "A と B で支え、C は宙に浮いている", 16.5, "teald", True); F.append(f)


def f02():
    f = Fig("hdg02_hanryoku", 464, "A の反力は下向きです。浮き上がる端を、下へ引き止めています。", "R_A を上向きと仮定して −4 kN になったら、「下向きに 4 kN」と読みます。")
    a, b = f.panels(["もし A を留めていなかったら", "A で留めて、つり合わせる"], ["r", "t"], [1, 1.12])
    X0, X1, y = a.x0 + 50, a.x1 - 44, 190; X = lambda v: X0 + (X1 - X0) * v / 8; th = math.radians(12)
    R = lambda v: (X(6) + (X(v) - X(6)) * math.cos(th), y + (X(v) - X(6)) * math.sin(th))
    f.line(X0, y, X1, y, "slate", 1.6, "7 6"); f.support("roller", X(6), y + 3); f.mem(R(0), R(8)); f.load(R(8)[0], R(8)[1] - 3, 44, "12 kN")
    f.arrow(X0, y - 8, X0, R(0)[1] + 16, "red", 3.6, 11); f.t(X0 + 14, y - 26, "浮く", 18, "red", True, "l"); names(f, [(R(0)[0] - 20, R(0)[1], "A"), (X(6) - 34, y + 22, "B")]); f.t(a.cx, 288, "B を軸にして、シーソーのように回る", 17, "red", True); f.t(a.cx, 318, "点線は、もとの位置", 15, "slate")
    X0, X1, y = b.x0 + 50, b.x1 - 50, 140; r = f.beam_load(ex1, X0, X1, y, react="num", P_len=38, react_L=32, sup_s=0.9); X = r["X"]
    names(f, [(X(0) - 24, y, "A"), (X(6), y - 22, "B"), (X(8) + 22, y, "C")]); f.dim(X(0), X(6), 256, "6 m", ext=244); f.dim(X(6), X(8), 256, "2 m", ext=244)
    f.t(b.x0 + 14, 300, "Aまわり", 16.5, "slate", a="l"); f.eq(b.x0 + 104, 300, "12 \\times 8 = R_B \\times 6 \\to R_B = 16\\,kN", 18.5, "teal", "l"); f.t(b.x0 + 14, 342, "上下", 16.5, "slate", a="l"); f.eq(b.x0 + 104, 342, "R_A + 16 = 12 \\to R_A = -4\\,kN", 18.5, "teal", "l"); F.append(f)


def f03():
    f = Fig("hdg03_kiru", 416, "どちらで切っても、梁の上側が引っ張られています。", "切り口の矢印は、実際に働く向きで描いています。")
    a, b = f.panels(["B のすぐ右で切り、右側を見る", "A と B の間で切り、左側を見る"], ["n", "n"]); y = 156
    X0, X1 = a.x0 + 176, a.x1 - 66; f.beam(X0, X1, y); f.load(X1, y - 3, 44, "12 kN"); f.line(X0 - 2, y - 30, X0 - 2, y + 30, "red", 2.4, "6 4")
    f.arrow(X0 - 18, y + 30, X0 - 18, y - 24, "blue", 4.2, 12); f.t(X0 - 18, y + 46, "12 kN", 17, "blue", True); f.moment(X0 - 68, y, 24, cw=False, c="red"); f.t(X0 - 104, y, "M", 20, "red", True, "r"); f.dim(X0, X1, 242, "2 m", ext=230)
    f.t(a.cx, 280, "M ＝ 12 × 2 ＝ 24 kN・m", 19, "red", True); f.t(a.cx, 312, "これが M の最大値", 16, "slate")
    X0, X1 = b.x0 + 60, b.x1 - 176; f.beam(X0, X1, y); f.react(X0, y - 1, "4 kN", 40, down=True); f.line(X1 + 2, y - 30, X1 + 2, y + 30, "red", 2.4, "6 4")
    f.arrow(X1 + 18, y + 30, X1 + 18, y - 24, "blue", 4.2, 12); f.t(X1 + 18, y + 46, "4 kN", 17, "blue", True); f.moment(X1 + 68, y, 24, cw=True, c="red"); f.t(X1 + 104, y, "M", 20, "red", True, "l"); names(f, [(X0 - 24, y, "A")]); f.dim(X0, X1, 242, "x", ext=230)
    f.t(b.cx, 280, "M ＝ 4 × x", 19, "red", True); f.t(b.cx, 312, "A で 0、B（x ＝ 6 m）で 24 kN・m", 16, "slate"); F.append(f)


def f04():
    f = Fig("hdg04_qm1", 540, "M図はすべて梁の上側に出て、B の真上で最大になります。", "Q は B で、反力 16 kN と同じ大きさだけ段差になります。")
    X0, X1, y = 180, 740, 92; r = f.beam_load(ex1, X0, X1, y, react="num", P_len=42, react_L=28); X = r["X"]; f.line(X(6), 218, X(6), 334, "slate", 1.3, "5 5")
    f.dim(X(0), X(6), 206, "6 m", ext=196); f.dim(X(6), X(8), 206, "2 m", ext=196)
    names(f, [(X(0) - 24, y, "A"), (X(6), y - 24, "B"), (X(8) + 24, y, "C")])
    f.beam_diag(ex1, X0, X1, 288, 38, "Q", labels=[(3, "−4 kN", 0, 18), (7, "12 kN", 0, -16)]); f.beam_diag(ex1, X0, X1, 420, 56, "M")
    f.t(X1 + 34, 282, "段差 16 kN", 16, "blue", a="l"); f.t(X1 + 34, 402, "12 × 2 ＝ 24", 16, "red", a="l"); f.t(X1 + 34, 428, "4 × 6 ＝ 24", 16, "red", a="l"); F.append(f)


def f05():
    f = Fig("hdg05_uwagawa", 424, "張り出しに荷重が載ると、付け根の支点 B の上は上側引張です。", "引っ張られる側を補強するのが基本です。単純梁の中央とは、上下が逆になります。")
    a, b, c = f.panels(["変形（反り返る）", "鉄筋コンクリートの梁", "鉄骨の梁"], ["n", "t", "t"], [1.12, 1, 1])
    X0, X1, y = a.x0 + 30, a.x1 - 28, 172; r = f.beam_defl(ex1, X0, X1, y, 62, dash=None, w=6); X, Y = r["X"], r["Y"]; f.line(X0, y, X1, y, "slate", 1.5, "6 5"); f.support("pin", X(0), y + 3, s=0.85); f.support("roller", X(6), y + 3, s=0.85); names(f, [(X0, y - 24, "A"), (X(6) - 32, y + 20, "B")]); f.load(X1, Y(ex1.at("v", 8)) - 3, 36, None)
    f.arrow(X(6) - 6, y - 44, X(6) - 50, y - 44, "red", 3.4, 10); f.arrow(X(6) + 6, y - 44, X(6) + 50, y - 44, "red", 3.4, 10); f.t(X(6) - 4, y - 68, "上側が伸びる", 17, "red", True); f.t(X(6) - 60, y + 74, "下側は縮む", 17, "purple", True); f.t(a.cx, 312, "たわみは大きく描いています", 15, "slate")
    # RC（側面）
    x0, x1 = b.x0 + 14, b.x1 - 14; yt, yb = 142, 212; cl, cr = b.cx - 48, b.cx - 4; f.rect(x0, yt, x1 - x0, yb - yt, CONC, "slate", 2); f.rect(cl, yb, cr - cl, 66, CONC2, "slate", 2)
    f.line(x0 + 4, yb - 12, x1 - 10, yb - 12, "slate", 2.4)
    for i in range(12): gx = x0 + 14 + i * (x1 - x0 - 28) / 11; f.line(gx, yt + 8, gx, yb - 8, "slate", 1.3)
    f.line(x0 + 4, yt + 12, x1 - 10, yt + 12, "red", 6.5); f.t(b.cx, 116, "上端筋（うわばきん）", 17, "red", True); f.t(b.cx - 26, 294, "支点（柱）", 15, "slate"); f.t(cr + 16, 238, "先端側 →", 15, "slate", a="l"); f.t(b.cx, 320, "上側の鉄筋で引張を受ける", 16, "teald", True)
    # H形鋼
    x, y0 = c.cx, 190; f.hsec(x, y0, 132, 92, 9, 14); f.rect(x - 46, y0 - 66, 92, 14, "red", "red", 1.5); f.rect(x - 46, y0 + 52, 92, 14, "#cfc2e6", "purple", 2)
    f.t(x, 102, "上フランジ：引張", 17, "red", True); f.t(x, 280, "下フランジ：圧縮", 17, "purple", True); f.t(x, 320, "下側は横座屈にも注意", 16, "teald", True); F.append(f)


def f06():
    f = Fig("hdg06_qm2", 596, "支点の間は下側引張、B の近くは上側引張に入れかわります。", "入れかわる点が変曲点です。ここでは M ＝ 0 で、曲がる向きが逆になります。")
    X0, X1, y = 180, 740, 92; r = f.beam_load(ex2, X0, X1, y, react="num", P_len=42, w_h=30, react_L=28); X = r["X"]
    f.line(X(2.6), 104, X(2.6), 426, "slate", 1.3, "5 5"); f.line(X(5.2), 104, X(5.2), 426, "slate", 1.3, "5 5"); f.dim(X(0), X(6), 206, "6 m", ext=196); f.dim(X(6), X(8), 206, "2 m", ext=196); names(f, [(X(0) - 24, y, "A"), (X(6) + 22, y - 22, "B"), (X(8) + 24, y, "C")])
    f.beam_diag(ex2, X0, X1, 288, 42, "Q", labels=[(0, "26 kN", 34, -16), (6, "−34 kN", 12, 52), (7, "12 kN", 0, -16)]); d = f.beam_diag(ex2, X0, X1, 430, 50, "M")
    f.circle(X(5.2), 430, 7, "white", "teal", 3); f.t(X(5.2) - 14, 460, "変曲点（M ＝ 0）", 17, "teald", True, "l"); f.t(X(5.2) - 14, 486, "A から 5.2 m", 15.5, "teald", a="l")
    f.t(X1 + 34, 280, "Q ＝ 0 は", 16, "blue", a="l"); f.t(X1 + 34, 304, "A から 2.6 m", 16, "blue", a="l"); f.t(X1 + 34, 416, "26 × 2.6 ÷ 2", 16, "red", a="l"); f.t(X1 + 34, 440, "＝ 33.8", 16, "red", a="l"); F.append(f)


def f07():
    f = Fig("hdg07_hikaku", 522, "張り出しに荷重が載ると、支点の間の曲げは小さくなります。", "荷重は載ったり空いたりするので、両方の場合を調べて不利なほうで設計します。")
    a, b = f.panels(["張り出しに荷重がないとき", "先端に 12 kN が載ったとき"], ["n", "t"])
    for p, bm in ((a, ex2w), (b, ex2)):
        X0, X1 = p.x0 + 34, p.x1 - 44; r = f.beam_load(bm, X0, X1, 144, react="num", P_len=40, w_h=28, react_L=26, sup_s=0.9); X = r["X"]; f.dim(X(0), X(6), 254, "6 m", ext=244); f.dim(X(6), X(8), 254, "2 m", ext=244); f.beam_diag(bm, X0, X1, 334, 1, "M", name=False, scale=1.15, labels="auto" if bm is ex2w else [(2.6, "33.8 kN・m", 0, -20), (6, "24 kN・m", 0, -17)])
        if bm is ex2: f.curve([(X(x), 334 + v * 1.15) for x, v in zip(ex2w.x, ex2w.M)], "slate", 1.8, "5 5")
        f.t(p.cx, 426, "10 × 6^2 ÷ 8 ＝ 45（単純梁と同じ）" if bm is ex2w else "点線は、荷重がないときの M図", 16, "slate")
    F.append(f)


def f08():
    f = Fig("hdg08_hinge", 440, "ヒンジを1つ入れると、使える式が1つ増えて解けるようになります。", "ヒンジは自由に回るので曲げを伝えません。「そこで M ＝ 0」が4つ目の式です。")
    a, b = f.panels(["連続梁（途中に切れ目なし）", "ゲルバー梁（途中にヒンジ）"], ["r", "t"])
    for p, hs, tx, tc in ((a, [], "式が1つ足りない", "red"), (b, [7.5], "数がそろった", "teald")):
        bm = Beam(12, [(0, "pin"), (6, "roller"), (12, "roller")], [("w", 0, 12, 10, "荷重")], hinges=hs).solve(); X0, X1 = p.x0 + 62, p.x1 - 32; r = f.beam_load(bm, X0, X1, 134, react={0: "②", 6: "③", 12: "④"}, w_h=28, react_L=26, sup_s=0.9); X = r["X"]
        f.arrow(X0 - 46, 134, X0 - 9, 134, "teal", 4.2, 12); f.t(X0 - 36, 114, "①", 17, "teal", True)
        if hs: f.t(X(7.5) + 10, 160, "ヒンジ", 17, "red", True, "l")
        f.t(p.x0 + 14, 262, "未知の反力", 16.5, "slate", a="l"); f.t(p.x0 + 14, 298, "使える式", 16.5, "slate", a="l")
        for i in range(4): f.circle(p.x0 + 138 + i * 38, 262, 12, "teal", None)
        for i in range(3): f.rect(p.x0 + 126 + i * 38, 286, 24, 24, "navy")
        if hs: f.rect(p.x0 + 126 + 114, 286, 24, 24, "red"); f.t(p.x0 + 276, 298, "ヒンジで M ＝ 0", 17, "red", True, "l")
        else: f.rect(p.x0 + 126 + 114, 286, 24, 24, "white", "slate", 1.8, dash="4 4")
        f.t(p.x0 + 276, 262, "4つ", 17, "teald", True, "l"); f.t(p.cx, 336, tx, 18.5, tc, True)
        if not hs: f.t(p.x0 + 276, 298, "つり合い式 3つ", 17, "navy", True, "l")
    F.append(f)


def f09():
    f = Fig("hdg09_bunkai", 676, "載っている側から解き、ヒンジの力を逆向きにして次へ渡します。", "D で押し合う 20 kN は、作用・反作用の関係なので大きさが同じです。")
    x0, u = 200, 56; X = lambda v: x0 + u * v
    f.rect(0, 200, W, 186, HEAD_T); f.rect(0, 392, W, 200, HEAD_N)
    f.t(22, 28, "全体", 20, "navy", True, "l"); f.t(22, 230, "① 吊り桁", 20, "teald", True, "l"); f.t(22, 258, "先に解く", 16, "slate", a="l"); f.t(22, 416, "② 張り出し梁", 20, "navy", True, "l"); f.t(22, 444, "あとで解く", 16, "slate", a="l")
    y = 92; f.udl(X(7.5), X(11.5), y - 3, 30, "10 kN/m"); f.beam(X(0), X(11.5), y); f.support("pin", X(0), y + 3); f.support("roller", X(6), y + 3); f.support("roller", X(11.5), y + 3); f.node(X(7.5), y)
    names(f, [(X(0) - 24, y, "A"), (X(6), y - 24, "B"), (X(7.5) - 4, y + 26, "D"), (X(11.5) + 24, y, "C")])
    for p, q, s in ((0, 6, "6 m"), (6, 7.5, "1.5 m"), (7.5, 11.5, "4 m")): f.dim(X(p), X(q), 162, s, ext=152)
    y = 284; f.udl(X(7.5), X(11.5), y - 3, 30, "10 kN/m"); f.beam(X(7.5), X(11.5), y); f.support("roller", X(11.5), y + 3); f.react(X(11.5), y + 39, "20 kN", 28); f.node(X(7.5), y); f.react(X(7.5), y + 7, "20 kN", 42); names(f, [(X(7.5) - 26, y, "D"), (X(11.5) + 24, y, "C")])
    f.t(X(9.5), 326, "10 × 4 ＝ 40 kN を", 16, "slate"); f.t(X(9.5), 350, "左右で半分ずつ", 16, "slate")
    y = 484; f.load(X(7.5), y - 8, 52, "20 kN"); f.beam(X(0), X(7.5), y); f.support("pin", X(0), y + 3); f.support("roller", X(6), y + 3); f.node(X(7.5), y); f.react(X(0), 519, "5 kN", 32, down=True); f.react(X(6), 529, "25 kN", 32)
    names(f, [(X(0) - 24, y, "A"), (X(6), y - 24, "B"), (X(7.5) + 26, y, "D")]); f.t(X(3), 530, "20 × 7.5 ÷ 6 ＝ 25", 16, "slate"); f.t(X(3), 556, "20 − 25 ＝ −5（下向き）", 16, "slate")
    f.t(X(7.5) + 26, 446, "力の向きを逆にして渡す", 17, "orange", True, "l"); F.append(f)


def f10():
    f = Fig("hdg10_gerberqm", 564, "ヒンジで M は 0 になりますが、せん断力はそのまま伝わります。", "B では上側引張 30 kN・m、吊り桁の中央では下側引張 20 kN・m です。")
    X0, X1, y = 130, 820, 88; r = f.beam_load(ex3, X0, X1, y, react="num", w_h=28, react_L=26); X = r["X"]; f.line(X(7.5), 98, X(7.5), 408, "red", 1.4, "5 5")
    f.dim(X(0), X(6), 200, "6 m", ext=190); f.dim(X(6), X(7.5), 200, "1.5 m", ext=190); f.dim(X(7.5), X(11.5), 200, "4 m", ext=190)
    names(f, [(X(0) - 24, y, "A"), (X(6), y - 24, "B"), (X(7.5) + 20, y + 24, "D"), (X(11.5) + 24, y, "C")])
    f.beam_diag(ex3, X0, X1, 286, 38, "Q", labels=[(3, "−5 kN", 0, 18), (6.75, "20 kN", 0, -16), (11.5, "−20 kN", -30, 16)], signs=False); f.beam_diag(ex3, X0, X1, 414, 46, "M"); f.circle(X(7.5), 414, 7, "white", "red", 3); f.t(X(7.5) - 12, 436, "M ＝ 0", 17, "red", True, "r"); F.append(f)


def f11():
    f = Fig("hdg11_ichi", 478, "M ＝ 0 の点から少し B に寄せると、上側と下側の大きさがそろいます。", "8 m が2つ続き、全体に 10 kN/m が載る場合です。数字の単位は kN・m です。")
    top = f.panels(["連続梁（比べる相手）", "B から 2 m（M ＝ 0 の点）"], ["n", "n"], hh=44, size=18.5, bottom=214, divider=False); bot = f.panels(["B から 1.4 m", "B から 4 m（スパン中央）"], ["t", "r"], hh=44, size=18.5, y=218, divider=False, bottom=396)
    for p, a, y in ((top[0], None, 150), (top[1], 2, 150), (bot[0], 1.4, 324), (bot[1], 4, 340)):
        bm = Beam(16, T, [("w", 0, 16, 10)], hinges=[8 + a] if a else []).solve(); X0, X1 = p.x0 + 44, p.x1 - 44; X = lambda v: X0 + (X1 - X0) * v / 16; sc = 0.37
        f.beam_diag(bm, X0, X1, y, 1, "M", labels=None, name=False, scale=sc, base=False); f.beam(X0, X1, y, 3.4)
        for v, k in T: f.poly([(X(v), y + 2), (X(v) - 8, y + 15), (X(v) + 8, y + 15)], "white", "navy", 2, join="miter")
        if a: f.node(X(8 + a), y, 6)
        f.t(X(8), y + 28, "B", 17, "navy", True); mb = -bm.at("M", 8); f.t(X(8) - 14, y - mb * sc - 2, f"{mb:.0f}", 18, "red", True, "r")
        if a is None: f.leader(X(12.2), y - 28, X(10), y - 1, "teal"); f.t(X(12.2) + 6, y - 32, "M ＝ 0 の点", 16, "teald", True, "l")
        for xm in (((8 + (a or 2)) + 16) / 2, None):
            if xm is None: xm = max((v, x) for x, v in zip(bm.x, bm.M) if x < 8)[1]
            v = bm.at("M", xm); f.t(X(xm), y + v * sc + 16, ("約 " if a == 1.4 else "") + f"{v:.0f}", 17, "red", True)
    F.append(f)


def f12():
    f = Fig("hdg12_chinka", 412, "支点が沈んでも、ゲルバー梁はヒンジで折れるだけで曲げが生じません。", "沈下だけの影響を示しています。荷重による曲げは、これとは別に生じます。")
    a, b = f.panels(["連続梁で C が沈むと", "ゲルバー梁で C が沈むと"], ["r", "t"]); q = Beam(16, [(0, "pin"), (8, "roller")], [("P", 16, 1)]).solve(); mv = -q.at("v", 16); d = 46; y = 138
    for p, g in ((a, 0), (b, 1)):
        X0, X1 = p.x0 + 42, p.x1 - 50; X = lambda v: X0 + (X1 - X0) * v / 16; f.line(X0, y, X1, y, "slate", 1.5, "6 5")
        if g: f.mem((X0, y), (X(10), y)); f.mem((X(10), y), (X1, y + d)); f.node(X(10), y); f.t(X(10), y - 24, "ヒンジ", 17, "teald", True)
        else: f.curve([(X(x), y - v / mv * d) for x, v in zip(q.x, q.v)], "navy", 7)
        f.support("pin", X0, y + 3, s=0.85); f.support("roller", X(8), y + 3, s=0.85); f.support("roller", X1, y + d + 3, s=0.85); f.arrow(X1 + 24, y, X1 + 24, y + d, "orange", 3.4, 11); f.t(X1 + 22, y - 18, "沈む", 17, "orange", True); names(f, [(X0 - 22, y, "A"), (X(8), y - 24, "B"), (X1 + 28, y + d + 24, "C")])
        ym = 278; f.t(X0 - 6, ym, "M図", 16.5, "red", True, "r")
        if g: f.line(X0, ym, X1, ym, "navy", 2.6); f.t(p.cx, ym - 20, "どこでも 0", 18, "teald", True)
        else: f.beam_diag(q, X0, X1, ym, 34, "M", labels=None, name=False); f.t(p.cx, ym + 24, "無理に曲げられて、M が生じる", 17, "red", True)
    F.append(f)


def f13():
    f = Fig("hdg13_jakuten", 400, "ヒンジは、ずれ落ちとたわみの折れに注意が必要な場所です。", "力の通り道が1か所に集まるので、支え面・ずれ止め・点検のしやすさを考えて設計します。", tone="o")
    a, b = f.panels(["ヒンジ部のしくみ（かけ違い）", "たわみの形（例題3）"], ["o", "n"]); y0, y1, ym = 112, 224, 168
    xl, xr, xm1, xm2 = a.x0 + 14, a.x1 - 14, a.cx - 42, a.cx + 42
    f.poly([(xl, y0), (xm1 - 6, y0), (xm1 - 6, ym + 8), (xm2 - 6, ym + 8), (xm2 - 6, y1), (xl, y1)], STEEL, "navy", 2.4); f.poly([(xr, y0), (xm1 + 6, y0), (xm1 + 6, ym - 8), (xm2 + 6, ym - 8), (xm2 + 6, y1), (xr, y1)], CONC, "slate", 2.4)
    f.circle(a.cx, ym, 7, "red", None); f.t(xl + 84, 180, "張り出し梁", 17, "navy", True); f.t(xr - 78, 180, "吊り桁", 17, "slate", True); f.arrow(a.cx, 118, a.cx, 152, "orange", 4, 11); f.t(a.cx + 12, 132, "20 kN", 16, "orange", True, "l"); f.leader(a.cx + 36, 250, a.cx, ym + 4, "red"); f.t(a.cx + 36, 264, "ここに載せて、回れるようにする", 16, "red", True); f.t(a.cx, 294, "支え面から外れると落ちるので、ずれ止めを付ける", 15.5, "slate", maxw=a.w - 10)
    X0, X1, y = b.x0 + 34, b.x1 - 34, 150; r = f.beam_defl(ex3, X0, X1, y, 62, dash=None, w=5); X, Y = r["X"], r["Y"]; f.line(X0, y, X1, y, "slate", 1.5, "6 5"); f.support("pin", X(0), y + 3, s=0.85); f.support("roller", X(6), y + 3, s=0.85); f.support("roller", X(11.5), y + 3, s=0.85)
    yd = Y(ex3.at("v", 7.5)); f.node(X(7.5), yd); f.leader(X(5.2), yd + 40, X(7.5) - 3, yd + 9, "red"); f.t(X(4.2), yd + 54, "ここで折れる", 17, "red", True); f.t(b.cx, 294, "床や屋根の仕上げに、折れ目が出やすい", 15.5, "slate"); names(f, [(X(0) - 20, y, "A"), (X(6), y - 22, "B"), (X(7.5) + 4, yd - 28, "D"), (X(11.5) + 20, y, "C")]); F.append(f)


def f14():
    f = Fig("hdg14_machigai", 446, "反力の向き・ヒンジの力・M図の上下の3つを、最後に見直します。")
    ps = f.panels(["A の反力の向き", "ヒンジで伝わる力", "M図を描く側"])
    for p in ps: f.cross(p.x0 + 18, 86, 7); f.check(p.x0 + 18, 242, 9); f.line(p.x0 + 6, 222, p.x1 - 6, 222, "line", 1.3)
    p = ps[0]
    for y, ok, s in ((126, 0, "両方とも上向きにする"), (282, 1, "A は下向き")):
        X0, X1 = p.x0 + 56, p.x1 - 36; X = lambda v: X0 + (X1 - X0) * v / 8; f.beam(X0, X1, y, 5); f.load(X1, y - 2, 24, None); f.react(X(6), y - 2, None, 40, w=5); f.react(X0, y - 2, None, 24, down=bool(ok), c="teal" if ok else "red", w=4); f.t(p.cx - 10, y + 72, s, 16.5, "teald" if ok else "slate", bool(ok))
    p = ps[1]
    for y, ok, s in ((126, 0, "力まで 0 としてしまう"), (282, 1, "M は 0、力 20 kN は伝わる")):
        X0, X1, xh = p.x0 + 44, p.x1 - 24, p.x0 + 150; f.beam(X0, xh - 14, y, 5); f.beam(xh + 14, X1, y, 5); f.udl(xh + 14, X1, y - 2, 20, w=2); f.support("roller", X1 - 14, y + 2, s=0.7)
        f.node(xh - 14, y, 5); f.node(xh + 14, y, 5)
        if ok: f.arrow(xh - 14, y - 40, xh - 14, y - 7, "orange", 4, 11); f.arrow(xh + 14, y + 42, xh + 14, y + 8, "teal", 4, 11); f.t(xh - 26, y - 24, "20 kN", 15.5, "orange", True, "r"); f.t(xh + 4, y + 28, "20 kN", 15.5, "teald", True, "r")
        else: f.t(xh, y - 30, "0 ？", 17, "red", True, "r"); f.t(xh + 14, y + 26, "0 ？", 17, "red", True)
        f.t(p.cx, y + 72, s, 16.5, "teald" if ok else "slate", bool(ok), maxw=p.w - 14)
    p = ps[2]; X0, X1 = p.x0 + 52, p.x1 - 32; X = lambda v: X0 + (X1 - X0) * v / 8
    f.poly([(X0, 116), (X(6), 116 + 44), (X1, 116)], F_M, "red", 2.4); f.beam(X0, X1, 116, 5); f.t(p.cx, 198, "いつも下側に描く", 16.5, "slate"); f.beam_diag(ex1, X0, X1, 314, 44, "M", labels=None, name=False); f.beam(X0, X1, 314, 5); f.t(p.cx, 354, "引張側の上に描く", 16.5, "teald", True); F.append(f)


def f15():
    f = Fig("hdg15_mondai", 316); f.panels("練習問題：反力 R_A・R_B と、M図の値を求めよう", ["o"], bottom=316)
    X0, X1, y = 200, 740, 146; r = f.beam_load(qz, X0, X1, y, react={0: "R_A", 4: "R_B"}, react_L=26, w_h=32); X = r["X"]; names(f, [(X(0) - 24, y, "A"), (X(4) - 34, y + 26, "B"), (X(6) + 24, y, "C")]); f.dim(X(0), X(4), 282, "4 m", ext=270); f.dim(X(4), X(6), 282, "2 m", ext=270); F.append(f)


def f16():
    f = Fig("hdg16_kaitou", 574, "R_A ＝ 9 kN、R_B ＝ 27 kN。M は B で上側引張 12 kN・m が最大です。", "確かめ：反力の合計 9 ＋ 27 ＝ 36 kN は、荷重の合計 6 × 6 ＝ 36 kN と一致します。")
    X0, X1, y = 180, 740, 82; r = f.beam_load(qz, X0, X1, y, react="num", w_h=28, react_L=26); X = r["X"]; f.line(X(1.5), 92, X(1.5), 422, "slate", 1.3, "5 5"); f.dim(X(0), X(4), 194, "4 m", ext=184); f.dim(X(4), X(6), 194, "2 m", ext=184); names(f, [(X(0) - 24, y, "A"), (X(4) - 34, y + 26, "B"), (X(6) + 24, y, "C")])
    f.beam_diag(qz, X0, X1, 278, 38, "Q", labels=[(0, "9 kN", 26, -16), (4, "−15 kN", -28, 16), (4, "12 kN", 30, -14)]); f.beam_diag(qz, X0, X1, 426, 46, "M")
    f.t(X1 + 30, 266, "Q ＝ 0 は", 16, "blue", a="l"); f.t(X1 + 30, 290, "A から 1.5 m", 16, "blue", a="l"); f.t(X1 + 30, 414, "M ＝ 0 は", 16, "red", a="l"); f.t(X1 + 30, 438, "A・C と 3 m の点", 16, "red", a="l"); F.append(f)


def f17():
    f = Fig("hdg17_rei2", 306); f.panels("例題2：AB 間に等分布荷重、先端 C に集中荷重", ["n"], bottom=306)
    X0, X1, y = 180, 740, 142; r = f.beam_load(ex2, X0, X1, y, react={0: "R_A", 6: "R_B"}, P_len=42, react_L=26, w_h=30); X = r["X"]; names(f, [(X(0) - 24, y, "A"), (X(6) + 22, y - 22, "B"), (X(8) + 24, y, "C")]); f.dim(X(0), X(6), 274, "6 m", ext=262); f.dim(X(6), X(8), 274, "2 m", ext=262); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13, f14, f15, f16, f17): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
