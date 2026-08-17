from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import CollectLog
from ..schemas import CollectLogOut
from ..services.analyze_service import dashboard_summary

router = APIRouter(prefix="/api/stats", tags=["stats"])


@router.get("/summary")
def summary(days: int = Query(default=30, ge=1, le=365), db: Session = Depends(get_db)):
    data = dashboard_summary(db, days)
    return data


@router.get("/logs", response_model=list[CollectLogOut])
def logs(limit: int = Query(default=20, ge=1, le=100), db: Session = Depends(get_db)):
    logs = db.scalars(select(CollectLog).order_by(CollectLog.started_at.desc()).limit(limit)).all()
    return logs
