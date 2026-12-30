# -*- coding: utf-8 -*-
"""力のつり合い — 本文・図に出る数値の照合"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import numpy as np
from mech import Frame, Beam, val
n = 0; C = lambda a: math.cos(math.radians(a)); S = lambda a: math.sin(math.radians(a))


def ok(name, a, b, tol=1e-6):
    global n
    n += 1; good = abs(a - b) <= tol * max(1e-9, abs(b)) + 1e-9; print(f"{'OK ' if good else '★NG'} {name}: {a:.6g} / {b:.6g}"); assert good, name


def rnd(name, a, b, k):
    """丸めた値の照合（k=小数の桁）"""
    ok(name, round(a, k), b)


def hang(aL, aR, W):
    """別の求め方：2本の棒（両端ピン）で吊った点を、剛性マトリクス法で解く。戻り値=左右の引張力"""
    fr = Frame().node("K", 0, 0).node("L", -100 * C(aL), 100 * S(aL)).node("R", 100 * C(aR), 100 * S(aR)); fr.member("l", "K", "L", EA=1e9, hinge_i=True, hinge_j=True).member("r", "K", "R", EA=1e9, hinge_i=True, hinge_j=True)
    fr.support("L", "pin").support("R", "pin").nodal("K", fy=-W); r = fr.solve(); return val(r, "l", "N", 50), val(r, "r", "N", 50)


def eqs(aL, aR, W):
    """つり合い式 ΣX＝0、ΣY＝0 を連立方程式として解く"""
    return np.linalg.solve([[-C(aL), C(aR)], [S(aL), S(aR)]], [0, W])


# 図2：3つの条件
ok("横に残る力", 30 - 10, 20); ok("縦に残る力", 30 - 10, 20); ok("右の図の力の合計", 20 - 20, 0)
for yc in (0, 0.1, 0.2, 5.0): ok(f"偶力のモーメント（中心の高さ {yc} m）", 20 * (0.2 - yc) - 20 * (0 - yc), 4)      # 上の線(0.2m)に右向き20N、下の線(0m)に左向き20N。時計回り＋。どの点でも同じ
# 図3：厚紙。左の穴(-58,34)に左向き、右の穴(58,-34)に右向き 5 N（y上向き）
M = lambda pts, fs: sum(-(x * fy - y * fx) for (x, y), (fx, fy) in zip(pts, fs)); P0 = [(-58, 34), (58, -34)]; f5 = [(-5, 0), (5, 0)]; assert M(P0, f5) < 0; n += 1      # 負＝反時計回り
t = math.atan2(34, 58); rot = [(x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t)) for x, y in P0]; assert abs(M(rot, f5)) < 1e-9 and abs(rot[0][1] - rot[1][1]) < 1e-9 and rot[0][0] < rot[1][0]; n += 3
# 図4：板（長さ1、荷物は左から3/4）。左の綱30°、右の綱60°
ok("作用線の交点（左の綱と右の綱）", 0.75 * math.tan(math.radians(30)), 0.25 * math.tan(math.radians(60)))
TL, TR = eqs(30, 60, 100); ok("板の左端まわり ΣM＝0", 100 * 0.75 - TR * S(60) * 1, 0); ok("板の右端まわり ΣM＝0", TL * S(30) * 1 - 100 * 0.25, 0)
v = np.array([[0, -100], [TR * C(60), TR * S(60)], [-TL * C(30), TL * S(30)]]); assert np.abs(v.sum(0)).max() < 1e-9; n += 1
# 例題1・表・グラフ：左右対称
for a, T, k in ((90, 50, 1), (60, 57.7, 1), (45, 70.7, 1), (30, 100, 1), (10, 288, 0)):
    e = 100 / (2 * S(a)); rnd(f"例題1 {a}° 公式", e, T, k); rnd("   50/sinθ", 50 / S(a), T, k)
    if a < 90: q = eqs(a, a, 100); ok("   連立方程式 左", q[0], e); h = hang(a, a, 100); ok("   骨組解析 左", h[0], e, 1e-4); ok("   骨組解析 右", h[1], e, 1e-4)
for a, s in ((90, 1), (60, 0.8660), (45, 0.7071), (30, 0.5), (10, 0.1736)): rnd(f"sin{a}°", S(a), s, 4); rnd("   表の sin で割っても同じ", 50 / s, {90: 50, 60: 57.7, 45: 70.7, 30: 100, 10: 288}[a], 0 if a == 10 else 1)
rnd("cos30°", C(30), 0.866, 3); ok("縦の成分", 100 * S(30), 50); rnd("横の成分", 100 * C(30), 86.6, 1); rnd("100 N は約10 kg", 100 / 9.8, 10, 0); ok("2本分", 2 * 100 * 0.5, 100)
# 図6：どの角度でも縦の成分は 50 N
for a in (60, 30, 10): ok(f"縦の成分 {a}°", 50 / S(a) * S(a), 50)
# 例題2
ok("T_L", TL, 50); rnd("T_R", TR, 86.6, 1); h = hang(30, 60, 100); ok("骨組解析 T_L", h[0], 50, 1e-4); ok("骨組解析 T_R", h[1], TR, 1e-4); rnd("0.866÷0.5", 0.866 / 0.5, 1.732, 3); rnd("0.866×1.732≒1.5", 0.866 * 1.732, 1.5, 2); rnd("1.732×50", 1.732 * 50, 86.6, 1)
rnd("左の横", 50 * 0.866, 43.3, 1); rnd("右の横", 86.6 * 0.5, 43.3, 1); ok("左の縦", 50 * 0.5, 25); rnd("右の縦", 86.6 * 0.866, 75, 1); rnd("張力の単純な和", TL + TR, 136.6, 1); rnd("  丸めた値の和", 50 + 86.6, 136.6, 1); assert TR > TL; n += 1
for aL, aR in ((20, 50), (35, 40), (10, 80)): a, b = eqs(aL, aR, 100); assert b > a > 0; n += 1      # 急な糸のほうが大きい
# ラミの定理
for F, a, s in ((100, 90, 1), (50, 150, 0.5), (86.6, 120, 0.866)): rnd(f"{F}÷sin{a}°", F / S(a), 100, 1); rnd(f"  sin{a}°", S(a), s, 3); rnd("  表の値で割る", F / s, 100, 1)
dirs = {"W": 270, "L": 150, "R": 60}; gap = lambda a, b: min((a - b) % 360, (b - a) % 360)
ok("重さの向かいの角", gap(dirs["L"], dirs["R"]), 90); ok("左の糸の向かいの角", gap(dirs["W"], dirs["R"]), 150); ok("右の糸の向かいの角", gap(dirs["W"], dirs["L"]), 120); ok("角の合計", 90 + 150 + 120, 360)
rnd("ラミから T_L", 100 / S(90) * S(150), 50, 6); ok("sin30＝sin150", S(30), S(150))
A = lambda o, a, b: math.degrees(math.acos(((a[0] - o[0]) * (b[0] - o[0]) + (a[1] - o[1]) * (b[1] - o[1])) / math.dist(o, a) / math.dist(o, b))); p0, p1 = (0, 0), (0, -100); p2 = (TR * C(60), -100 + TR * S(60))
ok("三角形の内角（重さの向かい）", A(p2, p0, p1), 180 - 90, 1e-9); ok("（右の糸の向かい）", A(p0, p1, p2), 180 - 120, 1e-9); ok("（左の糸の向かい）", A(p1, p0, p2), 180 - 150, 1e-9)
# 垂直抗力
ok("60 kg の重さ", 60 * 9.8, 588); rnd("斜面に垂直", 100 * C(30), 86.6, 1); ok("斜面に平行", 100 * S(30), 50); w = np.array([0, -100]) + 100 * C(30) * np.array([C(120), S(120)]) + 50 * np.array([C(30), S(30)]); assert np.abs(w).max() < 1e-9 and 86.6 < 100; n += 2
ok("0°なら垂直抗力 100", 100 * C(0), 100); ok("0°なら摩擦力 0", 100 * S(0), 0)
s0, bh = 196, 62; g = (s0 * C(30) - bh / 2 * S(30), s0 * S(30) + bh / 2 * C(30)); q = s0 - bh / 2 * math.tan(math.radians(30)); ok("重さの線は斜面上の点 Q を通る", q * C(30), g[0])      # 図9の赤い点
# 例題3（梁）
b = Beam(4, [(0, "pin"), (4, "roller")], [("P", 1, 12)]).solve(); ok("R_A", b.react[0.0][1], 9); ok("R_B", b.react[4.0][1], 3); ok("左まわりのモーメント", 12 * 1 / 4, 3); ok("ΣY", 12 - 3, 9); ok("右まわり R_A", 9 * 4, 36); ok("右まわり 荷重", 12 * 3, 36)
# 図11：トラスの節点（斜材30°）と柱
q = np.linalg.solve([[C(30), -C(30)], [S(30), S(30)]], [0, 1]); ok("荷重1に対する斜材の圧縮力", q[0], 1); ok("左右同じ", q[0], q[1]); ok("柱の軸力", 100 + 100 * 2, 300)
# 練習問題
rnd("（1）", 200 / (2 * S(45)), 141, 0); rnd("  0.707 で計算", 100 / 0.707, 141, 0); ok("（2）", 200 / (2 * S(30)), 200); h = hang(45, 45, 200); rnd("  骨組解析", h[0], 141, 0)
print(f"== 照合 {n}件 すべて一致")
