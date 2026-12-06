"""検索結果の共通データ型。"""
from __future__ import annotations

from dataclasses import dataclass

# 送料の区分
SHIP_FREE = "free"                # 送料無料
SHIP_INCLUDED = "included"        # 送料込みの価格(Amazonの送料込み価格など)
SHIP_CONDITIONAL = "conditional"  # 条件付き送料無料(一定額以上で無料)
SHIP_EXTRA = "extra"              # 送料別
SHIP_UNKNOWN = "unknown"          # 不明


@dataclass
class Item:
    """各サイトの検索結果1件。どのサイトの結果もこの形にそろえる。"""

    site: str            # サイトのキー(amazon / rakuten / yahoo ...)
    title: str
    price: int           # 商品価格(円・税込)
    url: str
    image: str = ""
    shop: str = ""
    shipping: str = ""   # サイトの表記(「送料無料」「送料別」など)
    shipping_kind: str = SHIP_UNKNOWN
    points: int = 0      # サイトが示す付与ポイント(通常+ショップのポイントアップ)
    condition: str = ""  # 「新品」「中古」など。分からなければ空
    demo: bool = False   # デモデータなら True

    # ---- 以下は検索時に設定(送料の目安・上乗せポイント率)から計算して入れる
    shipping_fee: int = 0             # 足した送料
    shipping_estimated: bool = False  # 送料が目安(推定)なら True
    bonus_points: int = 0             # 設定の上乗せポイント率による分

    @property
    def total_points(self) -> int:
        return self.points + self.bonus_points

    @property
    def total_price(self) -> int:
        """送料込みの支払額。"""
        return self.price + self.shipping_fee

    @property
    def effective_price(self) -> int:
        """送料込みの支払額からポイントを差し引いた実質価格。"""
        return max(self.total_price - self.total_points, 0)

    def to_dict(self) -> dict:
        return {
            "site": self.site,
            "title": self.title,
            "price": self.price,
            "shipping": self.shipping,
            "shipping_kind": self.shipping_kind,
            "shipping_fee": self.shipping_fee,
            "shipping_estimated": self.shipping_estimated,
            "total_price": self.total_price,
            "points": self.total_points,
            "effective_price": self.effective_price,
            "url": self.url,
            "image": self.image,
            "shop": self.shop,
            "condition": self.condition,
            "demo": self.demo,
        }
