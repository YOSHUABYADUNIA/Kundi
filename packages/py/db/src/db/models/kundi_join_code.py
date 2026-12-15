"""Kundi: a code the president generated so a new member can join the organization.

Single use: joining with the code marks it used by that member, and an expired or
used code is refused.
"""

import uuid
from datetime import UTC, datetime

from sqlmodel import Field, SQLModel


class KundiJoinCode(SQLModel, table=True):
    __tablename__ = "kundi_join_code"

    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    org_id: str = Field(index=True)
    code: str = Field(unique=True, index=True)
    created_by: str
    expires_at: datetime
    used_by: str | None = Field(default=None, index=True)
    used_at: datetime | None = None
