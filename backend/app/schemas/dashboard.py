from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field


class MetricItem(BaseModel):
    label: str
    value: str
    trend: str | None = None


class SalesRankItem(BaseModel):
    user_id: int = Field(alias="userId")
    real_name: str = Field(alias="realName")
    signed_amount: Decimal = Field(alias="signedAmount")
    signed_count: int = Field(alias="signedCount")


class DashboardOut(BaseModel):
    overview: list[MetricItem]
    lead_trend: list[dict]
    segment_summary: list[dict]
    sales_rank: list[SalesRankItem]
    overdue_tasks: int = Field(alias="overdueTasks")
    recent_leads: list[dict] = Field(alias="recentLeads")
    appointment_conversion_rate: float = Field(alias="appointmentConversionRate")


class SegmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    code: str
    description: str
    color: str
    sort_order: int = Field(alias="sortOrder")


class TargetIn(BaseModel):
    user_id: int = Field(alias="userId")
    target_month: str = Field(alias="targetMonth")
    target_amount: float = Field(alias="targetAmount")


class TargetOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int = Field(alias="userId")
    target_month: str = Field(alias="targetMonth")
    target_amount: float = Field(alias="targetAmount")
    achieved_amount: float = Field(alias="achievedAmount")

