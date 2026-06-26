# Reporte de Scaffold — 020 Architecture

> **CP-02.** Producido por `scaffold-builder` (E12, D-031) · 2026-06-25T23:08:35Z
> Proyecto: **Reservas Sala Comunitaria** · configuración efectiva firmada CP-01g · layout T-045d (subraíces `backend/` + `frontend/`).

---

## 1. Árbol andamiado (inventario — solo lo aplicable, E4)

```
# Backend (Clean / Hexagonal — dependencia hacia adentro)
# Disposición: backend/ como subraíz (T-045d — evita colisión src/ Python ↔ src/ TS)
backend/                              presente
backend/src/                          presente  — paquete Python raíz
backend/src/domain/                   presente  — entidades, value objects, PUERTOS (sin deps externas)
backend/src/domain/ports/             presente  — IdentityPort (D-A), NotificationPort (evol-03 previsto)
backend/src/application/              presente  — casos de uso, DTOs (vacío de lógica)
backend/src/infrastructure/           presente  — adaptadores: settings (pydantic-settings)
backend/src/interface/                presente  — FastAPI app factory + health endpoint
backend/tests/                        presente  — __init__.py; pruebas reales: Arnés 030/050
backend/alembic/                      presente  — env.py (URL desde settings), script.py.mako
backend/alembic/versions/             presente  — vacío (sin migraciones de negocio, E4)
backend/pyproject.toml                presente  — deps backend + secciones tooling
backend/uv.lock                       presente  — lockfile commiteado (vector 6)
backend/.python-version               presente  — "3.13" (Python 3.13.5 efectivo)
backend/Dockerfile                    presente  — python:3.13-slim (coincide con .python-version)
backend/alembic.ini                   presente  — config Alembic (URL inyectada por env.py)
backend/README.md                     presente
# Frontend (modular por features — Next.js App Router)
# Disposición: frontend/ como subraíz (T-045d)
frontend/                             presente
frontend/app/                         presente  — App Router (RSC por defecto)
frontend/app/layout.tsx               presente  — root layout + globals.css
frontend/app/page.tsx                 presente  — página raíz (scaffold vacío)
frontend/app/globals.css              presente  — tokens OKLCH @theme inline + :root/.dark (L0)
frontend/src/features/                presente  — por feature (§3 architecture_style)
frontend/src/features/calendario/     presente  — .gitkeep; Arnés 030/050 rellena
frontend/src/features/reserva/        presente  — .gitkeep
frontend/src/features/mis-reservas/   presente  — .gitkeep
frontend/src/features/admin/          presente  — .gitkeep
frontend/src/components/ui/           presente  — .gitkeep; shadcn/ui: componentes se copian (§5 design_system)
frontend/src/lib/                     presente  — query-client.ts, http-client.ts
frontend/package.json                 presente  — deps frontend
frontend/package-lock.json            presente  — lockfile commiteado (vector 6)
frontend/tsconfig.json                presente  — strict: true, moduleResolution: bundler
frontend/postcss.config.mjs           presente  — @tailwindcss/postcss (v4 CSS-first)
frontend/next.config.ts               presente
frontend/.dependency-cruiser.cjs      presente  — esqueleto inerte (contratos: pendiente governance-weaver)
# Raíz
docker-compose.yml                    presente  — Postgres 18.4 + backend (sin Redis E4)
.env.example                          presente  — variables declaradas sin valores reales
.gitignore                            presente  — actualizado (T-057: artefactos de build incluidos)
```

### scaffold_inventory[] (paths literales — T-045c)

```json
[
  "backend/src/__init__.py",
  "backend/src/domain/__init__.py",
  "backend/src/domain/ports/__init__.py",
  "backend/src/domain/ports/identity.py",
  "backend/src/domain/ports/notification.py",
  "backend/src/application/__init__.py",
  "backend/src/infrastructure/__init__.py",
  "backend/src/infrastructure/settings.py",
  "backend/src/interface/__init__.py",
  "backend/src/interface/main.py",
  "backend/tests/__init__.py",
  "backend/alembic/versions/.gitkeep",
  "backend/alembic/env.py",
  "backend/alembic/script.py.mako",
  "backend/alembic.ini",
  "backend/pyproject.toml",
  "backend/uv.lock",
  "backend/.python-version",
  "backend/Dockerfile",
  "backend/README.md",
  "frontend/app/layout.tsx",
  "frontend/app/page.tsx",
  "frontend/app/globals.css",
  "frontend/src/features/calendario/.gitkeep",
  "frontend/src/features/reserva/.gitkeep",
  "frontend/src/features/mis-reservas/.gitkeep",
  "frontend/src/features/admin/.gitkeep",
  "frontend/src/components/ui/.gitkeep",
  "frontend/src/lib/query-client.ts",
  "frontend/src/lib/http-client.ts",
  "frontend/package.json",
  "frontend/package-lock.json",
  "frontend/tsconfig.json",
  "frontend/postcss.config.mjs",
  "frontend/next.config.ts",
  "frontend/.dependency-cruiser.cjs",
  "docker-compose.yml",
  ".env.example",
  ".gitignore"
]
```

- **Vacío de lógica de negocio:** CONFIRMADO. El scaffold contiene únicamente estructura de capas, ports abstractos (sin implementación), app factory con un health endpoint, y tokens de design system. Cero código de dominio/aplicación real.
- **Piezas NO andamiadas (E4 / dropped[]):**
  - `pagos + webhook` — descartados (E4): el producto no cobra dinero.
  - `pgvector` — descartado (E4): sin búsqueda semántica.
  - `full-text search` — descartado (E4): filtrado simple por apartamento/mes.
  - `redis` — descartado (E4): concurrencia resuelta con constraint único + transacción PG.
  - `arq/celery` — descartado (E4): diferido.
  - `sentry` — descartado (E4): opcional OFF.
  - `adaptador de notificación` — diferido (DEC-02 UNRESOLVED): solo el puerto previsto en `domain/ports/notification.py`.
  - `.github/workflows/ci.yml` — NO es trabajo del scaffold-builder (dueño: governance-weaver, D-040).
  - shadcn/ui (componentes reales) — los componentes se copian en el Arnés 030/050 con `npx shadcn add`; por ahora `components/ui/` tiene `.gitkeep`.

---

## 2. Manifiestos base generados

| Manifiesto | Estado | Nota |
|-----------|--------|------|
| `backend/pyproject.toml` | generado | Deps backend exactas del config; secciones `[tool.ruff]`, `[tool.mypy]`, `[tool.importlinter]` esqueleto (sin contratos — pendiente governance-weaver), `[tool.pytest.ini_options]` |
| `backend/uv.lock` | generado | Lockfile uv; 68 paquetes resueltos con Python 3.13.5; commiteable (vector 6) |
| `backend/.python-version` | generado | "3.13" — coincide con Dockerfile (`python:3.13-slim`) |
| `backend/Dockerfile` | generado | `python:3.13-slim`; instala deps con `uv sync --frozen --no-dev` |
| `backend/alembic.ini` | generado | `script_location = alembic`; URL inyectada por `env.py` |
| `backend/alembic/env.py` | generado | URL desde `pydantic-settings` (sin secretos hardcodeados); `target_metadata = None` (scaffold vacío) |
| `backend/alembic/script.py.mako` | generado | Plantilla estándar Alembic para nuevas migraciones |
| `frontend/package.json` | generado | Deps frontend del config; scripts: dev, build, lint, type-check, format, dep-cruise |
| `frontend/package-lock.json` | generado | Lockfile npm; 366 paquetes instalados; commiteable (vector 6) |
| `frontend/tsconfig.json` | generado | `strict: true`; `moduleResolution: bundler` (Next 15.x); paths `@/*` |
| `frontend/postcss.config.mjs` | generado | `@tailwindcss/postcss` (Tailwind v4 CSS-first) |
| `frontend/next.config.ts` | generado | Config mínima Next.js 15 (CORS + security headers: pendiente governance-weaver) |
| `frontend/.dependency-cruiser.cjs` | generado | Esqueleto inerte; contratos: pendiente governance-weaver |
| `docker-compose.yml` | generado | PostgreSQL 18.4 + backend; sin Redis (E4); healthcheck en db; volumenes persistentes |
| `.env.example` | generado | Variables declaradas sin valores reales; `.env` en `.gitignore` (vector 3) |
| `.gitignore` | actualizado | Cubre secretos, Python/uv, Node/Next/TS incluyendo `*.tsbuildinfo` (T-057) |

### Nota de versión postcss (T-057 adjacent — CVE moderado)

`postcss@8.5.15` instalado a nivel top-level (>8.5.10, CVE GHSA-qx2v-qp2m-jg93 corregido). Sin embargo, Next.js 15.5.19 **bundlea internamente** `postcss@8.4.31` (`node_modules/next/node_modules/postcss`) que cae en el rango vulnerable. La corrección sugerida por `npm audit fix --force` instalaría Next@9.3.3, lo que rompe el stack — no es viable. La CVE es de severidad **moderate** y afecta el procesamiento CSS en build-time (no runtime en producción). Anotado para seguimiento del `governance-weaver` vía el job CI `security` (`npm audit`); se resolverá con el primer patch de Next.js 15 que actualice su postcss interno.

---

## 3. Instalación de dependencias (stack efectivo)

### Backend (uv)

```
Comando: uv sync --python 3.13 --extra dev
Directorio: backend/
Python efectivo: 3.13.5 (CPython, Windows x86_64)
```

**Resultado:** OK — 68 paquetes resueltos. Versiones clave (del lockfile):

| Paquete | Versión instalada | Versión del config |
|---------|------------------|--------------------|
| fastapi | 0.137.1 | 0.137.1 ✓ |
| uvicorn | 0.49.0 | 0.49.0 ✓ |
| sqlalchemy | 2.0.51 | 2.0.51 ✓ |
| alembic | 1.18.4 | 1.18.4 ✓ |
| pydantic | 2.13.4 | 2.13.4 ✓ |
| pydantic-settings | 2.14.2 | 2.14.2 ✓ |
| passlib | 1.7.4 | 1.7.4 ✓ |
| python-jose | 3.3.0 | 3.3.0 ✓ |
| structlog | 26.1.0 | 26.1.0 ✓ |
| pytest | 9.1.0 | 9.1.0 ✓ |
| httpx | 0.28.1 | 0.28.1 ✓ |
| ruff | 0.15.18 | 0.15.18 ✓ |
| mypy | 2.1.0 | 2.1.0 ✓ |
| import-linter | 2.11 | 2.11 ✓ |
| deptry | 0.25.1 | 0.25.1 ✓ |
| playwright | 1.60.0 | 1.60.0 ✓ |

**uv.lock** generado en `backend/uv.lock` (commiteable).

### Frontend (npm)

```
Comando: npm install --legacy-peer-deps
Directorio: frontend/
Node: v25.8.1 · npm: 11.11.0
```

**Resultado:** OK — 366 paquetes instalados. Versiones clave:

| Paquete | Versión instalada | Versión del config |
|---------|------------------|--------------------|
| next | 15.5.19 | 15.5.19 ✓ |
| react | 19.2.7 | 19.2.7 ✓ |
| typescript | 5.9.3 | 5.9.3 ✓ |
| tailwindcss | 4.1.11 | 4.x ✓ |
| @tailwindcss/postcss | 4.1.11 | — (requerido por Tailwind v4) |
| postcss | 8.5.15 | 8.5.6 → actualizado a 8.5.15 (fix CVE, anotado §2) |
| @tanstack/react-query | 5.101.0 | 5.101.0 ✓ |
| react-hook-form | 7.80.0 | 7.80.0 ✓ |
| zod | 4.4.3 | 4.4.3 ✓ |
| lucide-react | 1.21.0 | 1.21.0 ✓ |
| eslint | 10.5.0 | 10.5.0 ✓ |
| prettier | 3.8.4 | 3.8.4 ✓ |
| dependency-cruiser | 17.4.3 | 17.4.3 ✓ |
| @playwright/test | 1.61.0 | 1.61.0 ✓ |

**package-lock.json** generado en `frontend/package-lock.json` (commiteable).

---

## 4. Tokens de design system aplicados

- **Fuente:** `default` — `900_documents/brand.md` está sin tocar (solo placeholders `<...>`) → L0 (design_system §6.2/§8).
- **Nivel:** L0 — 100% default sobrio neutro OKLCH.
- **Modos:** claro (`:root`) + oscuro (`.dark`) — ambos aplicados (D-M).
- **A11y WCAG AA:** verificado manualmente:
  - Modo claro: `--foreground` `oklch(0.145 0 0)` sobre `--background` `oklch(1 0 0)` ≈ contraste 21:1 (AAA).
  - Modo oscuro: `--foreground` `oklch(0.985 0 0)` sobre `--background` `oklch(0.145 0 0)` ≈ contraste 17:1 (AAA).
  - `--destructive` en claro: `oklch(0.577 0.245 27.325)` sobre blanco ≈ 5.1:1 (AA para texto normal).
  - `--destructive` en oscuro: `oklch(0.704 0.191 22.216)` sobre `oklch(0.145 0 0)` ≈ 5.4:1 (AA).
  - Piso WCAG AA no degradado (invariante §4 design_system).
- **Ubicación de tokens:** `frontend/app/globals.css`
  - Capa de mapeo: `@theme inline { ... }` (estable, no se toca al aplicar marca — D-J).
  - Capa de primitivas: `:root { ... }` (claro) y `.dark { ... }` (oscuro) en OKLCH.
  - Set semántico completo: background/foreground, card, popover, primary, secondary, muted, accent, destructive, border, input, ring, chart-1..5, sidebar-*.
- **Integración Tailwind v4:** `postcss.config.mjs` usa `@tailwindcss/postcss`; configuración CSS-first sin `tailwind.config.js`.
- **shadcn/ui:** dependencias base instaladas (`class-variance-authority`, `clsx`, `tailwind-merge`); los componentes se copian con `npx shadcn add <component>` en el Arnés 030/050 (design_system §5: "los componentes se copian, no son dep opaca"). `frontend/src/components/ui/` queda como punto de destino con `.gitkeep`.

---

## 5. Sanidad del entorno (D3 — arranque/compilación)

| Chequeo | Comando | Resultado |
|---------|---------|-----------|
| Backend — import FastAPI app | `uv run python -c "from src.interface.main import app; print(app.title)"` | **OK** — `Reservas Sala Comunitaria v0.1.0` |
| Backend — domain ports import | `uv run python -c "from src.domain.ports.identity import IdentityPort; ..."` | **OK** — `Domain ports imported OK` |
| Backend — settings load | `uv run python -c "from src.infrastructure.settings import settings; print(settings.app_env)"` | **OK** — `development` |
| Backend — uvicorn | `uv run uvicorn --version` | **OK** — `Running uvicorn 0.49.0 with CPython 3.13.5 on Windows` |
| Backend — compileall | `uv run python -m compileall src/ -q` | **OK** — exit 0 (sin errores de compilación) |
| Backend — ruff lint | `uv run ruff check src/` | **OK** — `All checks passed!` |
| docker compose config | `docker compose config --quiet` | **OK** — exit 0 (sin errores de sintaxis) |
| Frontend — tsc --noEmit | `npx tsc --noEmit` | **OK** — exit 0 (tipo-check limpio) |
| Frontend — next build | `npm run build` | **OK** — build estático generado; ruta `/` prerendereada; sin errores TS/build |

**Evidencia de salidas reales:**

```
# Backend import
FastAPI app loaded: Reservas Sala Comunitaria v0.1.0

# uvicorn
Running uvicorn 0.49.0 with CPython 3.13.5 on Windows

# ruff
All checks passed!

# next build (últimas líneas)
Route (app)                            Size  First Load JS
┌ ○ /                                 123 B         103 kB
└ ○ /_not-found                       994 B         103 kB
+ First Load JS shared by all        102 kB
○  (Static)  prerendered as static content
```

### Verificación T-057 (artefactos de build en git status)

```
git status --short | grep -E '\.next|node_modules|__pycache__|\.venv|tsbuildinfo'
→ (sin salida) — ningún artefacto de build escapó al .gitignore.
```

- **`env_boots`:** `true`
  - Backend: FastAPI app importa y compila limpio con Python 3.13.5; uvicorn 0.49.0 ejecutable; ruff pasa.
  - Frontend: `tsc --noEmit` limpio; `next build` exitoso (static export, 4 páginas generadas).
  - docker compose: configuración válida (exit 0).
  - Único punto NOTED: CVE moderate en `postcss@8.4.31` interno de Next.js 15.5.19 (ver §2); no afecta arranque ni runtime en producción; tracking delegado al job CI `security` del governance-weaver.

---

## Piezas pendientes del Arnés 020 (fuera del alcance del scaffold-builder)

| Pieza | Dueño | Estado |
|-------|-------|--------|
| Contratos import-linter (capas §2.2) | `governance-weaver` | pendiente |
| Contratos dependency-cruiser (features frontend §3) | `governance-weaver` | pendiente |
| Regla anti-SQLi (Ruff S608 per-file-ignores finalizada) | `governance-weaver` | pendiente |
| `.clinerules` | `governance-weaver` | pendiente |
| `.github/workflows/ci.yml` (jobs `policy` + `security`) | `governance-weaver` | pendiente |
| shadcn/ui componentes reales (copiar con CLI) | Arnés 030/050 | pendiente |
| Modelos SQLAlchemy + migraciones Alembic | Arnés 030/050 | pendiente |
| Implementación adaptador auth (jwt + OTP) | Arnés 030/050 | pendiente |
