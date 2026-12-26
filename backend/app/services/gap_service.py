import logging
from sqlalchemy.orm import Session
from app.db import models, schemas

logger = logging.getLogger(__name__)


DEFAULT_GAPS = [
    schemas.GapItem(skill="Data Structures & Algorithms", proficiency=62, severity="moderate", reason="Consistent practice needed for medium/hard interview problems."),
    schemas.GapItem(skill="System Design", proficiency=38, severity="critical", reason="Limited exposure to scalable architecture and trade-off discussions."),
    schemas.GapItem(skill="CS Fundamentals", proficiency=55, severity="moderate", reason="OS/DBMS/CN concepts need revision for technical rounds."),
    schemas.GapItem(skill="Projects & Communication", proficiency=72, severity="strong", reason="Good project base; refine storytelling and impact metrics."),
]


def get_gap_for_user(db: Session, user_id: int) -> schemas.GapResponse | None:
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        return None
    gaps = db.query(models.SkillGap).filter(models.SkillGap.user_id == user_id).all()
    if not gaps:
        # Return a helpful default so dashboard works before full analysis (Phase 3 will compute real gaps).
        items = DEFAULT_GAPS
        overall = int(sum(g.proficiency for g in items) / len(items))
        return schemas.GapResponse(
            user_id=user_id,
            gaps=items,
            overall_readiness=overall,
            summary="Initial baseline estimate. Complete profile and company selection to generate a personalized skill-gap analysis.",
        )
    items = [
        schemas.GapItem(skill=g.skill, proficiency=g.proficiency, severity=g.severity, reason=g.reason)
        for g in gaps
    ]
    overall = int(sum(g.proficiency for g in items) / max(len(items), 1))
    return schemas.GapResponse(
        user_id=user_id,
        gaps=items,
        overall_readiness=overall,
        summary="Personalized skill-gap analysis based on your profile and selected companies.",
    )
