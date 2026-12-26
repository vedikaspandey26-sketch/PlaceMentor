import json
from unittest.mock import patch

import chromadb
import pytest
from chromadb.config import Settings as ChromaSettings
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import models
from app.db.database import Base, get_db
from app.main import app
from app.services import company_service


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
        yield session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client, session
    app.dependency_overrides.clear()
    session.close()


@pytest.fixture
def ephemeral_chroma():
    client = chromadb.Client(ChromaSettings(anonymized_telemetry=False))
    collection = client.get_or_create_collection("phase5_test", metadata={"hnsw:space": "cosine"})
    with patch("app.services.company_service.get_company_collection", return_value=collection), \
         patch("app.db.chroma_client.get_company_collection", return_value=collection):
        yield collection


def _seed_user(db) -> models.User:
    company_service.seed_default_companies(db)
    user = models.User(
        email="interview@example.com",
        name="Kabir Nair",
        profile_data={
            "resume": {"skills": ["Python", "SQL", "FastAPI"], "raw_summary": "CS senior."},
            "self_assessment": {"dsa": 5, "systemDesign": 4, "csFundamentals": 6, "communication": 7},
            "target_companies": ["Amazon", "Google"],
        },
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    db.add(
        models.SkillGap(
            user_id=user.id,
            skill="System Design",
            proficiency=40,
            severity="critical",
            reason="Low system design self-assessment.",
        )
    )
    db.add(models.GapAnalysis(user_id=user.id, company_ids=[1, 2], summary="Focus on System Design.", method="gemini"))
    db.commit()
    return user


def test_mock_interview_start_answer_end_lifecycle(client, ephemeral_chroma):
    api_client, db = client
    user = _seed_user(db)

    class FakeModel:
        def __init__(self, model_name, **kwargs):
            self.model_name = model_name

        def generate_content(self, contents, generation_config):
            prompt = contents[0]
            if "scoring a completed" in prompt:
                payload = {
                    "correctness": 8,
                    "communication": 9,
                    "complexity": 7,
                    "edge_cases": 8,
                    "feedback": "Strong structured reasoning on partitioning and caching; remember to quantify write throughput earlier.",
                }
            elif "Transcript so far" in prompt:
                payload = {
                    "evaluation_note": "Clear explanation of consistent hashing and read replicas.",
                    "follow_up": "How would you handle hot keys when a single short URL gets 100k RPS?",
                }
            else:
                assert "System Design" in prompt
                payload = {
                    "topic": "System Design",
                    "question": "Design a distributed URL shortener for Amazon scale. Walk through your API and storage schema.",
                }
            return type("Resp", (), {"text": json.dumps(payload)})()

    with patch("google.generativeai.configure"), \
         patch("app.services.llm_service.is_gemini_configured", return_value=True), \
         patch("app.services.llm_service.get_settings") as mock_settings, \
         patch("google.generativeai.list_models", return_value=[]), \
         patch("google.generativeai.GenerativeModel", FakeModel):
        mock_settings.return_value.gemini_api_key = "AIzaFakeKeyForUnitTest"
        mock_settings.return_value.gemini_model = "gemini-1.5-pro"

        start_resp = api_client.post("/api/interview/start", json={"user_id": user.id, "type": "system_design"})
        assert start_resp.status_code == 200, start_resp.text
        started = start_resp.json()
        assert started["status"] == "in_progress"
        assert started["interview_type"] == "system_design"
        assert len(started["transcript"]) == 1
        assert started["transcript"][0]["role"] == "interviewer"

        ans_resp = api_client.post(
            "/api/interview/answer",
            json={
                "interview_id": started["id"],
                "answer": "I would use a base62 hash with a key-generation service, DynamoDB/PostgreSQL sharded by short code, and Redis for hot reads.",
            },
        )
        assert ans_resp.status_code == 200, ans_resp.text
        answered = ans_resp.json()
        assert len(answered["transcript"]) == 3
        assert answered["transcript"][1]["role"] == "candidate"
        assert answered["transcript"][2]["role"] == "interviewer"
        assert "consistent hashing" in answered["transcript"][2]["evaluation_note"]

        end_resp = api_client.post("/api/interview/end", json={"interview_id": started["id"]})
        assert end_resp.status_code == 200, end_resp.text
        ended = end_resp.json()
        assert ended["status"] == "completed"
        assert ended["scores"] == {
            "correctness": 8,
            "communication": 9,
            "complexity": 7,
            "edge_cases": 8,
        }
        assert "partitioning" in ended["feedback"]

        saved = db.query(models.MockInterview).filter(models.MockInterview.id == started["id"]).first()
        assert saved is not None
        assert saved.status == "completed"
        assert saved.completed_at is not None
        assert saved.scores["correctness"] == 8

        hist = api_client.get(f"/api/interview/{user.id}")
        assert hist.status_code == 200
        assert len(hist.json()) == 1

