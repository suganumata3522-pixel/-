# -*- coding: utf-8 -*-
"""力のつり合い — 図版"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from kf import *; from kb import *
from mech import Beam
F = []; MOVE = "#7fb0dc"; WARM = "#fbe3d2"
C_ = lambda a: math.cos(math.radians(a)); S_ = lambda a: math.sin(math.radians(a))


class Fig(Fig):
    """数式の = と × の前後に、そろった空きを入れる"""
    def eq(self, x, y, latex, *a, **k): return super().eq(x, y, latex.replace("\\times ", "×").replace("×", "\\,×\\,").replace("=", "\\,=\\,"), *a, **k)


# ───── 部品 ─────
def vec(f, x, y, a, L, c="teal", w=4.8, head=14, dash=None):
    """(x,y) から角度 a（右が0°、反時計回りが＋）へ長さ L の矢印。戻り値=先端"""
    X, Y = x + L * C_(a), y - L * S_(a); f.arrow(x, y, X, Y, c, w, head, dash); return X, Y


def lamp(f, x, y, s=1.0):
    """照明。(x,y)=コードが付く上端。戻り値=(重心の y, 下端の y)"""
    f.path(f"M {x - 13 * s:.1f} {y + 44 * s:.1f} A {13 * s:.1f} {13 * s:.1f} 0 0 0 {x + 13 * s:.1f} {y + 44 * s:.1f} Z", "navy", 1.8, "#ffe39a")
    f.rect(x - 6 * s, y, 12 * s, 10 * s, "navy"); f.poly([(x - 10 * s, y + 9 * s), (x + 10 * s, y + 9 * s), (x + 34 * s, y + 44 * s), (x - 34 * s, y + 44 * s)], "#dfe7ee", "navy", 2.2); return y + 28 * s, y + 57 * s


def book(f, cx, yb, w=124, h=28, c="navy"):
    """横に置いた本。yb=下の面の y。戻り値=重心の y"""
    f.rect(cx - w / 2, yb - h, w, h, "#bcd3e6", c, 2, rx=3); f.rect(cx - w / 2 + 9, yb - h + 6, w - 10, h - 12, "white", c, 1.2); return yb - h / 2


def desk(f, cx, yt, w=210, h=84, op=1):
    for x in (cx - w / 2 + 14, cx + w / 2 - 25): f.rect(x, yt + 12, 11, h - 12, WOOD, "navy", 1.8)
    f.rect(cx - w / 2, yt, w, 13, WOOD, "navy", 2)


def puller(f, hx, hy, fl, s, c="slate"):
    """綱を引く人。(hx,hy)=手、fl=床の y、s=-1 で左へ、+1 で右へ引く"""
    P = lambda x, y: (hx + s * x, y); hip, sh = P(40, hy + 36), P(50, hy - 6); w = 6.5
    f.circle(hx + s * 54, hy - 25, 10, _c_(c), None); f.line(*sh, *hip, c, 12, cap="round"); f.line(*P(0, hy), *sh, c, w, cap="round")
    f.line(*hip, *P(8, fl - 3), c, w, cap="round"); f.line(*hip, *P(30, fl - 3), c, w, cap="round")


def _c_(c): return C.get(c, c)


def strings(f, x, y, aL, aR, h, c1="slate", c2="slate", w=3):
    """結び目 (x,y) から天井（高さ h 上）まで、水平から aL・aR 度の2本の糸。戻り値=左右の留め具の x"""
    xl, xr = x - h / math.tan(math.radians(aL)), x + h / math.tan(math.radians(aR)); f.line(xl, y - h, x, y, c1, w); f.line(xr, y - h, x, y, c2, w); return xl, xr


# ───── 図 ─────
def f01():
    f = Fig("cta01_toha", 424, "動かない物には、打ち消し合う力がかかっています。", "1つの物にかかる力だけを描いています。2つの力は、同じ大きさで反対向きです。")
    a, b, c = f.panels(["机の上の本", "動かない綱", "吊り下げた照明"]); L = 82
    x, yt = a.cx, 232; f.hatch(x, 323, 236); desk(f, x, yt, 210, 90); g = book(f, x, yt)
    f.arrow(x, g, x, g + L, "orange", 5, 14); f.arrow(x, yt, x, yt - L, "teal", 5, 14); f.circle(x, g, 4, "orange", "white", 1.4)
    f.t(x, yt - L - 17, "机が押し返す力", 18, "teald", True); f.t(x + 14, 288, "重さ", 18, "#b24d0c", True, "l")
    x, y, fl = b.cx, 214, 322; f.hatch(x, fl + 1, 270)
    f.line(x - 118, y, x + 118, y, "#c9a15b", 6); [puller(f, x + s * 74, y, fl, s) for s in (-1, 1)]
    f.arrow(x - 6, y, x - 6 - 64, y, "orange", 5, 14); f.arrow(x + 6, y, x + 70, y, "teal", 5, 14); f.rect(x - 4, y - 12, 8, 24, "red"); f.line(x, 296, x, fl, "red", 2.4)
    f.t(x - 6, y - 74, "左へ引く力", 18, "#b24d0c", True, "r"); f.t(x + 6, y - 74, "右へ引く力", 18, "teald", True, "l"); f.leader(x - 42, y - 62, x - 38, y - 4); f.leader(x + 46, y - 62, x + 38, y - 4)
    x = c.cx - 26; f.hatch(x, 84, 170, side="t"); f.line(x, 85, x, 196, "slate", 3); g, yb = lamp(f, x, 194)
    f.arrow(x, 194, x, 194 - L, "teal", 5, 14); f.arrow(x, g, x, g + L, "orange", 5, 14); f.circle(x, g, 4, "orange", "white", 1.4)
    f.t(x + 16, 150, "コードが引く力", 18, "teald", True, "l"); f.t(x + 16, 286, "重さ", 18, "#b24d0c", True, "l"); F.append(f)


def f02():
    f = Fig("cta02_jouken", 444, "3つの合計のうち1つでも 0 でなければ、物は動き出すか、回り出します。", "右の図は、力の合計は 20 − 20 ＝ 0 です。2つの力の線がずれているので、回ります。")
    a, b, c = f.panels(["ΣX が 0 でない", "ΣY が 0 でない", "ΣM が 0 でない"], ["r", "r", "r"]); k = 2.5; W, H = 100, 76
    P = lambda x, y: f.rect(x - W / 2, y - H / 2, W, H, STEEL, "navy", 2.4)
    x, y = a.cx - 26, 164; f.arrow(x - 40, 236, x + 92, 236, MOVE, 10, 24); P(x, y); f.arrow(x + W / 2, y, x + W / 2 + 30 * k, y, "orange", 5, 14); f.arrow(x - W / 2, y, x - W / 2 - 10 * k, y, "orange", 5, 13)
    f.t(x + W / 2 + 36, y - 24, "30 N", 19, "#b24d0c", True); f.t(x - W / 2 - 28, y - 24, "10 N", 19, "#b24d0c", True)
    x, y = b.cx - 14, 186; f.arrow(x + 92, 236, x + 92, 120, MOVE, 10, 24); P(x, y); f.arrow(x, y - H / 2, x, y - H / 2 - 30 * k, "orange", 5, 14); f.arrow(x, y + H / 2, x, y + H / 2 + 10 * k, "orange", 5, 13)
    f.t(x + 14, y - H / 2 - 42, "30 N", 19, "#b24d0c", True, "l"); f.t(x + 14, y + H / 2 + 14, "10 N", 19, "#b24d0c", True, "l")
    x, y = c.cx - 6, 168; P(x, y); f.arrow(x + W / 2, y - H / 2, x + W / 2 + 20 * k, y - H / 2, "orange", 5, 14); f.arrow(x - W / 2, y + H / 2, x - W / 2 - 20 * k, y + H / 2, "orange", 5, 14); f.moment(x, y, 23, True, None, MOVE, 7)
    f.line(x - W / 2 - 60, y + H / 2, x + W / 2 + 34, y + H / 2, "slate", 1.3, "5 4"); f.line(x - 10, y - H / 2, x + W / 2 + 60, y - H / 2, "slate", 1.3, "5 4")
    f.t(x + W / 2 + 28, y - H / 2 - 21, "20 N", 19, "#b24d0c", True); f.t(x - W / 2 - 28, y + H / 2 + 22, "20 N", 19, "#b24d0c", True); f.vdim(x + W / 2 + 20, y - H / 2, y + H / 2, "0.2 m", size=16)
    for p, q, s in ((a, "30\\,-\\,10=20\\,N", "横に動き出す"), (b, "30\\,-\\,10=20\\,N", "縦に動き出す"), (c, "20\\times 0.2=4\\,N・m", "回り出す")): f.eq(p.cx, 292, q, 20, "red"); f.t(p.cx, 328, s, 20, "#1d5c93", True)
    F.append(f)


def f03():
    f = Fig("cta03_niryoku", 404, "2つの力がつり合うのは、同じ大きさ・反対向きで、同じ直線の上にあるときです。", "机に置いた厚紙を、上から見た図です。糸が一直線になるまで回ってから止まります。")
    a, b = f.panels(["2本の糸の線がずれている", "2本の糸が一直線になる"], ["r", "t"]); w, h, u, v, L = 156, 108, 58, 34, 118; th = math.degrees(math.atan2(v, u)); d = math.hypot(u, v)
    def card(x, y, rot):
        R = lambda p, q: (x + p * C_(rot) - q * S_(rot), y - (p * S_(rot) + q * C_(rot))); f.poly([R(-w / 2, h / 2), R(w / 2, h / 2), R(w / 2, -h / 2), R(-w / 2, -h / 2)], "#f6e8cf", "navy", 2.4); return R(-u, v), R(u, -v)
    y = 178
    for p, rot in ((a, 0), (b, th)):
        l, r = card(p.cx, y, rot); f.line(l[0] - L - 22, l[1], r[0] + 20, l[1], "slate", 1.3, CHAIN); rot == 0 and f.line(l[0] - 20, r[1], r[0] + L + 22, r[1], "slate", 1.3, CHAIN)
        f.arrow(l[0], l[1], l[0] - L, l[1], "teal", 4.8, 14); f.arrow(r[0], r[1], r[0] + L, r[1], "teal", 4.8, 14); [f.circle(*q, 5, "white", "navy", 2.4) for q in (l, r)]
        f.t(l[0] - L + 34, l[1] - 20, "5 N", 19, "teald", True); f.t(r[0] + L - 34, r[1] - 20, "5 N", 19, "teald", True)
    f.moment(a.cx, y, 22, False, None, MOVE, 7); f.t(a.cx, 292, "回り出す", 20, "#1d5c93", True); f.t(b.cx, 292, "止まる（つり合う）", 20, "teald", True); F.append(f)


def f04():
    f = Fig("cta04_sanryoku", 474, "平行でない3つの力がつり合うとき、作用線は1点で交わり、三角形が閉じます。", "右の三角形（示力図）は、力の大きさに比例した長さです。板と綱の重さは省いています。")
    a, b = f.panels(["3本の作用線は1点で交わる", "矢印を順につなぐと三角形が閉じる"], ["n", "t"], [1.2, 1]); L, x0, y, k = 236, 140, 218, 0.95; x1 = x0 + L; xw = x0 + 0.75 * L; py = y + 0.75 * L * math.tan(math.radians(30))
    wl, wr = 34, 446; yl, yr = y - (x0 - wl) * math.tan(math.radians(30)), y - (wr - x1) * math.tan(math.radians(60)); f.hatch(wl, yl, 84, side="l"); f.hatch(wr, yr + 14, 84, side="r")
    f.line(wl, yl, x0, y, "#9fb3c6", 3); f.line(wr, yr, x1, y, "#9fb3c6", 3); [f.line(p, y, xw, py, c, 1.8, "7 5") for p, c in ((x0, "teal"), (x1, "blue"))]; f.line(xw, y, xw, py, "orange", 1.8, "7 5")
    f.line(x0 - 6, y + 1, x1 + 6, y + 1, "navy", 10); f.rect(xw - 26, y - 46, 52, 42, WARM, "orange", 2.2); f.t(xw, y - 60, "荷物", 17, "#b24d0c", True)
    vec(f, x0, y, 150, 50 * k, "teal"); vec(f, x1, y, 60, 86.6025 * k, "blue"); f.arrow(xw, y - 25, xw, y - 25 + 100 * k, "orange", 4.8, 14); f.circle(xw, py, 7, "red", "white", 2)
    f.t(x0 - 6, y - 56, "左の綱が引く力", 17, "teald", True, "l"); f.t(wr - 34, yr - 8, "右の綱が引く力", 17, "blue", True, "r"); f.t(xw - 12, y + 36, "重さ", 17, "#b24d0c", True, "r"); f.t(xw - 16, py + 24, "1点で交わる", 18, "red", True)
    k = 2.2; sx, sy = b.cx + 6, 116; p1 = (sx, sy + 100 * k); p2 = (p1[0] + 86.6025 * k * C_(60), p1[1] - 86.6025 * k * S_(60))
    f.arrow(sx, sy, *p1, "orange", 5, 15); f.arrow(*p1, *p2, "blue", 5, 15); f.arrow(*p2, sx, sy, "teal", 5, 15); f.circle(sx, sy, 6, "red", "white", 2); f.t(sx - 10, sy - 24, "最初の点に戻る", 18, "red", True)
    f.t(sx - 14, sy + 118, "① 重さ", 18, "#b24d0c", True, "r"); f.t((p1[0] + p2[0]) / 2 + 16, (p1[1] + p2[1]) / 2 + 14, "② 右の綱", 18, "blue", True, "l"); f.t((p2[0] + sx) / 2 + 14, (p2[1] + sy) / 2 - 16, "③ 左の綱", 18, "teald", True, "l"); F.append(f)


def f05():
    f = Fig("cta05_reidai1", 480, "水平から 30° の糸では、1本の張力が、照明の重さと同じ 100 N になります。", "縦の成分は1本あたり 50 N です。左右の横の成分は、打ち消し合います。")
    a, b = f.panels(["例題1：左右対称の糸で吊る", "結び目にかかる力を、横と縦に分ける"], ["o", "n"], [1, 1.12]); x, y, h = a.cx, 200, 106
    f.line(x - 150, y, x + 150, y, "slate", 1.3, "6 5"); xl, xr = strings(f, x, y, 30, 30, h); f.hatch(x, y - h, xr - xl + 40, side="t"); f.line(x, y, x, y + 42, "slate", 3); g, yb = lamp(f, x, y + 40)
    f.arrow(x, g, x, g + 70, "orange", 4.8, 14); f.circle(x, g, 4, "orange", "white", 1.4); f.t(x + 14, yb + 24, "重さ 100 N", 18, "#b24d0c", True, "l"); f.circle(x, y, 5.5, "navy", "white", 1.6)
    angle(f, x, y, 62, 0, 30, None); angle(f, x, y, 62, 150, 180, None); [f.t(x + s * 88, y - 22, "30°", 18, "red", True) for s in (-1, 1)]; [f.t(x + s * 118, y - 92, "張力 T", 18, "teald", True) for s in (-1, 1)]; f.t(x + 16, y + 24, "結び目", 16, "navy", True, "l")
    k = 1.55; x, y = b.cx, 214; hx, hy = 100 * k * C_(30), 100 * k * S_(30)
    for s in (-1, 1): f.arrow(x, y, x + s * hx, y, "slate", 3.2, 11, "7 5"); f.arrow(x + s * hx, y, x + s * hx, y - hy, "#1d9a8c", 3.6, 12, "7 5"); vec(f, x, y, 30 if s > 0 else 150, 100 * k, "teal", 5.2, 15); f.t(x + s * (hx + 10), y - hy / 2, "50 N", 18, "teald", True, "l" if s > 0 else "r"); f.t(x + s * hx * 0.55, y + 18, "86.6 N", 16.5, "slate"); f.t(x + s * hx * 0.5, y - hy * 0.5 - 28, "T", 20, "teald", True)
    f.arrow(x, y, x, y + 100 * k, "orange", 5.2, 15); f.circle(x, y, 6, "navy", "white", 1.6); f.t(x + 14, y + 128, "100 N", 18, "#b24d0c", True, "l")
    f.eq(x - 118, 318, "2\\times T\\times sin30°=100", 19, "teal"); f.eq(x - 118, 356, "T=100\\,N", 21, "teal"); F.append(f)


def f06():
    f = Fig("cta06_kakudo", 436, "左右対称に吊るなら、糸を寝かせるほど張力は大きくなります。", "重さ 100 N の照明を、2本の糸で吊る場合です。角度は水平から測ります。")
    a, b = f.panels(["1本の縦の成分は、どの角度でも 50 N", "角度と張力のグラフ"], ["n", "t"], [1.18, 1]); x, y, k = 66, 266, 1.28; yt = y - 50 * k
    f.line(x - 14, yt, a.x1 - 20, yt, "teal", 1.8, "7 5"); f.line(x - 14, y, a.x1 - 20, y, "slate", 1.3, "5 4")
    for t, v, c, dx in ((10, "288 N", "red", -44), (30, "100 N", "orange", 6), (60, "57.7 N", "teal", 0)): T = 50 / S_(t); q = vec(f, x, y, t, T * k, c, 4.8, 14); f.t(q[0] + dx, yt - 42, f"{t}°", 18, {"orange": "#b24d0c", "teal": "teald"}.get(c, c), True); f.t(q[0] + dx, yt - 19, v, 18, {"orange": "#b24d0c", "teal": "teald"}.get(c, c), True)
    f.circle(x, y, 6, "navy", "white", 1.6); f.t(x, y + 24, "結び目", 16, "navy", True); X = a.x1 - 34; f.arrow(X, y, X, yt, "teal", 2, 9, both=True); f.t(X - 9, (y + yt) / 2 + 10, "50 N", 17, "teald", True, "r"); f.t(a.cx + 6, 104, "重さ 100 N の半分を、1本で支える", 17, "slate"); f.t(a.cx + 60, y + 24, "右側の糸だけを描いています", 15.5, "slate")
    P = axes(f, b.x0 + 62, 292, 318, 186, "", "張力〔N〕", (0, 90), (0, 300), xt=[(0, "0°"), (10, "10°"), (30, "30°"), (60, "60°"), (90, "90°")], yt=[(100, "100"), (200, "200"), (300, "300")])
    f.curve([P(t / 4, 50 / S_(t / 4)) for t in range(39, 361)], "navy", 3.4)
    for t, v, c, dx, dy in ((10, "288 N", "red", 14, -2), (30, "100 N", "orange", 13, -9), (60, "57.7 N", "teal", 0, -19)):
        q = P(t, 50 / S_(t)); f.circle(*q, 6.5, c, "white", 2); f.t(q[0] + dx, q[1] + dy, v, 17.5, {"orange": "#b24d0c", "teal": "teald"}.get(c, c), True, "m" if t == 60 else "l")
    for t, X, Y, r in ((10, 164, 106, 38), (30, 136, 162, 32), (60, 212, 158, 18)):
        X += b.x0 + 62; h = r * math.tan(math.radians(t)); f.line(X - r - 7, Y, X + r + 7, Y, "navy", 2.6); [f.line(X + s * r, Y, X, Y + h, "slate", 2.2) for s in (-1, 1)]; lamp(f, X, Y + h, 0.42)
    f.t(b.x0 + 62 + 159, 336, "水平から測った糸の角度", 16.5, "slate", True); F.append(f)


def f07():
    f = Fig("cta07_reidai2", 480, "2本の糸の角度が違うと、急な糸のほうが大きな力を受け持ちます。", "横の成分は左右とも約 43.3 N、縦の成分は 25 ＋ 75 ＝ 100 N で、つり合っています。")
    a, b = f.panels(["例題2：角度の違う糸で吊る", "左右の張力を、横と縦に分ける"], ["o", "n"], [1, 1.12]); x, y, h = a.cx + 48, 208, 114
    f.line(x - 170, y, x + 120, y, "slate", 1.3, "6 5"); xl, xr = strings(f, x, y, 30, 60, h, "teal", "blue", 3.4); f.hatch((xl + xr) / 2, y - h, xr - xl + 50, side="t"); f.line(x, y, x, y + 42, "slate", 3); g, yb = lamp(f, x, y + 40)
    f.arrow(x, g, x, g + 70, "orange", 4.8, 14); f.circle(x, g, 4, "orange", "white", 1.4); f.t(x - 14, yb + 24, "重さ 100 N", 18, "#b24d0c", True, "r"); f.circle(x, y, 5.5, "navy", "white", 1.6)
    angle(f, x, y, 62, 150, 180, None); angle(f, x, y, 40, 0, 60, None); f.t(x - 88, y - 22, "30°", 18, "red", True); f.t(x + 58, y - 30, "60°", 18, "red", True); f.t(x - 150, y - 58, "T_L", 21, "teald", True, "r"); f.t(x + 62, y - 80, "T_R", 21, "blue", True, "l")
    k = 1.52; x, y = b.cx - 4, 226
    for s, T, t, c, hv, vv, nm in ((-1, 50, 30, "teal", "43.3 N", "25 N", "50 N"), (1, 86.6025, 60, "blue", "43.3 N", "75 N", "86.6 N")):
        hx, hy = T * k * C_(t), T * k * S_(t); f.arrow(x, y, x + s * hx, y, "slate", 3.2, 11, "7 5"); f.arrow(x + s * hx, y, x + s * hx, y - hy, c, 3.2, 11, "7 5"); vec(f, x, y, t if s > 0 else 180 - t, T * k, c, 5.2, 15)
        f.t(x + s * (hx + 11), y - hy / 2 - (0 if s < 0 else 12), "縦 " + vv, 17.5, "teald" if s < 0 else c, True, "l" if s > 0 else "r"); f.t(x + s * (hx + 8), y + 19, "横 " + hv, 16.5, "slate", False, "l" if s > 0 else "r")
    f.t(x - 40, y - 78, "T_L ＝ 50 N", 19, "teald", True, "r"); f.t(x + 30, y - 134, "T_R ＝ 86.6 N", 19, "blue", True, "r", maxw=150)
    f.arrow(x, y, x, y + 100 * k, "orange", 5.2, 15); f.circle(x, y, 6, "navy", "white", 1.6); f.t(x + 14, y + 110, "100 N", 18, "#b24d0c", True, "l"); F.append(f)


def f08():
    f = Fig("cta08_lami", 474, "力 ÷ 向かいの角の sin は、3つの力で同じ値になります（ラミの定理）。", "例題2では、100÷sin90° ＝ 50÷sin150° ＝ 86.6÷sin120° ＝ 100 N です。")
    a, b = f.panels(["同じ色の「力」と「角」が向かい合う", "力の三角形の内角 ＝ 180° − 向かいの角"], ["n", "t"]); x, y, k = a.cx - 8, 216, 1.3
    angle(f, x, y, 44, 60, 150, None, "orange", 4); angle(f, x, y, 58, 150, 270, None, "blue", 4); angle(f, x, y, 50, -90, 60, None, "teal", 4)
    f.t(x - 24, y - 64, "90°", 19, "#b24d0c", True); f.t(x - 74, y + 44, "120°", 19, "blue", True); f.t(x + 76, y + 20, "150°", 19, "teald", True)
    p = vec(f, x, y, 150, 50 * k, "teal", 5.2, 15); q = vec(f, x, y, 60, 86.6025 * k, "blue", 5.2, 15); f.arrow(x, y, x, y + 100 * k, "orange", 5.2, 15); f.circle(x, y, 6, "navy", "white", 1.6)
    f.t(p[0] - 8, p[1] - 14, "左の糸 50 N", 18, "teald", True, "r"); f.t(q[0] + 12, q[1] + 2, "右の糸 86.6 N", 18, "blue", True, "l"); f.t(x + 14, y + 112, "重さ 100 N", 18, "#b24d0c", True, "l")
    k = 2.25; sx, sy = b.cx - 78, 104; p1 = (sx, sy + 100 * k); p2 = (p1[0] + 86.6025 * k * C_(60), p1[1] - 86.6025 * k * S_(60))
    angle(f, *p1, 58, 60, 90, None, "teal", 4); angle(f, sx, sy, 34, -90, -30, None, "blue", 4); right_angle(f, *p2, 23, -1, -1, "orange", 3.4, rot=-60)
    f.arrow(sx, sy, *p1, "orange", 5, 15); f.arrow(*p1, *p2, "blue", 5, 15); f.arrow(*p2, sx, sy, "teal", 5, 15); f.t(sx - 12, sy + 112, "100", 19, "#b24d0c", True, "r"); f.t((p1[0] + p2[0]) / 2 + 18, (p1[1] + p2[1]) / 2 + 20, "86.6", 19, "blue", True, "l"); f.t((p2[0] + sx) / 2 + 10, (p2[1] + sy) / 2 - 18, "50", 19, "teald", True, "l")
    X = b.cx + 60
    for i, (s, c) in enumerate((("180° − 90° ＝ 90°", "#b24d0c"), ("180° − 120° ＝ 60°", "blue"), ("180° − 150° ＝ 30°", "teald"))): f.t(X, 244 + i * 34, s, 18, c, True, "l", maxw=b.x1 - X - 4)
    F.append(f)


def f09():
    f = Fig("cta09_suichoku", 464, "垂直抗力は、面が物を、面に垂直な向きに押し返す力です。", "水平な床に立つだけなら重さと同じ大きさ、斜面に置いた物では重さより小さくなります。")
    a, b = f.panels(["水平な床に立つ人（60 kg）", "30° の斜面に置いて、止まっている物"], ["n", "t"], [1, 1.75]); fl = 262
    f.hatch(a.x0 + 82, fl + 1, 130); person(f, a.x0 + 82, fl, 146); x, y = a.x0 + 206, 200; f.arrow(x, y, x, y - 92, "teal", 5.2, 15); f.arrow(x, y, x, y + 92, "orange", 5.2, 15); f.circle(x, y, 7, "navy", "white", 1.6)
    f.t(x + 12, y - 62, "垂直抗力", 17.5, "teald", True, "l"); f.t(x + 12, y - 38, "588 N", 17.5, "teald", True, "l"); f.t(x + 12, y + 46, "重さ", 17.5, "#b24d0c", True, "l"); f.t(x + 12, y + 70, "588 N", 17.5, "#b24d0c", True, "l"); f.t(a.cx + 4, 338, "60 × 9.8 ＝ 588 N", 18, "navy", True)
    X0, Y0, run = b.x0 + 34, 330, 300; f.poly([(X0, Y0), (X0 + run, Y0), (X0 + run, Y0 - run * math.tan(math.radians(30)))], "#eef1e8", "navy", 2.4); k = 1.02
    U = lambda s, n: (X0 + s * C_(30) - n * S_(30), Y0 - s * S_(30) - n * C_(30)); s0, bw, bh = 196, 92, 62
    f.poly([U(s0 - bw / 2, 0), U(s0 + bw / 2, 0), U(s0 + bw / 2, bh), U(s0 - bw / 2, bh)], WARM, "navy", 2.4); G = U(s0, bh / 2); Q = U(s0 - bh / 2 * math.tan(math.radians(30)), 0)
    f.arrow(*G, G[0], G[1] + 100 * k, "orange", 5, 14); vec(f, *Q, 120, 86.6025 * k, "teal", 5, 14); R = U(s0 + bw / 2, 0); vec(f, *R, 30, 50 * k, "purple", 5, 14); f.circle(*G, 4.5, "orange", "white", 1.4); f.circle(*Q, 4.5, "red", "white", 1.4); angle(f, X0, Y0, 62, 0, 30, None); f.t(X0 + 84, Y0 - 18, "30°", 18, "red", True)
    f.t(G[0] - 8, 350, "重さ 100 N", 17.5, "#b24d0c", True); f.t(X0 - 14, 152, "垂直抗力", 17.5, "teald", True, "l"); f.t(X0 - 14, 176, "86.6 N", 17.5, "teald", True, "l"); f.t(R[0] + 14, R[1] - 82, "摩擦力 50 N", 17.5, "purple", True)
    k = 1.95; sx, sy = b.x1 - 128, 112; p1 = (sx, sy + 100 * k); p2 = (p1[0] + 50 * k * C_(30), p1[1] - 50 * k * S_(30)); angle(f, sx, sy, 60, -90, -60, None); f.t(sx + 22, sy + 78, "30°", 16.5, "red", True)
    f.arrow(sx, sy, *p1, "orange", 5, 14); f.arrow(*p1, *p2, "purple", 5, 14); f.arrow(*p2, sx, sy, "teal", 5, 14); f.t(sx - 10, sy + 106, "100", 18, "#b24d0c", True, "r"); f.t((p1[0] + p2[0]) / 2 + 8, (p1[1] + p2[1]) / 2 + 20, "50", 18, "purple", True, "l"); f.t((p2[0] + sx) / 2 + 14, (p2[1] + sy) / 2 - 8, "86.6", 18, "teald", True, "l"); f.t(sx + 30, 86, "力の三角形", 17, "navy", True); F.append(f)


def f10():
    f = Fig("cta10_sayou", 456, "つり合いは「1つの物」、作用・反作用は「2つの物の間」を見た2つの力です。", "緑の「机が本を押す力」は両方に出てきます。組になる相手の力が違います。")
    a, b = f.panels(["力のつり合い：本だけを見る", "作用・反作用：本と机の間を見る"], ["t", "n"]); L = 88
    x, yb = a.cx, 206; f.rect(x - 90, yb - 46, 180, 64, "none", "slate", 1.8, rx=14, dash="6 5"); g = book(f, x, yb, 140, 32); f.arrow(x, g, x, g + L + 16, "orange", 5.2, 15); f.arrow(x, yb, x, yb - L - 16, "teal", 5.2, 15); f.circle(x, g, 4.5, "orange", "white", 1.4)
    f.t(x + 14, 124, "机が本を押す力", 18, "teald", True, "l"); f.t(x + 14, 250, "重さ", 18, "#b24d0c", True, "l"); f.t(x + 14, 274, "（地球が本を引く力）", 16, "#b24d0c", False, "l"); f.t(x - 100, yb - 14, "本", 18, "navy", True, "r"); f.t(x, 338, "力を受ける物は1つ（本）", 19, "navy", True)
    x, y1, y2 = b.cx, 178, 222; desk(f, x, y2, 250, 88); book(f, x, y1, 140, 32); f.arrow(x, y1, x, y1 - L - 4, "teal", 5.2, 15); f.arrow(x, y2, x, y2 + L - 4, "blue", 5.2, 15); f.circle(x, y1, 4.5, "teal", "white", 1.4); f.circle(x, y2, 4.5, "blue", "white", 1.4)
    f.t(x + 14, 112, "机が本を押す力", 18, "teald", True, "l"); f.t(x - 14, 262, "本が机を", 18, "blue", True, "r"); f.t(x - 14, 286, "押す力", 18, "blue", True, "r"); f.t(x - 82, y1 - 16, "本", 18, "navy", True, "r"); f.t(x - 137, y2 + 8, "机", 18, "navy", True, "r"); f.t(x + 82, 200, "離して描いています", 15, "slate", a="l"); f.t(x, 338, "力を受ける物は2つ（本と机）", 19, "navy", True); F.append(f)


def f11():
    f = Fig("cta11_tatemono", 446, "梁の反力も、トラスも、柱も、擁壁も、使うのは同じ3つの式です。", "左の梁は、回転のつり合いから右の反力 3 kN、縦のつり合いから左の反力 9 kN です。")
    a, b, c, d = f.panels(["例題3：梁の反力", "トラスの節点", "柱の軸力", "擁壁の転倒"], ["o", "n", "n", "n"], [1.9, 1, 1, 1], size=20); bm = Beam(4, [(0, "pin"), (4, "roller")], [("P", 1, 12, "12 kN")]).solve(); f.beam_load(bm, a.x0 + 42, a.x1 - 42, 162, react="num", dims=[(0, 1, "1 m"), (1, 4, "3 m")], P_len=52, dim_gap=22); f.t(a.cx, 326, "ΣY ＝ 0、ΣM ＝ 0", 16.5, "navy", True)
    x, y = b.cx, 176; [f.line(x, y, x + s * 78, y + 78 * math.tan(math.radians(30)), "#b7c5d3", 11, cap="round") for s in (-1, 1)]; [f.arrow(x + s * 70 * C_(30), y + 70 * S_(30), x + s * 10 * C_(30), y + 10 * S_(30), "purple", 5, 14) for s in (-1, 1)]; f.load(x, y - 4, 60, None); f.node(x, y, 8)
    f.t(x, y - 82, "荷重", 17.5, "#b24d0c", True); f.t(x, y + 68, "斜材が押す力", 17.5, "purple", True); f.t(b.cx, 326, "ΣX ＝ 0、ΣY ＝ 0", 16.5, "navy", True)
    x = c.cx; f.rect(x - 8, 146, 16, 122, STEEL, "navy", 2); [f.rect(x + (8 if s > 0 else -62), 198, 54, 13, STEEL, "navy", 1.8) for s in (-1, 1)]; f.load(x, 142, 38, None); [f.load(x + s * 44, 196, 34, None) for s in (-1, 1)]; f.t(x, 86, "屋根 100", 16.5, "#b24d0c", True); f.t(x - 44, 142, "床 100", 16.5, "#b24d0c", True); f.t(x + 44, 142, "床 100", 16.5, "#b24d0c", True)
    f.arrow(x, 306, x, 272, "teal", 5, 14); f.t(x + 12, 292, "軸力 300", 16.5, "teald", True, "l"); f.t(c.cx, 326, "ΣY ＝ 0（単位 kN）", 16.5, "navy", True)
    x, yt, yb = d.cx - 14, 104, 286; f.rect(x + 7, yt + 8, d.x1 - x - 11, yb - yt - 8, SOIL); f.poly([(x - 7, yt), (x + 7, yt), (x + 7, yb - 14), (x + 58, yb - 14), (x + 58, yb), (x - 44, yb), (x - 44, yb - 14), (x - 7, yb - 14)], CONC, "navy", 2, join="miter"); f.line(x + 7, yt + 8, d.x1 - 4, yt + 8, "slate", 2)
    yp = yb - (yb - yt - 8) / 3; f.arrow(x + 72, yp, x + 11, yp, "red", 5, 14); f.t(x + 46, yp + 21, "土圧", 17, "red", True); f.arrow(x + 32, 134, x + 32, 196, "orange", 5, 14); f.t(x + 40, 150, "重さ", 17, "#b24d0c", True, "l", maxw=42); f.circle(x - 44, yb, 6, "blue", "white", 1.6); f.t(x - 42, yb + 18, "つま先", 16, "blue", True); f.t(d.cx, 326, "ΣM（つま先）", 16.5, "navy", True); F.append(f)


def f12():
    f = Fig("cta12_machigai", 468, "「何にかかる力か」「角度をどこから測るか」を、式を立てる前に決めます。", "作用と反作用は、別々の物にかかるので、1つのつり合いの式には入れません。")
    a, b, c = f.panels(["取り出す物を決めない", "角度の測り方の取り違え", "作用と反作用を打ち消す"], ["r", "r", "r"], size=19)
    x, yt = a.cx, 158; desk(f, x, yt, 190, 52); f.rect(x - 64, yt - 34, 128, 40, "none", "red", 2, rx=12, dash="6 5"); g = book(f, x, yt, 100, 24); f.arrow(x, yt, x, yt - 66, "teal", 4.6, 13); f.arrow(x, g, x, g + 66, "orange", 4.6, 13); f.t(x + 14, yt - 62, "本を線で囲む", 16, "red", True, "l")
    x, y = b.cx - 46, 196; q = (x + 128 * C_(30), y - 128 * S_(30)); f.line(x, y, x + 136, y, "slate", 1.4, "6 5"); f.line(x, y, x, y - 118, "slate", 1.4, "6 5"); f.arrow(x, y, *q, "teal", 5, 14); f.circle(x, y, 5.5, "navy", "white", 1.6); angle(f, x, y, 54, 0, 30, None, "teal", 3); angle(f, x, y, 40, 30, 90, None, "red", 3); f.t(x + 78, y - 17, "30°", 17, "teald", True); f.t(x + 32, y - 50, "60°", 17, "red", True); f.t(q[0] + 12, q[1] - 8, "T", 20, "teald", True); f.t(x - 8, y - 108, "鉛直", 15.5, "slate", a="r"); f.t(x + 132, y + 15, "水平", 15.5, "slate")
    x, fl = c.cx, 204; f.hatch(x, fl + 1, 250); f.rect(x + 6, fl - 74, 82, 73, WARM, "navy", 2.2); hx = x + 4; f.circle(hx - 64, fl - 96, 10, "slate", None); f.line(hx - 58, fl - 78, hx - 48, fl - 42, "slate", 12, cap="round"); f.line(hx - 57, fl - 72, hx, fl - 56, "slate", 6.5, cap="round"); f.line(hx - 48, fl - 42, hx - 34, fl - 4, "slate", 6.5, cap="round"); f.line(hx - 48, fl - 42, hx - 76, fl - 4, "slate", 6.5, cap="round")
    f.arrow(x + 16, fl - 40, x + 74, fl - 40, "orange", 5, 13); f.arrow(x - 72, fl - 58, x - 130, fl - 58, "teal", 5, 13); f.t(x + 48, fl - 90, "箱を押す力", 16.5, "#b24d0c", True); f.t(x - 85, fl - 124, "箱が押し返す力", 16.5, "teald", True)
    for p, ng, ok in ((a, ("本が机を押す力も", "本の式に入れる"), ("本にかかる力だけで", "式を立てる")), (b, ("縦の成分を", "T cos30° とする"), ("水平から 30° なら", "縦は T sin30°")), (c, ("打ち消し合って", "箱は動かない"), ("受ける物が違うので", "打ち消し合わない"))):
        f.rect(p.x0 + 6, 224, p.w - 12, 70, "#fdf1ee"); f.rect(p.x0 + 6, 304, p.w - 12, 70, "#e9f6f2"); f.cross(p.x0 + 34, 259, 9); f.check(p.x0 + 34, 339, 11)
        for i in (0, 1): f.t(p.x0 + 62, 247 + 25 * i, ng[i], 18, "red", True, "l", maxw=p.w - 74); f.t(p.x0 + 62, 327 + 25 * i, ok[i], 18, "teald", True, "l", maxw=p.w - 74)
    F.append(f)


def f13():
    f = Fig("cta13_mondai", 268); f.panels("練習問題：糸の張力を求めよう", ["o"], bottom=268); x, y, h = 250, 170, 92
    f.line(x - 128, y, x + 128, y, "slate", 1.3, "6 5"); xl, xr = strings(f, x, y, 45, 45, h); f.hatch(x, y - h, xr - xl + 60, side="t"); f.line(x, y, x, y + 26, "slate", 3); f.rect(x - 62, y + 26, 124, 46, WARM, "orange", 2.4, rx=4); f.t(x, y + 49, "看板 200 N", 18, "#b24d0c", True); f.circle(x, y, 5.5, "navy", "white", 1.6)
    angle(f, x, y, 44, 0, 45, None); angle(f, x, y, 44, 135, 180, None); [f.t(x + s * 66, y - 20, "45°", 17.5, "red", True) for s in (-1, 1)]; [f.t(x + s * 84, y - 66, "T", 21, "teald", True) for s in (-1, 1)]
    f.t(470, 126, "（1）糸1本の張力 T は何 N？", 20, "navy", True, "l"); f.t(470, 174, "（2）糸を水平から 30° まで寝かせると、", 20, "navy", True, "l", maxw=440); f.t(516, 206, "T は何 N になる？", 20, "navy", True, "l"); F.append(f)


for fn in (f01, f02, f03, f04, f05, f06, f07, f08, f09, f10, f11, f12, f13): fn()
if __name__ == "__main__": sys.exit(1 if render(F, os.path.join(HERE, "fig")) else 0)
