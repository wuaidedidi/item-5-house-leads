from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.entities import CustomerSegment
from app.schemas.dashboard import SegmentOut
from app.core.errors import success_response

router = APIRouter(prefix="/segments", tags=["客户分层"])


@router.get("")
def list_segments(db: Session = Depends(get_db), _: object = Depends(get_current_user)):
    rows = db.scalars(select(CustomerSegment).order_by(CustomerSegment.sort_order.asc(), CustomerSegment.id.asc())).all()
    return success_response(
        [
            {
                "id": row.id,
                "name": row.name,
                "code": row.code,
                "description": row.description,
                "color": row.color,
                "sortOrder": row.sort_order,
            }
            for row in rows
        ]
    )
