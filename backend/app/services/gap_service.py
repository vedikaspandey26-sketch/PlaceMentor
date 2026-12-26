"""Compare a candidate profile to company requirements and persist computed skill gaps."""

import json
import logging
from typing import Any, Literal

from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db import models, schemas
from app.services import company_service
from app.services.llm_service import GeminiUnavailableError, generate_structured

logger = logging.getLogger(__name__)

Severity = Literal["critical", "moderate", "strong"]
SEVERITY_ORDER = {"critical": 0, "moderate": 1, "strong": 2}


class GapSkillOut(BaseModel):
    skill: str = Field(min_length=1)
    proficiency: int = Field(ge=0, le=100)
    severity: Severity
    reason: str = Field(min_length=1)


class GapAnalysisResult(BaseModel):
    gaps: list[GapSkillOut] = Field(min_length=1)
    summary: str = Field(min_length=1)


GAP_JSON_SCHEMA: dict[str, Any] = {
    "type": "OBJECT",
    "properties": {
        "gaps": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "skill": {"type": "STRING"},
                    "proficiency": {"type": "INTEGER"},
                    "severity": {"type": "STRING", "enum": ["critical", "moderate", "strong"]},
                    "reason": {"type": "STRING"},
                },
                "required": ["skill", "proficiency", "severity", "reason"],
            },
        },
        "summary": {"type": "STRING"},
    },
    "required": ["gaps", "summary"],
}

GAP_PROMPT = """You are a precise campus placement skill-gap analyst.
Compare the candidate's evidence to the target companies' job descriptions, required skills, and interview patterns.

Rules:
- Return 6 to 8 distinct skill areas that matter for these companies, covering both technical and behavioral/interview readiness.
- proficiency is an integer 0-100 estimating the candidate's current readiness against the company bar, grounded ONLY in the evidence provided. Do not invent experience or skills.
- severity MUST follow this rubric: critical when proficiency < 55, moderate when 55 <= proficiency <= 79, strong when proficiency >= 80.
- reason is 1-2 concrete sentences citing specific resume skills, coding stats, self-assessment values, or missing company requirements.
- summary is a 2-3 sentence AI-generated explanation of the overall readiness, the top 2-3 highest-impact gaps, and immediate focus areas.
- Use only the severity values critical, moderate, strong.
"""


def _severity_for(proficiency: int) -> Severity:
    if proficiency < 55:
        return "critical"
    if proficiency < 80:
        return "moderate"
    return "strong"


def _target_company_names(profile: dict[str, Any]) -> list[str]:
    names: list[str] = []
    seen: set[str] = set()
    for key in ("target_companies", "target_roles"):
        raw = profile.get(key) or []
        if isinstance(raw, str):
            raw = [raw]
        for item in raw:
            val = str(item).strip()
            low = val.lower()
            if val and low not in seen:
                seen.add(low)
                names.append(val)
    return names


def _profile_evidence(user: models.User) -> str:
    profile = user.profile_data or {}
    lines: list[str] = [f"Candidate: {user.name or 'Unnamed candidate'}"]
    if profile.get("target_roles"):
        lines.append(f"Target roles: {', '.join(map(str, profile['target_roles']))}")
    if profile.get("target_companies"):
        lines.append(f"Target companies: {', '.join(map(str, profile['target_companies']))}")

    resume = profile.get("resume") or {}
    if resume.get("raw_summary"):
        lines.append(f"Resume summary: {resume['raw_summary']}")
    if resume.get("skills"):
        lines.append(f"Resume skills ({len(resume['skills'])}): {', '.join(map(str, resume['skills']))}")
    if resume.get("education"):
        lines.append(f"Education: {json.dumps(resume['education'], ensure_ascii=False)[:600]}")
    if resume.get("projects"):
        lines.append(f"Projects: {json.dumps(resume['projects'], ensure_ascii=False)[:900]}")
    if resume.get("experience"):
        lines.append(f"Experience: {json.dumps(resume['experience'], ensure_ascii=False)[:700]}")

    assessment = profile.get("self_assessment") or {}
    if assessment:
        lines.append("Self-assessment (0-10): " + ", ".join(f"{k}={v}" for k, v in assessment.items()))

    github = profile.get("github") or {}
    if github.get("available"):
        lines.append(
            f"GitHub: {github.get('public_repos', 0)} repos, {github.get('total_stars', 0)} stars, "
            f"{github.get('commits_last_90_days', 0)} commits in 90d, "
            f"languages: {', '.join(github.get('top_languages', []))}"
        )
    leetcode = profile.get("leetcode") or {}
    if leetcode.get("available"):
        lines.append(
            f"LeetCode: {leetcode.get('total_solved', 0)} solved "
            f"({leetcode.get('easy_solved', 0)}E/{leetcode.get('medium_solved', 0)}M/{leetcode.get('hard_solved', 0)}H)"
        )
    codeforces = profile.get("codeforces") or {}
    if codeforces.get("available"):
        lines.append(
            f"Codeforces: rating={codeforces.get('rating')}, problems_solved={codeforces.get('problems_solved', 0)}, "
            f"tags: {', '.join(codeforces.get('top_tags', []))}"
        )
    return "\n".join(lines)


def _company_evidence(companies: list[models.Company], chunks: list[str]) -> str:
    blocks: list[str] = []
    for company in companies:
        blocks.append(
            f"\n### {company.name} — {company.role}\n"
            f"Job description: {company.description}\n"
            f"Requirements: {json.dumps(company.requirements or {}, ensure_ascii=False)}\n"
            f"Interview pattern: {json.dumps(company.interview_pattern or {}, ensure_ascii=False)}"
        )
    if chunks:
        unique_chunks = list(dict.fromkeys(chunks))[:10]
        blocks.append("\n### Retrieved ChromaDB JD & interview excerpts\n" + "\n".join(f"- {c}" for c in unique_chunks))
    return "\n".join(blocks)


def _normalize(result: GapAnalysisResult) -> GapAnalysisResult:
    seen: set[str] = set()
    normalized: list[GapSkillOut] = []
    for item in result.gaps:
        key = item.skill.strip().lower()
        if not key or key in seen:
            continue
        seen.add(key)
        proficiency = max(0, min(100, int(item.proficiency)))
        normalized.append(
            GapSkillOut(
                skill=item.skill.strip(),
                proficiency=proficiency,
                severity=_severity_for(proficiency),
                reason=item.reason.strip(),
            )
        )
    normalized.sort(key=lambda g: (SEVERITY_ORDER[g.severity], g.proficiency))
    return GapAnalysisResult(gaps=normalized, summary=result.summary.strip())


def _fallback_analysis(user: models.User, companies: list[models.Company]) -> GapAnalysisResult:
    """Deterministic local estimate used only if Gemini is unavailable."""
    profile = user.profile_data or {}
    assessment = profile.get("self_assessment") or {}
    resume_skills = " ".join(map(str.lower, (profile.get("resume") or {}).get("skills") or []))
    leetcode = profile.get("leetcode") or {}
    github = profile.get("github") or {}
    required_text = " ".join(
        str(s).lower()
        for c in companies
        for s in (c.requirements or {}).get("core_skills", [])
    )

    def score(base: int, keywords: list[str], bonus: int = 0) -> int:
        hits = sum(1 for kw in keywords if kw in resume_skills or kw in required_text)
        return max(0, min(100, base + min(18, hits * 4) + bonus))

    dsa_bonus = 12 if leetcode.get("total_solved", 0) > 200 else 0
    areas = [
        ("Data Structures & Algorithms", score(int(assessment.get("dsa", 45)), ["data structures", "algorithms", "dynamic programming"], dsa_bonus)),
        ("System Design", score(int(assessment.get("systemDesign", 30)), ["system design", "distributed", "scalab"])),
        ("CS Fundamentals", score(int(assessment.get("csFundamentals", 45)), ["operating systems", "dbms", "networking", "cs fundamentals"])),
        ("Projects & Communication", score(int(assessment.get("communication", 55)), ["project", "rest", "api"], 6 if github.get("public_repos", 0) > 5 else 0)),
        ("Full-Stack & Languages", score(45, ["react", "next.js", "python", "java", "typescript", "node.js", "fastapi"])),
        ("Databases & Cloud", score(35, ["sql", "postgresql", "aws", "docker", "cloud"])),
    ]
    gaps = [
        GapSkillOut(
            skill=name,
            proficiency=prof,
            severity=_severity_for(prof),
            reason=f"Estimated from your self-assessment, resume skills, and {' + '.join(c.name for c in companies)} requirements.",
        )
        for name, prof in areas
    ]
    top = sorted(gaps, key=lambda g: g.proficiency)[:2]
    return GapAnalysisResult(
        gaps=gaps,
        summary=(
            "Local estimate (Gemini unavailable): against "
            f"{', '.join(c.name for c in companies)}, your strongest priorities are "
            + " and ".join(f"{g.skill} ({g.proficiency}%)" for g in top)
            + ". Re-run analysis when Gemini is configured for an AI-generated explanation."
        ),
    )


def _build_response(db: Session, user_id: int) -> schemas.GapResponse:
    gaps = db.query(models.SkillGap).filter(models.SkillGap.user_id == user_id).all()
    items = sorted(
        [schemas.GapItem(skill=g.skill, proficiency=g.proficiency, severity=g.severity, reason=g.reason) for g in gaps],
        key=lambda item: (SEVERITY_ORDER.get(item.severity, 1), item.proficiency),
    )
    analysis = (
        db.query(models.GapAnalysis)
        .filter(models.GapAnalysis.user_id == user_id)
        .order_by(models.GapAnalysis.id.desc())
        .first()
    )
    if not items:
        return schemas.GapResponse(
            user_id=user_id,
            gaps=[],
            overall_readiness=0,
            summary=analysis.summary if analysis else "Complete onboarding with a resume and target companies to generate your personalized skill-gap analysis.",
            companies=[],
            method=analysis.method if analysis else "gemini",
        )

    company_names: list[str] = []
    if analysis and analysis.company_ids:
        matched = db.query(models.Company).filter(models.Company.id.in_(analysis.company_ids)).all()
        by_id = {c.id: c.name for c in matched}
        company_names = [by_id[i] for i in analysis.company_ids if i in by_id]
    elif items and gaps and gaps[0].company_id:
        c = db.query(models.Company).filter(models.Company.id == gaps[0].company_id).first()
        company_names = [c.name] if c else []

    return schemas.GapResponse(
        user_id=user_id,
        gaps=items,
        overall_readiness=int(sum(g.proficiency for g in items) / len(items)),
        summary=analysis.summary if analysis else "Personalized skill-gap analysis based on your profile and target companies.",
        companies=company_names,
        method=analysis.method if analysis else "gemini",
    )


def compute_gap(
    db: Session,
    user_id: int,
    company_ids: list[int] | None = None,
) -> schemas.GapResponse:
    """Retrieve company requirements, compare to the profile via Gemini, and persist SkillGap rows."""
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise ValueError(f"User {user_id} not found")

    profile = user.profile_data or {}
    companies = company_service.resolve_companies(
        db,
        company_ids=company_ids,
        company_names=_target_company_names(profile),
    )
    if not companies:
        if company_ids:
            raise ValueError("No matching companies found for the provided company_ids")
        return _build_response(db, user_id)

    chunks = company_service.retrieve_company_chunks(companies)
    prompt = (
        GAP_PROMPT
        + "\n\nCANDIDATE PROFILE EVIDENCE\n"
        + _profile_evidence(user)
        + "\n\nTARGET COMPANY REQUIREMENTS & INTERVIEW PATTERNS\n"
        + _company_evidence(companies, chunks)
    )

    method = "gemini"
    try:
        result = generate_structured(
            prompt=prompt,
            response_schema=GAP_JSON_SCHEMA,
            response_model=GapAnalysisResult,
            temperature=0.2,
        )
        analysis = _normalize(result)
    except GeminiUnavailableError as e:
        logger.warning("Gemini gap analysis unavailable for user %s: %s", user_id, e)
        analysis = _fallback_analysis(user, companies)
        method = "heuristic"

    # Replace previous computed gaps for this user so re-analysis stays consistent.
    db.query(models.SkillGap).filter(models.SkillGap.user_id == user_id).delete(synchronize_session=False)
    db.query(models.GapAnalysis).filter(models.GapAnalysis.user_id == user_id).delete(synchronize_session=False)

    primary_company_id = companies[0].id if len(companies) == 1 else None
    for skill in analysis.gaps:
        db.add(
            models.SkillGap(
                user_id=user_id,
                company_id=primary_company_id,
                skill=skill.skill,
                proficiency=skill.proficiency,
                severity=skill.severity,
                reason=skill.reason,
            )
        )
    db.add(
        models.GapAnalysis(
            user_id=user_id,
            company_ids=[c.id for c in companies],
            summary=analysis.summary,
            method=method,
        )
    )
    db.commit()
    logger.info("Computed %s gap items for user %s against %s (%s)", len(analysis.gaps), user_id, [c.name for c in companies], method)
    return _build_response(db, user_id)


def get_gap_for_user(db: Session, user_id: int) -> schemas.GapResponse | None:
    """Return persisted computed gaps, computing them on demand when profile + targets exist."""
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        return None

    existing = db.query(models.SkillGap).filter(models.SkillGap.user_id == user_id).count()
    if existing:
        return _build_response(db, user_id)

    profile = user.profile_data or {}
    has_profile_signals = any(
        profile.get(k)
        for k in ("resume", "self_assessment", "target_companies", "target_roles", "github", "leetcode", "codeforces")
    )
    if has_profile_signals:
        return compute_gap(db, user_id)
    return _build_response(db, user_id)
