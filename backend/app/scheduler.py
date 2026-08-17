import logging

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

from .config import get_settings
from .database import SessionLocal
from .services.collect_service import collect_once

logger = logging.getLogger(__name__)


def _job(source: str):
    db = SessionLocal()
    try:
        result = collect_once(db, source)
        logger.info("定时采集 %s 完成: %s", source, result)
    finally:
        db.close()


def start_scheduler() -> BackgroundScheduler | None:
    settings = get_settings()
    if not settings.scheduler_enabled:
        logger.info("定时采集已关闭")
        return None
    scheduler = BackgroundScheduler(timezone="Asia/Shanghai")
    scheduler.add_job(
        _job,
        trigger=IntervalTrigger(seconds=settings.steam_collect_interval),
        args=["steam"],
        id="collect_steam",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    scheduler.add_job(
        _job,
        trigger=IntervalTrigger(seconds=settings.fund_collect_interval),
        args=["fund"],
        id="collect_fund",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    scheduler.start()
    logger.info("定时采集任务已启动")
    return scheduler
