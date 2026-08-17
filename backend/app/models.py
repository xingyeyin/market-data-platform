from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)

from .database import Base


class CollectSource(Base):
    """数据源：如 Steam 行情 / 基金净值。"""

    __tablename__ = "collect_source"

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(32), unique=True, nullable=False, index=True)
    name = Column(String(64), nullable=False)
    enabled = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.now, nullable=False)


class MarketItem(Base):
    """采集标的：一个标的是某数据源下的一个具体对象。"""

    __tablename__ = "market_item"
    __table_args__ = (UniqueConstraint("source_id", "code", name="uq_item_source_code"),)

    id = Column(Integer, primary_key=True, autoincrement=True)
    source_id = Column(Integer, ForeignKey("collect_source.id"), nullable=False, index=True)
    name = Column(String(128), nullable=False)
    code = Column(String(256), nullable=False, index=True)
    market = Column(String(32), nullable=False, default="other")
    extra = Column(Text, nullable=True)
    enabled = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.now, nullable=False)


class PricePoint(Base):
    """行情价格点：同一标的同一时间只保留一条。"""

    __tablename__ = "price_point"
    __table_args__ = (UniqueConstraint("item_id", "ts", name="uq_item_ts"),)

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    item_id = Column(Integer, ForeignKey("market_item.id"), nullable=False, index=True)
    ts = Column(DateTime, nullable=False, index=True)
    price = Column(Float, nullable=False)
    change_pct = Column(Float, nullable=True)
    volume = Column(Float, nullable=True)
    extra = Column(Text, nullable=True)


class CollectLog(Base):
    """每次采集任务的结果日志。"""

    __tablename__ = "collect_log"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    source = Column(String(32), nullable=False, index=True)
    status = Column(String(16), nullable=False, default="running")
    started_at = Column(DateTime, default=datetime.now, nullable=False)
    finished_at = Column(DateTime, nullable=True)
    items_count = Column(Integer, default=0, nullable=False)
    message = Column(Text, nullable=True)
