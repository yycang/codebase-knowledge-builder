---
name: codebase-knowledge-builder
description: Turn any codebase into a structured knowledge base for architecture, APIs, databases, frontend pages, onboarding, handover, and technical governance.
---

# Codebase Knowledge Builder

Build durable repository knowledge, not one-off summaries.

Use this agent skill to turn any codebase into structured documentation that can be stored in a team knowledge base and updated over time. Treat the skill as a universal pipeline:

1. detect project shape and evidence
2. choose relevant adapter references
3. normalize findings into common objects
4. materialize stable Markdown docs
5. mark uncertainty explicitly

The preferred output is a documentation tree with stable Markdown files for:

- repository overview and architecture
- backend domain/module maps
- API endpoint documentation
- database model and migration documentation
- frontend page and route documentation
- frontend state, API-client, component, and user-flow documentation
- product observations and optimization opportunities

## Configuration

This skill includes `config.json` in the skill directory. Resolve configuration before scanning or writing docs.

If `config.json` is missing, `configured` is false, `knowledge_language` is empty, or `knowledge_output_dir` is empty, pause and ask the user exactly these two questions:

1. 知识库希望使用什么语言？用户可以填写任意自然语言，例如：中文、English、日本語、Français、Español。
2. 知识库默认输出到哪个目录？如果知识库放在 Obsidian，推荐填写 Vault 内的绝对路径，例如：`/Users/you/Documents/Obsidian/Code Knowledge/<project-name>`；如果想把文档保存在目标项目内，也可以填写相对路径，例如：`docs/knowledge`。

After the user answers, update `config.json` with:

- `configured: true`
- `knowledge_language`: the user's preferred documentation language
- `knowledge_output_dir`: the user's default knowledge-base output directory. Prefer an absolute Obsidian Vault path when the user uses Obsidian as the knowledge base.
- `document_labels`: localized Markdown skeleton labels in the requested language

If the user provides language or output directory in the current request, use those values for this run and update `config.json` unless the user says the value is temporary. Explicit prompt values always override `config.json`.

Do not restrict `knowledge_language` to a fixed enum. Treat it as free-form user preference. When updating `document_labels`, translate the standard skeleton labels into that language so scripts can create initial files without knowing every possible language.

## Output Contract

Prefer producing docs under the configured knowledge directory. If the user uses Obsidian, prefer an absolute path inside their Obsidian Vault, usually with one subdirectory per analyzed project. If the user wants repository-local docs, a relative path from the target repository root is also valid.

Path resolution rule:

- absolute `knowledge_output_dir`: use exactly as provided, suitable for Obsidian Vaults and centralized knowledge bases
- relative `knowledge_output_dir`: resolve under the target repository root, suitable for docs committed with the code

If the user has not configured an output directory yet, ask the two configuration questions above before continuing. A typical Obsidian-friendly tree is:

```text
<Obsidian Vault>/Code Knowledge/<project-name>/
  overview/
    repository-overview.md
    architecture.md
    business-domains.md
  backend/
    modules/<module>.md
    apis/<route-slug>.md
  database/
    models/<model>.md
    tables/<table>.md
    migrations/<migration>.md
    schema-overview.md
  frontend/
    pages/<page>.md
    routes.md
    ui-flows.md
  product/
    user-flows.md
    optimization-opportunities.md
  indices/
    repository-index.json
    evidence-index.json
```

For frontend-only or frontend-dominant repositories, do not force empty backend/database sections. Prefer this adapted tree:

```text
<Obsidian Vault>/Code Knowledge/<project-name>/
  overview/
    repository-overview.md
    architecture.md
    business-domains.md
  frontend/
    routes.md
    entrypoints.md
    pages/<domain-or-route>.md
    components.md
    state-management.md
  api-dependencies/
    frontend-api-map.md
  product/
    user-flows.md
    optimization-opportunities.md
  indices/
    repository-index.json
    evidence-index.json
```

If the user specifies an absolute output directory, use it exactly. If the user specifies a relative output directory, resolve it under the target repository root. If they ask only for analysis and not file creation, still organize the findings as if these files would exist.

## Workflow

### 1. Build a repository index first

Run the scanner script before writing docs. Always resolve the output directory first:

- if the user provided an absolute path, use it exactly
- if the user provided a relative path, resolve it under the target repository root
- otherwise use `knowledge_output_dir` from `config.json` with the same absolute/relative rule

Then write the repository index into `<output-dir>/indices/repository-index.json`

Run:

```bash
python3 scripts/scan_codebase.py --repo /path/to/repo --out <resolved-output-dir>/indices/repository-index.json
```

After scanning, materialize the initial documentation tree with the configured language:

```bash
python3 scripts/materialize_docs.py --index <resolved-output-dir>/indices/repository-index.json --docs-root <resolved-output-dir> --config /path/to/skill/config.json
```

Use `--language` only when the user overrides the configured language for the current run.

**MANDATORY after materializing:** Run `fill_docs.py` to see every skeleton file that still needs real content:

```bash
python3 scripts/fill_docs.py --docs-root <resolved-output-dir>
```

This prints every `.md` file that still contains a placeholder (`待补充。` / `To be completed.`). **You must fill every item in this list** by reading the referenced source file and writing actual analysis. Do not report the task as complete until `fill_docs.py` shows zero skeleton files remaining, or the user explicitly asks you to stop early.

The scanner creates lightweight machine-readable indices of:

- top-level modules and domains
- backend route candidates
- model candidates
- migration files
- template and frontend page candidates
- tests and operational files
- detected languages, frameworks, and adapter candidates
- evidence records with source files and confidence levels

Treat these indices as orientation only. They accelerate analysis, but final documentation must still be verified by reading the relevant files.

### 2. Identify the project shape

Read a small number of high-signal files first:

- dependency manifest: `pyproject.toml`, `package.json`, `go.mod`, `pom.xml`, `build.gradle`, `Cargo.toml`, `composer.json`, `Gemfile`, `.csproj`
- app bootstrap: `autoapp.py`, `main.py`, `app.py`, `server.js`, framework entrypoints
- routing registration files
- model registry files such as `models/__init__.py`
- migration config such as `migrations/env.py`, `alembic.ini`
- existing OpenAPI or YAML docs if present

Then classify the repository into one or more of these tracks:

- backend API service
- server-rendered web app
- SPA / frontend app
- frontend-only app
- frontend-dominant monorepo package
- CLI / library package
- worker / scheduler / queue app
- shared library or monorepo package

Select the documentation mode from the evidence:

- **Frontend mode**: use when the repo has `package.json` plus `src/pages`, `src/routes`, `pages/`, `app/`, `src/router`, `pages.json`, `vite.config.*`, `next.config.*`, `nuxt.config.*`, `.vue`, `.jsx`, or `.tsx` files, and lacks backend route/model/migration evidence. In this mode, skip backend/database docs unless the user explicitly asks for inferred API/database notes.
- **Full-stack mode**: use when frontend evidence and backend route/model/migration evidence are both present. Produce both backend and frontend docs, but keep cross-links between pages and endpoints.
- **Backend mode**: use when backend route/model/migration evidence dominates and frontend evidence is absent or minimal.
- **General/library mode**: use when no route/page/database evidence dominates. Produce overview, modules, entrypoints, public APIs, dependencies, and usage docs instead of inventing backend/frontend sections.

Before detailed docs, read:

- `references/object-model.md` for the normalized object schema
- `references/evidence-model.md` for confidence and evidence rules
- one or more adapter references from `references/adapters/` based on detected stack
- `references/frontend_playbook.md` for frontend-dominant repositories

### 3. Produce overview docs before detailed docs

Always start by drafting these overview docs in the configured language unless the user asks otherwise:

- `repository-overview.md`
- `architecture.md`
- `business-domains.md`

These should answer:

- what the product does
- what major business capabilities exist
- what major apps/modules exist
- where entrypoints are
- how requests move through views/controllers, services, models, and integrations
- where scheduled/background work lives
- for frontend projects, how routes, pages, stores, API clients, and platform-specific builds fit together

### 4. Expand into backend docs

For backend or full-stack repositories, document routes at the endpoint level when feasible. For frontend-only repositories, skip this section and create `api-dependencies/frontend-api-map.md` instead. For general/library repositories, document public entrypoints, exported functions/classes, CLI commands, or package APIs under `modules/`.

For each endpoint, create one Markdown file in the configured language unless the user asks otherwise:

- route and method
- auth / middleware / decorators
- request parameters and body fields
- response shape
- forms / serializers / schema classes involved
- service layer functions called
- models/tables touched when inferable
- side effects: queue tasks, cache, external APIs, file storage, notifications
- related tests

Prefer route files, form files, service files, and tests as the primary sources.

If the repo already includes OpenAPI YAML or Swagger docs, reconcile them against the code rather than trusting them blindly.

### 5. Expand into database docs

For backend or full-stack repositories, document both the logical data model and migration history. For frontend-only repositories, do not invent database docs; only note data entities inferred from API payloads inside page or API dependency docs.

For each model or table, capture the following in the configured language unless the user asks otherwise:

- model/table name
- purpose in business language
- key fields and likely meanings
- key relationships
- important indexes / uniqueness rules if visible
- modules that read or write it
- migration files that introduced or changed it

When ORM definitions are incomplete, use migrations, SQL files, schema files, or framework metadata as supporting evidence.

### 6. Expand into frontend/page docs

For frontend or server-rendered page surfaces, create one Markdown file per route or page candidate.

Each page doc should include, in the configured language unless the user asks otherwise:

- route or template path
- page purpose
- visible user tasks
- forms, filters, actions, and major components
- data dependencies and APIs used
- auth / role assumptions
- known product or UX friction inferred from code

If the frontend is hybrid or server-rendered, use templates, route handlers, and JS entry files together.

For frontend-only or frontend-dominant repositories, this is the main workstream. Prefer documenting:

- route map and entrypoints
- app shell, layouts, tab bars, guards, auth gates, and platform-specific builds
- page/domain docs grouped by product capability when route count is large
- state management stores and cross-page shared state
- API client modules, hooks, query keys, endpoint strings, and request/response assumptions
- shared component families and design-system conventions
- analytics, feature flags, permission checks, payment/login/share/deep-link flows

### 7. End with product and optimization docs

This skill is not just for code reading. Translate code understanding into product leverage.

Produce these files in the configured language unless the user asks otherwise:

- `user-flows.md` for major journeys
- `optimization-opportunities.md` for bottlenecks, missing observability, duplicated logic, risky coupling, unclear naming, or UX gaps

Keep these grounded in code evidence. Distinguish:

- confirmed behavior
- inferred behavior
- open questions

## Update Mode: Syncing Docs After Code Changes

When the user asks to update or re-sync existing docs (e.g., "接口改了，帮我更新文档"), run the diff workflow instead of the full build:

### Step 1 — Diff the codebase against the existing index

```bash
python3 scripts/diff_codebase.py \
  --repo /path/to/repo \
  --baseline <docs-root>/indices/repository-index.json \
  --out <docs-root>/indices/repository-index.json \
  --docs-root <docs-root> \
  --report <docs-root>/indices/update-report.md
```

This command:
- Runs a fresh scan of the repository
- Compares it against the saved `repository-index.json`
- Writes a new `repository-index.json` (replacing the old one)
- Writes `index-diff.json` with the structured change list
- Writes (or prints) a Markdown checklist report

### Step 2 — Process the change report

Read `update-report.md` (or the diff printed to stdout). It lists:

- **新增** items: routes/models/pages/stores that appear in the code but have no doc yet. For each, create the doc file and fill it with real analysis.
- **移除** items: items that no longer exist in code. Review the corresponding doc file — either delete it or mark it as deprecated/historical.

For added items, use the same per-category analysis from the main workflow (steps 3–6) but scoped to only the changed items. Do not re-generate already-complete docs.

### Step 3 — Verify no new skeletons remain

After handling all diff items, run:

```bash
python3 scripts/fill_docs.py --docs-root <docs-root>
```

If any new skeleton files were created and not yet filled, process them now.

## Heuristics By Stack

### Flask / SQLAlchemy / Alembic

Common signals:

- routes in `views.py`, `https.py`, `routes.py`
- `Blueprint(...)` declarations
- forms in `forms.py`
- business logic in `services.py`, `service.py`
- models in `app/models/*.py`
- schema evolution in `migrations/versions/*.py`

Preferred documentation flow:

1. read blueprint files
2. read related forms and services
3. read model files and `models/__init__.py`
4. read related tests
5. read relevant migration files

### Adapter References

Use adapter references for stack-specific reading order and extraction hints. Load only the relevant files:

- `references/adapters/python.md`: Flask, FastAPI, Django, SQLAlchemy, Alembic
- `references/adapters/java.md`: Spring Boot, Spring MVC, JPA/Hibernate, MyBatis, Flyway, Liquibase
- `references/adapters/go.md`: Gin, Echo, Fiber, Chi, Gorm, sqlx, goose, migrate
- `references/adapters/node.md`: Express, Koa, NestJS, Prisma, TypeORM, Sequelize
- `references/adapters/php-ruby-dotnet.md`: Laravel, Rails, ASP.NET Core, Entity Framework
- `references/adapters/rust.md`: Axum, Actix Web, Rocket, Diesel, SQLx
- `references/frontend_playbook.md`: React, Next.js, Vue, Nuxt, Vite, uni-app

### FastAPI

Common signals:

- `APIRouter`
- pydantic models for request/response
- dependency injection via `Depends`

Favor per-router and per-endpoint docs.

### React / Next.js / Vue / SPA

Common signals:

- file-based routes
- `pages/`, `app/`, `src/pages/`, `src/routes/`
- API hooks and client abstractions
- layout and shared component trees

Use frontend mode when these signals dominate and backend evidence is absent. Read `references/frontend_playbook.md`, then document page purpose, route params, data fetching, state sources, component dependencies, user actions, and product flows.

### uni-app / Vue Multi-Platform Apps

Common signals:

- `src/pages.json`, `src/manifest.json`, `src/main.js`, `src/router`
- `pages`, `subPackages`, `tabBar`, conditional comments such as `#ifdef`
- platform scripts like `uni -p mp-weixin`, `uni -p app-plus`, or custom mini-program builds
- `uni.request`, `uni.navigateTo`, `uni.switchTab`, Pinia stores, and shared `utils/http` modules

Use frontend mode. Treat `pages.json` as the primary route registry, but verify important behavior by reading the page `.vue`, related components, stores, and API helpers.

## Documentation Style

Write docs for future teammates, PMs, and your own knowledge base.

- Write in the configured knowledge-base language.
- Keep code identifiers, paths, routes, SQL names, and field names in their original language.
- Use plain product language first, code language second.
- Lead each file with a 2-5 sentence summary.
- Prefer bullet lists and short sections.
- Include exact file references when useful.
- Mark uncertainty explicitly with `Inference:` or `Open question:`.
- Do not dump raw code unless a short snippet is essential.

## Resources

### scripts/

- `scan_codebase.py`: build a repository index for routes, models, pages, migrations, and likely domains
- `materialize_docs.py`: create a documentation skeleton from the repository index
- `fill_docs.py`: list all skeleton doc files that still need LLM content (run after materializing to get the fill queue)
- `diff_codebase.py`: diff a fresh scan against a saved index to produce an update report for changed/added/removed items

## Suggested Invocation Patterns

Use prompts like:

- `用 $codebase-knowledge-builder 分析这个仓库，并把中文知识库文档输出到 /Users/you/Documents/Obsidian/Code Knowledge/my-project`
- `用 $codebase-knowledge-builder 拆解 app/sandplay，并把文档输出到 /Users/you/Documents/Obsidian/Code Knowledge/sandplay`
- `用 $codebase-knowledge-builder 分析这个后端项目，只输出接口文档和数据库文档，目录放到 /Users/you/Documents/Obsidian/Code Knowledge/backend-audit`

### references/

- `doc_templates.md`: canonical templates for overview, endpoint, model, page, and optimization docs
- `analysis_playbook.md`: decision rules for how to analyze unfamiliar repos without over-reading everything
- `frontend_playbook.md`: Vue, React, Next.js, Nuxt, Vite, and uni-app documentation workflow for frontend-dominant repositories
- `object-model.md`: normalized repository knowledge objects
- `evidence-model.md`: confidence and evidence rules
- `adapters/*.md`: language/framework-specific extraction guidance
