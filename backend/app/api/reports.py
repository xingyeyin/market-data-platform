from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

from ..database import get_db
from ..services.report_service import export_csv, export_xlsx

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.get("/export")
def export(
    fmt: str = Query(default="csv", pattern="^(csv|xlsx)$"),
    days: int = Query(default=30, ge=1, le=365),
    db: Session = Depends(get_db),
):
    if fmt == "csv":
        content = export_csv(db, days)
        return Response(
            content,
            media_type="text/csv; charset=utf-8",
            headers={"Content-Disposition": "attachment; filename=market_report.csv"},
        )
    content = export_xlsx(db, days)
    return Response(
        content,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=market_report.xlsx"},
    )
