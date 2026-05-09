from datetime import date, datetime
from decimal import Decimal
from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


class ResponseEnvelope(BaseModel, Generic[T]):
    code: int
    message: str
    data: T | None = None


class PageMeta(BaseModel):
    page: int = 1
    page_size: int = Field(default=10, alias="pageSize")
    total: int = 0


class IdResponse(BaseModel):
    id: int


class BaseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class CommonUserSummary(BaseOut):
    id: int
    username: str
    real_name: str = Field(alias="realName")
    role: str
    status: str


class LeadSummary(BaseOut):
    id: int
    customer_name: str = Field(alias="customerName")
    phone: str
    source: str
    stage: str
    assigned_user_id: int | None = Field(default=None, alias="assignedUserId")

