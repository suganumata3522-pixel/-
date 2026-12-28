# -*- coding: utf-8 -*-
"""崩壊荷重 — 本文・図に出る数値の照合（仮想仕事の式／つり合い／塑性ヒンジを1つずつ入れる増分計算／形を仮定しない極限解析）"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from mech import Beam, val
from figs import SIM, FP, FF, FW, QZ, PFIX, PPIN, PCMB, over, Pu
n = 0


def ok(name, a, b, tol=1e-4):
    global n
    n += 1; good = abs(a - b) <= tol * max(1, abs(b)); print(f"{'OK ' if good else '★NG'} {name}: {float(a):.6g} / {float(b):.6g}"); assert good, name


def mx(r): return max(abs(v) for I in r.info.values() for v in I["M"])
def nh(s): return sum(len(h) for _, h in s[0])


Mp, L, h = 120, 6, 4
# 例題1・2（図5〜7）：仮想仕事 Pu×θL/2 ＝ Mp×回転角の合計
for nm, s, k, c, v, cnt in (("単純梁", SIM, 2, 4, 80, 1), ("一端固定", FP, 3, 6, 120, 2), ("両端固定", FF, 4, 8, 160, 3)):
    ok(nm + " 仮想仕事", Mp * k / (L / 2), v); ok(nm + " 公式", c * Mp / L, v); ok(nm + " 増分計算", Pu(s), v, 1e-3); ok(nm + " ヒンジ数", nh(s), cnt); ok(nm + " どこもMp以下", mx(s[1]), Mp, 1e-3)
    ends = {4: 0, 6: Mp / 2, 8: Mp}[c]; ok(nm + " M図のつり合い PL/4", v * L / 4, Mp + ends)
ok("一端固定は単純梁の1.5倍", 120 / 80, 1.5); ok("両端固定は単純梁の2倍", 160 / 80, 2)
e = Beam(6, [(0, "fix"), (6, "fix")], [("P", 3, 160)]).solve(); ok("両端固定・集中 弾性の端 PL/8", abs(e.at("M", 0)), 160 * 6 / 8); ok("同じく中央 PL/8", e.at("M", 3), 160 * 6 / 8); ok("端と中央が同時に120", 160 * 6 / 8, 120)
# 等分布（図8）
w = Beam(6, [(0, "fix"), (6, "fix")], [("w", 0, 6, 40)]).solve()
ok("w1=12Mp/L2", 12 * Mp / L**2, 40); ok("w1 増分計算", FW[0][0][0], 40, 1e-3); ok("端 120", abs(w.at("M", 0)), 120); ok("端 wL2/12", 40 * 36 / 12, 120); ok("中央 60", w.at("M", 3), 60); ok("中央 wL2/24", 40 * 36 / 24, 60)
ok("残り 60", 120 - 60, 60); ok("増やせる荷重 60×8/36", 60 * 8 / 36, 40 / 3); ok("約13.3", round(60 * 8 / 36, 1), 13.3)
ok("wu=16Mp/L2", 16 * Mp / L**2, 53.3333); ok("wu 足し算", 40 + 40 / 3, 16 * Mp / L**2); ok("wu 増分計算", FW[0][1][0], 53.3333, 1e-3); ok("1.33倍", round(16 / 12, 2), 1.33)
ok("仕事の面積 L×(θL/2)÷2", 6 * 3 / 2, 6**2 / 4); ok("wu 仕事", Mp * 4 / 9, 16 * Mp / L**2); ok("wu 静的 wL2/8=2Mp", (160 / 3) * 36 / 8, 2 * Mp); ok("中央 崩壊時", val(FW[1], "AE", "M", 3, "l"), 120, 1e-3)
el = Beam(6, [(0, "fix"), (6, "fix")], [("w", 0, 6, 40)]).solve(); sp = Beam(6, [(0, "pin"), (6, "roller")], [("w", 0, 6, 40 / 3)]).solve()
d1, d2 = max(map(abs, el.v)), max(map(abs, sp.v)); ok("たわみの増分の比 20/12", d2 / d1, 20 / 12, 1e-3)
# 門形（図9・10）
ok("固定 4Mp/h", 4 * Mp / h, 120); ok("固定 増分計算", Pu(PFIX), 120, 1e-3); ok("固定 4か所", nh(PFIX), 4); ok("固定 Mp以下", mx(PFIX[1]), 120, 1e-3)
ok("ピン 2Mp/h", 2 * Mp / h, 60); ok("ピン 増分計算", Pu(PPIN), 60, 1e-3); ok("ピン 2か所", nh(PPIN), 2); ok("ピン Mp以下", mx(PPIN[1]), 120, 1e-3)
ok("柱のQ 固定", (120 + 120) / 4, 60); ok("2本", 60 * 2, 120); ok("柱のQ ピン", 120 / 4, 30); ok("2本 ピン", 30 * 2, 60)
for m in ("AC", "DB"): ok("柱の上下 " + m, abs(val(PFIX[1], m, "M", 0)), 120, 1e-3); ok("柱の上下 " + m, abs(val(PFIX[1], m, "M", 4, "l")), 120, 1e-3)
# 組合せ（図11・12）
ok("① 480/3", 4 * Mp / 3, 160); ok("② 480/4", 4 * Mp / 4, 120); ok("③ 720/7", 6 * Mp / (h + L / 2), 720 / 7); ok("約102.9", round(720 / 7, 1), 102.9); ok("③ 増分計算", Pu(PCMB), 720 / 7, 1e-3); ok("③ 4か所", nh(PCMB), 4); ok("③ Mp以下", mx(PCMB[1]), 120, 1e-3)
r = PCMB[1]; Mc = abs(val(r, "AC", "M", 4, "l")); ok("左上 51.4", round(Mc, 1), 51.4); ok("左上 層のつり合い", 720 / 7 * 4 - 3 * 120, Mc, 1e-3); ok("中央 120", val(r, "CE", "M", 3, "l"), 120, 1e-3); ok("中央 つり合い", (Mc - 120) / 2 + 720 / 7 * 6 / 4, 120, 1e-3)
q = over(); ok("②のまま 中央 180", val(q, "CE", "M", 3, "l"), 120 * 6 / 4); ok("左右の平均 0", (120 - 120) / 2, 0); ok("②のまま 最大 180", mx(q), 180, 1e-3)
ok("柱の曲げの和 411.4", round(720 / 7 * 4, 1), 411.4); ok("411.4-360", round(411.4 - 360, 1), 51.4); ok("平均 34.3", round((120 - Mc) / 2, 1), 34.3); ok("PL/4 154.3", round(720 / 7 * 6 / 4, 1), 154.3); ok("差し引き 120", 154.3 - 34.3, 120)
ok("間違い例 θなら 2Mp/L", Mp * 1 / (L / 2), 2 * Mp / L); ok("間違い例 4θなら 8Mp/L", Mp * 4 / (L / 2), 8 * Mp / L); ok("端＋中央 240", 160 * 6 / 4, 240)
ok("両端固定 中央＝PL/4−両端の平均", 160 * 6 / 4 - (120 + 120) / 2, 120); ok("間違い例 両端固定を2θなら 4Mp/L", Mp * 2 / (L / 2), 4 * Mp / L); ok("正しい値の半分", (4 * Mp / L) / (8 * Mp / L), 0.5)
# 一端固定・他端ピンの等分布：ピンから x（スパン比）にヒンジ → w ＝ 2(1+x)/(x(1−x))・Mp/L^2。中央なら12、最小は x＝√2−1 で約11.66
wx = lambda x: 2 * (1 + x) / (x * (1 - x)); wm, xm = min((wx(i / 10000), i / 10000) for i in range(1, 10000))
ok("他端ピン・等分布 中央なら12", wx(0.5), 12); ok("最小 約11.66", round(wm, 2), 11.66); ok("ヒンジは中央よりピン側", xm, 2**0.5 - 1, 1e-3); ok("最小の理論値 6+4√2", wm, 6 + 4 * 2**0.5)
# 形を仮定しない極限解析：つり合いと |M|≦Mp を満たす荷重の最大値。最大値は、5か所の M のうち4か所が上下限にある組（頂点）に必ず現れるので総当たりする
import itertools, numpy as np
def limit(H, V, base):
    # M の向き：A,C,D,B は右へ倒れるとき＋、E は下側引張が＋。 Hhλ＝A＋C＋D＋B、VLλ/4＝E−(C−D)/2
    cap = dict(A=base, C=Mp, E=Mp, D=Mp, B=base); eq1, eq2 = dict(A=1, C=1, E=0, D=1, B=1), dict(A=0, C=-.5, E=1, D=.5, B=0); best = 0
    for free in cap:
        fx = [k for k in cap if k != free]
        for sg in itertools.product((1, -1), repeat=4):
            m = {k: g * cap[k] for k, g in zip(fx, sg)}; K = np.array([[H * h, -eq1[free]], [V * L / 4, -eq2[free]]], float)
            if abs(np.linalg.det(K)) < 1e-9: continue
            lam, x = np.linalg.solve(K, [sum(eq1[k] * v for k, v in m.items()), sum(eq2[k] * v for k, v in m.items())])
            if abs(x) <= cap[free] + 1e-9: best = max(best, lam)
    return best


ok("極限解析 横だけ・固定", limit(1, 0, Mp), 120); ok("極限解析 横だけ・ピン", limit(1, 0, 0), 60); ok("極限解析 縦だけ", limit(0, 1, Mp), 160); ok("極限解析 横と縦", limit(1, 1, Mp), 720 / 7)
# 実務の図13：左は2層ぶん、右は1層ぶんで同じ水平移動
ok("右の回転角は2倍", (1 / 1) / (1 / 2), 2); ok("左のヒンジ", 4 + 2, 6); ok("右のヒンジ", 2 * 2, 4)
# 練習問題（図15・16）
ok("練習 16Mp/L2", 16 * 200 / 64, 50); ok("練習 増分計算", Pu(QZ), 50, 1e-3); ok("面積 8×4÷2", 8 * 4 / 2, 16); ok("ヒンジの仕事", 200 * 4, 800); ok("800/16", 800 / 16, 50); ok("Mp以下", mx(QZ[1]), 200, 1e-3); ok("検算 wL2/8", 50 * 64 / 8, 400); ok("200+200", 200 + 200, 400)
print(f"== 照合 {n}件 すべて一致")
