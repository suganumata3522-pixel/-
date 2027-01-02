# -*- coding: utf-8 -*-
"""鉄骨ブレースの種類 — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *; from ks import *
from mech import Frame
F = []
WC, GP = "#b24d0c", "#a5dccf"


class Fig(Fig):
    """数式の = と × の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("×", "\\,×\\,").replace("=", "\\,=\\,").replace("≒", "\\,≒\\,"), *a, **k)


def bframe(kind, W=4.0, H=3.0, Pv=1.0, weak=None):
    """柱と梁（脚はピン、角はピン）にブレースを入れた骨組。右向きの力 Pv で解く"""
    fr = Frame(); fr.node("A", 0, 0).node("B", W, 0).node("C", 0, H).node("D", W, H); EA, EI, EB = 1.3e6, 9.7e3, 9.3e4; br = lambda n, i, j, a=1: fr.member(n, i, j, EI=1e-3, EA=EB * (1e-6 if n == weak else a), hinge_i=True, hinge_j=True)
    col = lambda n, i, j, **k: fr.member(n, i, j, EI=EI, EA=EA, **k); fr.support("A", "pin").support("B", "pin").nodal("C", fx=Pv)
    if kind in ("X", "one", "oneR", "xten"):
        col("c1", "A", "C"); col("c2", "B", "D"); col("g", "C", "D", hinge_i=True, hinge_j=True)
        if kind != "oneR": br("b1", "A", "D")
        if kind in ("X", "oneR"): br("b2", "B", "C")
        if kind == "xten": br("b2", "B", "C", 1e-6)
    elif kind == "chev": fr.node("M", W / 2, H); col("c1", "A", "C"); col("c2", "B", "D"); col("g1", "C", "M", hinge_i=True); col("g2", "M", "D", hinge_j=True); br("b1", "A", "M"); br("b2", "B", "M")
    elif kind == "V": fr.node("M", W / 2, 0).support("M", "pin"); col("c1", "A", "C"); col("c2", "B", "D"); col("g", "C", "D", hinge_i=True, hinge_j=True); br("b1", "M", "C"); br("b2", "M", "D")
    elif kind == "K": fr.node("M", 0, H / 2); col("c1", "A", "M"); col("c3", "M", "C"); col("c2", "B", "D"); col("g", "C", "D", hinge_i=True, hinge_j=True); br("b1", "M", "B"); br("b2", "M", "D")
    elif kind == "knee": e = 1.0; fr.node("E", 0, H - e).node("G", e, H).node("E2", W, H - e).node("G2", W - e, H); col("c1", "A", "E"); col("c3", "E", "C"); col("c2", "B", "E2"); col("c4", "E2", "D"); col("g1", "C", "G", hinge_i=True); col("g2", "G", "G2"); col("g3", "G2", "D", hinge_j=True); br("b1", "E", "G"); br("b2", "E2", "G2")
    return fr, fr.solve()


def draw(f, fr, r, ox, oy, s, w=6, bw=6, thin=None):
    v = f.frame(fr, ox, oy, s)
    for n, m in fr.members.items():
        if n[0] == "b": N = r.info[n]["N"][0]; f.mem(v.pt(m["i"]), v.pt(m["j"]), bw, "teal" if N > 0 else "purple") if n != thin else None
        else: f.mem(v.pt(m["i"]), v.pt(m["j"]), w)
    return v


def f01():
    f = Fig("brs01_toha", 540, "壁のブレースと屋根のブレースが、横の力をつないで基礎へ流します。", "屋根の力は、水平ブレースを通って、鉛直ブレースのある面に集まります。")
    f.panels("建物の中のブレース（外壁と屋根の板は省いた図）", ["n"], divider=False); s, dx, dy, hz = 132, 96, -72, 150; ox, oy = 112, 404
    P = lambda x, y, z: (ox + x * s + y * dx, oy + y * dy - z * hz); L = lambda p, q, c="navy", w=5: f.line(*P(*p), *P(*q), c, w, cap="round")
    for x in range(5): L((x, 2, 0), (x, 2, 1), "#a9b7c6", 3.6)
    L((0, 2, 1), (4, 2, 1), "navy", 4)
    for x in range(5): L((x, 0, 1), (x, 2, 1), "navy", 4)
    L((0, 1, 1), (4, 1, 1), "#8fa0b2", 2.6)
    for x in (0, 3):
        for y in (0, 1): L((x, y, 1), (x + 1, y + 1, 1), "blue", 4); L((x + 1, y, 1), (x, y + 1, 1), "blue", 4)
    for x in (0, 3): L((x, 0, 0), (x + 1, 0, 1), "teal", 6); L((x + 1, 0, 0), (x, 0, 1), "teal", 6)
    for x in range(5): L((x, 0, 0), (x, 0, 1), "navy", 6.5)
    L((0, 0, 1), (4, 0, 1), "navy", 6.5); f.line(60, oy + 5, 880, oy + 5, "slate", 2); [f.poly([(P(x, 0, 0)[0] - 15, oy + 5), (P(x, 0, 0)[0] + 15, oy + 5), (P(x, 0, 0)[0] + 15, oy + 18), (P(x, 0, 0)[0] - 15, oy + 18)], CONC, "navy", 1.6) for x in range(5)]
    f.t(470, 84, "水平ブレース（屋根や床の面）", 18, "blue", True); f.leader(366, 94, *P(.5, 1.5, 1), "blue"); f.leader(590, 94, *P(3.45, 1.55, 1), "blue"); f.t(P(2.5, 0, .5)[0], P(2, 0, .5)[1] - 12, "鉛直ブレース", 18, "teald", True); f.t(P(2.5, 0, .5)[0], P(2, 0, .5)[1] + 14, "（壁の面）", 16.5, "teald"); f.leader(P(2.5, 0, .5)[0] + 54, P(2, 0, .5)[1] - 20, *P(3.28, 0, .72), "teald")
    f.hload(P(0, 0, 1)[0] - 10, P(0, 0, 1)[1], 52, None); f.t(P(0, 0, 1)[0] - 42, P(0, 0, 1)[1] - 22, "横の力", 17, WC, True); F.append(f)


def f02():
    f = Fig("brs02_katachi", 640, "配置の形で、開口のとりやすさと、柱や梁にかかる力が変わります。", "右向きの力がかかったときの、引張（緑）と圧縮（紫）です。計算した結果で塗り分けました。")
    it = [("X", "X形（たすき掛け）", "引張だけでも効く"), ("one", "片側に1本", "押す力にも効く太さが要る"), ("chev", "逆V形（山形）", "下側を通りやすい"), ("V", "V形", "上側に窓をとりやすい"), ("K", "柱に集まるK形", "片方が曲がると、柱を押す"), ("knee", "方杖（ほうづえ）", "開口は広いが、柱が曲がる")]
    for row in (0, 1):
        ps = f.panels([x[1] for x in it[row * 3:row * 3 + 3]], ["n", "n", "n"] if row == 0 else ["n", "r", "r"], y=row * 282, bottom=row * 282 + 268, size=19, hh=46)
        for p, (k, nm, tx) in zip(ps, it[row * 3:row * 3 + 3]):
            fr, r = bframe(k); s = 41; ox, oy = p.cx - 2 * s + 6, row * 282 + 212; v = draw(f, fr, r, ox, oy, s); f.line(ox - 22, oy + 5, ox + 4 * s + 22, oy + 5, "slate", 2); [f.node(*v.pt(n), 4.6) for n in "ABCD" + ("M" if k == "V" else "")]; f.hload(ox - 8, oy - 3 * s, 34, None); f.t(p.cx, row * 282 + 244, tx, 16.5, "navy" if k not in ("K", "knee") else "red", True)
    F.append(f)


def wave(f, p, q, a=7, n=3, c="#9fb0c2", w=3.4):
    """たるんだ部材"""
    L = math.dist(p, q); u = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); m = (-u[1], u[0]); f.curve([(p[0] + u[0] * L * t + m[0] * a * math.sin(n * math.pi * t), p[1] + u[1] * L * t + m[1] * a * math.sin(n * math.pi * t)) for t in [i / 48 for i in range(49)]], c, w)


def f03():
    f = Fig("brs03_hippari", 480, "引張ブレースは、2本を交差させます。引っ張られる1本だけが働きます。", "押される側の細い部材は、すぐに横へ曲がるので、働かないとみます。")
    ps = f.panels(["右へ押されたとき", "左へ押されたとき"], ["n", "n"]); s = 58
    for k, p in enumerate(ps):
        fr, r = bframe("xten"); ox, oy = p.cx - 2 * s, 306; v = f.frame(fr, ox, oy, s); d = 14 * (1 if k == 0 else -1); A, B, C, D = [v.pt(n) for n in "ABCD"]; C2, D2 = (C[0] + d, C[1]), (D[0] + d, D[1])
        for a, b in ((A, C2), (B, D2), (C2, D2)): f.mem(a, b, 7)
        on, off = ((A, D2), (B, C2)) if k == 0 else ((B, C2), (A, D2)); wave(f, *off); f.mem(*on, 7, "teal"); f.line(A[0] - 26, oy + 6, B[0] + 26, oy + 6, "slate", 2.2); [f.node(*n, 5.5) for n in (A, B, C2, D2)]
        f.hload(C2[0] - 9 if k == 0 else D2[0] + 9, C2[1], 52, None, right=k == 0); f.t(C2[0] - 36 if k == 0 else D2[0] + 36, C2[1] - 24, "横の力", 17, WC, True); mx = (on[0][0] + on[1][0]) / 2; q = 1 if k == 0 else -1; f.t(mx, 166, "働く", 18, "teald", True); f.leader(mx + 22 * q, 173, on[0][0] + (on[1][0] - on[0][0]) * .68, on[0][1] + (on[1][1] - on[0][1]) * .68 - 2, "teald"); f.t(mx, 276, "ゆるむ", 17.5, "slate", True); f.leader(mx + 30 * q, 270, off[0][0] + (off[1][0] - off[0][0]) * (.24 if k == 0 else .24) + 6 * q, off[0][1] + (off[1][1] - off[0][1]) * .24 + 2)
        f.t(p.cx, 352, ("右上がりの1本が引張", "左上がりの1本が引張")[k], 17.5, "teald", True)
    F.append(f)


def f04():
    f = Fig("brs04_asshuku", 500, "長さ 5 m の細い丸鋼は、押すとすぐ曲がります。太い鋼管は、圧縮にも使えます。", "曲がる力は、両端が回転できるときの座屈の理論値です。設計では、これより小さい値を使います。")
    ps = f.panels(["丸鋼（直径 24 mm）", "角形鋼管（100×100×4.5）"], ["r", "t"])
    for k, p in enumerate(ps):
        x0, x1, y = p.x0 + 82, p.x1 - 82, 112
        if k == 0: f.curve([(x0 + 4 + (x1 - x0 - 8) * i / 40, y + 34 * math.sin(math.pi * i / 40)) for i in range(41)], "purple", 5); f.line(x0, y, x1, y, "#9fb0c2", 2, "6 5")
        else: f.rect(x0, y - 9, x1 - x0, 18, "#d9cdec", "purple", 2.2)
        f.arrow(x0 - 56, y, x0 - 2, y, "orange", 5, 14); f.arrow(x1 + 56, y, x1 + 2, y, "orange", 5, 14); s = .92; cy = 226
        if k == 0: f.circle(p.cx - 128, cy, 12 * s, STEEL, "navy", 2)
        else: boxsec(f, p.cx - 128, cy, 100 * s, 100 * s, 4.5 * s, r=8)
        f.t(p.cx - 62, cy - 26, "細長比（長さ ÷ 断面二次半径）", 15.5, "slate", a="l", maxw=250); f.eq(p.cx - 62, cy + 8, (r"5000÷6≒833", r"5000÷38.7≒129")[k], 20, "navy", "l"); f.t(p.cx, 312, "押して曲がる力", 16.5, "slate"); f.eq(p.cx, 346, (r"約\,1.3\,kN", r"約\,200\,kN")[k], 26, ("red", "teald")[k]); f.t(p.cx, 388, ("引張だけで使う", "引張にも圧縮にも使える")[k], 18, ("red", "teald")[k], True)
    F.append(f)


def f05():
    f = Fig("brs05_henshin", 500, "地震の力を、決めた場所で吸収させるブレースもあります。", "偏心ブレースは梁の短い部分を、座屈拘束ブレースは芯の鋼材を、先に伸び縮みさせます。")
    a, b = f.panels(["偏心ブレース", "座屈拘束ブレース"], ["o", "t"]); s = 62; ox, oy = a.cx - 2 * s, 306; P = lambda x, y: (ox + x * s, oy - y * s); [f.mem(P(x, 0), P(x, 3), 7) for x in (0, 4)]; f.mem(P(0, 3), P(4, 3), 7); f.mem(P(0, 0), P(1.55, 3), 6, "teal"); f.mem(P(4, 0), P(2.45, 3), 6, "purple"); f.line(*P(1.55, 3), *P(2.45, 3), "orange", 11); f.line(ox - 26, oy + 6, ox + 4 * s + 26, oy + 6, "slate", 2.2); [f.node(*P(x, y), 5) for x, y in ((0, 0), (4, 0))]; f.t(a.cx, 90, "ここを先に変形させる", 17.5, WC, True); f.leader(a.cx, 101, a.cx, 114, WC); f.t(a.cx, 214, "交点をずらす", 17, "navy", True); f.leader(a.cx - 30, 203, *P(1.5, 2.72)); f.leader(a.cx + 30, 203, *P(2.5, 2.72)); f.hload(ox - 9, oy - 3 * s, 42, None); f.t(a.cx, 364, "引張と圧縮の両方が働く", 17, "navy", True)
    x0, x1, y = b.x0 + 40, b.x1 - 40, 150; f.rect(x0 + 70, y - 31, x1 - x0 - 140, 62, "#dde7ee", "navy", 2.2); f.rect(x0 + 76, y - 25, x1 - x0 - 152, 50, "#efe7d6", None); f.rect(x0 + 50, y - 9, x1 - x0 - 100, 18, "#f0b48f", "orange", 2); [f.rect(x, y - 19, 52, 38, STEEL, "navy", 2) for x in (x0, x1 - 52)]; [bolts(f, [x + 15, x + 37], [y - 9, y + 9], 3.6, "dot") for x in (x0, x1 - 52)]
    f.t(b.cx, 92, "芯の鋼材（伸び縮みする）", 17, WC, True); f.leader(b.cx - 30, 103, b.cx - 40, y - 8, WC); f.t(b.cx, 218, "まわりを囲む材（曲がりを防ぐ）", 17, "navy", True); f.leader(b.cx + 20, 207, b.cx + 30, y + 22); cx, cy = b.cx - 92, 296; f.rect(cx - 36, cy - 36, 72, 72, "#dde7ee", "navy", 2.2, 4); f.rect(cx - 30, cy - 30, 60, 60, "#efe7d6", None); f.rect(cx - 24, cy - 6, 48, 12, "#f0b48f", "orange", 1.8); f.t(b.cx - 36, cy - 12, "切り口", 16.5, "slate", a="l"); f.t(b.cx - 36, cy + 14, "間にモルタルを詰める例", 16.5, "navy", a="l", maxw=210); f.t(b.cx, 364, "押しても曲がらず、同じ力で働く", 17, "teald", True); F.append(f)


def f06():
    f = Fig("brs06_danmen", 430, "細い断面は引張だけ、広がった断面は圧縮にも使えます。", "山形鋼・溝形鋼・平鋼は、長さや本数によって、圧縮も受け持たせることがあります。")
    f.panels("ブレースに使う断面（切り口）", ["n"], divider=False); y = 148; xs = [92, 216, 340, 466, 596, 726, 852]; x = xs
    f.circle(x[0], y, 9, STEEL, "navy", 2.2); f.rect(x[1] - 5, y - 32, 10, 64, STEEL, "navy", 2.2); angsec(f, x[2] - 27, y + 27, 56, 56, 6); angsec(f, x[3] + 4, y + 27, 56, 50, 6); f.poly([(x[3] - 4, y + 27), (x[3] - 4, y - 29), (x[3] - 10, y - 29), (x[3] - 10, y + 21), (x[3] - 54, y + 21), (x[3] - 54, y + 27)], STEEL, "navy", 2.2); f.hsec(x[4], y, 72, 72, 5, 7); pipesec(f, x[5], y, 72, 5); boxsec(f, x[6], y, 72, 72, 5, r=7)
    for xx, n1, n2 in zip(x, ("丸鋼", "平鋼", "山形鋼", "山形鋼", "H形鋼", "円形鋼管", "角形鋼管"), ("", "", "1本", "2本合わせ", "", "", "")): f.t(xx, 214, n1, 17.5, "navy", True); f.t(xx, 238, n2, 15.5, "slate") if n2 else None
    f.rect(44, 268, 352, 54, "#e3f3ee", None, rx=6); f.t(220, 295, "引張ブレースに使う", 18, "teald", True); f.rect(414, 268, 484, 54, "#ece5f5", None, rx=6); f.t(656, 295, "圧縮も受け持たせやすい", 18, "purple", True); F.append(f)


def thread(f, x0, x1, cy, R, p=6, c="navy"):
    n = max(1, int((x1 - x0) / p)); p = (x1 - x0) / n; up = [(x0 + p * i + (p / 2 if j else 0), cy - (R * .84 if j else R)) for i in range(n) for j in (0, 1)] + [(x1, cy - R)]; f.poly(up + [(x, 2 * cy - y) for x, y in reversed(up)], "#dbe3ec", c, 1.5)


def f07():
    f = Fig("brs07_turnbuckle", 500, "真ん中の胴を回すと、左右のねじが同時に引き寄せられ、ブレースが張ります。", "胴の中が見える形を割枠式、平らな端の形を羽子板といいます。名前は、板の形が羽子板に似ているためです。")
    f.panels("ターンバックルの付いた、丸鋼のブレース", ["n"], divider=False); cy = 172; R = 9; xa, xb = 86, 854
    for sgn, xe in ((1, xa), (-1, xb)):
        g = [(xe - sgn * 62, cy - 52), (xe + sgn * 46, cy - 52), (xe + sgn * 46, cy + 52), (xe - sgn * 62, cy + 52)]; f.poly(g, GP, "teald", 2.2); hb = [(xe - sgn * 14, cy - 27), (xe + sgn * 62, cy - 27), (xe + sgn * 92, cy - R), (xe + sgn * 92, cy + R), (xe + sgn * 62, cy + 27), (xe - sgn * 14, cy + 27)]; f.poly(hb, STEEL, "navy", 2.2); bolts(f, [xe + sgn * 16], [cy], 8.5)
    f.rect(xa + 92, cy - R, 168, 2 * R, STEEL, "navy", 2); f.rect(xb - 92 - 168, cy - R, 168, 2 * R, STEEL, "navy", 2); t0, t1 = xa + 260, xb - 260; thread(f, t0, t0 + 92, cy, R); thread(f, t1 - 92, t1, cy, R)
    bx0, bx1 = t0 + 26, t1 - 26; f.rect(bx0, cy - 29, bx1 - bx0, 11, "#f2c9a5", "orange", 2); f.rect(bx0, cy + 18, bx1 - bx0, 11, "#f2c9a5", "orange", 2); [f.rect(x, cy - 29, 30, 58, "#f2c9a5", "orange", 2) for x in (bx0, bx1 - 30)]
    f.path(f"M {470 - 20} {cy - 46} A 30 52 0 0 1 {470 + 22} {cy - 40}", "red", 4); f.poly([(470 + 29, cy - 33), (470 + 12, cy - 38), (470 + 27, cy - 50)], "red"); f.t(470, 84, "胴を回す", 18, "red", True); f.t(470, 236, "ターンバックル胴（割枠式）", 17.5, WC, True); f.leader(470, 225, 470, cy + 30, WC); f.t(250, 110, "軸（丸鋼）", 17, "navy", True); f.leader(250, 121, 256, cy - 11); f.t(214, 256, "羽子板", 17.5, "navy", True); f.leader(200, 245, xa + 52, cy + 24); f.t(690, 110, "軸（丸鋼）", 17, "navy", True); f.leader(690, 121, 684, cy - 11); f.t(112, 92, "ガセットプレート", 16.5, "teald", True); f.leader(100, 103, xa - 40, cy - 46, "teald")
    f.t(634, 262, "左ねじ", 17.5, "blue", True); f.leader(620, 251, t1 - 14, cy + 11, "blue"); f.t(306, 262, "右ねじ", 17.5, "blue", True); f.leader(320, 251, t0 + 14, cy + 11, "blue"); f.arrow(300, 318, 400, 318, "teal", 6, 16); f.arrow(640, 318, 540, 318, "teal", 6, 16); f.t(470, 318, "引き寄せる", 18, "teald", True); f.t(470, 364, "左右でねじの向きが逆なので、1つの回転で両方が締まる", 17, "navy", True); F.append(f)


def f08():
    f = Fig("brs08_tarumi", 500, "たるみがあると、建物が動いてから、やっとブレースが効き始めます。", "長さ 5 m・直径 24 mm の丸鋼で、幅 4 m・高さ 3 m の骨組を支える例です。たるみは 5 mm としました。")
    a, b = f.panels(["たるんだブレース", "横の力と、建物の動き"], ["r", "n"], [1, 1.25]); s = 54; ox, oy = a.cx - 2 * s, 296; P = lambda x, y: (ox + x * s, oy - y * s)
    for p, q in (((0, 0), (0, 3)), ((4, 0), (4, 3)), ((0, 3), (4, 3))): f.mem(P(*p), P(*q), 7)
    wave(f, P(0, 0), P(4, 3), 12, 1, "slate", 4); f.line(*P(0, 0), *P(4, 3), "#9fb0c2", 1.8, "6 5"); f.line(ox - 26, oy + 6, ox + 4 * s + 26, oy + 6, "slate", 2.2); [f.node(*P(x, y), 5.5) for x in (0, 4) for y in (0, 3)]; f.hload(ox - 9, oy - 3 * s, 46, None); f.t(a.cx - 54, 176, "たるみ", 17.5, "red", True); f.t(a.cx, 344, "ぴんと張るまで、力は出ない", 17.5, "red", True)
    k = 205 * math.pi * 144 * .64 / 5000; d0 = 5 / .8; x0, y0, sx, sy = b.x0 + 84, 334, 26, 3.35; f.line(x0, y0, x0 + 13.6 * sx, y0, "slate", 2); f.line(x0, y0, x0, y0 - 72 * sy, "slate", 2)
    for v in (0, 5, 10): f.line(x0 + v * sx, y0, x0 + v * sx, y0 + 6, "slate", 1.6); f.t(x0 + v * sx, y0 + 20, str(v), 15.5, "slate")
    f.t(x0 + 13.6 * sx, y0 + 42, "建物の動き〔mm〕", 15.5, "slate", a="r")
    for v in (30, 60): f.line(x0 - 6, y0 - v * sy, x0, y0 - v * sy, "slate", 1.6); f.t(x0 - 12, y0 - v * sy, str(v), 15.5, "slate", a="r")
    f.t(x0 - 20, y0 - 72 * sy - 16, "横の力〔kN〕", 15.5, "slate", a="l"); f.line(x0, y0 - 60 * sy, x0 + 13 * sx, y0 - 60 * sy, "#c3ced8", 1.6, "5 5"); f.line(x0, y0, x0 + 68 / k * sx, y0 - 68 * sy, "teal", 5); f.curve([(x0, y0 - 1.5), (x0 + d0 * sx, y0 - 1.5), (x0 + (d0 + 68 / k) * sx, y0 - 68 * sy)], "red", 5)
    X1, X2 = x0 + 60 / k * sx, x0 + (d0 + 60 / k) * sx; f.circle(X1, y0 - 60 * sy, 6, "white", "teal", 3); f.circle(X2, y0 - 60 * sy, 6, "white", "red", 3); f.t(X1 - 12, y0 - 60 * sy - 20, "約 5 mm", 17, "teald", True, "r"); f.t(X2 + 4, y0 - 60 * sy - 20, "約 11 mm", 17, "red", True, "r"); f.t(x0 + 3.6 * sx, y0 - 22 * sy, "張った場合", 16.5, "teald", True, "l"); f.t(x0 + 9.9 * sx, y0 - 22 * sy, "たるみあり", 16.5, "red", True, "l"); F.append(f)


def f09():
    f = Fig("brs09_suihei", 500, "水平ブレースは、床や屋根の形を保ち、横の力を壁のブレースまで運びます。", "上から見た図です。変形は、大きく描いています。コンクリートの床があれば、床がこの役割をします。")
    ps = f.panels(["水平ブレースなし", "水平ブレースあり"], ["r", "t"]); sx, sy = 78, 74
    for k, p in enumerate(ps):
        ox, oy = p.cx - 2 * sx, 108; bow = (lambda x: 30 * (1 - ((x - 2) / 2)**2)) if k == 0 else (lambda x: 5); P = lambda x, y: (ox + x * sx, oy + y * sy + bow(x)); f.rect(ox, oy, 4 * sx, 2 * sy, "none", "#9fb0c2", 2, dash="6 5")
        for y in (0, 1, 2): f.curve([P(i / 10, y) for i in range(41)], "navy", 5 if y != 1 else 3)
        for x in range(5): f.mem(P(x, 0), P(x, 2), 5)
        if k: [(f.line(*P(x, y), *P(x + 1, y + 1), "blue", 3.6), f.line(*P(x + 1, y), *P(x, y + 1), "blue", 3.6)) for x in range(4) for y in (0, 1)]
        for x in (0, 4): f.line(*P(x, 0), *P(x, 2), "teal", 10)
        [f.load(ox + x * sx, oy - 4, 26, None, w=3.6) for x in range(5)]; f.t(ox - 16, oy + sy + 34, "壁", 16, "teald", True, "r"); f.t(ox + 4 * sx + 14, oy + sy + 34, "壁", 16, "teald", True, "l"); f.t(p.cx, 326, ("真ん中が大きく動く", "全体がそろって動く")[k], 18, ("red", "teald")[k], True); f.t(p.cx, 356, ("力が壁のブレースへ届きにくい", "力が両端の壁のブレースへ流れる")[k], 16.5, "navy"); f.t(p.cx, 388, "緑は、鉛直ブレースのある壁", 15.5, "slate")
    F.append(f)


def f10():
    f = Fig("brs10_kakudo", 480, "ブレースの角度が急なほど、大きな軸力がかかります。", "1本の引張ブレースで、横の力 P を受ける場合です。角度は、床からの角度 θ（シータ）です。")
    ps = f.panels(["角度 30°", "角度 45°", "角度 60°"], ["t", "n", "r"], size=20.5); H = 128
    for p, th in zip(ps, (30, 45, 60)):
        W_ = H / math.tan(math.radians(th)); ox, oy = p.cx - W_ / 2 + 12, 272; P = lambda x, y: (ox + x, oy - y); [f.mem(P(x, 0), P(x, H), 6) for x in (0, W_)]; f.mem(P(0, H), P(W_, H), 6); f.mem(P(0, 0), P(W_, H), 4 + 3 / math.cos(math.radians(th)), "teal"); f.line(ox - 18, oy + 6, ox + W_ + 18, oy + 6, "slate", 2); [f.node(*P(x, y), 5) for x in (0, W_) for y in (0, H)]; f.hload(ox - 7, oy - H, 32, None); f.t(ox - 26, oy - H - 20, "P", 18, "orange", True); angle(f, ox, oy, 40, 0, th, None, "red", 2.4); f.t(ox + (54 if th < 60 else 50), oy - (14 if th == 30 else 17), "θ", 16.5, "red", True); f.eq(p.cx, 320, r"N=%s\,P" % {30: "1.15", 45: "1.41", 60: "2.00"}[th], 24, {30: "teald", 45: "navy", 60: "red"}[th]); f.t(p.cx, 362, {30: "長いが、力は小さい", 45: "長さも力も中くらい", 60: "短いが、力は2倍"}[th], 16.5, "navy", True)
    F.append(f)


def f11():
    f = Fig("brs11_rei", 500, "横の力 60 kN は、ブレースでは 75 kN の引張力になります。", "柱の脚には、45 kN の引き抜く力と押す力も加わります。建物の重さと、脚の横向きの力は省きました。")
    a, b = f.panels(["骨組にかかる力", "ブレースの力を求める"], ["n", "t"], [1.15, 1]); s = 56; ox, oy = a.cx - 2 * s + 4, 288; P = lambda x, y: (ox + x * s, oy - y * s)
    for p, q in (((0, 0), (0, 3)), ((4, 0), (4, 3)), ((0, 3), (4, 3))): f.mem(P(*p), P(*q), 7)
    f.mem(P(0, 0), P(4, 3), 7, "teal"); wave(f, P(4, 0), P(0, 3), 5, 3, "#b6c2cf", 3); [f.node(*P(x, y), 5.5) for x in (0, 4) for y in (0, 3)]; f.hload(ox - 9, oy - 3 * s, 48, None); f.t(ox - 34, oy - 3 * s - 22, "60 kN", 18, "orange", True); f.dim(ox, ox + 4 * s, 384, "4.0 m", "navy", 16.5); f.vdim(ox + 4 * s + 30, oy - 3 * s, oy, "3.0 m", "navy", 16.5, "r"); f.t(a.cx + 4, 148, "75 kN", 18, "teald", True); f.leader(a.cx + 30, 156, ox + 4 * s * .69, oy - 3 * s * .69 - 2, "teald"); f.arrow(ox, oy + 12, ox, oy + 52, "teal", 4.6, 13); f.arrow(ox + 4 * s, oy + 54, ox + 4 * s, oy + 14, "teal", 4.6, 13); f.t(ox + 14, oy + 26, "45 kN", 17, "teald", True, "l"); f.t(ox + 14, oy + 49, "引き抜きを止める力", 15.5, "teald", a="l"); f.t(ox + 4 * s + 14, oy + 26, "45 kN", 17, "teald", True, "l"); f.t(ox + 4 * s + 14, oy + 49, "支える力", 15.5, "teald", a="l")
    X, Y, k = b.cx - 92, 236, 46; f.poly([(X, Y), (X + 4 * k, Y), (X + 4 * k, Y - 3 * k)], "#e3f3ee", "teal", 3); f.t(X + 2 * k, Y + 22, "4", 18, "navy", True); f.t(X + 4 * k + 18, Y - 1.5 * k, "3", 18, "navy", True); f.t(X + 2 * k - 20, Y - 1.5 * k - 14, "5", 18, "teald", True); right_angle(f, X + 4 * k, Y, 13, -1, -1); f.t(b.cx, 290, "ブレースの長さ ÷ 幅 ＝ 5 ÷ 4", 17, "navy", True); f.eq(b.cx, 330, r"60×\frac{5}{4}=75\,kN", 22, "teald"); f.eq(b.cx, 384, r"60×\frac{3}{4}=45\,kN", 20, "navy"); F.append(f)


def f12():
    f = Fig("brs12_machigai", 560, "引張ブレースは必ず2本1組にし、釣合い良く置き、たるみをなくします。", "平面図の緑の線は、鉛直ブレースのある面です。")
    ps = f.panels(["引張ブレースが1本だけ", "片側に寄せて置く", "たるんだまま"], ["r", "r", "r"], size=19.5)
    for p in ps: f.rect(p.x0 + 4, 64, p.w - 8, 196, "#fdf1ed", None); f.rect(p.x0 + 4, 268, p.w - 8, 200, "#e9f6f1", None); f.cross(p.x0 + 24, 86); f.check(p.x0 + 24, 292)
    a, b, c = ps; s = 32
    for y0, ok in ((196, 0), (400, 1)):
        x0 = a.cx - 2 * s; P = lambda x, y: (x0 + x * s, y0 - y * s); [f.mem(P(x, 0), P(x, 3), 5) for x in (0, 4)]; f.mem(P(0, 3), P(4, 3), 5); wave(f, P(0, 0), P(4, 3), 5, 3, "#9fb0c2", 3.2)
        if ok: f.mem(P(4, 0), P(0, 3), 5, "teal")
        f.hload(P(4, 3)[0] + 7, P(4, 3)[1], 34, None, right=False); f.t(a.cx, y0 + 30, "逆向きの力に効かない" if not ok else "2本を交差させる", 17, "red" if not ok else "teald", True)
        x0 = b.cx - 62; yy = y0 - 92; w, h = 124, 80
        if not ok: th = math.radians(7); C = lambda x, y: (x0 + x * math.cos(th) - y * math.sin(th) + 5, yy + y * math.cos(th) + x * math.sin(th) - 2); f.rect(x0, yy, w, h, "none", "#9fb0c2", 1.8, dash="5 4"); f.poly([C(0, 0), C(w, 0), C(w, h), C(0, h)], "#eef3f7", "navy", 3); f.line(*C(0, 0), *C(0, h), "teal", 8)
        else: f.rect(x0, yy, w, h, "#eef3f7", "navy", 3); [f.line(x, yy, x, yy + h, "teal", 8) for x in (x0, x0 + w)]
        f.load(x0 + w / 2, yy - 3 + (0 if ok else -2), 22, None, w=3.6); f.t(b.cx, y0 + 30, "平面がねじれる" if not ok else "両側に、釣合い良く", 17, "red" if not ok else "teald", True); x0 = c.cx - 2 * s; P = lambda x, y: (x0 + x * s, y0 - y * s); [f.mem(P(x, 0), P(x, 3), 5) for x in (0, 4)]; f.mem(P(0, 3), P(4, 3), 5)
        if ok: f.mem(P(0, 0), P(4, 3), 4.5, "teal"); f.mem(P(4, 0), P(0, 3), 4.5, "teal")
        else: wave(f, P(0, 0), P(4, 3), 9, 1, "slate", 3.4); wave(f, P(4, 0), P(0, 3), -9, 1, "slate", 3.4)
        f.t(c.cx, y0 + 30, "初めのうち、効かない" if not ok else "胴を回して、張っておく", 17, "red" if not ok else "teald", True)
    F.append(f)


def f13():
    f = Fig("brs13_mondai", 400, None); a, b = f.panels(["問1・問2　骨組", "問3　ブレースの太さ"], ["o", "o"], [1.2, 1]); s = 31; ox, oy = a.cx - 3 * s, 268; P = lambda x, y: (ox + x * s, oy - y * s)
    for p, q in (((0, 0), (0, 4.5)), ((6, 0), (6, 4.5)), ((0, 4.5), (6, 4.5))): f.mem(P(*p), P(*q), 7)
    wave(f, P(6, 0), P(0, 4.5), 5, 3, "#b6c2cf", 3); f.mem(P(0, 0), P(6, 4.5), 7, "teal"); f.line(ox - 24, oy + 6, ox + 6 * s + 24, oy + 6, "slate", 2.2); [f.node(*P(x, y), 5.5) for x in (0, 6) for y in (0, 4.5)]; f.hload(ox - 9, oy - 4.5 * s, 48, None); f.t(ox - 36, oy - 4.5 * s - 22, "80 kN", 18, "orange", True); f.dim(ox, ox + 6 * s, oy + 30, "6.0 m", "navy", 17); f.vdim(ox + 6 * s + 28, oy - 4.5 * s, oy, "4.5 m", "navy", 17, "r"); f.t(a.cx, 344, "ブレースの引張力と、柱の脚の引き抜きは？", 17, WC, True)
    for x, d, nm, ae in ((b.cx - 84, 24, "M24", "353 mm²"), (b.cx + 84, 27, "M27", "459 mm²")): f.circle(x, 166, d * 1.5, STEEL, "navy", 2.4); f.circle(x, 166, math.sqrt({24: 353, 27: 459}[d] / math.pi) * 3, GP, "teald", 2); f.t(x, 226, nm, 19, "navy", True); f.t(x, 252, ae, 17, "teald", True)
    f.t(b.cx, 286, "ねじ部の有効断面積", 16, "slate"); f.t(b.cx, 344, "どちらを選ぶ？（F ＝ 235 N/mm²）", 17, WC, True); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
