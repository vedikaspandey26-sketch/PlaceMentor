from datetime import datetime, date
from typing import Optional, Any, Literal
from pydantic import BaseModel, EmailStr, Field


# --- Auth ---
class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    github_handle: Optional[str] = None
    leetcode_handle: Optional[str] = None
    codeforces_handle: Optional[str] = None

    class Config:
        from_attributes = True


# --- Profile ---
class ResumeExtract(BaseModel):
    skills: list[str] = []
    education: list[dict[str, Any]] = []
    projects: list[dict[str, Any]] = []
    experience: list[dict[str, Any]] = []
    raw_summary: str = ""
    extraction_method: str = "gemini"
    warning: str = ""


class GitHubProfile(BaseModel):
    username: str
    name: Optional[str] = None
    bio: Optional[str] = None
    public_repos: int = 0
    followers: int = 0
    top_languages: list[str] = []
    total_stars: int = 0
    commits_last_90_days: int = 0
    repos: list[dict[str, Any]] = []
    available: bool = True
    message: str = ""


class LeetCodeProfile(BaseModel):
    handle: str
    total_solved: int = 0
    easy_solved: int = 0
    medium_solved: int = 0
    hard_solved: int = 0
    ranking: Optional[int] = None
    topic_tags: list[str] = []
    available: bool = True
    message: str = ""


class CodeforcesProfile(BaseModel):
    handle: str
    rating: Optional[int] = None
    rank: Optional[str] = None
    max_rating: Optional[int] = None
    problems_solved: int = 0
    top_tags: list[str] = []
    available: bool = True
    message: str = ""


class ProfileMerge(BaseModel):
    user_id: int
    name: Optional[str] = None
    github_handle: Optional[str] = None
    leetcode_handle: Optional[str] = None
    codeforces_handle: Optional[str] = None
    resume: Optional[ResumeExtract] = None
    github: Optional[GitHubProfile] = None
    leetcode: Optional[LeetCodeProfile] = None
    codeforces: Optional[CodeforcesProfile] = None
    self_assessment: dict[str, int] = Field(default_factory=dict)
    target_roles: list[str] = Field(default_factory=list)


# --- Company / Gap ---
class CompanyCreate(BaseModel):
    name: str
    role: str = "Software Engineer"
    description: str
    requirements: Optional[dict[str, Any]] = None
    interview_pattern: Optional[dict[str, Any]] = None


class CompanyOut(BaseModel):
    id: int
    name: str
    role: str
    description: str
    is_custom: bool = False
    chunks_stored: int = 0

    class Config:
        from_attributes = True


class GapItem(BaseModel):
    skill: str
    proficiency: int = Field(ge=0, le=100)
    severity: Literal["critical", "moderate", "strong"]
    reason: str


class GapComputeRequest(BaseModel):
    user_id: int
    company_ids: list[int] = Field(default_factory=list)


class GapResponse(BaseModel):
    user_id: int
    gaps: list[GapItem]
    overall_readiness: int = 0
    summary: str = ""
    companies: list[str] = Field(default_factory=list)
    method: str = "gemini"


# --- Plan / Task ---
class TaskOut(BaseModel):
    id: int
    day: int
    title: str
    description: str
    task_type: str
    est_minutes: int
    resource_query: str
    resources: Optional[dict[str, Any]] = None
    is_done: bool

    class Config:
        from_attributes = True


class PlanOut(BaseModel):
    id: int
    user_id: int
    week_start: date
    status: str
    summary: str
    tasks: list[TaskOut] = []

    class Config:
        from_attributes = True


class TaskToggle(BaseModel):
    is_done: bool


# --- Interview ---
class InterviewStart(BaseModel):
    user_id: int
    type: Literal["dsa", "system_design", "behavioral"] = "dsa"


class InterviewAnswer(BaseModel):
    interview_id: int
    answer: str


class InterviewEnd(BaseModel):
    interview_id: int


class InterviewScore(BaseModel):
    correctness: int = Field(ge=0, le=10)
    communication: int = Field(ge=0, le=10)
    complexity: int = Field(ge=0, le=10)
    edge_cases: int = Field(ge=0, le=10)


class InterviewOut(BaseModel):
    id: int
    user_id: int
    interview_type: str
    status: str
    transcript: Optional[list[dict[str, Any]]] = None
    scores: Optional[InterviewScore] = None
    feedback: str = ""

    class Config:
        from_attributes = True


# --- Report ---
class ReportOut(BaseModel):
    id: int
    user_id: int
    week_start: date
    completion_pct: float
    tasks_completed: int
    tasks_total: int
    skills_improved: list[str] = []
    remaining_gaps: list[str] = []
    interview_trend: list[dict[str, Any]] = []
    narrative: str

    class Config:
        from_attributes = True


# --- Chat ---
class ChatMessage(BaseModel):
    user_id: int
    message: str
    history: list[dict[str, str]] = Field(default_factory=list)
