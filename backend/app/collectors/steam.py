import logging
import re

from .base import BaseCollector

logger = logging.getLogger(__name__)


def parse_cny_price(raw: str | None) -> float | None:
    """解析 Steam 返回的价格字符串，如 '¥ 12.34' / '12,345.67'。"""
    if not raw:
        return None
    cleaned = re.sub(r"[^\d.,-]", "", raw.replace("¥", "").replace("￥", ""))
    cleaned = cleaned.replace(",", "")
    try:
        return round(float(cleaned), 4)
    except ValueError:
        return None


class SteamCollector(BaseCollector):
    """Steam 社区市场行情采集（CS2 饰品公开价格接口）。"""

    name = "steam"
    url = "https://steamcommunity.com/market/priceoverview/"
    app_id = 730
    currency = 23  # CNY

    def fetch(self, item) -> dict | None:
        params = {
            "appid": self.app_id,
            "currency": self.currency,
            "market_hash_name": item.code,
        }
        data = self._get_json(self.url, params=params)
        if not data or data.get("success") is not True:
            logger.warning("Steam 接口返回失败: %s", item.code)
            return None
        price = parse_cny_price(data.get("lowest_price"))
        median = parse_cny_price(data.get("median_price"))
        volume = data.get("volume")
        if price is None:
            logger.warning("Steam 价格解析失败: %s", item.code)
            return None
        return {
            "price": price,
            "volume": int(volume) if str(volume).isdigit() else None,
            "extra": {"median_price": median, "raw": data},
        }
