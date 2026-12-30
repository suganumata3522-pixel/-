# -*- coding: utf-8 -*-
"""構造図 — 図と本文の寸法・符号・断面・鉄筋の照合（食い違いがないか）"""
import sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", ".."))
import figs
n = 0; T = open(os.path.join(HERE, "doc.py"), encoding="utf-8").read(); SVG = {k: re.sub(r"<[^>]+>", "｜", open(os.path.join(HERE, "fig", k + ".svg"), encoding="utf-8").read()) for k in (f.name for f in figs.F)}


def ok(name, a, b, tol=1e-9):
    global n
    n += 1; good = a == b if isinstance(a, (str, tuple)) else abs(a - b) <= tol; print(f"{'OK ' if good else '★NG'} {name}: {a} / {b}"); assert good, name


def has(where, *ws):
    """where='doc' か図の名前。その中に文字があるか"""
    global n
    for w in ws: n += 1; hit = w in (T if where == "doc" else SVG[where]); print(f"{'OK ' if hit else '★NG'} {where} に「{w}」"); assert hit, (where, w)


# 例の建物：スパン・階高・梁の下の高さ
ok("スパン X1-X2", figs.XS[1] - figs.XS[0], 7); ok("スパン X2-X3", figs.XS[2] - figs.XS[1], 7); h1, h2 = figs.LV["F2"] - figs.LV["F1"], figs.LV["FR"] - figs.LV["F2"]; ok("1階の階高", h1, 4.0); ok("2階の階高", h2, 3.6, 1e-9)
bw, bh = figs.MEM["G1"]; ok("G1 幅", bw, 400); ok("G1 せい", bh, 700); ok("梁の下 3.3 m", round(h1 - bh / 1000, 6), 3.3); ok("別の求め方（mm）", 4000 - 700, 3300)
has("doc", "階高（床から上の階の床までの高さ）が1階で 4.0 m、2階で 3.6 m", "4.0 − 0.7 ＝ **3.3 m**", "幅 400 mm、せい 700 mm", "**7 m** とわかります"); has("kzz05_jikugumi", "4.0 m", "3.6 m", "7 m", "2G1", "EW18"); has("kzz08_tsuiseki", "3.3 m", "スパンは 7 m", "幅 400 mm、せい 700 mm")
# 鉄筋：端部は上端筋が多く、中央は下端筋が多い
(t1, b1), (t2, b2) = figs.REB["端部"], figs.REB["中央"]; assert t1 > b1 and b2 > t2; n += 1; ok("端部", (t1, b1), (4, 3)); ok("中央", (t2, b2), (3, 4))
has("kzz06_list", "4-D25", "3-D25", "D13@200", "400", "700", "H-400×200×8×13"); has("kzz08_tsuiseki", "上端筋 4-D25", "下端筋 3-D25", "D13@200"); has("kzz11_machigai", "3-D25", "4-D25", "G1 中央の断面"); has("doc", "端部の上端筋は 4-D25、下端筋は 3-D25、あばら筋は D13@200")
# D25 を4本並べても幅 400 mm に納まるか（かぶり 40、あばら筋 13、主筋の外径 28 と仮定した目安）
gap = (400 - 2 * (40 + 13) - 4 * 28) / 3; print("   鉄筋のあき 約", round(gap, 1), "mm"); assert gap > 1.5 * 25; n += 1
ok("H形鋼の表記", "H-%d×%d×%d×%d" % figs.HS, "H-400×200×8×13"); ok("EW18 = 180 mm", 18 * 10, 180)
# 食い違いの例（図10）
ok("梁せいの差 50 mm", 750 - 700, 50); has("kzz10_shougou", "750", "700", "50 mm")
# 練習問題（図12）
g = figs.QM["X", 0]; ok("（1）符号", g, "G1"); ok("（1）断面", figs.QL[g], (400, 750)); g = figs.QM["Y", 1]; ok("（2）符号", g, "G4"); ok("（2）断面", figs.QL[g], (450, 750)); ok("（2）長さ", figs.QY[1] - figs.QY[0], 7); ok("（3）内法", round(figs.QX[1] - figs.QX[0] - figs.QC / 1000, 6), 7.3); ok("（3）本文の式", round(8 - 0.35 * 2, 6), 7.3); ok("柱の半分", 0.7 / 2, 0.35)
has("doc", "符号は **G1**、断面は幅 400 mm × せい 750 mm", "符号は **G4**、断面は幅 450 mm × せい 750 mm", "8 − 0.35 × 2 ＝ **7.3 m**"); has("kzz12_mondai", "8 m", "6 m", "7 m", *["%d × %d" % v for v in figs.QL.values()])
assert {v for v in figs.QM.values()} | {"B1"} == set(figs.QL); n += 1
print(f"== 照合 {n}件 すべて一致")
