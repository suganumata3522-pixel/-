# -*- coding: utf-8 -*-
"""草案の「つなげる記事」と本文に出てくる *.html が、公開中の記事か、同時作成の草案に実在するかを調べる"""
import re, glob, os, subprocess, sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); S = "../../kouzou-site"
live = {os.path.basename(p)[:-5] for p in glob.glob(S + "/**/*.html", recursive=True)}
new = {p.split("/")[1] for p in glob.glob("d/*/doc.py")}
bad = 0
for d in sorted(glob.glob("d/*/doc.py")):
    slug = d.split("/")[1]
    t = subprocess.run([sys.executable, "dump.py", "d/" + slug], capture_output=True, text=True).stdout
    refs = set(re.findall(r"([a-z0-9][a-z0-9-]+)\.html", t)) - {slug}
    miss = sorted(r for r in refs if r not in live and r not in new)
    n = [r for r in refs if r in new and r not in live]
    print(f"{slug:<20} リンク{len(refs):>2}  新草案へ{len(n)}  見つからない: {miss or 'なし'}")
    bad += len(miss)
print("合計 見つからない", bad, "/ 既存記事", len(live))
