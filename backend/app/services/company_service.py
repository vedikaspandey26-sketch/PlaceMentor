"""Company requirement knowledge base stored in SQLAlchemy + ChromaDB."""

import json
import logging
from typing import Any

from sqlalchemy.orm import Session

from app.db import models, schemas
from app.db.chroma_client import get_company_collection

logger = logging.getLogger(__name__)

CHUNK_SIZE = 900
CHUNK_OVERLAP = 120

SEED_COMPANIES: list[dict[str, Any]] = [
    {
        "name": "Amazon",
        "role": "Software Development Engineer (SDE)",
        "description": (
            "Amazon SDE interns and new graduates work on customer-obsessed, high-scale distributed services. "
            "The role involves designing resilient APIs, owning services end-to-end, writing production-quality code, "
            "and operating with a strong ownership and delivery mindset. Candidates are evaluated on the Amazon "
            "Leadership Principles, especially Customer Obsession, Ownership, Bias for Action, and Deliver Results."
        ),
        "requirements": {
            "core_skills": [
                "Data Structures & Algorithms",
                "System Design",
                "Object-Oriented Design",
                "Java or Python or C++",
                "REST APIs",
                "Distributed Systems",
                "SQL & Databases",
                "AWS Cloud Fundamentals",
            ],
            "minimum_bar": "Strong coding in one compiled or interpreted language, solid complexity analysis, and hands-on projects or internships.",
            "nice_to_have": ["Docker", "Unit Testing", "CI/CD", "Dynamic Programming", "Concurrency"],
        },
        "interview_pattern": {
            "rounds": [
                "Online assessment: 2 coding problems (arrays, graphs, dynamic programming) in 90 minutes",
                "Technical round 1: 2 coding problems with complexity discussion and edge cases",
                "Technical round 2: system design + object-oriented design for a scalable service",
                "Leadership Principles behavioral round with STAR-format stories",
            ],
            "focus": ["Problem-solving depth", "Scalability trade-offs", "Ownership and customer focus"],
        },
    },
    {
        "name": "Google",
        "role": "Software Engineer (SWE)",
        "description": (
            "Google SWE roles emphasize algorithmic rigor, clean code, and large-scale system design. New graduates "
            "collaborate across teams to build reliable, performant products used globally. Interviewers look for "
            "clear communication, test-driven thinking, optimization from brute force to optimal solutions, and "
            "evidence of sustained technical curiosity through projects, open source, or competitive programming."
        ),
        "requirements": {
            "core_skills": [
                "Data Structures & Algorithms",
                "Graphs & Dynamic Programming",
                "System Design",
                "C++ or Java or Python",
                "CS Fundamentals",
                "Operating Systems",
                "Testing & Debugging",
            ],
            "minimum_bar": "Consistent ability to solve medium-to-hard algorithmic problems and reason precisely about correctness and complexity.",
            "nice_to_have": ["Competitive Programming", "Distributed Systems", "Machine Learning", "Go"],
        },
        "interview_pattern": {
            "rounds": [
                "Technical screen: 1-2 algorithmic coding problems in 45 minutes",
                "Technical rounds: coding + generalist system design and architecture",
                "Googleyness & Leadership behavioral interview",
                "Team match / hiring committee review",
            ],
            "focus": ["Algorithm optimization", "Correctness proofs & edge cases", "Structured system design"],
        },
    },
    {
        "name": "Microsoft",
        "role": "Software Engineer",
        "description": (
            "Microsoft hires campus engineers for cloud, productivity, and platform teams. The role values "
            "collaboration, growth mindset, code quality, and practical design of maintainable services. Candidates "
            "work with C#, Java, Python, or C++ and are expected to reason about data modeling, API design, "
            "reliability, and customer impact while communicating clearly with teammates."
        ),
        "requirements": {
            "core_skills": [
                "Data Structures & Algorithms",
                "Object-Oriented Design",
                "System Design",
                "C++ or C# or Java or Python",
                "Databases & SQL",
                "REST API Design",
                "Git & Collaboration",
            ],
            "minimum_bar": "Solid coding fundamentals, clear design reasoning, and demonstrable project or internship impact.",
            "nice_to_have": ["Azure", "TypeScript", "Testing", "Agile Development", "Cloud Services"],
        },
        "interview_pattern": {
            "rounds": [
                "Online coding assessment with algorithmic and debugging tasks",
                "Technical phone screen: coding + data structures discussion",
                "Virtual onsite: 2 coding rounds, 1 system design round, 1 behavioral round",
                "Behavioral focus on collaboration, customer empathy, and growth mindset",
            ],
            "focus": ["Clean maintainable code", "Design trade-offs", "Collaboration and communication"],
        },
    },
    {
        "name": "TCS",
        "role": "Graduate Trainee / Assistant System Engineer",
        "description": (
            "TCS campus hiring evaluates quantitative aptitude, reasoning, and foundational programming and "
            "computer science knowledge. Trainees work on enterprise applications, cloud migration, and client "
            "delivery projects across industries, with emphasis on disciplined learning, teamwork, and communication."
        ),
        "requirements": {
            "core_skills": [
                "Quantitative Aptitude & Reasoning",
                "Programming Fundamentals",
                "Data Structures & Algorithms",
                "CS Fundamentals",
                "DBMS & SQL",
                "Operating Systems & Networks",
                "Communication",
            ],
            "minimum_bar": "Consistent academic record, basic coding ability, and strong aptitude and communication skills.",
            "nice_to_have": ["Java", "Python", "Web Technologies", "Agile", "Cloud Basics"],
        },
        "interview_pattern": {
            "rounds": [
                "Online aptitude test: quantitative, logical reasoning, and verbal ability",
                "Technical interview: programming basics, data structures, DBMS, OS, and networking",
                "Managerial / HR interview: communication, adaptability, and career goals",
            ],
            "focus": ["Aptitude speed and accuracy", "Core CS concepts", "Communication and teamwork"],
        },
    },
    {
        "name": "Infosys",
        "role": "Systems Engineer / Infosys Specialist Developer",
        "description": (
            "Infosys campus roles focus on software engineering fundamentals, digital transformation projects, "
            "and client-facing delivery. New hires work with Java, Python, web stacks, and cloud platforms while "
            "following structured engineering practices. Selection emphasizes aptitude, foundational coding, "
            "problem-solving, and clear communication."
        ),
        "requirements": {
            "core_skills": [
                "Quantitative Aptitude & Reasoning",
                "Programming Fundamentals",
                "Data Structures & Algorithms",
                "CS Fundamentals",
                "DBMS & SQL",
                "Web Technologies",
                "Communication",
            ],
            "minimum_bar": "Good academic standing, foundational programming and database concepts, and clear verbal communication.",
            "nice_to_have": ["Java", "JavaScript", "React", "Python", "Cloud Fundamentals"],
        },
        "interview_pattern": {
            "rounds": [
                "Online assessment: aptitude, reasoning, and basic programming",
                "Technical interview: coding basics, SQL, OS/DBMS, and object-oriented concepts",
                "HR interview: communication, teamwork, and willingness to learn",
            ],
            "focus": ["Foundational CS knowledge", "Practical coding", "Communication and learning agility"],
        },
    },
]


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Split text into overlapping, word-boundary-aligned chunks."""
    clean = " ".join(text.split())
    if not clean:
        return []
    if len(clean) <= chunk_size:
        return [clean]

    chunks: list[str] = []
    start = 0
    while start < len(clean):
        end = min(start + chunk_size, len(clean))
        if end < len(clean):
            space = clean.rfind(" ", start + chunk_size // 2, end)
            if space > start:
                end = space
        chunk = clean[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(clean):
            break
        start = max(end - overlap, start + 1)
    return chunks


def build_company_chunks(company: schemas.CompanyCreate) -> list[dict[str, str]]:
    """Build titled document chunks covering JD, requirements, and interview pattern."""
    sections: list[tuple[str, str]] = [("job_description", company.description)]
    if company.requirements:
        req = company.requirements
        core = ", ".join(req.get("core_skills", [])) if isinstance(req.get("core_skills"), list) else str(req.get("core_skills", ""))
        nice = ", ".join(req.get("nice_to_have", [])) if isinstance(req.get("nice_to_have"), list) else str(req.get("nice_to_have", ""))
        sections.append((
            "requirements",
            f"Core skills required: {core}. Minimum bar: {req.get('minimum_bar', '')}. Nice to have: {nice}.",
        ))
    if company.interview_pattern:
        pat = company.interview_pattern
        rounds = "; ".join(pat.get("rounds", [])) if isinstance(pat.get("rounds"), list) else str(pat.get("rounds", ""))
        focus = ", ".join(pat.get("focus", [])) if isinstance(pat.get("focus"), list) else str(pat.get("focus", ""))
        sections.append((
            "interview_pattern",
            f"Interview rounds: {rounds}. Evaluation focus: {focus}.",
        ))

    chunks: list[dict[str, str]] = []
    for section, content in sections:
        for index, piece in enumerate(chunk_text(content)):
            chunks.append({
                "section": section,
                "chunk_index": index,
                "document": f"{company.name} — {company.role} [{section.replace('_', ' ')}]: {piece}",
            })
    return chunks


def _delete_company_chunks(company_id: int) -> None:
    collection = get_company_collection()
    try:
        existing = collection.get(where={"company_id": company_id}, include=[])
        if existing and existing.get("ids"):
            collection.delete(ids=existing["ids"])
    except Exception as e:
        logger.warning("Could not clear existing Chroma chunks for company %s: %s", company_id, e)


def add_company(db: Session, payload: schemas.CompanyCreate, is_custom: bool = True) -> tuple[models.Company, int]:
    """Upsert a company in SQL and replace its embedded chunks in ChromaDB."""
    company = db.query(models.Company).filter(models.Company.name == payload.name).first()
    if not company:
        company = models.Company(name=payload.name)
        db.add(company)
    company.role = payload.role
    company.description = payload.description
    company.requirements = payload.requirements or {}
    company.interview_pattern = payload.interview_pattern or {}
    company.is_custom = is_custom
    db.commit()
    db.refresh(company)

    chunks = build_company_chunks(payload)
    _delete_company_chunks(company.id)
    if chunks:
        collection = get_company_collection()
        collection.upsert(
            ids=[f"company-{company.id}-{c['section']}-{c['chunk_index']}" for c in chunks],
            documents=[c["document"] for c in chunks],
            metadatas=[
                {
                    "company_id": company.id,
                    "company_name": company.name,
                    "role": company.role,
                    "section": c["section"],
                    "chunk_index": c["chunk_index"],
                    "is_custom": is_custom,
                }
                for c in chunks
            ],
        )
    logger.info("Stored company %s (%s chunks) in SQL and ChromaDB", company.name, len(chunks))
    return company, len(chunks)


def seed_default_companies(db: Session) -> list[tuple[models.Company, int]]:
    """Idempotently seed the five default target companies."""
    results = []
    for raw in SEED_COMPANIES:
        payload = schemas.CompanyCreate(**raw)
        results.append(add_company(db, payload, is_custom=False))
    return results


def resolve_companies(
    db: Session,
    company_ids: list[int] | None = None,
    company_names: list[str] | None = None,
) -> list[models.Company]:
    """Resolve target companies by explicit IDs or by names from target_roles."""
    if company_ids:
        found = db.query(models.Company).filter(models.Company.id.in_(company_ids)).all()
        by_id = {c.id: c for c in found}
        return [by_id[i] for i in company_ids if i in by_id]

    if company_names:
        normalized = {n.strip().lower(): n for n in company_names if isinstance(n, str)}
        all_companies = db.query(models.Company).all()
        matched: list[models.Company] = []
        for company in all_companies:
            if company.name.strip().lower() in normalized:
                matched.append(company)
        if matched:
            return matched
    return []


def retrieve_company_chunks(companies: list[models.Company], n_results: int = 4) -> list[str]:
    """Semantic retrieval of relevant JD/interview chunks from ChromaDB."""
    collection = get_company_collection()
    retrieved: list[str] = []
    for company in companies:
        query = f"{company.name} {company.role} required skills interview pattern"
        try:
            result = collection.query(
                query_texts=[query],
                where={"company_id": company.id},
                n_results=n_results,
            )
            docs = (result.get("documents") or [[]])[0] or []
            retrieved.extend(docs)
        except Exception as e:
            logger.warning("Chroma query failed for company %s: %s", company.name, e)
            try:
                result = collection.get(where={"company_id": company.id}, include=["documents"])
                retrieved.extend((result.get("documents") or [])[:n_results])
            except Exception as inner:
                logger.warning("Chroma fallback get failed for company %s: %s", company.name, inner)
    return retrieved


def serialize_company(company: models.Company, chunks_stored: int = 0) -> schemas.CompanyOut:
    return schemas.CompanyOut(
        id=company.id,
        name=company.name,
        role=company.role,
        description=company.description,
        is_custom=bool(company.is_custom),
        chunks_stored=chunks_stored,
    )


def count_chunks_for_company(company_id: int) -> int:
    try:
        result = get_company_collection().get(where={"company_id": company_id}, include=[])
        return len(result.get("ids") or [])
    except Exception:
        return 0
