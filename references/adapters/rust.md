# Rust Adapter

Use for Rust services, CLIs, and libraries.

## Detect

- `Cargo.toml`, `Cargo.lock`
- Axum: `Router::new`, `.route(`, `get(`, `post(`
- Actix Web: `App::new`, `.service`, `#[get]`, `#[post]`
- Rocket: `#[get]`, `#[post]`, `routes!`
- Diesel/SQLx: `diesel`, `sqlx`, `migrations`

## Read Order

1. `Cargo.toml`
2. `src/main.rs`, `src/lib.rs`, `bin/*`
3. router setup or macro routes
4. handlers
5. domain/service modules
6. persistence layer and migrations
7. tests

## Notes

- Macros can hide route registration; prefer explicit macro attributes and router builders as evidence.
- For libraries, document public modules, exported types, traits, and examples instead of forcing backend docs.

