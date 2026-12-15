"""Kundi's own tables: members, organizations, cotisations, réunions and projets.

Revision ID: kundi0001
Revises:
Create Date: 2026-02-14

"""
from collections.abc import Sequence

import sqlalchemy as sa
import sqlmodel.sql.sqltypes
from alembic import op

revision: str = "kundi0001"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = "kundi"
depends_on: str | Sequence[str] | None = None

UUID_LEN = 36


def upgrade() -> None:
    op.create_table(
        "kundi_user",
        sa.Column("id", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), primary_key=True),
        sa.Column("phone", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("password_hash", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("full_name", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index(op.f("ix_kundi_user_phone"), "kundi_user", ["phone"], unique=True)
    op.create_table(
        "kundi_organization",
        sa.Column("id", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), primary_key=True),
        sa.Column("name", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("org_type", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("description", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("currency", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("created_by", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index(op.f("ix_kundi_organization_created_by"), "kundi_organization", ["created_by"], unique=False)
    op.create_table(
        "kundi_membership",
        sa.Column("id", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), primary_key=True),
        sa.Column("org_id", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), nullable=False),
        sa.Column("user_id", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), nullable=False),
        sa.Column("role", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("joined_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("org_id", "user_id"),
    )
    op.create_index(op.f("ix_kundi_membership_org_id"), "kundi_membership", ["org_id"], unique=False)
    op.create_index(op.f("ix_kundi_membership_user_id"), "kundi_membership", ["user_id"], unique=False)
    op.create_table(
        "kundi_join_code",
        sa.Column("id", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), primary_key=True),
        sa.Column("org_id", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), nullable=False),
        sa.Column("code", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("created_by", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), nullable=False),
        sa.Column("expires_at", sa.DateTime(), nullable=False),
        sa.Column("used_by", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), nullable=True),
        sa.Column("used_at", sa.DateTime(), nullable=True),
    )
    op.create_index(op.f("ix_kundi_join_code_org_id"), "kundi_join_code", ["org_id"], unique=False)
    op.create_index(op.f("ix_kundi_join_code_code"), "kundi_join_code", ["code"], unique=True)
    op.create_index(op.f("ix_kundi_join_code_used_by"), "kundi_join_code", ["used_by"], unique=False)
    op.create_table(
        "kundi_cotisation",
        sa.Column("id", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), primary_key=True),
        sa.Column("org_id", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), nullable=False),
        sa.Column("user_id", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), nullable=False),
        sa.Column("amount", sa.Float(), nullable=False),
        sa.Column("kind", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("period", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("paid_at", sa.Date(), nullable=False),
        sa.Column("note", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("recorded_by", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index(op.f("ix_kundi_cotisation_org_id"), "kundi_cotisation", ["org_id"], unique=False)
    op.create_index(op.f("ix_kundi_cotisation_user_id"), "kundi_cotisation", ["user_id"], unique=False)
    op.create_table(
        "kundi_depense",
        sa.Column("id", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), primary_key=True),
        sa.Column("org_id", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), nullable=False),
        sa.Column("label", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("amount", sa.Float(), nullable=False),
        sa.Column("spent_at", sa.Date(), nullable=False),
        sa.Column("note", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("recorded_by", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index(op.f("ix_kundi_depense_org_id"), "kundi_depense", ["org_id"], unique=False)
    op.create_table(
        "kundi_meeting",
        sa.Column("id", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), primary_key=True),
        sa.Column("org_id", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), nullable=False),
        sa.Column("title", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("scheduled_at", sa.DateTime(), nullable=False),
        sa.Column("location", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("agenda", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("minutes", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("created_by", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index(op.f("ix_kundi_meeting_org_id"), "kundi_meeting", ["org_id"], unique=False)
    op.create_table(
        "kundi_meeting_attendance",
        sa.Column("id", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), primary_key=True),
        sa.Column("meeting_id", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), nullable=False),
        sa.Column("user_id", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), nullable=False),
        sa.Column("status", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("answered_at", sa.DateTime(), nullable=False),
    )
    op.create_index(op.f("ix_kundi_meeting_attendance_meeting_id"), "kundi_meeting_attendance", ["meeting_id"], unique=False)
    op.create_index(op.f("ix_kundi_meeting_attendance_user_id"), "kundi_meeting_attendance", ["user_id"], unique=False)
    op.create_table(
        "kundi_project",
        sa.Column("id", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), primary_key=True),
        sa.Column("org_id", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), nullable=False),
        sa.Column("title", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("description", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("status", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("due_at", sa.Date(), nullable=True),
        sa.Column("created_by", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index(op.f("ix_kundi_project_org_id"), "kundi_project", ["org_id"], unique=False)
    op.create_table(
        "kundi_project_member",
        sa.Column("id", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), primary_key=True),
        sa.Column("project_id", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), nullable=False),
        sa.Column("user_id", sqlmodel.sql.sqltypes.AutoString(length=UUID_LEN), nullable=False),
        sa.Column("added_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("project_id", "user_id"),
    )
    op.create_index(op.f("ix_kundi_project_member_project_id"), "kundi_project_member", ["project_id"], unique=False)
    op.create_index(op.f("ix_kundi_project_member_user_id"), "kundi_project_member", ["user_id"], unique=False)


def downgrade() -> None:
    op.drop_table("kundi_project_member")
    op.drop_table("kundi_project")
    op.drop_table("kundi_meeting_attendance")
    op.drop_table("kundi_meeting")
    op.drop_table("kundi_depense")
    op.drop_table("kundi_cotisation")
    op.drop_table("kundi_join_code")
    op.drop_table("kundi_membership")
    op.drop_table("kundi_organization")
    op.drop_table("kundi_user")
