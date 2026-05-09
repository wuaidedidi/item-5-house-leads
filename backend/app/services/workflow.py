from datetime import datetime
from decimal import Decimal
import json

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.errors import BusinessError
from app.core.security import hash_password, verify_password
from app.models.entities import (
    AppointmentStatus,
    CommunicationLog,
    Contract,
    CustomerSegment,
    FollowupStatus,
    FollowupTask,
    Lead,
    LeadStatus,
    MeasurementAppointment,
    QuotePlan,
    QuoteStatus,
    SalesTarget,
    User,
)
from app.models.enums import UserRole, UserStatus


def ensure_admin_account(session: Session):
    admin = session.scalar(select(User).where(User.username == "admin"))
    if not admin:
        admin = User(
            username="admin",
            real_name="系统管理员",
            password_hash=hash_password("123456"),
            role=UserRole.admin,
            status=UserStatus.enabled,
        )
        session.add(admin)
    else:
        admin.password_hash = hash_password("123456")
        admin.role = UserRole.admin
        admin.status = UserStatus.enabled
        admin.real_name = "系统管理员"


def safe_optional_string(value: str | None):
    return value.strip() if isinstance(value, str) and value.strip() else None


def update_target_achievement(session: Session, user_id: int, signed_amount: Decimal):
    target = session.scalar(
        select(SalesTarget).where(
            SalesTarget.user_id == user_id,
            SalesTarget.target_month == datetime.now().strftime("%Y-%m"),
        )
    )
    if target:
        target.achieved_amount = Decimal(target.achieved_amount or 0) + Decimal(signed_amount or 0)


def update_lead_stage(lead: Lead, stage: str):
    try:
        lead.stage = LeadStatus(stage)
    except Exception as exc:
        raise BusinessError("客户阶段不合法") from exc


def sync_segment_by_followup(session: Session, lead: Lead, result: str | None):
    if not result:
        return
    segments = {
        s.code: s
        for s in session.scalars(select(CustomerSegment)).all()
    }
    if "转介绍" in result:
        lead.customer_segment_id = segments.get("referral").id if segments.get("referral") else lead.customer_segment_id
    elif "复购" in result:
        lead.customer_segment_id = segments.get("high_intent").id if segments.get("high_intent") else lead.customer_segment_id


def build_lead_detail(session: Session, lead: Lead):
    appointments = session.scalars(select(MeasurementAppointment).where(MeasurementAppointment.lead_id == lead.id)).all()
    quotes = session.scalars(select(QuotePlan).where(QuotePlan.lead_id == lead.id)).all()
    contracts = session.scalars(select(Contract).where(Contract.lead_id == lead.id)).all()
    followups = session.scalars(select(FollowupTask).where(FollowupTask.lead_id == lead.id).order_by(FollowupTask.followup_date.desc())).all()
    logs = session.scalars(select(CommunicationLog).where(CommunicationLog.lead_id == lead.id).order_by(CommunicationLog.contact_time.desc())).all()
    return {
        "lead": lead,
        "appointments": appointments,
        "quotes": quotes,
        "contracts": contracts,
        "followups": followups,
        "logs": logs,
    }

