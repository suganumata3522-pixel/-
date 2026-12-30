# -*- coding: utf-8 -*-
"""ks.py（鉄骨の部品）の見本。python3 ks_figs.py → samples/ks_out/*.png と ks_sheet.png"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
from kf import *; from kb import *; from ks import *
F = []
f = Fig("ks01_conn", 470, "conn(...) で、柱と梁の接合部を描きます。", "kind で通し・内・外ダイアフラムを切り替えます。赤い所が完全溶込み溶接です。")
for p, k in zip(f.panels(["through 通し", "inner 内", "outer 外"], ["t", "n", "n"]), ("through", "inner", "outer")): conn(f, p.cx, 160, 84, 150, 9, L=78 if k != "outer" else 56, kind=k, up=62, dn=62)
F.append(f)
f = Fig("ks02_bolt", 430, "bolt(...) で、締めたボルトを横から描きます。", "hex＝六角頭、tor＝トルシア形（tail=True で先端を残す）、nuts=2 で二重ナットです。")
for p, kw in zip(f.panels(["hex（F10T）", "tor 締める前", "tor 締めた後", "plain 二重ナット"], "nntn", gap=16, size=19), (dict(kind="hex", gap=3), dict(kind="tor", tail=True, gap=3), dict(kind="tor", gap=3), dict(kind="plain", nuts=2, gap=1))):
    for j, h in enumerate((22, 26, 22)): f.rect(p.x0 + 14, 150 + sum((22, 26, 22)[:j]), p.w - 28, h, (STEEL, PL, STEEL)[j], "navy", 2)
    bolt(f, p.cx, 150, 220, 26, **kw)
F.append(f)
f = Fig("ks03_weld", 470, "fillet と groove で、溶接の断面を描きます。", "溶接の色は WELD。backing=True で裏当て金、weld=False で溶接前です。")
a, b, c = f.panels(["fillet 隅肉（T継手）", "groove V・裏当て金", "groove レ・X・K・I"], ["n", "n", "n"], [0.8, 1, 1.2])
f.rect(a.cx - 90, 230, 180, 26, STEEL, "navy", 2); f.rect(a.cx - 11, 110, 22, 120, STEEL, "navy", 2); fillet(f, a.cx + 11, 230, 28, "ne"); fillet(f, a.cx - 11, 230, 28, "nw")
groove(f, b.cx, 130, 44, "V", L=120, gap=10, backing=True); groove(f, b.cx, 270, 44, "V", L=120, gap=10, weld=False, backing=True)
for i, k in enumerate(("レ", "X", "K", "I")): groove(f, c.cx + 20, 86 + i * 74, 34 if k != "I" else 14, k, L=110, gap=8, face=3 if k != "I" else 0); f.t(c.x0 + 20, 102 + i * 74, k, 19, "navy", True)
F.append(f)
f = Fig("ks04_base", 480, "colside・concrete・anchor・rebar で、柱脚を描きます。", "end で定着板とかぎ形、nuts でナットの数を変えます。")
for p, en in zip(f.panels(["定着板（plate）", "かぎ形（hook）"]), ("plate", "hook")):
    x = p.cx; concrete(f, x - 150, 214, 300, 176); f.rect(x - 96, 202, 192, 12, "#d9d3c4", "navy", 1.6); f.rect(x - 92, 188, 184, 14, PL, "navy", 2); colside(f, x, 84, 188, 90, cutb=False)
    for q in (-68, 68): anchor(f, x + q, 188, 330, 10, en)
    rebar(f, [(x - 138, 226), (x - 138, 380), (x + 138, 380), (x + 138, 226)])
F.append(f)
f = Fig("ks05_sec", 420, "断面の部品：boxsec・pipesec・chansec・angsec・hsec。", "bolts は正面から見たボルト（hex・tor・hole・dot）です。")
ps = f.panels(["角形鋼管", "鋼管", "溝形鋼", "山形鋼", "ボルト"], "nnnnt", gap=14, size=19); boxsec(f, ps[0].cx, 190, 130, 130, 9); pipesec(f, ps[1].cx, 190, 130, 8); chansec(f, ps[2].cx - 36, 190, 150, 72, 9, 12); angsec(f, ps[3].cx - 50, 246, 100, 100, 10)
for i, k in enumerate(("hex", "tor", "hole", "dot")): bolts(f, [ps[4].cx - 30], [110 + i * 56], 12, k); f.t(ps[4].cx + 4, 110 + i * 56, k, 17, "slate", a="l")
F.append(f)
f = Fig("ks06_sym", 400, "weldsym で、溶接記号の基本形を描きます。", "where で矢の側・反対側・両側、around で全周、field で現場溶接を表します。")
a, b = f.panels(["両側すみ肉", "現場・全周・尾"]); 
for p, kw in ((a, dict(where="both", size="6")), (b, dict(where="arrow", size="8", field=True, around=True, tail="尾"))): f.rect(p.cx - 140, 250, 190, 22, STEEL, "navy", 2); f.rect(p.cx - 56, 140, 20, 110, STEEL, "navy", 2); fillet(f, p.cx - 36, 250, 18, "ne"); fillet(f, p.cx - 56, 250, 18, "nw"); weldsym(f, p.cx - 26, 240, p.cx + 40, 170, 110, **kw)
F.append(f)
if __name__ == "__main__":
    out = os.path.join(HERE, "ks_out"); render(F, out, 1); from PIL import Image; import glob
    ims = [Image.open(q).convert("RGB") for q in sorted(glob.glob(out + "/ks*.png"))]; W2 = 700; ims = [i.resize((W2, round(i.height * W2 / i.width))) for i in ims]; rows = [ims[i:i + 2] for i in range(0, len(ims), 2)]; H = sum(max(i.height for i in r) + 10 for r in rows); o = Image.new("RGB", (W2 * 2 + 10, H), (150, 158, 166)); y = 0
    for r in rows:
        for j, im in enumerate(r): o.paste(im, (j * (W2 + 10), y))
        y += max(i.height for i in r) + 10
    o.save(os.path.join(HERE, "ks_sheet.png")); print(o.size)
