"""Kundi's API tests, on an in-memory SQLite database (the Postgres engine is not needed)."""

import pytest
from api.auth import get_session
from api.routers.api.internal.health import draining
from env.kundi import env as kundi_env
from fastapi import FastAPI
from fastapi.testclient import TestClient
from mistralai_capabilities.fastapi.hooks import FastAPIHooks
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

kundi_env.jwt_secret = "test-secret"


@pytest.fixture
def db_client() -> TestClient:
    from sqlalchemy.ext.asyncio import create_async_engine

    engine = create_async_engine("sqlite+aiosqlite://")

    async def create_tables() -> None:
        async with engine.begin() as connection:
            await connection.run_sync(SQLModel.metadata.create_all)

    import anyio

    anyio.run(create_tables)

    async def override_session():
        async with AsyncSession(engine, expire_on_commit=False) as session:
            yield session

    from api.main import create_app

    app: FastAPI = create_app(hooks=FastAPIHooks.empty())
    app.dependency_overrides[get_session] = override_session
    app.dependency_overrides[draining] = lambda: False
    yield TestClient(app)


def sign_up(
    client: TestClient, phone: str, full_name: str = "Membre Test", password: str = "pass1234"
) -> dict[str, str]:
    res = client.post("/api/v1/auth/register", json={"phone": phone, "password": password, "full_name": full_name})
    if res.status_code == 409:
        res = client.post("/api/v1/auth/login", json={"phone": phone, "password": password})
    assert res.status_code == 200, res.text
    return {"Authorization": f"Bearer {res.json()['token']}"}


def user_id(client: TestClient, headers: dict[str, str]) -> str:
    return client.get("/api/v1/me", headers=headers).json()["id"]


def create_org(client: TestClient, headers: dict[str, str], name: str = "Coopérative Kundi") -> str:
    res = client.post(
        "/api/v1/orgs", json={"name": name, "org_type": "cooperative", "description": "Test"}, headers=headers
    )
    assert res.status_code == 200, res.text
    return res.json()["id"]


def add_member(
    client: TestClient, org_id: str, president_headers: dict[str, str], phone: str, full_name: str, role: str = "membre"
) -> dict[str, str]:
    res = client.post(f"/api/v1/orgs/{org_id}/join-codes", json={"days_valid": 7}, headers=president_headers)
    assert res.status_code == 200, res.text
    headers = sign_up(client, phone, full_name)
    res = client.post("/api/v1/orgs/join", json={"code": res.json()["code"]}, headers=headers)
    assert res.status_code == 200, res.text
    if role != "membre":
        res = client.patch(
            f"/api/v1/orgs/{org_id}/members",
            json={"user_id": user_id(client, headers), "role": role},
            headers=president_headers,
        )
        assert res.status_code == 200, res.text
    return headers


def test_register_login_and_profile(db_client: TestClient) -> None:
    headers = sign_up(db_client, "+237 6 00 00 00 01", "Alice Kundi")
    me = db_client.get("/api/v1/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["full_name"] == "Alice Kundi"
    assert me.json()["phone"] == "+237600000001"

    duplicate = db_client.post(
        "/api/v1/auth/register",
        json={"phone": "+237600000001", "password": "pass1234", "full_name": "Autre"},
    )
    assert duplicate.status_code == 409

    bad = db_client.post("/api/v1/auth/login", json={"phone": "+237600000001", "password": "wrong-password"})
    assert bad.status_code == 401

    anonymous = db_client.get("/api/v1/me")
    assert anonymous.status_code == 401


def test_password_change_requires_the_current_one(db_client: TestClient) -> None:
    headers = sign_up(db_client, "+237610000001", "Bob Kundi")
    wrong = db_client.patch(
        "/api/v1/me", json={"current_password": "nope1234", "new_password": "newpass99"}, headers=headers
    )
    assert wrong.status_code == 403
    right = db_client.patch(
        "/api/v1/me", json={"current_password": "pass1234", "new_password": "newpass99"}, headers=headers
    )
    assert right.status_code == 200
    assert db_client.post("/api/v1/auth/login", json={"phone": "+237610000001", "password": "newpass99"}).status_code == 200


def test_create_org_makes_the_creator_president(db_client: TestClient) -> None:
    headers = sign_up(db_client, "+237620000001", "Présidente")
    org_id = create_org(db_client, headers)
    orgs = db_client.get("/api/v1/orgs", headers=headers).json()
    assert len(orgs) == 1
    assert orgs[0]["role"] == "president"
    assert orgs[0]["member_count"] == 1
    assert orgs[0]["currency"] == "USD"


def test_join_with_a_code_then_reuse_and_expiry(db_client: TestClient) -> None:
    president = sign_up(db_client, "+237630000001", "Président")
    org_id = create_org(db_client, president)

    code = db_client.post(f"/api/v1/orgs/{org_id}/join-codes", json={"days_valid": 7}, headers=president).json()
    assert len(code["code"]) == 6

    member = sign_up(db_client, "+237630000002", "Nouveau Membre")
    joined = db_client.post("/api/v1/orgs/join", json={"code": code["code"]}, headers=member)
    assert joined.status_code == 200
    assert joined.json()["role"] == "membre"

    second = sign_up(db_client, "+237630000003", "Autre Membre")
    reused = db_client.post("/api/v1/orgs/join", json={"code": code["code"]}, headers=second)
    assert reused.status_code == 409

    already = db_client.post("/api/v1/orgs/join", json={"code": code["code"]}, headers=member)
    assert already.status_code == 409

    unknown = db_client.post("/api/v1/orgs/join", json={"code": "000000"}, headers=second)
    assert unknown.status_code == 404

    codes = db_client.get(f"/api/v1/orgs/{org_id}/join-codes", headers=president).json()
    assert codes == []
    forbidden = db_client.get(f"/api/v1/orgs/{org_id}/join-codes", headers=member)
    assert forbidden.status_code == 403


def test_only_the_president_gives_roles(db_client: TestClient) -> None:
    president = sign_up(db_client, "+237640000001", "Président")
    org_id = create_org(db_client, president)
    tresorier = add_member(db_client, org_id, president, "+237640000002", "La Trésorière", "tresorier")
    member = add_member(db_client, org_id, president, "+237640000003", "Simple Membre")

    tresorier_id = user_id(db_client, tresorier)
    by_member = db_client.patch(
        f"/api/v1/orgs/{org_id}/members", json={"user_id": tresorier_id, "role": "president"}, headers=member
    )
    assert by_member.status_code == 403

    res = db_client.patch(
        f"/api/v1/orgs/{org_id}/members", json={"user_id": tresorier_id, "role": "comptable"}, headers=president
    )
    assert res.status_code == 200
    assert res.json()["role"] == "comptable"

    unknown = db_client.patch(
        f"/api/v1/orgs/{org_id}/members", json={"user_id": tresorier_id, "role": "roi"}, headers=president
    )
    assert unknown.status_code == 422


def test_cotisations_depenses_and_balance(db_client: TestClient) -> None:
    president = sign_up(db_client, "+237650000001", "Président")
    org_id = create_org(db_client, president)
    tresorier = add_member(db_client, org_id, president, "+237650000002", "Trésorier", "tresorier")
    member = add_member(db_client, org_id, president, "+237650000003", "Membre")
    member_id = user_id(db_client, member)

    denied = db_client.post(
        f"/api/v1/orgs/{org_id}/cotisations", json={"amount": 10}, headers=member
    )
    assert denied.status_code == 403

    ok = db_client.post(
        f"/api/v1/orgs/{org_id}/cotisations",
        json={"user_id": member_id, "amount": 25.5, "period": "T1 2026"},
        headers=tresorier,
    )
    assert ok.status_code == 200
    assert ok.json()["payer_name"] == "Membre"

    db_client.post(f"/api/v1/orgs/{org_id}/cotisations", json={"amount": 100, "kind": "don"}, headers=president)
    db_client.post(
        f"/api/v1/orgs/{org_id}/depenses", json={"label": "Fournitures", "amount": 30}, headers=tresorier
    )

    dashboard = db_client.get(f"/api/v1/orgs/{org_id}", headers=member)
    assert dashboard.status_code == 200
    data = dashboard.json()
    assert data["balance"] == 95.5
    assert data["total_cotisations"] == 125.5
    assert data["total_depenses"] == 30
    assert data["member_count"] == 3
    assert data["cotisation_count"] == 2

    bad_kind = db_client.post(
        f"/api/v1/orgs/{org_id}/cotisations", json={"amount": 5, "kind": "impot"}, headers=president
    )
    assert bad_kind.status_code == 422


def test_meetings_and_presence(db_client: TestClient) -> None:
    from datetime import UTC, datetime, timedelta

    president = sign_up(db_client, "+237660000001", "Président")
    org_id = create_org(db_client, president)
    secretaire = add_member(db_client, org_id, president, "+237660000002", "Secrétaire", "secretaire")
    member = add_member(db_client, org_id, president, "+237660000003", "Membre")

    future = (datetime.now(UTC) + timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%SZ")
    denied = db_client.post(
        f"/api/v1/orgs/{org_id}/meetings",
        json={"title": "AG ordinaire", "scheduled_at": future},
        headers=member,
    )
    assert denied.status_code == 403

    created = db_client.post(
        f"/api/v1/orgs/{org_id}/meetings",
        json={"title": "AG ordinaire", "scheduled_at": future, "location": "Salle 1", "agenda": "Bilan"},
        headers=secretaire,
    )
    assert created.status_code == 200
    meeting_id = created.json()["id"]

    presence = db_client.post(
        f"/api/v1/orgs/{org_id}/meetings/{meeting_id}/presences", json={"status": "present"}, headers=member
    )
    assert presence.status_code == 200

    bad_status = db_client.post(
        f"/api/v1/orgs/{org_id}/meetings/{meeting_id}/presences", json={"status": "peut-etre"}, headers=member
    )
    assert bad_status.status_code == 422

    minutes = db_client.patch(
        f"/api/v1/orgs/{org_id}/meetings/{meeting_id}",
        json={"minutes": "Rapport adopté à l'unanimité."},
        headers=secretaire,
    )
    assert minutes.status_code == 200
    assert minutes.json()["minutes"] == "Rapport adopté à l'unanimité."

    dashboard = db_client.get(f"/api/v1/orgs/{org_id}", headers=member).json()
    assert any(meeting["id"] == meeting_id for meeting in dashboard["upcoming_meetings"])


def test_projects_and_their_members(db_client: TestClient) -> None:
    president = sign_up(db_client, "+237670000001", "Président")
    org_id = create_org(db_client, president)
    member = add_member(db_client, org_id, president, "+237670000002", "Membre")
    member_id = user_id(db_client, member)

    denied = db_client.post(
        f"/api/v1/orgs/{org_id}/projects", json={"title": "Champ commun"}, headers=member
    )
    assert denied.status_code == 403

    created = db_client.post(
        f"/api/v1/orgs/{org_id}/projects",
        json={"title": "Champ commun", "description": "Maïs", "due_at": "2026-09-30"},
        headers=president,
    )
    assert created.status_code == 200
    project_id = created.json()["id"]
    assert created.json()["status"] == "planifie"

    added = db_client.post(
        f"/api/v1/orgs/{org_id}/projects/{project_id}/membres", json={"user_id": member_id}, headers=president
    )
    assert added.status_code == 200
    assert member_id in added.json()["member_ids"]

    status = db_client.patch(
        f"/api/v1/orgs/{org_id}/projects/{project_id}", json={"status": "en_cours"}, headers=president
    )
    assert status.status_code == 200
    assert status.json()["status"] == "en_cours"

    removed = db_client.request(
        "DELETE",
        f"/api/v1/orgs/{org_id}/projects/{project_id}/membres",
        json={"user_id": member_id},
        headers=president,
    )
    assert removed.status_code == 200
    assert member_id not in removed.json()["member_ids"]


def test_a_non_member_cannot_see_an_organization(db_client: TestClient) -> None:
    president = sign_up(db_client, "+237680000001", "Président")
    org_id = create_org(db_client, president)
    outsider = sign_up(db_client, "+237680000002", "Étranger")
    assert db_client.get(f"/api/v1/orgs/{org_id}", headers=outsider).status_code == 404
