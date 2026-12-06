"""楽天・Yahoo!・AmazonのAPIに実際につながるかを確かめる。

設定画面の「接続テスト」ボタンから使うほか、コマンドでも実行できる:

    python -m saiyasune.check            # 「ボールペン」で検索して確認
    python -m saiyasune.check 水筒       # キーワードを指定
"""
from __future__ import annotations

import sys
import time
from dataclasses import dataclass
from typing import Optional

from . import config
from .models import Item
from .search import build_sources
from .sites import SITE_BY_KEY
from .sources import SourceError

DEFAULT_KEYWORD = "ボールペン"


@dataclass
class CheckResult:
    site: str
    label: str
    status: str               # "ok" / "error" / "unset"
    message: str
    seconds: float = 0.0
    sample: Optional[Item] = None


def check_connections(settings: dict, keyword: str = DEFAULT_KEYWORD) -> list[CheckResult]:
    sources = build_sources(settings)
    results = []
    for key in ("rakuten", "yahoo", "amazon"):
        label = SITE_BY_KEY[key].label
        source = sources.get(key)
        if source is None:
            results.append(CheckResult(key, label, "unset", "APIキーが未設定です。"))
            continue
        started = time.time()
        try:
            items = source.search(keyword)   # キャッシュを使わずに毎回問い合わせる
        except SourceError as e:
            results.append(CheckResult(key, label, "error", str(e), time.time() - started))
            continue
        except Exception as e:  # 想定外のエラーも内容を見せる
            results.append(CheckResult(key, label, "error", f"予期しないエラー: {e.__class__.__name__}: {e}",
                                       time.time() - started))
            continue
        elapsed = time.time() - started
        if items:
            cheapest = min(items, key=lambda it: it.price)
            results.append(CheckResult(key, label, "ok",
                                       f"接続できました（{getattr(source, 'LABEL', '')}・{len(items)}件取得）",
                                       elapsed, cheapest))
        else:
            results.append(CheckResult(key, label, "ok",
                                       f"接続できましたが「{keyword}」の商品が0件でした", elapsed))
    return results


def main(argv: list[str]) -> int:
    keyword = " ".join(argv) or DEFAULT_KEYWORD
    results = check_connections(config.load(), keyword)
    failed = False
    for r in results:
        mark = {"ok": "OK  ", "error": "NG  ", "unset": "--  "}[r.status]
        print(f"{mark}{r.label}: {r.message}" + (f" [{r.seconds:.1f}秒]" if r.seconds else ""))
        if r.sample:
            print(f"      例: ¥{r.sample.price:,} {r.sample.title[:60]}")
        failed = failed or r.status == "error"
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
