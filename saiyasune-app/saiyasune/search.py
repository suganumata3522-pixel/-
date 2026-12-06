"""6サイト横断の最安値検索。

APIのあるサイトは並列に検索して結果を1つの価格順リストにまとめ、
APIのないフリマサイトは「安い順」で開くリンクとして返す。
"""
from __future__ import annotations

import logging
import re
import threading
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeout
from dataclasses import dataclass, field
from typing import Optional

from .models import Item
from .sites import SITES, Site
from .sources import (DemoSource, KeepaSource, RakutenSource, SourceError,
                      SPAPISource, YahooSource)

log = logging.getLogger(__name__)

CACHE_TTL = 600          # 同じ条件の再検索は10分間キャッシュを使う(API回数の節約)
SEARCH_TIMEOUT = 25      # 1回の検索で待つ最大秒数
MAX_RESULTS = 200

# 「付属品・ジャンク品を除く」で除外する語
ACCESSORY_WORDS = [
    "ケース", "カバー", "フィルム", "保護シート", "ガラスフィルム", "スキンシール",
    "ステッカー", "シール", "ストラップ", "ジャンク", "部品", "パーツ", "交換用",
    "互換", "空箱", "箱のみ", "外箱のみ", "説明書のみ", "レンタル",
]

API_SITE_KEYS = [s.key for s in SITES if s.has_api]


def normalize(text: str) -> str:
    """全角/半角・大文字/小文字の違いをそろえる。"""
    return unicodedata.normalize("NFKC", text or "").lower()


def split_words(text: str) -> list[str]:
    return [w for w in normalize(text).split() if w]


def looks_like_code(words: list[str]) -> bool:
    """JANコード(8桁/13桁)だけの検索か。商品名にコードは含まれないので一致判定を省く。"""
    return bool(words) and all(re.fullmatch(r"\d{8}|\d{13}", w) for w in words)


def to_int(value, default: int = 0) -> int:
    try:
        return max(int(str(value).replace(",", "").strip()), 0)
    except (TypeError, ValueError):
        return default


@dataclass
class SearchOptions:
    keyword: str
    sites: list[str] = field(default_factory=lambda: [s.key for s in SITES])
    exclude: str = ""              # 除外ワード(スペース区切り)
    min_price: int = 0
    max_price: int = 0
    match_all: bool = True         # キーワードの全単語を商品名に含むものだけ残す
    hide_accessories: bool = True  # ケース・フィルム・ジャンク品などを除く
    cheapest_first: bool = False   # True: 各サイトの「安い順」で取得 / False: 関連度順で取得
    sort: str = "price"            # "price"=価格順 / "effective"=ポイント差引後の実質価格順

    def __post_init__(self):
        self.keyword = " ".join((self.keyword or "").split())
        if self.max_price and self.min_price > self.max_price:
            self.min_price, self.max_price = self.max_price, self.min_price
        if self.sort not in ("price", "effective"):
            self.sort = "price"

    def exclude_words(self) -> list[str]:
        """除外する語(正規化済み)。検索キーワード自体に含まれる語は除外しない。"""
        words = split_words(self.exclude)
        if self.hide_accessories:
            words += [normalize(w) for w in ACCESSORY_WORDS]
        key = normalize(self.keyword)
        seen, result = set(), []
        for w in words:
            if w and w not in key and w not in seen:
                seen.add(w)
                result.append(w)
        return result


@dataclass
class SiteStatus:
    site: Site
    mode: str                  # "api"(取り込み) / "demo" / "link"(リンクのみ) / "off"(検索対象外)
    url: str
    source_label: str = ""
    error: str = ""
    fetched: int = 0           # APIから取得した件数
    kept: int = 0              # 絞り込み後に残った件数
    best: Optional[Item] = None


@dataclass
class SearchResult:
    options: SearchOptions
    items: list[Item]
    statuses: list[SiteStatus]
    demo: bool
    elapsed: float = 0.0

    @property
    def best(self) -> Optional[Item]:
        return self.items[0] if self.items else None

    def to_dict(self) -> dict:
        return {
            "keyword": self.options.keyword,
            "demo": self.demo,
            "best": self.best.to_dict() if self.best else None,
            "items": [i.to_dict() for i in self.items],
            "sites": [{
                "site": s.site.key, "label": s.site.label, "mode": s.mode, "url": s.url,
                "error": s.error, "fetched": s.fetched, "kept": s.kept,
                "best": s.best.to_dict() if s.best else None,
            } for s in self.statuses],
        }


# ---------------------------------------------------------------- ソース構築

def build_sources(settings: dict) -> dict:
    """設定済みのAPIからソースを作る。Amazonは Keepa → SP-API の優先順。"""
    sources = {}
    if settings.get("rakuten_app_id"):
        sources["rakuten"] = RakutenSource(settings["rakuten_app_id"],
                                           settings.get("rakuten_access_key", ""),
                                           settings.get("rakuten_allowed_site", ""))
    if settings.get("yahoo_app_id"):
        sources["yahoo"] = YahooSource(settings["yahoo_app_id"])
    if settings.get("keepa_api_key"):
        sources["amazon"] = KeepaSource(settings["keepa_api_key"])
    elif all(settings.get(k) for k in ("spapi_client_id", "spapi_client_secret", "spapi_refresh_token")):
        sources["amazon"] = SPAPISource(settings["spapi_client_id"], settings["spapi_client_secret"],
                                        settings["spapi_refresh_token"])
    return sources


def is_demo(settings: dict) -> bool:
    return not build_sources(settings)


# ------------------------------------------------------------- キャッシュ

_cache: dict[tuple, tuple[float, list[Item]]] = {}
_cache_lock = threading.Lock()


def clear_cache() -> None:
    with _cache_lock:
        _cache.clear()


def _fetch(source, opts: SearchOptions) -> list[Item]:
    # APIへ渡す除外語は利用者が入力したものだけ(付属品リストは手元で除外する)
    exclude = [w for w in split_words(opts.exclude) if w not in normalize(opts.keyword)]
    key = (source.cache_key(), normalize(opts.keyword), opts.cheapest_first,
           opts.min_price, opts.max_price, tuple(exclude))
    now = time.time()
    with _cache_lock:
        hit = _cache.get(key)
        if hit and now - hit[0] < CACHE_TTL:
            return list(hit[1])
    items = source.search(opts.keyword, cheapest=opts.cheapest_first,
                          min_price=opts.min_price, max_price=opts.max_price, exclude=exclude)
    with _cache_lock:
        for k in [k for k, (t, _) in _cache.items() if now - t >= CACHE_TTL]:
            del _cache[k]
        _cache[key] = (now, items)
    return list(items)


# ---------------------------------------------------------------- 絞り込み

def keep_item(item: Item, opts: SearchOptions, words: list[str], exclude: list[str]) -> bool:
    if item.price <= 0:
        return False
    if opts.min_price and item.price < opts.min_price:
        return False
    if opts.max_price and item.price > opts.max_price:
        return False
    title = normalize(item.title)
    if any(w in title for w in exclude):
        return False
    if opts.match_all and not looks_like_code(words):
        compact = title.replace(" ", "")
        if not all(w in title or w in compact for w in words):
            return False
    return True


def sort_key(opts: SearchOptions):
    order = {s.key: i for i, s in enumerate(SITES)}
    if opts.sort == "effective":
        return lambda it: (it.effective_price, it.price, order.get(it.site, 99))
    return lambda it: (it.price, -it.points, order.get(it.site, 99))


# ------------------------------------------------------------------ 検索

def run_search(opts: SearchOptions, settings: dict) -> SearchResult:
    started = time.time()
    sources = build_sources(settings)
    demo = not sources
    if demo:
        sources = {key: DemoSource(key) for key in API_SITE_KEYS}

    exclude = opts.exclude_words()
    words = split_words(opts.keyword)
    statuses: dict[str, SiteStatus] = {}
    futures = {}

    pool = ThreadPoolExecutor(max_workers=len(SITES))
    try:
        for site in SITES:
            url = site.search_url(opts.keyword)
            if site.key not in opts.sites:
                statuses[site.key] = SiteStatus(site, "off", url)
            elif site.key in sources:
                source = sources[site.key]
                statuses[site.key] = SiteStatus(site, "demo" if demo else "api", url,
                                                getattr(source, "LABEL", ""))
                futures[site.key] = pool.submit(_fetch, source, opts)
            else:
                statuses[site.key] = SiteStatus(site, "link", url)

        all_items: list[Item] = []
        for key, future in futures.items():
            status = statuses[key]
            remaining = max(SEARCH_TIMEOUT - (time.time() - started), 0.1)
            try:
                fetched = future.result(timeout=remaining)
            except FutureTimeout:
                status.error = "応答に時間がかかりすぎたため、今回は表示していません。"
                continue
            except SourceError as e:
                status.error = str(e)
                continue
            except Exception:  # 想定外のエラーでも他サイトの結果は表示する
                log.exception("search failed: %s", key)
                status.error = "予期しないエラーが発生しました。時間をおいて再検索してください。"
                continue
            kept = [it for it in fetched if keep_item(it, opts, words, exclude)]
            status.fetched, status.kept = len(fetched), len(kept)
            if kept:
                status.best = min(kept, key=sort_key(opts))
            all_items.extend(kept)
    finally:
        # 時間切れのサイトを待たずに結果を返す
        pool.shutdown(wait=False, cancel_futures=True)

    all_items.sort(key=sort_key(opts))
    return SearchResult(
        options=opts,
        items=all_items[:MAX_RESULTS],
        statuses=[statuses[s.key] for s in SITES],
        demo=demo,
        elapsed=time.time() - started,
    )
