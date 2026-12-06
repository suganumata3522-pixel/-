"""設定(APIキーなど)の読み書き。

設定はアプリのフォルダ直下の settings.json に保存する(Gitには含めない)。
環境変数 SAIYASUNE_SETTINGS で保存先を変更できる。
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
    "rakuten_extra_point_rate": "0",   # 楽天でSPUなどにより上乗せされるポイント率(%)
    "yahoo_extra_point_rate": "0",     # Yahoo!でLYPプレミアムなどにより上乗せされるポイント率(%)
}

_lock = threading.Lock()


def settings_path() -> str:
    return os.environ.get("SAIYASUNE_SETTINGS") or os.path.join(APP_DIR, "settings.json")


def load() -> dict[str, str]:
    data = dict(DEFAULTS)
    path = settings_path()
    try:
        with open(path, encoding="utf-8") as f:
            saved = json.load(f)
    except FileNotFoundError:
        return data
    except (OSError, ValueError):
        # 壊れたファイルは無視して既定値で動かす(保存し直せば直る)
        return data
    if isinstance(saved, dict):
        for key in DEFAULTS:
            value = saved.get(key)
            if isinstance(value, str):
                data[key] = value
    return data


def save(values: dict[str, str]) -> dict[str, str]:
    """既知のキーだけを前後の空白を除いて保存する。"""
    data = load()
    for key in DEFAULTS:
        if key in values:
            data[key] = (values[key] or "").strip()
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
