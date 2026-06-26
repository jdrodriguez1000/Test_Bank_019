# Backend — Reservas Sala Comunitaria

Scaffold base generado por el Arnés 020 (Architecture) del motor CADEN.
Stack: Python 3.13 / FastAPI 0.137.1 / SQLAlchemy 2.0.51 / Alembic 1.18.4 / uv

## Inicio rápido

```bash
# Instalar dependencias (desde backend/)
uv sync --extra dev

# Arrancar el servidor de desarrollo
uv run uvicorn src.interface.main:app --reload --port 8000

# Levantar la DB (desde la raíz del proyecto)
docker compose up db -d

# Correr migraciones
uv run alembic upgrade head

# Tests
uv run pytest
```

## Estructura (Clean / Hexagonal — §2.1)

```
backend/
  src/
    domain/          # Entidades, value objects, PUERTOS (sin FastAPI/SQLAlchemy)
    application/     # Casos de uso, DTOs
    infrastructure/  # Adaptadores: repos SQLAlchemy, settings, auth adapter
    interface/       # FastAPI: routers, schemas Pydantic, app factory
  tests/
  alembic/           # Migraciones versionadas (Alembic)
```

> El governance-weaver añadirá los contratos de import-linter y las reglas de Ruff en la siguiente fase.
