# StudyGap AI

AI-powered educational study gap detection and personalized tutoring system for students and teachers.

## Run & Operate

- `pnpm --filter @workspace/studygap run dev` — frontend (port 20497)
- `bash artifacts/api-server/start.sh` — Python FastAPI backend (port 8080)
- `pnpm run typecheck` — full typecheck across all packages
- Required env: `DATABASE_URL`, `OPENAI_API_KEY`, `CLERK_SECRET_KEY`, `CLERK_PUBLISHABLE_KEY`, `VITE_CLERK_PUBLISHABLE_KEY`, `SESSION_SECRET`

## Stack

- **Frontend:** React + Vite + TypeScript + Tailwind v4 + Shadcn UI + Recharts
- **Backend:** Python FastAPI + uvicorn + psycopg2
- **Auth:** Clerk (whitelabel, JWT via JWKS)
- **AI:** OpenAI gpt-4o-mini (gap detection, quiz generation, AI tutor chat)
- **DB:** PostgreSQL (8 tables via raw SQL / psycopg2)
- **Routing:** Wouter (frontend), Express-style path-based proxy (shared reverse proxy)

## Where things live

- `artifacts/studygap/` — React frontend
  - `src/pages/` — all page components
  - `src/components/Layout.tsx` — sidebar navigation
  - `src/hooks/` — React Query hooks
  - `src/lib/api.ts` — API client with Clerk auth injection
  - `src/lib/types.ts` — TypeScript interfaces
- `artifacts/api-server/` — Python FastAPI backend
  - `main.py` — FastAPI app entry point
  - `app/routers/` — all route handlers (users, quizzes, gaps, chat, progress, dashboard, teacher)
  - `app/services/ai_service.py` — OpenAI integration
  - `app/auth.py` — Clerk JWT verification via JWKS
  - `app/database.py` — PostgreSQL connection pool
  - `start.sh` — server startup script (uses `.venv`)
- `lib/api-spec/openapi.yaml` — OpenAPI contract (source of truth)
- `lib/api-client-react/` — generated React Query hooks
- `lib/api-zod/` — generated Zod schemas

## Architecture decisions

- Python FastAPI chosen for AI/ML-friendly ecosystem and fast async I/O
- Clerk JWT verified on every request via JWKS (RS256) — no server-side session storage
- Auto-creates user DB record on first authenticated request (no separate registration flow)
- Onboarding flow determines role (student/teacher) and gates routing accordingly
- AI quiz generation focused on student's personal learning gaps when `focusOnGaps=true`
- start.sh uses absolute path (`cd "$(dirname ...)"`) to work from any working directory

## Product

- **Students:** Take AI-generated quizzes, see learning gaps detected automatically, chat with AI tutor, track progress over time
- **Teachers:** View class dashboard, monitor at-risk students, see analytics by subject and common gaps

## User preferences

_Populate as you build — explicit user instructions worth remembering across sessions._

## Gotchas

- API server `start.sh` must use absolute path — workflow runner's cwd may differ from project root
- Clerk JWKS endpoint derived from publishable key via base64 decode of slug portion
- `execute_one` returns `None` if no rows — always null-check before accessing fields
- `uv pip install` used inside `.venv` at `artifacts/api-server/.venv`
- `ON CONFLICT (student_id, concept, subject_id)` requires unique constraint on `learning_gaps` table

## Pointers

- See the `pnpm-workspace` skill for workspace structure, TypeScript setup, and package details
