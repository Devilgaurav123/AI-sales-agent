"""
Shared enums used across multiple modules.
"""
import enum


class RoleEnum(str, enum.Enum):
    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"
    MANAGER = "manager"
    CONSULTANT = "consultant"
    SALES_EXECUTIVE = "sales_executive"
    AI_AGENT = "ai_agent"


class GenderEnum(str, enum.Enum):
    MALE = "male"
    FEMALE = "female"
    UNKNOWN = "unknown"


class LeadStatusEnum(str, enum.Enum):
    PENDING = "pending"           # uploaded, not called yet
    CALLING = "calling"           # call in progress
    INTERESTED = "interested"
    NOT_INTERESTED = "not_interested"
    MEETING_SCHEDULED = "meeting_scheduled"
    DO_NOT_CALL = "do_not_call"   # customer asked not to be contacted
    UNREACHABLE = "unreachable"   # call failed / no answer