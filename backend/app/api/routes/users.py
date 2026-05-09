from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.errors import BusinessError
from app.db.session import get_db
from app.models.entities import User
from app.models.enums import UserRole, UserStatus
from app.schemas.common import PageMeta
from app.schemas.user import UserOut, UserUpdateIn
from app.core.errors import success_response

router = APIRouter(prefix="/users", tags=["成员管理"])


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != UserRole.admin:
        raise BusinessError("当前账号没有操作权限", 403)
    return current_user


@router.get("")
def list_users(
    keyword: str | None = None,
    role: str | None = None,
    status: str | None = None,
    page: int = 1,
    page_size: int = Query(default=10, alias="pageSize"),
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    query = select(User)
    if keyword:
        like = f"%{keyword}%"
        query = query.where((User.username.like(like)) | (User.real_name.like(like)))
    if role:
        query = query.where(User.role == role)
    if status:
        query = query.where(User.status == status)
    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    rows = db.scalars(query.order_by(User.id.desc()).offset((page - 1) * page_size).limit(page_size)).all()
    return success_response(
        {
            "list": [
                {
                    "id": row.id,
                    "username": row.username,
                    "realName": row.real_name,
                    "role": row.role.value if hasattr(row.role, "value") else row.role,
                    "status": row.status.value if hasattr(row.status, "value") else row.status,
                    "phone": row.phone,
                    "email": row.email,
                }
                for row in rows
            ],
            "total": total,
            "page": page,
            "pageSize": page_size,
        }
    )


@router.put("/{user_id}")
def update_user(user_id: int, payload: UserUpdateIn, db: Session = Depends(get_db), current_user: User = Depends(require_admin)):
    user = db.get(User, user_id)
    if not user:
        raise BusinessError("成员不存在")
    if user.id == current_user.id:
        user.real_name = payload.real_name
        user.phone = payload.phone or None
        user.email = payload.email or None
        db.add(user)
        return success_response(
            {
                "id": user.id,
                "username": user.username,
                "realName": user.real_name,
                "role": user.role.value if hasattr(user.role, "value") else user.role,
                "status": user.status.value if hasattr(user.status, "value") else user.status,
                "phone": user.phone,
                "email": user.email,
            },
            "成员已更新",
        )
    user.real_name = payload.real_name
    user.role = UserRole(payload.role)
    user.status = UserStatus(payload.status)
    user.phone = payload.phone or None
    user.email = payload.email or None
    db.add(user)
    return success_response(
        {
            "id": user.id,
            "username": user.username,
            "realName": user.real_name,
            "role": user.role.value if hasattr(user.role, "value") else user.role,
            "status": user.status.value if hasattr(user.status, "value") else user.status,
            "phone": user.phone,
            "email": user.email,
        },
        "成员已更新",
    )
