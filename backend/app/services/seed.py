import json
from datetime import date, datetime, timedelta
from decimal import Decimal

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models.entities import (
    AppointmentStatus,
    CommunicationLog,
    Contract,
    ContractStatus,
    CustomerSegment,
    FollowupStatus,
    FollowupTask,
    Lead,
    LeadStatus,
    MeasurementAppointment,
    QuotePlan,
    QuoteStatus,
    SalesTarget,
    User,
)
from app.models.enums import UserRole, UserStatus


DEFAULT_SEGMENTS = [
    {"name": "高意向", "code": "high_intent", "description": "已明确装修时间和预算", "color": "#0ea5e9", "sort_order": 1},
    {"name": "待激活", "code": "pending_activation", "description": "已留资但需持续跟进", "color": "#10b981", "sort_order": 2},
    {"name": "沉睡", "code": "sleeping", "description": "长期未响应，需要唤醒", "color": "#f59e0b", "sort_order": 3},
    {"name": "转介绍", "code": "referral", "description": "存在复购或转介绍机会", "color": "#ef4444", "sort_order": 4},
]


def ensure_seed_data(session: Session):
    ensure_segments(session)
    session.flush()
    ensure_users(session)
    session.flush()
    ensure_targets(session)
    ensure_demo_leads(session)
    session.flush()


def ensure_segments(session: Session):
    existing = {row.code for row in session.scalars(select(CustomerSegment)).all()}
    for item in DEFAULT_SEGMENTS:
        if item["code"] not in existing:
            session.add(CustomerSegment(**item))


def ensure_users(session: Session):
    required_users = [
        {"username": "admin", "real_name": "系统管理员", "role": UserRole.admin, "status": UserStatus.enabled},
        {"username": "consultant1", "real_name": "李梅", "role": UserRole.customer_consultant, "status": UserStatus.enabled},
        {"username": "designer1", "real_name": "周岚", "role": UserRole.designer, "status": UserStatus.enabled},
        {"username": "finance1", "real_name": "王凯", "role": UserRole.finance, "status": UserStatus.enabled},
    ]
    existing = {row.username: row for row in session.scalars(select(User)).all()}
    for item in required_users:
        user = existing.get(item["username"])
        if not user:
            session.add(
                User(
                    username=item["username"],
                    real_name=item["real_name"],
                    password_hash=hash_password("123456"),
                    role=item["role"],
                    status=item["status"],
                )
            )
        else:
            user.real_name = item["real_name"]
            user.role = item["role"]
            user.status = UserStatus.enabled
            user.password_hash = hash_password("123456")


def ensure_targets(session: Session):
    users = {u.username: u for u in session.scalars(select(User)).all()}
    now_month = datetime.now().strftime("%Y-%m")
    defaults = [
        (users.get("consultant1"), Decimal("120000")),
        (users.get("designer1"), Decimal("80000")),
        (users.get("finance1"), Decimal("150000")),
    ]
    for user, target_amount in defaults:
        if not user:
            continue
        exists = session.scalar(
            select(SalesTarget).where(SalesTarget.user_id == user.id, SalesTarget.target_month == now_month)
        )
        if not exists:
            session.add(
                SalesTarget(user_id=user.id, target_month=now_month, target_amount=target_amount, achieved_amount=Decimal("0"))
            )


def ensure_demo_leads(session: Session):
    if session.scalar(select(func.count()).select_from(Lead)) > 0:
        repair_admin(session)
        return

    users = {u.username: u for u in session.scalars(select(User)).all()}
    segments = {s.code: s for s in session.scalars(select(CustomerSegment)).all()}

    leads = [
        Lead(
            customer_name="陈女士",
            phone="13800000001",
            source="抖音线索",
            city="上海",
            community="云锦华庭",
            address="上海市静安区云锦华庭3号楼",
            house_type="三居室",
            area=108,
            budget=Decimal("180000"),
            expected_amount=Decimal("165000"),
            stage=LeadStatus.assigned,
            assigned_user_id=users["consultant1"].id,
            customer_segment_id=segments["high_intent"].id,
            remarks="计划三周内量房，关注收纳和灯光。",
        ),
        Lead(
            customer_name="林先生",
            phone="13800000002",
            source="小区地推",
            city="杭州",
            community="悦府",
            address="杭州市滨江区悦府18幢",
            house_type="两居室",
            area=89,
            budget=Decimal("120000"),
            expected_amount=Decimal("108000"),
            stage=LeadStatus.quoted,
            assigned_user_id=users["consultant1"].id,
            customer_segment_id=segments["pending_activation"].id,
            remarks="已出一次报价，仍在对比材料方案。",
        ),
        Lead(
            customer_name="赵女士",
            phone="13800000003",
            source="老客户转介绍",
            city="苏州",
            community="湖滨首府",
            address="苏州市工业园区湖滨首府9栋",
            house_type="四居室",
            area=132,
            budget=Decimal("260000"),
            expected_amount=Decimal("245000"),
            stage=LeadStatus.signed,
            assigned_user_id=users["consultant1"].id,
            customer_segment_id=segments["referral"].id,
            remarks="老客户转介绍，合同已签，等待开工。",
        ),
    ]
    session.add_all(leads)
    session.flush()

    appointment = MeasurementAppointment(
        lead_id=leads[0].id,
        designer_id=users["designer1"].id,
        appointment_at=datetime.now() + timedelta(days=1),
        status=AppointmentStatus.scheduled,
        address=leads[0].address,
        notes="周末上门量房，关注儿童房定制。",
    )
    session.add(appointment)
    quote = QuotePlan(
        lead_id=leads[1].id,
        designer_id=users["designer1"].id,
        version="V2",
        amount=Decimal("112800"),
        discount_amount=Decimal("6800"),
        status=QuoteStatus.sent,
        items_json=json.dumps(["全屋硬装", "主材升级", "灯光优化"], ensure_ascii=False),
        notes="增加了收纳柜与玄关灯带。",
    )
    session.add(quote)
    session.flush()

    contract = Contract(
        lead_id=leads[2].id,
        quote_plan_id=quote.id,
        contract_no="HT202605090001",
        signed_at=datetime.now() - timedelta(days=3),
        amount=Decimal("245000"),
        deposit_amount=Decimal("50000"),
        status=ContractStatus.signed,
        notes="首期款已确认。",
    )
    session.add(contract)
    session.flush()

    session.add_all(
        [
            FollowupTask(
                lead_id=leads[0].id,
                owner_user_id=users["consultant1"].id,
                followup_date=date.today() - timedelta(days=1),
                content="确认量房时间并发送到场清单",
                result="客户确认周末到场",
                status=FollowupStatus.done,
            ),
            FollowupTask(
                lead_id=leads[1].id,
                owner_user_id=users["consultant1"].id,
                followup_date=date.today(),
                content="回访报价版本，确认预算浮动区间",
                result=None,
                status=FollowupStatus.pending,
            ),
            FollowupTask(
                lead_id=leads[2].id,
                owner_user_id=users["consultant1"].id,
                contract_id=contract.id,
                followup_date=date.today() + timedelta(days=5),
                content="提醒开工前确认施工节点",
                result="待回访",
                status=FollowupStatus.pending,
            ),
        ]
    )

    session.add_all(
        [
            CommunicationLog(
                lead_id=leads[0].id,
                user_id=users["consultant1"].id,
                contact_time=datetime.now() - timedelta(days=1, hours=2),
                channel="电话",
                content="介绍量房流程与上门准备事项",
                outcome="客户愿意安排周末量房",
            ),
            CommunicationLog(
                lead_id=leads[1].id,
                user_id=users["consultant1"].id,
                contact_time=datetime.now() - timedelta(days=2),
                channel="微信",
                content="发送报价方案与材料说明",
                outcome="客户在对比不同方案",
            ),
        ]
    )
    repair_admin(session)


def repair_admin(session: Session):
    admin = session.scalar(select(User).where(User.username == "admin"))
    if admin:
        admin.password_hash = hash_password("123456")
        admin.role = UserRole.admin
        admin.status = UserStatus.enabled
        admin.real_name = "系统管理员"
