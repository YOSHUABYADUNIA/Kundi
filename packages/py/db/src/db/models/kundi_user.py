"""Kundi: a person registered with their phone number, unique across the app."""

import uuid
from datetime import UTC, datetime

from sqlmodel import Field, SQLModel


class KundiUser(SQLModel, table=True):
    __tablename__ = "kundi_user"

    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    phone: str = Field(unique=True, index=True)
    password_hash: str
    full_name: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
