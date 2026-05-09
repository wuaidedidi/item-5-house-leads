from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Date, DateTime, Enum as SAEnum, ForeignKey, Numeric, String, Text, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import (
    AppointmentStatus,
    ContractStatus,
    FollowupStatus,
    LeadStatus,
    QuoteStatus,
    UserRole,
    UserStatus,
)


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    real_name: Mapped[str] = mapped_column(String(50), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(SAEnum(UserRole), nullable=False, default=UserRole.customer_consultant)
    status: Mapped[UserStatus] = mapped_column(SAEnum(UserStatus), nullable=False, default=UserStatus.enabled)
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    email: Mapped[str | None] = mapped_column(String(120), nullable=True)

    leads = relationship("Lead", back_populates="assigned_user", foreign_keys="Lead.assigned_user_id")
    appointments = relationship("MeasurementAppointment", back_populates="designer", foreign_keys="MeasurementAppointment.designer_id")
    quotes = relationship("QuotePlan", back_populates="designer", foreign_keys="QuotePlan.designer_id")
    targets = relationship("SalesTarget", back_populates="user")
    logs = relationship("CommunicationLog", back_populates="user")
    followups = relationship("FollowupTask", back_populates="owner")


class CustomerSegment(Base, TimestampMixin):
    __tablename__ = "customer_segments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    color: Mapped[str] = mapped_column(String(20), nullable=False, default="#3b82f6")
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    leads = relationship("Lead", back_populates="segment")


class Lead(Base, TimestampMixin):
    __tablename__ = "leads"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    customer_name: Mapped[str] = mapped_column(String(50), nullable=False)
    phone: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    source: Mapped[str] = mapped_column(String(50), nullable=False)
    city: Mapped[str | None] = mapped_column(String(50), nullable=True)
    community: Mapped[str | None] = mapped_column(String(100), nullable=True)
    address: Mapped[str | None] = mapped_column(String(255), nullable=True)
    house_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    area: Mapped[int | None] = mapped_column(Integer, nullable=True)
    budget: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    expected_amount: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    remarks: Mapped[str | None] = mapped_column(Text, nullable=True)
    stage: Mapped[LeadStatus] = mapped_column(SAEnum(LeadStatus), nullable=False, default=LeadStatus.new)
    assigned_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    customer_segment_id: Mapped[int | None] = mapped_column(
        ForeignKey("customer_segments.id", ondelete="SET NULL"), nullable=True
    )

    assigned_user = relationship("User", back_populates="leads", foreign_keys=[assigned_user_id])
    segment = relationship("CustomerSegment", back_populates="leads")
    appointments = relationship("MeasurementAppointment", back_populates="lead")
    quotes = relationship("QuotePlan", back_populates="lead")
    contracts = relationship("Contract", back_populates="lead")
    followups = relationship("FollowupTask", back_populates="lead")
    logs = relationship("CommunicationLog", back_populates="lead")


class MeasurementAppointment(Base, TimestampMixin):
    __tablename__ = "measurement_appointments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    lead_id: Mapped[int] = mapped_column(ForeignKey("leads.id", ondelete="RESTRICT"), nullable=False)
    designer_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    appointment_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    status: Mapped[AppointmentStatus] = mapped_column(
        SAEnum(AppointmentStatus), nullable=False, default=AppointmentStatus.scheduled
    )
    address: Mapped[str | None] = mapped_column(String(255), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    lead = relationship("Lead", back_populates="appointments")
    designer = relationship("User", back_populates="appointments")


class QuotePlan(Base, TimestampMixin):
    __tablename__ = "quote_plans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    lead_id: Mapped[int] = mapped_column(ForeignKey("leads.id", ondelete="RESTRICT"), nullable=False)
    designer_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    version: Mapped[str] = mapped_column(String(20), default="V1", nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    status: Mapped[QuoteStatus] = mapped_column(SAEnum(QuoteStatus), nullable=False, default=QuoteStatus.draft)
    items_json: Mapped[str] = mapped_column(Text, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    lead = relationship("Lead", back_populates="quotes")
    designer = relationship("User", back_populates="quotes")
    contracts = relationship("Contract", back_populates="quote_plan")


class Contract(Base, TimestampMixin):
    __tablename__ = "contracts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    lead_id: Mapped[int] = mapped_column(ForeignKey("leads.id", ondelete="RESTRICT"), nullable=False)
    quote_plan_id: Mapped[int | None] = mapped_column(ForeignKey("quote_plans.id", ondelete="SET NULL"), nullable=True)
    contract_no: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    signed_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    deposit_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    status: Mapped[ContractStatus] = mapped_column(SAEnum(ContractStatus), nullable=False, default=ContractStatus.draft)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    lead = relationship("Lead", back_populates="contracts")
    quote_plan = relationship("QuotePlan", back_populates="contracts")
    followups = relationship("FollowupTask", back_populates="contract")


class FollowupTask(Base, TimestampMixin):
    __tablename__ = "followup_tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    lead_id: Mapped[int] = mapped_column(ForeignKey("leads.id", ondelete="RESTRICT"), nullable=False)
    contract_id: Mapped[int | None] = mapped_column(ForeignKey("contracts.id", ondelete="SET NULL"), nullable=True)
    owner_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    followup_date: Mapped[date] = mapped_column(Date, nullable=False)
    content: Mapped[str] = mapped_column(String(255), nullable=False)
    result: Mapped[str | None] = mapped_column(String(255), nullable=True)
    status: Mapped[FollowupStatus] = mapped_column(SAEnum(FollowupStatus), nullable=False, default=FollowupStatus.pending)

    lead = relationship("Lead", back_populates="followups")
    contract = relationship("Contract", back_populates="followups")
    owner = relationship("User", back_populates="followups")

    @property
    def is_overdue(self) -> bool:
        return self.status == FollowupStatus.pending and self.followup_date < date.today()


class SalesTarget(Base, TimestampMixin):
    __tablename__ = "sales_targets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    target_month: Mapped[str] = mapped_column(String(7), nullable=False)
    target_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    achieved_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0)

    user = relationship("User", back_populates="targets")


class CommunicationLog(Base, TimestampMixin):
    __tablename__ = "communication_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    lead_id: Mapped[int] = mapped_column(ForeignKey("leads.id", ondelete="RESTRICT"), nullable=False)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    contact_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    channel: Mapped[str] = mapped_column(String(20), nullable=False)
    content: Mapped[str] = mapped_column(String(255), nullable=False)
    outcome: Mapped[str | None] = mapped_column(String(255), nullable=True)

    lead = relationship("Lead", back_populates="logs")
    user = relationship("User", back_populates="logs")
