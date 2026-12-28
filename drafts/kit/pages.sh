#!/bin/bash
# 使い方: bash pages.sh <草案フォルダ>   → <草案フォルダ>/pages/p-01.png … と一覧 pages/all_1.png（1枚に6ページ）
set -e; D=$(cd "$1" && pwd); rm -rf "$D/pages"; mkdir -p "$D/pages"; P=$(mktemp -d)
timeout 180 soffice -env:UserInstallation=file://$P --headless --convert-to pdf --outdir "$D/pages" "$D"/草案_*.docx >/dev/null 2>&1
mv "$D"/pages/*.pdf "$D/pages/doc.pdf"; pdftoppm -r 62 -png "$D/pages/doc.pdf" "$D/pages/p"; rm -rf "$P"
python3 -P - "$D" <<'PY'
import sys,glob,os
from PIL import Image
d=sys.argv[1]; ps=sorted(glob.glob(d+"/pages/p-*.png"))
for k in range(0,len(ps),6):
    im=[Image.open(p).convert("RGB") for p in ps[k:k+6]]; w,h=im[0].size; sh=Image.new("RGB",(w*3+20,h*((len(im)+2)//3)+10*((len(im)+2)//3-1)),(140,148,156))
    for i,x in enumerate(im): sh.paste(x,((i%3)*(w+10),(i//3)*(h+10)))
    o=f"{d}/pages/all_{k//6+1}.png"; sh.save(o); print(o,sh.size)
print("ページ数",len(ps))
PY
