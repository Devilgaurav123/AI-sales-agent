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