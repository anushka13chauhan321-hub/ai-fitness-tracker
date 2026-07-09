"""Report endpoints — weekly/monthly/yearly in pdf/csv/excel (JWT-protected)."""
import io

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.db.session import get_db
from app.models.user import User
from app.services import report_service

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/{period}")
def generate_report(
    period: str,
    format: str = Query("pdf", pattern="^(pdf|csv|excel)$"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if period not in report_service.PERIOD_DAYS:
        raise HTTPException(
            status_code=422, detail="period must be weekly, monthly or yearly"
        )
    data = report_service.build_report_data(db, current_user.id, period)
    content, media_type, filename = report_service.render(data, format)
    return StreamingResponse(
        io.BytesIO(content),
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
