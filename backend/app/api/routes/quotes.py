import json

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.errors import BusinessError
from app.db.session import get_db
from app.models.entities import Lead, QuotePlan, User
from app.models.enums import LeadStatus, QuoteStatus, UserRole
from app.schemas.lead import QuoteIn
from app.core.errors import success_response

router = APIRouter(prefix="/quotes", tags=["报价方案"])


@router.post("")
def create_quote(payload: QuoteIn, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    lead = db.get(Lead, payload.lead_id)
    if not lead:
        raise BusinessError("客户不存在")
    if current_user.role not in {UserRole.admin, UserRole.designer, UserRole.customer_consultant}:
        raise BusinessError("当前账号没有操作权限", 403)
    quote = QuotePlan(
        lead_id=payload.lead_id,
        designer_id=payload.designer_id,
        version=payload.version,
        amount=payload.amount,
        discount_amount=payload.discount_amount,
        status=QuoteStatus(payload.status),
        items_json=json.dumps(payload.items, ensure_ascii=False),
        notes=payload.notes,
    )
    db.add(quote)
    lead.stage = LeadStatus.quoted
    db.flush()
    return success_response({"id": quote.id}, "报价方案已保存")
