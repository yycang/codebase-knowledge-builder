# Frontend Documentation Playbook

Use this reference when `codebase-knowledge-builder` classifies a repo as frontend-only or frontend-dominant.

## Goal

Build a product-oriented frontend knowledge base. Prioritize routes, screens, user tasks, shared state, API dependencies, platform behavior, and optimization opportunities. Do not create backend/database docs unless backend evidence exists.

## First Files To Read

- Dependency and build files: `package.json`, lockfiles, `vite.config.*`, `next.config.*`, `nuxt.config.*`, `vue.config.*`, `tsconfig.json`
- Entrypoints: `src/main.*`, `src/App.*`, `app/layout.*`, `app/page.*`, `pages/_app.*`, `src/router/*`
- Route registries: `src/pages.json`, `src/routes`, `src/pages`, `pages`, `app`, `src/router`
- State and data: `src/store`, `src/stores`, `src/redux`, `src/query`, `src/api`, `src/services`, `src/utils/http*`, hooks such as `useHttp`, `useQuery`, `useRequest`
- Product shell: layout components, tab bars, navigation helpers, auth guards, feature flags, analytics, payment/login/share/deep-link helpers

## Mode-Specific Flow

### Vue / Vite / Vue Router

1. Read `package.json`, `src/main.*`, `src/App.vue`, router setup, and store setup.
2. Build a route map from router config and `src/pages`/`src/views`.
3. For each domain, read the page `.vue`, colocated components, store modules, and API/service calls.
4. Document route params, query params, guards, visible user actions, data dependencies, and shared state.

### React / Vite / SPA

1. Read `package.json`, `src/main.*`, `src/App.*`, router setup, and provider setup.
2. Map routes from React Router config or route objects.
3. Read page components, data hooks, state modules, and API clients.
4. Document render conditions, forms, mutations, query/cache behavior, auth gates, and navigation flows.

### Next.js

1. Determine App Router (`app/`) vs Pages Router (`pages/`).
2. Map routes from file structure, dynamic segments, layouts, loading/error boundaries, API routes, and middleware.
3. Distinguish server components, client components, server actions, route handlers, and data fetching.
4. Document page purpose, params, metadata, server/client boundaries, cache/revalidation behavior, and API dependencies.

### Nuxt

1. Read `nuxt.config.*`, `app.vue`, `pages`, `layouts`, `middleware`, `plugins`, and `composables`.
2. Map file-based routes and middleware.
3. Document page purpose, params, data composables, runtime config, auth assumptions, and cross-page state.

### uni-app / Vue Multi-Platform

1. Read `package.json`, `src/pages.json`, `src/manifest.json`, `src/main.*`, router helpers, and store setup.
2. Treat `pages`, `subPackages`, and `tabBar` in `pages.json` as the route source of truth.
3. Note platform scripts and conditional compilation such as `#ifdef`, `#ifndef`, `MP-WEIXIN`, `APP`, `H5`, and custom build names.
4. For important pages, read the `.vue`, local `components`, `options.config.js`, Pinia store usage, navigation calls, and API calls through hooks/helpers.
5. Document login/auth meta, tab/page entry behavior, mini-program/app/H5 differences, share behavior, payment behavior, and deep-link/webview bridges when present.

## Recommended Frontend Output Files

Use these files unless the user gives a different structure:

```text
frontend/
  entrypoints.md
  routes.md
  pages/<domain-or-route>.md
  components.md
  state-management.md
api-dependencies/
  frontend-api-map.md
product/
  user-flows.md
  optimization-opportunities.md
```

For large apps, group page docs by business domain instead of creating one file per tiny route.

## Page Doc Checklist

Each page/domain doc should capture:

- route path, source file, title, layout/shell, tab/subpackage placement
- purpose in product language
- visible sections, filters, forms, modals, tabs, lists, charts, uploads, payments, sharing
- user actions and navigation outcomes
- auth/role/permission assumptions and route guards
- route params and query params
- data dependencies: API endpoints, hooks, services, stores, local storage, feature flags
- important components and cross-page shared state
- loading, empty, error, pagination, refresh, and optimistic-update behavior
- platform-specific behavior for web/app/mini-program when visible
- confirmed behavior, inferred behavior, and open questions

## API Dependency Mapping

Frontend-only repos can still produce useful API documentation, but label it clearly as client-side evidence.

For each API or endpoint string, document:

- endpoint/method when inferable
- source file and calling page/component
- request params/body fields visible in code
- response fields used by the UI
- side effects visible to the user
- auth/session assumptions from interceptors or request helpers
- unknowns that require backend confirmation

## State Management Mapping

Document stores by business responsibility:

- store name and file
- persisted vs in-memory state
- key state fields and actions
- pages/components that read or write it
- external effects such as API calls, storage, login/session, payment, analytics, or socket events
- risks: duplicated state, unclear ownership, stale cache, hidden coupling

## Optimization Heuristics

Look for:

- oversized pages mixing UI, API, state, and product rules
- repeated request logic or endpoint strings across pages
- business rules hidden inside templates
- route guards or auth checks that differ between platforms
- missing empty/error/loading states
- weak observability around important funnels
- components that are generic in name but domain-specific in behavior
- pages with many side effects but no clear state owner

Always ground recommendations in file evidence and mark guesses as inference.
