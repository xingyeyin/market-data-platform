import logging
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session

from .api import items, prices, reports, stats
from .config import get_settings
from .database import SessionLocal, engine, get_db
from .models import Base, CollectSource
from .scheduler import start_scheduler
from .services.collect_service import collect_once

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")

_scheduler = None


@asynccontextmanager
async def lifespan(_app: FastAPI):
    global _scheduler
    Base.metadata.create_all(bind=engine)
    _scheduler = start_scheduler()
    yield
    if _scheduler:
        _scheduler.shutdown(wait=False)


app = FastAPI(title="行情数据采集分析平台", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(items.router)
app.include_router(prices.router)
app.include_router(stats.router)
app.include_router(reports.router)


@app.get("/api/health")
def health():
    return {"status": "ok", "app": "market-data-platform", "version": "1.0.0"}


@app.get("/api/sources")
def sources(db: Session = Depends(get_db)):
    rows = db.scalars(select(CollectSource).order_by(CollectSource.id)).all()
    return [
        {
            "id": s.id,
            "code": s.code,
            "name": s.name,
            "enabled": s.enabled,
        }
        for s in rows
    ]


@app.post("/api/collect")
def trigger_collect(source: str | None = None):
    db = SessionLocal()
    try:
        return collect_once(db, source)
    finally:
        db.close()


@app.get("/")
def root():
    return {"message": "行情数据采集分析平台 API 已启动", "docs": "/docs"}
