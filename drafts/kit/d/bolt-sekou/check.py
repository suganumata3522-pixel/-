# -*- coding: utf-8 -*-
"""高力ボルトの締付け — 本文・図に出る数値の照合"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); n = 0


def ok(name, a, b, tol=1e-9):
    global n
    n += 1; good = abs(a - b) <= tol * max(1, abs(b)); print(f"{'OK ' if good else '★NG'} {name}: {a:.6g} / {b:.6g}"); assert good, name


# 仮ボルト：1/3以上かつ2本以上（併用継手などは 1/2以上かつ2本以上）
kari = lambda m, k=3: max(2, -(-m // k))
for m, v in ((8, 3), (4, 2), (12, 4)): ok(f"{m}本の群", kari(m), v); assert v / m >= 1 / 3 and v >= 2; assert v == 2 or (v - 1) / m < 1 / 3; n += 2
ok("8/3", round(8 / 3, 2), 2.67); ok("4/3", round(4 / 3, 2), 1.33); ok("混用 8本 1/2", kari(8, 2), 4)
# トルク T = k d N
k, d, N = 0.13, 20, 182; ok("途中 20×182", d * N, 3640); T = k * d * N; ok("T（mm×kN＝N・m）", T, 473.2); ok("T（SI）", k * 0.020 * 182000, 473.2); ok("約473", round(T), 473); ok("48kg相当", round(T / 9.80665), 48); ok("mm×kN", 0.001 * 1000, 1)
ok("一次締め 150N・m、0.5mの柄", 150 / 0.5, 300); ok("本締めは一次締めの約3倍", round(T / 150, 1), 3.2)
ok("一次締めでの張力の目安の割合", round(150 / T, 2), 0.32)
# ナット回転法
ok("下限", 120 - 30, 90); ok("上限", 120 + 30, 150); assert not 90 <= 85 <= 150; assert not 90 <= 60 <= 150; assert not 90 <= 170 <= 150; assert 90 <= 120 <= 150; n += 4; ok("1/3 回転", 120 / 360, 1 / 3)
ok("M20 並目 2.5mm の 1/3 回転で進む量", round(2.5 / 3, 2), 0.83)
# M12：規定値 60°、許される幅は 0〜＋30°（仕様書 7.4.8(1)(イ)(a)②）
ok("M12 下限", 60 + 0, 60); ok("M12 上限", 60 + 30, 90); ok("長さの上限 5d（M20）", 5 * 20, 100); ok("トルクの許容 ±10% の幅（k=0.13 の例 473.2 の下限）", round(T * 0.9, 1), 425.9)
# 一次締めと標準ボルト張力（M12 の行を追加）
for d_, t_, n_ in ((12, 50, 62.6), (16, 100, 117), (20, 150, 182), (22, 150, 226), (24, 200, 262)): assert 0.2 < t_ / (0.13 * d_ * n_) < 0.6, d_; n += 1      # 一次締めは本締めのトルクより十分小さい
# トルシア形の回転量：群の平均 ±30°。図9は平均110°の例
ok("平均の例の下限", 110 - 30, 80); ok("上限", 110 + 30, 140)
# 傾き 1/20 の角度
ok("1/20 は約2.9度", round(math.degrees(math.atan(1 / 20)), 1), 2.9)
# 図のマーク：回転の向き（時計回り）と角度
import figs
for a, (ex, ey) in ((0, (0, -1)), (90, (1, 0)), (120, (math.sin(math.radians(120)), 0.5)), (150, (0.5, math.cos(math.radians(30))))): q = figs.pt(0, 0, 1, a); ok(f"マーク {a}° x", q[0], ex); ok(f"マーク {a}° y", q[1], ey)
src = open(os.path.join(HERE, "figs.py"), encoding="utf-8").read()
for w in ("0.13×20×182=473.2", "約 473 N・m", "90〜150°", "2.67", "1.33", "約 48 kg", "nut=85", "1〜6 山", "0.45 以上", "1 mm を超えたら", "傾き 1/20 以上"): assert w in src, w; n += 1
if os.path.exists(os.path.join(HERE, "doc.py")):
    doc = open(os.path.join(HERE, "doc.py"), encoding="utf-8").read()
    for w in ('["M12（JIS形）", "約 50 N・m", "62.6 kN"]', "60° から 60 ＋ 30 ＝ 90° まで", "M12 は 0〜＋30°", "M12 は 60〜90度", "20 × 5 ＝ 100 mm", "±10 %", "ピンテールが切れた後の追締めができない", "建入れ直し"): assert w in doc, w; n += 1
    assert "要確認1" not in doc and "採用する仕様書で確かめてください" not in doc and "どちらも、規定値の ±30度" not in doc; n += 1
    for w in ('["M16", "約 100 N・m", "117 kN"]', '["M20", "約 150 N・m", "182 kN"]', '["M22", "約 150 N・m", "226 kN"]', '["M24", "約 200 N・m", "262 kN"]'): assert w in doc, w; n += 1
print(f"== 照合 {n}件 すべて一致")
