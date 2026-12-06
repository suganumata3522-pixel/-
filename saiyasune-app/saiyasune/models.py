"""検索結果の共通データ型。"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Item:
    """各サイトの検索結果1件。どのサイトの結果もこの形にそろえる。"""

    site: str            # サイトのキー(amazon / rakuten / yahoo ...)
    title: str
    price: int           # 表示価格(円・税込)
    url: str
    image: str = ""
    shop: str = ""
    shipping: str = ""   # 「送料無料」「送料別」など。分からなければ空
    points: int = 0      # 付与ポイントの目安(円相当)
    condition: str = ""  # 「新品」「中古」など。分からなければ空
    demo: bool = False   # デモデータなら True

    @property
    def effective_price(self) -> int:
        """ポイントを差し引いた実質価格。"""
        return max(self.price - self.points, 0)

    def to_dict(self) -> dict:
        return {
            "site": self.site,
            "title": self.title,
            "price": self.price,
            "effective_price": self.effective_price,
            "url": self.url,
            "image": self.image,
            "shop": self.shop,
            "shipping": self.shipping,
            "points": self.points,
            "condition": self.condition,
            "demo": self.demo,
        }
