"""ポイントアップキャンペーン(SPU・5と0のつく日・買いまわり など)の計算。

キャンペーンの倍率・上限・条件は毎月のように変わるため、アプリには固定で持たず、
利用者が「設定」画面で登録したものを使う。1件ごとに
  上乗せ率(%)・上限ポイント(残り)・エントリーの要否・ポイントの種類(通常/期間限定)・
  期間・対象日(日付や曜日)・最低購入額
を持ち、検索した日の条件に合うものだけを商品ごとに計算する。
"""
from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass
from typing import Optional

WEEKDAYS = "月火水木金土日"  # date.weekday() の 0..6 に対応

ENTRY_NONE = "none"   # エントリー不要
ENTRY_DONE = "done"   # エントリー済み
ENTRY_TODO = "todo"   # 未エントリー(エントリーすれば付く)
ENTRY_LABELS = {ENTRY_NONE: "エントリー不要", ENTRY_DONE: "エントリー済み", ENTRY_TODO: "未エントリー"}

CAMPAIGN_SITES = {"rakuten": "楽天市場", "yahoo": "Yahoo!ショッピング", "amazon": "Amazon"}


def points_excluding_tax(price: int, rate_percent: float) -> int:
    """税抜価格(税込÷1.1)に対するポイント数。楽天・Yahoo!は税抜価格に付与される。"""
    return int(price * 100 // 110 * rate_percent // 100)


def _num(value, cast=float, default=0):
    try:
        text = str(value).replace(",", "").replace("%", "").strip()
        return max(cast(float(text)), 0) if text else default
    except (TypeError, ValueError):
        return default


def _date(value) -> Optional[dt.date]:
    if isinstance(value, dt.date):
        return value
    text = str(value or "").strip().replace("/", "-")
    if not text:
        return None
    try:
        return dt.date.fromisoformat(text)
    except ValueError:
        return None


# よく使う言い方(長いものから順に照合する)
DAY_PHRASES = {
    "5と0のつく日": {5, 10, 15, 20, 25, 30},
    "0と5のつく日": {5, 10, 15, 20, 25, 30},
    "5のつく日": {5, 15, 25},
    "0のつく日": {10, 20, 30},
    "ゾロ目の日": {11, 22},
}


def parse_days(text: str) -> tuple[set[int], set[int], list[str]]:
    """対象日の指定を (日にちの集合, 曜日の集合, 読めなかった語) に分ける。

    例: 「5,10,15,20,25,30」→ 5と0のつく日 / 「日」「土 日」→ 曜日 / 空 → 毎日
    """
    days, weekdays, invalid = set(), set(), []
    text = str(text or "").strip()
    for phrase, numbers in DAY_PHRASES.items():
        if phrase in text:
            days.update(numbers)
            text = text.replace(phrase, " ")
    for token in re.split(r"[\s,、，・/]+", text):
        if not token or token == "毎日":
            continue
        token = token.translate(str.maketrans("０１２３４５６７８９", "0123456789"))
        if token.endswith("日") and token[:-1].isdigit():
            token = token[:-1]           # 「5日」→ 5
        if token.endswith(("曜日", "曜")):
            token = token.rstrip("曜日") or token[0]
        if token.isdigit() and 1 <= int(token) <= 31:
            days.add(int(token))
        elif len(token) == 1 and token in WEEKDAYS:
            weekdays.add(WEEKDAYS.index(token))
        else:
            invalid.append(token)
    return days, weekdays, invalid


@dataclass
class Campaign:
    name: str
    site: str                 # rakuten / yahoo / amazon
    rate: float               # 上乗せ率(%)。税抜価格に対して計算
    cap: int = 0              # 上限ポイント(この期間の残り)。0は上限なし
    entry: str = ENTRY_NONE
    limited: bool = True      # 期間限定ポイントなら True
    start: Optional[dt.date] = None
    end: Optional[dt.date] = None
    days: str = ""            # 対象日(空なら毎日)
    min_price: int = 0        # この金額(税込)以上の購入が条件
    enabled: bool = True

    @classmethod
    def from_dict(cls, d: dict) -> "Campaign":
        entry = d.get("entry") if d.get("entry") in ENTRY_LABELS else ENTRY_NONE
        return cls(
            name=str(d.get("name") or "").strip() or "キャンペーン",
            site=d.get("site") if d.get("site") in CAMPAIGN_SITES else "rakuten",
            rate=_num(d.get("rate")),
            cap=_num(d.get("cap"), int),
            entry=entry,
            limited=str(d.get("point_type", "limited")) != "normal",
            start=_date(d.get("start")),
            end=_date(d.get("end")),
            days=str(d.get("days") or "").strip(),
            min_price=_num(d.get("min_price"), int),
            enabled=bool(d.get("enabled", True)),
        )

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "site": self.site,
            "rate": f"{self.rate:g}",
            "cap": str(self.cap) if self.cap else "",
            "entry": self.entry,
            "point_type": "limited" if self.limited else "normal",
            "start": self.start.isoformat() if self.start else "",
            "end": self.end.isoformat() if self.end else "",
            "days": self.days,
            "min_price": str(self.min_price) if self.min_price else "",
            "enabled": self.enabled,
        }

    # ---- 条件判定

    def active_on(self, day: dt.date) -> bool:
        """その日にキャンペーンが有効か(有効フラグ・期間・対象日)。"""
        if not self.enabled or self.rate <= 0:
            return False
        if self.start and day < self.start:
            return False
        if self.end and day > self.end:
            return False
        days, weekdays, _ = parse_days(self.days)
        if days or weekdays:
            return day.day in days or day.weekday() in weekdays
        return True

    def applies_to(self, site: str, price: int, day: dt.date) -> bool:
        return self.site == site and self.active_on(day) and price >= self.min_price

    def points_for(self, price: int) -> tuple[int, bool]:
        """(付くポイント, 上限で頭打ちになったか)。"""
        points = points_excluding_tax(price, self.rate)
        if self.cap and points > self.cap:
            return self.cap, True
        return points, False

    # ---- 表示用

    def summary(self) -> str:
        parts = [f"+{self.rate:g}%"]
        if self.cap:
            parts.append(f"上限{self.cap:,}pt")
        parts.append("期間限定" if self.limited else "通常ポイント")
        if self.days:
            parts.append(f"対象日 {self.days}")
        if self.start or self.end:
            fmt = lambda d: f"{d.month}/{d.day}" if d else ""  # noqa: E731
            parts.append(f"{fmt(self.start)}〜{fmt(self.end)}")
        if self.min_price:
            parts.append(f"{self.min_price:,}円以上")
        parts.append(ENTRY_LABELS[self.entry])
        return "・".join(parts)


def load_campaigns(raw) -> list[Campaign]:
    if not isinstance(raw, list):
        return []
    return [Campaign.from_dict(d) for d in raw if isinstance(d, dict)]
