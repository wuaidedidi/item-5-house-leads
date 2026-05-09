from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.errors import BusinessError
from app.core.security import create_access_token, hash_password, verify_password
from app.db.session import get_db
from app.models.entities import User
from app.models.enums import UserRole, UserStatus
from app.schemas.auth import LoginIn, MeOut, PasswordChangeIn, RegisterIn, TokenOut
from app.schemas.common import CommonUserSummary
from app.schemas.user import ProfileUpdateIn
from app.core.errors import success_response

router = APIRouter(prefix="/auth", tags=["认证"])


def to_user_out(user: User):
    return {
        "id": user.id,
        "username": user.username,
        "realName": user.real_name,
        "role": user.role.value if hasattr(user.role, "value") else user.role,
        "status": user.status.value if hasattr(user.status, "value") else user.status,
        "phone": user.phone,
        "email": user.email,
    }


@router.post("/register")
def register(payload: RegisterIn, db: Session = Depends(get_db)):
    exists = db.scalar(select(User).where(User.username == payload.username))
    if exists:
        raise BusinessError("用户名已存在")
    user = User(
        username=payload.username,
        real_name=payload.real_name,
        password_hash=hash_password(payload.password),
        role=UserRole.customer_consultant,
        status=UserStatus.enabled,
        phone=payload.phone,
        email=payload.email,
    )
    db.add(user)
    db.flush()
    return success_response(to_user_out(user), "注册成功")


@router.post("/login")
def login(payload: LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.username == payload.username))
    if not user or not verify_password(payload.password, user.password_hash):
        raise BusinessError("用户名或密码错误")
    if user.status != UserStatus.enabled:
        raise BusinessError("账号已被停用，请联系管理员", 403)
    token = create_access_token(str(user.id))
    return success_response({"accessToken": token, "tokenType": "bearer", "user": to_user_out(user)}, "登录成功")


@router.get("/me")
def me(current_user: User = Depends(get_current_user)):
    return success_response(to_user_out(current_user))


@router.put("/me")
def update_me(payload: ProfileUpdateIn, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    current_user.real_name = payload.real_name
    current_user.phone = payload.phone
    current_user.email = payload.email
    db.add(current_user)
    return success_response(to_user_out(current_user), "资料已更新")


@router.put("/password")
def change_password(payload: PasswordChangeIn, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if not verify_password(payload.old_password, current_user.password_hash):
        raise BusinessError("原密码不正确")
    current_user.password_hash = hash_password(payload.new_password)
    db.add(current_user)
    return success_response(None, "密码已修改")
