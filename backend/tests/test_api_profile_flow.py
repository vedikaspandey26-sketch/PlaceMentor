import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.database import Base, get_db
from app.main import app

SAMPLE_PDF = Path("/tmp/pm_sample_resume.pdf")
if not SAMPLE_PDF.exists():
    script = Path(__file__).resolve().parents[2] / "scripts" / "make_sample_resume.py"
    subprocess.run([sys.executable, str(script), str(SAMPLE_PDF)], check=True)


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine)()

    def override_get_db():
        try:
            yield session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    session.close()


def test_onboarding_api_flow_with_gemini_primary_path(client):
    """End-to-end: guest session -> real PDF -> Gemini structured extraction -> persist merged profile."""
    token_resp = client.post("/api/auth/guest")
    assert token_resp.status_code == 200
    token = token_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    user_id = me.json()["id"]

    gemini_payload = {
        "skills": ["Python", "Java", "Data Structures", "System Design", "React", "SQL"],
        "education": [{"degree": "B.Tech Computer Science", "institution": "IIT Delhi", "year": "2026"}],
        "projects": [{"name": "PlacementTrack", "technologies": ["Next.js", "FastAPI"]}],
        "experience": [{"role": "Software Engineering Intern", "company": "Atlassian"}],
        "raw_summary": "Final-year CS student with full-stack and backend internship experience.",
    }

    class FakeModel:
        def __init__(self, model_name, **kwargs):
            assert model_name == "gemini-1.5-pro"

        def generate_content(self, contents, generation_config):
            # Assert real PDF bytes were sent as inline_data to Gemini Vision
            assert contents[1]["inline_data"]["mime_type"] == "application/pdf"
            assert contents[1]["inline_data"]["data"].startswith(b"%PDF-")
            assert generation_config["response_mime_type"] == "application/json"
            return type("Resp", (), {"text": json.dumps(gemini_payload)})()

    with patch("google.generativeai.configure"), \
         patch("app.services.llm_service.is_gemini_configured", return_value=True), \
         patch("app.services.llm_service.get_settings") as mock_settings, \
         patch("google.generativeai.list_models", return_value=[]), \
         patch("google.generativeai.GenerativeModel", FakeModel):
        mock_settings.return_value.gemini_api_key = "AIzaFakeKeyForUnitTest"
        mock_settings.return_value.gemini_model = "gemini-1.5-pro"
        upload = client.post(
            "/api/profile/upload-resume",
            headers=headers,
            files={"file": ("ananya_resume.pdf", SAMPLE_PDF.read_bytes(), "application/pdf")},
        )

    assert upload.status_code == 200, upload.text
    extracted = upload.json()
    assert extracted["extraction_method"] == "gemini"
    assert extracted["warning"] == ""
    assert "System Design" in extracted["skills"]
    assert extracted["education"][0]["institution"] == "IIT Delhi"

    save = client.post(
        "/api/profile/",
        json={
            "user_id": user_id,
            "name": "Ananya Sharma",
            "github_handle": "ananya-dev",
            "leetcode_handle": "ananya_lc",
            "resume": extracted,
            "self_assessment": {"dsa": 65, "systemDesign": 40},
            "target_roles": ["Software Engineer", "Amazon", "Google", "Microsoft"],
        },
    )
    assert save.status_code == 200, save.text
    assert save.json()["github_handle"] == "ananya-dev"

    # Verify persistence by querying the user session again
    me_after = client.get("/api/auth/me", headers=headers)
    assert me_after.status_code == 200
    assert me_after.json()["name"] == "Ananya Sharma"
    assert me_after.json()["leetcode_handle"] == "ananya_lc"

    # Verify persisted profile_data contains the Gemini-extracted skills
    from app.db import models

    db = next(app.dependency_overrides[get_db]())
    user = db.query(models.User).filter(models.User.id == user_id).first()
    assert user.profile_data["resume"]["extraction_method"] == "gemini"
    assert "System Design" in user.profile_data["resume"]["skills"]
    assert user.profile_data["target_roles"] == ["Software Engineer", "Amazon", "Google", "Microsoft"]
