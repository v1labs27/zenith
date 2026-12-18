# PRIVORA — NEURO Neo-Brutalist design contract

## Visual source of truth
`reference.png` is an unaltered crop of the supplied screenshot showing NEURO Dashboard UI Kit — Neobrutalist Admin Design System, credited in the screenshot to Muhammad Farhan Juna on Dribbble. It is the primary reference, not a suggestion to select a different theme. The CSS is an original implementation inferred from the screenshot, not the original design source. Exact original fonts, vectors, spacings and source design files are unavailable; match the reference as closely as practical and visually compare at desktop size. Keep reference material private to the development workspace; do not publish it or imply ownership of the original design.

## Non-negotiable visual rules
- Use warm ivory/off-white canvas and near-white panels; near-black text and outlines. Default to light theme. Do not substitute a dark cyber-security theme, gradients, glassmorphism, soft shadows, pill-shaped dashboard panels, or generic purple SaaS cards.
- Strong 2px near-black outlines and hard 3px bottom-right shadows on primary panels, sidebar, buttons and metric tiles. Small 2–3px corners, not heavily rounded cards. Fine neutral separators within tables and lists; avoid heavy borders on every cell.
- Match the reference layout: tall outlined left sidebar with logo mark, grouped navigation and active red row; bottom green profile block and outlined sign-out. Top toolbar with outlined menu and search, compact action buttons and a blue primary action. Main heading, subtitle, four metric cards, main table on left, compact overview and activity cards on right, trend chart below the table.
- Use a heavy sans-serif for headings and metric numerals; compact legible labels, table text and small outlined line icons. Inter/system sans is a substitute, not verified original font. Monospace only for SQL, technical identifiers and masked values. No oversized decorative typography.
- Accent palette: red `#ff4549`, indigo `#575bf5`, yellow `#ffd426`, mint `#79dca6`, violet `#b58af3`. Ink `#191919`, canvas `#f8f7f0`, paper `#fffefa`. Values are approximations inferred from the reference. Semantic danger/error uses red; success green; caution yellow; informational blue; hashing violet. Do not communicate status by color alone.
- Use subtle hard-shadow press/hover movement (120–160ms), compact disclosure transitions and reduced-motion support; no constant ambient movement or distracting effects. Preserve keyboard access, visible focus, readable contrast, sensible mobile layout and table scrolling. Use genuine icon SVGs with accessible labels; no emoji as primary icons.
- All customer-facing screens, authentication, loading/empty/error/forbidden states, dialogs, future AI and supported integrations must use the same shared theme. No visual feature for internal testing, phases, verification or deployment.

## Product information architecture
| Area | Purpose | Actual data source / capability |
|---|---|---|
| Dashboard | Overview cards, activity table, donut and trend panels | Authorized audit/analytics/catalog endpoints; show unavailable if forbidden or unsupported |
| Database explorer | Authorized SQLite/PostgreSQL selector and schema browser | `/api/v1/databases`, `/api/v1/schema`; no arbitrary connection inputs |
| Sensitivity catalog | Table/column tags, evidence, review status | `/api/v1/catalog`; `/api/v1/scan` only for authorized users |
| Query workspace | SQL editor, validate, run, protected output, mask counts | `/api/v1/query/validate`, `/api/v1/query/execute` |
| Policies | Read-only role policy view | `/api/v1/policies`; no write controls unless backend supports and authorizes them |
| Audit activity | Bounded, scoped access events | `/api/v1/audit` |
| Analytics | Actual role-authorized statistics and charts | `/api/v1/analytics`; never infer privileged statistics from hidden data |
| Account / sign-in | Session, profile, role, sign-out | Clerk + `/api/v1/auth/me`; never allow users to assign their own roles |
| Future AI | Later authorized features such as assisted detection or query explanation | Phase 13 only; inherit existing design primitives and protected pipeline |

Navigation groups: MAIN (Dashboard, Query Workspace); DATA (Database Explorer, Sensitivity Catalog, Policies, Analytics); SYSTEM (Audit Activity, Account). Show only authorized supported routes or a genuine access-denied state. Do not invent notifications, settings, user management, global search or write actions just because the reference contains them. Search/filter only actual authorized data; if a global search contract is absent, use page-local search.

## Component contract
`frontend/privora-theme/theme.css` defines scoped CSS variables, layout, cards, inputs, tables, status labels, progress, dialogs and reduced motion. `components.tsx` contains optional React primitives. Apply `.privora-theme` at the app wrapper including auth routes; use the actual Next.js directory structure and import the stylesheet once. Use existing frontend dependencies where feasible. Use Clerk appearance settings or supported custom components to match the reference; do not hide required auth controls. Do not introduce an alternate design system.

## Architecture and workflow
Next.js shared theme → Clerk session → existing FastAPI API → existing protected execution / catalog / audit services → authorized SQLite or PostgreSQL. All role and database permissions are backend-enforced. The frontend sends genuine session tokens, never accepts arbitrary user roles, never handles raw unauthorized PII and never embeds server keys. Handle 401, 403, 404, 429, validation and service failure accurately. No fake live values, charts, activity, health, latency or security badges. Show `—`, empty states or access denied when actual metrics are unavailable. A static design preview is not production functionality.

## Acceptance
Compare against reference.png at desktop viewport; confirm grouping, relative density, hard borders/shadows, palette, four-card row, table/right rail and trend layout. Verify consistent theme across routes, responsive behavior, keyboard navigation, focus, reduced motion, role-dependent views and error states. Build, lint and typecheck actual Next.js app. Run existing backend regressions. Preserve SQLite and PostgreSQL, Clerk, policies, SQL validation, masking, audit, AI interfaces and source integrity. Do not claim pixel-perfect reproduction without comparing rendered screenshots; do not claim live integration based on the design kit alone.
