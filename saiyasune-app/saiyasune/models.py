"""検索結果の共通データ型。"""
from __future__ import annotations

from dataclasses import dataclass, field

# 送料の区分
SHIP_FREE = "free"                # 送料無料
SHIP_INCLUDED = "included"        # 送料込みの価格(Amazonの送料込み価格など)
SHIP_CONDITIONAL = "conditional"  # 条件付き送料無料(一定額以上で無料)
SHIP_EXTRA = "extra"              # 送料別
SHIP_UNKNOWN = "unknown"          # 不明


@dataclass
class PointLine:
    """ポイントの内訳1行(通常ポイント・ショップのポイントアップ・各キャンペーン)。"""

    label: str
    points: int
    limited: bool = False   # 期間限定ポイントなら True
    note: str = ""          # 「上限に達しています」「12/11 01:59まで」など

    def to_dict(self) -> dict:
        return {"label": self.label, "points": self.points, "limited": self.limited, "note": self.note}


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
    points: int = 0      # サイトの通常ポイント(基本分)
    shop_points: int = 0  # ショップ(ストア)独自のポイントアップ分
    shop_point_note: str = ""  # 「ポイント10倍(12/11 01:59まで)」など
    condition: str = ""  # 「新品」「中古」など。分からなければ空
    demo: bool = False   # デモデータなら True

    # ---- 以下は検索時に設定(送料の目安・キャンペーン)から計算して入れる
    shipping_fee: int = 0             # 足した送料
    shipping_estimated: bool = False  # 送料が目安(推定)なら True
    point_lines: list = field(default_factory=list)   # 付与されるポイントの内訳 [PointLine]
    missed_lines: list = field(default_factory=list)  # 未エントリーで付かないキャンペーン [PointLine]
    limited_value: int = 100          # 期間限定ポイントを何%の価値として数えるか

    @property
    def total_points(self) -> int:
        if self.point_lines:
            return sum(line.points for line in self.point_lines)
        return self.points + self.shop_points

    @property
    def limited_points(self) -> int:
        return sum(line.points for line in self.point_lines if line.limited)

    @property
    def missed_points(self) -> int:
        return sum(line.points for line in self.missed_lines)

    @property
    def point_value(self) -> int:
        """ポイントの円換算(期間限定ポイントは limited_value % で数える)。"""
        limited = self.limited_points
        return self.total_points - limited + limited * self.limited_value // 100

    @property
    def missed_value(self) -> int:
        """未エントリーのキャンペーンにエントリーした場合に増えるポイントの円換算。"""
        return sum(line.points * (self.limited_value if line.limited else 100) // 100
                   for line in self.missed_lines)

    @property
    def effective_if_entered(self) -> int:
        return max(self.effective_price - self.missed_value, 0)

    @property
    def total_price(self) -> int:
        """送料込みの支払額。"""
        return self.price + self.shipping_fee

    @property
    def effective_price(self) -> int:
        """送料込みの支払額からポイント(円換算)を差し引いた実質価格。"""
        return max(self.total_price - self.point_value, 0)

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
            "limited_points": self.limited_points,
            "point_value": self.point_value,
            "point_lines": [line.to_dict() for line in self.point_lines],
            "missed_lines": [line.to_dict() for line in self.missed_lines],
            "effective_price": self.effective_price,
            "url": self.url,
            "image": self.image,
            "shop": self.shop,
            "condition": self.condition,
            "demo": self.demo,
        }
