"""Kundi: one person's place in one organization, with the role the president gave them."""

import uuid
from datetime import UTC, datetime

from sqlalchemy import UniqueConstraint
from sqlmodel import Field, SQLModel


class KundiMembership(SQLModel, table=True):
    __tablename__ = "kundi_membership"
    __table_args__ = (UniqueConstraint("org_id", "user_id"),)

    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    org_id: str = Field(index=True)
    user_id: str = Field(index=True)
    # president, vice_president, tresorier, secretaire, secretaire_adjoint,
    # comptable, conseiller, membre, suivi
    role: str = Field(default="membre")
    joined_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
