# -*- coding: utf-8 -*-
"""仕上げ: python3 finalize.py <草案フォルダ> <配置先>  PNG を減色で軽くし、doc.py を作り直し、個人情報・パスの混入を調べ、docx と SVG を配置する"""
import sys, os, glob, shutil, subprocess, zipfile
from PIL import Image
src, dst = os.path.abspath(sys.argv[1]), sys.argv[2]; slug = os.path.basename(src)
bak = os.path.join(src, "fig_full"); os.makedirs(bak, exist_ok=True); b0 = b1 = 0
for p in glob.glob(os.path.join(src, "fig", "*.png")):
    q = os.path.join(bak, os.path.basename(p))
    im = Image.open(p)
    if im.mode != "P": shutil.copy2(p, q)
    im = Image.open(q).convert("RGB"); b0 += os.path.getsize(q); im.quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(p, optimize=True); b1 += os.path.getsize(p)
r = subprocess.run([sys.executable, "doc.py"], cwd=src, capture_output=True, text=True); out = (r.stdout + r.stderr).strip()
docx = glob.glob(os.path.join(src, "草案_*.docx"))[0]
# 混入を調べる語。個人名や社名は公開しないよう、この場所の ng_words.local.txt（1行1語。保存の対象外）から読む
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ng_words.local.txt")
if not os.path.exists(W): print("※ ng_words.local.txt がありません。個人名の検査はしていません")
NG = ["/tmp/", "scratchpad", "Users\\", "Dropbox"] + ([w.strip() for w in open(W, encoding="utf-8") if w.strip()] if os.path.exists(W) else [])
z = zipfile.ZipFile(docx); hits = sorted({(n, w) for n in z.namelist() if n.endswith((".xml", ".rels")) for w in NG if w in z.read(n).decode("utf-8", "ignore")})
os.makedirs(os.path.join(dst, "figures", slug), exist_ok=True); shutil.copy2(docx, dst)
for p in glob.glob(os.path.join(src, "fig", "*.svg")): shutil.copy2(p, os.path.join(dst, "figures", slug))
print(f"{slug:<22} {out.splitlines()[0] if out else '?'}  画像 {b0 // 1024}→{b1 // 1024}KB  混入: {hits or 'なし'}")
for l in out.splitlines()[1:]: print("    ", l)
