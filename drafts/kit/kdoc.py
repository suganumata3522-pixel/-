# -*- coding: utf-8 -*-
"""草案 Word を組み立てるキット。本文中で **太字**、R_A・M_{max}・6^2 の下付き/上付きが使える。"""
import os, re, sys, glob, datetime
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import OxmlElement, parse_xml
import tex

KIT = os.path.dirname(os.path.abspath(__file__)); SITE = os.path.join(KIT, "..", "..", "kouzou-site", "articles")
JP = "游ゴシック"; rgb = lambda h: RGBColor.from_string(h)
NAVY, TEAL, RED, OR, SL, GR = "16365A", "00665C", "BF3A22", "B24D0C", "46607A", "6B7682"
TONE = {"t": ("ECF5F8", "007B72", TEAL), "o": ("FDF2E9", "D35F14", OR), "r": ("FCEFEB", "BF3A22", RED), "n": ("EEF3F8", "16365A", NAVY), "g": ("F4F5F7", "8A93A0", GR)}
_INL = re.compile(r"(\*\*.+?\*\*)")


def _segs(s):
    out, i, buf = [], 0, ""
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s) and s[i + 1] in "_^*": buf += s[i + 1]; i += 2; continue
        if c in "_^" and i + 1 < len(s):
            if buf: out.append((buf, "n")); buf = ""
            if s[i + 1] == "{": j = s.index("}", i); t = s[i + 2:j]; i = j + 1
            else: t = s[i + 1]; i += 2
            out.append((t, "sub" if c == "_" else "sup")); continue
        buf += c; i += 1
    if buf: out.append((buf, "n"))
    return out


class Doc:
    """d = Doc(__file__, '草案_単純梁', 'タイトル', slug='tanjun-bari', cat='構造力学の基礎')"""
    def __init__(self, here, filename, title, slug, cat, date="2026年12月28日"):
        self.dir = os.path.dirname(os.path.abspath(here)); self.figdir = os.path.join(self.dir, "fig"); self.filename, self.title, self.slug, self.cat = filename, title, slug, cat
        d = self.d = Document(); sec = d.sections[0]; sec.page_width, sec.page_height = Cm(21), Cm(29.7)
        sec.top_margin = sec.bottom_margin = Cm(1.8); sec.left_margin = sec.right_margin = Cm(2.1)
        st = d.styles["Normal"]; st.font.name = JP; st.font.size = Pt(10.5); st.element.rPr.rFonts.set(qn("w:eastAsia"), JP); st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing = 1.3
        for nm, sz, col, b4, af in (("Heading 1", 18, NAVY, 0, 3), ("Heading 2", 14, NAVY, 18, 7), ("Heading 3", 11.5, OR, 12, 4)):
            h = d.styles[nm]; h.font.name = JP; h.font.size = Pt(sz); h.font.bold = True; h.font.italic = False; h.font.color.rgb = rgb(col); rf = h.element.get_or_add_rPr().get_or_add_rFonts()
            for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"): rf.set(qn(a), JP)
            for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
                if rf.get(qn(a)) is not None: del rf.attrib[qn(a)]
            h.paragraph_format.space_before = Pt(b4); h.paragraph_format.space_after = Pt(af); h.paragraph_format.keep_with_next = True
        cp = d.core_properties; cp.author = cp.last_modified_by = "構造設計ナビ"; cp.title = title; cp.comments = ""; cp.keywords = ""
        t0 = datetime.datetime(2026, 12, 28, 9, 0, 0); cp.created = cp.modified = t0
        self.nfig = self.nh2 = self.nstep = 0; self.used, self.text, self.marks, self.linkslugs = [], [], set(), []
        self.need_seo = date != "2026年12月28日"; self.seo_ = None; self.h2s, self.alts, self.leads, self.faqs = [], [], [], []
        self._run(d.add_paragraph(style="Heading 1"), title, None); p = d.add_paragraph(); p.paragraph_format.space_after = Pt(8)
        self._run(p, f"記事草案 ／ 構造設計ナビ　{date}　｜　想定カテゴリ：{cat}　｜　スラッグ案：{slug}.html", 9, GR)

    # ---- 内部 ----
    def _run(self, p, s, size=10.5, color=None, bold=False, track=True):
        s = str(s)
        if track: self.text.append(re.sub(r"\*\*", "", s))
        for chunk in _INL.split(s):
            if not chunk: continue
            b = bold
            if chunk.startswith("**") and chunk.endswith("**") and len(chunk) > 4: chunk = chunk[2:-2]; b = True
            for t, k in _segs(chunk):
                r = p.add_run(t); r.font.name = JP; rf = r._element.get_or_add_rPr().get_or_add_rFonts()
                for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"): rf.set(qn(a), JP)
                if size: r.font.size = Pt(size)
                if b: r.font.bold = True
                if color: r.font.color.rgb = rgb(color)
                if k == "sub": r.font.subscript = True
                if k == "sup": r.font.superscript = True
        return p

    def _cellbox(self, tone, container=None):
        fill, bar, _ = TONE[tone]; t = self.d.add_table(rows=1, cols=1); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False; c = t.rows[0].cells[0]; c.width = Cm(16.8); t.columns[0].width = Cm(16.8)
        pr = c._tc.get_or_add_tcPr(); pr.append(parse_xml(f'<w:tcBorders {nsdecls("w")}><w:top w:val="nil"/><w:left w:val="single" w:sz="36" w:space="0" w:color="{bar}"/><w:bottom w:val="nil"/><w:right w:val="nil"/></w:tcBorders>'))
        pr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{fill}"/>')); pr.append(parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="110" w:type="dxa"/><w:left w:w="200" w:type="dxa"/><w:bottom w:w="110" w:type="dxa"/><w:right w:w="160" w:type="dxa"/></w:tcMar>'))
        c.paragraphs[0].paragraph_format.space_after = Pt(3); return c

    def _gap(self, pt=5): p = self.d.add_paragraph(); p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = Pt(pt); return p

    def _fill(self, c, label, lines, tone, size=10, bullets=False):
        p = c.paragraphs[0]; first = True
        if label: self._run(p, label, 10.5, TONE[tone][2], True); p.paragraph_format.keep_with_next = True; first = False
        for ln in lines:
            q = p if first else c.add_paragraph(); first = False; q.paragraph_format.space_after = Pt(2.5); q.paragraph_format.line_spacing = 1.35
            if isinstance(ln, tuple): self._omml(q, ln[1]); continue
            if bullets: q.paragraph_format.left_indent = Cm(0.45); q.paragraph_format.first_line_indent = Cm(-0.45); ln = "・" + ln
            self._run(q, ln, size)

    def _omml(self, p, latex):
        x = parse_xml('<m:oMathPara xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><m:oMath>%s</m:oMath></m:oMathPara>' % tex.omml(tex.parse(latex)))
        p._p.append(x); self.text.append(tex.plain(tex.parse(latex)))

    # ---- 本文の部品 ----
    def memo(self, lines, label="この草案について（記事には載せないメモ）"):
        """先頭の灰色メモ（書く理由・ねらい・他サイトとの違い・要確認事項）。読者には見せない内容はここだけに書く"""
        self._fill(self._cellbox("g"), label, lines, "g", 9.5, True); self._gap(8); self.marks.add("memo"); return self
    def seo(self, main, sub, title, desc, intent, answer, split, inbound, plus=None):
        """SEO設計（運営者向け。記事には載せない）。memo の直後に置く。
        main=主な検索語（半角スペース区切り。例 "kN kg 換算"） sub=[関連する検索語] title=titleタグ（20〜32字。サイト名は付けない） desc=説明文（90〜130字）
        intent=検索する人が知りたいこと answer=冒頭で返す答え（40〜120字。リードの1文目か早見表と同じ内容） split=既存記事とのすみ分け
        inbound=[(既存記事のスラッグ, 置く場所, リンクの文字)] 3件以上 plus=[公開時にさらにできること]"""
        self.seo_ = dict(main=main, sub=list(sub), title=title, desc=desc, answer=answer, inbound=list(inbound))
        L = [f"**主な検索語**：{main}", "**関連する検索語**：" + "／".join(sub), f"**title タグ**：{title}｜構造設計ナビ", f"**説明文（description）**：{desc}", f"**検索する人が知りたいこと**：{intent}",
             f"**冒頭で返す答え**：{answer}", f"**既存記事とのすみ分け**：{split}"] + [f"**内部リンクを足す記事**：{s}.html の{w}に「{a}」" for s, w, a in inbound] + [f"**公開時の追加案**：{x}" for x in (plus or [])]
        L = [x.replace("_", "\\_").replace("^2", "^{2}") for x in L]; self._fill(self._cellbox("t"), "SEO設計（記事には載せないメモ）", L, "t", 9.5, True); self._gap(8); self.marks.add("seo"); return self

    def _seo_check(self):
        """SEO設計と本文が合っているかの検査。戻り値=問題の並び"""
        if not self.need_seo: return []
        if not self.seo_: return ["SEO設計（d.seo）がない"]
        e = self.seo_; m = []; wid = lambda t: sum(1 if ord(c) > 0x2E7F or c in "…–—" else 0.5 for c in t); norm = lambda t: re.sub(r"[\s\^_{}＊*]", "", str(t)).replace("²", "2").replace("³", "3").replace("／", "/").lower(); ks = [norm(k) for k in e["main"].split()]
        if not 20 <= wid(e["title"]) <= 32: m.append(f"SEO title は全角20〜32字（いま{wid(e['title']):g}）")
        if not 90 <= len(e["desc"]) <= 130: m.append(f"SEO 説明文は90〜130字（いま{len(e['desc'])}）")
        if not 40 <= len(e["answer"]) <= 120: m.append(f"SEO 冒頭の答えは40〜120字（いま{len(e['answer'])}）")
        for nm, t in (("title", e["title"]), ("見出し1(H1)", self.title), ("説明文", e["desc"]), ("リード1段落目", self.leads[0] if self.leads else ""), ("H2見出しのどれか", " ".join(self.h2s)), ("図の alt のどれか", " ".join(self.alts)), ("よくある質問", " ".join(q + a for q, a in self.faqs))):
            miss = [k for k in ks if k not in norm(t)]
            if miss: m.append(f"SEO 主な検索語「{'・'.join(miss)}」が {nm} にない")
        used = norm("".join(self.text)); no = [k for k in e["sub"] if not all(norm(x) in used for x in k.split())]
        if len(no) > max(1, len(e["sub"]) * 0.2): m.append("SEO 関連語が本文に出てこない: " + "／".join(no))
        if len(e["inbound"]) < 3: m.append("SEO 内部リンクを足す既存記事が3件未満")
        for s, _, _ in e["inbound"]:
            if not os.path.exists(os.path.join(SITE, s + ".html")): m.append(f"SEO 内部リンク元が存在しない: {s}.html")
        if len(set(self.h2s)) != len(self.h2s): m.append("同じ見出し(H2)が2つある")
        if len(self.faqs) < 5: m.append("よくある質問が5問未満")
        if len(set(self.alts)) != len(self.alts): m.append("同じ alt の図がある")
        return m

    def route(self, prev, now, nxt):
        """学ぶ順番の帯。prev/nxt は記事名（文字列）。例: d.route('反力の求め方', '単純梁', '張り出し梁とゲルバー梁')"""
        c = self._cellbox("n"); p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
        self._run(p, "学ぶ順番　", 9.5, GR); self._run(p, prev + "　→　", 10, SL); self._run(p, now, 11, TEAL, True); self._run(p, "　→　" + nxt, 10, SL); self._gap(6); self.marks.add("route"); return self
    def lead(self, *ps):
        for s in ps: self._run(self.d.add_paragraph(), s); self.leads.append(s)
        self.marks.add("lead"); return self
    def points(self, items, label="この記事の要点"): self._fill(self._cellbox("t"), label, items, "t", 10.5, True); self._gap(4); self.marks.add("points"); return self
    def h2(self, s):
        self.nh2 += 1; self.h2s.append(s); p = self.d.add_paragraph(style="Heading 2"); pPr = p._p.get_or_add_pPr()
        pPr.append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:left w:val="single" w:sz="36" w:space="6" w:color="16365A"/></w:pBdr>')); pPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="EEF3F8"/>'))
        self._run(p, " " + s, None); return self
    def h3(self, s): self._run(self.d.add_paragraph(style="Heading 3"), s, None); return self
    def p(self, *ps):
        for s in ps: self._run(self.d.add_paragraph(), s)
        return self
    def ul(self, items):
        for s in items: p = self.d.add_paragraph(); p.paragraph_format.left_indent = Cm(0.75); p.paragraph_format.first_line_indent = Cm(-0.45); p.paragraph_format.space_after = Pt(3); self._run(p, "・" + s)
        return self
    def ol(self, items):
        for i, s in enumerate(items, 1): p = self.d.add_paragraph(); p.paragraph_format.left_indent = Cm(0.95); p.paragraph_format.first_line_indent = Cm(-0.75); p.paragraph_format.space_after = Pt(3); self._run(p, f"（{i}）", bold=True, color=NAVY, track=False); self._run(p, s)
        return self

    def fig(self, name, caption, alt=None):
        """図。caption は「図N　」を自動で付ける。alt は画像の説明（記事の alt にそのまま使う）"""
        path = os.path.join(self.figdir, name + ".png")
        if not os.path.exists(path): raise FileNotFoundError(path)
        self.nfig += 1; self.used.append(name); p = self.d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(3); p.paragraph_format.keep_with_next = True; p.paragraph_format.line_spacing = 1.0
        self.alts.append(alt or caption); sh = p.add_run().add_picture(path, width=Cm(15.8)); dp = sh._inline.docPr; dp.set("descr", alt or caption); dp.set("name", name)
        c = self.d.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.CENTER; c.paragraph_format.space_after = Pt(11); self._run(c, f"図{self.nfig}　{caption}", 9, SL); return self

    def eq(self, latex, note=None, tone="n"):
        """中央に大きめの数式（Word の数式）。note は小さな説明"""
        c = self._cellbox(tone); p = c.paragraphs[0]; self._omml(p, latex)
        if note: q = c.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER; q.paragraph_format.space_after = Pt(0); self._run(q, note, 9, SL)
        self._gap(6); return self

    def step(self, title, *ps):
        """計算手順。STEP 番号は自動。例題ごとに reset_step()"""
        self.nstep += 1; p = self.d.add_paragraph(); p.paragraph_format.space_before = Pt(8); p.paragraph_format.space_after = Pt(3); p.paragraph_format.keep_with_next = True
        self._run(p, f" STEP {self.nstep} ", 9.5, "FFFFFF", True, track=False); p.runs[-1]._element.get_or_add_rPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="007B72"/>')); self._run(p, "　" + title, 11.5, NAVY, True)
        for s in ps:
            q = self.d.add_paragraph(); q.paragraph_format.left_indent = Cm(0.5)
            if isinstance(s, tuple): self._omml(q, s[1])
            else: self._run(q, s)
        return self
    def reset_step(self): self.nstep = 0; return self
    def box(self, label, lines, tone="o"):
        """囲み。tone: o=注意 r=誤り・危険 t=まとめ・コツ n=補足。lines に ('eq', latex) を混ぜると数式になる"""
        self._fill(self._cellbox(tone), label, [lines] if isinstance(lines, str) else lines, tone, 10); self._gap(6); return self
    def quiz(self, lines, label="練習問題"): self._fill(self._cellbox("o"), label, [lines] if isinstance(lines, str) else lines, "o", 10.5); self._gap(5); self.marks.add("quiz"); return self
    def answer(self, lines, label="解答"): self._fill(self._cellbox("t"), label, [lines] if isinstance(lines, str) else lines, "t", 10.5); self._gap(6); self.marks.add("answer"); return self

    def table(self, header, rows, widths=None, size=9.5, first_left=True):
        t = self.d.add_table(rows=1, cols=len(header)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False; widths = widths or [16.8 / len(header)] * len(header)
        t._tbl.tblPr.append(parse_xml(f'<w:tblBorders {nsdecls("w")}>' + "".join(f'<w:{a} w:val="single" w:sz="4" w:space="0" w:color="C8D3DE"/>' for a in ("top", "left", "bottom", "right", "insideH", "insideV")) + '</w:tblBorders>'))
        def put(c, s, r, i, hd):
            pr = c._tc.get_or_add_tcPr(); fill = "16365A" if hd else ("F3F8FA" if r % 2 else None)
            if fill: pr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{fill}"/>'))
            p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(1); p.paragraph_format.space_before = Pt(1); p.paragraph_format.line_spacing = 1.25
            if hd or i > 0 or not first_left: p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            if isinstance(s, tuple): self._omml(p, s[1])
            else: self._run(p, s, size, "FFFFFF" if hd else None, hd or (i == 0 and first_left))
        for i, h in enumerate(header): put(t.rows[0].cells[i], h, 0, i, True)
        t.rows[0]._tr.get_or_add_trPr().append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
        for r, row in enumerate(rows):
            assert len(row) == len(header), ("表の列数が合わない", row); rw = t.add_row(); rw._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
            for i, v in enumerate(row): put(rw.cells[i], v, r, i, False)
        for i, w in enumerate(widths):
            t.columns[i].width = Cm(w)
            for row in t.rows: row.cells[i].width = Cm(w)
        self._gap(9); return self

    def faq(self, qa):
        self.h2("よくある質問")
        for i, (q, a) in enumerate(qa, 1): self.h3(f"Q{i}. {q}"); self._run(self.d.add_paragraph(), a)
        self.marks.add("faq"); self.nfaq = len(qa); self.faqs = [(str(q), str(a)) for q, a in qa]; return self
    def summary(self, items): self.h2("まとめ"); self.ul(items); self.marks.add("summary"); return self
    def refs(self, items): self.h2("参考文献（案）"); self.ul(items); self.marks.add("refs"); return self
    def notice(self, text):
        """記事末尾の「ご利用にあたって」"""
        self.box("ご利用にあたって", text, "n"); self.marks.add("notice"); return self
    def links(self, items):
        """[(スラッグ, 記事名, つなぐ理由)]。まだ無い記事はスラッグの先頭に '新:' を付ける（同時に出す草案）"""
        self.h2("つなげる記事（相互リンク案）"); rows = []
        for s, n, w in items:
            new = s.startswith("新:"); sl = s[2:] if new else s; self.linkslugs.append((sl, new)); rows.append([n, sl + ".html" + ("（同時作成の草案）" if new else ""), w])
        self.table(["記事", "スラッグ", "つなぐ理由"], rows, [6.6, 5.0, 5.2], 9); self.marks.add("links"); return self
    def pagebreak(self): self.d.add_page_break(); return self

    # ---- 書き出しと検査 ----
    def save(self):
        out = os.path.join(self.dir, self.filename + ".docx"); self.d.save(out); msg = []
        for k, n in dict(memo="草案メモ", route="学ぶ順番(route)", lead="リード", points="要点", quiz="練習問題", answer="解答", faq="よくある質問", summary="まとめ", refs="参考文献", links="相互リンク", notice="ご利用にあたって").items():
            if k not in self.marks: msg.append(f"{n} がない")
        if self.nfig < 10: msg.append(f"図が {self.nfig} 点（10点以上にする）")
        made = {os.path.basename(p)[:-4] for p in glob.glob(os.path.join(self.figdir, "*.png"))}; un = made - set(self.used)
        if un: msg.append("作ったのに使っていない図: " + ", ".join(sorted(un)))
        if len(set(self.used)) != len(self.used): msg.append("同じ図を2回使っている")
        for sl, new in self.linkslugs:
            ex = os.path.exists(os.path.join(SITE, sl + ".html"))
            if not new and not ex: msg.append(f"リンク先が存在しない: {sl}.html")
            if new and ex: msg.append(f"既にある記事に 新: が付いている: {sl}")
        body = "\n".join(self.text)
        for s in re.split(r"[。\n]", body):
            if len(s) > 85: msg.append(f"一文が長い({len(s)}字): {s[:42]}…")
        for w in ("一目瞭然", "TODO", "XXX", "〜かもしれません", "検索ボリューム", "月間検索"):
            if w in body: msg.append(f"使わない語: {w}")
        msg += self._seo_check()
        n = len(re.sub(r"\s", "", body)); print(f"{'  OK  ' if not msg else ' ★NG '}{os.path.basename(out)}  図{self.nfig}点  見出し{self.nh2}  約{n}字  {os.path.getsize(out) // 1024}KB")
        for m in msg: print("        - " + m)
        return 1 if msg else 0
