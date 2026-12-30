# Taskify Frontend

React 18 single-page application for the Team Kanban Board. Consumes the FastAPI backend via a
typed client generated from the backend's OpenAPI schema.

## Tech Stack

- **React 18** · **TypeScript** (strict mode) · **Vite 5**
- **React Router 6** (client-side routing)
- **Tailwind CSS 3** (utility-first styling)
- **Zustand** (identity state, persisted to `sessionStorage`)
- **@hey-api/openapi-ts** + **@hey-api/client-fetch** (generated typed API client)
- **Vitest** + **React Testing Library** (unit/component tests)
- **Playwright** (end-to-end tests)

## Local Setup (Docker Compose — recommended)

```bash
# From repo root — starts mysql, backend, and frontend together
docker compose up
```

Frontend is available at **http://localhost:5173**.

## Local Setup (manual, without Docker)

```bash
cd frontend
npm ci
npm run dev
```

> **Important**: the backend must be running on port 8000 before regenerating the API client.

## Regenerate API Client

The TypeScript client in `src/client/` is auto-generated from the backend's OpenAPI schema.
Never edit files in `src/client/` by hand — they are overwritten on every generation run.

```bash
# Backend must be running on http://localhost:8000
npm run generate-client
```

The generated output lands in `src/client/`. Hooks import the generated service functions
directly from `'../client'`. `src/lib/apiClient.ts` is imported as a side-effect in `main.tsx`
to register the X-User-Id request interceptor and the 401 response interceptor on the generated
client singleton before the first component renders.

## Running Unit and Component Tests

```bash
npm test
# or watch mode:
npm run test -- --watch
```

## Running End-to-End Tests (Playwright)

Playwright tests require the full stack to be running.

```bash
# Install browsers once
npx playwright install --with-deps chromium

# Run tests (backend + frontend must be up)
npx playwright test

# Open interactive UI
npx playwright test --ui
```

## Project Structure

```
frontend/src/
├── client/              # Auto-generated typed client (never edit)
├── components/
│   ├── board/           # KanbanBoard, KanbanColumn, TaskCard
│   ├── projects/        # ProjectList, ProjectForm
│   ├── tasks/           # TaskDetail, TaskForm, CommentList
│   └── ui/              # EmptyState, IdentityBadge, LoadingSpinner, UserSelector, ConfirmDialog
├── hooks/               # useProjects, useTasks, useComments, useCurrentUser, useUsers
├── lib/
│   └── apiClient.ts     # Configured client with X-User-Id injection + error handling
├── pages/               # ProjectsPage, BoardPage
├── store/
│   └── userStore.ts     # Zustand identity store (sessionStorage)
├── App.tsx              # Router + UserSelector gate + IdentityBadge
└── main.tsx             # React DOM mount point
frontend/tests/
├── components/          # Vitest + RTL component tests
└── e2e/                 # Playwright end-to-end tests
```

## Key Design Decisions

- **No generated-client editing**: `src/client/` contains committed generated files
  (`index.ts`, `types.gen.ts`, `services.gen.ts`, `schemas.gen.ts`). Run `npm run generate-client`
  after any backend schema change to refresh them; never edit them by hand.
- **SessionStorage identity**: the selected user identity is stored in `sessionStorage` so it persists
  across page refreshes within the same browser tab but resets when the tab is closed.
- **Vite proxy**: in development, `/api`, `/health`, and `/openapi.json` are proxied to
  `http://backend:8000` via `vite.config.ts`, so no CORS configuration is needed locally.
