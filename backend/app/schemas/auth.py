import re

from pydantic import BaseModel, ConfigDict, Field, field_validator


class LoginIn(BaseModel):
    username: str = Field(min_length=2, max_length=50)
    password: str = Field(min_length=6, max_length=50)


class RegisterIn(BaseModel):
    username: str = Field(min_length=2, max_length=50)
    password: str = Field(min_length=6, max_length=50)
    real_name: str = Field(alias="realName", min_length=2, max_length=50)
    phone: str | None = Field(default=None, max_length=20)
    email: str | None = Field(default=None, max_length=120)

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


class PasswordChangeIn(BaseModel):
    old_password: str = Field(alias="oldPassword", min_length=6, max_length=50)
    new_password: str = Field(alias="newPassword", min_length=6, max_length=50)


class TokenOut(BaseModel):
    access_token: str = Field(alias="accessToken")
    token_type: str = Field(default="bearer", alias="tokenType")


class MeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    real_name: str = Field(alias="realName")
    role: str
    status: str
    phone: str | None = None
    email: str | None = None
