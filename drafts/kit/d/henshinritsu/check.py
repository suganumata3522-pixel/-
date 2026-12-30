# -*- coding: utf-8 -*-
"""偏心率 — 本文・図に出る数値の照合。
公式（重み付き平均・距離の2乗の和）とは別に、剛床の3自由度モデル（X・Y の動きと回転）を行列で解いて確かめる。"""
import sys, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import figs
n = 0


def ok(name, a, b, tol=1e-6):
    global n
    n += 1; good = abs(a - b) <= tol * max(1e-9, abs(b)) + 1e-9; print(f"{'OK ' if good else '★NG'} {name}: {a:.6g} / {b:.6g}"); assert good, name


class Slab:
    """剛床。壁は床の1点につながったばね。未知数は原点の動き ux, uy〔mm〕と、時計回りの回転 t〔mm/m〕。
    点 (x, y) の動きは (ux + t*y, uy - t*x)。重み付き平均の公式は使わない。"""
    def __init__(self, wx, wy):
        self.wx, self.wy = wx, wy; K = np.zeros((3, 3))
        for y, k in wx: b = np.array([1, 0, y]); K += k * np.outer(b, b)
        for x, k in wy: b = np.array([0, 1, -x]); K += k * np.outer(b, b)
        self.K = K

    def push(self, fx=0.0, fy=0.0, at=(0, 0), T=0.0): return np.linalg.solve(self.K, np.array([fx, fy, fx * at[1] - fy * at[0] + T]))

    def centre(self):
        """押しても回らない点を探す（回転が、押す位置の1次式になることを使う）"""
        r0, r1 = self.push(fx=1, at=(0, 0))[2], self.push(fx=1, at=(0, 1))[2]; ys = -r0 / (r1 - r0); q0, q1 = self.push(fy=1, at=(0, 0))[2], self.push(fy=1, at=(1, 0))[2]; return -q0 / (q1 - q0), ys

    def KR(self): return 1.0 / self.push(T=1.0)[2]      # 純粋にねじったときの、モーメント ÷ 回転


def full(name, case, ys, e, KR, r, R, dr=2, dR=2):
    wx, wy, gx, gy = case; m = Slab(wx, wy); xs_, ys_ = m.centre(); Kx = sum(k for _, k in wx); KR_ = m.KR(); r_ = math.sqrt(KR_ / Kx); e_ = gy - ys_; c = figs.calc(*case)
    ok(f"{name} 剛心 y", ys_, ys); ok(f"{name} e", e_, e); ok(f"{name} ねじり剛性", KR_, KR); ok(f"{name} 弾力半径", round(r_, dr), r); ok(f"{name} 偏心率", round(e_ / r_, dR), R)
    for a, b in ((c["ys"], ys_), (c["xs"], xs_), (c["KR"], KR_), (c["rx"], r_), (c["Rx"], e_ / r_)): ok(f"{name} 公式＝行列", a, b)
    return m, e_, r_


# 例題（図4〜図9）
m, e, r = full("例題", figs.BASE, 2.0, 2.0, 1920, 6.93, 0.29); xs, ys = m.centre(); ok("例題 剛心 x", xs, 6.0); ok("Y方向のずれ 0", 6 - xs, 0)
ok("剛心の式", (30 * 0 + 10 * 8) / 40, 2.0); ok("てんびん 30×2＝10×6", 30 * 2, 10 * 6); ok("80/40", 80 / 40, 2.0); ok("240/40", (20 * 0 + 20 * 12) / 40, 6.0)
ok("120+360+720+720", 30 * 2**2 + 10 * 6**2 + 20 * 6**2 + 20 * 6**2, 1920); ok("30×2²", 30 * 4, 120); ok("10×6²", 10 * 36, 360); ok("20×6²", 20 * 36, 720); ok("√48", 1920 / 40, 48); ok("√48=6.928", round(math.sqrt(48), 3), 6.928)
ok("丸めた値で割っても同じ", round(2.0 / 6.93, 2), 0.29); ok("詳しい値 0.289", round(e / r, 3), 0.289)
# 弾力半径の意味（図8）: 硬さ20ずつを剛心から±6.93mに置いた平面は、X方向の硬さ40・ねじり剛性1920
eq = Slab([(-r, 20), (r, 20)], [(0, 1e-9)]); ok("置き直した平面のねじり剛性", eq.KR(), 1920, 1e-6); ok("置き直した平面の硬さ", 1 / eq.push(fx=1, at=(0, 0))[0], 40); ok("40×6.93²≒1920", round(40 * 6.93**2, -1), 1920)
# 例題に 400 kN をかけたときの動き（図1・本文）
u = m.push(fx=400, at=(6, 4)); top, bot, cen = u[0] + u[2] * 8, u[0], u[0] + u[2] * 2; ok("剛心の動き 10 mm", cen, 10); ok("上の辺 12.5 mm", top, 12.5); ok("下の辺 約9.2 mm", round(bot, 1), 9.2); ok("上は剛心の1.25倍", top / cen, 1.25)
ok("壁の力の合計＝400", 30 * bot + 10 * top, 400); ok("左右の壁の動き 2.5 mm", abs(u[1] - u[2] * 0 - (u[1] - u[2] * 12)) / 2, 2.5); assert u[2] > 0 and top > bot      # 時計回り・弱い側（上）が大きく動く
v = Slab(*figs.EVEN[:2]).push(fx=400, at=(6, 4)); ok("ずれなしは回らない", v[2], 0); ok("ずれなしは全部 10 mm", v[0], 10); n += 1
# つり合い（重心の力と壁の力）: 剛心まわりのモーメント 400×2.0 ＝ 壁のモーメントの合計
ok("400×2＝800", 10 * top * 6 - 30 * bot * 2 + 2 * 20 * 2.5 * 6, 800)
ok("800÷1920", round(800 / 1920, 2), 0.42); ok("6 m で 2.5 mm", 800 / 1920 * 6, 2.5); ok("2 m で 約0.8 mm", round(800 / 1920 * 2, 1), 0.8); ok("25%大きい", (12.5 - 10) / 10, 0.25)
# 店舗（図2）: ガラスの側が大きく動く
g = Slab(*figs.SHOP[:2]); w = g.push(fx=480, at=(6, 4)); assert w[0] + 8 * w[2] > 1.9 * w[0] > 0; n += 1; print("店舗 ガラス側/奥 =", round((w[0] + 8 * w[2]) / w[0], 2), " 剛心 y =", round(g.centre()[1], 2))
# 下げる方法（図10・図11）
full("方法1", figs.FIX1, 3.2, 0.8, 2208, 6.65, 0.12); full("内側", figs.INNER, 2.0, 2.0, 840, 4.58, 0.44); ok("方法1 剛心の式", (30 * 0 + 20 * 8) / 50, 3.2); ok("方法1 ねじり剛性の内訳", 30 * 3.2**2 + 20 * 4.8**2 + 720 + 720, 2208); ok("307.2", 30 * 3.2**2, 307.2); ok("460.8", 20 * 4.8**2, 460.8)
ok("内側 20×3²", 20 * 3**2, 180); ok("内側の合計", 120 + 360 + 180 + 180, 840); z = Slab([(0, 30), (8, 30)], figs.BASE[1]); ok("両側30なら剛心は中央", z.centre()[1], 4.0)
assert 0.8 / math.sqrt(2208 / 50) < 0.15 < 2 / math.sqrt(48); n += 1; ok("丸め 0.8/6.65", round(0.8 / 6.65, 2), 0.12); ok("丸め 2.0/4.58", round(2 / 4.58, 2), 0.44)
# 0.15以下になる境目より余裕があるか：上の壁を K にしたときの偏心率（15 では超え、20 では下回る）
for K, less in ((15, False), (20, True)): c = figs.calc([(0, 30), (8, K)], figs.BASE[1], 6, 4); print("上の壁", K, "→", round(c["Rx"], 3)); assert (c["Rx"] <= 0.15) == less; n += 1
# 間違い（図12）
ok("直角の壁を忘れる 480", 30 * 4 + 10 * 36, 480); ok("その弾力半径 3.46", round(math.sqrt(480 / 40), 2), 3.46); ok("その偏心率 0.58", round(2 / math.sqrt(12), 2), 0.58); ok("長さで平均 4.0", (6 * 0 + 6 * 8) / 12, 4.0)
# 練習問題（図13）
full("練習", figs.QUIZ, 2.0, 3.0, 2050, 6.40, 0.47); ok("練習 100/50", (40 * 0 + 10 * 10) / 50, 2.0); ok("練習 内訳", 40 * 2**2 + 10 * 8**2 + 25 * 5**2 + 25 * 5**2, 2050); ok("160", 40 * 4, 160); ok("640", 10 * 64, 640); ok("625", 25 * 25, 625); ok("41", 2050 / 50, 41); ok("丸め 3.0/6.40", round(3 / 6.40, 2), 0.47)
print(f"== 照合 {n}件 すべて一致")
