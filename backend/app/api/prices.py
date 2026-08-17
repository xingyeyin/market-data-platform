from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import MarketItem, PricePoint
from ..schemas import PriceOut
from ..services.analyze_service import moving_average

router = APIRouter(prefix="/api/prices", tags=["prices"])


@router.get("", response_model=dict)
def get_prices(
    item_id: int,
    days: int = Query(default=30, ge=1, le=365),
    db: Session = Depends(get_db),
):
    item = db.get(MarketItem, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="标的不存在")
    from datetime import datetime, timedelta

    since = datetime.now() - timedelta(days=days)
    points = db.scalars(
        select(PricePoint)
        .where(PricePoint.item_id == item_id, PricePoint.ts >= since)
        .order_by(PricePoint.ts.asc())
    ).all()
    data = [
        PriceOut(
            ts=p.ts,
            price=p.price,
            change_pct=p.change_pct,
            volume=p.volume,
        ).model_dump()
        for p in points
    ]
    return {
        "item": {"id": item.id, "name": item.name, "market": item.market},
        "points": data,
        "ma5": moving_average(points, 5),
        "ma20": moving_average(points, 20),
    }
