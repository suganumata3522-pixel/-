# 構造設計ナビ：作業の決まり

- サイト本体は `kouzou-site/`。公開用の `gh-pages` ブランチには、この中身だけを載せる。
- 記事を公開・改題したら、`articles.html`（一覧と件数）と `sitemap.xml` に載せたうえで、**必ず `python3 scripts/build-search-index.py` を実行する**。サイト内検索の索引と、トップページの「新着記事」（公開日の新しい順に6件）が更新される。
- 「新着記事」は記事を公開するたびに更新する（運営者の指示、2026年12月29日）。絵文字と短い題名は `scripts/update-recent.py` の `CARD` に足す。
