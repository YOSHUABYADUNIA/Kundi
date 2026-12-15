"""Kundi: a projet the organization works on, and the members assigned to it."""

import uuid
from datetime import UTC, date, datetime

from sqlalchemy import UniqueConstraint
from sqlmodel import Field, SQLModel


class KundiProject(SQLModel, table=True):
    __tablename__ = "kundi_project"

    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    org_id: str = Field(index=True)
    title: str
    description: str = Field(default="")
    # planifie, en_cours, termine, suspendu
    status: str = Field(default="planifie")
    due_at: date | None = None
    created_by: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class KundiProjectMember(SQLModel, table=True):
    __tablename__ = "kundi_project_member"
    __table_args__ = (UniqueConstraint("project_id", "user_id"),)

    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    project_id: str = Field(index=True)
    user_id: str = Field(index=True)
    added_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
