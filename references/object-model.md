# Universal Object Model

Write final docs in Chinese unless the user asks otherwise. Keep code identifiers, file paths, routes, class names, table names, and field names unchanged.

Normalize every repository into these object types when evidence exists:

## project

- name
- purpose
- languages
- frameworks
- deployment/runtime clues
- documentation mode
- confidence

## domain

- name
- responsibility
- source directories
- owned routes/pages/entities/jobs
- important dependencies

## entrypoint

- kind: app, worker, CLI, package, test, script
- file
- command or exported symbol
- runtime assumptions

## route

- method
- path
- source file and line when available
- handler/controller
- auth and middleware
- request fields
- response shape
- called services
- touched entities/tables
- related tests
- confidence

## page

- route or page path
- source file
- product purpose
- layout/shell
- user actions
- data dependencies
- related components/stores/API clients
- permissions and guards
- confidence

## component

- name
- source file
- responsibility
- props/inputs when inferable
- pages that use it
- state/API dependencies

## service

- name
- source file
- responsibility
- callers
- external integrations
- data access

## entity

- model/table/class name
- source file
- business meaning
- fields
- relationships
- read/write paths
- migrations/schema files

## migration

- file
- technology
- creates/changes/drops
- affected entities/tables

## job

- name
- trigger
- source file
- schedule/queue
- side effects

## api_client

- source file
- base URL/config
- endpoint strings
- callers
- request/response fields visible from client-side code

## store

- source file
- state fields
- actions/mutations
- persistence
- readers/writers

## integration

- provider/system
- source files
- credentials/config clues
- inbound/outbound data
- side effects and risks

