"""Kundi: a réunion of the organization, its ordre du jour and its compte-rendu."""

import uuid
from datetime import UTC, datetime

from sqlmodel import Field, SQLModel


class KundiMeeting(SQLModel, table=True):
    __tablename__ = "kundi_meeting"

    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    org_id: str = Field(index=True)
    title: str
    scheduled_at: datetime
    location: str = Field(default="")
    agenda: str = Field(default="")
    # The compte-rendu, written after the meeting by the secrétaire or the president.
    minutes: str = Field(default="")
    created_by: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class KundiMeetingAttendance(SQLModel, table=True):
    __tablename__ = "kundi_meeting_attendance"

    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    meeting_id: str = Field(index=True)
    user_id: str = Field(index=True)
    # present, absent, excuse
    status: str = Field(default="present")
    answered_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
