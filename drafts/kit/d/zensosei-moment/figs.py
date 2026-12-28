# -*- coding: utf-8 -*-
"""全塑性モーメント — 図版。応力度分布・曲線・梁の塑性域は check.py の式から点列を作って描く"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..")); sys.path.insert(0, HERE)
import numpy as np
from kf import *
from mech import Beam
import check as K
F = []
P_L, P_D, T_L, T_D = "#e6def2", "#b9a3dc", "#d8efe9", "#8fcfc1"      # 圧縮(淡/濃=降伏) 引張(淡/濃=降伏)
GREY = "#e6ebf0"


def stress(f, x, y0, y1, k, w, yn=None, zones=None, axis=True):
    """応力度分布（完全弾塑性）。k=曲率/降伏曲率、w=σy の幅px、yn=中立軸の y。上が圧縮(左)・下が引張(右)。降伏した所は濃い色"""
    yn = (y0 + y1) / 2 if yn is None else yn; c = max(yn - y0, y1 - yn); ys = np.linspace(y0, y1, 401)
    v = K.ratio_stress(k, (ys - yn) / c); ye = c / k          # ye=弾性が残る範囲の半分
    for sgn, yy, lt, dk, col in ((-1, ys[ys <= yn], P_L, P_D, "purple"), (1, ys[ys >= yn], T_L, T_D, "teal")):
        vv = K.ratio_stress(k, (yy - yn) / c); f.poly([(x, yy[0])] + [(x + w * a, b) for a, b in zip(vv, yy)] + [(x, yy[-1])], lt)
        m = np.abs(yy - yn) >= ye - 1e-6
        if m.sum() > 3: yd = yy[m]; f.poly([(x, yd[0]), (x + sgn * w, yd[0]), (x + sgn * w, yd[-1]), (x, yd[-1])], dk)
        f.poly([(x, yy[0])] + [(x + w * a, b) for a, b in zip(vv, yy)] + [(x, yy[-1])], "none", col, 2.2, closed=False)
    if axis: f.line(x, y0 - 5, x, y1 + 5, "navy", 2.6)
    return v


def sec(f, cx, y0, y1, bw, k=None, c="slate"):
    """長方形断面。k を渡すと降伏した所を濃い色で塗る"""
    f.rect(cx - bw / 2, y0, bw, y1 - y0, GREY); ym, h = (y0 + y1) / 2, y1 - y0
    if k and k > 1:
        d = h / 2 * (1 - 1 / k); f.rect(cx - bw / 2, y0, bw, d, P_D); f.rect(cx - bw / 2, y1 - d, bw, d, T_D)
    f.rect(cx - bw / 2, y0, bw, h, "none", c, 2.2)


def block(f, x, ya, yb, w, sgn):
    """全塑性の長方形ブロック sgn=-1 圧縮(左) +1 引張(右)"""
    f.rect(x if sgn > 0 else x - w, ya, w, yb - ya, T_D if sgn > 0 else P_D, "teal" if sgn > 0 else "purple", 2.2)


def z01():
    f = Fig("zsm01_toha", 420, "断面のすべてが降伏したときの曲げモーメントが、全塑性モーメント M_p です。", "それより大きい曲げには抵抗できず、その場所がヒンジのように回り出します。")
    a, b, c = f.panels(["荷重を増やしていく", "中央の断面がすべて降伏", "ヒンジのように回る"], ["n", "t", "r"])
    bm = Beam(6, [(0, "pin"), (6, "roller")], [("P", 3, 40, "P")]).solve(); x0, x1, y = a.x0 + 34, a.x1 - 34, 148
    f.beam_load(bm, x0, x1, y); f.beam_diag(bm, x0, x1, 214, 52, "M", labels=None, name=False); f.t(a.cx, 286, "中央の M が最大", 17, "red", True); f.t(x0 - 14, 238, "M図", 16, "red", True, "l")
    y0, y1 = 112, 252; f.t(b.cx - 78, 88, "断面", 16, "slate"); sec(f, b.cx - 78, y0, y1, 62, 1e6); stress(f, b.cx + 54, y0, y1, 1e6, 58); f.t(b.cx + 54, 88, "応力度の分布", 16, "slate")
    f.t(b.cx + 62, y0 + 35, "圧縮", 16.5, "purple", True, "l"); f.t(b.cx + 46, y1 - 35, "引張", 16.5, "teald", True, "r"); f.t(b.cx, 286, "どこも降伏応力度 σ_y", 17, "navy", True)
    x0, x1, y, d = c.x0 + 34, c.x1 - 34, 148, 44; f.support("pin", x0, y); f.support("roller", x1, y); f.line(x0, y, x1, y, "slate", 1.4, "6 5"); f.mem((x0, y), (c.cx, y + d)); f.mem((c.cx, y + d), (x1, y)); f.phinge(c.cx, y + d); f.load(c.cx, y + d - 8, 48, "P")
    f.t(c.cx, y + d + 32, "塑性ヒンジ", 18, "red", True); f.t(c.cx, 286, "M は M_p のまま増えない", 17, "navy", True); F.append(f)


def z02():
    f = Fig("zsm02_tanjunka", 420, "鋼材は「降伏したら、応力度は σ_y のまま」と単純化して考えます。", "この単純化を完全弾塑性といいます。右の折れ線を使うと、計算がぐっと簡単になります。")
    a, b = f.panels(["実際の鋼材（形を示す模式図）", "計算で使う単純化"], ["n", "t"])
    for p, kind in ((a, 0), (b, 1)):
        ox, oy, sy = p.x0 + 82, 290, 118; X = lambda v: ox + v * 32
        f.arrow(ox - 8, oy, p.x1 - 34, oy, "slate", 2, 10); f.arrow(ox, oy + 8, ox, 84, "slate", 2, 10); f.t(p.x1 - 26, oy + 24, "ひずみ度 ε（伸び縮みの割合）", 15.5, "slate", a="r"); f.t(ox + 14, 84, "応力度 σ", 16, "slate", a="l")
        f.line(ox, oy - sy, X(9.3), oy - sy, "slate", 1.3, "5 4"); f.t(ox - 12, oy - sy, "σ_y", 19, "navy", True, "r")
        if not kind:
            e = np.linspace(3.6, 9.2, 60); hard = 1 + 0.42 * (1 - ((e - 8.0) / 4.4) ** 2) ; hard = hard - hard[0] + 1
            f.curve([(ox, oy), (X(1), oy - sy), (X(3.6), oy - sy)] + [(X(q), oy - sy * h) for q, h in zip(e, hard)], "navy", 3.4)
            f.circle(X(1), oy - sy, 5, "red", None); f.t(X(1) + 6, oy - sy + 24, "降伏", 17, "red", True, "l"); f.t(X(6.6), oy - sy + 24, "その後、また少し強くなる", 15.5, "slate")
        else:
            e = [0, 1, 9.2]; f.curve([(X(q), oy - sy * min(q, 1)) for q in e], "teal", 4); f.circle(X(1), oy - sy, 5, "red", None)
            f.t(X(1) + 6, oy - sy + 24, "降伏", 17, "red", True, "l"); f.t(X(5.6), oy - sy - 20, "力は増えず、伸びだけが進む（塑性）", 16, "teald", True); f.t(X(1) + 6, oy - 42, "力を抜くと元に戻る（弾性）", 16, "slate", a="l")
    F.append(f)


def z03():
    f = Fig("zsm03_4dankai", 566, "ひずみ度は直線のまま大きくなり、応力度は σ_y で頭打ちになります。", "濃い色が降伏した部分です。縁から中央へ向かって広がり、最後は長方形になります。")
    ps = f.panels(["① 弾性", "② 縁が降伏", "③ 降伏が内側へ", "④ 全断面が降伏"], ["n", "n", "n", "t"], gap=16, size=20)
    for p, k, m in zip(ps, (0.6, 1.0, 2.0, 20.0), ("M = 0.6 M_y", "M = M_y（降伏モーメント）", "M ≒ 1.4 M_y", "M = 1.5 M_y = M_p")):
        x = p.cx; f.t(x, 80, m, 17, "red", True, maxw=p.w - 6)
        # ひずみ度：k×直線（±96px で切る）
        y0, y1, w = 134, 250, 24; ym = (y0 + y1) / 2; f.t(x, 110, "ひずみ度 ε", 16, "slate"); eta = np.linspace(-1, 1, 401); eta = eta[np.abs(eta * k * w) <= 96.5]
        for s in (-1, 1): f.line(x + s * w, y0, x + s * w, y1, "slate", 1.2, "4 4")
        for s, col, lt in ((-1, "purple", P_L), (1, "teal", T_L)):
            e = [q for q in eta if q * s >= 0]; pts = [(x + k * w * q, ym + q * (y1 - y0) / 2) for q in e]
            if s < 0: pts = pts[::-1]
            f.poly([(x, ym)] + pts + ([(x + s * 96, ym + s * (y1 - y0) / 2)] if k > 4 else []) + [(x, ym + s * (y1 - y0) / 2)], lt); f.curve(pts, col, 2.4)
            if k <= 4: f.line(x, ym + s * (y1 - y0) / 2, *pts[-1], col, 2.2)
        f.line(x, y0 - 5, x, y1 + 5, "navy", 2.6); f.t(x - w, y1 + 18, "−ε_y", 15, "slate"); f.t(x + w, y1 + 18, "ε_y", 15, "slate")
        # 応力度
        y0, y1, w = 324, 440, 56; f.t(x, 300, "応力度 σ", 16, "slate"); stress(f, x, y0, y1, k, w)
        for s in (-1, 1): f.line(x + s * w, y0, x + s * w, y1, "slate", 1.2, "4 4")
        f.t(x - w, y1 + 18, "−σ_y", 15, "slate"); f.t(x + w, y1 + 18, "σ_y", 15, "slate")
        if k < 1: f.t(x + 12, y0 + 12, "圧縮", 15.5, "purple", True, "l"); f.t(x - 12, y1 - 12, "引張", 15.5, "teald", True, "r")
    F.append(f)


def z04():
    f = Fig("zsm04_yoryoku", 470, "長方形断面なら、縁が降伏した後も M は M_y の1.5倍まで上がります。", "降伏が広がるほど線が寝ていき、同じだけ M を増やすのに、より大きく曲がるようになります。")
    p = f.panels("曲げモーメントと曲がり具合の関係（長方形断面）")[0]
    ox, oy, sx, s = 150, 344, 104, 158; X = lambda k: ox + sx * k; Y = lambda m: oy - s * m
    f.arrow(ox - 8, oy, 836, oy, "slate", 2, 10); f.arrow(ox, oy + 8, ox, 78, "slate", 2, 10); f.t(846, oy, "曲率", 16.5, "slate", a="l"); f.t(ox + 14, 80, "曲げモーメント M", 16.5, "slate", a="l")
    f.line(ox, Y(1.5), X(6.2), Y(1.5), "red", 1.8, "8 5"); f.line(ox, Y(1), X(6.2), Y(1), "slate", 1.3, "5 4"); f.t(ox - 12, Y(1.5), "M_p", 19, "red", True, "r"); f.t(ox - 12, Y(1), "M_y", 19, "navy", True, "r")
    ks = list(np.linspace(0, 1, 3)) + list(np.linspace(1, 6.2, 160))[1:]; f.curve([(X(k), Y(K.m_rect(k))) for k in ks], "navy", 3.6)
    for k, n, dx in ((0.6, "①", 0), (1.0, "②", 0), (2.0, "③", 0), (5.0, "④", 0)):
        if k >= 1: f.line(X(k), Y(K.m_rect(k)) + 6, X(k), 254, "slate", 1.3, "3 4")
        f.circle(X(k), Y(K.m_rect(k)), 5.5, "red", None)
    for k, n, lx in ((1.0, "②", X(1) + 20), (2.0, "③", X(2) + 18)): f.t(lx, Y(K.m_rect(k)) + 20, n, 19, "navy", True)
    f.t(X(0.6) - 20, Y(0.6) - 12, "①", 19, "navy", True); f.t(X(5) - 10, Y(1.48) + 22, "④に近い", 17, "navy", True, "r")
    for k, x in ((1.0, X(1)), (2.0, X(2)), (5.0, X(5))): sec(f, x, 256, 312, 34, k)
    f.t(X(1), 326, "②の断面", 14.5, "slate"); f.t(X(2), 326, "③の断面", 14.5, "slate"); f.t(X(5), 326, "④に近い断面", 14.5, "slate"); f.arrow(X(6), Y(1), X(6), Y(1.5), "teal", 3, 11, both=True); f.t(X(6) + 14, Y(1.25), "余力", 19, "teald", True, "l")
    f.line(X(1), oy - 6, X(1), oy + 6, "slate", 2); f.t(X(1), oy + 20, "縁が降伏", 15, "slate"); F.append(f)


def z05():
    f = Fig("zsm05_hinge", 452, "降伏は中央の近くに集まるので、1点の「塑性ヒンジ」に置き換えて考えます。", "普通のピンは曲げモーメントが 0 です。塑性ヒンジは、一定の M_p で抵抗しながら回ります。")
    a, b = f.panels(["中央が M_p に達した梁（高さを誇張）", "計算に使うモデル"], ["n", "t"], [1.25, 1])
    x0, x1 = a.x0 + 56, a.x1 - 40; L = x1 - x0; y0, y1 = 146, 210; ym = (y0 + y1) / 2; H = (y1 - y0) / 2
    f.rect(x0, y0, L, y1 - y0, GREY); u = np.linspace(1 / 3, 2 / 3, 121); m = 1.5 * (1 - np.abs(2 * u - 1)); eta = np.sqrt(np.clip(3 - 2 * m, 0, 1))     # M/My=m のとき弾性が残る高さの割合
    for s, col in ((-1, P_D), (1, T_D)): f.poly([(x0 + L / 3, ym + s * H)] + [(x0 + L * q, ym + s * H * e) for q, e in zip(u, eta)] + [(x0 + 2 * L / 3, ym + s * H)], col)
    f.rect(x0, y0, L, y1 - y0, "none", "navy", 2.4); f.support("pin", x0, y1 + 1); f.support("roller", x1, y1 + 1); f.load(a.cx + 8, y0, 40, "P")
    f.leader(x0 + 110, 116, x0 + L * 0.43, y0 + 8, "purple"); f.t(x0 + 104, 108, "圧縮で降伏", 16, "purple", True, "r"); f.leader(x0 + L * 0.72, 238, x0 + L * 0.57, y1 - 8, "teal"); f.t(x0 + L * 0.72 + 4, 248, "引張で降伏", 16, "teald", True, "l")
    yb, h = 268, 72; f.poly([(x0, yb), (x0 + L / 2, yb + h), (x1, yb)], F_M, "red", 2.4); f.line(x0, yb, x1, yb, "navy", 2.4); f.line(x0, yb + h * 2 / 3, x1, yb + h * 2 / 3, "slate", 1.3, "5 4"); f.t(x0 - 8, yb + h * 2 / 3, "M_y", 17, "navy", True, "r"); f.t(x0 + L / 2 + 14, yb + h + 4, "M_p", 18, "red", True, "l"); f.t(x0 - 8, yb + 12, "M図", 15.5, "red", True, "r")
    X0, X1, y, d = b.x0 + 46, b.x1 - 46, 168, 50; f.support("pin", X0, y); f.support("roller", X1, y); f.line(X0, y, X1, y, "slate", 1.4, "6 5"); f.mem((X0, y), (b.cx, y + d)); f.mem((b.cx, y + d), (X1, y)); f.load(b.cx, y + d - 8, 78, "P")
    f.moment(b.cx - 36, y + d + 6, 28, False, None, "red", span=130, start=230); f.moment(b.cx + 36, y + d + 6, 28, True, None, "red", span=130, start=-50); f.phinge(b.cx, y + d)
    f.t(b.cx - 84, y + d + 22, "M_p", 19, "red", True); f.t(b.cx + 84, y + d + 22, "M_p", 19, "red", True); f.t(b.cx, 290, "塑性ヒンジ（赤丸）", 18, "red", True); f.t(b.cx, 320, "回転に逆らう M_p が残る", 16.5, "slate"); F.append(f)


def couple(f, p, k, w, arm, C, lab, y0=112, y1=252, xs=None):
    """応力度分布＋合力＋腕の長さ。arm=腕/h, C=(圧縮の合力, 引張の合力) のラベル"""
    ym = (y0 + y1) / 2; h = y1 - y0; x = xs if xs is not None else p.cx - 34; stress(f, x, y0, y1, k, w)
    ya, yb = ym - arm * h / 2, ym + arm * h / 2; X = x + w + 56
    f.line(X, y0 - 5, X, y1 + 5, "navy", 2.6); f.arrow(X + 60, ya, X + 3, ya, "purple", 4.4, 13); f.arrow(X + 3, yb, X + 60, yb, "teal", 4.4, 13)
    lx, al = (X + 32, "m") if len(C[0]) < 3 else (X + 9, "l"); f.t(lx, ya - 18, C[0], 17, "purple", True, al); f.t(lx, yb + 19, C[1], 17, "teald", True, al); f.vdim(X + 78, ya, yb, lab, size=17, ext=X + 62)
    return x, X


def z06():
    f = Fig("zsm06_guuryoku", 508, "長方形断面では、M_p は M_y の1.5倍になります。", "合力 C と T は同じ大きさです。C に腕の長さ（2つの力の間隔）をかけるとモーメントになります。")
    a, b = f.panels(["縁が降伏したとき（M_y）", "全断面が降伏したとき（M_p）"], ["n", "t"])
    for p, k, arm, lab in ((a, 1.0, 2 / 3, "2h/3"), (b, 1e6, 0.5, "h/2")):
        x = p.x0 + 66; sec(f, x, 122, 262, 58, k); f.vdim(x - 40, 122, 262, "h", side="l"); f.dim(x - 29, x + 29, 278, "b"); couple(f, p, k, 58, arm, ("C", "T"), lab, 122, 262, p.x0 + 188)
        f.t(p.x0 + 188, 92, "応力度", 16, "slate"); f.t(p.x0 + 334, 92, "合力", 16, "slate"); f.t(p.x0 + 130, 278, "−σ_y", 15, "slate"); f.t(p.x0 + 246, 278, "σ_y", 15, "slate")
    f.eq(a.cx, 326, r"C=T=\frac{bh}{2}\times\frac{\sigma_y}{2}=\frac{bh\sigma_y}{4}", 20.5, "purple"); f.eq(a.cx, 388, r"M_y=\frac{bh\sigma_y}{4}\times\frac{2h}{3}=\frac{bh^2}{6}\sigma_y", 21)
    f.eq(b.cx, 326, r"C=T=\frac{bh}{2}\times\sigma_y=\frac{bh\sigma_y}{2}", 20.5, "purple"); f.eq(b.cx, 388, r"M_p=\frac{bh\sigma_y}{2}\times\frac{h}{2}=\frac{bh^2}{4}\sigma_y", 21, "red"); F.append(f)


def bars(f, p, y0, vals, unit="kN・m", hmax=150, bw=70):
    """棒グラフ vals=[(値, 表示, 名前, 色, 塗り)]"""
    m = max(v[0] for v in vals); n = len(vals); xs = [p.cx + (i - (n - 1) / 2) * (bw + 46) for i in range(n)]; f.line(xs[0] - bw / 2 - 16, y0, xs[-1] + bw / 2 + 16, y0, "navy", 2.4)
    for x, (v, s, nm, c, fl) in zip(xs, vals): h = hmax * v / m; f.rect(x - bw / 2, y0 - h, bw, h, fl, c, 2.2); f.t(x, y0 - h - 16, s, 18, c, True); f.t(x, y0 + 20, nm, 18, c, True)
    return xs


def z07():
    f = Fig("zsm07_reidai1", 440, "M_y は約157kN・m、M_p は235kN・m。比は1.5です。", "圧縮の合力 2350kN に、腕の長さ 0.1m をかけても 235kN・m になります。")
    a, b, c = f.panels(["断面", "全断面が降伏したときの力", "モーメントの比較"], ["n", "n", "t"], [0.75, 1.25, 1])
    y0, y1 = 116, 266; sec(f, a.cx + 14, y0, y1, 75); f.vdim(a.cx - 40, y0, y1, "200", side="l"); f.dim(a.cx + 14 - 37.5, a.cx + 14 + 37.5, 286, "100"); f.t(a.cx + 8, 322, "単位 mm", 15, "slate")
    couple(f, b, 1e6, 54, 0.5, ("2350 kN", "2350 kN"), "100 mm", y0, y1, b.x0 + 78); f.t(b.x0 + 78, 92, "σ_y = 235 N/mm^2", 16, "slate"); f.t(b.cx, 312, "2350 kN × 0.1 m = 235 kN・m", 18, "red", True)
    bars(f, c, 300, [(156.6667, "156.7", "M_y", "navy", GREY), (235, "235", "M_p", "red", F_M)], hmax=170); f.t(c.cx, 86, "単位 kN・m", 15, "slate"); F.append(f)


def z08():
    f = Fig("zsm08_hkei", 470, "H形断面は、フランジとウェブに分けて足し合わせます。", "強軸まわりの曲げです。どちらも「片側の面積 × 腕の長さ」で、角の丸みは無視しています。")
    a, b, c = f.panels(["H-300×150×6.5×9", "合力と腕の長さ", "塑性断面係数 Z_p"], ["n", "n", "t"], [1, 1.1, 1.05])
    s = 0.72; cy = 208; y0, y1 = cy - 150 * s, cy + 150 * s
    def h_col(cx):
        B, tw_, tf = 150 * s, 6.5 * s, 9 * s; f.rect(cx - B / 2, y0, B, tf, P_D); f.rect(cx - B / 2, y1 - tf, B, tf, T_D); f.rect(cx - tw_ / 2, y0 + tf, tw_, cy - y0 - tf, P_D); f.rect(cx - tw_ / 2, cy, tw_, y1 - tf - cy, T_D); f.hsec(cx, cy, 300 * s, B, tw_, tf, "none", "navy", 1.8)
    x = a.cx + 10; h_col(x); f.vdim(x - 74, y0, y1, "300", side="l"); f.dim(x - 54, x + 54, y1 + 20, "150"); f.leader(x + 72, y0 + 26, x + 46, y0 + 4.5 * s); f.t(x + 77, y0 + 30, "9", 16, "slate", a="l"); f.leader(x + 34, cy + 28, x + 3, cy + 28); f.t(x + 40, cy + 28, "6.5", 16, "slate", a="l")
    f.line(x - 58, cy, x + 58, cy, "red", 1.5, "8 5"); f.t(x + 62, cy, "中立軸", 15, "red", a="l"); f.t(x + 4, y1 + 52, "単位 mm", 15, "slate")
    X = b.cx - 58; f.line(X, y0 - 4, X, y1 + 4, "navy", 2.6)
    for d, col, lab, L, xd in ((291, "navy", "291", 58, 116), (141, "blue", "141", 40, 58)):
        ya, yb = cy - d / 2 * s, cy + d / 2 * s; f.arrow(X + L, ya, X + 3, ya, col, 4, 12); f.arrow(X + 3, yb, X + L, yb, col, 4, 12); f.vdim(X + xd, ya, yb, lab, col, 17, ext=X + L + 4)
    f.t(X - 12, cy - 145.5 * s + 6, "フランジ", 16, "navy", True, "r"); f.t(X - 12, cy + 145.5 * s - 6, "フランジ", 16, "navy", True, "r"); f.t(X - 12, cy - 70.5 * s, "ウェブ", 16, "blue", True, "r"); f.t(X - 12, cy + 70.5 * s, "ウェブ", 16, "blue", True, "r"); f.t(b.cx, y1 + 28, "上は圧縮、下は引張", 16, "slate")
    f.t(c.cx, 96, "フランジ", 17, "navy", True); f.t(c.cx, 124, "(150 × 9) × 291", 18, "navy"); f.t(c.cx, 152, "= 392 850 mm^3", 18, "navy", True)
    f.t(c.cx, 194, "ウェブ", 17, "blue", True); f.t(c.cx, 222, "(6.5 × 141) × 141", 18, "blue"); f.t(c.cx, 250, "≒ 129 227 mm^3", 18, "blue", True); f.line(c.x0 + 40, 276, c.x1 - 40, 276, "slate", 1.6)
    f.t(c.cx, 304, "合計 約522 000 mm^3", 18, "navy", True); f.t(c.cx, 338, "Z_p ≒ 522 cm^3", 22, "red", True); F.append(f)


def mix(t, a=(244, 247, 250), b=(191, 58, 34)): return "#%02x%02x%02x" % tuple(int(round(p + (q - p) * t)) for p, q in zip(a, b))


def z09():
    f = Fig("zsm09_yoyuu", 470, "強軸まわりのH形は、縁が降伏した時点で断面の大半がよく働いています。", "働き残しが少ないので、縁の降伏から全塑性までの余力は長方形より小さくなります。")
    a, b = f.panels(["長方形断面", "H形断面（強軸まわり）"], ["n", "n"]); y0, y1 = 118, 298; ym, h = (y0 + y1) / 2, y1 - y0
    for p, parts, H, bs, avg, rt in ((a, K.RECT(100, 200), 200, 0.9, "平均 0.50 σ_y", "M_p ÷ M_y = 1.5"), (b, K.HSEC, 300, 0.6, "平均 約 0.77 σ_y", "M_p ÷ M_y ≒ 1.13")):
        cx = p.x0 + 100; s = h / H; f.t(cx, 88, "断面の働き具合", 16, "slate")
        for B, t0, t1 in parts:
            n = max(1, int((t1 - t0) * s / 3)); e = np.linspace(t0, t1, n + 1)
            for q, r in zip(e, e[1:]): f.rect(cx - B * s / 2, y0 + q * s, B * s, (r - q) * s + 0.6, mix(abs((q + r) / 2 - H / 2) / (H / 2)))
        if H == 200: f.rect(cx - 100 * s / 2, y0, 100 * s, h, "none", "navy", 2)
        else: f.hsec(cx, ym, h, 150 * s, 6.5 * s, 9 * s, "none", "navy", 1.6)
        x = p.x0 + 290; f.t(x, 88, "縁が降伏したときの応力度", 16, "slate"); stress(f, x, y0, y1, 1.0, 66); f.t(x - 66, y1 + 18, "−σ_y", 15, "slate"); f.t(x + 66, y1 + 18, "σ_y", 15, "slate")
        f.t(cx, y1 + 22, avg, 16.5, "navy", True); f.t(p.cx, 356, rt, 21, "red", True)
    for i in range(24): f.rect(a.x0 + 184, 142 + i * 5, 12, 5.5, mix(1 - i / 23))
    f.t(a.x0 + 190, 130, "σ_y", 14.5, "slate"); f.t(a.x0 + 190, 274, "0", 14.5, "slate"); F.append(f)


def z10():
    f = Fig("zsm10_tkei", 500, "T形断面では、全塑性の中立軸は「面積を2等分する位置」に移ります。", "どこも同じ σ_y なので、圧縮側と引張側の面積が同じでないと、力がつり合いません。")
    a, b, c = f.panels(["T形断面", "弾性：中立軸は図心", "全塑性：面積を2等分"], ["n", "n", "t"], [1.15, 1, 1])
    s, y0 = 0.94, 124; y = lambda v: y0 + v * s; cx = a.cx - 8
    f.rect(cx - 100 * s, y(0), 200 * s, 20 * s, P_D); f.rect(cx - 10 * s, y(20), 20 * s, 200 * s, T_D)
    f.poly([(cx + dx * s, y(v)) for dx, v in ((-100, 0), (100, 0), (100, 20), (10, 20), (10, 220), (-10, 220), (-10, 20), (-100, 20))], "none", "navy", 2.2, join="miter")
    f.dim(cx - 100 * s, cx + 100 * s, 104, "200"); f.vdim(cx + 100 * s + 14, y(0), y(20), "20"); f.vdim(cx - 30, y(20), y(220), "200", side="l"); f.dim(cx - 10 * s, cx + 10 * s, y(220) + 14, "20"); f.t(cx + 18, y(74), "フランジ 200×20", 16, "purple", True, "l"); f.t(cx + 18, y(98), "= 4000 mm^2", 16, "purple", True, "l"); f.t(cx + 18, y(150), "ウェブ 20×200", 16, "teald", True, "l"); f.t(cx + 18, y(174), "= 4000 mm^2", 16, "teald", True, "l"); f.t(a.x0 + 8, y(220) + 40, "単位 mm", 15, "slate", a="l")
    for p, yn, k, col in ((b, 65, 1.0, "slate"), (c, 20, 1e6, "red")):
        x = p.cx + 6; stress(f, x, y(0), y(220), k, 62, yn=y(yn)); f.line(x - 110, y(yn), x + 104, y(yn), col, 1.8, "8 5")
    x = b.cx + 6; f.vdim(x - 96, y(0), y(65), "65", side="l"); f.t(x + 14, y(65) - 16, "図心の軸", 16, "slate", True, "l"); f.t(x + 62, y(220) + 16, "σ_y", 15, "slate"); f.t(b.cx, y(220) + 44, "下の縁が先に降伏", 16, "navy", True)
    x = c.cx + 6; f.t(x + 8, y(0) - 13, "上から 20", 16, "red", True, "l"); f.t(x - 74, y(4) - 6, "圧縮", 16, "purple", True, "r"); f.t(x + 72, y(120), "引張", 16, "teald", True, "l"); f.t(x + 62, y(220) + 16, "σ_y", 15, "slate"); f.t(c.cx, y(220) + 44, "面積 4000 ＝ 4000 mm^2", 16, "navy", True); F.append(f)


def z11():
    f = Fig("zsm11_jikuryoku", 446, "断面の中央が軸力を受け持ち、残った上下が曲げを受け持ちます。", "全断面が降伏したときの応力度の分布です（長方形断面、N は圧縮で、N_y の0.3倍のとき）。")
    a, b, c = f.panels(["軸力 N と曲げ M が同時", "軸力 N の分", "曲げ M の分"], ["n", "n", "t"]); y0, y1, w = 100, 300, 64; h = y1 - y0; r = K.RHO; p1, p2 = y0 + h * (1 - r) / 2, y0 + h * (1 + r) / 2
    x = a.cx + 4; block(f, x, y0, p2, w, -1); block(f, x, p2, y1, w, 1); f.line(x, y0 - 5, x, y1 + 5, "navy", 2.6); f.line(x - 104, p2, x + 98, p2, "red", 1.6, "8 5"); f.t(x + 40, p2 - 16, "中立軸", 15.5, "red", True, "l"); f.t(x - 32, y0 + 62, "圧縮", 16.5, "purple", True); f.t(x + 32, y1 - 34, "引張", 16.5, "teald", True)
    f.vdim(x - 90, y0, p2, "0.65h", side="l", size=15.5, ext=x - w - 4); f.vdim(x + 84, p2, y1, "0.35h", size=15.5, ext=x + w + 4)
    x = b.cx + 20; block(f, x, p1, p2, w, -1); f.line(x, y0 - 5, x, y1 + 5, "navy", 2.6); f.vdim(x - 88, p1, p2, "0.3h", side="l", size=16, ext=x - w - 4); f.arrow(x + 88, (y0 + y1) / 2, x + 5, (y0 + y1) / 2, "purple", 4.4, 13); f.t(x + 50, (y0 + y1) / 2 - 22, "合力 N", 17, "purple", True); f.t(x - 32, (y0 + y1) / 2, "圧縮", 16, "purple", True)
    x = c.cx + 4; block(f, x, y0, p1, w, -1); block(f, x, p2, y1, w, 1); f.line(x, y0 - 5, x, y1 + 5, "navy", 2.6); f.vdim(x - 90, y0, p1, "0.35h", side="l", size=15.5, ext=x - w - 4); f.vdim(x + 84, p2, y1, "0.35h", size=15.5, ext=x + w + 4)
    ym = (y0 + y1) / 2; ca, cb = (y0 + p1) / 2, (p2 + y1) / 2; f.arrow(x + 30, ca, x + 30, cb, "slate", 1.6, 8, both=True); f.t(x + 38, ym, "腕 0.65h", 15.5, "slate", a="l")
    for x0, x1 in ((x, x + 30),): f.line(x0, ca, x1 + 5, ca, "slate", 1.1)
    f.t(x - 32, ca, "圧縮", 16, "purple", True); f.t(x + 60, y1 + 18, "引張", 16, "teald", True)
    for X, s in (((a.x1 + b.x0) / 2, "＝"), ((b.x1 + c.x0) / 2, "＋")): f.circle(X, ym, 17, "white", "navy", 2.4); [f.line(X - 8, ym + q, X + 8, ym + q, "navy", 2.8) for q in ((-4, 4) if s == "＝" else (0,))]; s == "＋" and f.line(X, ym - 8, X, ym + 8, "navy", 2.8)
    F.append(f)


def z12():
    f = Fig("zsm12_mn", 470, "長方形断面では、軸力が小さいうちは M_p はあまり減りません。", "N_y は、断面全体が軸力だけで降伏するときの力です。")
    a, b = f.panels(["軸力と、残る全塑性モーメント", "N = 0.3 N_y のとき"], ["n", "t"], [1.55, 1]); ox, oy, sx, s = a.x0 + 92, 334, 380, 226; X = lambda v: ox + sx * v; Y = lambda m: oy - s * m
    f.poly([(ox, oy)] + [(X(n), Y(1 - n * n)) for n in np.linspace(0, 1, 101)], "#f3f7fa")
    f.arrow(ox - 8, oy, X(1.12), oy, "slate", 2, 10); f.arrow(ox, oy + 8, ox, 74, "slate", 2, 10); f.t(X(1.0), oy + 42, "軸力の比 N/N_y", 16, "slate", a="r"); f.t(ox + 14, 80, "残る割合 M/M_p", 16, "slate", a="l")
    f.curve([(X(n), Y(1 - n * n)) for n in np.linspace(0, 1, 101)], "red", 3.6)
    for v, l in ((0, "0"), (0.3, "0.3"), (0.6, "0.6"), (1, "1")): f.line(X(v), oy - 5, X(v), oy + 5, "slate", 1.8); f.t(X(v), oy + 18, l, 15.5, "slate")
    f.t(ox - 12, Y(1), "1", 15.5, "slate", a="r")
    for n, l in ((0.3, "0.91"), (0.6, "0.64")): m = 1 - n * n; f.line(ox, Y(m), X(n), Y(m), "slate", 1.3, "5 4"); f.line(X(n), Y(m), X(n), oy, "slate", 1.3, "5 4"); f.circle(X(n), Y(m), 6, "navy", None); f.t(ox - 12, Y(m), l, 16.5, "navy", True, "r")
    f.eq(b.cx, 124, r"\frac{M}{M_p}=1-(\frac{N}{N_y})^2", 23, "red"); f.t(b.cx, 184, "= 1 − 0.3^2 = 1 − 0.09", 19, "navy"); f.t(b.cx, 218, "= 0.91", 22, "navy", True)
    x0 = b.x0 + 40; ww = b.w - 80; f.rect(x0, 262, ww, 30, "white", "slate", 1.8); f.rect(x0, 262, ww * 0.91, 30, F_M, "red", 2.2); f.t(x0 + ww * 0.455, 277, "91％ が残る", 17, "red", True); f.t(x0, 312, "0", 15, "slate"); f.t(x0 + ww, 312, "M_p", 16, "slate"); F.append(f)


def z13():
    f = Fig("zsm13_tsukaimichi", 470, "大地震で「どこが、どれだけの力で降伏するか」を考えるときに使います。", "赤丸は塑性ヒンジです。4つめは、M_p まで粘れなくなる例です。")
    a, b, c, d = f.panels(["保有水平耐力", "柱梁耐力比", "保有耐力接合", "幅厚比に注意"], ["n", "n", "n", "r"], gap=16, size=20); yt = 334
    # a: 柱脚と梁端がヒンジになって傾く（柱は剛体回転 θ=0.2）
    x0, x1, yb, h, th = a.x0 + 52, a.x1 - 62, 280, 130, 0.17; dx, dy = h * math.sin(th), h * math.cos(th); T0, T1 = (x0 + dx, yb - dy), (x1 + dx, yb - dy)
    for x in (x0, x1): f.line(x, yb, x, yb - h, "slate", 1.3, "5 4"); f.hatch(x, yb, 42)
    f.mem((x0, yb), T0); f.mem((x1, yb), T1); f.mem(T0, T1, 5); f.phinge(x0, yb - 1); f.phinge(x1, yb - 1); f.phinge(T0[0] + 14, T0[1]); f.phinge(T1[0] - 14, T1[1]); f.arrow(a.x0 + 8, T0[1], T0[0] - 8, T0[1], "orange", 4.6); f.t(a.x0 + 30, T0[1] - 22, "地震力", 16, "orange", True)
    f.t(a.cx, yt, "M_p から限界の", 16.5, "navy", True); f.t(a.cx, yt + 24, "水平力を求める", 16.5, "navy", True)
    # b: 十字の節点
    cx, cy = b.cx, 196; f.mem((cx, cy - 88), (cx, cy + 88), 15); f.mem((cx - 88, cy), (cx + 88, cy), 9)
    for s in (-1, 1): f.phinge(cx + s * 26, cy)
    f.t(cx + 14, cy - 80, "柱の M_p", 16.5, "navy", True, "l"); f.t(cx + 14, cy - 56, "軸力で減る", 15, "navy", a="l", maxw=b.x1 - cx - 16); f.t(cx + 58, cy + 26, "梁の M_p", 16.5, "red", True); f.t(b.cx, yt, "柱と梁の M_p を比べ", 16.5, "navy", True); f.t(b.cx, yt + 24, "梁を先に降伏させる", 16.5, "navy", True)
    # c: 柱に付く梁端
    X = c.x0 + 36; f.rect(X - 14, 104, 28, 184, STEEL, "navy", 2.2); f.rect(X + 14, 158, 158, 8, "navy"); f.rect(X + 14, 226, 158, 8, "navy"); f.rect(X + 14, 166, 158, 60, "#eef2f6"); f.rect(X + 14, 152, 9, 88, "teal")
    f.poly([(X + 42, 158), (X + 82, 158), (X + 62, 196)], P_D); f.poly([(X + 42, 234), (X + 82, 234), (X + 62, 196)], T_D); f.phinge(X + 62, 196); f.leader(X + 52, 130, X + 19, 154, "teal"); f.t(X + 56, 122, "接合部", 16.5, "teald", True, "l"); f.leader(X + 100, 258, X + 72, 226, "red"); f.t(X + 104, 266, "梁が降伏", 16.5, "red", True, "l", maxw=84)
    f.t(c.cx, yt, "接合部は、梁の M_p より", 16.5, "navy", True); f.t(c.cx, yt + 24, "余裕をもって強く", 16.5, "navy", True)
    # d: 圧縮側フランジの局部座屈（正弦波）
    X0, X1, u, v = d.x0 + 34, d.x1 - 34, 158, 234; f.rect(X0, u, X1 - X0, v - u, "#eef2f6"); f.line(X0, v, X1, v, "navy", 7); xs = np.linspace(X0, X1, 161); env = np.exp(-((xs - d.cx) / 34) ** 2)
    f.line(X0, u, X1, u, "slate", 1.3, "5 4"); f.curve([(q, u - 15 * e * math.cos((q - d.cx) / 9.5)) for q, e in zip(xs, env)], "red", 6); f.t(d.cx, 112, "フランジが波打つ", 16.5, "red", True); f.moment(X0 + 2, 196, 26, True, None, "orange", span=130, start=115); f.moment(X1 - 2, 196, 26, False, None, "orange", span=130, start=65); f.t(d.cx, 262, "局部座屈", 17, "red", True)
    f.t(d.cx, yt, "板が薄いと、M_p の前に", 16.5, "red", True, maxw=d.w); f.t(d.cx, yt + 24, "座屈することがある", 16.5, "red", True); F.append(f)


def z14():
    f = Fig("zsm14_machigai", 490, "全塑性では、断面係数も応力度の分布も、弾性のときと変わります。", "T形のように上下が対称でない断面では、中立軸の位置も変わります。")
    a, b, c = f.panels(["① 使う断面係数", "② T形の中立軸", "③ 縁が降伏した後"]); y0, y1 = 158, 288
    for p in (a, b, c): f.cross(p.x0 + p.w * 0.25, 92, 9); f.check(p.x0 + p.w * 0.75, 92, 11)
    L = lambda p: p.x0 + p.w * 0.25; R = lambda p: p.x0 + p.w * 0.75
    f.t(L(a), 130, "三角形のまま", 15.5, "red", True); f.t(R(a), 130, "長方形の分布", 15.5, "teald", True); stress(f, L(a), y0, y1, 1.0, 46); stress(f, R(a), y0, y1, 1e6, 46); f.t(L(a), 322, "M_p = Z × σ_y", 17, "red", True); f.t(R(a), 322, "M_p = Z_p × σ_y", 17, "teald", True)
    f.t(a.cx, 366, "Z は弾性のときに使う", 16, "navy", maxw=a.w)
    s = 0.59
    for x, yn, col, l in ((L(b), 65, "red", "図心で分ける"), (R(b), 20, "teal", "面積の2等分")):
        y = lambda v: y0 + v * s; cut = max(yn, 20); f.t(x, 130, l, 15.5, "red" if col == "red" else "teald", True)
        f.rect(x - 100 * s, y(0), 200 * s, 20 * s, P_D); f.rect(x - 10 * s, y(20), 20 * s, 200 * s, T_D)
        if yn > 20: f.rect(x - 10 * s, y(20), 20 * s, (yn - 20) * s, P_D)
        f.poly([(x + q * s, y(v)) for q, v in ((-100, 0), (100, 0), (100, 20), (10, 20), (10, 220), (-10, 220), (-10, 20), (-100, 20))], "none", "navy", 1.8, join="miter"); f.line(x - 62, y(yn), x + 62, y(yn), col, 2.2, "7 4")
    f.t(L(b), 312, "圧縮 4900", 15.5, "purple", True); f.t(L(b), 334, "引張 3100", 15.5, "teald", True); f.t(R(b), 312, "圧縮 4000", 15.5, "purple", True); f.t(R(b), 334, "引張 4000", 15.5, "teald", True); f.t(b.cx, 366, "数字は面積（mm^2）", 16, "navy", maxw=b.w)
    for x, ok in ((L(c), 0), (R(c), 1)):
        ox, oy, sx, sy = x - 52, y1, 23, 82; X = lambda k: ox + sx * k; Y = lambda m: oy - sy * m; f.arrow(ox, oy, x + 66, oy, "slate", 1.8, 8); f.arrow(ox, oy, ox, y0 - 4, "slate", 1.8, 8); ks = np.linspace(0, 1, 3) if not ok else list(np.linspace(0, 1, 3)) + list(np.linspace(1.05, 4.7, 60))
        f.line(ox, Y(1), x + 60, Y(1), "slate", 1.2, "4 4"); f.curve([(X(k), Y(K.m_rect(k))) for k in ks], "teal" if ok else "red", 3.4)
        if ok: f.line(ox, Y(1.5), x + 60, Y(1.5), "slate", 1.2, "4 4"); f.t(x + 30, Y(1.5) + 24, "M_p", 16, "teald", True); f.t(x + 40, Y(1) + 16, "M_y", 15.5, "slate")
        else: f.cross(X(1), Y(1), 7, w=3.6); f.t(x + 40, Y(1) + 16, "M_y", 15.5, "slate")
    f.t(L(c), 130, "ここで終わり", 15.5, "red", True); f.t(R(c), 130, "まだ余力がある", 15.5, "teald", True); f.t(L(c) , 312, "曲率", 15, "slate"); f.t(R(c), 312, "曲率", 15, "slate"); f.t(c.cx, 366, "M_p まで抵抗できる", 16, "navy", maxw=c.w)
    f.t(L(c) - 42, y0 + 4, "M", 15.5, "slate", a="l"); F.append(f)


def z15():
    f = Fig("zsm15_mondai", 400, "M_y と M_p、軸力があるときに残る M の3つを求めてください。", "降伏応力度は 235N/mm² です。（3）の軸力は N＝0.5N_y です。", tone="o")
    a, b = f.panels(["断面", "求めるもの"], ["n", "o"]); y0, y1 = 92, 262; s = 170 / 300; sec(f, a.cx, y0, y1, 150 * s); f.vdim(a.cx - 62, y0, y1, "300 mm", side="l"); f.dim(a.cx - 75 * s, a.cx + 75 * s, 280, "150 mm")
    xs = [b.x0 + b.w * q for q in (0.17, 0.5, 0.83)]; stress(f, xs[0], 112, 222, 1.0, 44); stress(f, xs[1], 112, 222, 1e6, 44); h = 110; p2 = 112 + h * 0.75; block(f, xs[2], 112, p2, 44, -1); block(f, xs[2], p2, 222, 44, 1); f.line(xs[2], 107, xs[2], 227, "navy", 2.6)
    for x, n, l, e in zip(xs, ("(1)", "(2)", "(3)"), ("M_y", "M_p", "M"), ("縁が降伏", "全断面が降伏", "N = 0.5 N_y")): f.t(x, 86, n, 18, "navy", True); f.t(x, 250, l + " = ？", 20, "red", True); f.t(x, 280, e, 16, "slate")
    F.append(f)


def z16():
    f = Fig("zsm16_kaitou", 420, "答えは M_y ≒ 529kN・m、M_p ≒ 793kN・m です。", "合力（圧縮側と引張側で同じ大きさ）に、腕の長さをかけて確かめた図です。")
    a, b = f.panels(["(1) 縁が降伏したとき", "(2) 全断面が降伏したとき"], ["n", "t"])
    for p, k, arm, C, l, e, r in ((a, 1.0, 2 / 3, "約2644 kN", "200 mm", "2643.75 kN × 0.2 m", "M_y ≒ 529 kN・m"), (b, 1e6, 0.5, "約5288 kN", "150 mm", "5287.5 kN × 0.15 m", "M_p ≒ 793 kN・m")):
        couple(f, p, k, 58, arm, (C, C), l, 104, 244, p.x0 + 138); f.t(p.x0 + 80, 262, "−σ_y", 15, "slate"); f.t(p.x0 + 196, 262, "σ_y", 15, "slate"); f.t(p.cx, 290, e, 17, "navy"); f.t(p.cx, 318, r, 20, "red", True)
    F.append(f)


def z17():
    """(3) 軸力 N＝0.5Ny：中央の h/2 が軸力、上下の h/4 ずつが曲げを受け持つ"""
    f = Fig("zsm17_kaitou3", 440, "残る曲げは約595 kN・m。M_p の0.75倍です。", "中央の150 mm が軸力を、上下の75 mm ずつが曲げを受け持ちます。寸法の単位は mm です。")
    a, b, c = f.panels(["(3) 軸力 0.5N_y があるとき", "軸力の分", "曲げの分"], ["n", "n", "t"], weights=[1, 0.8, 1.25], size=19.5)
    y0, y1, w = 100, 256, 60; h = y1 - y0; p1, p2, ym = y0 + h * 0.25, y0 + h * 0.75, (y0 + y1) / 2
    x = a.cx; block(f, x, y0, p2, w, -1); block(f, x, p2, y1, w, 1); f.line(x, y0 - 5, x, y1 + 5, "navy", 2.6); f.vdim(x - 78, y0, p2, "225", side="l", size=16, ext=x - w - 4); f.vdim(x + 78, p2, y1, "75", size=16, ext=x + w + 4); f.t(x - 30, (y0 + p2) / 2, "圧縮", 16, "purple", True); f.t(x + 30, (p2 + y1) / 2, "引張", 16, "teald", True)
    x = b.cx + 24; block(f, x, p1, p2, w, -1); f.line(x, y0 - 5, x, y1 + 5, "navy", 2.6); f.vdim(x - 78, p1, p2, "150", side="l", size=16, ext=x - w - 4); f.t(x - 30, ym, "圧縮", 16, "purple", True)
    x = c.x0 + 122; block(f, x, y0, p1, w, -1); block(f, x, p2, y1, w, 1); f.line(x, y0 - 5, x, y1 + 5, "navy", 2.6); f.vdim(x - 76, y0, p1, "75", side="l", size=16, ext=x - w - 4)
    X = x + w + 26; ca, cb = (y0 + p1) / 2, (p2 + y1) / 2; f.line(X, y0 - 5, X, y1 + 5, "navy", 2.6); f.arrow(X + 62, ca, X + 3, ca, "purple", 4.4, 13); f.arrow(X + 3, cb, X + 62, cb, "teal", 4.4, 13)
    f.t(X + 9, ca + 21, "約2644 kN", 16.5, "purple", True, "l"); f.t(X + 9, cb - 20, "約2644 kN", 16.5, "teald", True, "l"); f.vdim(X + 100, ca, cb, "225", size=16, ext=X + 66)
    f.t(c.cx, y1 + 40, "2643.75 kN × 0.225 m", 17, "navy"); f.t(c.cx, y1 + 70, "M ≒ 595 kN・m", 20, "red", True)
    for q, sg in (((a.x1 + b.x0) / 2, "＝"), ((b.x1 + c.x0) / 2, "＋")): f.circle(q, ym, 16, "white", "navy", 2.4); [f.line(q - 7.5, ym + d, q + 7.5, ym + d, "navy", 2.7) for d in ((-3.8, 3.8) if sg == "＝" else (0,))]; sg == "＋" and f.line(q, ym - 7.5, q, ym + 7.5, "navy", 2.7)
    F.append(f)


for fn in (z01, z02, z03, z04, z05, z06, z07, z08, z09, z10, z11, z12, z13, z14, z15, z16, z17): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
