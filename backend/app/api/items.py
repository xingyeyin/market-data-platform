from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import CollectLog, CollectSource, MarketItem, PricePoint
from ..schemas import ItemIn, ItemOut

router = APIRouter(prefix="/api/items", tags=["items"])


def _to_out(db: Session, item: MarketItem) -> ItemOut:
    latest = db.scalar(
        select(PricePoint)
        .where(PricePoint.item_id == item.id)
        .order_by(PricePoint.ts.desc())
        .limit(1)
    )
    out = ItemOut.model_validate(item)
    if latest:
        out.latest_price = latest.price
        out.latest_ts = latest.ts
    return out


@router.get("", response_model=list[ItemOut])
def list_items(source_id: int | None = None, enabled: bool | None = None, db: Session = Depends(get_db)):
    q = select(MarketItem)
    if source_id is not None:
        q = q.where(MarketItem.source_id == source_id)
    if enabled is not None:
        q = q.where(MarketItem.enabled.is_(enabled))
    items = db.scalars(q.order_by(MarketItem.id)).all()
    return [_to_out(db, item) for item in items]


@router.post("", response_model=ItemOut)
def create_item(payload: ItemIn, db: Session = Depends(get_db)):
    source = db.get(CollectSource, payload.source_id)
    if source is None:
        raise HTTPException(status_code=404, detail="数据源不存在")
    exists = db.scalar(
        select(MarketItem).where(
            MarketItem.source_id == payload.source_id,
            MarketItem.code == payload.code,
        )
    )
    if exists:
        raise HTTPException(status_code=400, detail="该标的已存在")
    item = MarketItem(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return _to_out(db, item)


@router.patch("/{item_id}", response_model=ItemOut)
def update_item(item_id: int, payload: dict, db: Session = Depends(get_db)):
    item = db.get(MarketItem, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="标的不存在")
    for key, value in payload.items():
        if key in ("name", "code", "market", "enabled"):
            setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return _to_out(db, item)


@router.delete("/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = db.get(MarketItem, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="标的不存在")
    db.execute(delete(PricePoint).where(PricePoint.item_id == item_id))
    db.delete(item)
    db.commit()
    return {"ok": True}


@router.get("/stats")
def item_stats(db: Session = Depends(get_db)):
    total = db.scalar(select(func.count(MarketItem.id))) or 0
    enabled = db.scalar(select(func.count(MarketItem.id)).where(MarketItem.enabled.is_(True))) or 0
    latest_log = db.scalar(
        select(CollectLog).order_by(CollectLog.started_at.desc()).limit(1)
    )
    return {
        "total": total,
        "enabled": enabled,
        "latest_collect": latest_log.started_at.strftime("%Y-%m-%d %H:%M:%S") if latest_log else None,
    }
