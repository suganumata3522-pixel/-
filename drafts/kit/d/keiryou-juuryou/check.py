# -*- coding: utf-8 -*-
"""軽量鉄骨造と重量鉄骨造の違い — 数値の照合（図・本文とは別に計算する）"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from mech import Beam
n = 0


def ok(name, a, b, tol=1e-9):
    global n; n += 1
    assert abs(a - b) <= tol, f"不一致 {name}: {a} と {b}"; print(f"  一致 {name}: {a:.5g}")


E, fb = 205000.0, 156.0
def sec(H, B, tw, tf):      # 板を足し合わせて、断面積・I・Z を出す
    A = 2 * B * tf + (H - 2 * tf) * tw; I = 2 * (B * tf ** 3 / 12 + B * tf * ((H - tf) / 2) ** 2) + tw * (H - 2 * tf) ** 3 / 12; return A, I, I / (H / 2)
A, I, Z = sec(200, 100, 3.2, 4.5); ok("軽量 重さ kg/m", A * 7.85e-3, 11.9, .05); ok("軽量 Z cm³", Z / 1e3, 104.6, .05); ok("軽量 M kN·m", fb * Z / 1e6, 16.3, .05)
Mh = fb * 1190e3 / 1e6; ok("重量 M kN·m（公開記事の Z）", Mh, 186, .5); ok("重さの比", 66.0 / 11.9, 5.5, .05); ok("曲げの比", Mh / (fb * Z / 1e6), 11, .45)
def beam(L, I, w=10.0): b = Beam(L, [(0, "pin"), (L, "roller")], [("w", 0, L, w)], EI=E * I / 1e9).solve(); return float(b.at("M", L / 2)), -min(float(v) for v in b.v) * 1000
def reach(I, Z):            # 曲げと 1/250 の両方を満たす、いちばん長い長さ（0.01 m きざみで探す）
    a = b = L = 1.0
    while beam(L, I)[0] <= fb * Z / 1e6: a = L; L = round(L + .01, 2)
    L = 1.0
    while beam(L, I)[1] <= L * 1000 / 250: b = L; L = round(L + .01, 2)
    return a, b
a, b = reach(I, Z); ok("軽量 曲げで決まる長さ m", a, 3.61, .011); ok("軽量 たわみで決まる長さ m", b, 4.03, .011); assert int(min(a, b) * 10) / 10 == 3.6
a, b = reach(23700e4, 1190e3); ok("重量 曲げで決まる長さ m", a, 12.2, .05); ok("重量 たわみで決まる長さ m", b, 11.4, .05); assert int(min(a, b) * 10) / 10 == 11.4
ok("届く長さの比", 11.4 / 3.6, 3, .2); ok("たわみの式 軽量 m", (384 * E * I / (5 * 10 * 250)) ** (1 / 3) / 1000, 4.03, .011); ok("たわみの式 重量 m", (384 * E * 23700e4 / (5 * 10 * 250)) ** (1 / 3) / 1000, 11.43, .006)
for L, i, z in ((3.6, I, Z), (11.4, 23700e4, 1190e3)): M, v = beam(L, i); assert M * 1e6 / z <= fb and v <= L * 4; print(f"  満足 {L} m: 曲げ {M * 1e6 / z:.0f} N/mm²、たわみ 1/{L * 1000 / v:.0f}")
# さび
ok("3.2 mm の板 ％", 1 / 3.2 * 100, 31, .3); ok("13 mm の板 ％", 1 / 13 * 100, 8, .35); ok("問2 エ ％", 1 / 2 * 100, 50); ok("問2 オ ％", 1 / 10 * 100, 10)
# 耐用年数：省令の原文から読み取った値（金属造、住宅用・事務所用）
import re
src = "/tmp/claude-0/s/832725825132/scratchpad/src/taiyou/data.xml"
if os.path.exists(src):
    t = re.sub(r"[|\s]+", "|", re.sub(r"<[^>]+>", "|", open(src, encoding="utf-8").read())); k = {c: i for i, c in enumerate("〇一二三四五六七八九")}; num = lambda s: int("".join(str(k[c]) for c in s))
    for key, hs, of in (("骨格材の肉厚が四ミリメートルを超える", 34, 38), ("骨格材の肉厚が三ミリメートルを超え四ミリメートル以下", 27, 30), ("骨格材の肉厚が三ミリメートル以下", 19, 22)):
        s = t[t.index(key):][:400]; ok("省令 住宅用 " + key[5:], num(re.search(r"店舗用、住宅用[^|]*\|([〇一二三四五六七八九]+)", s)[1]), hs); ok("省令 事務所用 " + key[5:], num(re.search(r"事務所用[^|]*\|([〇一二三四五六七八九]+)", s)[1]), of)
print(f"== 照合 {n}件 すべて一致")
