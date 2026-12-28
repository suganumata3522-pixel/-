# -*- coding: utf-8 -*-
"""静定ラーメン — 図版"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *
from models import *
F = []
GRAY = "#b7c3cf"


def roof(f, v, h, label=None, l="C", r="D", size=18):
    """梁の上に等分布荷重"""
    f.udl(v.pt(l)[0], v.pt(r)[0], v.pt(l)[1] - 4, h, label, size=size)


def md(r): return max(math.hypot(q[0], q[1]) for q in r.disp_node.values()) or 1


def mdiag(v, r, sc):
    """M図。先に全部材を塗り、後から全部材の輪郭を重ねる（内側引張の角でも、柱の線が柱頭まで見える）。sc は px/値、または {部材: px/値}"""
    sc = sc if isinstance(sc, dict) else {m: sc for m in v.fr.members}; P = []
    for m, k in sc.items():
        I, x0, y0, c, s = v._geo(r, m); base = [v.P(x0 + a * c, y0 + a * s) for a in I["x"]]
        P.append([base[0]] + [(X + s * q * k, Y + c * q * k) for (X, Y), q in zip(base, I["M"])] + [base[-1]])
    for p in P: v.f.poly(p, "red", None, op=0.16)
    for p in P: v.f.poly(p, "none", "red", 2.6, closed=False)
    return v


def kado(f, v, dc, db, col, beam, size=17, load=False):
    """左上の内側引張の角に「柱の値」（梁の上）と「梁の値」（柱の左）を寸法矢印で示す。dc, db は px。load=True は角に水平力の矢印があるとき（梁の値は M図の線の端を指す）"""
    x, y = v.pt("C"); f.arrow(x, y - 11, x + dc, y - 11, "red", 1.8, 7 if dc > 20 else 5, both=True); f.t(x + dc / 2 + 4, y - 25, col, size, "red", True)
    if load: f.arrow(x - 24, y + db + 8, x - 6, y + db + 1, "red", 1.8, 7); f.t(x - 29, y + db + 11, beam, size, "red", True, "r"); return
    f.arrow(x - 12, y, x - 12, y + db, "red", 1.8, 7, both=True); f.t(x - 20, y + db / 2 + 4, beam, size, "red", True, "r")


def mmax(r): return max(abs(q) for I in r.info.values() for q in I["v"])


def f01():
    f = Fig("srm01_toha", 412, "柱と梁の角を固くつないだ骨組を「ラーメン」といいます。", "角の直角が保たれるので、梁が曲がろうとすると柱もいっしょに曲がります。")
    a, b = f.panels(["角がピン接合（つなぎ目が回る）", "角が剛接合（ラーメン）"], ["n", "t"]); mag = 34 / mmax(post(False)[1])
    for p, rg in ((a, 0), (b, 1)):
        fr, r = post(rg); v = f.frame(fr, p.cx - 105, 286, 35); roof(f, v, 24, "床の重さ", size=17); v.members(6, GRAY, hinges=False).supports(); v.defl(r, mag, "orange", 3.4)
        for n in "CD": f.rigid(*v.pt(n), 13) if rg else f.node(*v.pt(n))
        f.t(p.cx, 232, "柱も曲がる" if rg else "柱はまっすぐ", 18, "teald" if rg else "slate", True)
        f.t(p.cx, 258, "角の直角は保たれる" if rg else "曲がるのは梁だけ", 16, "slate")
    F.append(f)


def f02():
    f = Fig("srm02_seitei", 420, "門形ラーメンを静定にする代表的な方法は、2つあります。", "両脚ピンのままでは、わからない反力の数が式の数より1つ多くなります。")
    ps = f.panels(["両脚ピン（不静定）", "静定①：片方をローラー", "静定②：途中にヒンジ"], ["r", "t", "t"])
    fr3 = hinge3()
    for i, (p, fr, s1, s2) in enumerate(zip(ps, (portal(right="pin"), portal(), fr3), ("反力 4 ＞ 式 3", "反力 3 ＝ 式 3", "反力 4 ＝ 式 3 ＋ 1"), ("つり合い式だけでは解けない", "単純梁と同じ支え方", "ヒンジで M＝0 の式が増える"))):
        v = f.frame(fr, p.cx - 75, 188, 25); v.members(6); v.supports(s=0.85)
        for n in "CD": f.rigid(*v.pt(n), 12)
        for n in "AB":
            x, y = v.pt(n); yb = y + 28 + (9 if i == 1 and n == "B" else 0); f.react(x, yb, None, 24, w=3.6)
            if not (i == 1 and n == "B"): f.hload(x + (-14 if n == "A" else 14), y + 8, 26, None, "teal", right=n == "A", w=3.6)
        if i == 2: f.t(p.cx, 112, "ヒンジ", 16.5, "red", True)
        f.t(p.cx, 274, s1, 19, "red" if i == 0 else "teald", True); f.t(p.cx, 304, s2, 15.5, "slate", maxw=p.w - 6)
    F.append(f)


def corner(f, cx, cy, inner, S=74):
    """左上の角だけを切り出した図。inner=True 内側引張"""
    f.line(cx, cy, cx, cy + S, "navy", 15); f.line(cx, cy, cx + S, cy, "navy", 15); f.rigid(cx, cy, 15)
    f.line(cx + S + 4, cy - 22, cx + S + 4, cy + 22, "slate", 1.8, "5 4"); f.line(cx - 22, cy + S + 4, cx + 22, cy + S + 4, "slate", 1.8, "5 4")
    f.moment(cx + S + 36, cy, 20, cw=not inner, c="red"); f.moment(cx, cy + S + 36, 20, cw=inner, c="red", start=(-125 if inner else 125 - 180))


def f03():
    f = Fig("srm03_kado", 430, "2本の部材が出会う角では、M の大きさも、引張になる側も同じです。", "角そのものに回す力（モーメント荷重）がかかっている場合は別です。")
    ps = f.panels(["角が開こうとする：内側どうしが引張", "角が閉じようとする：外側どうしが引張"], ["n", "n"])
    for p, inner in zip(ps, (1, 0)):
        x, y = p.x0 + 62, 122; corner(f, x, y, inner)
        f.t(x + 112, y + 40, "M", 20, "red", True); f.t(x + 40, y + 110, "M", 20, "red", True)
        f.t(x + 50, y + 172, "角を切り出す", 16, "slate")
        X, Y, S, m = p.x0 + 306, 146, 110, 34; s = 1 if inner else -1
        T = ([(X, Y), (X + s * m, Y), (X, Y + S)], [(X, Y), (X, Y + s * m), (X + S, Y)])
        for q in T: f.poly(q, "red", None, op=0.16)
        for q in T: f.poly(q, "none", "red", 2.4)
        f.mem((X, Y), (X, Y + S), 6); f.mem((X, Y), (X + S, Y), 6); f.t(X + 40, y + 172, "M図は同じ側に同じ大きさ", 16, "slate")
        if inner: f.t(X + 66, Y + 62, "内側", 18, "red", True, "l")
        else: f.t(X - 44, Y - 24, "外側", 18, "red", True)
    F.append(f)


def f04():
    f = Fig("srm04_hanryoku", 456, "水平力はピン支点が受け、倒れようとする回転は上下の反力が止めます。", "左脚は浮き上がろうとするので、V_A は下向きです。")
    a, b = f.panels(["例題1：左から 12 kN で押す", "反力を求める"], ["n", "t"], [1.25, 1]); fr, r = EX1
    v = f.frame(fr, a.x0 + 150, 262, 38); v.members(); v.supports(); v.loads({"C": "12 kN"}, 46)
    for n in "CD": f.rigid(*v.pt(n))
    v.reacts(r, {"A": ("H_A", "V_A"), "B": (None, None)}, 30); xb = v.pt("B")[0]; f.react(xb, 304, "V_B", 30)
    for n, dx, dy in (("A", -22, -8), ("B", 22, -8), ("C", -4, -22), ("D", 14, -22)): x, y = v.pt(n); f.t(x + dx, y + dy, n, 18, "navy", True)
    f.vdim(xb + 62, v.pt("D")[1], 262, "4 m", ext=xb + 34); f.dim(v.pt("A")[0], xb, 210, "6 m")
    y = 88; f.t(b.cx, y, "横のつり合い", 16.5, "slate"); f.t(b.cx, y + 30, "H_A ＝ 12 kN（左向き）", 20, "teal", True); f.line(b.x0 + 20, y + 58, b.x1 - 20, y + 58, "line", 1.4)
    f.t(b.cx, y + 82, "A点まわりの回転", 16.5, "slate"); f.eq(b.cx, y + 114, "12 \\times 4 = V_B \\times 6", 20); f.t(b.cx, y + 146, "V_B ＝ 8 kN（上向き）", 20, "teal", True); f.line(b.x0 + 20, y + 174, b.x1 - 20, y + 174, "line", 1.4)
    f.t(b.cx, y + 198, "縦のつり合い", 16.5, "slate"); f.t(b.cx, y + 230, "V_A ＝ 8 kN（下向き）", 20, "teal", True); F.append(f)


def f05():
    f = Fig("srm05_kiru", 456, "部材ごとに切り、力の少ない側を取り出すと式が短くなります。", "切り口の矢印は、実際に働く向きです。青は Q、紫は N、赤は M を表します。")
    a, b = f.panels(["左の柱を、脚から y の高さで切る", "梁を、左端から x の位置で切る"], ["n", "n"])
    x, y0, yc = a.x0 + 120, 304, 178; f.mem((x, y0), (x, yc)); f.line(x - 34, yc - 5, x + 34, yc - 5, "red", 2.2, "6 4")
    f.arrow(x, yc - 12, x, yc - 50, "purple", 4, 12); f.t(x, yc - 66, "8 kN", 17, "purple", True); f.arrow(x + 12, yc - 18, x + 56, yc - 18, "blue", 4, 12); f.t(x + 64, yc - 18, "12 kN", 17, "blue", True, "l")
    f.moment(x - 48, yc - 24, 20, cw=False, c="red"); f.t(x - 88, yc - 24, "M", 20, "red", True)
    f.hload(x + 6, y0, 42, "12 kN", "teal", right=False, size=17, w=4.2); f.react(x, y0 - 2, None, 34, down=True); f.t(x - 12, y0 + 26, "8 kN", 17, "teal", True, "r"); f.vdim(x - 40, yc - 5, y0, "y", side="l", ext=x - 10, size=18)
    f.t(a.x1 - 100, 224, "切り口まわりで", 16, "slate"); f.eq(a.x1 - 100, 256, "M = 12 \\times y", 22, "red"); 
    f.t(b.x1 - 96, 224, "切り口まわりで", 16, "slate"); f.eq(b.x1 - 96, 256, "M = 8 \\times (6-x)", 21, "red"); 
    xl, xd, yb, yd = b.x0 + 118, b.x0 + 254, 164, 304; f.mem((xl, yb), (xd, yb)); f.mem((xd, yb), (xd, yd)); f.rigid(xd, yb); f.line(xl - 5, yb - 32, xl - 5, yb + 32, "red", 2.2, "6 4")
    f.arrow(xl - 18, yb - 26, xl - 18, yb + 24, "blue", 4, 12); f.t(xl - 18, yb + 42, "8 kN", 17, "blue", True); f.moment(xl - 60, yb, 20, cw=True, c="red"); f.t(xl - 98, yb, "M", 20, "red", True)
    f.react(xd, yd - 2, None, 34); f.t(xd + 12, yd + 24, "8 kN", 17, "teal", True, "l"); f.dim(xl - 5, xd, 118, "6 − x", ext=154, size=17); f.t(xd + 20, 120, "右側を取り出す", 16, "slate", a="l"); F.append(f)


def f06():
    f = Fig("srm06_mqn", 400, "左の柱と梁だけが曲がり、右の柱には圧縮力しか生じません。", "＋は、M が内側引張、Q が時計回りにずらす組、N が引張です。")
    ps = f.panels(["M図（kN・m）", "Q図（kN）", "N図（kN）"], ["t", "n", "n"]); fr, r = EX1; s = 27; oy = 248
    def base(p, k, sc): v = f.frame(fr, p.cx - 81, oy, s); mdiag(v, r, sc) if k == "M" else v.diag(r, k, sc); v.members(5).supports(s=0.8); return v
    v = base(ps[0], "M", 1.0); x, y = v.pt("C"); kado(f, v, 48, 48, "柱 48", "梁 48"); f.t(x + 92, y + 82, "内側が引張", 16, "red"); f.t(v.pt("D")[0] + 22, 202, "0", 19, "red", True)
    v = base(ps[1], "Q", 2.6); x, y = v.pt("C"); f.t(x + 30, 206, "＋12", 18, "blue", True); f.t(ps[1].cx, y + 40, "−8", 18, "blue", True); f.t(v.pt("D")[0] + 22, 202, "0", 19, "blue", True)
    v = base(ps[2], "N", 2.6); x, y = v.pt("C"); f.t(x + 32, 202, "＋8", 18, "purple", True); f.t(ps[2].cx, y - 22, "0", 18, "purple", True); f.t(v.pt("D")[0] - 48, 202, "−8", 18, "purple", True)
    F.append(f)


def f07():
    f = Fig("srm07_rei2", 424, "梁は単純梁と同じ 45 kN・m、柱は圧縮力だけで曲がりません。", "水平に押す力がないので、水平反力も 0 です。")
    ps = f.panels(["荷重と反力", "M図", "N図"], ["n", "t", "n"]); fr, r = EX2; s = 27; oy = 236
    v = f.frame(fr, ps[0].cx - 81, oy, s); roof(f, v, 26, "10 kN/m"); v.members(6).supports(); 
    f.react(v.pt("A")[0], oy + 33, "30 kN", 28); f.react(v.pt("B")[0], oy + 42, "30 kN", 28)
    v = f.frame(fr, ps[1].cx - 81, oy, s); mdiag(v, r, 1.0); v.members(5).supports(s=0.8); f.t(ps[1].cx, v.pt("C")[1] + 62, "45 kN・m", 18, "red", True); f.t(v.pt("A")[0] - 20, 186, "0", 19, "red", True); f.t(v.pt("B")[0] + 20, 186, "0", 19, "red", True); f.t(ps[1].cx, 304, "10 × 6^2 ÷ 8 ＝ 45", 17, "red")
    v = f.frame(fr, ps[2].cx - 81, oy, s); v.diag(r, "N", 0.8); v.members(5).supports(s=0.8); f.t(v.pt("A")[0] + 54, 190, "−30", 18, "purple", True); f.t(v.pt("B")[0] - 54, 190, "−30", 18, "purple", True); f.t(ps[2].cx, v.pt("C")[1] - 20, "0", 18, "purple", True); f.t(ps[2].cx, 304, "−は圧縮", 16.5, "slate"); F.append(f)


def f08():
    f = Fig("srm08_naze", 440, "開こうとする脚を、支点が内向きに押し返します。これが水平反力です。", "脚が支点を外へ押す力（スラスト）と水平反力は、大きさが同じで向きが逆です。")
    a, b = f.panels(["例題2：ローラーなので脚が開く", "3ヒンジ：支点が両脚を止める"], ["n", "t"])
    fr, r = EX2; v = f.frame(fr, a.cx - 118, 256, 34); roof(f, v, 24); v.members(6, GRAY).supports(); v.defl(r, 34 / mmax(r), "orange", 3); x, y = v.pt("B")
    f.arrow(x + 52, y - 40, x + 92, y - 40, "orange", 4, 12); f.t(x + 74, y - 64, "開く", 18, "orange", True)
    fr, r = EX3; v = f.frame(fr, b.cx - 102, 256, 34); roof(f, v, 24); v.members().supports()
    for n, sg in (("A", 1), ("B", -1)):
        x, y = v.pt(n); f.hload(x - sg * 16, y + 8, 46, None, "teal", right=sg > 0, w=4.4); f.t(x - sg * 46, y - 18, "水平反力", 16.5, "teal", True)
        f.arrow(x - sg * 6, y + 50, x - sg * 58, y + 50, "orange", 4.4); f.t(x - sg * 34, y + 76, "スラスト", 16.5, "orange", True)
    F.append(f)


def f09():
    f = Fig("srm09_hanbun", 530, "ヒンジで切って左半分を取り出すと、水平反力 H が求まります。", "ヒンジは曲げに抵抗しないので、ヒンジまわりのモーメントの合計は 0 です。")
    a, b = f.panels(["左半分だけを取り出す", "ヒンジまわりのつり合い"], ["n", "t"], [1.2, 1]); s = 48; x0, y0 = a.x0 + 142, 344; X = lambda m: x0 + s * m; yb = y0 - 4 * s
    f.udl(X(0), X(3), yb - 4, 24, None); f.t(X(0) - 12, yb - 18, "10 kN/m", 17, "orange", True, "r"); f.load(X(1.5), yb - 28, 26, "合計 30 kN", size=17, w=5)
    f.mem((X(0), y0), (X(0), yb)); f.mem((X(0), yb), (X(3), yb)); f.rigid(X(0), yb); f.node(X(3), yb, 7.5); f.circle(X(3), yb, 15, "none", "red", 2.2)
    f.arrow(X(3) + 62, yb, X(3) + 20, yb, "slate", 3.6, 11); f.t(X(3) + 70, yb, "右半分が押す力", 15.5, "slate", a="l"); f.t(X(3) + 22, yb - 26, "ヒンジ", 17, "red", True, "l")
    f.hload(X(0) - 2, y0, 46, "H", "teal", size=20); f.react(X(0), y0 - 2, "V_A = 30 kN", 34)
    f.dim(X(1.5), X(3), yb + 34, "1.5 m", ext=yb + 6); f.dim(X(0) + 4, X(3), yb + 88, "3 m"); f.line(X(3), yb + 18, X(3), y0, "slate", 1.1, "5 4"); f.vdim(X(3) + 40, yb + 10, y0, "4 m", ext=X(3)) 
    f.line(X(0) + 10, y0, X(3), y0, "slate", 1.1, "5 4")
    y = 92; f.t(b.cx, y, "右回り ＝ 左回り", 17, "slate"); f.eq(b.cx, y + 36, "30 \\times 3 = 30 \\times 1.5 + H \\times 4", 19.5)
    for i, (k, t, c) in enumerate((("30 × 3", "V_A が回す（右回り）", "teal"), ("30 × 1.5", "荷重が回す（左回り）", "orange"), ("H × 4", "H が回す（左回り）", "teal"))): f.t(b.x0 + 108, y + 84 + i * 32, k, 17.5, c, True, "r"); f.t(b.x0 + 124, y + 84 + i * 32, t, 16.5, "slate", a="l")
    f.line(b.x0 + 20, y + 178, b.x1 - 20, y + 178, "line", 1.4); f.eq(b.cx, y + 216, "H = \\frac{90-45}{4}", 21); f.eq(b.cx, y + 270, "H = 11.25\\,kN", 23, "teal"); f.t(b.cx, y + 304, "＋なので、図のとおり内向き", 16, "slate"); F.append(f)


def f10():
    f = Fig("srm10_rei3", 440, "角の外側に 45 kN・m が生じ、ヒンジの位置で M は 0 です。", "柱の M は脚で 0、柱頭で 11.25 × 4 ＝ 45。角をはさんで梁の端も 45 です。")
    ps = f.panels(["M図（kN・m）", "Q図（kN）", "N図（kN）"], ["t", "n", "n"]); fr, r = EX3; s = 26; oy = 262
    def go(p, k, sc): v = f.frame(fr, p.cx - 78, oy, s); mdiag(v, r, sc) if k == "M" else v.diag(r, k, sc); v.members(5).supports(s=0.8); return v
    v = go(ps[0], "M", 0.85); (x, y), (X2, _) = v.pt("C"), v.pt("D"); f.t(x - 24, y - 18, "45", 19, "red", True); f.t(X2 + 24, y - 18, "45", 19, "red", True); f.t(ps[0].cx, y + 24, "0", 19, "red", True); f.t(ps[0].cx, 228, "外側が引張", 16.5, "red")
    v = go(ps[1], "Q", 1.0); (x, y), (X2, _) = v.pt("C"), v.pt("D"); f.t(x + 40, y - 34, "＋30", 18, "blue", True, "l") ; f.t(X2 - 40, y + 34, "−30", 18, "blue", True, "r"); f.t(x + 18, 222, "−11.25", 17, "blue", True, "l"); f.t(X2 + 18, 206, "＋11.25", 15.5, "blue", True, "l")
    v = go(ps[2], "N", 0.85); (x, y), (X2, _) = v.pt("C"), v.pt("D"); f.t(ps[2].cx, y + 30, "−11.25", 18, "purple", True); f.t(x + 32, 216, "−30", 18, "purple", True, "l"); f.t(X2 - 32, 216, "−30", 18, "purple", True, "r"); f.t(ps[2].cx, 318, "−は圧縮", 16.5, "slate"); f.t(ps[1].cx, 318, "柱と梁で縮尺は同じ", 16.5, "slate"); f.t(ps[0].cx, 318, "柱は直線、梁は曲線", 16.5, "slate"); F.append(f)


def f11():
    f = Fig("srm11_suihei", 458, "ヒンジが梁の中央にあると、両脚が水平力を半分ずつ受け、角の M も半分です。", "骨組の大きさと荷重は同じです。M図の縮尺もそろえています。")
    ps = f.panels(["例題1：ピン＋ローラー", "3ヒンジ（ヒンジは梁の中央）"], ["n", "t"])
    for p, (fr, r), h in zip(ps, (EX1, EX4), (("12 kN", None), ("6 kN", "6 kN"))):
        i = p is ps[1]; v = f.frame(fr, p.x0 + 132, 268, 34); mdiag(v, r, 1.0); v.members(6).supports(); v.loads({"C": "12 kN"}, 40)
        v.reacts(r, {"A": (h[0], "8 kN"), "B": (h[1], None)}, 28); xb, _ = v.pt("B"); f.react(xb, 302 + (0 if i else 9), "8 kN", 28); x, y = v.pt("C"); X2, _ = v.pt("D")
        if i: kado(f, v, 24, 24, "柱 24", "梁 24", load=True); f.t(X2 + 32, y - 22, "24", 20, "red", True); f.t(p.cx - 2, 224, "両方の柱が働く", 17, "teald", True)
        else: kado(f, v, 48, 48, "柱 48", "梁 48", load=True); f.t(X2 + 22, 206, "0", 20, "red", True); f.t(p.cx + 14, 232, "左の柱だけが働く", 17, "slate", True)
    F.append(f)


def bulge(v, r, target, at={}):
    """両端を結んだ線（点線）からのふくらみだけを拡大して描く。最大のふくらみ＝target px。at={部材: 矢印を置く割合}"""
    f = v.f; D = {}
    for m, I in r.info.items():
        n = v.fr.members[m]; x0, y0 = v.fr.nodes[n["i"]]; c, s = I["c"], I["s"]; vs = I["v"]; k = I["L"]
        D[m] = [(x0 + a * c, y0 + a * s, -s, c, w - (vs[0] + (vs[-1] - vs[0]) * a / k)) for a, w in zip(I["x"], vs)]
    mg = target / max(abs(q[4]) for d in D.values() for q in d)
    for m, d in D.items():
        n = v.fr.members[m]; f.line(*v.pt(n["i"]), *v.pt(n["j"]), "slate", 1.6, "3 4")
        pts = [(v.P(x, y)[0] + nx * w * mg, v.P(x, y)[1] - ny * w * mg) for x, y, nx, ny, w in d]; f.curve(pts, "orange", 3.2)
        k = round((len(d) - 1) * at[m]) if m in at else max(range(len(d)), key=lambda i: abs(d[i][4])); x, y, nx, ny, w = d[k]
        if abs(w * mg) < 1: continue
        sg = 1 if w > 0 else -1; (X, Y) = pts[k]; ux, uy = nx * sg, -ny * sg; f.arrow(X + ux * 5, Y + uy * 5, X + ux * 23, Y + uy * 23, "teal", 3.4, 10)


def f12():
    f = Fig("srm12_henkei", 762, "部材がふくらむ側が引張です。M図はその側に描きます。", "中段は傾きを除き、点線からのふくらみだけを拡大しました。緑の矢印がふくらむ向きです。")
    ps = f.panels(["例題1：水平力", "例題3：3ヒンジ・等分布", "3ヒンジ・水平力"], ["n", "n", "n"]); s = 25
    for p, (fr, r), tg, cap in zip(ps, (EX1, EX3, EX4), (24, 20, 20), ("柱も梁も内側へふくらむ", "柱も梁も外側へふくらむ", "左の角は内側、右の角は外側")):
        ox = p.cx - 82; v = f.frame(fr, ox, 206, s); mg = 34 / mmax(r); v.members(4, "#d5dde4", hinges=False).supports(s=0.75); v.defl(r, mg, "orange", 3.2, None)
        if "E" in r.disp_node: x, y = v.pt("E"); f.node(x + r.disp_node["E"][0] * mg, y - r.disp_node["E"][1] * mg, 5.5)
        v = f.frame(fr, ox, 402, s); bulge(v, r, tg, dict(CE=0.72, ED=0.28) if fr is EX4[0] else {}); v.supports(s=0.75)
        for n in "CD": f.circle(*v.pt(n), 3, "slate", "slate", 1)
        if "E" in fr.nodes: f.node(*v.pt("E"), 5.5)
        v = f.frame(fr, ox, 604, s); mdiag(v, r, 0.8); v.members(5).supports(s=0.75); f.t(p.cx, 660, cap, 16.5, "teald", True)
    f.t(14, 84, "全体の変形", 16, "orange", True, "l"); f.t(14, 266, "ふくらみだけ", 16, "teald", True, "l"); f.t(14, 476, "M図", 16, "red", True, "l"); F.append(f)


def f13():
    f = Fig("srm13_jissai", 462, "実際の建物の多くは不静定ですが、M図の読み方は静定ラーメンと同じです。", "柱と梁の曲げにくさは同じと仮定しました。山形は柱の高さが違うので、M の大きさは比べません。")
    ps = f.panels(["山形の3ヒンジ（静定）", "両脚ピン（不静定）", "両脚固定（不静定）"], ["t", "n", "n"])
    for i, (p, (fr, r), s1, s2) in enumerate(zip(ps, (GABLE, PIN2, FIX2), ("体育館・倉庫の架構など", "式が1つ足りない", "式が3つ足りない"), ("つり合い式だけで解ける", "変形の条件も使って解く", "変形の条件も使って解く"))):
        v = f.frame(fr, p.cx - 78, 254, 26); mdiag(v, r, 0.8); v.members(5).supports(s=0.8); f.udl(p.cx - 78, p.cx + 78, 126, 20, "10 kN/m", size=17)
        f.t(p.cx, 314, s1, 18, "navy", True); f.t(p.cx, 342, s2, 15.5, "slate")
    F.append(f)


def f14():
    f = Fig("srm14_machigai", 530, "描き終えたら、引張側・反力の数・角のつながりの3つを見直します。")
    ps = f.panels(["柱の M図の側", "ローラーの反力", "角のつながり"]); s = 21
    for p in ps: f.cross(p.x0 + 18, 86, 7); f.check(p.x0 + 18, 290, 9); f.line(p.x0 + 6, 268, p.x1 - 6, 268, "line", 1.3)
    p = ps[0]; ox = p.cx - 58
    for oy, bad in ((186, 1), (390, 0)):
        fr, r = EX3; v = f.frame(fr, ox, oy, s); k = -0.65 if bad else 0.65; mdiag(v, r, dict(AC=k, DB=k, CE=0.65, ED=0.65)); v.members(5).supports(s=0.7)
        f.t(p.cx, oy + 60, "柱だけ内側に描く" if bad else "角の外側どうしに描く", 16 if bad else 16.5, "slate" if bad else "teald", not bad)
    p = ps[1]; ox = p.cx - 63
    for oy, bad in ((180, 1), (384, 0)):
        fr, r = EX1; v = f.frame(fr, ox, oy, s); v.members(5).supports(s=0.7); v.loads({}, 26); xa, xb = v.pt("A")[0], v.pt("B")[0]
        f.hload(xa + 14, oy + 7, 22, None, "teal", right=False, w=3.6); f.react(xa, oy + 22, None, 18, down=True, w=3.6); f.react(xb, oy + 27, None, 18, w=3.6)
        if bad: f.hload(xb + 14, oy + 7, 24, None, "red", right=False, w=4)
        f.t(p.cx, oy + 66, "横向きを描く" if bad else "縦向きの1つだけ", 16 if bad else 16.5, "slate" if bad else "teald", not bad)
    p = ps[2]; ox = p.cx - 63
    for oy, bad in ((186, 1), (390, 0)):
        fr, r = EX1; v = f.frame(fr, ox, oy, s); c = 18 if bad else 48; mdiag(v, r, dict(AC=0.75 * c / 48, CD=0.75)); v.members(5).supports(s=0.7); kado(f, v, 0.75 * c, 36, f"柱 {c}", "梁 48")
        f.t(p.cx, oy + 60, "柱と梁で大きさが違う" if bad else "同じ大きさでつながる", 16 if bad else 16.5, "slate" if bad else "teald", not bad)
    F.append(f)


def f15():
    f = Fig("srm15_mondai", 372); a, b = f.panels(["問1：L形の片持ちラーメン", "問2：高さ 3 m の3ヒンジ"], ["o", "o"], bottom=372)
    fr, r = PR1; v = f.frame(fr, a.x0 + 158, 296, 48); v.members(); v.supports(); v.loads({"C": "10 kN"}, 40); f.rigid(*v.pt("B")); x, y = v.pt("A"); xc, yc = v.pt("C")
    f.vdim(x - 40, yc, y, "3 m", side="l", ext=x - 10); f.dim(x, xc, 334, "2 m", ext=322); f.t(x + 38, y - 14, "A", 19, "navy", True); f.t(x - 4, yc - 24, "B", 19, "navy", True); f.t(xc + 20, yc, "C", 19, "navy", True); f.t(x + 96, y - 14, "固定", 16, "slate")
    fr, r = PR2; v = f.frame(fr, b.cx - 108, 262, 36); roof(f, v, 26, "10 kN/m"); v.members().supports(); 
    for n in "CD": f.rigid(*v.pt(n))
    x, y = v.pt("B"); f.vdim(x + 40, v.pt("D")[1], y, "3 m", ext=x + 10); f.dim(v.pt("A")[0], x, 318, "6 m", ext=304); f.t(b.cx, v.pt("E")[1] + 26, "ヒンジ", 16.5, "slate"); F.append(f)


def f16():
    f = Fig("srm16_kaitou", 440, "問1は柱も梁も外側が引張、問2は高さが変わっても角の M は 45 のままです。", "問1の柱は、上から下まで M ＝ 20 kN・m で一定です。")
    ps = f.panels(["問1の M図（kN・m）", "問1の N図（kN）", "問2の M図（kN・m）"], ["t", "t", "t"]); fr, r = PR1; s = 44; oy = 268
    v = f.frame(fr, ps[0].x0 + 116, oy, s); mdiag(v, r, 1.7); v.members(5).supports(); x, y = v.pt("B"); f.load(v.pt("C")[0], v.pt("C")[1] - 3, 30, "10 kN", size=16); f.t(x - 20, y - 26, "20", 19, "red", True); f.t(x - 42, 214, "20", 19, "red", True, "r");
    f.react(x, oy + 12, None, 26); f.t(x - 12, oy + 34, "10 kN", 16.5, "teal", True, "r"); f.moment(x + 58, oy + 14, 18, cw=False, c="teal"); f.t(x + 86, oy + 14, "20 kN・m", 16.5, "teal", True, "l")
    v = f.frame(fr, ps[1].x0 + 96, oy, s); v.diag(r, "N", 2.6); v.members(5).supports(); x, y = v.pt("B"); f.t(x + 38, 212, "−10", 18, "purple", True, "l"); f.t(x + 38, 238, "圧縮", 16, "slate", a="l"); f.t(v.pt("C")[0] - 40, y - 22, "0", 18, "purple", True)
    fr, r = PR2; v = f.frame(fr, ps[2].cx - 75, 222, 25); mdiag(v, r, 0.85); v.members(5).supports(s=0.8); (x, y), (X2, _) = v.pt("C"), v.pt("D"); f.t(x - 22, y - 18, "45", 19, "red", True); f.t(X2 + 22, y - 18, "45", 19, "red", True); f.t(ps[2].cx, y + 24, "0", 18, "red", True)
    for n, sg in (("A", 1), ("B", -1)): xx, yy = v.pt(n); f.hload(xx - sg * 14, yy + 8, 26, None, "teal", right=sg > 0, w=4); 
    f.t(ps[2].cx, 288, "H ＝ 45 ÷ 3 ＝ 15 kN（内向き）", 16.5, "teal", True); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13, f14, f15, f16): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
