#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
サイト内検索の索引（kouzou-site/js/main.js の ARTICLES 配列）を保守する。

・既存エントリの keywords は手で育てた資産なので保持する
・title は実際の <h1> に合わせて更新する
・索引に無いページは追加する（keywords は見出しから自動生成）
・実体が消えたページは索引から削除する
・最後に update-recent.py を動かし、トップページの「新着記事」も公開日の新しい順に入れ替える

記事を追加・改題したら必ず実行すること:
    python3 scripts/build-search-index.py
※ scripts/ は kouzou-site/ の外なので公開されない。
"""
import os, re, sys, glob, runpy, html as H

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kouzou-site"))
MAIN_JS = os.path.join(ROOT, "js", "main.js")
EXCLUDE = {"404.html", "tools-shop.html", "calc-tools-shop.html"}
KEEP_TITLE = {"articles/kabebairitsu.html"}   # 索引の題名を、<h1> と違う文にしているページ（上書きしない）

STOP = set("""とは なぜ どう こと もの ため よう これ それ この その どの 解説 意味 方法 違い 種類 一覧
について わかりやすく 図解 まとめ 構造設計ナビ 記事 ページ 目次 要点 使い方 考え方 求め方 選び方
注意点 ポイント 基礎知識 よくある質問 Q1 Q2 Q3 Q4 Q5 とは？""".split())


def text_of(x):
    return H.unescape(re.sub(r"<[^>]+>", "", x)).strip()


def page_title(s):
    m = re.search(r"<h1>(.*?)</h1>", s, re.S) or re.search(r"<title>([^<|]*)", s)
    return re.sub(r"\s+", " ", text_of(m.group(1))) if m else None


def auto_keywords(s, title):
    kw = []

    def add(w):
        w = w.strip(" 　・｜|/()（）「」【】、。,.？?")
        if 1 < len(w) <= 20 and w not in STOP and w not in kw:
            kw.append(w)

    for part in re.split(r"[？?｜|・／/、,：:（）()【】〜~　 ]+", title):
        add(part)
    art = re.search(r'<article class="article-main">(.*?)</article>', s, re.S)
    for h in re.findall(r"<h[23][^>]*>(.*?)</h[23]>", (art.group(1) if art else s), re.S)[:12]:
        for part in re.split(r"[？?｜|・／/、,：:（）()【】〜~　 ]+", text_of(h)):
            add(part)
    for sym in re.findall(r"[A-Za-z][A-Za-z0-9/·×²³⁴\-]{1,12}", title):
        add(sym)
    return " ".join(kw[:24])


def esc(x):
    return x.replace("\\", "\\\\").replace("'", "\\'")


def main():
    src = open(MAIN_JS, encoding="utf-8").read()
    m = re.search(r"var ARTICLES = \[.*?\n  \];", src, re.S)
    if not m:
        sys.exit("ERROR: ARTICLES 配列が見つかりません")

    old = {}
    order = []
    for e in re.finditer(r"\{\s*title:\s*'((?:[^'\\]|\\.)*)',\s*url:\s*'([^']*)',\s*keywords:\s*'((?:[^'\\]|\\.)*)'\s*\}", m.group(0)):
        t, u, k = e.group(1), e.group(2), e.group(3)
        old[u] = (t.replace("\\'", "'"), k.replace("\\'", "'"))
        order.append(u)

    # 索引に載せるべきページ
    pages = []
    for p in sorted(glob.glob(os.path.join(ROOT, "articles", "*.html"))):
        if os.path.basename(p) not in EXCLUDE:
            pages.append(("articles/" + os.path.basename(p), p))
    for p in sorted(glob.glob(os.path.join(ROOT, "tools", "*.html"))):
        if os.path.basename(p) not in EXCLUDE:
            pages.append(("tools/" + os.path.basename(p), p))
    for n in ("downloads.html",):
        p = os.path.join(ROOT, n)
        if os.path.exists(p):
            pages.append((n, p))
    want = dict(pages)

    added, retitled, removed = [], [], [u for u in order if u not in want]

    rows = []
    for u in order:                       # 既存の並び順を保つ
        if u not in want:
            continue
        s = open(want[u], encoding="utf-8").read()
        if re.search(r'<meta\s+name="robots"[^>]*noindex', s):
            removed.append(u)
            continue
        t_new = page_title(s) or old[u][0]
        if u in KEEP_TITLE:
            t_new = old[u][0]
        if t_new != old[u][0]:
            retitled.append((u, old[u][0], t_new))
        rows.append((t_new, u, old[u][1]))     # keywords は温存

    for u, p in pages:                    # 索引に無かったページを末尾に追加
        if u in old:
            continue
        s = open(p, encoding="utf-8").read()
        if re.search(r'<meta\s+name="robots"[^>]*noindex', s):
            continue
        t = page_title(s)
        if not t:
            continue
        rows.append((t, u, auto_keywords(s, t)))
        added.append((u, t))

    body = "\n".join("    { title: '%s', url: '%s', keywords: '%s' }%s"
                     % (esc(t), u, esc(k), "," if i < len(rows) - 1 else "")
                     for i, (t, u, k) in enumerate(rows))
    open(MAIN_JS, "w", encoding="utf-8").write(
        src[: m.start()] + "var ARTICLES = [\n" + body + "\n  ];" + src[m.end():])

    print("索引 %d → %d 件" % (len(order), len(rows)))
    print("\n■ 追加 %d 件" % len(added))
    for u, t in added:
        print("   + %-38s %s" % (u, t[:48]))
    print("\n■ タイトル更新 %d 件" % len(retitled))
    for u, a, b in retitled[:12]:
        print("   %s\n     旧 %s\n     新 %s" % (u, a[:56], b[:56]))
    if len(retitled) > 12:
        print("   … ほか %d 件" % (len(retitled) - 12))
    if removed:
        print("\n■ 削除 %d 件" % len(removed))
        for u in removed:
            print("   - %s" % u)

    print()
    runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "update-recent.py"), run_name="__main__")


if __name__ == "__main__":
    main()
