# -*- coding: utf-8 -*-
"""モールの応力円 — 本文と図に出る数値・符号の照合"""
import math, numpy as np
from figs import tensor, traction, circle_of, touch, BAR, EX1, PRAC, SHEAR, ISO, TH1, THS, CO, PHI, S3
ok = lambda a, b, tol=1e-9: abs(a - b) <= tol
n = 0
def A(cond, name):
    global n; assert cond, name; n += 1
near = lambda S, d, s, t, tol=1e-6: (lambda r: ok(r[0], s, tol) and ok(r[1], t, tol))(traction(S, d))

# 1. 符号の約束：右の面で τ>0 なら、せん断力は下向き・四角の中心まわりのモーメントは時計回り
rot = lambda r, p: r[0] * p[1] - r[1] * p[0]       # 反時計回り＋
for S in (EX1, PRAC, SHEAR):
    for d in range(0, 360, 7):
        s, t, nn, q = traction(S, d)
        A(ok(rot(nn, q), -t), "τ＋ は時計回り")
    s, t, nn, q = traction(S, 0); A(t > 0 and q[1] < 0 and ok(q[0], 0), "右の面は下向き")
    s, t, nn, q = traction(S, 90); A(t < 0 and q[0] < 0 and ok(q[1], 0), "上の面は左向き（反時計回り）")
    s, t, nn, q = traction(S, 180); A(q[1] > 0, "左の面は上向き")
    s, t, nn, q = traction(S, 270); A(q[0] > 0, "下の面は右向き")
# となりの面は同じ大きさで逆回り（どの向きでも）、裏の面は同じ値
for S in (EX1, PRAC, BAR):
    for d in range(0, 180, 5):
        a, b, c = traction(S, d), traction(S, d + 90), traction(S, d + 180)
        A(ok(a[1], -b[1]) and ok(a[0], c[0]) and ok(a[1], c[1]) and ok(a[0] + b[0], S[0, 0] + S[1, 1]), "面の組")
# 2. テンソルの座標変換 R S R^T、円の式、2θの式（同じ向きに2倍）の3通りで一致
for sx, sy, tau in ((80, 20, 40), (60, 0, 40), (100, 0, 0), (0, 0, 50), (-50, -50, 0), (100, 40, 40), (-30, 45, -17)):
    S = tensor(sx, sy, tau); C, R = circle_of(S); phi = math.atan2(tau, (sx - sy) / 2)
    for d in range(-90, 181, 3):
        r = math.radians(d); Q = np.array([[math.cos(r), math.sin(r)], [-math.sin(r), math.cos(r)]]); T = Q @ S @ Q.T
        s, t, _, _ = traction(S, d)
        A(ok(s, T[0, 0]) and ok(t, -T[0, 1]), "座標変換")
        A(ok(s, C + R * math.cos(phi + 2 * r)) and ok(t, R * math.sin(phi + 2 * r)), "円の上を同じ向きに2θ")
        A(ok(s, (sx + sy) / 2 + (sx - sy) / 2 * math.cos(2 * r) - tau * math.sin(2 * r)) and ok(t, (sx - sy) / 2 * math.sin(2 * r) + tau * math.cos(2 * r)), "本文の一般式")
    w = sorted(np.linalg.eigvalsh(S)); A(ok(w[1], C + R, 1e-9) and ok(w[0], C - R, 1e-9), "固有値＝主応力")
    A(ok(max(abs(traction(S, i / 100)[1]) for i in range(0, 18000)), R, 1e-3), "最大せん断＝半径（向きを総当たり）")
# 3. 引張の棒
for d in range(0, 91, 5):
    r = math.radians(d); P, Ar = 100.0, 1.0; s = P * math.cos(r) / (Ar / math.cos(r)) if d < 90 else 0; t = P * math.sin(r) / (Ar / math.cos(r)) if d < 90 else 0
    A(near(BAR, d, s, t), "くさびのつり合い"); A(ok(s, 50 + 50 * math.cos(2 * r)) and ok(t, 50 * math.sin(2 * r)), "半角の公式")
A(near(BAR, 0, 100, 0) and near(BAR, 45, 50, 50) and near(BAR, 90, 0, 0) and near(BAR, 30, 75, 43.30, .01) and near(BAR, 60, 25, 43.30, .01), "図2の値")
A(circle_of(BAR) == (50, 50), "棒の円")
# 4. 例題1
A(circle_of(EX1) == (50, 50) and math.sqrt(30 ** 2 + 40 ** 2) == 50, "例題1 中心・半径")
A(near(EX1, 0, 80, 40) and near(EX1, 90, 20, -40), "2点"); A(near(EX1, TH1, 100, 0) and near(EX1, TH1 + 90, 0, 0), "主応力の面（時計回り）")
A(round(-TH1, 1) == 26.6 and round(-2 * TH1, 1) == 53.1 and ok(math.tan(math.radians(-2 * TH1)), 40 / 30), "26.6度")
A(near(EX1, THS, 50, 50) and round(THS, 1) == 18.4 and near(EX1, THS + 90, 50, -50) and ok(THS - TH1, 45), "最大せん断の面")
w, v = np.linalg.eigh(EX1); e = v[:, 1] * np.sign(v[0, 1]); A(e[1] < 0 and ok(math.degrees(math.atan2(e[1], e[0])), TH1), "固有ベクトルは右下向き")
A(near(EX1, 45, 10, 30) and near(EX1, 135, 90, -30), "表の値")
for s, t in ((80, 40), (10, 30), (20, -40), (90, -30)): A((s - 50) ** 2 + t ** 2 == 2500, "どれも半径50")
for d, a, b in ((0, 30, 40), (45, -40, 30), (90, -30, -40), (135, 40, -30)): A(near(EX1, d, 50 + a, b), "表")
# 26.6度回さず53.1度回した場合の τ は 0 にならない（間違いの例）
A(near(EX1, 2 * TH1, 80, -40), "53.1度回すとτは0にならない")
# 5. 特別な場合
A(near(SHEAR, -45, 50, 0) and near(SHEAR, 45, -50, 0), "純せん断：右下が引張・右上が圧縮"); A(circle_of(ISO) == (-50, 0) and all(near(ISO, d, -50, 0) for d in range(0, 180, 10)), "点")
# 左支点の近く：左の面は上向き（反力側）・右の面は下向き → 時計回り＋ → 引張は右下、ひび割れは直角の右上がり
A(traction(SHEAR, 180)[3][1] > 0 and traction(SHEAR, 0)[3][1] < 0, "左支点近くのせん断の向き")
# 6. 練習問題
A(circle_of(PRAC) == (30, 50), "中心30 半径50"); A(near(PRAC, TH1, 80, 0) and near(PRAC, TH1 + 90, -20, 0) and near(PRAC, 0, 60, 40) and near(PRAC, 90, 0, -40), "80 と −20")
A(round(math.sqrt(60 ** 2 + 3 * 40 ** 2), 1) == 91.7 and 60 ** 2 + 3 * 40 ** 2 == 8400, "√(σ²+3τ²)"); A(60 + 0 == 80 - 20 and 80 + 20 == 100 + 0, "和は変わらない")
# √(σ²+3τ²) は主応力の式 √(σ1²−σ1σ2+σ2²) と同じ
A(ok(math.sqrt(80 ** 2 + 80 * 20 + 20 ** 2), math.sqrt(8400)), "ミーゼスの2通り")
# 7. 地盤の図：円と線の距離＝半径のとき接する
C, R = touch(); p = math.radians(PHI); dist = lambda c: (CO + c * math.tan(p)) * math.cos(p); A(ok(dist(C), R) and ok(C - R, S3), "接する"); A(dist(S3 + 17) > 17, "触れない")
A(ok(CO + (C - R * math.sin(p)) * math.tan(p), R * math.cos(p)), "接点は線の上")
# 8. 本文だけに出る値
A(round(90 - math.degrees(math.atan2(40, 30)), 1) == 36.9 and ok(90 - math.degrees(math.atan2(40, 30)), 2 * THS), "上端まで36.9度")
A((80 + 20) / 2 == 50 and (80 - 20) / 2 == 30 and 100 + 0 == 80 + 20 and 80 + (-20) == 60 + 0, "手計算の行")
w = np.linalg.eigvalsh(np.diag([100., 40., 0.])); A((100 - 40) / 2 == 30 and (w[2] - w[0]) / 2 == 50, "奥行きも含めた最大せん断")
A(circle_of(tensor(-20, -80, 40)) == (-50, 50), "圧縮が大きいときも同じ手順")
full = 90 - math.degrees(math.atan2(40, 30)); A(round(full, 2) == 36.87 and round(full / 2, 2) == 18.43 and ok(26.6 + 18.4, 45), "18.4度の割り算")
for d in range(91, 180): A(traction(BAR, d)[1] < 0, "90度を超えた面は円の下半分")
for d in range(1, 90): A(traction(BAR, d)[1] > 0, "90度までの面は円の上半分")
A(near(BAR, 135, 50, -50), "反対向きの45度の面は円の下端"); U = tensor(80, 20, -40); A(traction(U, 0)[1] < 0 and traction(U, 0)[3][1] > 0 and traction(U, 90)[1] > 0, "右の面が上向きなら符号が入れ替わる")
A(all(circle_of(tensor(-u, -20, 0))[1] < circle_of(tensor(-u - 5, -20, 0))[1] for u in range(20, 100, 5)), "上≧横のとき、上を強めると円は大きくなる")
print("check OK", n, "項目")
