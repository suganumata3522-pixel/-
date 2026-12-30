# -*- coding: utf-8 -*-
"""曲げモーメントとは — 本文・図に出る数値の照合（手計算の式／骨組解析）"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from mech import Beam, Frame, val
n = 0


def ok(name, a, b, tol=1e-4):
    global n
    n += 1; good = abs(a - b) <= tol * max(1, abs(b)); print(f"{'OK ' if good else '★NG'} {name}: {a:.6g} / {b:.6g}"); assert good, name


SS = lambda L: [(0, "pin"), (L, "roller")]
beam = lambda L, sup, loads: Beam(L, sup, loads).solve()
mx = lambda b: max(abs(v) for v in b.M)

# 部材の中（図3）：b=120, h=240, M=9 kN・m。応力度を細かく分けて合計しても C, j が合うか
b_, h = 120, 240; Z = b_ * h**2 / 6; I = b_ * h**3 / 12; M = 9e6
ok("Z", Z, 1152000); ok("縁の応力度 約7.8", M / Z, 7.8125); ok("丸め 7.8", round(M / Z, 1), 7.8)
N = 20000; dy = (h / 2) / N; ys = [(i + 0.5) * dy for i in range(N)]; C = sum(M * y / I * b_ * dy for y in ys); yc = sum(M * y / I * b_ * dy * y for y in ys) / C
ok("C = 56.25 kN", C / 1000, 56.25); ok("合力の位置 中立軸から80", yc, 80); ok("端から40 = 120/3", h / 2 - yc, 40); ok("j = 2h/3 = 160", 2 * yc, 2 * h / 3); ok("j 160", 240 - 40 - 40, 160)
ok("C = M/j", 9 / 0.16, 56.25); ok("C×j = 9", 56.25 * 0.16, 9); ok("三角形×幅", 7.8125 / 2 * 120 * 120 / 1000, 56.25)
# 例題1（図5・6・8）
e = beam(8, SS(8), [("P", 3, 40)])
ok("R_B", e.react[8][1], 40 * 3 / 8); ok("R_B 15", e.react[8][1], 15); ok("R_A 25", e.react[0][1], 40 - 15); ok("M(3) 左", e.at("M", 3), 25 * 3); ok("M(3)=75", mx(e), 75); ok("M(3) 右", 15 * 5, 75)
ok("M(6) 左", 25 * 6 - 40 * 3, e.at("M", 6)); ok("150-120", 150 - 120, 30); ok("M(6) 右", 15 * 2, 30); ok("Q(6) = -15", e.at("Q", 6), -15); ok("Pab/L", 40 * 3 * 5 / 8, 75); ok("Q(1)", e.at("Q", 1), 25)
ok("Q(6) 左側の上下のつり合い", 40 - 25, abs(e.at("Q", 6))); assert e.at("Q", 1) > 0 > e.at("Q", 6)
ok("高さ2倍で強さ4倍", (b_ * (2 * h)**2 / 6) / Z, 4)
# 単位
ok("1 kN・m = 10^6 N・mm", 1000 * 1000, 1000000); ok("75 kN・m", 75 * 1e6, 75000000); ok("9 kN・m", 9 * 1e6, 9000000)
# 比較（図7・表）
FX, FF = [(0, "fix")], [(0, "fix"), (6, "fix")]; w, P = [("w", 0, 6, 10)], [("P", 3, 60)]
ok("合計60", 10 * 6, 60)
ok("片持ち w", beam(6, FX, w).at("M", 0), -180); ok("wL2/2", 10 * 36 / 2, 180); ok("片持ち先端P = PL", beam(6, FX, [("P", 6, 60)]).at("M", 0), -60 * 6)
ok("片持ち 中央P", beam(6, FX, P).at("M", 0), -60 * 3); ok("片持ちは中央に集めても同じ", beam(6, FX, P).at("M", 0), beam(6, FX, w).at("M", 0))
ok("単純 w", beam(6, SS(6), w).at("M", 3), 45); ok("wL2/8", 10 * 36 / 8, 45); ok("単純 P", beam(6, SS(6), P).at("M", 3), 90); ok("PL/4", 60 * 6 / 4, 90)
f1, f2 = beam(6, FF, w), beam(6, FF, P)
ok("固定 w 端", f1.at("M", 0), -30); ok("固定 w 右端", f1.at("M", 6, "l"), -30); ok("wL2/12", 10 * 36 / 12, 30); ok("固定 w 中央", f1.at("M", 3), 15); ok("wL2/24", 10 * 36 / 24, 15)
ok("固定 P 端", f2.at("M", 0), -45); ok("固定 P 中央", f2.at("M", 3), 45); ok("PL/8", 60 * 6 / 8, 45); ok("片持ちは単純の4倍", 180 / 45, 4); ok("中央集中は2倍", 90 / 45, 2)
# 最大の位置（図8）
c = beam(12, [(0, "pin"), (6, "roller"), (12, "roller")], [("w", 0, 12, 10)]); ok("連続梁 支点が最大", mx(c), abs(c.at("M", 6))); assert c.at("Q", 6, "l") < 0 < c.at("Q", 6, "r") and c.at("M", 6) < 0
assert e.at("Q", 3, "l") > 0 > e.at("Q", 3, "r"); k = beam(4, FX, [("w", 0, 4, 10)]); ok("片持ち 端が最大", mx(k), abs(k.at("M", 0))); assert k.at("M", 0) < 0
# 純曲げ（図9）
j = beam(6, SS(6), [("P", 2, 20), ("P", 4, 20)]); ok("反力 20", j.react[0][1], 20); ok("反力 20", j.react[6][1], 20)
for x in (2.2, 3, 3.9): ok(f"純曲げ M x={x}", j.at("M", x), 40); ok("20x-20(x-2)", 20 * x - 20 * (x - 2), 40); ok(f"純曲げ Q x={x}", j.at("Q", x), 0)
# 柱（図4）：右向きの力で左側が引張
fr = Frame(); fr.node("A", 0, 0).node("B", 0, 3); fr.member("AB", "A", "B").support("A", "fix").nodal("B", fx=10); r = fr.solve(); I_ = r.info["AB"]; mA = val(r, "AB", "M", 0); ok("柱脚 |M|", abs(mA), 30)
# 部材の進む向きは上。M>0 は進む向きの右側（x の＋側）が引張、M<0 は左側が引張
assert mA < 0
# M図の反曲点（図10の継手位置）
x0 = 6 * (0.5 - math.sqrt(3) / 6); ok("M=0 の位置", f1.at("M", x0), 0, 1e-2)
# 地震時：柱と一体の梁に水平力だけがかかると、片方の端は下側が引張（M>0）になり、鉛直荷重で M=0 の位置にも曲げが生じる
g = Frame(); g.node("A", 0, 0).node("B", 0, 3).node("C", 6, 3).node("D", 6, 0); g.member("AB", "A", "B").member("BC", "B", "C").member("DC", "D", "C").support("A", "fix").support("D", "fix").nodal("B", fx=50); gr = g.solve()
m0, m1, mx0 = val(gr, "BC", "M", 0), val(gr, "BC", "M", 6), val(gr, "BC", "M", x0); print("水平力による梁の M:", m0, m1, mx0); assert m0 > 0 > m1 and abs(mx0) > 1
# 間違い（図11）
ok("斜め 5", math.hypot(4, 3), 5); ok("正 40", 10 * 4, 40); ok("誤 50", 10 * 5, 50); ok("まとめすぎ 90", 30 * 3, 90); ok("正しい 45", 30 * 3 - 30 * 1.5, 45)
# 練習問題（図12・13）
a1 = beam(2, FX, [("w", 0, 2, 6)]); ok("問1", a1.at("M", 0), -12); ok("問1 式", 6 * 2 * 1, 12); ok("問1 公式", 6 * 4 / 2, 12)
a2 = beam(4, SS(4), [("P", 1, 10)]); ok("問2 R_A", a2.react[0][1], 7.5); ok("問2 R_B", a2.react[4][1], 10 * 1 / 4); ok("問2 M", a2.at("M", 1), 7.5); ok("問2 右から", 2.5 * 3, 7.5); ok("問2 Pab/L", 10 * 1 * 3 / 4, 7.5)
print(f"== {n}件すべて一致")
