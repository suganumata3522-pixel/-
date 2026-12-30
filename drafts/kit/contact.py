# -*- coding: utf-8 -*-
"""草案の図を1枚にまとめて見る: python3 contact.py <slug> …  → d/<slug>/contact.png（3列）"""
import sys, os, glob
from PIL import Image
for s in sys.argv[1:]:
    ps = sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "d", s, "fig", "*.png"))); W = 640; ims = []
    for p in ps: im = Image.open(p).convert("RGB"); ims.append(im.resize((W, round(im.height * W / im.width)), Image.LANCZOS))
    rows = [ims[i:i + 3] for i in range(0, len(ims), 3)]; H = sum(max(i.height for i in r) + 12 for r in rows); o = Image.new("RGB", (W * 3 + 24, H), (150, 158, 166)); y = 0
    for r in rows:
        for j, im in enumerate(r): o.paste(im, (j * (W + 12), y))
        y += max(i.height for i in r) + 12
    o.save(f"d/{s}/contact.png"); print(s, len(ps), o.size)
