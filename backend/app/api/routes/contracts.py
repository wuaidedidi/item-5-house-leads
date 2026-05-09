from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.errors import BusinessError
from app.db.session import get_db
from app.models.entities import Contract, Lead, QuotePlan, User
from app.models.enums import ContractStatus, LeadStatus, UserRole
from app.schemas.lead import ContractIn
from app.services.workflow import update_target_achievement
from app.core.errors import success_response

router = APIRouter(prefix="/contracts", tags=["合同跟进"])


@router.post("")
def create_contract(payload: ContractIn, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    lead = db.get(Lead, payload.lead_id)
    if not lead:
        raise BusinessError("客户不存在")
    if current_user.role not in {UserRole.admin, UserRole.finance, UserRole.customer_consultant}:
        raise BusinessError("当前账号没有操作权限", 403)
    contract = Contract(
        lead_id=payload.lead_id,
        quote_plan_id=payload.quote_plan_id,
        contract_no=payload.contract_no,
        signed_at=payload.signed_at,
        amount=payload.amount,
        deposit_amount=payload.deposit_amount,
        status=ContractStatus(payload.status),
        notes=payload.notes,
    )
    db.add(contract)
    lead.stage = LeadStatus.signed
    if lead.assigned_user_id:
        update_target_achievement(db, lead.assigned_user_id, payload.amount)
    db.flush()
    return success_response({"id": contract.id}, "合同已保存")
