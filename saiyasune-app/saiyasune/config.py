"""設定(APIキーなど)の読み書き。

設定はアプリのフォルダ直下の settings.json に保存する(Gitには含めない)。
環境変数 SAIYASUNE_SETTINGS で保存先を変更できる。
APIキーなどは環境変数 SAIYASUNE_<項目名の大文字>(例: SAIYASUNE_YAHOO_APP_ID)でも渡せる
(settings.json 側が空のときに使う)。
"""
from __future__ import annotations

import json
import os
import tempfile
import threading

APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DEFAULTS: dict[str, str] = {
    # 楽天ウェブサービス(2026年刷新後: アプリID + アクセスキー の2つが必要)
    "rakuten_app_id": "",
    "rakuten_access_key": "",
    "rakuten_allowed_site": "https://example.com",
    # Yahoo!デベロッパーネットワーク Client ID
    "yahoo_app_id": "",
    # Amazon: Keepa APIキー(有料) または SP-API(大口出品者)のどちらか
    "keepa_api_key": "",
    "spapi_client_id": "",
    "spapi_client_secret": "",
    "spapi_refresh_token": "",
    # 検索のたびに自動で付ける除外ワード(スペース区切り)
    "default_exclude": "",
    # 送料・ポイントの計算
    "shipping_estimate": "800",        # 送料別の商品に足す送料の目安(円)
    "free_shipping_line": "3980",      # この金額以上は「条件付き送料無料」を無料とみなす(円)
    "limited_point_value": "100",      # 期間限定ポイントを何%の価値として数えるか
    "rakuten_shop_points_limited": "1",  # 楽天のショップ別ポイントアップ分を期間限定として数える
    "yahoo_shop_points_limited": "1",    # Yahoo!のストアのポイントアップ分を期間限定として数える
}

# 文字列以外の設定(キャンペーン一覧)
LIST_KEYS = ("campaigns",)

# 以前の版の「上乗せポイント率」→ キャンペーンへ移行する
_OLD_EXTRA_RATES = {"rakuten_extra_point_rate": "rakuten", "yahoo_extra_point_rate": "yahoo"}

_lock = threading.Lock()


def settings_path() -> str:
    return os.environ.get("SAIYASUNE_SETTINGS") or os.path.join(APP_DIR, "settings.json")


def _read_file() -> dict:
    try:
        with open(settings_path(), encoding="utf-8") as f:
            saved = json.load(f)
    except (OSError, ValueError):
        # ファイルがない・壊れている場合は既定値で動かす(保存し直せば直る)
        return {}
    return saved if isinstance(saved, dict) else {}


def _migrate(saved: dict) -> list:
    """以前の版の上乗せポイント率をキャンペーン1件ずつに置き換える。"""
    campaigns = []
    for key, site in _OLD_EXTRA_RATES.items():
        rate = str(saved.get(key) or "").strip()
        try:
            if float(rate) > 0:
                campaigns.append({"name": "上乗せポイント（以前の設定から移行）", "site": site,
                                  "rate": rate, "entry": "none", "point_type": "limited",
                                  "enabled": True})
        except ValueError:
            pass
    return campaigns


def load() -> dict:
    data: dict = dict(DEFAULTS)
    data["campaigns"] = []
    saved = _read_file()
    for key in DEFAULTS:
        value = saved.get(key)
        if isinstance(value, str):
            data[key] = value
    if isinstance(saved.get("campaigns"), list):
        data["campaigns"] = [c for c in saved["campaigns"] if isinstance(c, dict)]
    else:
        data["campaigns"] = _migrate(saved)
    for key in DEFAULTS:
        env = os.environ.get("SAIYASUNE_" + key.upper())
        if env and not data[key]:
            data[key] = env.strip()
    return data


def save(values: dict) -> dict:
    """既知のキーだけを(文字列は前後の空白を除いて)保存する。"""
    data = {key: value for key, value in _read_file().items() if key in DEFAULTS or key in LIST_KEYS}
    for key in DEFAULTS:
        data.setdefault(key, DEFAULTS[key])
    if "campaigns" not in data:
        data["campaigns"] = load()["campaigns"]
    for key in DEFAULTS:
        if key in values:
            data[key] = (values[key] or "").strip()
    for key in LIST_KEYS:
        if isinstance(values.get(key), list):
            data[key] = values[key]
    path = settings_path()
    folder = os.path.dirname(path) or "."
    with _lock:
        fd, tmp = tempfile.mkstemp(dir=folder, prefix=".settings-", suffix=".json")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            os.replace(tmp, path)
        except BaseException:
            try:
                os.remove(tmp)
            except OSError:
                pass
            raise
    return data
