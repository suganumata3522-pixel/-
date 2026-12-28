# -*- coding: utf-8 -*-
"""草案の本文を順番どおりに文字で出す: python3 dump.py <草案フォルダ>   （表・囲み・数式・図の位置も出る。査読用）"""
import sys, glob, os
from docx import Document
from docx.oxml.ns import qn
d = Document(sorted(glob.glob(os.path.join(sys.argv[1], "草案_*.docx")))[0]); M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
def mt(e):
    t = e.tag
    if t == M + "f": return "(" + "".join(mt(c) for c in e.find(M + "num")) + ")/(" + "".join(mt(c) for c in e.find(M + "den")) + ")"
    if t == M + "rad": return "√(" + "".join(mt(c) for c in e.find(M + "e")) + ")"
    if t == M + "sSub": return "".join(mt(c) for c in e.find(M + "e")) + "_" + "".join(mt(c) for c in e.find(M + "sub"))
    if t == M + "sSup": return "".join(mt(c) for c in e.find(M + "e")) + "^" + "".join(mt(c) for c in e.find(M + "sup"))
    if t == M + "sSubSup": return "".join(mt(c) for c in e.find(M + "e")) + "_" + "".join(mt(c) for c in e.find(M + "sub")) + "^" + "".join(mt(c) for c in e.find(M + "sup"))
    if t == M + "t": return e.text or ""
    return "".join(mt(c) for c in e)
def para(p):
    o = ""
    for c in p:
        if c.tag == qn("w:r"):
            va = c.find(qn("w:rPr") + "/" + qn("w:vertAlign")); t = "".join(x.text or "" for x in c.findall(qn("w:t")))
            if va is not None: t = ("_{" if va.get(qn("w:val")) == "subscript" else "^{") + t + "}"
            for dp in c.iter("{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}docPr"): t += f"［図 {dp.get('name')}｜alt: {dp.get('descr')}］"
            o += t
        elif c.tag.startswith(M): o += "【数式】" + mt(c)
    return o
def walk(el, ind=""):
    for c in el:
        if c.tag == qn("w:p"):
            t = para(c).strip()
            st = c.find(qn("w:pPr") + "/" + qn("w:pStyle")); h = {"Heading1": "# ", "Heading2": "## ", "Heading3": "### "}.get(st.get(qn("w:val")) if st is not None else "", "")
            if t: print(ind + h + t)
        elif c.tag == qn("w:tbl"):
            rows = c.findall(qn("w:tr"))
            if len(rows) == 1 and len(rows[0].findall(qn("w:tc"))) == 1: print(ind + "┌囲み"); walk(rows[0].find(qn("w:tc")), ind + "│ "); print(ind + "└")
            else:
                for r in rows: print(ind + "｜" + "｜".join(" ".join(para(p) for p in tc.iter(qn("w:p"))).strip() for tc in r.findall(qn("w:tc"))) + "｜")
walk(d.element.body)
