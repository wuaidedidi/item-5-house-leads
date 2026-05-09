import re

from pydantic import BaseModel, ConfigDict, Field, field_validator


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    real_name: str = Field(alias="realName")
    role: str
    status: str
    phone: str | None = None
    email: str | None = None


class UserUpdateIn(BaseModel):
    real_name: str = Field(alias="realName", min_length=2, max_length=50)
    role: str
    status: str
    phone: str | None = None
    email: str | None = None

    @field_validator("phone", "email", mode="before")
    @classmethod
    def normalize_empty(cls, value):
        return None if value == "" else value

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value):
        if value is None:
            return value
        if not re.match(r"^[0-9+\-\s]{6,20}$", value):
            raise ValueError("手机号格式不正确")
        return value

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        if value is None:
            return value
        if not re.match(r"^[^\s@]+@[^\s@]+\.[^\s@]+$", value):
            raise ValueError("邮箱格式不正确")
        return value


class ProfileUpdateIn(BaseModel):
    real_name: str = Field(alias="realName", min_length=2, max_length=50)
    phone: str | None = None
    email: str | None = None

    @field_validator("phone", "email", mode="before")
    @classmethod
    def normalize_empty(cls, value):
        return None if value == "" else value

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value):
        if value is None:
            return value
        if not re.match(r"^[0-9+\-\s]{6,20}$", value):
            raise ValueError("手机号格式不正确")
        return value

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        if value is None:
            return value
        if not re.match(r"^[^\s@]+@[^\s@]+\.[^\s@]+$", value):
            raise ValueError("邮箱格式不正确")
        return value
