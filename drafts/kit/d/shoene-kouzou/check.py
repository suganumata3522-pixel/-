# -*- coding: utf-8 -*-
"""省エネ化と構造 — 本文・図に出る数値の照合"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
from mech import Beam, Frame, val
n = 0


def ok(name, a, b, tol=1e-4):
    global n
    n += 1; good = abs(a - b) <= tol * max(1, abs(b)); print(f"{'OK ' if good else '★NG'} {name}: {a:.6g} / {b:.6g}"); assert good, name


# 目安の重さ（国の資料の入力例。N/m2 → kN/m2）
ok("260N/m2=0.26kN/m2", 260 / 1000, 0.26); ok("太陽光 50m2", 260 * 50 / 1000, 13); ok("天井断熱 50m2", 100 * 50 / 1000, 5); ok("外壁断熱 0.07kN/m2", 70 / 1000, 0.07)
ok("1kN は約100kg", 1000 / 9.80665, 100, 0.03); ok("太陽光 約27kg/m2", 260 / 9.80665, 27, 0.02); ok("13kN+2kN", 13 + 2, 15)
# 照合には、国土交通省の補足資料（令和6年7月8日）を文字にしたファイルを、環境変数 HOSOKU_TXT で渡す
import os
try: s = open(os.environ.get("HOSOKU_TXT", ""), encoding="utf-8").read(); assert "260" in s and "100（初期値）" in s and "70（初期値）" in s and "トリプルガラスサッシ" in s; assert "D3：外壁断熱材荷重" in s and "（G2＋G3＋D3＋D4）×Af2" in s and "G1＋D1＋D2）×Af2" in s and "柱の小径の基準の見直し" in s; n += 1; print("OK  国の資料に 260・100・70 の記載、床面積に掛ける式、柱の小径の見直しの記載あり")
except FileNotFoundError: print("（国の資料のテキストなし：照合を省略）")
# 例題：2層の串団子モデルを骨組解析で解き、層せん断力＝係数×上の重さ を確認
def tower(P2, P1):
    f = Frame().node("A", 0, 0).node("B", 0, 3).node("C", 0, 6).member("AB", "A", "B").member("BC", "B", "C").support("A", "fix").nodal("C", fx=0.2 * P2).nodal("B", fx=0.2 * P1); r = f.solve()
    return abs(val(r, "BC", "Q", 1.5)), abs(val(r, "AB", "Q", 1.5)), abs(val(r, "AB", "M", 0.0))
for add, q2, q1, k2, k1 in ((0, 12, 30, 1, 1), (15, 15, 33, 1.25, 1.10), (30, 18, 36, 1.5, 1.2)):
    a = tower(60 + add, 90); ok(f"2階の地震力 +{add}", a[0], q2); ok(f"1階の地震力 +{add}", a[1], q1); ok(f"2階の式 +{add}", 0.2 * (60 + add), q2); ok(f"1階の式 +{add}", 0.2 * (150 + add), q1)
    ok(f"2階の倍率 +{add}", (60 + add) / 60, k2); ok(f"1階の倍率 +{add}", (150 + add) / 150, k1)
# Ai を入れると、2階の増え方は25%より少し小さい（1階は Ai=1 で変わらない）
Ai = lambda al, T: 1 + (1 / math.sqrt(al) - al) * 2 * T / (1 + 3 * T)
for h in (5, 6, 7, 8, 10):
    T = 0.03 * h; A0, A1 = Ai(60 / 150, T), Ai(75 / 165, T); g = 75 * A1 / (60 * A0); n += 1; print(f"OK  h={h}m Ai {A0:.3f}->{A1:.3f}  2階の増え方 {g:.3f}"); assert A0 > 1 and A1 > 1 and 1.18 < g < 1.25
# 高さとモーメント（図5）
for H, M in ((3, 9), (6, 18)):
    a = tower(15, 0)[2] if H == 6 else tower(0, 15)[2]; ok(f"倒すモーメント H={H}", a, M); ok("式", 0.2 * 15 * H, M)
def top(PC, PB):
    f = Frame().node("A", 0, 0).node("B", 0, 3).node("C", 0, 6).member("AB", "A", "B").member("BC", "B", "C").support("A", "fix").nodal("C", fx=PC).nodal("B", fx=PB); return abs(f.solve().disp_node["C"][0])
n += 1; assert top(3, 0) > top(0, 3); print("OK  屋根に力を受けるほうが、てっぺんの動きが大きい")
# 梁（図6）
for w, M in ((1.0 * 2, 4.0), ((1.0 + 0.26) * 2, 5.04)):
    b = Beam(4, [(0, "pin"), (4, "roller")], [("w", 0, 4, w)]).solve(); ok(f"梁 M w={w}", max(b.M), M); ok("wL2/8", w * 4**2 / 8, M)
ok("26%増", 5.04 / 4, 1.26); ok("0.26×2", 0.26 * 2, 0.52)
# 重心（図7・8）
P = 0.26 * 10 * 2.5; ok("南半分の太陽光", P, 6.5); yg = (60 * 2.5 + P * 1.25) / (60 + P); ok("重心のずれ=約0.12m", 2.5 - yg, 0.12, 0.003); ok("別の式", 6.5 * 1.25 / 66.5, 2.5 - yg); ok("8.125", 6.5 * 1.25, 8.125); ok("重心 2.38", yg, 2.38, 0.003)
for so, no, yk, e in ((4, 4, 2.5, 0.12), (2, 6, 3.75, 1.37)): k = no * 5 / (so + no); ok(f"剛心 南{so}北{no}", k, yk); ok("離れ", k - yg, e, 0.003)
ok("剛心の北への移動", 3.75 - 2.5, 1.25)
# ビス（図10）：片持ち梁
c1, c2 = (Beam(L, [(0, "fix")], [("P", L, 1.0)]).solve() for L in (1, 2)); mv = lambda c: max(abs(v) for v in c.v); mm = lambda c: max(abs(v) for v in c.M)
ok("下がり PL3/3EI", mv(c1), 1 / 3, 1e-3); ok("下がり 8倍", mv(c2) / mv(c1), 8, 1e-3); ok("曲げ 2倍", mm(c2) / mm(c1), 2)
# 風（図11）、重い建物との比較（表）
ok("差し引き", 1.0 - 0.26, 0.74); ok("差し引き（軽いパネル）", 1.0 - 0.15, 0.85)
for W, p in ((150, 10), (500, 3), (1500, 1)): ok(f"割合 {W}", 15 / W * 100, p)
print(f"== 照合 {n}件 すべて一致")
