# -*- coding: utf-8 -*-
"""構造物のモデル化 — 図と本文に出る数値の照合"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from mech import Beam, Frame, val
import numpy as np
n = 0


def ok(name, a, b, tol=1e-3):
    global n; n += 1; assert abs(a - b) <= tol * max(1, abs(b)), (name, a, b); print(f"  OK  {name:<44}{a:>10.4g} = {b:g}")


SS = lambda L: [(0, "pin"), (L, "roller")]
FF = lambda L: [(0, "fix"), (L, "fix")]
print("[寸法] 芯々6.0m・柱幅0.6m・梁芯3.5m・梁せい0.6m")
ok("内法スパン", 6.0 - 0.6, 5.4); ok("内法高さ", 3.5 - 0.6, 2.9); ok("内法で計算した M の比", 5.4 ** 2 / 6.0 ** 2, 0.81)
ok("同（ソルバー）", Beam(5.4, SS(5.4), [("w", 0, 5.4, 15)]).solve().at("M", 2.7) / Beam(6, SS(6), [("w", 0, 6, 15)]).solve().at("M", 3), 0.81)

print("[床→梁] 5kN/m2・間隔3m・スパン6m")
strip = Beam(3, SS(3), [("w", 0, 3, 5)]).solve()                      # 床を1m幅で切り出した板（5kN/m）
ok("1m幅の床の端の反力", strip.react[3][1], 7.5); ok("両側の合計 kN/m", 2 * strip.react[3][1], 15); ok("負担幅の式", 5 * 3, 15)
ok("合計の荷重 線荷重", 15 * 6, 90); ok("合計の荷重 面積から", 5 * 3 * 6, 90)
s = Beam(6, SS(6), [("w", 0, 6, 15)]).solve(); f = Beam(6, FF(6), [("w", 0, 6, 15)]).solve()
ok("単純梁 中央 M", s.at("M", 3), 67.5); ok(" 公式 wL2/8", 15 * 36 / 8, 67.5); ok(" 反力", s.react[0][1], 45); ok(" 端 M", s.at("M", 0), 0)
ok("両端固定 端 M", abs(f.at("M", 0)), 45); ok(" 公式 wL2/12", 15 * 36 / 12, 45); ok(" 中央 M", f.at("M", 3), 22.5); ok(" 公式 wL2/24", 15 * 36 / 24, 22.5); ok("端は上側引張（負）", f.at("M", 0), -45)
ok("端＋中央＝単純梁", 45 + 22.5, 67.5); ok("たわみの比 1/5", min(f.v) / min(s.v), 0.2); ok(" 係数の比", (1 / 384) / (5 / 384), 0.2); ok("最大どうしの比 2/3", 45 / 67.5, 2 / 3)

print("[45度線] 3m×6m・5kN/m2")
pk = 5 * 1.5; ok("頂点の荷重（片側）", pk, 7.5)
t = Beam(3, SS(3), [("tri", 0, 1.5, 0, pk), ("tri", 1.5, 3, pk, 0)]).solve(); d = Beam(6, SS(6), [("tri", 0, 1.5, 0, pk), ("w", 1.5, 4.5, pk), ("tri", 4.5, 6, pk, 0)]).solve()
At, Ad = 3 * 1.5 / 2, (6 + 3) / 2 * 1.5; ok("三角形の面積", At, 2.25); ok("台形の面積", Ad, 6.75); ok("面積の合計", 2 * At + 2 * Ad, 18); ok("床の面積", 3 * 6, 18)
ok("三角形の合計荷重", t.react[0][1] + t.react[3][1], 5 * At); ok("台形の合計荷重", d.react[0][1] + d.react[6][1], 5 * Ad)
d2 = Beam(6, SS(6), [("tri", 0, 1.5, 0, 15), ("w", 1.5, 4.5, 15), ("tri", 4.5, 6, 15, 0)]).solve()
ok("両側から台形で受ける M", d2.at("M", 3), 61.875); ok(" 公式 w(3L2-4a2)/24", 15 * (3 * 36 - 4 * 1.5 ** 2) / 24, 61.875); ok(" 表示 約61.9", round(61.875 + 1e-9, 1), 61.9)

print("[小梁→大梁] 二重計上")
one = Beam(6, SS(6), [("P", 3, 45)]).solve(); two = Beam(6, SS(6), [("P", 3, 45), ("w", 0, 6, 15)]).solve(); assert two.at("M", 3) > one.at("M", 3); n += 1
ok("負担幅を全幅にすると2倍", 5 * (3 + 3), 2 * 15)

print("[剛接合とピン接合の門形] 図の変形の性質")
for hinge in (False, True):
    fr = Frame().node("A", 0, 0).node("C", 0, 3.5).node("D", 6, 3.5).node("B", 6, 0).member("AC", "A", "C").member("CD", "C", "D", hinge_i=hinge, hinge_j=hinge).member("DB", "D", "B").support("A", "fix").support("B", "fix").udl("CD", 15); r = fr.solve()
    if hinge: ok("ピン：梁端 M", val(r, "CD", "M", 0), 0, 1e-6); ok("ピン：柱の M", max(abs(v) for v in r.info["AC"]["M"]), 0, 1e-4); ok("ピン：中央 M", val(r, "CD", "M", 3), 67.5)
    else:
        assert -45 < val(r, "CD", "M", 0) < -1; n += 1; ok("剛：柱頭と梁端の回転角が同じ", val(r, "AC", "th", 3.5, "l"), val(r, "CD", "th", 0), 1e-6)

print("[練習問題] 6kN/m2・間隔2.5m・スパン8m")
q = Beam(8, SS(8), [("w", 0, 8, 6 * 2.5)]).solve(); ok("w", 6 * 2.5, 15); ok("反力", q.react[0][1], 60); ok("Q 右端", q.at("Q", 8, "l"), -60); ok("M 中央", q.at("M", 4), 120); ok(" 公式", 15 * 64 / 8, 120)
ok("別の切り方 60×4−(15×4)×2", 60 * 4 - 15 * 4 * 2, 120); ok("最大位置", q.peak()[0][1], 4); ok("合計", 6 * 2.5 * 8, 120)
q2 = Beam(7.6, SS(7.6), [("w", 0, 7.6, 15)]).solve(); ok("内法7.6mで計算", q2.at("M", 3.8), 108.3); ok(" 公式", 15 * 7.6 ** 2 / 8, 108.3); ok("7.6の2乗", 7.6 ** 2, 57.76); ok(" 比", 108.3 / 120, 0.9025); ok("差", 120 - 108.3, 11.7)
print("[本文の追加分]")
ok("梁1mが受け持つ床の面積", 3 * 1, 3); ok("内法の2乗", 5.4 ** 2, 29.16); ok("等分布とみなすと約9%大きい", 67.5 / 61.875, 1.0909, 1e-4); ok("台形の平らな部分", 6 - 2 * 1.5, 3)
jo = Beam(6, SS(6), [("w", 0, 6, 15)]).solve(); ok("小梁から大梁へ渡る力", jo.react[6][1], 45); ok("大梁 M（小梁の力だけ）", one.at("M", 3), 67.5); ok(" 公式 PL/4", 45 * 6 / 4, 67.5); ok("大梁 M（二重に数えた場合）", two.at("M", 3), 135); ok(" 比", two.at("M", 3) / one.at("M", 3), 2)
ok("固定端 wL2/12 の途中式", 15 * 36, 540); ok("練習 15×64", 15 * 64, 960)
c3 = Beam(6, [(0, "pin"), (3, "roller"), (6, "roller")], [("w", 0, 6, 5)]).solve(); ok("床が2スパン連続：中央の梁の受け持ち", c3.react[3][1], 18.75); ok(" 半分ずつの15に対する比", c3.react[3][1] / 15, 1.25)
pp = Frame().node("A", 0, 0).node("B", 6, 0).member("AB", "A", "B").support("A", "pin").support("B", "pin").udl("AB", 15).solve(); ok("両端ピンでも M は同じ", val(pp, "AB", "M", 3), 67.5); ok("両端ピン：軸力 0", max(abs(v) for v in pp.info["AB"]["N"]), 0, 1e-6)
ok("床15kN/m による大梁 M", 15 * 36 / 8, 67.5); ok("二重の合計", 45 * 6 / 4 + 15 * 36 / 8, 135)
print(f"== {n}件すべて一致")
