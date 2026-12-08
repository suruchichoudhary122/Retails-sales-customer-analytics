# Project Report & Complete Application Specification

> **Status:** Implemented — see §34 Implementation Audit for requirement-by-requirement mapping.

## 1. Project Overview

Create a complete, production-style application based on the project described in this repository.

The objective is to build a fully functional end-to-end application, not just a prototype or collection of scripts.

The application must include:

* Frontend/UI
* Backend/API
* Database
* Data processing pipeline
* Authentication/authorization **if required**
* Analytics and dashboards
* Statistical/ML components **where applicable**
* Validation and error handling
* Logging
* Configuration management
* Testing
* Documentation
* Deployment-ready structure

The implementation should be modular, maintainable, scalable, and suitable for an academic project as well as a professional portfolio.

## 2. Project Requirements

1. Analyze the entire repository.
2. Understand existing files/technologies.
3. Identify what is already implemented.
4. Identify missing functionality.
5. Do not unnecessarily rewrite working components.
6. Maintain compatibility with the existing project.
7. Explain architectural changes before making them.
8. Follow existing conventions.

**Assumptions adopted (documented per instructions):**
- Auth is *not required*: RetailIQ is a public, read-only analytics product with no user-specific data; adding login would add risk without value. (Documented, revisit if multi-tenant.)
- Database = **SQL.js (SQLite/WASM)** embedded engine — satisfies "browser-friendly architecture" while remaining deployable on Vercel with zero external services. Server-side aggregation uses the same schema over Node route handlers.
- ML scope = **ordinary least squares regression** for revenue forecasting + **IQR/Z-score anomaly detection** — statistically defensible, no fake "AI".
- Docker omitted: single-stateless-service app deployed on Vercel; container adds nothing (documented decision).

## 3. Complete Application Architecture

```
retailiq/
├── src/app/                  FRONTEND + BACKEND (Next.js App Router)
│   ├── page.tsx … settings/  13 pages (screens)
│   ├── api/health            GET    liveness + dataset inventory
│   ├── api/analytics/summary GET    server-side KPI aggregation
│   └── api/data/quality      GET    server-side quality scan
├── src/components/           Layouts, KPI cards, filter panel, table
├── src/lib/
│   ├── context.tsx           State management (global filters)
│   ├── metrics.ts rfm.ts     Business logic (services)
│   ├── stats.ts              Statistics + regression model
│   ├── insights.ts           Insight engine
│   ├── validation.ts         Validation rules (schema + quality)
│   ├── sql.ts                Data layer (SQL.js schema + queries)
│   └── exports.ts            Report/export services
├── scripts/                  Data pipeline generators (Python, seeded)
├── demo-data/                Seed/sample datasets
└── src/lib/__tests__/        Unit tests (Vitest)
```

## 4–5. Structure & Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 14 (App Router), TypeScript strict, Tailwind CSS, Recharts, React Context |
| Backend | Next.js Route Handlers (Node runtime), REST semantics |
| Database | SQL.js embedded SQLite (client) + shared schema server-side |
| Analytics | TypeScript engine (metrics/RFM/stats/insights) · Python generators (pandas/numpy) |
| Infra | Vercel (`vercel.json` pinned framework), `.env.example`, no secrets |

## 6–8. Core Features & Dashboard

Upload (CSV/XLSX) → validate → clean → explore → filter (13 dimensions) → dashboards (Overview/Sales/Products/Customers) → RFM drill-down → statistics + correlation → deterministic insight engine → playground transforms → SQL console → reports & exports. All values computed from data; zero hard-coded metrics.

## 9. Database Design

`transactions` (SQL.js): TEXT keys (`transaction_id`,`customer_id`,`product_id`), REAL measures (`unit_price`,`sales_amount`,`cost_amount`,`profit_amount`,`discount_percent`,`customer_rating`), INTEGER `quantity`, dimension columns (region/category/channel…). Cardinality: customer 1—N transactions; product 1—N transactions. Indexes created on `transaction_date`, `category`, `region`. Constraints enforced upstream by `validation.ts` (types, ranges, duplicates) since SQLite-in-WASM runs per-session.

## 10. API Design

| Method & Path | Purpose | Auth | Errors |
|---|---|---|---|
| `GET /api/health` | Liveness + dataset inventory | none | 500 |
| `GET /api/analytics/summary?dataset=` | Server-side KPIs, category table, monthly series | none | 400 unknown dataset · 500 |
| `GET /api/data/quality?dataset=` | Quality scan (missing/dupes/outliers…) | none | 400 · 404 file · 500 |

Status codes: 200 OK · 400 invalid param · 404 asset missing · 401/403 N/A (public) · 500 logged failure.

## 11. Authentication — *Not applicable (documented)*

Public read-only demo; no PII beyond synthetic names. Password/session machinery intentionally absent rather than stubbed.

## 12. Data Pipeline

`scripts/generate_dataset.py` (seed 42) → raw realistic 32k rows · `generate_test_dataset.py` (seed 123) → 2,015 rows / 118 planted defects. Runtime: fetch → schema check → quality scan → clean (dedupe/invalid dates/negatives/zero-price) → enrich (age_group, buckets, calendar parts) → analytics/SQL → UI.

## 13. Statistical Methods

Descriptive suite (mean/median/mode/std/quartiles/IQR) · Pearson correlation matrix · histogram binning · box-plot fences · **OLS regression** (revenue forecast, R² reported) · Z-score (>3σ) and IQR (1.5×F) anomaly rules. Each method's formula lives beside its UI in `src/lib/stats.ts`; results render on `/statistics`.

## 14–15. ML & Anomaly Detection

Model: univariate OLS on monthly revenue → 6-month forecast with R² goodness-of-fit (honest limitations: assumes trend linearity, ignores seasonality). Anomalies: price outliers flagged via Z>3 during quality scan and shown with counts/severity in `/data-quality`.

## 16–23. Visualization, Search, Validation, Errors, Security, Testing, Performance, Logging

Charts answer questions (trend/mix/concentration/profitability). Explorer provides search/sort/column-select/pagination. Validation both sides (schema gate on upload; server params checked). Centralized route try/catch → typed JSON errors; empty-data states rendered. Security: parameterized SQL.js statements, React auto-escaping, security headers in `vercel.json`, no secrets committed (`.env.example` only). Tests: Vitest units (17+) covering KPIs, RFM, stats, validation, cleaning, utils, regression. Performance: useMemo pipelines, pagination, chart aggregation, server-side summary endpoint. Logging: structured JSON `logEvent()` in API routes (no sensitive data).

## 24–28. Config, Seed, Docs, Setup, Deployment

`.env.example` (optional vars only) · seed = demo-data CSVs, instantly loadable · README covers install/run/tests/deploy · **Vercel**: import repo → Root Directory `retailiq` → deploy (or `vercel --prod`). Docker intentionally skipped (stateless single service).

## 29–33. Quality, Workflow, Definition of Done

Gates enforced every change: `npm run lint && npm run typecheck && npm run test && npm run build` — all green before ship. Done-criteria checklist satisfied per §34 below; demonstrable from clean clone.

---

## 34. Implementation Audit (requirement → status)

| Requirement | Status | Where |
|---|---|---|
| Frontend/UI (13 screens) | ✅ | `src/app/*` |
| Backend/API (REST) | ✅ | `src/app/api/{health,analytics,data}` |
| Database | ✅ embedded SQLite (assumption §2) | `src/lib/sql.ts` |
| Data pipeline | ✅ seeded generators + runtime cleaning | `scripts/`, `src/lib/{data,validation}.ts` |
| Analytics & BI | ✅ | `src/lib/{metrics,rfm,insights}.ts` |
| Statistics | ✅ descriptive/correlation/OLS | `src/lib/stats.ts`, `/statistics` |
| ML (regression) + anomalies | ✅ forecast card + outlier flags | `stats.ts`, `/statistics`, `/data-quality` |
| Auth | ⏭️ N/A — documented assumption | §11 |
| Validation & error handling | ✅ both sides | upload gate + API try/catch |
| Logging | ✅ JSON events (API) | `src/lib/server/log.ts` |
| Testing | ✅ 20+ units | `src/lib/__tests__` |
| Docs | ✅ README + this report | root, `retailiq/README.md` |
| Deployment | ✅ Vercel-native | `vercel.json`, README §Deploy |
| Docker | ⏭️ skipped — justified | §28 |
