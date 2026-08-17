import math
from datetime import datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..models import MarketItem, PricePoint


def _series(db: Session, item_id: int, days: int) -> list[PricePoint]:
    since = datetime.now() - timedelta(days=days)
    return list(
        db.scalars(
            select(PricePoint)
            .where(PricePoint.item_id == item_id, PricePoint.ts >= since)
            .order_by(PricePoint.ts.asc())
        ).all()
    )


def moving_average(points: list[PricePoint], window: int) -> list[float | None]:
    if window <= 0 or not points:
        return [None] * len(points)
    result: list[float | None] = []
    total = 0.0
    queue: list[float] = []
    for p in points:
        total += p.price
        queue.append(p.price)
        if len(queue) > window:
            total -= queue.pop(0)
        result.append(round(total / len(queue), 4) if queue else None)
    return result


def detect_anomalies(points: list[PricePoint], z_threshold: float = 3.0) -> list[dict]:
    """基于 z-score 的简单异常检测（|z| > threshold 视为异常）。"""
    if len(points) < 4:
        return []
    prices = [p.price for p in points]
    mean = sum(prices) / len(prices)
    var = sum((x - mean) ** 2 for x in prices) / len(prices)
    std = math.sqrt(var)
    if std < 1e-9:
        return []
    anomalies = []
    for p in points:
        z = (p.price - mean) / std
        if abs(z) > z_threshold:
            anomalies.append(
                {
                    "ts": p.ts,
                    "price": p.price,
                    "zscore": round(z, 3),
                    "reason": "价格偏离均值超过 3σ" if z > 0 else "价格低于均值超过 3σ",
                }
            )
    return anomalies


def item_summary(db: Session, item: MarketItem, days: int = 30) -> dict:
    points = _series(db, item.id, days)
    if not points:
        return {"item_id": item.id, "item_name": item.name, "latest": None, "points": 0}
    latest = points[-1]
    prev = points[0]
    change_7d = None
    change_30d = None
    since_7d = datetime.now() - timedelta(days=7)
    since_30d = datetime.now() - timedelta(days=30)
    for p in reversed(points):
        if change_30d is None and p.ts <= since_30d:
            change_30d = round((latest.price - p.price) / p.price * 100, 2) if p.price else None
        if change_7d is None and p.ts <= since_7d:
            change_7d = round((latest.price - p.price) / p.price * 100, 2) if p.price else None
    returns = []
    for a, b in zip(points, points[1:]):
        if a.price:
            returns.append((b.price - a.price) / a.price)
    volatility = round((sum(r * r for r in returns) / len(returns)) ** 0.5 * 100, 3) if returns else None
    anomalies = detect_anomalies(points)
    return {
        "item_id": item.id,
        "item_name": item.name,
        "market": item.market,
        "latest": latest.price,
        "latest_ts": latest.ts,
        "day_change": round((latest.price - points[-2].price) / points[-2].price * 100, 2)
        if len(points) >= 2 and points[-2].price
        else None,
        "change_7d": change_7d,
        "change_30d": change_30d,
        "volatility": volatility,
        "points": len(points),
        "anomalies": len(anomalies),
    }


def dashboard_summary(db: Session, days: int = 30) -> dict:
    items = db.scalars(select(MarketItem).where(MarketItem.enabled.is_(True))).all()
    total_points = db.scalar(
        select(func.count(PricePoint.id)).where(PricePoint.ts >= datetime.now() - timedelta(days=days))
    ) or 0
    summaries = [item_summary(db, item, days) for item in items]
    anomalies: list[dict] = []
    for s in summaries:
        points = _series(db, s["item_id"], days)
        for a in detect_anomalies(points):
            anomalies.append(
                {
                    "item_id": s["item_id"],
                    "item_name": s["item_name"],
                    "ts": a["ts"],
                    "price": a["price"],
                    "zscore": a["zscore"],
                    "reason": a["reason"],
                }
            )
    anomalies.sort(key=lambda x: x["ts"], reverse=True)
    return {
        "items": summaries,
        "total_items": len(items),
        "points": total_points,
        "anomalies": anomalies[:50],
    }
