import json
import logging
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..collectors import COLLECTORS
from ..models import CollectLog, CollectSource, MarketItem, PricePoint

logger = logging.getLogger(__name__)


def _normalize(item: MarketItem, raw: dict | None) -> list[PricePoint]:
    """把采集器返回的原始结果规范化为价格点列表。"""
    if not raw:
        return []
    points: list[PricePoint] = []
    if "points" in raw:  # 批量（基金净值）
        for p in raw["points"]:
            points.append(
                PricePoint(
                    item_id=item.id,
                    ts=p["ts"],
                    price=p["price"],
                    change_pct=p.get("change_pct"),
                    volume=p.get("volume"),
                    extra=json.dumps(p.get("extra"), ensure_ascii=False) if p.get("extra") else None,
                )
            )
    else:  # 单点（Steam 行情）
        points.append(
            PricePoint(
                item_id=item.id,
                ts=datetime.now(),
                price=raw["price"],
                change_pct=None,
                volume=raw.get("volume"),
                extra=json.dumps(raw.get("extra"), ensure_ascii=False) if raw.get("extra") else None,
            )
        )
    return points


def collect_once(db: Session, source_code: str | None = None) -> dict:
    """执行一次采集：按数据源分组抓取 -> 去重 -> 入库 -> 写日志。"""
    sources_q = select(CollectSource).where(CollectSource.enabled.is_(True))
    if source_code:
        sources_q = sources_q.where(CollectSource.code == source_code)
    sources = db.scalars(sources_q).all()

    total_inserted = 0
    total_failed = 0
    messages: list[str] = []

    for source in sources:
        collector_cls = COLLECTORS.get(source.code)
        if collector_cls is None:
            continue
        items = db.scalars(
            select(MarketItem)
            .where(MarketItem.source_id == source.id, MarketItem.enabled.is_(True))
        ).all()
        log = CollectLog(source=source.code, status="running")
        db.add(log)
        db.flush()
        inserted = 0
        failed = 0
        try:
            collector = collector_cls()
            for item in items:
                try:
                    raw = collector.fetch(item)
                    points = _normalize(item, raw)
                    if not points:
                        continue
                    for p in points:
                        exists = db.scalar(
                            select(PricePoint.id).where(
                                PricePoint.item_id == p.item_id,
                                PricePoint.ts == p.ts,
                            )
                        )
                        if exists is None:
                            db.add(p)
                            inserted += 1
                    db.flush()
                except Exception as exc:  # noqa: BLE001 - 单标的失败不影响整体
                    failed += 1
                    logger.warning("标的采集失败 %s/%s: %s", source.code, item.code, exc)
            log.status = "success" if failed == 0 else "partial"
            log.finished_at = datetime.now()
            log.items_count = inserted
            log.message = f"插入 {inserted} 条，失败 {failed} 条（共 {len(items)} 个标的）"
        except Exception as exc:  # noqa: BLE001
            log.status = "failed"
            log.finished_at = datetime.now()
            log.message = str(exc)
        db.commit()
        total_inserted += inserted
        total_failed += failed
        messages.append(f"{source.code}:+{inserted}/fail{failed}")

    return {
        "ok": True,
        "source": source_code or "all",
        "inserted": total_inserted,
        "failed": total_failed,
        "message": "；".join(messages) or "无可用数据源",
    }
