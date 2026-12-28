# -*- coding: utf-8 -*-
"""納品した草案の Word を全部開き、図の数・図番号・置き忘れ・画像の抜けを点検する"""
import glob, os, re, zipfile
from docx import Document
os.chdir(os.path.dirname(os.path.abspath(__file__))); D = "../"; n = 0; bad = 0; tot = 0
for p in sorted(glob.glob("d/*/doc.py")):
    slug = p.split("/")[1]; g = D + re.search(r'Doc\(__file__, "([^"]+)"', open(p, encoding="utf-8").read()).group(1) + ".docx"
    if not os.path.exists(g): print("★ 納品なし", slug); bad += 1; continue
    d = Document(g); z = zipfile.ZipFile(g); media = [m for m in z.namelist() if m.startswith("word/media/")]
    t = [q.text for q in d.paragraphs]
    for tb in d.tables:
        for r in tb.rows:
            for c in r.cells: t += [q.text for q in c.paragraphs]
    T = "\n".join(t); caps = [int(m) for m in re.findall(r"^図(\d+)　", T, re.M)]; svg = len(glob.glob(D + f"figures/{slug}/*.svg"))
    ref = {int(m) for m in re.findall(r"図(\d+)", T)}; warn = []
    if caps != list(range(1, len(caps) + 1)): warn.append(f"図番号の並び {caps}")
    if ref - set(caps): warn.append(f"ない図を参照 {sorted(ref - set(caps))}")
    if not (len(caps) == len(media) == svg): warn.append(f"図{len(caps)} 画像{len(media)} SVG{svg}")
    for w in ("★", "TODO", "TBD", "kit/", "/tmp/", "sheet_", "figs.py", "**", "^{", "_{"):
        if w in T: warn.append(f"残り文字 {w}×{T.count(w)}")
    H = [q.text for q in d.paragraphs if q.style.name.startswith("Heading")]
    for w in ("練習問題", "よくある質問", "まとめ", "参考文献"):
        if not any(w in h for h in H): warn.append("見出しなし " + w)
    n += 1; tot += len(caps); bad += bool(warn); print(f"{'★' if warn else 'OK'} {slug:<20} 図{len(caps)} {os.path.getsize(g)//1024}KB {'; '.join(warn)}")
print("草案", n, "本／図 合計", tot, "点／要確認", bad)
