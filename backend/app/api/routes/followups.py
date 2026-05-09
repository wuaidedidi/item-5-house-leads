from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.errors import BusinessError
from app.db.session import get_db
from app.models.entities import FollowupTask, Lead, User
from app.models.enums import FollowupStatus, UserRole
from app.schemas.lead import FollowupIn
from app.services.workflow import sync_segment_by_followup
from app.core.errors import success_response

router = APIRouter(prefix="/followups", tags=["回访任务"])


@router.get("")
def list_followups(
    month: str | None = None,
    page: int = 1,
    page_size: int = Query(default=10, alias="pageSize"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(FollowupTask)
    if current_user.role != UserRole.admin:
        query = query.where(FollowupTask.owner_user_id == current_user.id)
    if month:
        query = query.where(func.date_format(FollowupTask.followup_date, "%Y-%m") == month)
    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    rows = db.scalars(query.order_by(FollowupTask.followup_date.asc()).offset((page - 1) * page_size).limit(page_size)).all()
    return success_response(
        {
            "list": [
                {
                    "id": row.id,
                    "leadId": row.lead_id,
                    "contractId": row.contract_id,
                    "ownerUserId": row.owner_user_id,
                    "followupDate": row.followup_date,
                    "content": row.content,
                    "result": row.result,
                    "status": row.status.value if hasattr(row.status, "value") else row.status,
                    "isOverdue": row.is_overdue,
                }
                for row in rows
            ],
            "total": total,
            "page": page,
            "pageSize": page_size,
        }
    )


@router.get("/calendar")
def calendar(month: str | None = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = select(FollowupTask)
    if current_user.role != UserRole.admin:
        query = query.where(FollowupTask.owner_user_id == current_user.id)
    if month:
        query = query.where(func.date_format(FollowupTask.followup_date, "%Y-%m") == month)
    rows = db.scalars(query.order_by(FollowupTask.followup_date.asc())).all()
    return success_response(
        [
            {
                "id": row.id,
                "leadId": row.lead_id,
                "date": row.followup_date.isoformat(),
                "content": row.content,
                "result": row.result,
                "status": row.status.value if hasattr(row.status, "value") else row.status,
                "isOverdue": row.is_overdue,
            }
            for row in rows
        ]
    )


@router.post("")
def create_followup(payload: FollowupIn, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    lead = db.get(Lead, payload.lead_id)
    if not lead:
        raise BusinessError("客户不存在")
    if current_user.role not in {UserRole.admin, UserRole.customer_consultant, UserRole.designer, UserRole.finance}:
        raise BusinessError("当前账号没有操作权限", 403)
    task = FollowupTask(
        lead_id=payload.lead_id,
        contract_id=payload.contract_id,
        owner_user_id=payload.owner_user_id or current_user.id,
        followup_date=payload.followup_date,
        content=payload.content,
        result=payload.result,
        status=FollowupStatus(payload.status),
    )
    db.add(task)
    sync_segment_by_followup(db, lead, payload.result)
    db.flush()
    return success_response({"id": task.id}, "回访任务已保存")


@router.put("/{followup_id}")
def update_followup(followup_id: int, payload: FollowupIn, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = db.get(FollowupTask, followup_id)
    if not task:
        raise BusinessError("回访任务不存在")
    if current_user.role != UserRole.admin and task.owner_user_id != current_user.id:
        raise BusinessError("当前账号没有操作权限", 403)
    task.lead_id = payload.lead_id
    task.contract_id = payload.contract_id
    task.owner_user_id = payload.owner_user_id or task.owner_user_id
    task.followup_date = payload.followup_date
    task.content = payload.content
    task.result = payload.result
    task.status = FollowupStatus(payload.status)
    lead = db.get(Lead, task.lead_id)
    if lead:
        sync_segment_by_followup(db, lead, payload.result)
    return success_response({"id": task.id}, "回访任务已更新")


@router.put("/{followup_id}/complete")
def complete_followup(followup_id: int, result: str | None = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = db.get(FollowupTask, followup_id)
    if not task:
        raise BusinessError("回访任务不存在")
    if current_user.role != UserRole.admin and task.owner_user_id != current_user.id:
        raise BusinessError("当前账号没有操作权限", 403)
    task.status = FollowupStatus.done
    if result is not None:
        task.result = result
    lead = db.get(Lead, task.lead_id)
    if lead:
        sync_segment_by_followup(db, lead, task.result)
    return success_response({"id": task.id}, "回访已完成")
