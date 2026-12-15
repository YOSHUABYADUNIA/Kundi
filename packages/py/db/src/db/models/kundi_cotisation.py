"""Kundi: a cotisation (or a don, or a droit d'entrée) a member paid, recorded by the trésorier."""

import uuid
from datetime import UTC, date, datetime

from sqlmodel import Field, SQLModel


class KundiCotisation(SQLModel, table=True):
    __tablename__ = "kundi_cotisation"

    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    org_id: str = Field(index=True)
    user_id: str = Field(index=True)
    amount: float
    # cotisation, don, droit_entree
    kind: str = Field(default="cotisation")
    # Free label for the period the cotisation covers, e.g. "T1 2026".
    period: str = Field(default="")
    paid_at: date
    note: str = Field(default="")
    recorded_by: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
