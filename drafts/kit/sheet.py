# -*- coding: utf-8 -*-
"""図の一覧シートを作る: python3 sheet.py <草案フォルダ> → <草案フォルダ>/sheet_1.png …（1枚に最大6点・2列）"""
import sys, os, glob
from PIL import Image, ImageDraw, ImageFont
d = sys.argv[1]; per = int(sys.argv[2]) if len(sys.argv) > 2 else 6
ps = sorted(glob.glob(os.path.join(d, "fig", "*.png"))); W = 940
for f in glob.glob(os.path.join(d, "sheet_*.png")): os.remove(f)
ft = ImageFont.truetype(os.path.join(os.environ.get("KF_FONTDIR") or os.path.expanduser("~/.fonts"), "NotoSansJP_700Bold.ttf"), 17)
for k in range(0, len(ps), per):
    ims = [(os.path.basename(p)[:-4], (lambda im: im.resize((W, round(im.height * W / im.width)), Image.LANCZOS))(Image.open(p).convert("RGB"))) for p in ps[k:k + per]]
    y = 0; pos = []
    for i in range(0, len(ims), 2):
        for j, (n, im) in enumerate(ims[i:i + 2]): pos.append((j * (W + 20), y, n, im))
        y += max(im.height for _, im in ims[i:i + 2]) + 44
    sh = Image.new("RGB", (W * 2 + 20, y), (150, 158, 166)); dr = ImageDraw.Draw(sh)
    for x, yy, n, im in pos: dr.text((x + 6, yy + 5), n, font=ft, fill=(255, 255, 255)); sh.paste(im, (x, yy + 30))
    out = os.path.join(d, "sheet_%d.png" % (k // per + 1)); sh.save(out); print(out, sh.size)
