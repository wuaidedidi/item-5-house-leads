from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.errors import BusinessError
from app.db.session import get_db
from app.models.entities import Lead, MeasurementAppointment, User
from app.models.enums import AppointmentStatus, LeadStatus, UserRole
from app.schemas.lead import AppointmentIn
from app.core.errors import success_response

router = APIRouter(prefix="/appointments", tags=["量房预约"])


@router.post("")
def create_appointment(payload: AppointmentIn, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    lead = db.get(Lead, payload.lead_id)
    if not lead:
        raise BusinessError("客户不存在")
    if current_user.role not in {UserRole.admin, UserRole.customer_consultant, UserRole.designer}:
        raise BusinessError("当前账号没有操作权限", 403)
    appointment = MeasurementAppointment(
        lead_id=payload.lead_id,
        designer_id=payload.designer_id,
        appointment_at=payload.appointment_at,
        status=AppointmentStatus(payload.status),
        address=payload.address,
        notes=payload.notes,
    )
    db.add(appointment)
    lead.stage = LeadStatus.measured if appointment.status == AppointmentStatus.completed else LeadStatus.assigned
    db.flush()
    return success_response({"id": appointment.id}, "量房预约已保存")


@router.put("/{appointment_id}/complete")
def complete_appointment(appointment_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    appointment = db.get(MeasurementAppointment, appointment_id)
    if not appointment:
        raise BusinessError("预约不存在")
    appointment.status = AppointmentStatus.completed
    lead = db.get(Lead, appointment.lead_id)
    if lead:
        lead.stage = LeadStatus.measured
    return success_response({"id": appointment.id}, "量房已完成")
