# -*- coding: utf-8 -*-
"""通り芯 — 本文・図に出る数値の照合。寸法は、面の座標から作り直した値でも確かめる"""
import sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import figs as G
n = 0


def ok(name, a, b, tol=1e-6):
    global n
    n += 1; good = abs(a - b) <= tol * max(1e-9, abs(b)) + 1e-12; print(f"{'OK ' if good else '★NG'} {name}: {a:g} / {b:g}"); assert good, name


def faces(c1, c2, w1, w2=None):
    """中心の座標と太さから (内法, 芯々, 外法)"""
    w2 = w1 if w2 is None else w2; return (c2 - w2 / 2) - (c1 + w1 / 2), c2 - c1, (c2 + w2 / 2) - (c1 - w1 / 2)


L, C, W = G.L, G.COL, G.WT
# 芯々・内法・外法（図5・6）
for nm, w, inn, out in (("柱600", C, 5400, 6600), ("壁150", W, 5850, 6150)): i, m, o = faces(0, L, w); ok(nm + " 内法", i, inn); ok(nm + " 芯々", m, 6000); ok(nm + " 外法", o, out)
ok("左右で厚さが違う 150と200", faces(0, L, 150, 200)[0], 5825); ok("引きすぎ", L - W - W, 5700); assert 5700 < 5850
# 柱芯と壁芯のずれ（図4）：外側の面を 0 として測る
xc, xw = C / 2, W / 2; ok("柱芯の位置", xc, 300); ok("壁芯の位置", xw, 75); ok("ずれ 225", xc - xw, 225); ok("式", (C - W) / 2, 225); ok("図の DZ", G.DZ, 225); ok("通り芯→外側75", xw - 0, 75); ok("通り芯→内側525", C - xw, 525); ok("75+525", 75 + 525, C)
# 面積（図7）
a1, a2 = 6.0 * 4.0, (6.0 - 0.15) * (4.0 - 0.15); ok("壁芯 24.0", a1, 24.0); ok("内法 22.5225", a2, 22.5225); ok("約22.5", round(a2, 1), 22.5); ok("差 約1.5", round(a1 - a2, 1), 1.5); ok("約6%", round((a1 - a2) / a1 * 100), 6)
ok("内法＝壁芯−(壁の内側半分の帯)", a1 - (2 * 6.0 * 0.075 + 2 * (4.0 - 0.15) * 0.075), a2); r = lambda a, b: 1 - (a - 0.15) * (b - 0.15) / (a * b); assert r(3, 2) > r(6, 4), "小さい部屋ほど差の割合が大きい"
# 梁と柱の芯のずれ（図8）。力は左向き、柱芯より下 → 上から見て時計回り
ok("梁芯のずれ 100", (600 - 400) / 2, 100); Fx, ry = -1.0, 100.0; assert Fx * ry < 0; n += 1       # 画面座標（y下向き）で M = −ry×Fx > 0 が時計回り
assert -ry * Fx > 0
# 通り芯の決め方（図9）
ok("1階の柱芯 400", 800 / 2, 400); ok("2階の柱芯 300", 600 / 2, 300); ok("動く量", 800 / 2 - 600 / 2, 100)
# 逃げ墨（図10）
ok("925", 1000 - W / 2, 925)
# 例題（図11）：X1=0 を左の壁芯として、面の座標で作り直す
lo = 0 - W / 2; ro = L + W / 2; lc, rc = lo + C / 2, ro - C / 2; ok("左の柱芯", lc, 225); ok("柱芯のスパン", rc - lc, 5550); ok("式", L - 225 * 2, 5550); ok("柱の内法", (ro - C) - (lo + C), 4950); ok("式", 5550 - 600, 4950); ok("別の計算", L - 525 * 2, 4950); ok("差 450", L - 5550, 450)
# 練習問題（図13）
ok("柱の内法 6,500", faces(0, G.QL, G.QC)[0], 6500); ok("壁の内法 7,000", faces(0, G.QL, G.QW)[0], 7000)


# 本文と図に書いた「式 ＝ 数」を、すべて計算し直す
def exprs(path):
    s = open(path, encoding="utf-8").read(); s = "\n".join(re.findall(r'"((?:[^"\\]|\\.)*)"', s))
    for a, b in (("＋", "+"), ("−", "-"), ("×", "*"), ("÷", "/"), ("＝", "="), (",", ""), (r"\times", "*"), ("**", ""), ("（", "("), ("）", ")")): s = s.replace(a, b)
    s = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"(\1)/(\2)", s)
    for m in re.finditer(r"(?<![A-Za-z\d.])((?:\(?\d+(?:\.\d+)?\)?\s*[-+*/]\s*)+\(?\d+(?:\.\d+)?\)?)\s*=\s*(\d+(?:\.\d+)?)", s):
        e = m.group(1)
        if e.count("(") == e.count(")"): yield e, float(m.group(2))


for f in ("doc.py", "figs.py"):
    for e, v in exprs(os.path.join(HERE, f)): ok(f"{f} の式 {e.strip()}", eval(e), v, 1e-9)
print(f"== 照合 {n}件 すべて一致")
