from datetime import datetime
from decimal import Decimal
import json

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user
from app.core.errors import BusinessError
from app.db.session import get_db
from app.models.entities import (
    CommunicationLog,
    Contract,
    CustomerSegment,
    FollowupTask,
    Lead,
    MeasurementAppointment,
    QuotePlan,
    User,
)
from app.models.enums import LeadStatus, UserRole
from app.schemas.lead import LeadAssignIn, LeadCreateIn, LeadOut, LeadUpdateIn
from app.core.errors import success_response

router = APIRouter(prefix="/leads", tags=["客户线索"])


def to_lead_dict(row: Lead):
    return {
        "id": row.id,
        "customerName": row.customer_name,
        "phone": row.phone,
        "source": row.source,
        "city": row.city,
        "community": row.community,
        "address": row.address,
        "houseType": row.house_type,
        "area": row.area,
        "budget": float(row.budget) if row.budget is not None else None,
        "expectedAmount": float(row.expected_amount) if row.expected_amount is not None else None,
        "remarks": row.remarks,
        "stage": row.stage.value if hasattr(row.stage, "value") else row.stage,
        "assignedUserId": row.assigned_user_id,
        "customerSegmentId": row.customer_segment_id,
        "createdAt": row.created_at,
        "updatedAt": row.updated_at,
    }


def ensure_role_assignable(current_user: User, lead: Lead):
    if current_user.role == UserRole.admin:
        return
    if current_user.role == UserRole.customer_consultant:
        return
    raise BusinessError("当前账号没有操作权限", 403)


@router.get("")
def list_leads(
    keyword: str | None = None,
    stage: str | None = None,
    segment_id: int | None = Query(default=None, alias="segmentId"),
    assigned_user_id: int | None = Query(default=None, alias="assignedUserId"),
    page: int = 1,
    page_size: int = Query(default=10, alias="pageSize"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(Lead).options(joinedload(Lead.assigned_user), joinedload(Lead.segment))
    if current_user.role != UserRole.admin:
        query = query.where(Lead.assigned_user_id == current_user.id)
    if keyword:
        like = f"%{keyword}%"
        query = query.where(
            (Lead.customer_name.like(like))
            | (Lead.phone.like(like))
            | (Lead.community.like(like))
            | (Lead.source.like(like))
        )
    if stage:
        query = query.where(Lead.stage == stage)
    if segment_id:
        query = query.where(Lead.customer_segment_id == segment_id)
    if assigned_user_id:
        query = query.where(Lead.assigned_user_id == assigned_user_id)
    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    rows = db.scalars(query.order_by(Lead.id.desc()).offset((page - 1) * page_size).limit(page_size)).all()
    return success_response(
        {
            "list": [to_lead_dict(row) for row in rows],
            "total": total,
            "page": page,
            "pageSize": page_size,
        }
    )


@router.get("/{lead_id}")
def get_lead(lead_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    lead = db.get(Lead, lead_id)
    if not lead:
        raise BusinessError("客户不存在")
    if current_user.role != UserRole.admin and lead.assigned_user_id != current_user.id:
        raise BusinessError("当前账号没有查看权限", 403)
    appointments = db.scalars(select(MeasurementAppointment).where(MeasurementAppointment.lead_id == lead.id).order_by(MeasurementAppointment.created_at.desc())).all()
    quotes = db.scalars(select(QuotePlan).where(QuotePlan.lead_id == lead.id).order_by(QuotePlan.created_at.desc())).all()
    contracts = db.scalars(select(Contract).where(Contract.lead_id == lead.id).order_by(Contract.created_at.desc())).all()
    followups = db.scalars(select(FollowupTask).where(FollowupTask.lead_id == lead.id).order_by(FollowupTask.followup_date.desc())).all()
    logs = db.scalars(select(CommunicationLog).where(CommunicationLog.lead_id == lead.id).order_by(CommunicationLog.contact_time.desc())).all()
    return success_response(
        {
            "lead": to_lead_dict(lead),
            "appointments": [
                {
                    "id": item.id,
                    "leadId": item.lead_id,
                    "designerId": item.designer_id,
                    "appointmentAt": item.appointment_at,
                    "status": item.status.value if hasattr(item.status, "value") else item.status,
                    "address": item.address,
                    "notes": item.notes,
                }
                for item in appointments
            ],
            "quotes": [
                {
                    "id": item.id,
                    "leadId": item.lead_id,
                    "designerId": item.designer_id,
                    "version": item.version,
                    "amount": float(item.amount),
                    "discountAmount": float(item.discount_amount),
                    "status": item.status.value if hasattr(item.status, "value") else item.status,
                    "items": json.loads(item.items_json or "[]"),
                    "notes": item.notes,
                }
                for item in quotes
            ],
            "contracts": [
                {
                    "id": item.id,
                    "leadId": item.lead_id,
                    "quotePlanId": item.quote_plan_id,
                    "contractNo": item.contract_no,
                    "signedAt": item.signed_at,
                    "amount": float(item.amount),
                    "depositAmount": float(item.deposit_amount),
                    "status": item.status.value if hasattr(item.status, "value") else item.status,
                    "notes": item.notes,
                }
                for item in contracts
            ],
            "followups": [
                {
                    "id": item.id,
                    "leadId": item.lead_id,
                    "contractId": item.contract_id,
                    "ownerUserId": item.owner_user_id,
                    "followupDate": item.followup_date,
                    "content": item.content,
                    "result": item.result,
                    "status": item.status.value if hasattr(item.status, "value") else item.status,
                    "isOverdue": item.is_overdue,
                }
                for item in followups
            ],
            "logs": [
                {
                    "id": item.id,
                    "leadId": item.lead_id,
                    "userId": item.user_id,
                    "contactTime": item.contact_time,
                    "channel": item.channel,
                    "content": item.content,
                    "outcome": item.outcome,
                }
                for item in logs
            ],
        }
    )


@router.post("")
def create_lead(payload: LeadCreateIn, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role not in {UserRole.admin, UserRole.customer_consultant}:
        raise BusinessError("当前账号没有操作权限", 403)
    lead = Lead(
        customer_name=payload.customer_name,
        phone=payload.phone,
        source=payload.source,
        city=payload.city,
        community=payload.community,
        address=payload.address,
        house_type=payload.house_type,
        area=payload.area,
        budget=payload.budget,
        expected_amount=payload.expected_amount,
        remarks=payload.remarks,
        assigned_user_id=payload.assigned_user_id,
        customer_segment_id=payload.customer_segment_id,
        stage=LeadStatus.new,
    )
    db.add(lead)
    db.flush()
    return success_response({"id": lead.id}, "线索已创建")


@router.put("/{lead_id}")
def update_lead(lead_id: int, payload: LeadUpdateIn, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    lead = db.get(Lead, lead_id)
    if not lead:
        raise BusinessError("客户不存在")
    ensure_role_assignable(current_user, lead)
    lead.customer_name = payload.customer_name
    lead.phone = payload.phone
    lead.source = payload.source
    lead.city = payload.city
    lead.community = payload.community
    lead.address = payload.address
    lead.house_type = payload.house_type
    lead.area = payload.area
    lead.budget = payload.budget
    lead.expected_amount = payload.expected_amount
    lead.remarks = payload.remarks
    lead.assigned_user_id = payload.assigned_user_id
    lead.customer_segment_id = payload.customer_segment_id
    lead.stage = LeadStatus(payload.stage)
    return success_response({"id": lead.id}, "线索已更新")


@router.post("/{lead_id}/assign")
def assign_lead(lead_id: int, payload: LeadAssignIn, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    lead = db.get(Lead, lead_id)
    if not lead:
        raise BusinessError("客户不存在")
    ensure_role_assignable(current_user, lead)
    if payload.assigned_user_id:
        assignee = db.get(User, payload.assigned_user_id)
        if not assignee:
            raise BusinessError("负责人不存在")
        lead.assigned_user_id = payload.assigned_user_id
    if payload.customer_segment_id:
        segment = db.get(CustomerSegment, payload.customer_segment_id)
        if not segment:
            raise BusinessError("客户分层不存在")
        lead.customer_segment_id = payload.customer_segment_id
    if payload.stage:
        lead.stage = LeadStatus(payload.stage)
    else:
        lead.stage = LeadStatus.assigned
    return success_response({"id": lead.id}, "已完成分配")


@router.delete("/{lead_id}")
def delete_lead(lead_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    lead = db.get(Lead, lead_id)
    if not lead:
        raise BusinessError("客户不存在")
    if current_user.role != UserRole.admin and lead.assigned_user_id != current_user.id:
        raise BusinessError("当前账号没有操作权限", 403)
    if db.scalar(select(func.count()).select_from(MeasurementAppointment).where(MeasurementAppointment.lead_id == lead.id)) > 0:
        raise BusinessError("该客户已有量房记录，无法删除")
    if db.scalar(select(func.count()).select_from(QuotePlan).where(QuotePlan.lead_id == lead.id)) > 0:
        raise BusinessError("该客户已有报价方案，无法删除")
    if db.scalar(select(func.count()).select_from(Contract).where(Contract.lead_id == lead.id)) > 0:
        raise BusinessError("该客户已签约，无法删除")
    if db.scalar(select(func.count()).select_from(FollowupTask).where(FollowupTask.lead_id == lead.id)) > 0:
        raise BusinessError("该客户已有回访记录，无法删除")
    if db.scalar(select(func.count()).select_from(CommunicationLog).where(CommunicationLog.lead_id == lead.id)) > 0:
        raise BusinessError("该客户已有沟通记录，无法删除")
    db.delete(lead)
    return success_response(None, "客户已删除")
