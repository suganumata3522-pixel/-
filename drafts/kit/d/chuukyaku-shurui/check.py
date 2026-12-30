# -*- coding: utf-8 -*-
"""柱脚の種類 — 本文・図に出る数値の照合"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from mech import Frame, val
n = 0


def ok(name, a, b, tol=1e-6):
    global n
    n += 1; good = abs(a - b) <= tol * max(1e-9, abs(b)) + 1e-9; print(f"{'OK ' if good else '★NG'} {name}: {a:.6g} / {b:.6g}"); assert good, name


# 計算例（図8）: 300mm角
B = 300
ok("根巻き 2.5B", B * 2.5, 750); ok("埋込み 2B", B * 2, 600); ok("かぶり＋柱幅＋かぶり", B + B + B, 900); ok("別の書き方 3B", 3 * B, 900)
d = 19; ok("D19 根巻き部分 25d", 25 * d, 475); ok("D19 基礎 40d", 40 * d, 760); assert 475 < 750, "定着475は根巻き高さ750に収まる"
# 深さの違い: 根巻き・埋込みの倍率の差
ok("2.5/2", 2.5 / 2, 1.25)
# 練習問題（図13）: 250mm角
ok("250 根巻き", 250 * 2.5, 625); ok("250 埋込み", 250 * 2, 500)
# 間違えやすい点（図12）: 見付け幅 300 と 150 のH形鋼
ok("大きいほう", max(300, 150) * 2.5, 750); ok("小さいほう（誤り）", min(300, 150) * 2.5, 375); ok("半分", 375 / 750, 0.5)
# アンカーボルト（表の例）: d=24
ok("20d", 20 * 24, 480); ok("1.3d", 1.3 * 24, 31.2); ok("d+5", 24 + 5, 29)
# 門形ラーメン（図9）: 剛性マトリクス法と、公式・つり合いの2通り
import figs
P, h, L = 60, 4, 6; k = (1 / L) / (1 / h); ok("剛比 k", k, 2 / 3)
rp = figs.portal("pin").solve(); rf = figs.portal("fix").solve()
for nm, r in (("ピン", rp), ("固定", rf)):
    ok(nm + " 水平反力A 30", abs(r.react["A"][0]), 30, 1e-4); ok(nm + " 水平反力D 30", abs(r.react["D"][0]), 30, 1e-4)
Mt = lambda r: (abs(val(r, "AB", "M", 4 - 1e-9)), abs(val(r, "BC", "M", 0)), abs(val(r, "BC", "M", 6)), abs(val(r, "CD", "M", 0)))
for v in Mt(rp): ok("ピンの柱頭 120", v, 120, 1e-4)
ok("ピンの柱頭 30×4", 30 * 4, 120); ok("ピンの柱脚 0", round(val(rp, "AB", "M", 0), 6), 0); assert abs(val(rp, "AB", "M", 0)) < 1e-6
for v in Mt(rf): ok("固定の柱頭 48", v, 48, 2e-4)
for m, x in (("AB", 0), ("CD", 4)): ok("固定の柱脚 72", abs(val(rf, m, "M", x)), 72, 2e-4)
ok("公式 柱頭", P * h / 2 * 3 * k / (6 * k + 1), 48); ok("公式 柱脚", P * h / 2 * (3 * k + 1) / (6 * k + 1), 72); ok("柱1本のつり合い 48+72=30×4", 48 + 72, 30 * 4)
assert val(rf, "AB", "M", 0) * val(rf, "AB", "M", 4 - 1e-9) < 0; n += 1      # 柱の途中で曲げの向きが逆になる
up, uf = rp.info["BC"]["ux"][0], rf.info["BC"]["ux"][0]; print("横に動く量 ピン/固定", up / uf); assert up > 2 * uf > 0; n += 1
# 図5: 同じ曲げなら、力の組の距離が2倍で力は半分（浅い 76px・深い 152px、矢印 84・42px）
ok("距離の比", (152 / 2) / (76 / 2), 2); ok("力の比", 42 / 84, 0.5)
# 図3: 軸力なしのとき M=T*j（柱脚のつり合い。T下向き・C上向き）
T, j = 100.0, 0.4; ok("T*j", T * j / 2 + T * j / 2, T * j)
print(f"== 照合 {n}件 すべて一致")
