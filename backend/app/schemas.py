from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class SourceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    enabled: bool
    created_at: datetime


class ItemIn(BaseModel):
    source_id: int
    name: str
    code: str
    market: str = "other"
    enabled: bool = True


class ItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source_id: int
    name: str
    code: str
    market: str
    enabled: bool
    created_at: datetime
    latest_price: Optional[float] = None
    latest_ts: Optional[datetime] = None


class PriceOut(BaseModel):
    ts: datetime
    price: float
    change_pct: Optional[float] = None
    volume: Optional[float] = None


class AnomalyOut(BaseModel):
    item_id: int
    item_name: str
    ts: datetime
    price: float
    zscore: float
    reason: str


class SummaryOut(BaseModel):
    total_items: int
    enabled_items: int
    points_30d: int
    anomalies_30d: int
    sources: List[str]
    latest_collect: Optional[str] = None


class CollectLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source: str
    status: str
    started_at: datetime
    finished_at: Optional[datetime] = None
    items_count: int
    message: Optional[str] = None


class CollectResult(BaseModel):
    ok: bool
    source: str
    inserted: int
    failed: int
    message: str
