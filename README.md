# Mehul's Study Hub

Prepare for interviews with a plan, not a pile of bookmarks. Start a curated track (or build your own plan), work
through its reading in order, and practise each topic out loud in its companion app,
[InterviewPal](https://github.com/mehulp/interview-pal). Each practice session is recorded back on the plan, so reading
and practising stay in one place. Plans can be shared with a study partner under real role-based access control.

**Live**: [study-hub.mehul-patankar.workers.dev](https://study-hub.mehul-patankar.workers.dev) (free account) ·
**InterviewPal**: [mehulp.github.io/interview-pal](https://mehulp.github.io/interview-pal/) (no account needed)

## Demo

A 75-second captioned walkthrough, recorded on a fresh account with nothing staged: start a curated track, open the
next resource from Today, practise the topic in InterviewPal, come back to the plan with the session recorded, and
share the plan.

[![Walkthrough: from a curated track to a practice session and back to the plan](web/public/demo-poster.jpg)](https://study-hub.mehul-patankar.workers.dev/demo.webm)

The video is also on the live site's welcome page. It is recorded by `scripts/record-demo.mjs`, so it can be
re-recorded after a change.

## What you can do

- **Curated tracks:** start a ready-made plan in one click (System Design Foundations weeks 1 and 2, Behavioural and
  Leadership Interviews): hand-picked resources in order, with reading times and InterviewPal practice packs.
- **Today:** the home page shows each plan's progress, the next resource to read, and its practice buttons.
- **Plans:** your own sequenced plans, with a status, priority and target date per resource.
- **Practice results:** coming back from InterviewPal, the plan shows how each pack has been practised ("Practised 2× ·
  last 28 Nov · 5 of 6 answered, 3 got it"). Only counts travel, never answers.
- **Library:** every resource you have saved, with tags, notes, search and filters.
- **Sharing:** share a plan or a selection of resources with a study partner (owner/viewer RBAC, invite links). They
  can copy a shared plan into their own plans and follow it with their own progress.
- **Your data:** a plain statement of what is stored, rate-limited sign-up and login, and Delete my account.

Built as a personal project to rebuild hands-on system-design fluency (real service boundaries,
authentication/authorization, RBAC and a real production deployment) ahead of Senior EM/Director interviews, and to
use it for that preparation. It began as a fork of an earlier personal bookmark-manager project, kept visible rather
than hidden (see the Decision Log's #59).

## Architecture

```mermaid
flowchart LR
    B[Browser] --> FE[React frontend<br/>Cloudflare Workers]
    FE --> GW[Gateway<br/>Railway]
    GW --> AU[Auth]
    GW --> IT[Items<br/>resources, plans, templates, practice]
    GW --> BO[Board<br/>sharing + RBAC]
    GW --> CO[Connectors<br/>push-token sync]
    BO --> IT
    CO --> IT
    AU & IT & BO & CO --> DB[(Postgres<br/>schema-per-service)]
    FE -. "Practise / Back to study plan<br/>(links only)" .- IP[InterviewPal<br/>GitHub Pages]
```

Five independently deployable services (a stateless API gateway and four backend services, each owning its own
Postgres schema) behind one public entry point. InterviewPal is a separate static app with no accounts or server: the two
apps talk only through links (`?pack=…&plan=…` one way, a short practice report the other), whose contract is in
[`docs/interviewpal-integration.md`](docs/interviewpal-integration.md). Full diagrams and every service's
responsibility: [`docs/learning-pack/01-system-architecture.md`](docs/learning-pack/01-system-architecture.md).

## Notable technical decisions

- **Zero Trust between services:** the gateway validates a JWT once, but every backend service independently
  re-verifies the same token rather than trusting the network path.
- **Schema-per-service Postgres, no cross-schema foreign keys:** the practical middle ground between a shared database
  and fully separate instances; cross-service references are soft (validated in code), not database-enforced.
- **A deliberate, named denormalization:** a shared board snapshots an item's display fields when it is added instead
  of calling the resource service on every view, because that service can only answer "what's mine". The trade-off
  (staleness) is explicit; a shared plan follows the same rule.
- **Expand-only migrations:** each schema change only adds, so the previous release still runs against the new schema
  and a code rollback never needs a database rollback.
- **Integration by links, not APIs:** practice results reach Study Hub through the user's own click, so InterviewPal
  keeps its no-accounts, no-server privacy promise.
- 105 decisions logged end to end: the problem, the options considered, what was chosen, why, and the trade-off
  accepted, not just a changelog of what shipped.

Full reasoning for every decision: [`docs/study-hub-architecture.md`](docs/study-hub-architecture.md).
A 30–45-minute interview-ready version of the whole system: [`docs/learning-pack/`](docs/learning-pack/).
Known gaps, kept honestly: [`docs/known-limitations.md`](docs/known-limitations.md).

## Running it locally

```bash
cp .env.example .env   # generate OAUTH_CLIENT_SECRET per the comment in that file
bash start-dev.sh      # the backend stack (Docker Compose) and the web app on http://localhost:5173
```

Full local setup, testing and troubleshooting: [`docs/daily-startup.md`](docs/daily-startup.md).
Production deployment, including the sign-up guardrails' settings: [`docs/deployment.md`](docs/deployment.md).

## Tests

229 backend tests across the five services (pytest, against a real Postgres and a real auth service), run with
`bash run-tests.sh`. The web app is type-checked in strict mode and linted (`npm run lint`, `npm run build` in `web/`).
A manual checklist for the screens is in [`docs/manual-testing-checklist.md`](docs/manual-testing-checklist.md).

## Stack

Python/FastAPI/SQLAlchemy/Alembic backend, Postgres, React/TypeScript/Vite frontend, Docker Compose locally, Railway +
Cloudflare Workers in production.
