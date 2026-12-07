"""最安値まとめ検索のテスト(外部APIには接続せず、応答を差し替えて確認する)。

    python -m pytest tests
"""
import datetime as dt
import json
import os
import sys
from urllib.parse import parse_qs, urlsplit

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from saiyasune import check, config, create_app, search, sources  # noqa: E402
from saiyasune.campaigns import Campaign, parse_days  # noqa: E402
from saiyasune.models import (SHIP_CONDITIONAL, SHIP_EXTRA, SHIP_FREE,  # noqa: E402
                              SHIP_INCLUDED, SHIP_UNKNOWN, Item)
from saiyasune.search import PriceRules, SearchOptions, keep_item, run_search  # noqa: E402
from saiyasune.sites import SITE_BY_KEY  # noqa: E402


class FakeResponse:
    def __init__(self, payload, status=200):
        self.payload = payload
        self.status_code = status

    def json(self):
        if isinstance(self.payload, Exception):
            raise self.payload
        return self.payload


class FakeHTTP:
    """requests.Session の代わり。URLの一部ごとに応答を決め、呼び出しを記録する。"""

    def __init__(self, routes):
        self.routes = routes
        self.calls = []

    def _respond(self, method, url, **kwargs):
        self.calls.append((method, url, kwargs))
        for part, response in self.routes.items():
            if part in url:
                return response(kwargs) if callable(response) else response
        raise AssertionError(f"unexpected request: {method} {url}")

    def get(self, url, **kwargs):
        return self._respond("GET", url, **kwargs)

    def post(self, url, **kwargs):
        return self._respond("POST", url, **kwargs)

    def request(self, method, url, **kwargs):
        return self._respond(method, url, **kwargs)


@pytest.fixture(autouse=True)
def isolated(tmp_path, monkeypatch):
    monkeypatch.setenv("SAIYASUNE_SETTINGS", str(tmp_path / "settings.json"))
    search.clear_cache()
    sources._token_cache.clear()
    sources.RakutenSource._working_url = ""
    for key in config.DEFAULTS:
        monkeypatch.delenv("SAIYASUNE_" + key.upper(), raising=False)
    yield
    search.clear_cache()


def use_http(monkeypatch, routes):
    fake = FakeHTTP(routes)
    monkeypatch.setattr(sources, "http", fake)
    return fake


RAKUTEN_PAYLOAD = {"Items": [
    {"Item": {"itemName": "ゲーム機 本体 新品", "itemPrice": 30000, "itemUrl": "https://item.rakuten.co.jp/a",
              "shopName": "楽天ショップ", "mediumImageUrls": [{"imageUrl": "https://thumbnail.image.rakuten.co.jp/a.jpg"}],
              "postageFlag": 0, "pointRate": 10}},
    {"Item": {"itemName": "ゲーム機 本体 保護フィルム", "itemPrice": 500, "itemUrl": "https://item.rakuten.co.jp/b",
              "shopName": "楽天ショップ", "postageFlag": 1, "pointRate": 1}},
]}

YAHOO_PAYLOAD = {"hits": [
    {"name": "ゲーム機 本体", "price": 29800, "url": "https://store.shopping.yahoo.co.jp/x",
     "image": {"medium": "https://item-shopping.c.yimg.jp/x.jpg"}, "seller": {"name": "ヤフー店"},
     "shipping": {"code": 2, "name": "送料無料"}, "point": {"amount": 298}, "condition": "new"},
    {"name": "別の商品", "price": 100, "url": "https://store.shopping.yahoo.co.jp/y"},
]}


# ------------------------------------------------------------------ 各API

def test_rakuten_request_and_parse(monkeypatch):
    fake = use_http(monkeypatch, {"openapi.rakuten.co.jp": FakeResponse(RAKUTEN_PAYLOAD)})
    src = sources.RakutenSource("app-id", "pk_test", "example.com")
    items = src.search("ゲーム機", cheapest=True, min_price=100, max_price=50000, exclude=["中古"])

    method, url, kwargs = fake.calls[0]
    assert url.endswith("/IchibaItem/Search/20260701")
    params, headers = kwargs["params"], kwargs["headers"]
    assert params["applicationId"] == "app-id" and params["accessKey"] == "pk_test"
    assert params["sort"] == "+itemPrice" and params["NGKeyword"] == "中古"
    assert params["minPrice"] == 100 and params["maxPrice"] == 50000
    assert headers["Origin"] == "https://example.com" and headers["Referer"] == "https://example.com/"

    # ポイントは税抜価格(30000÷1.1=27272円)に対して 通常1倍 + ショップのポイントアップ9倍
    assert items[0].price == 30000 and items[0].points == 272 and items[0].shop_points == 2454
    assert items[0].shop_point_note == "ポイント10倍"
    assert items[0].shipping == "送料込" and items[0].shipping_kind == SHIP_INCLUDED
    assert items[0].image.endswith("a.jpg")
    assert items[1].shipping == "送料別" and items[1].shipping_kind == SHIP_EXTRA
    assert "postageFlag" not in params


def test_rakuten_free_shipping_only_uses_api_filter(monkeypatch):
    fake = use_http(monkeypatch, {"openapi.rakuten.co.jp": FakeResponse({"Items": []})})
    sources.RakutenSource("id").search("x", free_shipping_only=True)
    assert fake.calls[0][2]["params"]["postageFlag"] == 1


def test_rakuten_falls_back_to_older_version_and_remembers_it(monkeypatch):
    fake = use_http(monkeypatch, {"20260701": FakeResponse({}, 404), "20260401": FakeResponse({}, 404),
                                  "20220601": FakeResponse({"Items": []})})
    assert sources.RakutenSource("id").search("x") == []
    assert len(fake.calls) == 3
    sources.RakutenSource("id").search("y")       # 2回目は つながったバージョンから使う
    assert len(fake.calls) == 4 and fake.calls[3][1].endswith("20220601")


@pytest.mark.parametrize("start, end, current, expected", [
    ("", "", "2026-12-06 12:00", (2454, "ポイント10倍")),
    ("2026-12-04 20:00", "2026-12-11 01:59", "2026-12-06 12:00", (2454, "ポイント10倍（12/11 01:59まで）")),
    ("2026-12-10 20:00", "2026-12-16 01:59", "2026-12-06 12:00", (0, "ポイント10倍は12/10 20:00から")),
    ("2026-11-01 00:00", "2026-11-30 23:59", "2026-12-06 12:00", (0, "")),
])
def test_rakuten_shop_point_up_period(start, end, current, expected):
    now = dt.datetime.strptime(current, "%Y-%m-%d %H:%M")
    assert sources.rakuten_shop_bonus(30000, 10, start, end, now) == expected


def test_rakuten_error_has_hint(monkeypatch):
    use_http(monkeypatch, {"openapi.rakuten.co.jp": FakeResponse(
        {"error": "wrong_parameter", "error_description": "specify valid applicationId"}, 400)})
    with pytest.raises(sources.SourceError) as e:
        sources.RakutenSource("bad").search("x")
    assert "specify valid applicationId" in str(e.value) and "貼り間違い" in str(e.value)


# 2026年12月に実際のAPIから返ってきたエラー応答
@pytest.mark.parametrize("status, body, expected", [
    (403, {"errors": {"errorCode": 403, "errorMessage": "Invalid Access Key"}}, "アクセスキー（pk_ で始まる文字列）が正しくありません"),
    (400, {"errors": {"errorCode": 400, "errorMessage": "accessKey must be present as a query parameter or in the header"}},
     "アクセスキー（pk_ で始まる文字列）が設定されていません"),
    (400, {"errors": {"errorCode": 400, "errorMessage": "applicationId must be present in the query parameter or request body"}},
     "アプリIDが設定されていません"),
    (403, {"errors": {"errorCode": 403, "errorMessage": "something else"}}, "許可ウェブサイト"),
])
def test_rakuten_2026_error_format(monkeypatch, status, body, expected):
    use_http(monkeypatch, {"openapi.rakuten.co.jp": FakeResponse(body, status)})
    with pytest.raises(sources.SourceError) as e:
        sources.RakutenSource("id", "pk").search("x")
    assert body["errors"]["errorMessage"] in str(e.value) and expected in str(e.value)


@pytest.mark.parametrize("status, body, expected", [
    (401, {"Error": {"Message": "Bad Request: Authentication parameters in your request incompleted."}}, "入っていません"),
    (403, {"Error": {"Message": "Your Request was Forbidden"}}, "正しいか確認"),
])
def test_yahoo_real_error_responses(monkeypatch, status, body, expected):
    use_http(monkeypatch, {"shopping.yahooapis.jp": FakeResponse(body, status)})
    with pytest.raises(sources.SourceError) as e:
        sources.YahooSource("x").search("x")
    assert body["Error"]["Message"] in str(e.value) and expected in str(e.value)


def test_yahoo_request_and_parse(monkeypatch):
    fake = use_http(monkeypatch, {"shopping.yahooapis.jp": FakeResponse(YAHOO_PAYLOAD)})
    items = sources.YahooSource("dj00test").search("ゲーム機", max_price=40000)
    params = fake.calls[0][2]["params"]
    assert params["appid"] == "dj00test" and params["sort"] == "-score" and params["price_to"] == 40000
    first = items[0]
    assert (first.price, first.points, first.shipping, first.shipping_kind, first.condition, first.shop) == \
        (29800, 298, "送料無料", SHIP_FREE, "新品", "ヤフー店")


@pytest.mark.parametrize("shipping, expected", [
    ({"code": 1, "name": "設定なし"}, ("送料別", SHIP_EXTRA)),
    ({"code": 2, "name": "送料無料"}, ("送料無料", SHIP_FREE)),
    ({"code": 3, "name": "条件付き送料無料"}, ("条件付き送料無料", SHIP_CONDITIONAL)),
    ({}, ("", SHIP_UNKNOWN)),
])
def test_yahoo_shipping_codes(shipping, expected):
    assert sources.yahoo_shipping(shipping) == expected


def test_yahoo_points_include_store_bonus(monkeypatch):
    payload = {"hits": [{"name": "x", "price": 11000, "url": "https://a", "point": {"amount": 100, "bonusAmount": 400}}]}
    use_http(monkeypatch, {"shopping.yahooapis.jp": FakeResponse(payload)})
    item = sources.YahooSource("id").search("x")[0]
    assert (item.points, item.shop_points, item.total_points) == (100, 400, 500)


def test_yahoo_forbidden(monkeypatch):
    use_http(monkeypatch, {"shopping.yahooapis.jp": FakeResponse({"Error": {"Message": "Forbidden"}}, 403)})
    with pytest.raises(sources.SourceError) as e:
        sources.YahooSource("bad").search("x")
    assert "Client ID" in str(e.value)


def test_keepa_parse(monkeypatch):
    current = [-1] * 20
    current[0], current[1], current[18] = 25000, 24500, 26000
    payload = {"products": [
        {"asin": "B000TEST01", "title": "ゲーム機 本体", "imagesCSV": "abc.jpg,def.jpg", "stats": {"current": current}},
        {"asin": "B000TEST02", "title": "在庫なし", "stats": {"current": [-1] * 20}},
    ]}
    fake = use_http(monkeypatch, {"api.keepa.com/search": FakeResponse(payload)})
    items = sources.KeepaSource("key").search("ゲーム機")
    assert fake.calls[0][2]["params"]["domain"] == 5
    assert len(items) == 1
    # 送料込みの価格(Amazon本体 25000 / カート 26000)の安い方。送料別の新品最安24500は使わない
    assert items[0].price == 25000 and items[0].shipping_kind == SHIP_INCLUDED
    assert items[0].url == "https://www.amazon.co.jp/dp/B000TEST01"
    assert items[0].image == "https://m.media-amazon.com/images/I/abc.jpg"


def test_keepa_price_without_shipping_is_marked_unknown():
    current = [-1] * 20
    current[1] = 9800
    assert sources.keepa_current_price({"stats": {"current": current}}) == (9800, False)
    current[7], current[10] = 10500, 10200
    assert sources.keepa_current_price({"stats": {"current": current}}) == (10200, True)


def test_keepa_out_of_tokens(monkeypatch):
    use_http(monkeypatch, {"api.keepa.com": FakeResponse({"tokensLeft": -5}, 429)})
    with pytest.raises(sources.SourceError) as e:
        sources.KeepaSource("key").search("x")
    assert "トークン" in str(e.value)


def test_spapi_search_and_lowest_price(monkeypatch):
    catalog = {"items": [
        {"asin": "B0AAA", "summaries": [{"itemName": "ゲーム機 本体 A"}],
         "images": [{"images": [{"variant": "MAIN", "link": "https://m.media-amazon.com/images/I/a.jpg"}]}]},
        {"asin": "B0BBB", "summaries": [{"itemName": "ゲーム機 本体 B"}]},
    ]}
    offers = {"responses": [
        {"status": {"statusCode": 200}, "request": {"Asin": "B0AAA"},
         "body": {"payload": {"ASIN": "B0AAA", "Summary": {"LowestPrices": [
             {"condition": "new", "fulfillmentChannel": "Merchant", "LandedPrice": {"Amount": 31000.0}},
             {"condition": "new", "fulfillmentChannel": "Amazon", "LandedPrice": {"Amount": 29980.0},
              "Points": {"PointsNumber": 300}},
             {"condition": "used", "LandedPrice": {"Amount": 20000.0}},
         ]}}}},
        {"status": {"statusCode": 400}, "request": {"Asin": "B0BBB"}, "body": {"errors": [{}]}},
    ]}
    fake = use_http(monkeypatch, {
        "api.amazon.com/auth/o2/token": FakeResponse({"access_token": "Atza|t", "expires_in": 3600}),
        "/catalog/2022-04-01/items": FakeResponse(catalog),
        "/batches/products/pricing/v0/itemOffers": FakeResponse(offers),
    })
    items = sources.SPAPISource("cid", "secret", "Atzr|r").search("ゲーム機 本体")
    assert [i.price for i in items] == [29980]
    assert items[0].points == 300 and items[0].image.endswith("a.jpg")
    assert items[0].shipping_kind == SHIP_INCLUDED

    catalog_call = fake.calls[1]
    assert catalog_call[2]["params"]["keywords"] == "ゲーム機,本体"
    assert catalog_call[2]["headers"]["x-amz-access-token"] == "Atza|t"
    batch_body = fake.calls[2][2]["json"]
    assert [r["uri"] for r in batch_body["requests"]] == [
        "/products/pricing/v0/items/B0AAA/offers", "/products/pricing/v0/items/B0BBB/offers"]


def test_spapi_rate_limited(monkeypatch):
    use_http(monkeypatch, {
        "api.amazon.com/auth/o2/token": FakeResponse({"access_token": "t", "expires_in": 3600}),
        "/catalog/": FakeResponse({"items": [{"asin": "B0AAA"}]}),
        "/batches/": FakeResponse({"errors": [{"message": "QuotaExceeded"}]}, 429),
    })
    with pytest.raises(sources.SourceError) as e:
        sources.SPAPISource("cid", "s", "r").search("x")
    assert "10秒" in str(e.value)


# ---------------------------------------------------------------- 絞り込み

def item(title, price, site="rakuten"):
    return Item(site=site, title=title, price=price, url="https://example.com")


def test_accessories_are_excluded_unless_in_keyword():
    opts = SearchOptions(keyword="ゲーム機")
    words, exclude = search.split_words(opts.keyword), opts.exclude_words()
    assert not keep_item(item("ゲーム機 保護フィルム", 500), opts, words, exclude)
    assert keep_item(item("ゲーム機 本体", 30000), opts, words, exclude)

    opts = SearchOptions(keyword="ゲーム機 ケース")
    assert keep_item(item("ゲーム機 ケース 純正", 2000), opts, search.split_words(opts.keyword), opts.exclude_words())


def test_match_all_words_normalizes_width_and_case():
    opts = SearchOptions(keyword="switch 2", hide_accessories=False)
    words = search.split_words(opts.keyword)
    assert keep_item(item("Ｎｉｎｔｅｎｄｏ ＳＷＩＴＣＨ ２", 49980), opts, words, [])
    assert not keep_item(item("Nintendo Switch Lite", 19980), opts, words, [])
    opts.match_all = False
    assert keep_item(item("Nintendo Switch Lite", 19980), opts, words, [])


def test_jan_code_search_skips_title_match():
    opts = SearchOptions(keyword="4902370552416")
    words = search.split_words(opts.keyword)
    assert keep_item(item("商品名にJANはない", 1000), opts, words, opts.exclude_words())


def test_free_shipping_only_filter():
    opts = SearchOptions(keyword="x", free_shipping_only=True, hide_accessories=False)
    words = search.split_words("x")
    def kind(k):
        return Item(site="yahoo", title="x", price=1000, url="https://a", shipping_kind=k)
    assert keep_item(kind(SHIP_FREE), opts, words, [])
    assert keep_item(kind(SHIP_INCLUDED), opts, words, [])
    assert not keep_item(kind(SHIP_EXTRA), opts, words, [])
    assert not keep_item(kind(SHIP_CONDITIONAL), opts, words, [])


# ------------------------------------------------------ 送料・ポイント計算

def priced(site, price, kind, points=0):
    return Item(site=site, title="x", price=price, url="https://a", shipping_kind=kind, points=points)


@pytest.mark.parametrize("site, price, kind, fee, estimated", [
    ("yahoo", 5000, SHIP_FREE, 0, False),
    ("amazon", 5000, SHIP_INCLUDED, 0, False),
    ("yahoo", 5000, SHIP_EXTRA, 800, True),           # 送料別 → 目安を足す
    ("yahoo", 2000, SHIP_CONDITIONAL, 800, True),     # 無料ライン未満
    ("yahoo", 3980, SHIP_CONDITIONAL, 0, True),       # 無料ライン以上
    ("rakuten", 3980, SHIP_EXTRA, 0, True),           # 楽天の送料別は共通ライン以上で0円
    ("rakuten", 3979, SHIP_EXTRA, 800, True),
    ("amazon", 5000, SHIP_UNKNOWN, 0, True),
])
def test_shipping_fee_rules(site, price, kind, fee, estimated):
    assert PriceRules().shipping_fee(priced(site, price, kind)) == (fee, estimated)


def test_rules_from_settings_with_campaign():
    settings = dict(config.DEFAULTS, shipping_estimate="1000", free_shipping_line="5000",
                    campaigns=[{"name": "SPU", "site": "rakuten", "rate": "2.5", "point_type": "limited"}])
    rules = PriceRules.from_settings(settings, today=dt.date(2026, 12, 6))
    item = rules.apply(priced("rakuten", 4400, SHIP_EXTRA, points=40))
    assert item.shipping_fee == 1000                 # 5000円未満なので送料が付く
    assert [(l.label, l.points, l.limited) for l in item.point_lines] == [
        ("通常ポイント", 40, False), ("SPU", 100, True)]   # 税抜4000円の2.5%
    assert item.total_price == 5400
    assert item.effective_price == 5400 - 140
    assert rules.apply(priced("yahoo", 4400, SHIP_EXTRA)).total_points == 0   # 楽天のキャンペーンは対象外


# ----------------------------------------------------------- キャンペーン

DAY = dt.date(2026, 12, 5)   # 土曜日・5のつく日


@pytest.mark.parametrize("fields, active", [
    ({}, True),
    ({"days": "5と0のつく日"}, True),
    ({"days": "0のつく日"}, False),
    ({"days": "土"}, True),
    ({"days": "日曜日"}, False),
    ({"start": "2026-12-04", "end": "2026-12-11"}, True),
    ({"start": "2026-12-06"}, False),
    ({"end": "2026-12-04"}, False),
    ({"enabled": False}, False),
    ({"rate": "0"}, False),
])
def test_campaign_active_on(fields, active):
    campaign = Campaign.from_dict({"name": "c", "site": "rakuten", "rate": "2", **fields})
    assert campaign.active_on(DAY) is active


def test_campaign_min_price_site_and_cap():
    c = Campaign.from_dict({"name": "c", "site": "yahoo", "rate": "5", "cap": "300", "min_price": "3000"})
    assert not c.applies_to("yahoo", 2999, DAY)
    assert c.applies_to("yahoo", 3000, DAY)
    assert not c.applies_to("rakuten", 3000, DAY)
    assert c.points_for(3300) == (150, False)      # 税抜3000円の5%
    assert c.points_for(11000) == (300, True)      # 500pt → 上限300pt


def test_parse_days_reports_unknown_words():
    assert parse_days("5,10、15 日") == ({5, 10, 15}, {6}, [])
    assert parse_days("5のつく日 abc")[2] == ["abc"]


def campaign_rules(*campaigns, limited_value="100", shop_limited="1"):
    settings = dict(config.DEFAULTS, limited_point_value=limited_value,
                    rakuten_shop_points_limited=shop_limited, campaigns=list(campaigns))
    return PriceRules.from_settings(settings, today=DAY)


def test_unentered_campaign_is_shown_but_not_counted():
    rules = campaign_rules(
        {"name": "SPU", "site": "rakuten", "rate": "3", "entry": "none"},
        {"name": "マラソン", "site": "rakuten", "rate": "9", "cap": "500", "entry": "todo"},
        {"name": "5と0の日", "site": "rakuten", "rate": "1", "entry": "done", "days": "5と0のつく日"},
    )
    item = rules.apply(priced("rakuten", 11000, SHIP_FREE, points=100))
    assert [l.label for l in item.point_lines] == ["通常ポイント", "SPU", "5と0の日"]
    assert item.total_points == 100 + 300 + 100
    assert [(l.label, l.points, l.note) for l in item.missed_lines] == [("マラソン", 500, "上限に達しています")]
    assert item.effective_price == 11000 - 500
    assert item.effective_if_entered == 11000 - 1000


def test_limited_points_are_valued_lower():
    rules = campaign_rules({"name": "SPU", "site": "rakuten", "rate": "10"}, limited_value="50")
    item = rules.apply(Item(site="rakuten", title="x", price=11000, url="https://a",
                            shipping_kind=SHIP_FREE, points=100, shop_points=400))
    # 通常100pt + ショップ400pt(期間限定) + SPU1000pt(期間限定) → 100 + (1400 × 50%) = 800円分
    assert item.total_points == 1500 and item.limited_points == 1400
    assert item.point_value == 800
    assert item.effective_price == 11000 - 800


def test_shop_points_can_be_counted_as_normal():
    rules = campaign_rules(limited_value="0", shop_limited="0")
    item = rules.apply(Item(site="rakuten", title="x", price=11000, url="https://a", points=100, shop_points=400))
    assert item.limited_points == 0 and item.point_value == 500


def test_not_started_shop_point_up_is_listed_with_zero():
    item = PriceRules().apply(Item(site="rakuten", title="x", price=1000, url="https://a", points=9,
                                   shop_point_note="ポイント10倍は12/10 20:00から"))
    assert [(l.points, l.note) for l in item.point_lines][-1] == (0, "ポイント10倍は12/10 20:00から")
    assert item.total_points == 9


def test_blank_settings_fall_back_to_defaults():
    rules = PriceRules.from_settings(dict(config.DEFAULTS, shipping_estimate="", free_shipping_line="abc"))
    assert (rules.shipping_estimate, rules.free_line) == (800, 3980)


def test_effective_sort_counts_shipping(monkeypatch):
    """送料別で商品価格が安い商品より、送料無料の商品のほうが実質安ければ上に来る。"""
    settings = dict(config.DEFAULTS, yahoo_app_id="dj00")
    payload = {"hits": [
        {"name": "ゲーム機", "price": 9500, "url": "https://a", "shipping": {"code": 1}},
        {"name": "ゲーム機", "price": 10000, "url": "https://b", "shipping": {"code": 2}},
    ]}
    use_http(monkeypatch, {"shopping.yahooapis.jp": FakeResponse(payload)})

    def run(sort):
        return run_search(SearchOptions(keyword="ゲーム機", sort=sort), settings).items

    assert [i.url for i in run("effective")] == ["https://b", "https://a"]   # 10000 < 9500+800
    assert [i.total_price for i in run("total")] == [10000, 10300]
    assert [i.url for i in run("price")] == ["https://a", "https://b"]


def test_price_range_is_normalized():
    opts = SearchOptions(keyword="x", min_price=5000, max_price=1000)
    assert (opts.min_price, opts.max_price) == (1000, 5000)


# ------------------------------------------------------------- 横断検索

def configured_settings():
    s = dict(config.DEFAULTS)
    s.update(rakuten_app_id="app", rakuten_access_key="pk", yahoo_app_id="dj00")
    return s


def test_run_search_merges_sorts_and_reports_errors(monkeypatch):
    use_http(monkeypatch, {
        "openapi.rakuten.co.jp": FakeResponse(RAKUTEN_PAYLOAD),
        "shopping.yahooapis.jp": FakeResponse(YAHOO_PAYLOAD),
    })
    result = run_search(SearchOptions(keyword="ゲーム機 本体", sort="price"), configured_settings())
    assert not result.demo
    assert [(i.site, i.price) for i in result.items] == [("yahoo", 29800), ("rakuten", 30000)]
    assert result.best.site == "yahoo"

    by_key = {s.site.key: s for s in result.statuses}
    assert by_key["rakuten"].mode == "api" and by_key["rakuten"].fetched == 2 and by_key["rakuten"].kept == 1
    assert by_key["amazon"].mode == "link"           # キー未設定 → リンクのみ
    for flea in ("mercari", "rakuma", "yahoo_flea"):
        assert by_key[flea].mode == "link"
        assert by_key[flea].url == SITE_BY_KEY[flea].search_url("ゲーム機 本体")


def test_effective_price_sort(monkeypatch):
    use_http(monkeypatch, {
        "openapi.rakuten.co.jp": FakeResponse(RAKUTEN_PAYLOAD),
        "shopping.yahooapis.jp": FakeResponse(YAHOO_PAYLOAD),
    })
    result = run_search(SearchOptions(keyword="ゲーム機 本体", sort="effective"), configured_settings())
    # 楽天 30000(送料込)-(272+2454)pt=27274 < Yahoo 29800(送料無料)-298pt=29502
    assert result.best.site == "rakuten"
    assert result.best.effective_price == 27274


def test_one_site_error_does_not_hide_others(monkeypatch):
    use_http(monkeypatch, {
        "openapi.rakuten.co.jp": FakeResponse({"error": "too_many_requests"}, 429),
        "shopping.yahooapis.jp": FakeResponse(YAHOO_PAYLOAD),
    })
    result = run_search(SearchOptions(keyword="ゲーム機 本体"), configured_settings())
    by_key = {s.site.key: s for s in result.statuses}
    assert "数秒待って" in by_key["rakuten"].error
    assert result.best.site == "yahoo"


def test_results_are_cached(monkeypatch):
    fake = use_http(monkeypatch, {"shopping.yahooapis.jp": FakeResponse(YAHOO_PAYLOAD)})
    settings = dict(config.DEFAULTS, yahoo_app_id="dj00")
    run_search(SearchOptions(keyword="ゲーム機"), settings)
    run_search(SearchOptions(keyword="ゲーム機"), settings)
    assert len(fake.calls) == 1


def test_unselected_sites_are_not_searched(monkeypatch):
    fake = use_http(monkeypatch, {
        "openapi.rakuten.co.jp": FakeResponse(RAKUTEN_PAYLOAD),
        "shopping.yahooapis.jp": FakeResponse(YAHOO_PAYLOAD),
    })
    result = run_search(SearchOptions(keyword="ゲーム機", sites=["rakuten", "mercari"]), configured_settings())
    assert [c[1] for c in fake.calls if "yahooapis" in c[1]] == []
    assert result.best.site == "rakuten"
    modes = {s.site.key: s.mode for s in result.statuses}
    assert modes["yahoo"] == "off" and modes["mercari"] == "link"


# ------------------------------------------------------------------ 画面

@pytest.fixture
def client():
    return create_app({"TESTING": True}).test_client()


def test_demo_mode_pages(client):
    page = client.get("/").get_data(as_text=True)
    assert "使い方" in page

    page = client.get("/?q=ゲーム機").get_data(as_text=True)
    assert "デモデータで表示中" in page
    assert "いちばん安い商品" in page
    assert "メルカリで安い順に見る" in page and "ラクマで安い順に見る" in page and "Yahoo!フリマで安い順に見る" in page


def test_result_page_shows_breakdown(client, monkeypatch):
    payload = {"hits": [{"name": "ゲーム機", "price": 2000, "url": "https://a", "shipping": {"code": 1},
                         "point": {"amount": 18}}]}
    use_http(monkeypatch, {"shopping.yahooapis.jp": FakeResponse(payload)})
    config.save({"yahoo_app_id": "dj00", "shipping_estimate": "700"})
    page = client.get("/?q=ゲーム機").get_data(as_text=True)
    assert "送料・ポイント込みの実質価格がいちばん安い商品" in page
    assert "+¥700" in page and "送料+¥700(目安)" in page
    assert "−18pt" in page
    assert "¥2,682" in page                          # 2000 + 700 - 18
    assert "送料の目安 <strong>¥700</strong>" in page


def test_form_unchecked_boxes_are_respected(client):
    page = client.get("/?f=1&q=ゲーム機&s=mercari").get_data(as_text=True)
    assert page.count("検索対象外") == 5


def test_api_search_json(client):
    data = client.get("/api/search?q=ゲーム機").get_json()
    assert data["demo"] is True and data["best"]["price"] > 0
    assert {s["site"] for s in data["sites"]} == set(SITE_BY_KEY)
    assert client.get("/api/search").status_code == 400


def test_settings_save_and_cross_site_block(client):
    res = client.post("/settings", data={"yahoo_app_id": "  dj00abc  "}, headers={"Origin": "http://localhost"})
    assert res.status_code == 302
    saved = json.load(open(config.settings_path(), encoding="utf-8"))
    assert saved["yahoo_app_id"] == "dj00abc"
    assert saved["rakuten_allowed_site"] == "https://example.com"  # 送っていない項目は保持

    res = client.post("/settings", data={"yahoo_app_id": "evil"}, headers={"Origin": "https://evil.example"})
    assert res.status_code == 403
    assert config.load()["yahoo_app_id"] == "dj00abc"


def test_unsafe_urls_are_not_linked(client, monkeypatch):
    payload = {"hits": [{"name": "ゲーム機", "price": 1000, "url": "javascript:alert(1)"}]}
    use_http(monkeypatch, {"shopping.yahooapis.jp": FakeResponse(payload)})
    config.save({"yahoo_app_id": "dj00"})
    page = client.get("/?q=ゲーム機").get_data(as_text=True)
    assert "javascript:alert" not in page


# ------------------------------------------------------ 設定の移行・環境変数

def test_old_extra_rates_are_migrated_to_campaigns():
    with open(config.settings_path(), "w", encoding="utf-8") as f:
        json.dump({"yahoo_app_id": "dj00", "rakuten_extra_point_rate": "2", "yahoo_extra_point_rate": "0"}, f)
    loaded = config.load()
    assert [(c["site"], c["rate"]) for c in loaded["campaigns"]] == [("rakuten", "2")]
    config.save({"default_exclude": "中古"})
    saved = json.load(open(config.settings_path(), encoding="utf-8"))
    assert saved["campaigns"][0]["site"] == "rakuten"
    assert "rakuten_extra_point_rate" not in saved


def test_env_vars_fill_empty_keys_but_are_not_saved(monkeypatch):
    monkeypatch.setenv("SAIYASUNE_YAHOO_APP_ID", "dj00env")
    assert config.load()["yahoo_app_id"] == "dj00env"
    config.save({"default_exclude": "x"})
    assert json.load(open(config.settings_path(), encoding="utf-8"))["yahoo_app_id"] == ""
    config.save({"yahoo_app_id": "dj00file"})
    assert config.load()["yahoo_app_id"] == "dj00file"     # ファイルの値が優先


def test_settings_form_saves_campaigns(client):
    form = {
        "campaign_count": "3",
        "c0_name": "SPU", "c0_site": "rakuten", "c0_rate": "2", "c0_cap": "1000", "c0_entry": "none",
        "c0_point_type": "limited", "c0_enabled": "1",
        "c1_name": "消す", "c1_rate": "1", "c1_delete": "1", "c1_enabled": "1",
        "c2_name": "5のつく日", "c2_site": "yahoo", "c2_rate": "4", "c2_entry": "todo", "c2_days": "5のつく日 xyz",
        "c2_point_type": "limited", "c2_start": "2026-12-01", "c2_end": "2026-12-31", "c2_min_price": "3000",
    }
    res = client.post("/settings", data=form, headers={"Origin": "http://localhost"}, follow_redirects=True)
    page = res.get_data(as_text=True)
    assert "読み取れませんでした" in page and "xyz" in page
    campaigns = config.load()["campaigns"]
    assert [c["name"] for c in campaigns] == ["SPU", "5のつく日"]
    assert campaigns[0]["cap"] == "1000" and campaigns[0]["enabled"] is True
    assert campaigns[1]["enabled"] is False            # 「計算に使う」のチェックなし
    assert (campaigns[1]["entry"], campaigns[1]["start"], campaigns[1]["min_price"]) == ("todo", "2026-12-01", "3000")
    assert 'value="SPU"' in client.get("/settings").get_data(as_text=True)


def test_saving_other_settings_keeps_campaigns(client):
    config.save({"campaigns": [{"name": "SPU", "site": "rakuten", "rate": "2"}]})
    client.post("/settings", data={"default_exclude": "中古"}, headers={"Origin": "http://localhost"})
    assert config.load()["campaigns"][0]["name"] == "SPU"


def test_result_page_shows_campaign_breakdown(client, monkeypatch):
    payload = {"hits": [{"name": "ゲーム機", "price": 11000, "url": "https://a", "shipping": {"code": 2},
                         "point": {"amount": 100, "bonusAmount": 200}}]}
    use_http(monkeypatch, {"shopping.yahooapis.jp": FakeResponse(payload)})
    config.save({"yahoo_app_id": "dj00", "limited_point_value": "50", "campaigns": [
        {"name": "LYPプレミアム", "site": "yahoo", "rate": "2", "entry": "none", "point_type": "limited"},
        {"name": "超PayPay祭", "site": "yahoo", "rate": "10", "cap": "700", "entry": "todo"},
    ]})
    page = client.get("/?q=ゲーム機").get_data(as_text=True)
    assert "LYPプレミアム" in page and "期間限定" in page
    assert "エントリーで+700pt" in page and "「超PayPay祭」+700pt（上限に達しています）" in page
    # 11000 - (通常100 + (ストア200 + LYP200) × 50%) = 10700
    assert "¥10,700" in page
    assert "期間限定ポイントは 50% の価値として数えています" in page


# ------------------------------------------------------------- 接続テスト

def test_check_connections_reports_each_site(monkeypatch):
    use_http(monkeypatch, {
        "openapi.rakuten.co.jp": FakeResponse(RAKUTEN_PAYLOAD),
        "shopping.yahooapis.jp": FakeResponse({"Error": {"Message": "Forbidden"}}, 403),
    })
    results = {r.site: r for r in check.check_connections(configured_settings())}
    assert results["rakuten"].status == "ok" and "2件取得" in results["rakuten"].message
    assert results["rakuten"].sample.price == 500
    assert results["yahoo"].status == "error" and "Client ID" in results["yahoo"].message
    assert results["amazon"].status == "unset"


def test_check_cli_exit_code(monkeypatch, capsys):
    use_http(monkeypatch, {"shopping.yahooapis.jp": FakeResponse(YAHOO_PAYLOAD)})
    config.save({"yahoo_app_id": "dj00"})
    assert check.main([]) == 0
    out = capsys.readouterr().out
    assert "OK  Yahoo!ショッピング" in out and "--  楽天市場" in out


def test_settings_test_button(client, monkeypatch):
    use_http(monkeypatch, {"shopping.yahooapis.jp": FakeResponse(YAHOO_PAYLOAD)})
    config.save({"yahoo_app_id": "dj00"})
    page = client.post("/settings/test", headers={"Origin": "http://localhost"}).get_data(as_text=True)
    assert "✓ 成功" in page and "接続できました" in page
    assert client.post("/settings/test", headers={"Origin": "https://evil.example"}).status_code == 403


# ------------------------------------------------------------------ URL

@pytest.mark.parametrize("key, expected", [
    ("amazon", {"k": ["a b"], "s": ["price-asc-rank"]}),
    ("yahoo", {"p": ["a b"], "X": ["2"]}),
    ("mercari", {"keyword": ["a b"], "status": ["on_sale"], "sort": ["price"], "order": ["asc"]}),
    ("rakuma", {"query": ["a b"], "transaction": ["selling"], "sort": ["sell_price"], "order": ["asc"]}),
    ("yahoo_flea", {"open": ["1"], "sort": ["price"], "order": ["asc"]}),
])
def test_site_urls_sort_by_price(key, expected):
    url = SITE_BY_KEY[key].search_url(" a b ")
    assert parse_qs(urlsplit(url).query) == expected


def test_path_keywords_are_encoded():
    assert SITE_BY_KEY["rakuten"].search_url("a/b c").startswith("https://search.rakuten.co.jp/search/mall/a%2Fb%20c/")
    assert "/search/a%2Fb%20c?" in SITE_BY_KEY["yahoo_flea"].search_url("a/b c")
