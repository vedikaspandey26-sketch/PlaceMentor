"""Mock interview service: gap-grounded questions, follow-ups, and 0-10 rubric scoring."""

import json
import logging
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db import models, schemas
from app.services import gap_service
from app.services.llm_service import GeminiUnavailableError, generate_structured

logger = logging.getLogger(__name__)

InterviewType = Literal["dsa", "system_design", "behavioral"]
MAX_QUESTIONS = 5


class StartQuestionOut(BaseModel):
    topic: str = Field(min_length=2, max_length=120)
    question: str = Field(min_length=10)


class FollowUpOut(BaseModel):
    evaluation_note: str = Field(min_length=5)
    follow_up: str = Field(min_length=10)


class InterviewEvaluationOut(BaseModel):
    correctness: int = Field(ge=0, le=10)
    communication: int = Field(ge=0, le=10)
    complexity: int = Field(ge=0, le=10)
    edge_cases: int = Field(ge=0, le=10)
    feedback: str = Field(min_length=15)


START_SCHEMA: dict[str, Any] = {
    "type": "OBJECT",
    "properties": {
        "topic": {"type": "STRING"},
        "question": {"type": "STRING"},
    },
    "required": ["topic", "question"],
}

FOLLOWUP_SCHEMA: dict[str, Any] = {
    "type": "OBJECT",
    "properties": {
        "evaluation_note": {"type": "STRING"},
        "follow_up": {"type": "STRING"},
    },
    "required": ["evaluation_note", "follow_up"],
}

EVAL_SCHEMA: dict[str, Any] = {
    "type": "OBJECT",
    "properties": {
        "correctness": {"type": "INTEGER"},
        "communication": {"type": "INTEGER"},
        "complexity": {"type": "INTEGER"},
        "edge_cases": {"type": "INTEGER"},
        "feedback": {"type": "STRING"},
    },
    "required": ["correctness", "communication", "complexity", "edge_cases", "feedback"],
}


def _candidate_context(db: Session, user: models.User) -> str:
    gap_resp = gap_service.get_gap_for_user(db, user.id)
    gaps = [g.model_dump() for g in (gap_resp.gaps if gap_resp else [])]
    companies = gap_resp.companies if gap_resp else []
    return (
        f"Candidate: {user.name or 'Candidate'}\n"
        f"Target companies: {', '.join(companies) if companies else 'Software Engineering'}\n"
        f"Top skill gaps: {json.dumps(gaps[:4], ensure_ascii=False)}"
    )


def _fallback_start(interview_type: InterviewType, gaps: list[dict[str, Any]]) -> StartQuestionOut:
    top_skill = gaps[0]["skill"] if gaps else "Core Engineering"
    if interview_type == "system_design":
        return StartQuestionOut(
            topic=f"System Design ({top_skill})",
            question="Design a URL shortener service like bit.ly that handles 100M daily active users. Walk me through your API design, data model, and how you would generate unique short codes at scale.",
        )
    if interview_type == "behavioral":
        return StartQuestionOut(
            topic="Ownership & Conflict Resolution",
            question="Tell me about a time you disagreed with a teammate or stakeholder on a technical approach. How did you handle it, what trade-offs did you weigh, and what was the outcome?",
        )
    return StartQuestionOut(
        topic=f"DSA ({top_skill})",
        question="Given an array of integers nums and an integer target, return indices of the two numbers such that they add up to target. Start with your approach, then analyze time and space complexity and edge cases.",
    )


def _fallback_followup(interview_type: InterviewType, question_index: int) -> FollowUpOut:
    if question_index >= MAX_QUESTIONS:
        return FollowUpOut(
            evaluation_note="Thank you for walking through your reasoning.",
            follow_up="We've covered the core areas for this round. Do you have any final edge cases or trade-offs you'd like to add before ending the interview?",
        )
    if interview_type == "system_design":
        prompts = [
            "How would you handle hot keys or sudden traffic spikes on a single popular short URL?",
            "What database partitioning/sharding strategy would you choose, and what are the trade-offs?",
            "How would you add analytics (click counts) without slowing down the redirect path?",
            "How would you ensure high availability and low latency across multiple geographic regions?",
        ]
        return FollowUpOut(
            evaluation_note="Good breakdown of the core components.",
            follow_up=prompts[(question_index - 2) % len(prompts)],
        )
    if interview_type == "behavioral":
        prompts = [
            "What specific data or evidence did you use to support your point of view?",
            "Looking back, what would you do differently if you faced that situation again?",
            "How did you ensure alignment with the rest of the team after the decision was made?",
            "What was the measurable impact of your final decision?",
        ]
        return FollowUpOut(
            evaluation_note="Thanks for sharing that concrete example.",
            follow_up=prompts[(question_index - 2) % len(prompts)],
        )
    prompts = [
        "Can you optimize the space or time complexity further? What if the input array is already sorted?",
        "How does your solution behave with duplicate values, negative numbers, or an empty input?",
        "If the dataset doesn't fit in memory, how would you adapt your approach?",
        "Walk me through a quick dry run of your algorithm on a tricky edge case.",
    ]
    return FollowUpOut(
        evaluation_note="Solid initial approach.",
        follow_up=prompts[(question_index - 2) % len(prompts)],
    )


def _fallback_evaluation(transcript: list[dict[str, Any]]) -> InterviewEvaluationOut:
    candidate_turns = [t for t in transcript if t.get("role") == "candidate"]
    avg_len = (
        sum(len(str(t.get("content", "")).split()) for t in candidate_turns) / len(candidate_turns)
        if candidate_turns
        else 0
    )
    base = 5 if avg_len < 12 else 7 if avg_len < 35 else 8
    return InterviewEvaluationOut(
        correctness=base,
        communication=min(10, base + 1),
        complexity=max(4, base - 1),
        edge_cases=max(4, base - 1),
        feedback=(
            f"Completed {len(candidate_turns)} response(s). Your explanations were clear; "
            "to score higher, explicitly state time/space complexity upfront and proactively test boundary cases."
        ),
    )


def start_interview(db: Session, user_id: int, interview_type: InterviewType) -> models.MockInterview:
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise ValueError(f"User {user_id} not found")

    gap_resp = gap_service.get_gap_for_user(db, user_id)
    gaps = [g.model_dump() for g in (gap_resp.gaps if gap_resp else [])]
    context = _candidate_context(db, user)

    prompt = (
        f"You are a senior technical interviewer conducting a {interview_type.replace('_', ' ')} mock interview.\n"
        f"Pick one strong opening question tailored to the candidate's weakest relevant skill gaps and target companies.\n\n"
        f"{context}"
    )
    try:
        out = generate_structured(
            prompt=prompt,
            response_schema=START_SCHEMA,
            response_model=StartQuestionOut,
            temperature=0.35,
        )
    except GeminiUnavailableError as e:
        logger.warning("Gemini interview start unavailable for user %s: %s", user_id, e)
        out = _fallback_start(interview_type, gaps)

    transcript = [
        {
            "role": "interviewer",
            "content": out.question.strip(),
            "topic": out.topic.strip(),
            "question_index": 1,
        }
    ]
    interview = models.MockInterview(
        user_id=user_id,
        interview_type=interview_type,
        status="in_progress",
        transcript=transcript,
        scores=None,
        feedback="",
    )
    db.add(interview)
    db.commit()
    db.refresh(interview)
    return interview


def submit_answer(db: Session, interview_id: int, answer: str) -> models.MockInterview:
    interview = db.query(models.MockInterview).filter(models.MockInterview.id == interview_id).first()
    if not interview:
        raise ValueError(f"Interview {interview_id} not found")
    if interview.status != "in_progress":
        raise ValueError("Interview is already completed")

    transcript = list(interview.transcript or [])
    transcript.append({"role": "candidate", "content": answer.strip()})

    interviewer_turns = [t for t in transcript if t.get("role") == "interviewer"]
    next_index = len(interviewer_turns) + 1

    prompt = (
        f"You are conducting a {interview.interview_type.replace('_', ' ')} mock interview.\n"
        f"Transcript so far:\n{json.dumps(transcript, ensure_ascii=False, indent=2)}\n\n"
        f"Evaluate the candidate's latest answer in 1-2 concise sentences (evaluation_note) and ask a targeted "
        f"follow-up question (follow_up) probing depth, trade-offs, complexity, or edge cases. "
        f"This is question {min(next_index, MAX_QUESTIONS)} of {MAX_QUESTIONS}."
    )
    try:
        out = generate_structured(
            prompt=prompt,
            response_schema=FOLLOWUP_SCHEMA,
            response_model=FollowUpOut,
            temperature=0.3,
        )
    except GeminiUnavailableError as e:
        logger.warning("Gemini interview follow-up unavailable for interview %s: %s", interview_id, e)
        out = _fallback_followup(interview.interview_type, next_index)

    transcript.append(
        {
            "role": "interviewer",
            "content": out.follow_up.strip(),
            "evaluation_note": out.evaluation_note.strip(),
            "question_index": next_index,
        }
    )
    interview.transcript = transcript
    db.add(interview)
    db.commit()
    db.refresh(interview)
    return interview


def end_interview(db: Session, interview_id: int) -> models.MockInterview:
    interview = db.query(models.MockInterview).filter(models.MockInterview.id == interview_id).first()
    if not interview:
        raise ValueError(f"Interview {interview_id} not found")

    if interview.status == "completed" and interview.scores:
        return interview

    transcript = list(interview.transcript or [])
    prompt = (
        f"You are a senior interviewer scoring a completed {interview.interview_type.replace('_', ' ')} mock interview.\n"
        f"Score the candidate 0-10 on correctness, communication, complexity, and edge_cases based ONLY on the transcript.\n"
        f"Provide a 2-3 sentence narrative feedback summarizing strengths and concrete improvements.\n\n"
        f"Transcript:\n{json.dumps(transcript, ensure_ascii=False, indent=2)}"
    )
    try:
        evaluation = generate_structured(
            prompt=prompt,
            response_schema=EVAL_SCHEMA,
            response_model=InterviewEvaluationOut,
            temperature=0.2,
        )
    except GeminiUnavailableError as e:
        logger.warning("Gemini interview evaluation unavailable for interview %s: %s", interview_id, e)
        evaluation = _fallback_evaluation(transcript)

    interview.status = "completed"
    interview.scores = {
        "correctness": evaluation.correctness,
        "communication": evaluation.communication,
        "complexity": evaluation.complexity,
        "edge_cases": evaluation.edge_cases,
    }
    interview.feedback = evaluation.feedback.strip()
    interview.completed_at = datetime.utcnow()
    db.add(interview)
    db.commit()
    db.refresh(interview)
    return interview


def list_interviews(db: Session, user_id: int) -> list[models.MockInterview]:
    return (
        db.query(models.MockInterview)
        .filter(models.MockInterview.user_id == user_id)
        .order_by(models.MockInterview.created_at.desc(), models.MockInterview.id.desc())
        .limit(10)
        .all()
    )

