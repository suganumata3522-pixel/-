# -*- coding: utf-8 -*-
"""H鋼の耐荷重の計算 — 数値の照合（早見表は、梁の計算プログラムで1マスずつ確かめる）"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..")); sys.path.insert(0, HERE)
from mech import Beam
import calc as K
n = 0


def ok(name, a, b, tol=1e-9, show=True):
    global n; n += 1
    assert abs(a - b) <= tol, f"不一致 {name}: {a} と {b}"; show and print(f"  一致 {name}: {a:.5g}")


E = 205000.0
def plates(H, B, tw, tf, r=0.0):     # 板3枚＋角の丸みを足し合わせる（calc.py とは別の方法）
    hw = H - 2 * tf; af = (4 - math.pi) * r * r; d = H / 2 - tf - .2234 * r
    I = 2 * (B * tf ** 3 / 12 + B * tf * ((H - tf) / 2) ** 2) + tw * hw ** 3 / 12 + af * d ** 2; return 2 * B * tf + hw * tw + af, I, I / (H / 2), hw * tw
for s in K.SEC: A, I, Z, Aw = plates(*s); k = K.sec(*s); ok(f"I {K.name(s)}", I, k[0], 1, False); ok(f"Z {K.name(s)}", Z, k[1], 1, False); ok(f"Aw {K.name(s)}", Aw, k[2], 1e-6, False); assert k[3] >= A * 7.85e-6 * 9.80665
def state(s, L, loads):              # 梁の計算プログラムで、曲げ・せん断・たわみの余裕を調べる
    _, I, Z, Aw = plates(*s); b = Beam(L, [(0, "pin"), (L, "roller")], loads, EI=E * I / 1e9).solve(); M = float(b.at("M", L / 2)); Q = max(abs(float(v[1])) for v in b.react.values()); v = -min(float(x) for x in b.v) * 1000
    return M * 1e6 / Z / 156, Q * 1e3 / Aw / 90, v / (L * 1000 / 300)
cells = 0
for s in K.SEC:
    g = K.sec(*s)[3]
    for L in K.SPAN:
        for kind, val in (("w", K.dn(K.udl(s, L)[1])), ("P", K.dn(K.mid(s, L)[1]))):
            up = .1 if "." in val else 1.0; v = float(val); ld = lambda q: [("w", 0, L, q + g)] if kind == "w" else [("w", 0, L, g), ("P", L / 2, q)]
            assert max(state(s, L, ld(v))) <= 1 + 1e-4, (s, L, kind, v, state(s, L, ld(v))); assert max(state(s, L, ld(v + up))) > 1 - 1e-4, (s, L, kind, v); cells += 1
n += cells; print(f"  早見表 {cells}マス：表の値では3つとも満足し、ひと目盛り増やすと超える")
S = (200, 100, 5.5, 8); _, I, Z, Aw = plates(*S)
ok("例 I", I, 17610000, 1000); ok("例 Z", Z, 176100, 50); ok("例 M", 156 * Z / 1e6, 27.47, .005); ok("例 曲げ w", 8 * 27.47 / 16, 13.7, .05); ok("例 Q", 90 * 184 * 5.5 / 1e3, 91.1, .05); ok("例 せん断 w", 2 * 91.08 / 4, 45.5, .05); ok("例 たわみ w", 384 * E * 17610000 / (5 * 4000 ** 3 * 300), 14.4, .05)
ok("例 自重", K.sec(*S)[3], .2, .02); ok("例 のせられる重さ", K.udl(S, 4)[1], 13.5, .05); ok("例 合計 kN", 13.5 * 4, 54); ok("例 トン", 54 / 9.80665, 5.5, .05); ok("真ん中 kN", K.mid(S, 4)[1], 27, .06); ok("真ん中 トン", 27 / 9.80665, 2.7, .06); ok("半分", 27 / 54, .5)
v0, v1 = K.udl(S, 4)[1], K.udl(S, 4, True)[1]; ok("寝かせたとき kN/m", v1, .88, .01); ok("寝かせた比", v0 / v1, 15, .4); Zy = 2 * 8 * 100 ** 3 / 12 / 50; ok("弱軸 Z の比", Z / K.sec(*S)[5], 7, .5); ok("弱軸 I の比", I / K.sec(*S)[4], 13, .3)
ok("切り替わる長さ m", 384 * E * I / (5 * 300 * 8 * 156 * Z) / 1000, 4.2, .05); ok("2 m→4 m", K.udl(S, 2)[1] / K.udl(S, 4)[1], 4, .1); ok("4 m→8 m", K.udl(S, 4)[1] / K.udl(S, 8)[1], 8, .6)
w8 = (200, 200, 8, 12); ok("幅広を寝かせた比", K.udl(w8, 4)[1] / K.udl(w8, 4, True)[1], 3, .1); ok("真ん中 2 m→4 m の比", K.mid(S, 4)[1] / K.mid(S, 2)[1], .494, .002); ok("真ん中 4 m→8 m の比", K.mid(S, 8)[1] / K.mid(S, 4)[1], .295, .003)
for s in K.SEC:                      # 長さ2倍：1 m あたりは約4分の1以下（せん断で決まる 2 m の2つを除く）、1点は約半分以下
    for L in (2, 3, 4):
        w, net = K.udl(s, L); r = K.udl(s, 2 * L)[1] / net; shear = w[1] == min(w); assert shear or r <= .252, (s, L, r); assert not shear or .25 < r < .34; assert K.mid(s, 2 * L)[1] / K.mid(s, L)[1] <= .5, (s, L); n += 2
    for L in K.SPAN:                 # 1点にすると、曲げで決まる梁は半分、たわみで決まる梁は約6割
        (w, a), (p, b) = K.udl(s, L), K.mid(s, L); q = b / (a * L); n += 1
        if w[2] == min(w) and p[2] == min(p): assert .6 <= q <= .67, (s, L, q)
        elif w[0] == min(w) and p[0] == min(p): assert abs(q - .5) < .001, (s, L, q)
        else: assert .5 <= q <= .67, (s, L, q)
print("  長さ2倍・1点にしたときの比：全サイズで確認")
T = lambda s: K.mid(s, 4)[1]
for a, b in (((100, 100, 6, 8), S), ((125, 125, 6.5, 9), (250, 125, 6, 9)), ((150, 150, 7, 10), (300, 150, 6.5, 9)), ((200, 200, 8, 12), (400, 200, 8, 13))): assert b[0] == 2 * a[0] and a[1] == b[1] and T(b) / T(a) >= 2; w = plates(*b, 8)[0] / plates(*a, 8)[0]; assert 1.15 <= w <= 1.35; n += 2; print(f"  幅 {a[1]}: 重さ {T(b) / T(a):.1f} 倍、鋼材の重さ {w:.2f} 倍")
# 断面の値：角の丸みで、公開記事の値と製品の値の両方を再現できるか
for r_, t in ((8, 1810), (11, 1840)): ok(f"H-200×100 I（丸み {r_} mm）cm⁴", plates(*S, r_)[1] / 1e4, t, 5)
ok("H-400×200 Z（丸み 16 mm）cm³", plates(400, 200, 8, 13, 16)[2] / 1e3, 1190, 5); ok("丸みを省いた差 H-400 ％", (1 - plates(400, 200, 8, 13)[2] / 1190e3) * 100, 3.5, .2); ok("丸みを省いた差 H-200 ％", (1 - Z / 184e3) * 100, 4.3, .2)
# 横座屈：4 m 押さえなし（公開記事と同じ式と、学会規準の式）
fb1 = 89000 / (4000 * 200 / (100 * 8)); G_, h0 = 79000.0, 192.0; Iy = K.sec(*S)[4]; J = (2 * 100 * 8 ** 3 + 184 * 5.5 ** 3) / 3; Iw = Iy * h0 ** 2 / 4; Me = math.pi / 4000 * math.sqrt(E * Iy * G_ * J + (math.pi * E / 4000) ** 2 * Iy * Iw); lb = math.sqrt(235 * Z / Me); e, pl = 1 / math.sqrt(.6), .3; nu = 1.5 + 2 / 3 * (lb / e) ** 2; fb2 = (1 - .4 * (lb - pl) / (e - pl)) * 235 / nu
ok("横座屈 式1 N/mm²", fb1, 89, .01); ok("横座屈 式2 N/mm²", fb2, 73, 1.5); assert .45 <= fb2 / 156 <= fb1 / 156 <= .58; print(f"  156 に対して {fb2 / 156:.2f}〜{fb1 / 156:.2f}")
ok("問1 kN/m", K.udl((300, 150, 6.5, 9), 5)[1], 22.7, .05); ok("問1 合計 トン", 22.7 * 5 / 9.80665, 11.5, .1); ok("問2 kN", K.mid((300, 150, 6.5, 9), 5)[1], 56.7, .1); ok("問2 トン", 56.7 / 9.80665, 5.7, .1); ok("問3 2トン kN", 2 * 9.80665, 20, .4)
assert K.mid((100, 100, 6, 8), 3)[1] < 20 < K.mid((125, 125, 6.5, 9), 3)[1]; n += 1
ok("片持ちは4倍（全体）", (1 / 2) / (1 / 8), 4); ok("片持ちは4倍（先端1点）", 1 / (1 / 4), 4)
print(f"== 照合 {n}件 すべて一致")
