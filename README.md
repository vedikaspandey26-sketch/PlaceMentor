# PlaceMentor

**Know your gap. Own your placement.**

PlaceMentor is an AI-powered campus placement and skill-gap mentor. It helps students understand where they stand against target companies, generates a focused 7-day preparation plan, and supports practice through mock interviews and an AI mentor.

## Phase 1 status (completed in this iteration)

Phase 1 delivers the foundation and the professional design system:

- FastAPI backend scaffolded with health endpoint and DB/Chroma initialization
- Next.js 14 (App Router) + TypeScript + Tailwind frontend scaffolded
- Professional navy/white/muted-blue design system (tokens in `tailwind.config.ts` and `globals.css`)
- Shared motion variants in `frontend/lib/motion.ts`
- Reusable UI primitives: Navbar, FloatingLogos, StatCard, Skeleton, Toast, placeholders for phase components
- Landing page with hero, feature section, how-it-works, CTA, and floating company logo background
- Onboarding wizard UI (3 steps) with local state (API wiring in Phase 2)
- Dashboard/Plan/Interview/Chat placeholder pages styled consistently
- SQLAlchemy models for User, Company, SkillGap, Plan, Task, Verification, MockInterview, WeeklyReport
- ChromaDB persistent collection setup
- `.env.example` and initial README

## Design direction

**Classic Professional: Navy + White + Muted Blue**

- Calm, trustworthy, premium SaaS aesthetic
- No neon/purple/pink gradients
- Subtle borders, restrained shadows, clean typography (Inter + JetBrains Mono)
- Signature element: distributed monochrome floating company logos behind content (subtle, low-opacity, transform-only animation)

## Tech stack

**Backend**
- Python 3.11+ (FastAPI)
- SQLAlchemy + SQLite (dev default)
- ChromaDB (persistent local)
- Pydantic v2
- Gemini integration planned (Phase 2+)

**Frontend**
- Next.js 14 (App Router)
- TypeScript
- Tailwind CSS
- Framer Motion
- Recharts (Phase 3)
- Lucide icons

## Repository structure

```text
/backend
  /app
    main.py
    config.py
    /api        # FastAPI routes (auth/profile/gap/plan/interview/report)
    /agents     # LangGraph agents (Phase 4+)
    /tools      # GitHub/LeetCode/Codeforces/YouTube/Calendar/Gmail tools
    /db         # SQLAlchemy models, schemas, Chroma client
    /services   # Business logic
  /tests
  requirements.txt
/frontend
  /app          # Next.js App Router pages
  /components   # UI components (FloatingLogos, Navbar, etc.)
  /lib          # api client, motion variants
  /public/logos # Monochrome company SVG wordmarks
/scripts
/.env.example
/README.md
```

## Setup

### Prerequisites
- Python 3.11+
- Node.js 18+ and npm

### 1) Environment

```bash
cp .env.example .env
```

Fill in values as needed. The app runs without external API keys in Phase 1 (external integrations degrade gracefully).

### 2) Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m app.main
```

Backend runs on `http://localhost:8000`.
- Health: `GET /health`
- Swagger docs: `http://localhost:8000/docs`

### 3) Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs on `http://localhost:3000`.

## API (Phase 1)

- `GET /health` – service health
- `POST /api/auth/signup` – create user (returns JWT)
- `POST /api/auth/login` – login (returns JWT)
- `POST /api/profile/upload-resume` – resume upload + basic extraction fallback
- `GET /api/profile/github/{username}` – GitHub profile signals
- `GET /api/profile/leetcode/{handle}` – LeetCode stats (GraphQL, graceful fallback)
- `GET /api/profile/codeforces/{handle}` – Codeforces stats (graceful fallback)
- `POST /api/profile/` – merge/save profile
- `GET /api/gap/{user_id}` – returns default/baseline gap until Phase 3 analysis is computed
- `GET /api/plan/{user_id}` – returns plan when available (Phase 4)
- `POST /api/plan/task/{task_id}/toggle` – toggle task completion

## Environment variables

See `.env.example` for the full list. Key variables:

- `SECRET_KEY` – JWT signing secret
- `DATABASE_URL` – SQLAlchemy DB URL (default SQLite)
- `CHROMA_PERSIST_DIR` – Chroma persistence directory
- `GEMINI_API_KEY` – required for Gemini-powered extraction/analysis (Phase 2+)
- `NEXT_PUBLIC_API_URL` – frontend API base URL

## Notes & assumptions (Phase 1)

- Resume parsing uses a lightweight heuristic fallback when Gemini is not configured; Phase 2 will wire Gemini Vision extraction with structured JSON output.
- `/api/gap/{user_id}` returns a baseline/default gap response when no computed gaps exist so the dashboard can render meaningful data early.
- Company logo background uses local monochrome SVG wordmarks in `/frontend/public/logos/` for reliability and performance (no external hotlinking). They are subtle, distributed, and respect `prefers-reduced-motion`.
- `AuroraBackdrop.tsx` is kept as a minimal, non-colorful backdrop component to satisfy structure without violating the professional theme.
- Auth is scaffolded (JWT). Route protection and login/signup UI are completed in Phase 7.

## Next phases

- **Phase 2**: Wire onboarding to APIs, Gemini resume extraction, profile merge persistence
- **Phase 3**: Company seeding in Chroma, gap computation via Gemini, real SkillRadar dashboard
- **Phase 4**: LangGraph planner, 7-day plan generation, verification/replan, plan UI
- **Phase 5**: Mock interview agent and scoring UI
- **Phase 6**: Weekly report, AI chat mentor, integrations
- **Phase 7**: Auth UI/route protection, polish, tests, docker-compose, QA

## Development commands

```bash
# Backend
cd backend && python -m app.main

# Frontend
cd frontend && npm run dev
```
