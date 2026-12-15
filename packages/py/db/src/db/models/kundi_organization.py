"""Kundi: an entreprise, association or coopérative the app keeps books for."""

import uuid
from datetime import UTC, datetime

from sqlmodel import Field, SQLModel


class KundiOrganization(SQLModel, table=True):
    __tablename__ = "kundi_organization"

    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    name: str
    org_type: str = Field(default="association")
    description: str = Field(default="")
    currency: str = Field(default="USD")
    created_by: str = Field(index=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
