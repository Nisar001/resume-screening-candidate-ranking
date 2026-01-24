import asyncio
from io import BytesIO
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.dependencies.db import get_db
from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.db import Base
from app.models.notifications import Notification, NotificationDelivery, NotificationPreference
from app.services.notification_service import NotificationService
from app.models.notifications import NotificationTypeEnum


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture()
async def client(monkeypatch):
    # Force empty GEMINI_API_KEY and test environment for tests so mocked feedback is returned
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setenv("ENVIRONMENT", "test")
    
    # Clear the @lru_cache on get_settings so it picks up the monkeypatched env var
    get_settings.cache_clear()
    settings = get_settings()
    
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        future=True,
        poolclass=StaticPool,  # share the same in-memory DB across connections
        connect_args={"check_same_thread": False},
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async_session = sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

    async def override_get_db():
        async with async_session() as session:
            yield session

    async def fake_generate(self, prompt: str) -> str:  # type: ignore[override]
        return "Mocked Gemini feedback"

    def fake_load_file(content: bytes, filename: str):
        return content.decode(errors="ignore"), "text/plain"

    async def fake_send_email(self, to_email: str, subject: str, body: str, html: str = None) -> bool:  # type: ignore[override]
        return True

    monkeypatch.setattr("app.genai.gemini_client.GeminiClient.generate", fake_generate)
    monkeypatch.setattr("app.services.resume_service.load_file", fake_load_file)
    monkeypatch.setattr("app.services.job_service.load_file", fake_load_file)
    monkeypatch.setattr("app.services.email_service.EmailNotifier.send", fake_send_email)

    # Ensure app uses the same in-memory DB for all session access
    monkeypatch.setattr("app.core.db.AsyncSessionLocal", async_session)

    app = FastAPI(title="Test API")
    app.include_router(api_router, prefix=settings.api_prefix)
    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac

    await engine.dispose()


@pytest.mark.asyncio
async def test_health(client: AsyncClient):
    resp = await client.get("/api/v1/system/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"


@pytest.mark.asyncio
async def test_full_flow(client: AsyncClient):
    headers = {"X-User-Id": "user-123"}

    resume_bytes = b"Python developer with AWS and Kubernetes experience"
    resume_resp = await client.post(
        "/api/v1/resumes/upload",
        files={"file": ("resume.txt", BytesIO(resume_bytes), "text/plain")},
        headers=headers,
    )
    assert resume_resp.status_code == 200
    resume_body = resume_resp.json()
    candidate_id = resume_body["id"]

    job_bytes = b"Looking for Python developer with AWS experience"
    job_resp = await client.post(
        "/api/v1/job/upload",
        files={"file": ("jd.txt", BytesIO(job_bytes), "text/plain")},
        headers=headers,
    )
    assert job_resp.status_code == 200
    job_body = job_resp.json()
    job_id = job_body["id"]

    match_resp = await client.post(
        "/api/v1/match/run",
        json={"job_id": job_id, "candidate_ids": [candidate_id]},
        headers=headers,
    )
    assert match_resp.status_code == 200
    match_body = match_resp.json()
    assert len(match_body["results"]) == 1
    assert match_body["results"][0]["aggregate_score"] >= 0

    list_resp = await client.get(f"/api/v1/match/candidates?job_id={job_id}", headers=headers)
    assert list_resp.status_code == 200
    list_body = list_resp.json()
    assert len(list_body["results"]) == 1

    detail_resp = await client.get(
        f"/api/v1/match/candidate/{candidate_id}?job_id={job_id}",
        headers=headers,
    )
    assert detail_resp.status_code == 200
    detail_body = detail_resp.json()
    assert detail_body["candidate_id"] == candidate_id

    genai_resp = await client.post(
        "/api/v1/genai/resume-feedback",
        json={"candidate_id": candidate_id, "job_id": job_id},
        headers=headers,
    )
    assert genai_resp.status_code == 200
    assert "Mocked Gemini feedback" in genai_resp.json()["feedback"]

    alignment_resp = await client.post(
        "/api/v1/genai/jd-alignment",
        json={"candidate_id": candidate_id, "job_id": job_id},
        headers=headers,
    )
    assert alignment_resp.status_code == 200
    assert "Mocked Gemini feedback" in alignment_resp.json()["feedback"]


@pytest.mark.asyncio
async def test_notification_preferences(client: AsyncClient):
    headers = {"X-User-Id": "user-notif-test"}

    update_resp = await client.put(
        "/api/v1/notifications/preferences",
        json={
            "email": "user@example.com",
            "enable_email": True,
            "enable_in_app": True,
            "enable_webhook": False,
        },
        headers=headers,
    )
    assert update_resp.status_code == 200
    prefs = update_resp.json()
    assert prefs["email"] == "user@example.com"
    assert prefs["enable_email"] is True

    get_resp = await client.get("/api/v1/notifications/preferences", headers=headers)
    assert get_resp.status_code == 200
    assert get_resp.json()["email"] == "user@example.com"


@pytest.mark.asyncio
async def test_notification_list(client: AsyncClient):
    headers = {"X-User-Id": "user-list-test"}

    list_resp = await client.get("/api/v1/notifications/list", headers=headers)
    assert list_resp.status_code == 200
    body = list_resp.json()
    assert "notifications" in body
    assert "total" in body
    assert "unread_count" in body
    assert body["total"] == 0
    assert body["unread_count"] == 0


@pytest.mark.asyncio
async def test_notification_workflow(client: AsyncClient):
    """Test full notification workflow: create, list, mark as read"""
    headers = {"X-User-Id": "user-workflow-test"}

    from app.core.db import AsyncSessionLocal
    from app.services.notification_service import NotificationService

    async with AsyncSessionLocal() as db:
        svc = NotificationService()
        
        await svc.update_preferences(
            user_id="user-workflow-test",
            email="test@example.com",
            enable_email=True,
            enable_in_app=True,
            db=db,
        )
        
        notif = await svc.create_notification(
            user_id="user-workflow-test",
            notification_type=NotificationTypeEnum.MATCH_COMPLETED,
            title="Match Completed",
            message="Your resume has been matched",
            db=db,
        )
        
        deliveries = await svc.schedule_deliveries(notif, "user-workflow-test", db)
        assert len(deliveries) == 2

    list_resp = await client.get("/api/v1/notifications/list", headers=headers)
    assert list_resp.status_code == 200
    body = list_resp.json()
    assert body["total"] == 1
    assert body["unread_count"] == 1
    
    notif_id = body["notifications"][0]["id"]
    
    read_resp = await client.post(
        f"/api/v1/notifications/{notif_id}/read",
        headers=headers,
    )
    assert read_resp.status_code == 200
    assert read_resp.json()["is_read"] is True
    
    list_resp_after = await client.get("/api/v1/notifications/list", headers=headers)
    assert list_resp_after.json()["unread_count"] == 0
