"""対象6サイトの定義と、各サイトの「安い順」検索ページURL。

メルカリ・ラクマ・Yahoo!フリマは一般向けの商品検索APIが公開されておらず、
利用規約で自動取得(スクレイピング)も認められていないため、
アプリ内には取り込まず「価格の安い順・販売中のみ」で開くリンクを用意する。
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable
from urllib.parse import quote, urlencode


@dataclass(frozen=True)
class Site:
    key: str
    label: str
    color: str
    kind: str                      # "mall"(ショッピングモール) / "flea"(フリマ)
    has_api: bool                  # 公式APIでアプリ内に価格を取り込めるか
    _search_url: Callable[[str], str]

    def search_url(self, keyword: str) -> str:
        """そのサイトで keyword を「価格の安い順」に並べた検索ページのURL。"""
        return self._search_url(keyword.strip())


def _amazon(kw: str) -> str:
    return "https://www.amazon.co.jp/s?" + urlencode({"k": kw, "s": "price-asc-rank"})


def _rakuten(kw: str) -> str:
    # s=2: 価格が安い順
    return f"https://search.rakuten.co.jp/search/mall/{quote(kw, safe='')}/?s=2"


def _yahoo(kw: str) -> str:
    # X=2: 価格が安い順
    return "https://shopping.yahoo.co.jp/search?" + urlencode({"p": kw, "X": "2"})


def _mercari(kw: str) -> str:
    return "https://jp.mercari.com/search?" + urlencode(
        {"keyword": kw, "status": "on_sale", "sort": "price", "order": "asc"})


def _rakuma(kw: str) -> str:
    return "https://fril.jp/s?" + urlencode(
        {"query": kw, "transaction": "selling", "sort": "sell_price", "order": "asc"})


def _yahoo_flea(kw: str) -> str:
    return (f"https://paypayfleamarket.yahoo.co.jp/search/{quote(kw, safe='')}?"
            + urlencode({"open": "1", "sort": "price", "order": "asc"}))


SITES: list[Site] = [
    Site("amazon", "Amazon", "#ff9900", "mall", True, _amazon),
    Site("rakuten", "楽天市場", "#bf0000", "mall", True, _rakuten),
    Site("yahoo", "Yahoo!ショッピング", "#ff0033", "mall", True, _yahoo),
    Site("mercari", "メルカリ", "#4dc9ff", "flea", False, _mercari),
    Site("rakuma", "ラクマ", "#e6003a", "flea", False, _rakuma),
    Site("yahoo_flea", "Yahoo!フリマ", "#7a5cff", "flea", False, _yahoo_flea),
]

SITE_BY_KEY: dict[str, Site] = {s.key: s for s in SITES}
