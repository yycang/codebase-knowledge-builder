# Evidence Model

Use evidence labels in docs whenever a conclusion is not directly obvious.

## Confidence Labels

- `已确认`: directly supported by code, tests, schema, route registration, or configuration.
- `推断`: strongly suggested by naming, call paths, or repeated conventions, but not directly declared.
- `待确认`: plausible but requires runtime access, product context, backend confirmation, or stakeholder input.

## Evidence Record Fields

When the scanner exposes evidence, use these fields:

- `object_type`
- `name`
- `file`
- `line`
- `pattern`
- `framework`
- `confidence`
- `notes`

## Documentation Rules

- Prefer confirmed source evidence over framework assumptions.
- Do not invent request or response fields from names alone.
- If frontend code references an endpoint, document it as client-side evidence, not a confirmed backend contract.
- If ORM models and migrations disagree, call out the mismatch.
- If route grouping or middleware is inferred from nearby code, mark it as `推断`.
- If a project uses code generation, generated schema, or OpenAPI specs, explain which source appears authoritative.

