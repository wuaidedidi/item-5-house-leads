from functools import wraps

from fastapi import Depends, Header
from sqlalchemy.orm import Session

from app.core.errors import BusinessError
from app.core.security import decode_access_token, extract_bearer_token
from app.db.session import get_db
from app.models.entities import User
from app.models.enums import UserRole, UserStatus


def get_current_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User:
    token = extract_bearer_token(authorization)
    if not token:
        raise BusinessError("登录已过期，请重新登录", 401)
    try:
        payload = decode_access_token(token)
        user_id = int(payload.get("sub"))
    except Exception as exc:
        raise BusinessError("登录已过期，请重新登录", 401) from exc
    user = db.get(User, user_id)
    if not user:
        raise BusinessError("登录已过期，请重新登录", 401)
    if user.status != UserStatus.enabled:
        raise BusinessError("账号已被停用，请联系管理员", 403)
    return user


def require_roles(*roles: UserRole):
    def decorator(current_user: User = Depends(get_current_user)):
        if current_user.role == UserRole.admin:
            return current_user
        if current_user.role not in roles:
            raise BusinessError("当前账号没有操作权限", 403)
        return current_user

    return decorator
