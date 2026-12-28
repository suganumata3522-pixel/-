# -*- coding: utf-8 -*-
"""ねじり — 本文と図に出る数値の照合"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np
from mech import Beam
n = 0
def ok(name, a, b, tol=1e-6):
    global n; n += 1
    assert abs(a - b) <= tol * max(1, abs(b)), (name, a, b)
    print(f"  OK  {name}: {a:.6g} ≒ {b:.6g}")

# ---- 例題1（庇を受ける梁） ----
q, a, L = 6.0, 1.5, 6.0
xs = (np.arange(3000) + .5) * a / 3000
ok("庇の合力 kN/m", q * a, 9); ok("うで m", a / 2, .75)
ok("t = 合力×うで", q * a * a / 2, 6.75); ok("t（細かく切って合計）", float(np.sum(q * xs) * a / 3000), 6.75, 1e-5)
t = 6.75
ok("全長の合計", t * L, 40.5); ok("端の T", t * L / 2, 20.25)
# 一様断面・両端でねじれを止めた梁: GJ θ''=-t を差分で解く（J に依存しない）
N = 600; h = L / N; A = np.diag([-2.] * (N - 1)) + np.diag([1.] * (N - 2), 1) + np.diag([1.] * (N - 2), -1)
th = np.r_[0, np.linalg.solve(A, -t * h * h * np.ones(N - 1)), 0]; T = np.diff(th) / h
ok("端の T（微分方程式）", T[0] + t * h / 2, 20.25, 1e-4); ok("右端", T[-1] - t * h / 2, -20.25, 1e-4)
ok("中央の T", (T[N // 2 - 1] + T[N // 2]) / 2, 0, 1e-6); ok("中央で切った左半分", 20.25 - t * 3, 0); ok("端から1m", 20.25 - t * 1, 13.5)
b = Beam(L, [(0, "pin"), (L, "roller")], [("w", 0, L, t)]).solve()   # 図は、この Q と同じ式で描く
ok("図に使う直線 左", b.at("Q", 0), 20.25); ok("図に使う直線 右", b.at("Q", L, "l"), -20.25)

# ---- 閉断面と開断面 ----
s, tt = 200., 10.; Am, per = s * s, 4 * s
ok("囲む面積 mm2", Am, 40000); ok("周長 mm", per, 800)
Jc = 4 * Am ** 2 * tt / per; Jo = per * tt ** 3 / 3
ok("閉断面 J mm4", Jc, 8e7); ok("8000 cm4", Jc / 1e4, 8000); ok("開断面 J 約26.7 cm4", Jo / 1e4, 26.7, 2e-3); ok("比 300", Jc / Jo, 300)
ok("一般式 3(A/t)^2×4/周長^2 ", 12 * Am ** 2 / (per ** 2 * tt ** 2), 300)
# 別解: プラントルの応力関数を差分で解く（穴の中は φ 一定 = 1/G を大きくする）
def Jnum(slit, hh=1.25):
    """共役勾配法で解く。穴の全マスは1つの未知数にまとめる（切れ目があれば φ=0）"""
    n_ = int(210 / hh); c = (np.arange(n_) + .5) * hh - 105; X, Y = np.meshgrid(c, c, indexing="ij")
    hole = (abs(X) < 95) & (abs(Y) < 95); cut = (abs(X) < .7) & (Y < -95); idx = np.arange(n_ * n_).reshape(n_, n_) + 1; idx[hole] = n_ * n_ + 1
    if slit: idx[hole | cut] = 0
    P = np.pad(idx, 1); e = np.r_[np.c_[P[1:, 1:-1].ravel(), P[:-1, 1:-1].ravel()], np.c_[P[1:-1, 1:].ravel(), P[1:-1, :-1].ravel()]]; e = e[e[:, 0] != e[:, 1]]
    w = np.where(((e == 0) | (e == n_ * n_ + 1)).any(1), 2., 1.); m = n_ * n_ + 2; rhs = np.bincount(idx.ravel(), minlength=m) * 2 * hh * hh; rhs[0] = 0
    dg = np.bincount(e[:, 0], w, m) + np.bincount(e[:, 1], w, m); dg[dg == 0] = 1
    def Ax(x): d = w * (x[e[:, 0]] - x[e[:, 1]]); y = np.bincount(e[:, 0], d, m) - np.bincount(e[:, 1], d, m); y[0] = 0; return y
    x = np.zeros(m); r = rhs.copy(); z = r / dg; p = z.copy(); rz = r @ z
    for _ in range(6000):
        Ap = Ax(p); al = rz / (p @ Ap); x += al * p; r -= al * Ap
        if np.linalg.norm(r) < 1e-9 * np.linalg.norm(rhs): break
        z = r / dg; q2 = r @ z; p = z + q2 / rz * p; rz = q2
    return 2 * x[idx].sum() * hh * hh
jc, jo = Jnum(0), Jnum(1); print(f"      数値解 閉 {jc / 1e4:.0f} cm4 / 開 {jo / 1e4:.1f} cm4 / 比 {jc / jo:.0f}")
ok("閉断面（数値解と3%以内）", jc, Jc, .03); ok("開断面（数値解と6%以内）", jo, Jo, .06)
Tn = 20.25e6
ok("閉 τ=T/(2At) 約25", Tn / (2 * Am * tt), 25.3, 2e-3); ok("閉 せん断流の合計（4辺×100mm）", 4 * (Tn / (2 * Am * tt)) * tt * s * 100, Tn)
ok("開 τ=T t/J 約760", Tn * tt / Jo, 760, 2e-3); ok("応力度の比 30", (Tn * tt / Jo) / (Tn / (2 * Am * tt)), 30)

# ---- 丸棒 ----
import sympy as sp
r, R = sp.symbols("r R", positive=True); J = sp.integrate(2 * sp.pi * r * r ** 2, (r, 0, R))
assert sp.simplify(J - sp.pi * (2 * R) ** 4 / 32) == 0; Ts = sp.symbols("T"); assert sp.simplify(sp.integrate(Ts * r / J * r * 2 * sp.pi * r, (r, 0, R)) - Ts) == 0; n += 2
print("  OK  丸棒 J=πd^4/32、τ=Tr/J を集めると T に戻る")

# ---- RC のらせん: 主引張の向きとひび割れの向き ----
# x右 y上 z手前。右端の面に x 正方向の T。前面は下向き、背面は上向きのせん断。
for face, txy, want in (("前面", -1, +1), ("背面", +1, -1)):
    w, v = np.linalg.eigh(np.array([[0, txy], [txy, 0]], float)); c = v[:, 0]   # 主圧縮の向き＝ひび割れの向き
    ok(face + "のひび割れの傾き(前から見て)", c[1] / c[0], want)

# ---- 練習問題 ----
ok("T", 40 * .3, 12); p = Beam(6, [(0, "pin"), (6, "roller")], [("P", 3, 12)]).solve()
ok("左右の端", p.at("Q", 1), 6); ok("右", p.at("Q", 5), -6); ok("合計", 6 + 6, 12); ok("反対側にも同じ荷重", 40 * .3 - 40 * .3, 0); ok("鉛直荷重の合計", 40 + 40, 80)
# 中央でないとき（端から2m）: 近い側 T b/L
ok("近い側", 12 * 4 / 6, 8); ok("遠い側", 12 * 2 / 6, 4); p2 = Beam(6, [(0, "pin"), (6, "roller")], [("P", 2, 12)]).solve(); ok("近い側（別計算）", p2.at("Q", 1), 8)

# ---- 本文の補足 ----
bv = Beam(6, [(0, "pin"), (6, "roller")], [("w", 0, 6, 9)]).solve()
ok("例題1 端のせん断力", bv.at("Q", 0), 27); ok("公式 9×6÷2", 9 * 6 / 2, 27)
ok("板1枚の力 係数", 10 * 200, 2000); ok("4枚×うで100 係数", 4 * 2000 * 100, 800000); ok("閉 τ 約25.3", 20.25e6 / 800000, 25.3, 1e-3)
ok("266667 mm4", 800 * 10 ** 3 / 3, 266667, 1e-5); ok("80000000 mm4", 4 * 40000 ** 2 * 10 / 800, 80000000)

# ---- 折れ曲がった梁（図3③）: P×a は梁1本のねじりではない ----
# 両端固定・等脚のL形梁を格子の剛性法で解く（角の未知量: たわみ w、回転 θx、θy）
def Lbeam(k, l=4., P=1.):
    EI, GJ = 1., k; K = np.zeros((3, 3))
    for cx, cy in ((1, 0), (0, 1)):            # 柱から角への向き
        kb = EI * np.array([[12 / l ** 3, -6 / l ** 2], [-6 / l ** 2, 4 / l]]); B = np.array([[1, 0, 0], [0, cy, -cx]]); K += B.T @ kb @ B   # 傾き dw/ds ＝ θx cy − θy cx
        t_ = np.array([0, cx, cy]); K += GJ / l * np.outer(t_, t_)
    u = np.linalg.solve(K, [P, 0, 0]); T1 = GJ / l * u[1]; Mf = EI * (6 / l ** 2 * u[0] - 2 / l * (-u[2])); a_ = l / 2 ** .5
    ok(f"付け根の合計＝P×a（GJ/EI={k}）", 2 * (abs(Mf) + abs(T1)) / 2 ** .5, P * a_); return abs(T1) / (P * a_)
for k in (.1, .5, 1.): ok(f"梁1本のねじり÷(P×a)（GJ/EI={k}）", Lbeam(k), 2 ** .5 / 4 * k / (1 + k))
assert Lbeam(.1) < .04 and Lbeam(1.) < .18

# ---- 小梁の向き（図13②）: 外周梁に載る荷重は w L^2 の 1/3 → 1/6（0にはならない） ----
ok("変更前", 2 * (1 / 3) * (1 / 2), 1 / 3); ok("変更後", (1 / 3) / 2 * 1, 1 / 6)

# ---- 変形適合（図12 の M図） ----
for m0 in (20, 4):
    bb = Beam(6, [(0, "pin"), (6, "roller")], [("w", 0, 6, 10), ("M", 0, m0), ("M", 6, -m0)]).solve(); ok(f"端 {m0}", bb.at("M", 0), -m0); ok(" 中央", bb.at("M", 3), 45 - m0)
print("照合", n, "件すべて一致")
