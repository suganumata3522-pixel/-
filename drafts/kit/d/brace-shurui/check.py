# -*- coding: utf-8 -*-
"""鉄骨ブレースの種類 — 数値の照合"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from figs import bframe
n = 0


def ok(name, a, b, tol=1e-9):
    global n; n += 1
    assert abs(a - b) <= tol, (name, a, b); print(f"  {name}: {a:.6g}")


sg = lambda k, m: bframe(k)[1].info[m]["N"][0]
for k, (s1, s2) in {"X": (1, -1), "chev": (1, -1), "V": (-1, 1), "K": (-1, 1), "knee": (1, -1)}.items(): ok(f"図2 {k} の符号", math.copysign(1, sg(k, "b1")), s1); ok(f"図2 {k} の符号2", math.copysign(1, sg(k, "b2")), s2)
ok("図2 片側1本 N=P/cosθ", sg("one", "b1"), 1.25, 1e-3)
mx = lambda q, m: max(abs(float(v)) for v in q.info[m]["M"])
fr, r = bframe("K"); m0 = mx(r, "c1"); fr, r = bframe("K", weak="b1"); m1 = mx(r, "c1"); print(f"  K形の柱の曲げ 座屈前 {m0:.3f} → 圧縮側が効かなくなると {m1:.3f}"); ok("K形は、片方が効かなくなると柱が曲がる", 1 if m1 > 5 * m0 else 0, 1); ok("そのときの曲げ＝P×H÷2", m1, 1.5, .02)
fr, r = bframe("chev"); ok("逆V形 座屈前は梁が曲がらない", mx(r, "g1"), 0, .01); fr, r = bframe("chev", weak="b2"); ok("逆V形 座屈後は梁が曲がる", 1 if mx(r, "g1") > .1 else 0, 1)
fr, r = bframe("knee"); ok("方杖は、初めから柱が大きく曲がる", 1 if mx(r, "c1") > 5 * m0 else 0, 1)
fr, r = bframe("xten", Pv=60); ok("図3・図11 引張の1本", r.info["b1"]["N"][0], 75, .05); ok("図3 もう1本は 0", r.info["b2"]["N"][0], 0, .01); ok("図11 右の柱は圧縮45", r.info["c2"]["N"][0], -45, .05); ok("図11 左の柱は 0", r.info["c1"]["N"][0], 0, .05)
fr, r = bframe("oneR", Pv=-60); ok("図3 左へ押すと、左上がりの1本が引張", r.info["b2"]["N"][0], 75, .05)
# 図4 細長比と座屈荷重
E = 205000; d = 24; i = d / 4; ok("丸鋼 i", i, 6); ok("丸鋼 λ", 5000 / i, 833, .5); I = math.pi * d**4 / 64; ok("丸鋼の座屈荷重 kN", math.pi**2 * E * I / 5000**2 / 1e3, 1.3, .05)
B, t = 100, 4.5; R, q = 2 * t, t


def rr(b, rad, N=200000):
    """角を丸めた正方形の面積と断面二次モーメント（細い帯に分けて足す）"""
    h = b / 2; dy = h / N; A = I = 0
    for k in range(N): y = (k + .5) * dy; w = b if y <= h - rad else b - 2 * rad + 2 * math.sqrt(max(rad**2 - (y - (h - rad))**2, 0)); A += 2 * w * dy; I += 2 * w * dy * y * y
    return A, I


A1, I1 = rr(B, R); A2, I2 = rr(B - 2 * t, q); A, I = A1 - A2, I1 - I2; i = math.sqrt(I / A); ok("角形鋼管 A", A, 1667, 1); ok("角形鋼管 I", I / 1e4, 249, 1); ok("角形鋼管 i", i, 38.7, .05); ok("角形鋼管 λ", 5000 / i, 129, .5); ok("角形鋼管の座屈荷重 kN", math.pi**2 * E * I / 5000**2 / 1e3, 201, 1)
ok("令65条の上限 250 を、丸鋼は超える", 1 if 833 > 250 else 0, 1); ok("角形鋼管は 250 以下", 1 if 129 <= 250 else 0, 1); ok("丸鋼の λ は上限の何倍", 833 / 250, 3.3, .05)
# 図8 たるみ
c = .8; A = math.pi * 24**2 / 4; ok("丸鋼の断面積", A, 452, .5); ok("たるみ5mmで動く量", 5 / c, 6.25); K = E * A / 5000 * c * c / 1e3; d1 = 60 / K; ok("張った場合 mm", d1, 5.05, .01); ok("たるみあり mm", d1 + 6.25, 11.3, .01); ok("図の 約5", round(d1), 5); ok("図の 約11", round(d1 + 6.25), 11); ok("45°で5mmのたるみ", 5 / math.cos(math.pi / 4), 7.1, .05)
# 図10
for th, v in ((30, 1.15), (45, 1.41), (60, 2.0)): ok(f"{th}° N/P", 1 / math.cos(math.radians(th)), v, .0051); ok(f"{th}° 長さ/高さ", 1 / math.sin(math.radians(th)), {30: 2, 45: 1.41, 60: 1.15}[th], .0051)
# 設計例
As = lambda d, p: math.pi / 4 * (d - .9382 * p)**2
for d, p, a in ((20, 2.5, 245), (22, 2.5, 303), (24, 3, 353), (27, 3, 459)): ok(f"M{d} 有効断面積", As(d, p), a, .6)
ok("ブレース長さ", math.hypot(4, 3), 5); ok("軸力", 60 / .8, 75); ok("必要断面積", 75000 / 235, 319.15, .01); ok("M22 の耐力", 303 * 235 / 1e3, 71.2, .01); ok("M24 の耐力", 353 * 235 / 1e3, 82.9, .06); ok("検定比", 75 / 82.9, .90, .006); ok("引き抜き", 60 * 3 / 4, 45)
ok("軸部の降伏×1.2", 1.2 * A * 235 / 1e3, 127.6, .05); ok("ねじ部の破断", 353 * 400 / 1e3, 141.2, .01); ok("軸部の面積を452で", 1.2 * 452 * 235 / 1e3, 127.5, .05); ok("軸部が先に伸びる", 1 if 141.2 >= 127.5 else 0, 1)
# 練習問題
ok("問1 長さ", math.hypot(6, 4.5), 7.5); ok("問1 軸力", 80 * 7.5 / 6, 100); ok("問2 引き抜き", 80 * 4.5 / 6, 60); ok("問3 必要断面積", 100000 / 235, 425.5, .05); ok("M24", 353 * 235 / 1e3, 82.9, .06); ok("M27", 459 * 235 / 1e3, 107.8, .07)
print(f"== 照合 {n}件 すべて一致")
