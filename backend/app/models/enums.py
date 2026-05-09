from enum import Enum


class UserRole(str, Enum):
    admin = "admin"
    customer_consultant = "customer_consultant"
    designer = "designer"
    finance = "finance"


class UserStatus(str, Enum):
    enabled = "enabled"
    disabled = "disabled"


class LeadStatus(str, Enum):
    new = "new"
    assigned = "assigned"
    measured = "measured"
    quoted = "quoted"
    signed = "signed"
    closed = "closed"


class AppointmentStatus(str, Enum):
    scheduled = "scheduled"
    completed = "completed"
    canceled = "canceled"


class QuoteStatus(str, Enum):
    draft = "draft"
    sent = "sent"
    approved = "approved"
    rejected = "rejected"


class ContractStatus(str, Enum):
    draft = "draft"
    signed = "signed"
    fulfilled = "fulfilled"
    void = "void"


class FollowupStatus(str, Enum):
    pending = "pending"
    done = "done"
