# -*- coding: utf-8 -*-
"""せん断応力度 — 本文と図に出る数値・公式をすべて照合する。
基本は「公式 τ＝QS/(Ib)」と「曲げ応力度の差を数値積分して、切り口の面積で割る」の2通りで確かめる。"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np, sympy as sp
from mech import Beam
n = 0


def ok(name, a, b, tol=1e-6):
    global n; n += 1
    good = abs(a - b) <= tol * max(1, abs(b)); print(("  OK  " if good else " ★NG ") + f"{name}: {a:.6g} / {b:.6g}"); assert good, name


def rd(name, a, s):
    """表示の丸め（文字列 s のけた数で四捨五入して一致するか）"""
    d = len(s.split(".")[1]) if "." in s else 0; ok(f"{name} の表示 {s}", round(a, d), float(s), 1e-9)


def slicing(width, H, Q, y, dx=1.0, m=200001):
    """公式を使わない確かめ。長さ dx の区間で M が Q·dx だけ増えるときの Δσ を、高さ y より上で積分し、切り口の面積 b(y)·dx で割る"""
    z = np.linspace(-H / 2, H / 2, m); w = width(z); I = np.trapezoid(w * z ** 2, z); ds = Q * dx * z / I; k = z >= y
    F = np.trapezoid((ds * w)[k], z[k]); return F / (float(width(np.array([y]))[0]) * dx), F


print("[1] 長方形の公式（文字式）")
b, h, Q, y, r = sp.symbols("b h Q y r", positive=True); I = b * h ** 3 / 12; S0 = sp.integrate(b * sp.Symbol("z"), (sp.Symbol("z"), 0, h / 2)); z = sp.Symbol("z")
assert sp.simplify(S0 - b * h ** 2 / 8) == 0 and sp.simplify(S0 - (b * h / 2) * (h / 4)) == 0
assert sp.simplify(Q * S0 / (I * b) - sp.Rational(3, 2) * Q / (b * h)) == 0
Sy = sp.integrate(b * z, (z, y, h / 2)); tau = Q * Sy / (I * b)
assert sp.simplify(tau - sp.Rational(3, 2) * Q / (b * h) * (1 - (2 * y / h) ** 2)) == 0      # 放物線
assert sp.simplify(sp.integrate(tau * b, (y, -h / 2, h / 2)) - Q) == 0 and tau.subs(y, h / 2) == 0      # 合計は Q、端は 0
assert sp.integrate(b * z, (z, -h / 2, h / 2)) == 0                                             # 断面全体の S は 0
print("  OK  S=bh²/8、τmax=1.5Q/A、分布は放物線、合計=Q、端=0、全断面の S=0")
print("[2] 円形 4/3")
Sc = sp.integrate(2 * sp.sqrt(r ** 2 - z ** 2) * z, (z, 0, r)); assert sp.simplify(Q * Sc / (sp.pi * r ** 4 / 4 * 2 * r) - sp.Rational(4, 3) * Q / (sp.pi * r ** 2)) == 0
Sr = sp.simplify(sp.integrate(2 * sp.sqrt(r ** 2 - z ** 2) * z, (z, y, r))); v = float((Q * Sr / (sp.pi * r ** 4 / 4 * 2 * sp.sqrt(r ** 2 - y ** 2))).subs({Q: 1, r: 2.0, y: 0.7})); ok("円の分布 4/3(1-(y/r)²)", v, 4 / 3 / (math.pi * 4) * (1 - 0.35 ** 2))

print("[3] 切り出しの図（120×300、Q=24kN、長さ100mm）")
B, H, q = 120, 300, 24e3; A = B * H; I_ = B * H ** 3 / 12; Z = B * H ** 2 / 6; dM = q * 100
ok("ΔM kN・m", dM / 1e6, 2.4); ok("Z mm3", Z, 1.8e6); ok("I mm4", I_, 2.7e8); rd("端の Δσ", dM / Z, "1.33")
ok("上半分 平均Δσ", dM / Z / 2, 2 / 3); ok("上半分の差 N", dM / Z / 2 * B * 150, 12000); ok("切り口の面積", B * 100, 12000); ok("τ 中央", 12000 / 12000, 1.0)
wr = lambda zz: np.full_like(zz, B, dtype=float)
for yy, F, t in ((150, 0, 0), (75, 9000, 0.75), (0, 12000, 1.0), (-75, 9000, 0.75)):
    s, f = slicing(wr, H, q, yy, 100); ok(f"切る高さ y={yy} 差の力", f, F, 1e-3); ok("   τ", s, t, 1e-3); ok("   公式", q * (B / 2 * (H ** 2 / 4 - yy ** 2)) / (I_ * B), t)
ok("1/4: 平均Δσ×面積", (dM / Z + dM / Z / 2) / 2 * B * 75, 9000); ok("3/4: 圧縮側12 − 引張側3", 12000 - dM / Z / 2 / 2 * B * 75, 9000)

print("[4] 例題1（スパン4m・12kN/m、120×300）")
bm = Beam(4, [(0, "pin"), (4, "roller")], [("w", 0, 4, 12)]).solve(); ok("Q", bm.at("Q", 0), 24); ok("反力", bm.react[0.0][1], 24); ok("M", bm.at("M", 2), 24); ok("wL²/8", 12 * 16 / 8, 24)
rd("平均", q / A, "0.67"); ok("最大", 1.5 * q / A, 1.0); ok("S", B * H ** 2 / 8, 1.35e6); ok("QS/(Ib)", q * 1.35e6 / (I_ * B), 1.0); ok("Ib", I_ * B, 3.24e10); ok("QS", q * 1.35e6, 3.24e10)
rd("σ 中央", bm.at("M", 2) * 1e6 / Z, "13.3"); ok("支点で M=0", bm.at("M", 0), 0); ok("中央で Q=0", bm.at("Q", 2), 0)

print("[5] 例題2（H-300×150×6.5×9、Q=60kN）")
Hh, Bh, tw, tf, qh = 300, 150, 6.5, 9, 60e3; hw = Hh - 2 * tf; ok("内法", hw, 282); Ih = (Bh * Hh ** 3 - (Bh - tw) * hw ** 3) / 12; rd("I cm4", Ih / 1e4, "6933"); ok("I 別計算", Ih, tw * hw ** 3 / 12 + 2 * (Bh * tf ** 3 / 12 + Bh * tf * 145.5 ** 2))
Sf = Bh * tf * 145.5; Sw = tw * 141 * 70.5; Sm = Sf + Sw; ok("S フランジ", Sf, 196425); ok("S ウェブ", Sw, 64613.25); ok("S 合計", Sm, 261038.25); assert round(Sm, -3) == 261000
tm = qh * Sm / (Ih * tw); rd("τmax", tm, "34.8"); tw_top = qh * Sf / (Ih * tw); rd("ウェブ上端", tw_top, "26.2"); tfl = qh * Sf / (Ih * Bh); rd("フランジ下端", tfl, "1.1")
rd("丸めた値での τmax", 60000 * 261000 / (6933e4 * 6.5), "34.8")
wh = lambda zz: np.where(np.abs(zz) > 141, float(Bh), tw); s, _ = slicing(wh, 300, qh, 0.0); ok("τmax 数値積分", s, tm, 2e-3)
web = tw * (tw_top + 2 / 3 * (tm - tw_top)) * hw; rd("ウェブの分担 %", web / qh * 100, "97"); ap = qh / (tw * hw); rd("略算", ap, "32.7"); ok("ウェブ断面積", tw * hw, 1833); rd("公式/略算 差%", (tm / ap - 1) * 100, "6"); assert abs(Bh / tw - 23) < 0.1; ok("幅が変わる比=τの比", tw_top / tfl, Bh / tw)
Ah = 2 * Bh * tf + tw * hw; ok("A", Ah, 4533); rd("Q/A", qh / Ah, "13.2"); rd("最大/平均", tm / (qh / Ah), "2.6"); rd("b にフランジ幅を入れた誤り", qh * Sm / (Ih * Bh), "1.5"); rd("せい全体で割る略算(h-web)", qh / (300 * tw), "30.8")

print("[6] 重ね梁と一体梁")
i1 = 120 * 300 ** 3 / 12; ok("I 比", (120 * 600 ** 3 / 12) / i1, 8); ok("4倍", 8 / 2, 4); ok("端のσ 重ね/一体", (0.5 / (120 * 300 ** 2 / 6)) / (1 / (120 * 600 ** 2 / 6)), 2)
d1 = Beam(4, [(0, "pin"), (4, "roller")], [("P", 2, 10)], EI=2).solve(); d2 = Beam(4, [(0, "pin"), (4, "roller")], [("P", 2, 10)], EI=8).solve(); ok("たわみ 1/4", min(d2.v) / min(d1.v), 0.25)
ok("板3枚 I 比（図3）", 27 / 3, 9)

print("[7] 矢印の向き（共役せん断・斜めひび割れ）")
# 左半分（Q>0）: 左の面 上向き、右の面 下向き → y上向き座標で τxy=−1。主引張の向きと、ひび割れ（直角）の向き
w, V = np.linalg.eigh(np.array([[0, -1.0], [-1.0, 0]])); t = V[:, 1]; ang = math.degrees(math.atan2(t[1], t[0])) % 180; ok("主引張の角度", ang, 135); ok("ひび割れの角度（右上がり）", (ang + 90) % 180, 45)
# 右の面(+x)の力 = σ・n = (0,−1) 下向き、下の面(−y)の力 = (＋1,0) 右向き、上の面(+y) = (−1,0) 左向き
T = np.array([[0, -1.0], [-1.0, 0]]); assert (T @ [1, 0])[1] < 0 and (T @ [0, -1])[0] > 0 and (T @ [0, 1])[0] < 0; ok("モーメントのつり合い", 2 * 0.5 * 1 - 2 * 0.5 * 1, 0)
# 切り出した上半分：圧縮力は左の面で右向き C、右の面で左向き C+ΔC → 下の面は右向き ΔC
ok("上半分の水平のつり合い", 1.0 - (1.0 + 0.4) + 0.4, 0)

print("[8] 練習問題（200×400、Q=80kN）")
A3 = 200 * 400; I3 = 200 * 400 ** 3 / 12; ok("平均", 80e3 / A3, 1.0); ok("最大", 1.5 * 80e3 / A3, 1.5); ok("QS/(Ib)", 80e3 * (200 * 400 ** 2 / 8) / (I3 * 200), 1.5)
S3 = 200 * 100 * 150; ok("S(中立軸から100mm)", S3, 3.0e6); rd("I ×10^9", I3 / 1e9, "1.067"); ok("τ(100mm)", 80e3 * S3 / (I3 * 200), 1.125); s, _ = slicing(lambda zz: np.full_like(zz, 200.0), 400, 80e3, 100); ok("  数値積分", s, 1.125, 1e-3); rd("  丸めた I でも", 80e3 * 3e6 / (1.067e9 * 200), "1.1")
ok("分布の式でも", 1.5 * (1 - (2 * 100 / 400) ** 2), 1.125)
print("[9] 本文だけに出る途中の数値")
ok("ΔM N・mm", 24e3 * 100, 2400000); ok("Δσ×面積/2", 0.5 * 2400000 / 1800000 * 18000, 12000); ok("上半分の面積", 120 * 150, 18000); ok("1/4の平均Δσ", (4 / 3 + 2 / 3) / 2, 1.0); ok("引張側の差 N", 9000 / 3, 3000); ok("引張側の平均Δσ", (2 / 3) / 2, 1 / 3)
ok("荷重の合計", 12 * 4, 48); ok("例題1 I", 120 * 300 ** 3 / 12, 270000000); ok("空きの幅", 150 - 6.5, 143.5); ok("I 引き算", 150 * 300 ** 3 / 12 - 143.5 * 282 ** 3 / 12, Ih); rd("I/1e4 mm4", Ih / 1e4, "6933")
ok("フランジ面積", 150 * 9, 1350); ok("距離", 150 - 4.5, 145.5); ok("ウェブ上半分", 6.5 * 141, 916.5); rd("ウェブ S 百mm3", Sw / 100, "646"); rd("4/3", 4 / 3, "1.33"); rd("幅の比", 150 / 6.5, "23"); ok("せい全体のAw", 300 * 6.5, 1950)
ok("練習 A", A3, 80000); ok("練習 外側", 200 * 100, 20000); ok("練習 距離", 100 + 100 / 2, 150)
s, f = slicing(wr, H, q, -150, 100); assert abs(f) < 1; print("  OK  下の端まで切ると差は 0")
rd("フランジ側（本文の値で）", 60000 * 196425 / (69330000 * 150), "1.1"); rd("ウェブ側（本文の値で）", 60000 * 196425 / (69330000 * 6.5), "26.2")
print("[10] 略算と最大値の差、最大の位置が中立軸からずれる断面")
rd("内法の略算は最大値より何%小さいか", (1 - ap / tm) * 100, "6"); rd("せい全体の略算は何%小さいか", (1 - qh / (300 * tw) / tm) * 100, "11")
# 三角形（底辺1・高さ1、頂点から t）：平均に対する倍率。中立軸は t=2/3
t_ = sp.Symbol("t", positive=True); k_ = sp.simplify(sp.integrate(z * (sp.Rational(2, 3) - z), (z, 0, t_)) / (sp.Rational(1, 36) * t_) * sp.Rational(1, 2)); tm_ = sp.solve(sp.diff(k_, t_), t_)[0]
ok("三角形の最大の位置（頂点から）", float(tm_), 0.5); ok("  その倍率", float(k_.subs(t_, tm_)), 1.5); ok("  中立軸での倍率", float(k_.subs(t_, sp.Rational(2, 3))), 4 / 3)
wx = lambda zz: np.where(np.abs(zz) < 30, 300.0, 60.0); s0, _ = slicing(wx, 300, 1.0, 0.0); s1, _ = slicing(wx, 300, 1.0, 30.001); assert s1 > s0; print("  OK  十字形では中立軸の外側で最大になりうる", s1 / s0)
ok("途中に荷重がなければ ΔM=QΔx", Beam(4, [(0, "pin"), (4, "roller")], [("P", 2, 48)]).solve().at("M", 0.35) - 24 * 0.25, 2.4)
print(f"== {n}件すべて一致")
