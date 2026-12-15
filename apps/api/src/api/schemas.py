"""Request and response shapes shared by Kundi's routers."""

from datetime import date, datetime

from pydantic import BaseModel, Field


class AuthRequest(BaseModel):
    phone: str
    password: str = Field(min_length=6)


class RegisterRequest(AuthRequest):
    full_name: str = Field(min_length=2, max_length=120)


class TokenResponse(BaseModel):
    token: str
    user: UserResponse


class UserResponse(BaseModel):
    id: str
    phone: str
    full_name: str


class MeUpdateRequest(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    current_password: str | None = None
    new_password: str | None = Field(default=None, min_length=6)


class OrgCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    org_type: str = Field(default="association")
    description: str = Field(default="", max_length=2000)


class OrgUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    org_type: str | None = None
    description: str | None = Field(default=None, max_length=2000)


class OrgResponse(BaseModel):
    id: str
    name: str
    org_type: str
    description: str
    currency: str
    role: str
    member_count: int


class JoinRequest(BaseModel):
    code: str


class MemberResponse(BaseModel):
    user_id: str
    full_name: str
    phone: str
    role: str
    joined_at: datetime


class MemberRoleUpdateRequest(BaseModel):
    user_id: str
    role: str


class JoinCodeResponse(BaseModel):
    code: str
    expires_at: datetime
    used: bool


class JoinCodeCreateRequest(BaseModel):
    days_valid: int = Field(default=7, ge=1, le=90)


class CotisationCreateRequest(BaseModel):
    user_id: str | None = None
    amount: float = Field(gt=0)
    kind: str = Field(default="cotisation")
    period: str = Field(default="", max_length=80)
    paid_at: date | None = None
    note: str = Field(default="", max_length=500)


class CotisationResponse(BaseModel):
    id: str
    user_id: str
    payer_name: str
    amount: float
    kind: str
    period: str
    paid_at: date
    note: str
    recorded_by: str


class DepenseCreateRequest(BaseModel):
    label: str = Field(min_length=2, max_length=200)
    amount: float = Field(gt=0)
    spent_at: date | None = None
    note: str = Field(default="", max_length=500)


class DepenseResponse(BaseModel):
    id: str
    label: str
    amount: float
    spent_at: date
    note: str
    recorded_by: str


class MeetingCreateRequest(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    scheduled_at: datetime
    location: str = Field(default="", max_length=200)
    agenda: str = Field(default="", max_length=5000)


class MeetingUpdateRequest(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=200)
    scheduled_at: datetime | None = None
    location: str | None = Field(default=None, max_length=200)
    agenda: str | None = Field(default=None, max_length=5000)
    minutes: str | None = Field(default=None, max_length=20000)


class AttendanceSetRequest(BaseModel):
    status: str


class MeetingResponse(BaseModel):
    id: str
    title: str
    scheduled_at: datetime
    location: str
    agenda: str
    minutes: str
    created_by: str


class AttendanceResponse(BaseModel):
    user_id: str
    full_name: str
    status: str


class ProjectCreateRequest(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    description: str = Field(default="", max_length=5000)
    due_at: date | None = None


class ProjectUpdateRequest(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=200)
    description: str | None = Field(default=None, max_length=5000)
    status: str | None = None
    due_at: date | None = None


class ProjectMemberRequest(BaseModel):
    user_id: str


class ProjectResponse(BaseModel):
    id: str
    title: str
    description: str
    status: str
    due_at: date | None
    created_by: str
    member_ids: list[str]


class DashboardResponse(BaseModel):
    org: OrgResponse
    balance: float
    total_cotisations: float
    total_depenses: float
    member_count: int
    cotisation_count: int
    upcoming_meetings: list[MeetingResponse]
    active_projects: list[ProjectResponse]
    my_role: str
