import io
import logging
import re
from typing import Any
from sqlalchemy.orm import Session
from app.db import models, schemas
from app.services.llm_service import GeminiUnavailableError, generate_structured

logger = logging.getLogger(__name__)

EDUCATION_SCHEMA: dict[str, Any] = {
    "type": "OBJECT",
    "properties": {
        "degree": {"type": "STRING"},
        "institution": {"type": "STRING"},
        "year": {"type": "STRING"},
        "score": {"type": "STRING"},
    },
}

PROJECT_SCHEMA: dict[str, Any] = {
    "type": "OBJECT",
    "properties": {
        "name": {"type": "STRING"},
        "description": {"type": "STRING"},
        "technologies": {"type": "ARRAY", "items": {"type": "STRING"}},
    },
}

EXPERIENCE_SCHEMA: dict[str, Any] = {
    "type": "OBJECT",
    "properties": {
        "role": {"type": "STRING"},
        "company": {"type": "STRING"},
        "duration": {"type": "STRING"},
        "details": {"type": "STRING"},
    },
}

RESUME_JSON_SCHEMA: dict[str, Any] = {
    "type": "OBJECT",
    "properties": {
        "skills": {"type": "ARRAY", "items": {"type": "STRING"}},
        "education": {"type": "ARRAY", "items": EDUCATION_SCHEMA},
        "projects": {"type": "ARRAY", "items": PROJECT_SCHEMA},
        "experience": {"type": "ARRAY", "items": EXPERIENCE_SCHEMA},
        "raw_summary": {"type": "STRING"},
    },
    "required": ["skills", "education", "projects", "experience", "raw_summary"],
}

RESUME_PROMPT = (
    "Analyze this resume and extract structured information for a campus placement profile. "
    "Populate every field with concrete details found in the resume; never use empty objects or ellipses. "
    "skills: concise list of technical and soft skills (no duplicates). "
    "education: degree, institution, year, and score/CGPA. "
    "projects: name, short description, and technologies. "
    "experience: role, company, duration, and key details/impact. "
    "raw_summary: a 2-3 sentence professional summary of the candidate. "
    "Only report information supported by the resume."
)

COMMON_SKILLS = [
    "Python", "Java", "C++", "JavaScript", "TypeScript", "React", "Next.js",
    "Node.js", "SQL", "PostgreSQL", "MongoDB", "Git", "Docker", "AWS",
    "Data Structures", "Algorithms", "Machine Learning", "FastAPI", "Django",
    "HTML", "CSS", "Linux", "REST", "GraphQL",
]


def extract_document_text(filename: str, content: bytes) -> str:
    """Extract readable text from PDF, DOCX, or plain text files."""
    ext = filename.lower().rsplit(".", 1)[-1]
    try:
        if ext == "pdf":
            from pypdf import PdfReader

            reader = PdfReader(io.BytesIO(content))
            return "\n".join((page.extract_text() or "") for page in reader.pages).strip()
        if ext in ("docx", "doc"):
            from docx import Document

            doc = Document(io.BytesIO(content))
            return "\n".join(p.text for p in doc.paragraphs).strip()
        return content.decode("utf-8", errors="ignore").strip()
    except Exception as e:
        logger.warning("Text extraction failed for %s: %s", filename, e)
        return ""


def _gemini_resume_extract(filename: str, content: bytes, text: str) -> schemas.ResumeExtract:
    ext = filename.lower().rsplit(".", 1)[-1]
    if ext == "pdf" and content:
        # Native PDF document input to Gemini Vision (primary path)
        parts = [{"inline_data": {"mime_type": "application/pdf", "data": content}}]
    elif text:
        parts = [{"text": f"Resume filename: {filename}\n\nResume text:\n{text[:24000]}"}]
    else:
        raise GeminiUnavailableError("No readable resume content available for Gemini")

    result = generate_structured(
        prompt=RESUME_PROMPT,
        response_schema=RESUME_JSON_SCHEMA,
        response_model=schemas.ResumeExtract,
        parts=parts,
    )
    result.extraction_method = "gemini"
    result.warning = ""
    logger.info("Gemini extracted %d skills from %s", len(result.skills), filename)
    return result


def _heuristic_resume_extract(text: str, reason: str) -> schemas.ResumeExtract:
    found = [s for s in COMMON_SKILLS if s.lower() in text.lower()]
    if not found:
        found = ["Communication", "Problem Solving"]
    logger.warning("Resume fallback used: %s", reason)
    return schemas.ResumeExtract(
        skills=sorted(list(dict.fromkeys(found))),
        raw_summary=(text[:800] + "...") if len(text) > 800 else text,
        extraction_method="fallback_heuristic",
        warning=f"Gemini extraction unavailable: {reason}",
    )


async def parse_resume(filename: str, content: bytes) -> schemas.ResumeExtract:
    """Primary: Gemini structured extraction. Fallback: heuristic only on Gemini failure."""
    text = extract_document_text(filename, content)
    try:
        return _gemini_resume_extract(filename, content, text)
    except GeminiUnavailableError as e:
        return _heuristic_resume_extract(text, str(e))


async def fetch_github_profile(username: str) -> schemas.GitHubProfile:
    import httpx

    base = "https://api.github.com"
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "PlaceMentor"}
    async with httpx.AsyncClient(timeout=15.0, headers=headers) as client:
        try:
            user_resp = await client.get(f"{base}/users/{username}")
            if user_resp.status_code == 404:
                return schemas.GitHubProfile(username=username, available=False, message="GitHub user not found")
            if user_resp.status_code != 200:
                return schemas.GitHubProfile(username=username, available=False, message="GitHub API unavailable")
            user = user_resp.json()
            repos_resp = await client.get(f"{base}/users/{username}/repos?per_page=100&sort=updated")
            repos = repos_resp.json() if repos_resp.status_code == 200 else []

            lang_counts: dict[str, int] = {}
            total_stars = 0
            repo_items = []
            for r in repos:
                lang = r.get("language")
                if lang:
                    lang_counts[lang] = lang_counts.get(lang, 0) + 1
                total_stars += r.get("stargazers_count", 0) or 0
                repo_items.append({
                    "name": r.get("name"),
                    "language": r.get("language"),
                    "stars": r.get("stargazers_count", 0),
                    "updated_at": r.get("updated_at"),
                    "html_url": r.get("html_url"),
                })

            # Commits last 90 days (best-effort: count recent commits from top repos)
            commits_last_90 = 0
            from datetime import datetime, timedelta, timezone
            since = (datetime.now(timezone.utc) - timedelta(days=90)).isoformat()
            for r in repos[:5]:
                repo_name = r.get("name")
                if not repo_name:
                    continue
                try:
                    c_resp = await client.get(
                        f"{base}/repos/{username}/{repo_name}/commits",
                        params={"since": since, "per_page": 100},
                    )
                    if c_resp.status_code == 200 and isinstance(c_resp.json(), list):
                        commits_last_90 += len(c_resp.json())
                except Exception:
                    continue

            top_languages = sorted(lang_counts.keys(), key=lambda k: lang_counts[k], reverse=True)[:6]
            return schemas.GitHubProfile(
                username=username,
                name=user.get("name"),
                bio=user.get("bio"),
                public_repos=user.get("public_repos", 0) or 0,
                followers=user.get("followers", 0) or 0,
                top_languages=top_languages,
                total_stars=total_stars,
                commits_last_90_days=commits_last_90,
                repos=repo_items[:10],
            )
        except Exception as e:
            logger.warning("GitHub fetch failed for %s: %s", username, e)
            return schemas.GitHubProfile(username=username, available=False, message="Failed to fetch GitHub data")


async def fetch_leetcode_profile(handle: str) -> schemas.LeetCodeProfile:
    import httpx

    query = """
    query getUserProfile($username: String!) {
      matchedUser(username: $username) {
        username
        profile { ranking }
        submitStats {
          acSubmissionNum { difficulty count }
        }
        tagProblemCounts {
          advanced { tagName problemsSolved }
          intermediate { tagName problemsSolved }
          fundamental { tagName problemsSolved }
        }
      }
    }
    """
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                "https://leetcode.com/graphql",
                json={"query": query, "variables": {"username": handle}},
                headers={"Content-Type": "application/json", "Referer": "https://leetcode.com"},
            )
            if resp.status_code != 200:
                return schemas.LeetCodeProfile(handle=handle, available=False, message="LeetCode API unavailable")
            data = resp.json().get("data", {}).get("matchedUser")
            if not data:
                return schemas.LeetCodeProfile(handle=handle, available=False, message="User not found")

            counts = {item["difficulty"]: item["count"] for item in data.get("submitStats", {}).get("acSubmissionNum", [])}
            tag_counts = data.get("tagProblemCounts", {}) or {}
            tags = []
            for level in ("advanced", "intermediate", "fundamental"):
                for t in tag_counts.get(level, []) or []:
                    if t.get("problemsSolved", 0) > 0:
                        tags.append(t["tagName"])
            # de-dupe preserve order
            seen = set()
            uniq_tags = []
            for t in tags:
                if t not in seen:
                    seen.add(t)
                    uniq_tags.append(t)

            return schemas.LeetCodeProfile(
                handle=handle,
                total_solved=counts.get("All", 0),
                easy_solved=counts.get("Easy", 0),
                medium_solved=counts.get("Medium", 0),
                hard_solved=counts.get("Hard", 0),
                ranking=(data.get("profile") or {}).get("ranking"),
                topic_tags=uniq_tags[:12],
                available=True,
            )
    except Exception as e:
        logger.warning("LeetCode fetch failed for %s: %s", handle, e)
        return schemas.LeetCodeProfile(handle=handle, available=False, message="Failed to fetch LeetCode data")


async def fetch_codeforces_profile(handle: str) -> schemas.CodeforcesProfile:
    import httpx

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            info_resp = await client.get("https://codeforces.com/api/user.info", params={"handles": handle})
            if info_resp.status_code != 200:
                return schemas.CodeforcesProfile(handle=handle, available=False, message="Codeforces API unavailable")
            info_json = info_resp.json()
            if info_json.get("status") != "OK" or not info_json.get("result"):
                return schemas.CodeforcesProfile(handle=handle, available=False, message="User not found")
            info = info_json["result"][0]

            solved = 0
            tag_counts: dict[str, int] = {}
            try:
                subs_resp = await client.get("https://codeforces.com/api/user.status", params={"handle": handle, "from": 1, "count": 500})
                if subs_resp.status_code == 200:
                    subs_json = subs_resp.json()
                    if subs_json.get("status") == "OK":
                        seen = set()
                        for sub in subs_json.get("result", []):
                            if sub.get("verdict") != "OK":
                                continue
                            prob = sub.get("problem", {})
                            key = (prob.get("contestId"), prob.get("index"))
                            if key in seen:
                                continue
                            seen.add(key)
                            solved += 1
                            for tag in prob.get("tags", []):
                                tag_counts[tag] = tag_counts.get(tag, 0) + 1
            except Exception:
                pass

            top_tags = sorted(tag_counts.keys(), key=lambda k: tag_counts[k], reverse=True)[:10]
            return schemas.CodeforcesProfile(
                handle=handle,
                rating=info.get("rating"),
                rank=info.get("rank"),
                max_rating=info.get("maxRating"),
                problems_solved=solved,
                top_tags=top_tags,
                available=True,
            )
    except Exception as e:
        logger.warning("Codeforces fetch failed for %s: %s", handle, e)
        return schemas.CodeforcesProfile(handle=handle, available=False, message="Failed to fetch Codeforces data")


def merge_profile(db: Session, payload: schemas.ProfileMerge) -> models.User | None:
    user = db.query(models.User).filter(models.User.id == payload.user_id).first()
    if not user:
        return None

    if payload.name:
        user.name = payload.name
    if payload.github_handle:
        user.github_handle = payload.github_handle
    if payload.leetcode_handle:
        user.leetcode_handle = payload.leetcode_handle
    if payload.codeforces_handle:
        user.codeforces_handle = payload.codeforces_handle

    existing = user.profile_data or {}
    merged: dict[str, Any] = {**existing}
    if payload.resume:
        merged["resume"] = payload.resume.model_dump()
        user.resume_text = payload.resume.raw_summary
    if payload.github:
        merged["github"] = payload.github.model_dump()
    if payload.leetcode:
        merged["leetcode"] = payload.leetcode.model_dump()
    if payload.codeforces:
        merged["codeforces"] = payload.codeforces.model_dump()
    if payload.self_assessment:
        merged["self_assessment"] = payload.self_assessment
    if payload.target_roles:
        merged["target_roles"] = payload.target_roles
    if payload.target_companies:
        merged["target_companies"] = payload.target_companies
    user.profile_data = merged

    # Profile changed: clear stale gap analysis so it is recomputed against the new evidence.
    db.query(models.SkillGap).filter(models.SkillGap.user_id == user.id).delete(synchronize_session=False)
    db.query(models.GapAnalysis).filter(models.GapAnalysis.user_id == user.id).delete(synchronize_session=False)

    db.add(user)
    db.commit()
    db.refresh(user)
    return user
