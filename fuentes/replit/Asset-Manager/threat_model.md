# Threat Model

## Project Overview

This repository is a small pnpm monorepo with two production artifacts: a static React/Vite web frontend in `artifacts/aetheria-preview` and an Express 5 API in `artifacts/api-server`. The current production application is effectively a read-only static preview plus a public health endpoint at `/api/healthz`; there is no implemented authentication flow, no business API, and no active database schema yet. The mockup sandbox in `artifacts/mockup-sandbox` is a development-only design surface and should not be treated as production-reachable unless that changes.

Production assumptions for future scans:
- `NODE_ENV=production` in deployed API builds and runs.
- Replit-managed TLS protects client/server transport.
- The mockup sandbox is never deployed to production.

## Assets

- **Service availability** — the frontend and `/api/healthz` endpoint are the only live user-visible surfaces today. An outage would make the deployment appear unhealthy.
- **Application secrets and runtime configuration** — `DATABASE_URL`, future API keys, and other environment variables would be sensitive if added or exposed through logs or responses.
- **Static preview content** — the snapshot rendered by `artifacts/aetheria-preview` is public content, but unauthorized modification of shipped assets would still be a tampering concern.
- **Future database contents** — `lib/db` is wired for PostgreSQL and Drizzle, so once tables and routes are added, stored records will become a primary confidentiality and integrity asset.

## Trust Boundaries

- **Browser to static frontend** — users load compiled frontend assets from the deployed web artifact. The browser remains untrusted; any future dynamic behavior or secrets must not rely on client enforcement.
- **Browser to API** — requests to `/api/*` cross into the Express server. Even though the current API is only a health check, all request data must be treated as attacker-controlled.
- **API to environment / database** — the API process can read environment variables and is prepared to connect to PostgreSQL through `lib/db`. Any future route that reaches this boundary must prevent injection and data overexposure.
- **Production vs dev-only surfaces** — `artifacts/mockup-sandbox` is explicitly dev-only and out of scope for production findings unless deployment configuration changes to expose it.

## Scan Anchors

- Production web entry: `artifacts/aetheria-preview/.replit-artifact/artifact.toml`, `artifacts/aetheria-preview/src/main.tsx`, `artifacts/aetheria-preview/src/App.tsx`
- Production API entry: `artifacts/api-server/.replit-artifact/artifact.toml`, `artifacts/api-server/src/index.ts`, `artifacts/api-server/src/app.ts`
- Current API surface: `artifacts/api-server/src/routes/health.ts`, `lib/api-spec/openapi.yaml`
- Shared high-risk expansion points: `lib/api-client-react/src/custom-fetch.ts`, `lib/db/src/index.ts`, `lib/db/src/schema/index.ts`
- Usually ignore as dev-only: `artifacts/mockup-sandbox/**`

## Threat Categories

### Information Disclosure

The main disclosure risk today is accidental exposure of secrets or internal details once more API logic is added. The API must not return stack traces, database errors, or environment-derived secrets to clients. Logging must continue to redact authorization and cookie material, and any future routes that expose database records must return only fields intended for public or authenticated use.

Required guarantees:
- API responses MUST avoid leaking stack traces, secret values, or raw database errors.
- Logs MUST redact credentials, cookies, and equivalent secret-bearing headers.
- Future database-backed endpoints MUST return only fields explicitly intended for the caller.

### Denial of Service

Because the production API is minimal, availability risks are concentrated in request handling and future expansion. Public endpoints must not permit unbounded expensive work, oversized payload abuse, or long-hanging downstream operations as additional routes are introduced.

Required guarantees:
- Public API routes MUST keep request parsing and server work bounded.
- Future external or database calls MUST use reasonable timeouts and avoid attacker-triggerable expensive loops.
- Health endpoints MUST remain lightweight and unauthenticated.

### Tampering

There is almost no mutable business state today, but future routes will cross the untrusted browser-to-API boundary and may later persist data through Drizzle/Postgres. Any such routes must validate inputs server-side and avoid trusting client-supplied state.

Required guarantees:
- All future API inputs MUST be validated server-side before use.
- Database access MUST use parameterized/ORM-mediated queries rather than string-built SQL.
- Client-side state or UI controls MUST NOT be treated as authorization or integrity controls.

### Spoofing and Elevation of Privilege

There is currently no implemented authentication or role model, so there is no present user-to-user privilege boundary to enforce. If authenticated or admin routes are added later, scans must treat missing server-side authorization as a top-priority risk area.

Required guarantees:
- Any future protected route MUST authenticate the caller server-side.
- Any future role or ownership checks MUST be enforced on the server, not only in the frontend.
- Shared client helpers such as `custom-fetch` MUST not become the sole enforcement point for access control.
