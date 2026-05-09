from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field


class LeadBase(BaseModel):
    customer_name: str = Field(alias="customerName", min_length=2, max_length=50)
    phone: str = Field(min_length=6, max_length=20)
    source: str = Field(min_length=2, max_length=50)
    city: str | None = Field(default=None, max_length=50)
    community: str | None = Field(default=None, max_length=100)
    address: str | None = Field(default=None, max_length=255)
    house_type: str | None = Field(default=None, max_length=50)
    area: int | None = Field(default=None, ge=0, le=9999)
    budget: Decimal | None = Field(default=None, ge=0)
    expected_amount: Decimal | None = Field(default=None, alias="expectedAmount", ge=0)
    remarks: str | None = Field(default=None, max_length=2000)


class LeadCreateIn(LeadBase):
    assigned_user_id: int | None = Field(default=None, alias="assignedUserId")
    customer_segment_id: int | None = Field(default=None, alias="customerSegmentId")


class LeadUpdateIn(LeadBase):
    stage: str = Field(default="new")
    assigned_user_id: int | None = Field(default=None, alias="assignedUserId")
    customer_segment_id: int | None = Field(default=None, alias="customerSegmentId")


class LeadAssignIn(BaseModel):
    assigned_user_id: int | None = Field(default=None, alias="assignedUserId")
    customer_segment_id: int | None = Field(default=None, alias="customerSegmentId")
    stage: str | None = None


class AppointmentIn(BaseModel):
    lead_id: int = Field(alias="leadId")
    designer_id: int | None = Field(default=None, alias="designerId")
    appointment_at: datetime = Field(alias="appointmentAt")
    status: str = "scheduled"
    address: str | None = None
    notes: str | None = None


class QuoteIn(BaseModel):
    lead_id: int = Field(alias="leadId")
    designer_id: int | None = Field(default=None, alias="designerId")
    version: str = "V1"
    amount: Decimal
    discount_amount: Decimal = Field(default=0, alias="discountAmount")
    status: str = "draft"
    items: list[str] = Field(default_factory=list)
    notes: str | None = None


class ContractIn(BaseModel):
    lead_id: int = Field(alias="leadId")
    quote_plan_id: int | None = Field(default=None, alias="quotePlanId")
    contract_no: str = Field(alias="contractNo", min_length=3, max_length=50)
    signed_at: datetime = Field(alias="signedAt")
    amount: Decimal
    deposit_amount: Decimal = Field(default=0, alias="depositAmount")
    status: str = "signed"
    notes: str | None = None


class FollowupIn(BaseModel):
    lead_id: int = Field(alias="leadId")
    contract_id: int | None = Field(default=None, alias="contractId")
    owner_user_id: int | None = Field(default=None, alias="ownerUserId")
    followup_date: date = Field(alias="followupDate")
    content: str = Field(min_length=2, max_length=255)
    result: str | None = Field(default=None, max_length=255)
    status: str = "pending"


class CommunicationIn(BaseModel):
    lead_id: int = Field(alias="leadId")
    user_id: int | None = Field(default=None, alias="userId")
    contact_time: datetime = Field(alias="contactTime")
    channel: str
    content: str = Field(min_length=2, max_length=255)
    outcome: str | None = Field(default=None, max_length=255)


class LeadOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_name: str = Field(alias="customerName")
    phone: str
    source: str
    city: str | None = None
    community: str | None = None
    address: str | None = None
    house_type: str | None = Field(default=None, alias="houseType")
    area: int | None = None
    budget: Decimal | None = None
    expected_amount: Decimal | None = Field(default=None, alias="expectedAmount")
    remarks: str | None = None
    stage: str
    assigned_user_id: int | None = Field(default=None, alias="assignedUserId")
    customer_segment_id: int | None = Field(default=None, alias="customerSegmentId")
    created_at: datetime = Field(alias="createdAt")

