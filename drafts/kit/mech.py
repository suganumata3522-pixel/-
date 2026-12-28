# -*- coding: utf-8 -*-
"""平面骨組ソルバー（直接剛性法）。図と本文の数値は必ずこれで確かめる。

座標   : X 右向き＋, Y 上向き＋（図のYとは逆）。単位は使う側で統一（例 kN, m）。
荷重   : 下向き・右向きを使う側が符号で渡す（下記メソッドの説明どおり）。
符号   : 部材 i→j に進む向きを基準に
         N ＋ = 引張
         M ＋ = 進行方向の「右側」が引張（左→右の水平材なら下側引張 = 下に凸）
         Q ＋ = dM/dx （左→右の水平材なら、単純梁の左支点側が＋）
"""
import math
import os; os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")   # 小さな行列ばかりなので、1つで解くほうが速い（numpy を読み込む前に設定する）
import numpy as np


class Result:
    pass


class Frame:
    def __init__(self):
        self.nodes, self.members, self.sup, self.nload = {}, {}, {}, {}
        self.mloads = {}

    # ---- モデル ----
    def node(self, name, x, y):
        self.nodes[name] = (float(x), float(y)); return self

    def member(self, name, i, j, EI=1.0, EA=1e7, hinge_i=False, hinge_j=False):
        """hinge_i / hinge_j=True で、その端をピン接合（M=0）にする。"""
        self.members[name] = dict(i=i, j=j, EI=float(EI), EA=float(EA), hi=hinge_i, hj=hinge_j)
        self.mloads.setdefault(name, []); return self

    def support(self, node, kind="pin", ux=None, uy=None, rz=None):
        """kind: 'pin' / 'roller'(上下だけ止める) / 'fix' / 'rollerx'(左右だけ止める)。"""
        d = {"pin": (1, 1, 0), "roller": (0, 1, 0), "fix": (1, 1, 1), "rollerx": (1, 0, 0)}[kind]
        self.sup[node] = tuple(bool(v if o is None else o) for v, o in zip(d, (ux, uy, rz)))
        return self

    # ---- 荷重 ----
    def nodal(self, node, fx=0, fy=0, m=0):
        """節点荷重。fx 右＋, fy 上＋（下向き荷重は負で）, m 反時計回り＋。"""
        a = self.nload.setdefault(node, [0, 0, 0]); a[0] += fx; a[1] += fy; a[2] += m; return self

    def udl(self, mem, w, a=0.0, b=None, w2=None, direction="down"):
        """分布荷重。w（始点側）→ w2（終点側, 省略時は等分布）。a〜b は i 端からの距離。
        direction: 'down'（鉛直下向き・部材長さあたり） / 'right' / 'perp'（部材直交, 右側から左側へ…進行方向左側から右側へ押す向きが＋）"""
        self.mloads[mem].append(("w", float(a), b, float(w), float(w if w2 is None else w2), direction)); return self

    def pload(self, mem, a, P, direction="down"):
        """集中荷重 P を i 端から距離 a に。direction: 'down' / 'right' / 'perp'"""
        self.mloads[mem].append(("p", float(a), None, float(P), None, direction)); return self

    def mload(self, mem, a, M):
        """モーメント荷重（反時計回り＋）を i 端から距離 a に。"""
        self.mloads[mem].append(("m", float(a), None, float(M), None, None)); return self

    # ---- 解析 ----
    def solve(self, nseg=48):
        dofs, coord = {}, {}
        nd = 0

        def new():
            nonlocal nd
            nd += 1; return nd - 1
        for n, (x, y) in self.nodes.items():
            dofs[n] = [new(), new(), new()]
        elems = []
        info = {}
        for name, m in self.members.items():
            (x1, y1), (x2, y2) = self.nodes[m["i"]], self.nodes[m["j"]]
            L = math.hypot(x2 - x1, y2 - y1); c, s = (x2 - x1) / L, (y2 - y1) / L
            cuts = {0.0, L} | {L * k / nseg for k in range(nseg + 1)}
            for ld in self.mloads[name]:
                cuts.add(min(max(ld[1], 0), L))
                if ld[0] == "w":
                    cuts.add(L if ld[2] is None else min(ld[2], L))
            xs = sorted(cuts); xs2 = [xs[0]]
            for v in xs[1:]:
                if v - xs2[-1] > 1e-9 * max(L, 1): xs2.append(v)
            xs = xs2; xs[-1] = L
            nodes = [dofs[m["i"]][:]]
            for _ in xs[1:-1]:
                nodes.append([new(), new(), new()])
            nodes.append(dofs[m["j"]][:])
            if m["hi"]: nodes[0][2] = new()
            if m["hj"]: nodes[-1][2] = new()
            info[name] = dict(L=L, c=c, s=s, xs=xs, nd=nodes, EI=m["EI"], EA=m["EA"], loads=self.mloads[name])
        K = np.zeros((nd, nd)); F = np.zeros(nd)

        def comp(w, direction, c, s):
            """全体方向の荷重 → 局所 (軸方向x, 直交y[左側＋])"""
            if direction == "down": gx, gy = 0.0, -w
            elif direction == "right": gx, gy = w, 0.0
            else: return 0.0, -w
            return gx * c + gy * s, -gx * s + gy * c
        for name, I in info.items():
            c, s = I["c"], I["s"]
            T = np.zeros((6, 6)); R = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
            T[:3, :3] = R; T[3:, 3:] = R
            I["fe"] = []
            for e in range(len(I["xs"]) - 1):
                xa, xb = I["xs"][e], I["xs"][e + 1]; l = xb - xa
                EA, EI = I["EA"], I["EI"]
                k = np.zeros((6, 6)); a = EA / l; b = 12 * EI / l**3; d = 6 * EI / l**2; f = 4 * EI / l; g = 2 * EI / l
                k[0, 0] = k[3, 3] = a; k[0, 3] = k[3, 0] = -a
                k[1, 1] = k[4, 4] = b; k[1, 4] = k[4, 1] = -b
                k[1, 2] = k[2, 1] = k[1, 5] = k[5, 1] = d
                k[4, 2] = k[2, 4] = k[4, 5] = k[5, 4] = -d
                k[2, 2] = k[5, 5] = f; k[2, 5] = k[5, 2] = g
                qx1 = qx2 = qy1 = qy2 = 0.0
                for ld in I["loads"]:
                    if ld[0] != "w": continue
                    A, B = ld[1], (I["L"] if ld[2] is None else ld[2])
                    if xa >= A - 1e-9 and xb <= B + 1e-9:
                        wa = ld[3] + (ld[4] - ld[3]) * (xa - A) / (B - A); wb = ld[3] + (ld[4] - ld[3]) * (xb - A) / (B - A)
                        px, py = comp(wa, ld[5], c, s); qx1 += px; qy1 += py
                        px, py = comp(wb, ld[5], c, s); qx2 += px; qy2 += py
                fe = np.array([l * (2 * qx1 + qx2) / 6, l * (7 * qy1 + 3 * qy2) / 20, l**2 * (3 * qy1 + 2 * qy2) / 60,
                               l * (qx1 + 2 * qx2) / 6, l * (3 * qy1 + 7 * qy2) / 20, -l**2 * (2 * qy1 + 3 * qy2) / 60])
                idx = I["nd"][e] + I["nd"][e + 1]
                K[np.ix_(idx, idx)] += T.T @ k @ T; F[idx] += T.T @ fe
                I["fe"].append((idx, k, T, fe, (qx1, qx2, qy1, qy2)))
            for ld in I["loads"]:
                if ld[0] in "pm":
                    e = min(range(len(I["xs"])), key=lambda q: abs(I["xs"][q] - ld[1])); n = I["nd"][e]
                    if ld[0] == "p":
                        px, py = comp(ld[3], ld[5], c, s)
                        F[n[0]] += px * c - py * s; F[n[1]] += px * s + py * c
                    else: F[n[2]] += ld[3]
        for n, (fx, fy, mz) in self.nload.items():
            for q, v in zip(dofs[n], (fx, fy, mz)): F[q] += v
        fixed = set()
        for n, sp in self.sup.items():
            for q, on in zip(dofs[n], sp):
                if on: fixed.add(q)
        for q in range(nd):
            if abs(K[q, q]) < 1e-12: fixed.add(q)
        free = [q for q in range(nd) if q not in fixed]
        Kff = K[np.ix_(free, free)]
        cond = np.linalg.cond(Kff)
        U = np.zeros(nd); U[free] = np.linalg.solve(Kff, F[free])
        Rv = K @ U - F
        r = Result(); r.frame = self; r.info = info; r.U = U; r.cond = cond
        r.react = {n: tuple(float(Rv[q]) if on else 0.0 for q, on in zip(dofs[n], sp)) for n, sp in self.sup.items()}
        r.disp_node = {n: tuple(float(U[q]) for q in dofs[n]) for n in self.nodes}
        if not np.all(np.isfinite(U)) or cond > 1e17 or np.max(np.abs(U)) > 1e12:
            raise ValueError("骨組が不安定です（支点やヒンジの数を確認）")
        for name, I in info.items():
            xs, N, Q, M, V, TH, UX = [], [], [], [], [], [], []
            for e, (idx, k, T, fe, q) in enumerate(I["fe"]):
                ul = T @ U[idx]; f = k @ ul - fe
                xa, xb = I["xs"][e], I["xs"][e + 1]; l = xb - xa
                for end, x in ((0, xa), (1, xb)):
                    xs.append(x)
                    if end == 0: N.append(-f[0]); Q.append(f[1]); M.append(-f[2]); V.append(ul[1]); TH.append(ul[2]); UX.append(ul[0])
                    else: N.append(f[3]); Q.append(-f[4]); M.append(f[5]); V.append(ul[4]); TH.append(ul[5]); UX.append(ul[3])
            I["x"], I["N"], I["Q"], I["M"], I["v"], I["th"], I["ux"] = xs, N, Q, M, V, TH, UX
        return r


def _interp(xs, ys, x, side):
    """不連続点では side='l' / 'r' の値を返す。"""
    best = [k for k in range(len(xs)) if abs(xs[k] - x) < 1e-9]
    if best: return ys[best[0]] if side == "l" else ys[best[-1]]
    for k in range(0, len(xs) - 1):
        if xs[k] <= x <= xs[k + 1] and xs[k + 1] > xs[k]:
            t = (x - xs[k]) / (xs[k + 1] - xs[k]); return ys[k] + t * (ys[k + 1] - ys[k])
    raise ValueError(x)


def val(r, mem, kind, x, side="r"):
    """部材 mem の x における N/Q/M/v/th。v は進行方向左側＋（水平材なら上＋）。"""
    I = r.info[mem]; return float(_interp(I["x"], I[kind], x, side))


def extreme(r, mem, kind="M"):
    """(最大値, その位置, 最小値, その位置)。細かい分割点から拾い、M は Q=0 の点を補間して精度を上げる。"""
    I = r.info[mem]; xs, ys = list(I["x"]), list(I[kind])
    if kind == "M":
        for k in range(0, len(xs) - 1):
            q1, q2 = I["Q"][k], I["Q"][k + 1]
            if xs[k + 1] > xs[k] and q1 * q2 < 0:
                t = q1 / (q1 - q2); l = xs[k + 1] - xs[k]
                xs.append(xs[k] + t * l); ys.append(I["M"][k] + q1 * t * l / 2)
    a = max(range(len(ys)), key=lambda k: ys[k]); b = min(range(len(ys)), key=lambda k: ys[k])
    return float(ys[a]), float(xs[a]), float(ys[b]), float(xs[b])


class Beam:
    """水平な1本梁（複数支点・中間ヒンジ可）。Frame の薄い皮。
    supports: [(x, 'pin'|'roller'|'fix'), ...]
    loads   : [('P', x, P[, 表示]), ('w', x1, x2, w[, 表示]), ('tri', x1, x2, w1, w2[, 表示]), ('M', x, M反時計＋[, 表示])]
              P, w は下向き＋。
    hinges  : [x, ...] 中間ヒンジ
    """
    def __init__(self, L, supports, loads=(), hinges=(), EI=1.0):
        self.L, self.supports, self.loads, self.hinges, self.EI = float(L), list(supports), list(loads), list(hinges), EI
        self.res = None

    def solve(self):
        f = Frame(); pts = sorted({0.0, self.L} | {float(x) for x, _ in self.supports} | {float(h) for h in self.hinges})
        nm = lambda x: "n%d" % pts.index(x)
        for x in pts: f.node(nm(x), x, 0)
        self.segs = []
        for a, b in zip(pts, pts[1:]):
            mname = "m%d" % len(self.segs)
            f.member(mname, nm(a), nm(b), EI=self.EI, hinge_i=(a in self.hinges))
            self.segs.append((mname, a, b))
        for x, k in self.supports: f.support(nm(float(x)), k)
        if not any(k in ("pin", "fix") for _, k in self.supports):
            f.support(nm(float(self.supports[0][0])), "pin")
        for ld in self.loads:
            if ld[0] == "P":
                x = float(ld[1])
                if x in pts: f.nodal(nm(x), fy=-ld[2])
                else:
                    m, a, b = next(s for s in self.segs if s[1] < x < s[2]); f.pload(m, x - a, ld[2])
            elif ld[0] == "M":
                x = float(ld[1])
                if x in pts: f.nodal(nm(x), m=ld[2])
                else:
                    m, a, b = next(s for s in self.segs if s[1] < x < s[2]); f.mload(m, x - a, ld[2])
            else:
                x1, x2 = float(ld[1]), float(ld[2]); w1 = ld[3]; w2 = ld[3] if ld[0] == "w" else ld[4]
                for m, a, b in self.segs:
                    p, q = max(a, x1), min(b, x2)
                    if q - p > 1e-9:
                        g = lambda x: w1 + (w2 - w1) * (x - x1) / (x2 - x1)
                        f.udl(m, g(p), p - a, q - a, g(q))
        self.res = r = f.solve(); self._nm = nm
        self.react = {float(x): r.react[nm(float(x))] for x, _ in self.supports}   # x -> (Rx, Ry上＋, M反時計＋)
        self.x, self.Q, self.M, self.v, self.th = [], [], [], [], []
        for m, a, b in self.segs:
            I = r.info[m]
            self.x += [a + t for t in I["x"]]; self.Q += I["Q"]; self.M += I["M"]; self.v += I["v"]; self.th += I["th"]
        self.x = [float(t) for t in self.x]
        return self

    def at(self, kind, x, side="r"):
        return float(_interp(self.x, getattr(self, kind), x, side))

    def peak(self, kind="M"):
        """[(値, x)] 最大と最小。M は Q=0 の位置を補間する。"""
        out = []
        for m, a, b in self.segs:
            hi, xh, lo, xl = extreme(self.res, m, kind if kind in "NQM" else kind); out += [(hi, a + xh), (lo, a + xl)]
        return max(out), min(out)


def report(b):
    """Beam の結果を日本語で一覧表示（本文の数値の照合用）。"""
    print("反力:", {x: tuple(round(v, 4) for v in r) for x, r in b.react.items()})
    (M1, x1), (M2, x2) = b.peak("M"); (Q1, q1), (Q2, q2) = b.peak("Q")
    print("M 最大 %.4f (x=%.4f) / 最小 %.4f (x=%.4f)" % (M1, x1, M2, x2))
    print("Q 最大 %.4f (x=%.4f) / 最小 %.4f (x=%.4f)" % (Q1, q1, Q2, q2))
    k = min(range(len(b.v)), key=lambda i: b.v[i]); print("たわみ最大(下向き) %.6g (x=%.4f)  ※EI=%g" % (-b.v[k], b.x[k], b.EI))


if __name__ == "__main__":
    ok = lambda name, a, b, tol=1e-3: print("%-34s %12.5f  理論 %12.5f  %s" % (name, a, b, "OK" if abs(a - b) <= tol * max(1, abs(b)) else "★NG"))
    b = Beam(6, [(0, "pin"), (6, "roller")], [("w", 0, 6, 10)]).solve(); ok("単純梁 w M", b.peak()[0][0], 45); ok(" δ", -min(b.v), 5 * 10 * 6**4 / 384)
    b = Beam(6, [(0, "pin"), (6, "roller")], [("P", 2, 30)]).solve(); ok("単純梁 P M", b.peak()[0][0], 40); ok(" RA", b.react[0][1], 20)
    b = Beam(6, [(0, "fix"), (6, "fix")], [("w", 0, 6, 20)]).solve(); ok("両端固定 端部", b.at("M", 0), -60); ok(" 中央", b.at("M", 3), 30); ok(" δ", -min(b.v), 20 * 6**4 / 384)
    b = Beam(6, [(0, "fix"), (6, "roller")], [("w", 0, 6, 20)]).solve(); ok("一端固定 固定端", b.at("M", 0), -90); ok(" 正の最大", b.peak()[0][0], 9 * 20 * 36 / 128)
    b = Beam(6, [(0, "fix")], [("w", 0, 6, 20)]).solve(); ok("片持ち 固定端", b.at("M", 0), -360); ok(" δ", -min(b.v), 20 * 6**4 / 8); ok(" 反力M", b.react[0][2], 360)
    b = Beam(12, [(0, "pin"), (6, "roller"), (12, "roller")], [("w", 0, 12, 20)]).solve(); ok("2連続 中央支点", b.at("M", 6), -90); ok(" 反力B", b.react[6][1], 150); ok(" 正の最大", b.peak()[0][0], 50.625); ok(" スパン中央", b.at("M", 3), 45)
    b = Beam(6, [(0, "pin"), (6, "roller")], [("tri", 0, 6, 0, 12)]).solve(); ok("三角形 RA", b.react[0][1], 12); ok(" M", b.peak()[0][0], 12 * 36 / (9 * math.sqrt(3))); ok(" x", b.peak()[0][1], 6 / math.sqrt(3))
    b = Beam(11.5, [(0, "pin"), (6, "roller"), (11.5, "roller")], [("w", 7.5, 11.5, 10)], hinges=[7.5]).solve(); ok("ゲルバー RA", b.react[0][1], -5); ok(" MB", b.at("M", 6), -30); ok(" ヒンジM", b.at("M", 7.5), 0)
    f = Frame(); f.node("A", 0, 0).node("C", 0, 4).node("D", 6, 4).node("B", 6, 0)
    f.member("AC", "A", "C").member("CD", "C", "D").member("DB", "D", "B").support("A", "pin").support("B", "roller").nodal("C", fx=12)
    r = f.solve(); ok("門形(静定) HA", r.react["A"][0], -12); ok(" VB", r.react["B"][1], 8); ok(" 柱頭M", abs(val(r, "AC", "M", 4, "l")), 48)
    f = Frame(); f.node("A", 0, 0).node("C", 0, 4).node("E", 3, 4).node("D", 6, 4).node("B", 6, 0)
    f.member("AC", "A", "C").member("CE", "C", "E", hinge_j=True).member("ED", "E", "D").member("DB", "D", "B").support("A", "pin").support("B", "pin").udl("CE", 10).udl("ED", 10)
    r = f.solve(); ok("3ヒンジ H", r.react["A"][0], 11.25); ok(" 隅角M", val(r, "CE", "M", 0), -45); ok(" ヒンジ", val(r, "CE", "M", 3, "l"), 0)
