import io
from datetime import datetime, timedelta

from openpyxl import Workbook
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import MarketItem, PricePoint
from .analyze_service import moving_average


def _rows(db: Session, item: MarketItem, days: int) -> list[tuple]:
    since = datetime.now() - timedelta(days=days)
    points = db.scalars(
        select(PricePoint)
        .where(PricePoint.item_id == item.id, PricePoint.ts >= since)
        .order_by(PricePoint.ts.asc())
    ).all()
    ma5 = moving_average(points, 5)
    ma20 = moving_average(points, 20)
    return [
        (item.name, p.ts.strftime("%Y-%m-%d %H:%M:%S"), p.price, p.change_pct, p.volume, ma5[i], ma20[i])
        for i, p in enumerate(points)
    ]


def export_csv(db: Session, days: int = 30) -> bytes:
    items = db.scalars(select(MarketItem).where(MarketItem.enabled.is_(True))).all()
    lines = ["标的,时间,价格,涨跌幅%,成交量,MA5,MA20"]
    for item in items:
        for row in _rows(db, item, days):
            lines.append(",".join("" if v is None else str(v) for v in row))
    return "\n".join(lines).encode("utf-8-sig")


def export_xlsx(db: Session, days: int = 30) -> bytes:
    items = db.scalars(select(MarketItem).where(MarketItem.enabled.is_(True))).all()
    wb = Workbook()
    ws = wb.active
    ws.title = "汇总"
    ws.append(["标的", "市场", "价格点数", "最新价格"])
    for item in items:
        rows = _rows(db, item, days)
        ws.append([item.name, item.market, len(rows), rows[-1][2] if rows else None])
        sheet = wb.create_sheet(title=item.name[:28] or "sheet")
        sheet.append(["时间", "价格", "涨跌幅%", "成交量", "MA5", "MA20"])
        for row in rows:
            sheet.append(list(row[1:]))
    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()
