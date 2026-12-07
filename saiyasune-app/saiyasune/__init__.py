"""最安値まとめ検索アプリ(Flask)。"""
from __future__ import annotations

from urllib.parse import urlsplit

from flask import Flask, abort, flash, jsonify, redirect, render_template, request, url_for

from . import config
from .campaigns import (CAMPAIGN_SITES, ENTRY_LABELS, Campaign, load_campaigns,
                        parse_days)
from .models import SHIP_FREE, SHIP_INCLUDED, SHIP_UNKNOWN, Item
from .search import SORTS, PriceRules, SearchOptions, build_sources, clear_cache, run_search, to_int
from .sites import SITE_BY_KEY, SITES


def display_price(item: Item, sort: str) -> int:
    """並び順に合わせて大きく表示する金額。"""
    if sort == "effective":
        return item.effective_price
    if sort == "total":
        return item.total_price
    return item.price


def shipping_text(item: Item, rules: PriceRules) -> str:
    if item.shipping_kind == SHIP_FREE:
        return "送料無料"
    if item.shipping_kind == SHIP_INCLUDED:
        return "送料込"
    if item.shipping_kind == SHIP_UNKNOWN and not item.shipping_fee:
        return "送料不明"
    if item.shipping_fee:
        return f"送料+¥{item.shipping_fee:,}(目安)"
    return f"送料0円({rules.free_line:,}円以上)"


def options_from_args(args, settings: dict) -> SearchOptions:
    """クエリ文字列から検索条件を作る。

    チェックボックスは未チェックだと値が送られないため、フォームから送信されたこと
    (隠し項目 f=1)を見て「未チェック」と「初回表示(既定値)」を区別する。
    """
    submitted = args.get("f") == "1"
    sites = [k for k in args.getlist("s") if k in SITE_BY_KEY] if submitted else [s.key for s in SITES]
    return SearchOptions(
        keyword=args.get("q", ""),
        sites=sites,
        exclude=args.get("x", settings.get("default_exclude", "")) if submitted
        else settings.get("default_exclude", ""),
        min_price=to_int(args.get("min")),
        max_price=to_int(args.get("max")),
        match_all=args.get("all") == "1" if submitted else True,
        hide_accessories=args.get("acc") == "1" if submitted else True,
        free_shipping_only=args.get("ship") == "1",
        cheapest_first=args.get("mode") == "cheap",
        sort=args.get("sort", "effective"),
    )


CAMPAIGN_FIELDS = ("name", "site", "rate", "cap", "entry", "point_type", "start", "end", "days", "min_price")


def campaigns_from_form(form) -> tuple[list[dict], list[str]]:
    """設定画面のキャンペーン欄(c0_name, c0_rate, ...)を読み取る。戻り値: (一覧, 注意メッセージ)。"""
    campaigns, warnings = [], []
    count = to_int(form.get("campaign_count"), 0)
    for i in range(min(count, 100)):
        row = {f: (form.get(f"c{i}_{f}") or "").strip() for f in CAMPAIGN_FIELDS}
        if form.get(f"c{i}_delete") == "1" or not (row["name"] or row["rate"]):
            continue
        label = row["name"] or f"{i + 1}件目"
        campaign = Campaign.from_dict({**row, "enabled": form.get(f"c{i}_enabled") == "1"})
        if campaign.rate <= 0:
            warnings.append(f"キャンペーン「{label}」: 上乗せ率(%)を入れてください（保存はしましたが計算には使いません）。")
        _, _, invalid = parse_days(row["days"])
        if invalid:
            warnings.append(f"キャンペーン「{label}」: 対象日の「{'・'.join(invalid)}」は読み取れませんでした。"
                            "「5と0のつく日」「5,10,15」「日」(曜日)のように入れてください。")
        if campaign.start and campaign.end and campaign.start > campaign.end:
            warnings.append(f"キャンペーン「{label}」: 開始日が終了日より後になっています。")
        campaigns.append(campaign.to_dict())
    return campaigns, warnings


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "saiyasune-local-app"  # ローカル専用(flashメッセージ用)
    if test_config:
        app.config.update(test_config)
    app.json.ensure_ascii = False

    @app.template_filter("yen")
    def yen(value) -> str:
        return f"{int(value):,}"

    @app.template_filter("safe_url")
    def safe_url(value) -> str:
        """APIから来たURLは http/https のものだけリンクにする。"""
        value = (value or "").strip()
        return value if urlsplit(value).scheme in ("http", "https") else "#"

    @app.context_processor
    def inject_globals():
        return {"SITES": SITES, "SORTS": SORTS, "display_price": display_price,
                "shipping_text": shipping_text}

    def same_origin() -> bool:
        """他のWebサイトからこのアプリの設定を書き換えられないようにする。"""
        own = urlsplit(request.host_url)
        for header in ("Origin", "Referer"):
            value = request.headers.get(header)
            if value:
                other = urlsplit(value)
                return (other.scheme, other.netloc) == (own.scheme, own.netloc)
        return True

    @app.get("/")
    def index():
        settings = config.load()
        opts = options_from_args(request.args, settings)
        result = run_search(opts, settings) if opts.keyword else None
        configured = build_sources(settings)
        return render_template("index.html", opts=opts, result=result,
                               configured=configured, demo=not configured)

    @app.get("/api/search")
    def api_search():
        settings = config.load()
        opts = options_from_args(request.args, settings)
        if not opts.keyword:
            return jsonify({"error": "q(キーワード)を指定してください"}), 400
        return jsonify(run_search(opts, settings).to_dict())

    @app.route("/settings", methods=["GET", "POST"])
    def settings_page():
        if request.method == "POST":
            if not same_origin():
                abort(403)
            values = {key: request.form[key] for key in config.DEFAULTS if key in request.form}
            if "rakuten_allowed_site" in values and not values["rakuten_allowed_site"].strip():
                values["rakuten_allowed_site"] = config.DEFAULTS["rakuten_allowed_site"]
            if "campaign_count" in request.form:
                values["campaigns"], warnings = campaigns_from_form(request.form)
                for message in warnings:
                    flash(message, "warn")
            config.save(values)
            clear_cache()
            flash("設定を保存しました。", "ok")
            return redirect(url_for("settings_page"))
        return render_settings()

    @app.post("/settings/test")
    def settings_test():
        if not same_origin():
            abort(403)
        from .check import check_connections  # python -m saiyasune.check と二重に読み込まないよう遅延import
        return render_settings(test_results=check_connections(config.load()))

    def render_settings(test_results=None):
        settings = config.load()
        campaigns = load_campaigns(settings.get("campaigns"))
        rules = PriceRules.from_settings(settings)
        return render_template("settings.html", settings=settings, sources=build_sources(settings),
                               campaigns=campaigns, active=rules.active_campaigns(), today=rules.today,
                               test_results=test_results, CAMPAIGN_SITES=CAMPAIGN_SITES,
                               ENTRY_LABELS=ENTRY_LABELS)

    return app
