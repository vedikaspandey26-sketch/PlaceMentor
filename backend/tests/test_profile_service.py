import asyncio
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import models, schemas
from app.db.database import Base
from app.services import profile_service
from app.services.llm_service import GeminiUnavailableError

SAMPLE_PDF = Path("/tmp/pm_sample_resume.pdf")
if not SAMPLE_PDF.exists():
    script = Path(__file__).resolve().parents[2] / "scripts" / "make_sample_resume.py"
    subprocess.run([sys.executable, str(script), str(SAMPLE_PDF)], check=True)


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine)()
    yield session
    session.close()


def test_gemini_primary_path_on_real_pdf():
    """Verify real Gemini code path (PDF inline_data + JSON schema + Pydantic) is used, not fallback."""
    content = SAMPLE_PDF.read_bytes()
    assert content.startswith(b"%PDF-")

    fake_payload = {
        "skills": ["Python", "Java", "Data Structures", "System Design", "React", "SQL"],
        "education": [{"degree": "B.Tech Computer Science", "institution": "IIT Delhi", "year": "2026"}],
        "projects": [{"name": "PlacementTrack", "technologies": ["Next.js", "FastAPI"]}],
        "experience": [{"role": "Software Engineering Intern", "company": "Atlassian"}],
        "raw_summary": "Final-year CS student with full-stack and backend internship experience.",
    }
    captured = {}

    class FakeModel:
        def __init__(self, model_name, **kwargs):
            captured["model_name"] = model_name

        def generate_content(self, contents, generation_config):
            captured["contents"] = contents
            captured["generation_config"] = generation_config
            res = type("Resp", (), {"text": __import__("json").dumps(fake_payload)})()
            return res

    with patch("google.generativeai.configure"), \
         patch("app.services.llm_service.is_gemini_configured", return_value=True), \
         patch("app.services.llm_service.get_settings") as mock_settings, \
         patch("google.generativeai.list_models", return_value=[]), \
         patch("google.generativeai.GenerativeModel", FakeModel):
        mock_settings.return_value.gemini_api_key = "AIzaFakeKeyForUnitTest"
        mock_settings.return_value.gemini_model = "gemini-1.5-pro"
        result = asyncio.run(profile_service.parse_resume("ananya_resume.pdf", content))

    assert result.extraction_method == "gemini"
    assert result.warning == ""
    assert "Python" in result.skills and "System Design" in result.skills
    assert len(result.education) == 1 and result.education[0]["institution"] == "IIT Delhi"
    assert captured["generation_config"]["response_mime_type"] == "application/json"
    assert captured["generation_config"]["response_schema"]["required"] == [
        "skills", "education", "projects", "experience", "raw_summary"
    ]
    inline = captured["contents"][1]["inline_data"]
    assert inline["mime_type"] == "application/pdf"
    assert inline["data"] == content
    assert "extract structured information" in captured["contents"][0]


def test_gemini_invalid_json_raises_structured_error():
    class BadModel:
        def __init__(self, *args, **kwargs):
            pass

        def generate_content(self, contents, generation_config):
            return type("Resp", (), {"text": '{"skills": "not-a-list"}'})()

    with patch("google.generativeai.configure"), \
         patch("app.services.llm_service.is_gemini_configured", return_value=True), \
         patch("app.services.llm_service.get_settings") as mock_settings, \
         patch("google.generativeai.list_models", return_value=[]), \
         patch("google.generativeai.GenerativeModel", BadModel):
        mock_settings.return_value.gemini_api_key = "AIzaFakeKeyForUnitTest"
        mock_settings.return_value.gemini_model = "gemini-1.5-pro"
        with pytest.raises(GeminiUnavailableError):
            asyncio.run(profile_service._gemini_resume_extract("resume.txt", b"", "Python, SQL"))


def test_fallback_only_on_gemini_failure():
    content = SAMPLE_PDF.read_bytes()
    with patch(
        "app.services.profile_service._gemini_resume_extract",
        side_effect=GeminiUnavailableError("GEMINI_API_KEY is missing or is still a placeholder"),
    ):
        result = asyncio.run(profile_service.parse_resume("ananya_resume.pdf", content))
    assert result.extraction_method == "fallback_heuristic"
    assert "Gemini" in result.warning
    assert "Python" in result.skills
    assert "Data Structures" in result.skills


def test_merge_profile_persists(db_session):
    user = models.User(name="Ananya", email="ananya@example.com", hashed_password="x")
    db_session.add(user)
    db_session.commit()

    payload = schemas.ProfileMerge(
        user_id=user.id,
        github_handle="ananya-dev",
        leetcode_handle="ananya_lc",
        codeforces_handle="ananya_cf",
        resume=schemas.ResumeExtract(skills=["Python", "SQL"], raw_summary="CS student"),
        self_assessment={"dsa": 65},
        target_roles=["Software Engineer"],
    )
    saved = profile_service.merge_profile(db_session, payload)
    assert saved is not None
    assert saved.github_handle == "ananya-dev"
    assert saved.profile_data["resume"]["skills"] == ["Python", "SQL"]
    assert saved.profile_data["self_assessment"] == {"dsa": 65}

    db_session.expire_all()
    reloaded = db_session.query(models.User).filter(models.User.id == user.id).first()
    assert reloaded.leetcode_handle == "ananya_lc"
    assert reloaded.codeforces_handle == "ananya_cf"
    assert reloaded.profile_data["resume"]["raw_summary"] == "CS student"
