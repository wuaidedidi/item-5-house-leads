from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.errors import BusinessError
from app.db.session import get_db
from app.models.entities import CommunicationLog, Lead, User
from app.models.enums import UserRole
from app.schemas.lead import CommunicationIn
from app.core.errors import success_response

router = APIRouter(prefix="/logs", tags=["沟通记录"])


@router.post("")
def create_log(payload: CommunicationIn, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    lead = db.get(Lead, payload.lead_id)
    if not lead:
        raise BusinessError("客户不存在")
    if current_user.role not in {UserRole.admin, UserRole.customer_consultant, UserRole.designer, UserRole.finance}:
        raise BusinessError("当前账号没有操作权限", 403)
    log = CommunicationLog(
        lead_id=payload.lead_id,
        user_id=payload.user_id or current_user.id,
        contact_time=payload.contact_time,
        channel=payload.channel,
        content=payload.content,
        outcome=payload.outcome,
    )
    db.add(log)
    db.flush()
    return success_response({"id": log.id}, "沟通记录已保存")
