# -*- coding: utf-8 -*-
"""鉄骨の部材名称 — 数値の照合（図・本文とは別に計算する）"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from mech import Beam
n = 0


def ok(name, a, b, tol=1e-9):
    global n; n += 1
    assert abs(a - b) <= tol, f"不一致 {name}: {a} と {b}"; print(f"  一致 {name}: {a:.5g}")


# 令86条：積雪1 cm ごとに 1 m² につき 20 N 以上
snow = 30 * 20 / 1000; ok("積雪 30 cm の重さ kN/m²", snow, .6); w = .2 + snow; ok("屋根の重さと雪 kN/m²", w, .8)
ok("母屋1本が大梁に渡す範囲 m²", 1.5 * 6, 9); p = 1.5 * 6 * w; ok("母屋から大梁へ（中ほど）kN", p, 7.2); ok("母屋から大梁へ（両端）kN", p / 2, 3.6)
m = int(12 / 1.5) + 1; ok("母屋の列の数", m, 9); ok("中ほどの数", m - 2, 7); tot = (m - 2) * p + 2 * p / 2; ok("大梁1本の合計 kN", tot, 57.6); ok("面積で数えた合計 kN", w * 6 * 12, 57.6)
b = Beam(12, [(0, "pin"), (12, "roller")], [("P", 1.5 * i, p if 0 < i < 8 else p / 2, "") for i in range(9)]).solve()
ra = [float(v[1]) for v in b.react.values()]
ok("柱1本 kN（梁の計算）", max(ra), 28.8, 1e-6); ok("両端の柱が等しい", ra[0], ra[1], 1e-6); ok("柱1本 kN（半分）", tot / 2, 28.8)
# 練習問題
ok("問2 大梁 kN", 1.0 * 5 * 10, 50); ok("問2 柱 kN", 50 / 2, 25)
print(f"== 照合 {n}件 すべて一致")
