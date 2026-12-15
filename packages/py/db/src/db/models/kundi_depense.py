"""Kundi: money the organization spent, recorded by the trésorier; the solde subtracts it."""

import uuid
from datetime import UTC, date, datetime

from sqlmodel import Field, SQLModel


class KundiDepense(SQLModel, table=True):
    __tablename__ = "kundi_depense"

    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    org_id: str = Field(index=True)
    label: str
    amount: float
    spent_at: date
    note: str = Field(default="")
    recorded_by: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
