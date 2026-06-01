# Python Adapter

Use for Python backends and services.

## Detect

- `pyproject.toml`, `requirements.txt`, `setup.py`, `Pipfile`
- Flask: `Blueprint(`, `@app.route`, `@blueprint.route`
- FastAPI: `FastAPI(`, `APIRouter(`, `@router.get`, `@app.post`
- Django: `urls.py`, `urlpatterns`, `models.Model`, `views.py`, `serializers.py`
- SQLAlchemy: `db.Model`, `declarative_base`, `Column(`
- Alembic: `migrations/env.py`, `migrations/versions/*.py`

## Read Order

1. dependency manifest
2. app bootstrap and settings
3. route registration files
4. forms/schemas/serializers
5. services/use cases
6. models and migrations
7. tests

## Notes

- Flask decorators often carry auth, CSRF, and rate limit signals.
- FastAPI type hints and Pydantic classes are strong request/response evidence.
- Django URL configuration is often more authoritative than view file names.

