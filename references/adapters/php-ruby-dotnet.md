# PHP, Ruby, and .NET Adapter

Use for Laravel, Rails, and ASP.NET Core projects.

## Laravel

Detect:

- `composer.json`, `artisan`, `routes/web.php`, `routes/api.php`
- controllers under `app/Http/Controllers`
- models under `app/Models`
- migrations under `database/migrations`

Read routes first, then controllers, requests/resources, services, models, migrations, tests.

## Rails

Detect:

- `Gemfile`, `config/routes.rb`, `app/controllers`, `app/models`, `db/migrate`

Read `config/routes.rb`, controllers, serializers/views, models, migrations, tests.

## ASP.NET Core

Detect:

- `.csproj`, `Program.cs`, `Startup.cs`
- `[ApiController]`, `[Route]`, `[HttpGet]`, `[HttpPost]`
- Entity Framework: `DbContext`, `DbSet`, migrations

Read startup/config, controllers/minimal APIs, DTOs, services, DbContext/entities, migrations, tests.

