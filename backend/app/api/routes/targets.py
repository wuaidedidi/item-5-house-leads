from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.errors import BusinessError
from app.db.session import get_db
from app.models.entities import SalesTarget, User
from app.models.enums import UserRole
from app.schemas.dashboard import TargetIn
from app.core.errors import success_response

router = APIRouter(prefix="/targets", tags=["业绩目标"])


def require_admin(current_user: User = Depends(get_current_user)):
    if current_user.role != UserRole.admin:
        raise BusinessError("当前账号没有操作权限", 403)
    return current_user


@router.get("")
def list_targets(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    rows = db.scalars(select(SalesTarget).order_by(SalesTarget.target_month.desc(), SalesTarget.id.desc())).all()
    return success_response(
        [
            {
                "id": row.id,
                "userId": row.user_id,
                "targetMonth": row.target_month,
                "targetAmount": float(row.target_amount),
                "achievedAmount": float(row.achieved_amount),
            }
            for row in rows
        ]
    )


@router.post("")
def create_or_update_target(payload: TargetIn, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    target = db.scalar(
        select(SalesTarget).where(
            SalesTarget.user_id == payload.user_id,
            SalesTarget.target_month == payload.target_month,
        )
    )
    if not target:
        target = SalesTarget(
            user_id=payload.user_id,
            target_month=payload.target_month,
            target_amount=payload.target_amount,
            achieved_amount=0,
        )
    else:
        target.target_amount = payload.target_amount
    db.add(target)
    db.flush()
    return success_response({"id": target.id}, "业绩目标已保存")
