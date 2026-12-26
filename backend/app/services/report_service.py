"""Weekly placement report generation and aggregation service."""

import json
import logging
from datetime import date
from typing import Any

from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db import models
from app.services import plan_service
from app.services.llm_service import GeminiUnavailableError, generate_structured

logger = logging.getLogger(__name__)


class WeeklyNarrativeOut(BaseModel):
    skills_improved: list[str] = Field(default_factory=list)
    remaining_gaps: list[str] = Field(default_factory=list)
    narrative: str = Field(min_length=15)


REPORT_SCHEMA: dict[str, Any] = {
    "type": "OBJECT",
    "properties": {
        "skills_improved": {"type": "ARRAY", "items": {"type": "STRING"}},
        "remaining_gaps": {"type": "ARRAY", "items": {"type": "STRING"}},
        "narrative": {"type": "STRING"},
    },
    "required": ["skills_improved", "remaining_gaps", "narrative"],
}


def get_latest_report(db: Session, user_id: int) -> models.WeeklyReport | None:
    return (
        db.query(models.WeeklyReport)
        .filter(models.WeeklyReport.user_id == user_id)
        .order_by(models.WeeklyReport.created_at.desc(), models.WeeklyReport.id.desc())
        .first()
    )


def generate_weekly_report(db: Session, user_id: int) -> models.WeeklyReport:
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise ValueError(f"User {user_id} not found")

    plan = plan_service.get_plan_for_user(db, user_id)
    tasks_completed = 0
    tasks_total = 0
    completion_pct = 0.0
    completed_titles: list[str] = []
    if plan:
        tasks = db.query(models.Task).filter(models.Task.plan_id == plan.id).all()
        tasks_total = len(tasks)
        completed_tasks = [t for t in tasks if t.is_done]
        tasks_completed = len(completed_tasks)
        completed_titles = [t.title for t in completed_tasks]
        completion_pct = round((tasks_completed / tasks_total) * 100.0, 1) if tasks_total else 0.0

    gaps = (
        db.query(models.SkillGap)
        .filter(models.SkillGap.user_id == user_id)
        .order_by(models.SkillGap.proficiency.asc())
        .all()
    )
    strong_or_mod = [g.skill for g in gaps if g.proficiency >= 65][:4]
    weak_gaps = [g.skill for g in gaps if g.proficiency < 65][:4]

    interviews = (
        db.query(models.MockInterview)
        .filter(models.MockInterview.user_id == user_id, models.MockInterview.status == "completed")
        .order_by(models.MockInterview.created_at.asc())
        .all()
    )
    interview_trend: list[dict[str, Any]] = []
    for iv in interviews:
        scores = iv.scores or {}
        vals = [float(v) for v in scores.values() if isinstance(v, (int, float))]
        avg = round(sum(vals) / len(vals), 1) if vals else 0.0
        interview_trend.append(
            {
                "id": iv.id,
                "type": iv.interview_type,
                "avg_score": avg,
                "scores": scores,
                "completed_at": iv.completed_at.isoformat() if iv.completed_at else None,
            }
        )

    prompt = (
        "You are PlaceMentor's weekly progress analyst.\n"
        "Summarize the candidate's weekly placement progress in 3-4 concise, encouraging, concrete sentences.\n"
        "List 2-4 skills_improved and 2-4 remaining_gaps grounded ONLY in the data below.\n\n"
        f"Candidate: {user.name or 'Candidate'}\n"
        f"Plan completion: {completion_pct}% ({tasks_completed}/{tasks_total} tasks)\n"
        f"Completed tasks: {json.dumps(completed_titles[:10], ensure_ascii=False)}\n"
        f"Skill gaps: {json.dumps([{'skill': g.skill, 'proficiency': g.proficiency, 'severity': g.severity} for g in gaps], ensure_ascii=False)}\n"
        f"Mock interview trend: {json.dumps(interview_trend, ensure_ascii=False)}"
    )

    try:
        ai_out = generate_structured(
            prompt=prompt,
            response_schema=REPORT_SCHEMA,
            response_model=WeeklyNarrativeOut,
            temperature=0.25,
        )
        skills_improved = ai_out.skills_improved[:5]
        remaining_gaps = ai_out.remaining_gaps[:5]
        narrative = ai_out.narrative.strip()
    except GeminiUnavailableError as e:
        logger.warning("Gemini weekly report unavailable for user %s: %s", user_id, e)
        skills_improved = strong_or_mod or ([completed_titles[0]] if completed_titles else ["Foundational Practice"])
        remaining_gaps = weak_gaps or ["System Design", "Advanced DSA"]
        iv_note = (
            f" Across {len(interview_trend)} mock interview(s), your latest average is {interview_trend[-1]['avg_score']}/10."
            if interview_trend
            else ""
        )
        narrative = (
            f"You completed {tasks_completed} of {tasks_total} tasks ({completion_pct:.0f}%) this week.{iv_note} "
            f"Keep prioritizing {', '.join(remaining_gaps[:2])} in your upcoming study blocks."
        )

    report = models.WeeklyReport(
        user_id=user_id,
        week_start=plan.week_start if plan else date.today(),
        completion_pct=completion_pct,
        tasks_completed=tasks_completed,
        tasks_total=tasks_total,
        skills_improved=skills_improved,
        remaining_gaps=remaining_gaps,
        interview_trend=interview_trend,
        narrative=narrative,
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report

