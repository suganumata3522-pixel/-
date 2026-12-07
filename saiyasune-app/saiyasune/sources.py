"""公式APIで価格を取り込めるサイト(Amazon / 楽天市場 / Yahoo!ショッピング)の検索クライアント。

どのクライアントも search() で Item のリストを返す。
APIキーが1つも設定されていないときは DemoSource で画面の動きを確認できる。
"""
from __future__ import annotations

import datetime as dt
import hashlib
import random
import threading
import time
from typing import Iterable

import requests

from .campaigns import points_excluding_tax
from .models import (SHIP_CONDITIONAL, SHIP_EXTRA, SHIP_FREE, SHIP_INCLUDED,
                     SHIP_UNKNOWN, Item)
from .sites import SITE_BY_KEY

TIMEOUT = 10
http = requests.Session()  # テストではこれを差し替える


class SourceError(Exception):
    """利用者に見せるエラー(原因とヒントを日本語で入れる)。"""


def now() -> dt.datetime:
    """現在時刻(テストで差し替える)。"""
    return dt.datetime.now()


def _datetime(text) -> dt.datetime | None:
    text = str(text or "").strip()
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S"):
        try:
            return dt.datetime.strptime(text[:19] if "T" in text else text, fmt)
        except ValueError:
            continue
    return None


def _md_hm(t: dt.datetime) -> str:
    return f"{t.month}/{t.day} {t.hour:02d}:{t.minute:02d}"


def rakuten_shop_bonus(price: int, rate: int, start: str, end: str,
                       current: dt.datetime) -> tuple[int, str]:
    """楽天のショップ別ポイントアップ(倍率の1倍を超える分)。戻り値: (ポイント, 説明)。

    pointRateStartTime / pointRateEndTime の期間外なら付かない。開始前なら予告を返す。
    """
    if rate <= 1:
        return 0, ""
    begin, finish = _datetime(start), _datetime(end)
    if begin and current < begin:
        return 0, f"ポイント{rate}倍は{_md_hm(begin)}から"
    if finish and current > finish:
        return 0, ""
    note = f"ポイント{rate}倍" + (f"（{_md_hm(finish)}まで）" if finish else "")
    return points_excluding_tax(price, rate - 1), note


def _int(value, default: int = 0) -> int:
    try:
        return int(round(float(value)))
    except (TypeError, ValueError):
        return default


def _json(res: requests.Response, label: str):
    try:
        return res.json()
    except ValueError:
        raise SourceError(f"{label}: 応答を読み取れませんでした(HTTP {res.status_code})")


# ---------------------------------------------------------------- 楽天市場

class RakutenSource:
    """楽天市場商品検索API(2026年刷新後の openapi.rakuten.co.jp)。"""

    site = "rakuten"
    LABEL = "楽天API"
    # 新バージョン → 旧バージョンの順に試す
    URLS = [
        "https://openapi.rakuten.co.jp/ichibams/api/IchibaItem/Search/20260701",
        "https://openapi.rakuten.co.jp/ichibams/api/IchibaItem/Search/20260401",
        "https://openapi.rakuten.co.jp/ichibams/api/IchibaItem/Search/20220601",
    ]
    _working_url = ""  # 一度つながったバージョンを覚えて、次からそれを最初に使う
    HITS = 30  # APIの上限

    def __init__(self, app_id: str, access_key: str = "", allowed_site: str = ""):
        self.app_id = app_id.strip()
        self.access_key = (access_key or "").strip()
        site = (allowed_site or "https://example.com").strip().rstrip("/")
        if not site.startswith("http"):
            site = "https://" + site
        # 新APIは楽天に登録した「許可されたウェブサイト」を Origin/Referer で名乗る必要がある
        self.origin = site
        self.referer = site + "/"

    def cache_key(self) -> str:
        return f"rakuten:{self.app_id}"

    def search(self, keyword: str, *, cheapest: bool = False, min_price: int = 0,
               max_price: int = 0, exclude: Iterable[str] = (),
               free_shipping_only: bool = False) -> list[Item]:
        params = {
            "applicationId": self.app_id,
            "keyword": keyword,
            "hits": self.HITS,
            "sort": "+itemPrice" if cheapest else "standard",
            "availability": 1,  # 在庫ありのみ
        }
        if self.access_key:
            params["accessKey"] = self.access_key
        if min_price:
            params["minPrice"] = min_price
        if max_price:
            params["maxPrice"] = max_price
        ng = " ".join(exclude)
        if ng:
            params["NGKeyword"] = ng
        if free_shipping_only:
            params["postageFlag"] = 1  # 送料込み・送料無料の商品だけ
        headers = {"Origin": self.origin, "Referer": self.referer,
                   "User-Agent": "Mozilla/5.0 (saiyasune-app)"}

        last_error = ""
        urls = self.URLS
        if RakutenSource._working_url:
            urls = [RakutenSource._working_url] + [u for u in self.URLS if u != RakutenSource._working_url]
        for url in urls:
            try:
                res = http.get(url, params=params, headers=headers, timeout=TIMEOUT)
            except requests.RequestException as e:
                raise SourceError(f"{self.LABEL}: 接続できませんでした({e.__class__.__name__})")
            if res.status_code == 404:
                last_error = "エンドポイントが見つかりません"
                continue
            data = _json(res, self.LABEL)
            if res.status_code != 200:
                raise SourceError(self._error_message(res.status_code, data))
            RakutenSource._working_url = url
            return self._parse(data)
        raise SourceError(f"{self.LABEL}: {last_error}")

    # 2026年刷新後のAPIが返すエラー文 → 利用者向けのヒント(実際の応答で確認したもの)
    MESSAGE_HINTS = [
        ("invalid access key", "アクセスキー（pk_ で始まる文字列）が正しくありません。貼り間違いや前後の空白がないか確認してください。"),
        ("accesskey must be present", "アクセスキー（pk_ で始まる文字列）が設定されていません。"),
        ("applicationid must be present", "アプリIDが設定されていません。"),
    ]

    def _error_message(self, status: int, data) -> str:
        detail = ""
        if isinstance(data, dict):
            errors = data.get("errors")
            if isinstance(errors, dict):          # 2026年刷新後: {"errors": {"errorCode", "errorMessage"}}
                detail = errors.get("errorMessage", "")
            else:                                 # 旧形式: {"error", "error_description"}
                detail = data.get("error_description") or data.get("error") or ""
        lowered = str(detail).lower()
        hint = next((h for key, h in self.MESSAGE_HINTS if key in lowered), "") or {
            400: "アプリIDとアクセスキーの貼り間違い・空白の混入、またはキーワードが短すぎないか確認してください。",
            401: "アプリID・アクセスキー、または設定の「楽天 許可ウェブサイト」が楽天に登録した内容と一致しているか確認してください。",
            403: "アプリID・アクセスキー、または設定の「楽天 許可ウェブサイト」が楽天に登録した内容と一致しているか確認してください。",
            429: "短時間に検索しすぎです。数秒待ってから再検索してください。",
        }.get(status, "")
        return f"{self.LABEL}: {detail or f'HTTP {status}'} {hint}".strip()

    def _parse(self, data) -> list[Item]:
        items = []
        current = now()
        for wrap in (data.get("Items") or []) if isinstance(data, dict) else []:
            it = wrap.get("Item", wrap) if isinstance(wrap, dict) else {}
            price = _int(it.get("itemPrice"))
            if price <= 0:
                continue
            images = it.get("mediumImageUrls") or []
            image = ""
            if images:
                first = images[0]
                image = first.get("imageUrl", "") if isinstance(first, dict) else str(first)
            rate = _int(it.get("pointRate"), 1) or 1  # ポイント倍率(1倍=1%)
            shop_points, shop_note = rakuten_shop_bonus(
                price, rate, it.get("pointRateStartTime"), it.get("pointRateEndTime"), current)
            postage = _int(it.get("postageFlag"), -1)  # 0=送料込 / 1=送料別
            items.append(Item(
                site=self.site,
                title=it.get("itemName", ""),
                price=price,
                url=it.get("itemUrl", ""),
                image=image,
                shop=it.get("shopName", ""),
                shipping={0: "送料込", 1: "送料別"}.get(postage, ""),
                shipping_kind={0: SHIP_INCLUDED, 1: SHIP_EXTRA}.get(postage, SHIP_UNKNOWN),
                points=points_excluding_tax(price, 1),   # 通常ポイント(1倍)
                shop_points=shop_points,
                shop_point_note=shop_note,
            ))
        return items


# ---------------------------------------------------------- Yahoo!ショッピング

class YahooSource:
    """Yahoo!ショッピング 商品検索API(v3)。"""

    site = "yahoo"
    LABEL = "Yahoo!ショッピングAPI"
    URL = "https://shopping.yahooapis.jp/ShoppingWebService/V3/itemSearch"
    RESULTS = 50

    def __init__(self, app_id: str):
        self.app_id = app_id.strip()

    def cache_key(self) -> str:
        return f"yahoo:{self.app_id}"

    def search(self, keyword: str, *, cheapest: bool = False, min_price: int = 0,
               max_price: int = 0, exclude: Iterable[str] = (),
               free_shipping_only: bool = False) -> list[Item]:
        params = {
            "appid": self.app_id,
            "query": keyword,
            "results": self.RESULTS,
            "sort": "+price" if cheapest else "-score",
            "in_stock": "true",
        }
        if min_price:
            params["price_from"] = min_price
        if max_price:
            params["price_to"] = max_price
        try:
            res = http.get(self.URL, params=params, timeout=TIMEOUT)
        except requests.RequestException as e:
            raise SourceError(f"{self.LABEL}: 接続できませんでした({e.__class__.__name__})")
        data = _json(res, self.LABEL)
        if res.status_code != 200:
            detail = ""
            if isinstance(data, dict):
                err = data.get("Error") or data.get("error") or {}
                detail = err.get("Message", "") if isinstance(err, dict) else str(err)
            hint = ""
            if res.status_code == 401:     # appid なし: "Authentication parameters in your request incompleted."
                hint = "設定の「Yahoo! Client ID」が入っていません。"
            elif res.status_code == 403:   # appid 誤り: "Your Request was Forbidden"
                hint = "設定の「Yahoo! Client ID」が正しいか確認してください（シークレットではなく Client ID を使います）。"
            elif res.status_code == 429:
                hint = "短時間に検索しすぎです。数秒待ってから再検索してください。"
            raise SourceError(f"{self.LABEL}: {detail or f'HTTP {res.status_code}'} {hint}".strip())

        items = []
        for it in data.get("hits") or []:
            price = _int(it.get("price"))
            if price <= 0:
                continue
            image = (it.get("image") or {}).get("medium", "")
            label, kind = yahoo_shipping(it.get("shipping") or {})
            point = it.get("point") or {}
            items.append(Item(
                site=self.site,
                title=it.get("name", ""),
                price=price,
                url=it.get("url", ""),
                image=image,
                shop=(it.get("seller") or {}).get("name", ""),
                shipping=label,
                shipping_kind=kind,
                points=_int(point.get("amount")),             # 通常ポイント
                shop_points=_int(point.get("bonusAmount")),   # ストアのポイントアップ分
                condition={"new": "新品", "used": "中古"}.get(it.get("condition", ""), ""),
            ))
        return items


def yahoo_shipping(shipping: dict) -> tuple[str, str]:
    """Yahoo!の送料情報 → (表記, 区分)。code: 1=設定なし(送料別) 2=送料無料 3=条件付き送料無料。"""
    code = _int(shipping.get("code"), 0)
    name = shipping.get("name", "") or ""
    if code == 2 or (not code and name == "送料無料"):
        return "送料無料", SHIP_FREE
    if code == 3 or "条件付" in name:
        return "条件付き送料無料", SHIP_CONDITIONAL
    if code == 1:
        return "送料別", SHIP_EXTRA
    return name, SHIP_UNKNOWN


# ------------------------------------------------------------ Amazon (Keepa)

class KeepaSource:
    """Keepa API の商品検索(domain=5: amazon.co.jp)。Keepaは有料サービス。"""

    site = "amazon"
    LABEL = "Amazon(Keepa)"
    URL = "https://api.keepa.com/search"
    IMAGE_BASE = "https://m.media-amazon.com/images/I/"

    def __init__(self, api_key: str):
        self.api_key = api_key.strip()

    def cache_key(self) -> str:
        return "keepa"

    def search(self, keyword: str, *, cheapest: bool = False, min_price: int = 0,
               max_price: int = 0, exclude: Iterable[str] = (),
               free_shipping_only: bool = False) -> list[Item]:
        params = {
            "key": self.api_key,
            "domain": 5,
            "type": "product",
            "term": keyword,
            "stats": 30,
            "page": 0,
        }
        try:
            res = http.get(self.URL, params=params, timeout=TIMEOUT + 5)
        except requests.RequestException as e:
            raise SourceError(f"{self.LABEL}: 接続できませんでした({e.__class__.__name__})")
        data = _json(res, self.LABEL)
        if res.status_code == 429:
            raise SourceError(f"{self.LABEL}: トークンが不足しています。回復を待ってから再検索してください。")
        if res.status_code != 200 or (isinstance(data, dict) and data.get("error")):
            err = data.get("error") if isinstance(data, dict) else None
            detail = err.get("message", "") if isinstance(err, dict) else (err or "")
            hint = "設定の「Keepa APIキー」と契約状況を確認してください。" if res.status_code in (400, 401, 402, 403) else ""
            raise SourceError(f"{self.LABEL}: {detail or f'HTTP {res.status_code}'} {hint}".strip())

        items = []
        for product in data.get("products") or []:
            price, with_shipping = keepa_current_price(product)
            asin = product.get("asin", "")
            if not price or not asin:
                continue
            items.append(Item(
                site=self.site,
                title=product.get("title", "") or "",
                price=price,
                url=f"https://www.amazon.co.jp/dp/{asin}",
                image=self._image(product),
                shipping="送料込" if with_shipping else "",
                shipping_kind=SHIP_INCLUDED if with_shipping else SHIP_UNKNOWN,
                condition="新品",
            ))
        return items

    def _image(self, product: dict) -> str:
        csv = product.get("imagesCSV") or ""
        if csv:
            return self.IMAGE_BASE + csv.split(",")[0]
        images = product.get("images") or []
        if images and isinstance(images[0], dict):
            name = images[0].get("m") or images[0].get("l") or ""
            return self.IMAGE_BASE + name if name else ""
        return ""


def keepa_current_price(product: dict) -> tuple[int, bool]:
    """Keepaの stats.current から新品の最安値を取り出す。戻り値: (価格, 送料込みか)。

    インデックス: 0=Amazon本体, 7=出品者発送の新品最安(送料込), 10=FBAの新品最安,
    18=カート価格(送料込), 1=新品最安(送料別)。-1 はデータなし。
    Amazon本体とFBAは送料無料(プライム会員、または2,000円以上)として扱う。
    """
    current = (product.get("stats") or {}).get("current") or []

    def at(i: int) -> int:
        v = current[i] if i < len(current) else -1
        return int(v) if isinstance(v, (int, float)) and v > 0 else 0

    with_shipping = [p for p in (at(0), at(7), at(10), at(18)) if p]
    if with_shipping:
        return min(with_shipping), True
    return at(1), False


# ---------------------------------------------------------- Amazon (SP-API)

JP_MARKETPLACE_ID = "A1VC38T7YXB528"
SPAPI_ENDPOINT = "https://sellingpartnerapi-fe.amazon.com"
LWA_TOKEN_URL = "https://api.amazon.com/auth/o2/token"
_token_cache: dict[str, tuple[str, float]] = {}
_token_lock = threading.Lock()


class SPAPISource:
    """Amazon SP-API(大口出品者向け)。カタログをキーワード検索し、新品の最安値を取得する。"""

    site = "amazon"
    LABEL = "Amazon(SP-API)"
    MAX_ASINS = 20  # 価格の一括取得APIの上限

    def __init__(self, client_id: str, client_secret: str, refresh_token: str):
        self.client_id = client_id.strip()
        self.client_secret = client_secret.strip()
        self.refresh_token = refresh_token.strip()

    def cache_key(self) -> str:
        return f"spapi:{self.client_id}"

    def _access_token(self) -> str:
        with _token_lock:
            cached = _token_cache.get(self.client_id)
            if cached and time.time() < cached[1]:
                return cached[0]
            try:
                res = http.post(LWA_TOKEN_URL, data={
                    "grant_type": "refresh_token",
                    "refresh_token": self.refresh_token,
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                }, timeout=TIMEOUT)
            except requests.RequestException as e:
                raise SourceError(f"{self.LABEL}: 認証サーバーに接続できませんでした({e.__class__.__name__})")
            data = _json(res, self.LABEL)
            if "access_token" not in data:
                detail = data.get("error_description") or data.get("error") or f"HTTP {res.status_code}"
                raise SourceError(f"{self.LABEL}: 認証に失敗しました({detail})。設定のクライアントID・シークレット・リフレッシュトークンを確認してください。")
            token = data["access_token"]
            _token_cache[self.client_id] = (token, time.time() + _int(data.get("expires_in"), 3600) - 300)
            return token

    def _request(self, method: str, path: str, params=None, body=None):
        headers = {"x-amz-access-token": self._access_token(), "User-Agent": "saiyasune-app/1.0"}
        try:
            res = http.request(method, SPAPI_ENDPOINT + path, params=params, json=body,
                               headers=headers, timeout=TIMEOUT)
        except requests.RequestException as e:
            raise SourceError(f"{self.LABEL}: 接続できませんでした({e.__class__.__name__})")
        data = _json(res, self.LABEL)
        if res.status_code == 429:
            raise SourceError(f"{self.LABEL}: Amazon側の回数制限に達しました。10秒ほど待ってから再検索してください。")
        if res.status_code >= 300:
            errors = (data.get("errors") if isinstance(data, dict) else None) or [{}]
            raise SourceError(f"{self.LABEL}: {errors[0].get('message') or f'HTTP {res.status_code}'}")
        return data

    def search(self, keyword: str, *, cheapest: bool = False, min_price: int = 0,
               max_price: int = 0, exclude: Iterable[str] = (),
               free_shipping_only: bool = False) -> list[Item]:
        catalog = self._request("GET", "/catalog/2022-04-01/items", params={
            "marketplaceIds": JP_MARKETPLACE_ID,
            "keywords": ",".join(keyword.split()),
            "includedData": "summaries,images",
            "pageSize": self.MAX_ASINS,
            "locale": "ja_JP",
        })
        products: dict[str, dict] = {}
        for it in catalog.get("items") or []:
            asin = it.get("asin")
            if not asin or asin in products:
                continue
            summaries = it.get("summaries") or [{}]
            products[asin] = {"title": summaries[0].get("itemName", ""), "image": _spapi_image(it)}
        if not products:
            return []

        batch = self._request("POST", "/batches/products/pricing/v0/itemOffers", body={
            "requests": [{
                "uri": f"/products/pricing/v0/items/{asin}/offers",
                "method": "GET",
                "MarketplaceId": JP_MARKETPLACE_ID,
                "ItemCondition": "New",
                "CustomerType": "Consumer",
            } for asin in list(products)[:self.MAX_ASINS]],
        })
        items = []
        for resp in batch.get("responses") or []:
            if _int((resp.get("status") or {}).get("statusCode")) != 200:
                continue
            payload = (resp.get("body") or {}).get("payload") or {}
            asin = payload.get("ASIN") or (resp.get("request") or {}).get("Asin", "")
            price, points = spapi_lowest_new(payload.get("Summary") or {})
            if not price or asin not in products:
                continue
            items.append(Item(
                site=self.site,
                title=products[asin]["title"],
                price=price,
                url=f"https://www.amazon.co.jp/dp/{asin}",
                image=products[asin]["image"],
                shipping="送料込",
                shipping_kind=SHIP_INCLUDED,
                points=points,
                condition="新品",
            ))
        return items


def _spapi_image(item: dict) -> str:
    for group in item.get("images") or []:
        for img in group.get("images") or []:
            if img.get("variant") == "MAIN" and img.get("link"):
                return img["link"]
    return ""


def spapi_lowest_new(summary: dict) -> tuple[int, int]:
    """価格APIの Summary から新品の最安値(送料込)と付与ポイントを返す。"""
    best = (0, 0)
    for entry in summary.get("LowestPrices") or []:
        if (entry.get("condition") or "").lower() != "new":
            continue
        price = _int((entry.get("LandedPrice") or {}).get("Amount"))
        if price and (not best[0] or price < best[0]):
            best = (price, _int((entry.get("Points") or {}).get("PointsNumber")))
    if best[0]:
        return best
    for entry in summary.get("BuyBoxPrices") or []:
        price = _int((entry.get("LandedPrice") or {}).get("Amount"))
        if price:
            return price, _int((entry.get("Points") or {}).get("PointsNumber"))
    return 0, 0


# ------------------------------------------------------------------- デモ

class DemoSource:
    """APIキー未設定でも画面の動きを確かめられる擬似データ。

    同じキーワードなら毎回同じ結果になる。リンク先は各サイトの「安い順」検索ページ。
    """

    VARIANTS = ["", "新品", "限定モデル", "国内正規品", "2026年モデル", "セット"]
    ACCESSORIES = ["対応 保護ケース", "対応 保護フィルム", "【ジャンク】", "交換用パーツ", "空箱のみ"]

    def __init__(self, site: str):
        self.site = site

    def cache_key(self) -> str:
        return f"demo:{self.site}"

    def search(self, keyword: str, *, cheapest: bool = False, min_price: int = 0,
               max_price: int = 0, exclude: Iterable[str] = (),
               free_shipping_only: bool = False) -> list[Item]:
        seed = int(hashlib.md5(f"{self.site}:{keyword}".encode("utf-8")).hexdigest(), 16)
        rng = random.Random(seed)
        base = int(hashlib.md5(keyword.encode("utf-8")).hexdigest(), 16) % 25000 + 3000
        url = SITE_BY_KEY[self.site].search_url(keyword)
        items = []
        shipping_choices = [("送料無料", SHIP_FREE), ("送料無料", SHIP_FREE), ("送料別", SHIP_EXTRA),
                            ("条件付き送料無料", SHIP_CONDITIONAL)]
        for i in range(8):
            variant = rng.choice(self.VARIANTS)
            price = int(base * rng.uniform(0.88, 1.25) / 10) * 10 + rng.choice([0, 0, 8, 80])
            label, kind = rng.choice(shipping_choices)
            if self.site == "amazon":
                label, kind = "送料込", SHIP_INCLUDED
            items.append(Item(
                site=self.site, title=f"{keyword} {variant}".strip() + f"(デモ商品{i + 1})",
                price=price, url=url, shop=f"デモショップ{rng.randint(1, 9)}",
                shipping=label, shipping_kind=kind,
                points=0 if self.site == "amazon" else points_excluding_tax(price, 1),
                shop_points=0 if self.site == "amazon" else points_excluding_tax(price, rng.choice([0, 0, 1, 4, 9])),
                condition="新品", demo=True,
            ))
        for acc in rng.sample(self.ACCESSORIES, 2):
            title = f"{acc}{keyword}" if acc.startswith("【") else f"{keyword} {acc}"
            price = rng.randint(3, 15) * 100 - 20
            items.append(Item(site=self.site, title=title + "(デモ商品)", price=price, url=url,
                              shop="デモアクセサリー店", shipping="送料別", shipping_kind=SHIP_EXTRA,
                              demo=True))
        return items
