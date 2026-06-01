# Analysis Playbook

Unless the user explicitly asks for another language, the final deliverables should be written in Chinese.

Use this playbook to avoid shallow summaries and avoid reading the whole repository blindly.

## Core Rule

Read breadth first, then depth on demand.

## High-Signal File Order

1. dependency manifests
2. app bootstrap / startup
3. route registration files
4. service and form/schema files around chosen routes
5. model registries and model files
6. migration config and relevant migration files
7. tests near the analyzed capability
8. deployment and worker files

## When documenting endpoints

- Start from route declarations.
- Resolve decorators and guards.
- Read the immediately called service functions.
- Record only models and tables you can justify from code.
- Use tests to confirm expected behavior.

## When documenting database structure

- Prefer ORM model definitions first.
- Use migration files to recover missing intent.
- Note uncertainty if the ORM and migrations diverge.

## When documenting frontend pages

- Start from route files or templates.
- Identify page purpose before component details.
- Document actions and data dependencies, not every style detail.

## Confidence Labels

Use these labels inside docs when needed:

- `Confirmed:` directly visible in code or tests
- `Inference:` strongly suggested by code structure
- `Open question:` plausible but not verified
