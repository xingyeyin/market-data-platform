import logging
from datetime import datetime

from .base import BaseCollector

logger = logging.getLogger(__name__)


class FundCollector(BaseCollector):
    """天天基金公开净值接口采集（东方财富公开数据）。"""

    name = "fund"
    url = "https://api.fund.eastmoney.com/f10/lsjz"
    headers = {
        "Referer": "http://fundf10.eastmoney.com/",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    }

    def fetch(self, item) -> dict | None:
        params = {"fundCode": item.code, "pageIndex": 1, "pageSize": 30}
        data = self._get_json(self.url, params=params, headers=self.headers)
        rows = (data or {}).get("Data") or {}
        lsjz = rows.get("LSJZList") or []
        points = []
        for row in lsjz:
            try:
                date = datetime.strptime(row["FSRQ"], "%Y-%m-%d")
                price = float(row["DWJZ"])
            except (KeyError, ValueError, TypeError):
                continue
            change = None
            try:
                change = float(row.get("JZZZL")) if row.get("JZZZL") not in (None, "") else None
            except (ValueError, TypeError):
                pass
            points.append({"ts": date, "price": price, "change_pct": change, "volume": None})
        if not points:
            logger.warning("基金净值接口无数据: %s", item.code)
            return None
        return {"points": points}
