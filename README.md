# Codebase Knowledge Builder

[中文说明](./README.zh-CN.md)

Codebase Knowledge Builder is a Codex skill for turning an arbitrary software project into structured, durable knowledge assets.

It is not a one-off code summary. It is a standardized analysis pipeline that scans a repository, identifies its architecture and evidence, and materializes reusable Markdown documentation for architecture, backend APIs, database models, frontend pages, product flows, and optimization opportunities.

## Why This Matters

Most software teams accumulate a large amount of valuable knowledge inside code, but that knowledge is usually fragmented across routes, services, database migrations, frontend pages, tests, and old business logic. This skill helps convert that hidden code knowledge into a maintainable knowledge base.

It can support:

- Building an internal engineering or product knowledge base.
- Taking over an unfamiliar project faster.
- Onboarding new engineers, product managers, QA, and operations teammates.
- Understanding product capabilities from code instead of scattered oral history.
- Auditing technical debt and risky coupling.
- Governing backend APIs and endpoint ownership.
- Governing database tables, entities, migrations, and data relationships.
- Optimizing pages, user flows, frontend state, and product experience.

The goal is simple but powerful: make every codebase easier to understand, operate, improve, and transfer.

## Core Idea

Codebase Knowledge Builder treats documentation as a repeatable pipeline:

1. Detect the project shape and available evidence.
2. Select relevant language and framework adapters.
3. Normalize findings into common knowledge objects.
4. Generate stable Markdown documentation.
5. Mark confirmed facts, inferred behavior, and open questions separately.

This helps avoid vague AI summaries. The generated knowledge base is grounded in source files, routes, models, migrations, frontend pages, and other concrete evidence.

## What It Produces

Depending on the repository shape, the skill can produce documentation such as:

- Repository overview and architecture.
- Backend modules and domain maps.
- API endpoint documentation.
- Database entity, table, and migration documentation.
- Frontend route and page documentation.
- Frontend state, API client, component, and user-flow documentation.
- Product observations and optimization opportunities.
- Machine-readable repository and evidence indices.

Typical output structure:

```text
docs/knowledge/
  overview/
    repository-overview.md
    architecture.md
    business-domains.md
    entrypoints.md
  backend/
    README.md
    routes/
  database/
    schema-overview.md
    entities/
    migrations/
  frontend/
    routes.md
    entrypoints.md
    pages/
    stores/
    components.md
    state-management.md
  api-dependencies/
    frontend-api-map.md
    clients/
  product/
    user-flows.md
    optimization-opportunities.md
  indices/
    repository-index.json
    evidence-index.json
```

Frontend-only repositories do not need empty backend or database sections. Backend-only repositories do not need forced frontend sections. The structure adapts to the evidence found in the project.

## Supported Project Types

The skill is designed for general codebases, not only one framework.

It includes adapters and heuristics for:

- Python projects such as Flask, FastAPI, Django, SQLAlchemy, and Alembic.
- Node.js, TypeScript, Express, NestJS, Next.js, Nuxt, Vue, React, and frontend SPA projects.
- Java and Kotlin projects such as Spring, JPA, and MyBatis.
- Go projects such as Gin, Echo, Fiber, Chi, and Gorm.
- PHP, Ruby, .NET, and Rust projects through general adapter guidance.
- General libraries, CLI tools, workers, monorepos, and shared packages.

It is evidence-driven. When something cannot be confirmed from code, the documentation should say so instead of pretending to know.

## Installation

### Option 1: Install Manually

Clone this repository into your Codex skills directory:

```bash
mkdir -p ~/.codex/skills
git clone https://github.com/YOUR_USERNAME/codebase-knowledge-builder.git ~/.codex/skills/codebase-knowledge-builder
```

If you cloned it somewhere else, copy the skill folder into:

```text
~/.codex/skills/codebase-knowledge-builder
```

The skill directory should contain:

```text
SKILL.md
config.json
agents/
scripts/
references/
```

### Option 2: Install From GitHub

If your Codex environment supports installing skills from GitHub repositories, install this repository as a skill and make sure the installed folder is named:

```text
codebase-knowledge-builder
```

## First Use Configuration

This skill includes a `config.json` file. On first use, the AI should ask two questions:

1. What language should the knowledge base use?
2. Which directory should be used as the default knowledge-base output path?

The language is free-form. Users can enter any natural language, for example:

- 中文
- English
- 日本語
- Français
- Español
- Deutsch
- 한국어

The output directory can be something like:

```text
docs/knowledge
```

After the first configuration, the skill stores the defaults in `config.json` and reuses them unless the user explicitly overrides them in a later prompt.

For public repositories, keep `config.json` as a clean template unless you intentionally want to publish your own defaults.

## Usage

In Codex, ask the agent to use this skill on a repository:

```text
Use $codebase-knowledge-builder to analyze this repository and generate knowledge-base docs.
```

You can also specify language and output directory in the prompt:

```text
Use $codebase-knowledge-builder to analyze this repository.
Write the knowledge base in English and output it to docs/knowledge.
```

Or:

```text
Use $codebase-knowledge-builder to analyze this frontend project.
Create page-level documentation and product-flow notes under docs/product-knowledge.
```

## Script Usage

The skill bundles scripts that can be used by the agent during the workflow.

Scan a repository:

```bash
python3 scripts/scan_codebase.py \
  --repo /path/to/repo \
  --out /path/to/repo/docs/knowledge/indices/repository-index.json
```

Materialize an initial documentation tree:

```bash
python3 scripts/materialize_docs.py \
  --index /path/to/repo/docs/knowledge/indices/repository-index.json \
  --docs-root /path/to/repo/docs/knowledge \
  --config /path/to/codebase-knowledge-builder/config.json
```

Override the configured language for one run:

```bash
python3 scripts/materialize_docs.py \
  --index /path/to/repo/docs/knowledge/indices/repository-index.json \
  --docs-root /path/to/repo/docs/knowledge \
  --config /path/to/codebase-knowledge-builder/config.json \
  --language "English"
```

## Recommended Workflow

1. Run the scanner to create `repository-index.json`.
2. Read high-signal files such as dependency manifests, app entrypoints, route registries, model definitions, migrations, and frontend routes.
3. Choose the relevant adapter references under `references/adapters/`.
4. Generate the initial documentation tree.
5. Expand each document by reading concrete source evidence.
6. Separate confirmed facts, inferred behavior, and open questions.
7. Keep the generated docs in the repository or publish them to your team knowledge base.

## Design Principles

- Evidence first: documentation should be grounded in files, routes, models, migrations, and tests.
- Stable structure: generated docs should be easy to update over time.
- Universal shape: different languages and frameworks should map into a common knowledge model.
- Product-aware: code documentation should also reveal product behavior, user flows, and improvement opportunities.
- Configurable output: language and knowledge-base directory should be user-controlled.

## Repository Structure

```text
codebase-knowledge-builder/
  SKILL.md
  config.json
  agents/
    openai.yaml
  scripts/
    scan_codebase.py
    materialize_docs.py
  references/
    object-model.md
    evidence-model.md
    frontend_playbook.md
    adapters/
      python.md
      java.md
      go.md
      node.md
      rust.md
      php-ruby-dotnet.md
```

## License

Add your preferred license before publishing this repository publicly.
