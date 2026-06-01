# Go Adapter

Use for Go backends, CLIs, and services.

## Detect

- `go.mod`, `go.sum`
- Gin: `gin.Default`, `gin.New`, `.GET(`, `.POST(`, `.Group(`
- Echo: `echo.New`, `.GET(`, `.POST(`
- Fiber: `fiber.New`, `.Get(`, `.Post(`
- Chi: `chi.NewRouter`, `.Route(`, `.Get(`, `.Post(`
- Gorm: `gorm.Model`, `gorm.Open`, struct tags
- SQL migrations: `migrations/*.sql`, `goose`, `golang-migrate`

## Read Order

1. `go.mod`
2. `main.go` and `cmd/*`
3. router setup
4. handlers/controllers
5. service/usecase layer
6. repository/dao layer
7. models/entities and migrations
8. tests

## Notes

- Route groups often define prefixes and middleware; document inherited behavior as inference unless explicitly resolved.
- Struct tags provide useful JSON and DB field evidence.
- Generated code should be identified and not over-documented unless it is the public API.

