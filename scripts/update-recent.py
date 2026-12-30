#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
トップページの「新着記事」を、公開日の新しい順に6件で作り直す。

・公開日・題名・カテゴリは、各記事の HTML（構造化データの datePublished、<h1>、カテゴリの札）から取る
・同じ日に公開した記事は、sitemap.xml で後ろにあるもの（あとから足したもの）を先に出す
・トップページの更新日（sitemap.xml）も、いちばん新しい公開日に合わせる

記事を足したときに実行する scripts/build-search-index.py から、いっしょに動く。これだけを動かすときは:
    python3 scripts/update-recent.py
※ scripts/ は kouzou-site/ の外なので公開されない。
"""
import glob, html, os, re, sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kouzou-site"))
N = 6                                   # 出す件数
SPEED = 400                             # 読む速さ（1分あたりの文字数）
COLORS = ["thumb-blue", "thumb-teal", "thumb-orange", "thumb-purple"]   # 並び順に使う。隣どうしが同じ色にならない

# 札の表示名と、絵文字（下の CARD に書いていない記事に使う）
CATS = {
    "構造力学の基礎": ("構造力学の基礎", "📐"), "鉄筋コンクリート造（RC造）": ("RC造", "🧱"), "鉄筋コンクリート造": ("RC造", "🧱"),
    "鉄骨造（S造）": ("鉄骨造", "🔩"), "木造（W造）": ("木造", "🏠"), "基礎構造": ("基礎構造", "🏗️"),
    "構造計算の実務": ("構造計算の実務", "🧮"), "構造形式と耐震": ("構造形式と耐震", "🛡️"), "構造形式・材料": ("構造形式・材料", "🏢"), "試験・キャリア": ("試験・キャリア", "📚"),
}
# 絵文字と短い題名を決めておきたい記事（なくてもよい。なければカテゴリの絵文字と、パンくずの短い名前を使う）
CARD = {
    "kouzou-rikigaku": ("🧭", "構造力学とは"),
    "hekiryou-2025": ("🏠", "2025年改正の壁量"),
    "tanjun-bari": ("🌉", "単純梁"),
    "sendan-ryoku": ("✂️", "せん断力"),
    "young-keisu": ("🔩", "ヤング係数"),
    "shoene-kouzou": ("☀️", "省エネ化と構造"),
    "houkai-kajuu": ("💥", "崩壊荷重"),
    "zensosei-moment": ("🧲", "全塑性モーメント"),
    "kasou-shigoto": ("1️⃣", "仮想仕事法"),
    "mohr-teiri": ("🪄", "モールの定理"),
    "ondo-ouryoku": ("🌡️", "温度応力"),
    "danmen-niji-hankei": ("🎯", "断面二次半径"),
    "mohr-ouryokuen": ("⭕", "モールの応力円"),
    "kumiawase-ouryokudo": ("➕", "組合せ応力度"),
    "sendan-ouryokudo": ("🥪", "せん断応力度"),
    "mage-ouryokudo": ("📊", "曲げ応力度"),
    "eikyousen": ("🚚", "影響線"),
    "kotei-moment-hou": ("🔁", "固定モーメント法"),
    "suihei-gousei": ("🧱", "水平剛性"),
    "seitei-rahmen": ("🚪", "静定ラーメン"),
    "ryoutan-kotei-bari": ("🔒", "両端固定梁"),
    "haridashi-gerber": ("🪜", "張り出し梁"),
    "hizumi": ("📐", "ひずみ"),
    "jikuryoku": ("↔️", "軸力"),
    "bunpu-kajuu": ("⬇️", "分布荷重の置き換え"),
    "shiten-setten": ("📍", "支点と節点"),
    "model-ka": ("📏", "構造物のモデル化"),
    "fuseitei-tokikata": ("🧩", "不静定構造の解き方"),
    "nejiri": ("🌀", "ねじり"),
    "arch-cable": ("🌉", "アーチとケーブル"),
    "kouzou-keisansho": ("📄", "構造計算書の読み方"),
    "sendan-hokyoukin": ("⚡", "せん断破壊"),
    "truss": ("🔺", "トラスの解き方"),
}


def text_of(x):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", x))).strip()


def read(path):
    return open(path, encoding="utf-8").read()


def article(path):
    s = read(path)
    if re.search(r'<meta\s+name="robots"[^>]*noindex', s):
        return None
    slug = os.path.basename(path)[:-5]
    d = re.search(r'"datePublished":\s*"(\d{4}-\d{2}-\d{2})"', s)
    h = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
    if not d or not h:
        return None
    tag = re.search(r'<span class="tag">(.*?)</span>', s)
    crumb = re.search(r'<nav class="breadcrumb">(.*?)</nav>', s, re.S)
    body = re.search(r"<article.*?</article>", s, re.S)
    body = re.sub(r"<script.*?</script>|<svg.*?</svg>", "", body.group(0) if body else s, flags=re.S)
    cat, icon = CATS.get(text_of(tag.group(1)) if tag else "", (text_of(tag.group(1)) if tag else "記事", "📐"))
    short = re.sub(r"（.*?）", "", text_of(crumb.group(1)).split("›")[-1]).strip() if crumb else text_of(h.group(1))[:12]
    icon, short = CARD.get(slug, (icon, short))
    return dict(slug=slug, date=d.group(1), title=text_of(h.group(1)), cat=cat, icon=icon, short=short,
                read=max(1, round(len(re.sub(r"\s", "", text_of(body))) / SPEED)))


def card(a, color):
    e = html.escape
    return f'''        <a href="articles/{a["slug"]}.html" class="article-card">
          <div class="thumb {color}"><span class="t-cat">{e(a["cat"])}</span><span class="t-icon">{a["icon"]}</span><span class="t-title">{e(a["short"])}</span></div>
          <div class="body">
            <h3>{e(a["title"])}</h3>
            <div class="meta"><span>📅 {a["date"].replace("-", ".")}</span><span>📖 約{a["read"]}分</span></div>
          </div>
        </a>
'''


def main():
    sm_path, ix_path = os.path.join(ROOT, "sitemap.xml"), os.path.join(ROOT, "index.html")
    sm, ix = read(sm_path), read(ix_path)
    order = {m.group(1): i for i, m in enumerate(re.finditer(r"/articles/([a-z0-9-]+)\.html</loc>", sm))}
    arts = [a for a in map(article, glob.glob(os.path.join(ROOT, "articles", "*.html"))) if a and a["slug"] in order]
    arts.sort(key=lambda a: (a["date"], order[a["slug"]]), reverse=True)
    top = arts[:N]
    if len(top) < N:
        sys.exit("ERROR: 記事が見つかりません")

    m = re.search(r'(<div class="article-grid" id="recent-grid">\n)(.*?)(\n      </div>)', ix, re.S)
    if not m:
        sys.exit("ERROR: index.html に新着記事の欄（recent-grid）が見つかりません")
    new = ix[:m.end(1)] + "".join(card(a, COLORS[i % len(COLORS)]) for i, a in enumerate(top)).rstrip("\n") + "\n      </div>" + ix[m.end():]
    changed = new != ix
    if changed:
        open(ix_path, "w", encoding="utf-8").write(new)

    sm2, n = re.subn(r"(<loc>https://www\.kouzou-navi\.com/index\.html</loc>\s*<lastmod>)(\d{4}-\d{2}-\d{2})",
                     lambda k: k.group(1) + max(k.group(2), top[0]["date"]), sm)
    if n != 1:
        sys.exit("ERROR: sitemap.xml にトップページが見つかりません")
    if sm2 != sm:
        open(sm_path, "w", encoding="utf-8").write(sm2)

    print("■ トップページの新着記事 " + ("を入れ替えました" if changed else "は最新のままです"))
    for a in top:
        print("   %s  %-22s %s（約%d分）" % (a["date"], a["slug"], a["short"], a["read"]))


if __name__ == "__main__":
    main()
