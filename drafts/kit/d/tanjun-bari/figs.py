# -*- coding: utf-8 -*-
"""単純梁 — 図版（お手本）"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from mech import Beam, Frame, report
S = [(0, "pin"), (6, "roller")]          # 例題の梁はすべてスパン 6 m
F = []


def f01():
    f = Fig("tb01_toha", 372, "両端で支えられ、支点が曲げに抵抗しない梁を「単純梁」といいます。", "梁の基本形です。張り出し梁や連続梁を解くときの土台にもなります。")
    a, b = f.panels(["身近なものでいうと", "力学のモデルにすると"], ["n", "t"])
    y = 170; f.rect(a.x0 + 62, y, a.w - 124, 16, WOOD, "#8a6a3a", 2.2)
    for x in (a.x0 + 50, a.x1 - 118): f.poly([(x, 250), (x + 6, y + 17), (x + 62, y + 17), (x + 68, 250)], CONC, "slate", 2)
    f.load(a.cx, y, 40, "人の重さ"); f.hatch(a.cx, 250, a.w - 40)
    X0, X1 = b.x0 + 66, b.x1 - 66; f.load(b.cx, 152, 40, "人の重さ P"); f.beam(X0, X1, 156); f.support("pin", X0, 159); f.support("roller", X1, 159)
    f.t(X0, 214, "ピン支点", 18, "teald", True); f.t(X1, 214, "ローラー支点", 18, "teald", True); f.t(X0, 240, "横・縦に動かない", 15.5, "slate"); f.t(X1, 240, "縦だけ動かない", 15.5, "slate")
    f.dim(X0, X1, 268, "スパン L"); F.append(f)


def f02():
    f = Fig("tb02_roller", 366, "片方をローラーにするのは、伸び縮みを逃がすためです。", "両方ピンにすると、伸びようとした分だけ梁に圧縮力がたまります。")
    a, b = f.panels(["両方ともピンにした場合", "片方をローラーにした場合"], ["r", "t"])
    for p, ok in ((a, 0), (b, 1)):
        X0, X1 = p.x0 + 70, p.x1 - 84; y = 142; f.beam(X0, X1, y); f.support("pin", X0, y + 3); f.support("roller" if ok else "pin", X1, y + 3, c="#b4c1cd" if ok else "navy")
        f.t(p.cx, 96, "温度が上がって伸びようとする", 16, "slate")
        if ok:
            f.beam(X1, X1 + 40, y, 7, "teal"); f.support("roller", X1 + 40, y + 3, c="teal"); f.arrow(X1 + 2, y - 18, X1 + 40, y - 18, "teal", 3.2, 10); f.t(p.cx, 206, "支点が横に動き、力はたまらない", 18, "teald", True)
        else:
            f.arrow(X0 - 50, y, X0 - 8, y, "red", 4); f.arrow(X1 + 50, y, X1 + 8, y, "red", 4); f.t(p.cx, 120, "赤い矢印：支点が押し返す力", 16, "red"); f.t(p.cx, 206, "行き場がなく、圧縮力がたまる", 18, "red", True)
        f.t(p.cx, 238, "反力は横に1つ、縦に2つ → つり合いで解ける" if ok else "反力が1つ余る → つり合いだけでは解けない", 15.5, "slate", maxw=p.w - 10)
    F.append(f)


def f03():
    f = Fig("tb03_kobari", 404, "ウェブだけを留めた鉄骨の小梁は、単純梁として解くのが基本です。", "フランジが切れていて曲げを伝えないため、両端の曲げモーメントを 0 とみなします。")
    a, b = f.panels(["鉄骨の小梁の接合部", "力学のモデル"], ["n", "t"], [1.15, 1])
    yt, yb = 116, 216; xl, xr = a.x0 + 76, a.x1 - 76
    for x in (xl, xr): f.hsec(x, 176, 132, 74, 8, 11)
    for s, x in ((1, xl), (-1, xr)):
        f.rect(min(x + s * 4, x + s * 78), 140, 74, 60, "#c9d6e2", "slate", 1.8)
        for yy in (155, 185): f.circle(x + s * 56, yy, 5, "orange", None)
    x0, x1 = xl + 46, xr - 46; f.rect(x0, yt + 12, x1 - x0, 88, "none", "navy", 2.2); f.rect(x0, yt + 12, x1 - x0, 9, "navy"); f.rect(x0, yt + 91, x1 - x0, 9, "navy")
    f.t(xl, 262, "大梁", 17, "navy", True); f.t(a.cx, 174, "小梁", 18, "navy", True); f.leader(a.cx, 252, xr - 56, 191, "orange"); f.t(a.cx, 266, "ウェブだけボルト", 16.5, "orange", True); f.t(a.cx, 292, "上下のフランジは大梁とつながない", 15.5, "slate")
    bm = Beam(6, S, [("w", 0, 6, 10, "床の重さ")]).solve(); f.beam_load(bm, b.x0 + 50, b.x1 - 50, 158); f.t(b.x0 + 50, 218, "M = 0", 18, "red", True); f.t(b.x1 - 50, 218, "M = 0", 18, "red", True); f.t(b.cx, 266, "両端は回転できるとみなす", 18, "teald", True); F.append(f)


def f04():
    f = Fig("tb04_junban", 402, "単純梁なら、荷重が変わってもこの順番で解けます。", "ひとつ前の結果を、次の計算に使っていきます。")
    ps = f.panels(["① 反力", "② せん断力 Q", "③ 曲げ M", "④ たわみ"], ["n", "n", "n", "t"], gap=16, size=19); b = Beam(6, S, [("P", 2, 30, "P")]).solve()
    for i, p in enumerate(ps):
        X0, X1, y = p.x0 + 28, p.x1 - 28, 140; X = lambda v: X0 + (X1 - X0) * v / 6
        f.load(X(2), y - 3, 34, "P"); f.beam(X0, X1, y, 6); f.support("pin", X0, y + 3, s=0.8); f.support("roller", X1, y + 3, s=0.8)
        if i == 0: f.react(X0, y + 28, "R_A", 26, size=16); f.react(X1, y + 33, "R_B", 26, size=16)
        elif i in (1, 2): f.beam_diag(b, X0, X1, 214 if i == 1 else 196, 34, "QM"[i - 1], labels=None, name=False, signs=False)
        else: f.beam_defl(b, X0, X1, 196, 34); f.line(X0, 196, X1, 196, "slate", 1.4)
        f.t(p.cx, 270, ["支点が支える力", "切り口をずらす力", "切り口を曲げる力", "どれだけ下がるか"][i], 16.5, "navy", True, maxw=p.w - 6); f.t(p.cx, 296, ["つり合い式で求める", "反力から求める", "反力から求める", "M と EI から求める"][i], 14.5, "slate", maxw=p.w - 4)
    F.append(f)


def f05():
    f = Fig("tb05_hanryoku", 418, "A点まわりに回そうとする力どうしが、打ち消し合うと考えます。", "A点まわりで式を立てると、A点の反力は腕の長さが 0 なので式から消えます。")
    a, b = f.panels(["A点まわりのモーメントを考える", "式にすると"], ["n", "t"], [1.35, 1])
    X0, X1, y = a.x0 + 70, a.x1 - 76, 170; X = lambda v: X0 + (X1 - X0) * v / 6
    f.load(X(2), y - 3, 48, "P = 30 kN"); f.beam(X0, X1, y); f.support("pin", X0, y + 3); f.support("roller", X1, y + 3); f.react(X0, 203, "R_A", 34); f.react(X1, 212, "R_B", 34)
    f.t(X0 - 28, y, "A", 19, "navy", True); f.t(X1 + 26, y, "B", 19, "navy", True); f.circle(X0, y, 14, "none", "teal", 2.4); f.dim(X0, X(2), 292, "2 m", ext=284); f.dim(X0, X1, 318, "6 m", ext=310)
    f.t(b.cx, 88, "右回り ＝ 左回り", 17, "slate"); f.eq(b.cx, 122, "30 \\times 2 = R_B \\times 6", 21); f.eq(b.cx, 160, "R_B = 10\\,kN", 22, "teal"); f.line(b.x0 + 24, 190, b.x1 - 24, 190, "line", 1.4)
    f.t(b.cx, 214, "上向き ＝ 下向き", 17, "slate"); f.eq(b.cx, 248, "R_A + 10 = 30", 21); f.eq(b.cx, 286, "R_A = 20\\,kN", 22, "teal"); F.append(f)


def f06():
    f = Fig("tb06_kiru", 456, "梁を切って片側だけのつり合いを考えると、中の力が見えます。", "Q は切り口をずらす力、M は切り口を曲げる力。図の矢印を＋の向きとします。")
    a, b = f.panels(["A から x のところで切る（x は 2 m より右）", "左側だけを取り出す"], ["n", "t"])
    X0, X1, y = a.x0 + 48, a.x1 - 48, 168; X = lambda v: X0 + (X1 - X0) * v / 6
    f.load(X(2), y - 3, 44, "30 kN"); f.beam(X0, X1, y); f.support("pin", X0, y + 3); f.support("roller", X1, y + 3); f.react(X0, 203, "20 kN", 32); f.react(X1, 212, "10 kN", 32)
    f.line(X(4), 104, X(4), 222, "red", 2.6, "7 5"); f.t(X(4), 92, "ここで切る", 17, "red", True); f.dim(X0, X(4), 304, "x", ext=280); f.t(X0 - 24, y, "A", 19, "navy", True); f.t(X1 + 24, y, "B", 19, "navy", True)
    X0, X1 = b.x0 + 56, b.x0 + 306; X = lambda v: X0 + (X1 - X0) * v / 4
    f.load(X(2), y - 3, 44, "30 kN"); f.beam(X0, X1, y); f.react(X0, y + 2, "20 kN", 34); f.line(X1 + 2, y - 28, X1 + 2, y + 28, "red", 2.4, "6 4")
    f.arrow(X1 + 16, y - 24, X1 + 16, y + 28, "blue", 4.2, 12); f.t(X1 + 16, y + 44, "Q", 20, "blue", True); f.moment(X1 + 62, y, 24, cw=False, c="red"); f.t(X1 + 104, y, "M", 20, "red", True); f.t(X0 - 20, y, "A", 19, "navy", True); f.dim(X0, X(2), 252, "2 m", ext=240); f.dim(X(2), X1, 252, "x − 2", ext=240); f.dim(X0, X1, 278, "x", ext=262)
    f.eq(b.x0 + 40, 316, "Q = 20 - 30 = -10\\,kN", 19, "blue", "l"); f.eq(b.x0 + 40, 350, "M = 20x - 30(x-2)", 19, "red", "l"); F.append(f)


def f07():
    f = Fig("tb07_qm", 522, "荷重の位置で Q は段差になり、M はとがって最大になります。", "Q の符号が＋から−に変わる位置で、M は最大です。")
    b = Beam(6, S, [("P", 2, 30, "30 kN")]).solve(); X0, X1 = 200, 740; r = f.beam_load(b, X0, X1, 86, react="num", P_len=42, react_L=28); X = r["X"]; f.line(X(2), 98, X(2), 340, "slate", 1.3, "5 5")
    f.beam_diag(b, X0, X1, 254, 42, "Q", labels=[(0, "20 kN", 34, -16), (6, "−10 kN", -34, 16)]); f.beam_diag(b, X0, X1, 340, 58, "M")
    f.t(X1 + 48, 86, "A から 2 m に載る", 16, "slate", a="l"); f.t(X0 - 22, 86, "A", 19, "navy", True); f.t(X1 + 22, 86, "B", 19, "navy", True); f.t(X(4), 265, "−", 18, "blue", True); f.t(X1 + 34, 254, "30 kN の段差", 16, "blue", a="l"); f.t(X1 + 34, 352, "20 × 2 ＝ 40", 16, "red", a="l"); F.append(f)


def f08():
    f = Fig("tb08_toubunpu", 522, "Q が 0 になる中央で、曲げモーメントは最大になります。", "Q は直線、M は放物線（なめらかな曲線）です。")
    b = Beam(6, S, [("w", 0, 6, 10, "w = 10 kN/m")]).solve(); X0, X1 = 200, 740; r = f.beam_load(b, X0, X1, 80, react="num", react_L=28); X = r["X"]; f.line(X(3), 90, X(3), 340, "slate", 1.3, "5 5")
    f.beam_diag(b, X0, X1, 252, 42, "Q", labels=[(0, "30 kN", 34, -16), (6, "−30 kN", -34, 16)]); f.beam_diag(b, X0, X1, 340, 60, "M")
    f.t(X1 + 48, 80, "合計 60 kN", 16, "slate", a="l"); f.t(X0 - 22, 80, "A", 19, "navy", True); f.t(X1 + 22, 80, "B", 19, "navy", True); f.t(X1 + 34, 252, "中央で Q ＝ 0", 16, "blue", a="l"); f.t(X1 + 34, 352, "90 − 45 ＝ 45", 16, "red", a="l"); F.append(f)


def f09():
    f = Fig("tb09_koushiki", 384, "この3つを覚えておけば、単純梁の多くはすぐに答えが出ます。", "a ＝ b ＝ L/2 とすると、真ん中の式は左の式と同じになります。")
    ps = f.panels(["中央に集中荷重", "好きな位置に集中荷重", "等分布荷重"]); bs = [Beam(6, S, [("P", 3, 30, "P")]).solve(), Beam(6, S, [("P", 2, 30, "P")]).solve(), Beam(6, S, [("w", 0, 6, 10, "w")]).solve()]
    for i, (p, b, e) in enumerate(zip(ps, bs, ("\\frac{PL}{4}", "\\frac{Pab}{L}", "\\frac{wL^2}{8}"))):
        X0, X1 = p.x0 + 34, p.x1 - 34; r = f.beam_load(b, X0, X1, 126, P_len=34, w_h=26, sup_s=0.85)
        if i == 1: f.dim(X0, r["X"](2), 178, "a", size=15); f.dim(r["X"](2), X1, 178, "b", size=15)
        f.beam_diag(b, X0, X1, 202, 32, "M", labels=None, name=False); f.eq(p.cx, 270, "M_{max} = " + e, 20, "red")
    F.append(f)


def f10():
    f = Fig("tb10_atsumaru", 392, "同じ 60 kN でも、中央に集まると曲げモーメントは2倍になります。", "支点の近くに置くと曲げは小さくなりますが、近い側の反力とせん断力は大きくなります。")
    a, b = f.panels(["中央に集まった 60 kN", "全体に散らばった 60 kN"], ["r", "t"])
    for p, bm, s, c in ((a, Beam(6, S, [("P", 3, 60, "60 kN")]).solve(), "60 × 6 ÷ 4 ＝ 90 kN・m", "red"), (b, Beam(6, S, [("w", 0, 6, 10, "10 kN/m")]).solve(), "10 × 6^2 ÷ 8 ＝ 45 kN・m", "teald")):
        X0, X1 = p.x0 + 50, p.x1 - 50; f.beam_load(bm, X0, X1, 136, P_len=40, w_h=28); f.beam_diag(bm, X0, X1, 196, 1, "M", labels=None, name=False, scale=0.62); f.t(p.cx, 284, s, 19.5, c, True)
    F.append(f)


def f11():
    f = Fig("tb11_span", 398, "荷重 w と断面が同じなら、曲げはスパンの2乗、たわみは4乗で増えます。", "等分布荷重のとき。スパンが長い梁は、たわみで決まりやすくなります。")
    for p, pw, c, fl, dx in zip(f.panels(["曲げモーメント（スパンの2乗）", "たわみ（スパンの4乗）"]), (2, 4), ("red", "orange"), (F_M, "#fbe3cf"), (0, 0)):
        base = 280; f.line(p.x0 + 34, base, p.x1 - 34, base, "slate", 2)
        for i, k in enumerate((1, 1.5, 2)):
            v = k ** pw; h = v / 16 * 168; x = p.x0 + 100 + i * 128; f.rect(x - 32, base - h, 64, h, fl, c, 2); f.t(x, base - h - 15, "1" if i == 0 else (f"約{v:.1f}倍" if pw == 4 and i == 1 else f"{v:g}倍"), 18, c, True); f.t(x, base + 17, ("L", "1.5L", "2L")[i], 16.5, "navy", True)
    F.append(f)


def f12():
    f = Fig("tb12_tawami", 396, "たわみは、断面二次モーメント I を大きくすると小さくなります。", "E はヤング係数（材料の変形しにくさ）、I は断面の形で決まる曲がりにくさです。")
    for p, b, e in zip(f.panels(["中央に集中荷重", "等分布荷重"]), (Beam(6, S, [("P", 3, 30, "P")]).solve(), Beam(6, S, [("w", 0, 6, 10, "w")]).solve()), ("\\delta = \\frac{PL^3}{48EI}", "\\delta = \\frac{5wL^4}{384EI}")):
        X0, X1 = p.x0 + 50, p.x1 - 50; f.beam_load(b, X0, X1, 132, P_len=38, w_h=28); f.beam_defl(b, X0, X1, 135, 58); f.vdim(p.cx, 138, 192, "δ", "orange", 20); f.eq(p.cx, 262, e, 23)
    F.append(f)


def f13():
    f = Fig("tb13_kasane", 402, "別々に求めた曲げモーメントを、同じ位置どうしで足し算できます。", "A から 2 m の位置で 40 ＋ 40 ＝ 80 kN・m。最大値どうしを足すのではありません。")
    ps = f.panels(["集中荷重だけ", "等分布荷重だけ", "両方いっしょに載る"], ["n", "n", "t"], gap=40, divider=False)
    for k, (p, b) in enumerate(zip(ps, (Beam(6, S, [("P", 2, 30, "30 kN")]), Beam(6, S, [("w", 0, 6, 10, "10 kN/m")]), Beam(6, S, [("w", 0, 6, 10), ("P", 2, 30)])))):
        b.solve(); X0, X1 = p.x0 + 30, p.x1 - 30; X = lambda v: X0 + (X1 - X0) * v / 6
        if k < 2: f.beam_load(b, X0, X1, 160, P_len=36, w_h=26, sup_s=0.85)
        else:       # 荷重の見分けがつくように、集中荷重は分布荷重の帯より上から描く
            f.udl(X(0), X(2), 156.5, 26); f.udl(X(2), X(6), 156.5, 26, "10 kN/m", lx=X(4.2)); f.beam(X0, X1, 160); f.support("pin", X0, 163.5, s=0.85); f.support("roller", X1, 163.5, s=0.85); f.load(X(2), 156.5, 58, "30 kN", w=5.4)
        f.beam_diag(b, X0, X1, 214, 1, "M", labels=None, name=False, scale=0.62)
        v = b.at("M", 2); f.circle(X(2), 214 + v * 0.62, 4.5, "red", None); f.t(X(2) + 14, 214 + v * 0.62 + 20, f"{v:.0f} kN・m", 17, "red", True)
    f.t((ps[0].x1 + ps[1].x0) / 2, 180, "＋", 28, "navy", True); f.t((ps[1].x1 + ps[2].x0) / 2, 180, "＝", 28, "navy", True); F.append(f)


def f14():
    f = Fig("tb14_machigai", 436, "図の向き・反力の大小・荷重の置き換えの3つを、最後に見直します。")
    b = Beam(6, S, [("P", 2, 30)]).solve(); pc = Beam(6, S, [("P", 3, 60)]).solve()
    ps = f.panels(["M図を描く側", "反力の大小", "分布荷重の置き換え"])
    for p in ps: f.cross(p.x0 + 18, 86, 7); f.check(p.x0 + 18, 232, 9); f.line(p.x0 + 6, 212, p.x1 - 6, 212, "line", 1.3)
    p = ps[0]; X0, X1 = p.x0 + 52, p.x1 - 40; X = lambda v: X0 + (X1 - X0) * v / 6
    f.poly([(X0, 158), (X(2), 118), (X1, 158)], F_M, "red", 2.4); f.beam(X0, X1, 158, 5); f.t(p.cx, 190, "上側に描いてしまう", 16, "slate"); f.beam_diag(b, X0, X1, 262, 40, "M", labels=None, name=False); f.beam(X0, X1, 262, 5); f.t(p.cx, 334, "引張側（下側）に描く", 16.5, "teald", True)
    p = ps[1]
    for y, big, s, c in ((132, 1, "遠い側を大きくする", "slate"), (278, 0, "荷重に近い側が大きい", "teald")):
        X0, X1 = p.x0 + 52, p.x1 - 40; X = lambda v: X0 + (X1 - X0) * v / 6; f.load(X(1.4), y - 3, 26); f.beam(X0, X1, y, 5); f.react(X0, y, None, 22 if big else 42, w=3.4 if big else 5.4); f.react(X1, y, None, 42 if big else 22, w=5.4 if big else 3.4)
        f.t(p.cx, 190 if big else 334, s, 16 if big else 16.5, c, not big)
    p = ps[2]; X0, X1 = p.x0 + 52, p.x1 - 40; f.beam_diag(pc, X0, X1, 128, 1, "M", labels=None, name=False, scale=0.42); f.t(X0 + 74, 104, "切る前に全体を1本に", 15, "slate"); f.t(p.cx, 190, "中央の M が2倍になる", 16, "slate")
    XC = X0 + 124; y = 282; f.udl(X0, XC, y - 2, 18, w=1.6, c="#e3b894"); f.beam(X0, XC, y, 5); f.react(X0, y, None, 26, w=3.6); f.line(XC + 2, y - 30, XC + 2, y + 20, "red", 2.2, "6 4")
    f.load((X0 + XC) / 2, y - 2, 36, w=4.6); f.t((X0 + XC) / 2 + 10, y - 38, "左半分の合計", 14.5, "orange", a="l"); f.t(XC + 10, y + 2, "切り口", 15, "red", a="l"); f.t(p.cx, 334, "切ってから、その範囲をまとめる", 16.5, "teald", True, maxw=p.w - 6); F.append(f)


def f15():
    f = Fig("tb15_mondai", 296); f.panels("練習問題：反力・Q図・最大の曲げモーメントを求めよう", ["o"], bottom=296)
    b = Beam(8, [(0, "pin"), (8, "roller")], [("P", 3, 24, "24 kN")]).solve(); r = f.beam_load(b, 210, 730, 142, react={0: "R_A", 8: "R_B"}, react_L=26, P_len=40); X = r["X"]; f.t(182, 142, "A", 19, "navy", True); f.t(758, 142, "B", 19, "navy", True); f.dim(X(0), X(3), 268, "3 m", ext=256); f.dim(X(3), X(8), 268, "5 m", ext=256); F.append(f)


def f16():
    f = Fig("tb16_kaitou", 494, "R_A ＝ 15 kN、R_B ＝ 9 kN、最大の曲げモーメントは 45 kN・m です。", "確かめ：右側から計算しても 9 × 5 ＝ 45 kN・m で、同じ答えになります。")
    b = Beam(8, [(0, "pin"), (8, "roller")], [("P", 3, 24, "24 kN")]).solve(); X0, X1 = 200, 740; r = f.beam_load(b, X0, X1, 80, react="num", P_len=38, react_L=26); X = r["X"]; f.line(X(3), 92, X(3), 316, "slate", 1.3, "5 5")
    f.beam_diag(b, X0, X1, 236, 38, "Q", labels=[(0, "15 kN", 34, -16), (8, "−9 kN", -30, 16)]); f.beam_diag(b, X0, X1, 316, 54, "M"); f.t(X0 - 22, 80, "A", 19, "navy", True); f.t(X1 + 22, 80, "B", 19, "navy", True); f.t(X(5.5), 247.5, "−", 18, "blue", True); f.t(X1 + 34, 236, "段差は 24 kN", 16, "blue", a="l"); f.t(X1 + 34, 326, "15 × 3 ＝ 45", 16, "red", a="l"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13, f14, f15, f16): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
