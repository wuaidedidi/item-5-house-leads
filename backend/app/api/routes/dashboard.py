from datetime import date, datetime, timedelta
from decimal import Decimal

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.entities import (
    CommunicationLog,
    Contract,
    CustomerSegment,
    FollowupTask,
    Lead,
    MeasurementAppointment,
    SalesTarget,
    User,
)
from app.models.enums import AppointmentStatus, ContractStatus, FollowupStatus, LeadStatus
from app.models.enums import UserRole
from app.core.errors import success_response

router = APIRouter(prefix="/dashboard", tags=["看板"])


@router.get("/overview")
def overview(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    now = datetime.now()
    start_today = datetime(now.year, now.month, now.day)
    start_month = datetime(now.year, now.month, 1)
    next_month = (start_month + timedelta(days=32)).replace(day=1)

    new_leads = db.scalar(select(func.count()).select_from(Lead).where(Lead.created_at >= start_month)) or 0
    measured = db.scalar(
        select(func.count()).select_from(MeasurementAppointment).where(
            MeasurementAppointment.status == AppointmentStatus.completed,
            MeasurementAppointment.created_at >= start_month,
        )
    ) or 0
    total_leads = db.scalar(select(func.count()).select_from(Lead)) or 0
    appointment_rate = round((measured / total_leads) * 100, 1) if total_leads else 0
    signed_amount = db.scalar(
        select(func.coalesce(func.sum(Contract.amount), 0)).where(
            Contract.status == ContractStatus.signed,
            Contract.signed_at >= start_month,
            Contract.signed_at < next_month,
        )
    ) or 0
    overdue_tasks = db.scalar(
        select(func.count()).select_from(FollowupTask).where(
            FollowupTask.status == FollowupStatus.pending,
            FollowupTask.followup_date < date.today(),
        )
    ) or 0

    rank_query = (
        select(
            User.id,
            User.real_name,
            func.coalesce(func.sum(Contract.amount), 0).label("signed_amount"),
            func.count(Contract.id).label("signed_count"),
        )
        .join(Lead, Lead.assigned_user_id == User.id, isouter=True)
        .join(Contract, Contract.lead_id == Lead.id, isouter=True)
        .where(User.role == UserRole.customer_consultant)
        .group_by(User.id)
        .order_by(func.coalesce(func.sum(Contract.amount), 0).desc())
    )
    sales_rank = [
        {
            "userId": row.id,
            "realName": row.real_name,
            "signedAmount": float(row.signed_amount or 0),
            "signedCount": int(row.signed_count or 0),
        }
        for row in db.execute(rank_query).all()
    ]

    recent_leads = db.scalars(select(Lead).order_by(Lead.id.desc()).limit(5)).all()
    trend = []
    for offset in range(6, -1, -1):
        day = (start_today - timedelta(days=offset)).date()
        count = db.scalar(
            select(func.count()).select_from(Lead).where(func.date(Lead.created_at) == day)
        ) or 0
        trend.append({"date": day.isoformat(), "count": int(count)})

    segment_summary = [
        {"name": row.name, "value": int(db.scalar(select(func.count()).select_from(Lead).where(Lead.customer_segment_id == row.id)) or 0), "color": row.color}
        for row in db.scalars(select(CustomerSegment).order_by(CustomerSegment.sort_order.asc())).all()
    ]

    total_signed = db.scalar(
        select(func.coalesce(func.sum(Contract.amount), 0)).where(Contract.status == ContractStatus.signed)
    ) or 0
    target_total = db.scalar(
        select(func.coalesce(func.sum(SalesTarget.target_amount), 0))
    ) or 0

    overview_data = [
        {"label": "新增线索", "value": str(new_leads), "trend": "本月"},
        {"label": "量房转化率", "value": f"{appointment_rate}%", "trend": "近30天"},
        {"label": "签约金额", "value": f"¥{float(signed_amount):,.0f}", "trend": "本月"},
        {"label": "跟进逾期", "value": str(overdue_tasks), "trend": "待处理"},
        {"label": "目标完成率", "value": f"{(float(total_signed) / float(target_total) * 100 if target_total else 0):.1f}%", "trend": "累计"},
    ]

    return success_response(
        {
            "overview": overview_data,
            "leadTrend": trend,
            "segmentSummary": segment_summary,
            "salesRank": sales_rank,
            "overdueTasks": int(overdue_tasks),
            "recentLeads": [
                {
                    "id": row.id,
                    "customerName": row.customer_name,
                    "phone": row.phone,
                    "source": row.source,
                    "stage": row.stage.value if hasattr(row.stage, "value") else row.stage,
                    "assignedUserId": row.assigned_user_id,
                }
                for row in recent_leads
            ],
            "appointmentConversionRate": float(appointment_rate),
        }
    )
