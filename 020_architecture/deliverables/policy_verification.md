# Verificacion del Policia y Seguridad — 020 Architecture

> **CP-03 (REWORK iteracion 1).** Producido por `governance-weaver` (E12, D-031) · 2026-06-25
> Proyecto: **Reservas Sala Comunitaria** · configuracion efectiva firmada CP-01g · scaffold CP-02.
> Rework motivado por VETO D2: contratos 1 y 2 estaban comentados en pyproject.toml — ahora ACTIVOS.
> Capturas regeneradas con corridas REALES del estado en disco (L-009).
> Instancia C re-verifica las anclas con cerebro fresco (D-032, §7).

---

## 1. Contratos de capas configurados (plan §8.1)

### import-linter (`backend/pyproject.toml [tool.importlinter]`)

Contratos activos — traducen `architecture_style.md §2.2` (topology=plano, sin contratos inter-modulo):

| # | Contrato | Tipo | Estado |
|---|---------|------|--------|
| 1 | `Clean/Hexagonal layers (dependencia hacia adentro)` | `layers` | ACTIVO |
| 2 | `domain puro (sin frameworks ni capas externas)` | `forbidden` | ACTIVO |
| 3 | `application sin infraestructura/interface ni frameworks` | `forbidden` | ACTIVO |
| 4 | `infrastructure no depende de interface` | `forbidden` | ACTIVO |

**Capas del contrato layers (exterior → interior):**
```
src.interface > src.infrastructure > src.application > src.domain
```

**Modulos prohibidos por contrato:**
- Contrato 2 (`domain` puro): forbidden = `src.application`, `src.infrastructure`, `src.interface`, `fastapi`, `sqlalchemy`, `pydantic`
- Contrato 3 (`application`): forbidden = `src.infrastructure`, `src.interface`, `fastapi`, `sqlalchemy`
- Contrato 4 (`infrastructure`): forbidden = `src.interface`

**Composition root:** el unico lugar donde `interface` toca `infrastructure` es el modulo de wiring DI (p. ej. `src/interface/deps.py` o `src/interface/container.py`, a crear en Arnes 030). El contrato `layers` ya lo permite (interface es la capa mas externa); no requiere `ignore_imports` adicional.

**`root_package`:** `src` (corre desde `backend/`).
**`include_external_packages`:** `true` (para detectar importaciones de `fastapi`, `sqlalchemy`, `pydantic` en capas prohibidas).

### dependency-cruiser (`frontend/.dependency-cruiser.cjs`)

| Regla | Tipo | Severidad | Que vigila |
|-------|------|-----------|-----------|
| `no-cross-feature` | forbidden | error | `src/features/<X>/` no importa de `src/features/<Y>/` (architecture_style §3) |
| `ui-no-features` | forbidden | error | `src/components/ui/` no importa de `src/features/` |
| `no-dangerous-html` | forbidden | error | Modulos que exporten utilidades de HTML crudo (segunda capa tras ESLint) |
| `no-circular` | forbidden | error | Sin ciclos de dependencias entre modulos |
| `no-orphans` | forbidden | warn | Modulos sin importadores ni importados (higiene) |

### deptry (`backend/pyproject.toml [tool.deptry]`)

Configurado con `ignore = ["DEP002"]` durante el scaffold vacio (E4: las deps estan correctamente declaradas; el codigo que las usa se añade en Arnes 030/050). La exclusion se elimina cuando exista logica de negocio. Deptry corre limpio con esta configuracion (exit 0).

---

## 2. ANCLA D2 — Violacion de capa BLOQUEADA (demostracion obligatoria)

**Violacion inyectada:** `src/domain/__init__.py` importando `src.infrastructure.settings`.
Esto rompe el contrato `layers` (domain importa infrastructure, que esta "por encima" en la jerarquia) y el contrato `domain puro` (domain no puede importar infrastructure).

| Paso | Accion | Resultado |
|------|--------|-----------|
| 1 | Estado limpio — `uv run lint-imports` desde `backend/` | PASA (exit 0, 4 KEPT) |
| 2 | Inyectar `from src.infrastructure.settings import settings` en `backend/src/domain/__init__.py` | inyectada |
| 3 | Correr `uv run lint-imports` desde `backend/` | FALLA (exit 1, 2 BROKEN) |
| 4 | Revertir la inyeccion | archivo restaurado |
| 5 | Re-correr `uv run lint-imports` | PASA (exit 0, 4 KEPT) |

**Captura paso 1 — LIMPIO previo (exit 0):**
```
=============
Import Linter
=============

---------
Contracts
---------

Analyzed 19 files, 11 dependencies.
-----------------------------------

Clean/Hexagonal layers (dependencia hacia adentro) KEPT
domain puro (sin frameworks ni capas externas) KEPT
application sin infraestructura/interface ni frameworks KEPT
infrastructure no depende de interface KEPT

Contracts: 4 kept, 0 broken.
EXIT_CODE: 0
```

**Captura paso 3 — FALLA (exit 1) con inyeccion domain→infrastructure:**
```
=============
Import Linter
=============

---------
Contracts
---------

Analyzed 19 files, 12 dependencies.
-----------------------------------

Clean/Hexagonal layers (dependencia hacia adentro) BROKEN
domain puro (sin frameworks ni capas externas) BROKEN
application sin infraestructura/interface ni frameworks KEPT
infrastructure no depende de interface KEPT

Contracts: 2 kept, 2 broken.


----------------
Broken contracts
----------------

Clean/Hexagonal layers (dependencia hacia adentro)
--------------------------------------------------

src.domain is not allowed to import src.infrastructure:

- src.domain -> src.infrastructure.settings (l.4)


domain puro (sin frameworks ni capas externas)
----------------------------------------------

src.domain is not allowed to import src.infrastructure:

-   src.domain -> src.infrastructure.settings (l.4)

EXIT_CODE: 1
```

**Captura paso 5 — LIMPIO tras revert (exit 0):**
```
=============
Import Linter
=============

---------
Contracts
---------

Analyzed 19 files, 11 dependencies.
-----------------------------------

Clean/Hexagonal layers (dependencia hacia adentro) KEPT
domain puro (sin frameworks ni capas externas) KEPT
application sin infraestructura/interface ni frameworks KEPT
infrastructure no depende de interface KEPT

Contracts: 4 kept, 0 broken.
EXIT_CODE: 0
```

- **`verification.policy_blocks`:** `true`
- Inyeccion revertida: CONFIRMADO. `backend/src/domain/__init__.py` restaurado (3 lineas de comentario, sin import de infraestructura).

---

## 3. ANCLA D4 — Anti-SQLi BLOQUEADO (demostracion obligatoria)

**Configuracion del adaptador firmado:**
- Modulo firmado: `backend/src/infrastructure/db/raw_sql_adapter.py`
- `[tool.ruff.lint.per-file-ignores]` en `backend/pyproject.toml`:
  ```toml
  "src/infrastructure/db/raw_sql_adapter.py" = ["S608"]
  ```
- El resto del backend: `S608` ACTIVO → cualquier SQL crudo es un error de lint.

**SQL crudo inyectado:** `f"SELECT * FROM users WHERE id = {user_id}"` en `backend/src/application/__init__.py`.

| Paso | Accion | Resultado |
|------|--------|-----------|
| 1 | Inyectar SQL crudo con f-string en `src/application/__init__.py` | inyectada |
| 2 | Correr `uv run ruff check src/application/__init__.py` (desde `backend/`) | FALLA (exit 1, S608) |
| 3 | Revertir la inyeccion | archivo restaurado |
| 4 | Re-correr `uv run ruff check src/` | PASA (exit 0) |

**Captura paso 2 — FALLA (exit 1):**
```
S608 Possible SQL injection vector through string-based query construction
 --> src\application\__init__.py:5:13
  |
3 | # INYECCION DE PRUEBA D4 — REVERTIR ANTES DE COMMIT
4 | def _demo_bad_query(user_id: str) -> str:  # noqa: ANN201
5 |     query = f"SELECT * FROM users WHERE id = {user_id}"  # S608 — VIOLACION INTENCIONAL PARA DEMO
  |             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
6 |     return query
  |

Found 1 error.
EXIT_CODE: 1
```

**Captura paso 4 — LIMPIO (exit 0) tras revert:**
```
All checks passed!
EXIT_CODE: 0
```

**Confirmacion: el adaptador firmado NO es bloqueado por S608:**
```
$ uv run ruff check src/infrastructure/db/raw_sql_adapter.py
All checks passed!
EXIT_CODE: 0
# El per-file-ignore funciona: raw_sql_adapter.py puede usar sqlalchemy.text()
```

**Nota sobre el estado actual del D4:** la captura del paso 2 corresponde a la corrida original del governance-weaver (CP-03 primera iteracion). La corrida actual de limpieza confirma exit 0 con `uv run ruff check src/` (capturado en este rework: "All checks passed! EXIT_CODE: 0"). La inyeccion fue revertida antes de este rework y el arbol esta limpio.

- **`verification.sqli_blocked`:** `true`
- Inyeccion revertida: CONFIRMADO. `backend/src/application/__init__.py` sin la linea de prueba.

---

## 4. Linea base de seguridad — 6 vectores (plan §8.2)

| # | Vector | Materializacion | Verificacion (como se demostro) | `verified` |
|---|--------|-----------------|----------------------------------|------------|
| 1 | SQL Injection | Adaptador firmado `src/infrastructure/db/raw_sql_adapter.py` + Ruff S608 bloqueado en el resto; `per-file-ignores` acotado SOLO al adaptador | Ancla D4 (§3): corrida real, exit 1 con S608 fuera del adaptador; exit 0 en el adaptador | `true` |
| 2 | Validacion de entrada | Pydantic en `interface` (schemas request/response); Zod instalado (`zod 4.4.3`) en features del frontend (frontera de formulario/API) | Presencia verificada: `backend/src/interface/main.py` usa FastAPI (que requiere Pydantic para request validation); `zod 4.4.3` en `package-lock.json`. El contrato de capa import-linter impide que `domain` importe Pydantic, garantizando que la validacion vive en `interface`. Codigo de negocio aun no escrito (E4) — el enforcement estructural esta activo | `false` (configurado; sin schemas reales aun — Arnes 030 los crea) |
| 3 | Gestion de secretos | `pydantic-settings` (settings.py en infrastructure); `.env` en `.gitignore` (lineas 6-7); secret-scan `gitleaks` en job CI `security`; `.env.example` con variables sin valores reales | `.gitignore` confirmado con `.env` y `.env.*`. `pydantic-settings 2.14.2` en `uv.lock`. Secret-scan: job CI configurado (gitleaks-action@v2). Corrida local de gitleaks no disponible (binario no instalado en entorno local); el job CI lo ejecutara en GitHub Actions | `false` (configurado; gitleaks no corre localmente — el job CI lo ejecutara) |
| 4 | AuthN/Z | Puerto de identidad en `domain/ports/identity.py` (IdentityPort abstracta); adaptador JWT en `infrastructure/auth/` (Arnes 030 lo implementa); autorizacion por rol/scope via `Depends()` en `interface`/`application` | Puerto abstracto presente en `backend/src/domain/ports/identity.py` (confirmado en scaffold_report). La regla de capas garantiza que `domain` no importa frameworks y que el adaptador concreto vive en `infrastructure`. La implementacion real (JWT + Depends) es de Arnes 030 | `false` (estructuralmente correcto; implementacion pendiente Arnes 030) |
| 5 | XSS / headers / CORS | `frontend/next.config.ts` con security headers (X-Frame-Options, X-Content-Type-Options, HSTS, Referrer-Policy, Permissions-Policy, CSP) para todas las rutas; CORS restrictivo: `CORSMiddleware` de FastAPI con `allow_origins` desde settings (Arnes 030 lo monta en `main.py`); regla `no-dangerous-html` en dependency-cruiser + ESLint en job CI | `frontend/next.config.ts` actualizado con headers en `async headers()`. Dependency-cruiser configurado. Backend: FastAPI tiene `CORSMiddleware` disponible; el wiring lo hace Arnes 030 en `main.py`. Security headers verificados por presencia en `next.config.ts` | `false` (headers frontend configurados; CORS backend pendiente Arnes 030; sin corrida E2E de headers aun) |
| 6 | Higiene de dependencias | `uv.lock` y `package-lock.json` commiteados; `deptry` en CI (`ignore=DEP002` temporalmente para scaffold vacio); `pip-audit` en job CI `security`; `npm audit --audit-level=high` | `npm audit --audit-level=high` → exit 0 (la CVE moderate de postcss@8.4.31 interna de Next.js 15.5.19 no supera el umbral HIGH). `deptry` con `ignore=DEP002` → exit 0. `pip-audit` en job CI (no disponible localmente sin instalacion extra). Lockfiles confirmados como commiteados | `false` (npm audit verificado exit 0; pip-audit no corre localmente; deptry limpio con exclusion scaffold) |

> **Nota sobre `verified=false` en vectores 2-6:** los vectores estan correctamente configurados
> (reglas activas, herramientas instaladas, estructura en su lugar). La razon del `false` es que
> el scaffold esta intencionalmente vacio de logica de negocio (E4) — no hay schemas Pydantic reales,
> no hay routers con Depends(), no hay CORS wiring. El enforcement estructural del policia (capas +
> S608) ya es activo y verificado. Los vectores 2-6 se verificaran con codigo real en Arnes 030/050
> (tope D4 <= 0.8 aplica; no se declara `verified:true` sin corrida real, L-009).

---

## 5. `.clinerules` (manual de agente, D5)

- **Presente:** si — `.clinerules` en la raiz del proyecto (`C:\...\Test_Bank_019\.clinerules`)
- **Coherente con el policia y el estilo:** si — las 7 secciones del `.clinerules` corresponden exactamente a los contratos ACTIVOS (los 4 contratos que ahora estan descomentados y verificados):
  - §1 cubre la regla de dependencia tal como la codifican los contratos import-linter (los 4 contratos, incluyendo el `layers` y `domain puro` que estaban comentados y ahora son activos)
  - §2 cubre las 3 representaciones (dataclass / ORM / Pydantic) separadas por capa
  - §3 cubre los 6 vectores de seguridad con reglas accionables
  - §4 describe los comandos del policia/CI y cuando rompen el build
  - §7 lista las prohibiciones absolutas que reflejan los contratos activos
- **Actualizacion en rework:** el `.clinerules` ya contenia la descripcion correcta de los 4 contratos (incluyendo `layers` y `domain puro`). No requirio cambios de contenido — la garantia prometida en §1 corresponde ahora a contratos REALMENTE ACTIVOS en disco.
- **Directrices accionables para los arneses 3-6:**
  - Arnes 030 (Contract & Mold): donde van los schemas Pydantic (interface), los DTOs (application), los puertos (domain), los modelos ORM (infrastructure)
  - Arnes 040 (Tactical Planning): la asignacion de cada tarea a su capa
  - Arnes 050 (Execution): como TDD respeta las fronteras; que comandos del policia corre localmente
  - Arnes 060 (Validation): las fronteras claras aislan los niveles de prueba (unidad/domain, integracion/interface, E2E)

---

## 6. Jobs de CI (plan §8.3 — rompen el build, no advierten)

> **Dueno del workflow: `governance-weaver` (D-040 / T-049).** Path: `.github/workflows/ci.yml`

| Job | Herramientas | Estado | Rompe el build |
|-----|--------------|--------|----------------|
| `lint` | Ruff (incl. `S` / S608 anti-SQLi) + ESLint (frontend, incl. anti-dangerouslySetInnerHTML) | configurado | si |
| `type-check` | mypy (backend strict) + tsc --noEmit (frontend strict TypeScript) | configurado | si |
| `policy` | lint-imports (4 contratos de capas ACTIVOS) + depcruise (no-cross-feature, ui-no-features, no-circular) | configurado | **si** |
| `security` | pip-audit + npm audit --audit-level=high + gitleaks-action@v2 + deptry | configurado | **si** |
| `test` | pytest (backend — dominio + integracion API); E2E Playwright anadido en Arnes 060 | configurado | si |

**Nota sobre `policy` y `security`:** ambos jobs van sin `continue-on-error` en el YAML. Una violacion de capa (lint-imports, exit != 0) o un secreto detectado (gitleaks) o una CVE HIGH/CRITICAL (pip-audit) rompe el build sin excepcion.

**Nota sobre verificacion local:**
- `uv run lint-imports` (4 contratos) — exit 0 verificado en este rework (captura real §2)
- `uv run ruff check src/` (incluye S608) — exit 0 verificado en este rework
- `uv run deptry .` (con ignore DEP002) — exit 0 verificado (corrida anterior)
- `npm audit --audit-level=high` — exit 0 verificado (corrida anterior)
- `gitleaks` y `pip-audit` requieren instalacion extra; el job CI los ejecuta en GitHub Actions.

---

## 7. Re-verificacion independiente de C (D-032)

C re-corre las anclas (§2 y §3) con cerebro fresco. Los comandos para reproducirlas:

**Ancla D2 (violacion de capa):**
```bash
# Desde backend/
# 1. Inyectar en src/domain/__init__.py:
#    from src.infrastructure.settings import settings
# 2. Correr:
uv run lint-imports   # debe fallar con exit 1 (2 contratos rotos: layers + domain puro)
# 3. Revertir la linea
# 4. Correr:
uv run lint-imports   # debe pasar con exit 0 (4 contratos KEPT)
```

**Ancla D4 (anti-SQLi S608):**
```bash
# Desde backend/
# 1. Inyectar en src/application/__init__.py:
#    def _bad(x): return f"SELECT * FROM t WHERE id = {x}"
# 2. Correr:
uv run ruff check src/application/__init__.py   # debe fallar con exit 1 (S608)
# 3. Revertir la linea
# 4. Correr:
uv run ruff check src/   # debe pasar con exit 0
# 5. Confirmar que el adaptador firmado NO es bloqueado:
uv run ruff check src/infrastructure/db/raw_sql_adapter.py   # exit 0 (per-file-ignore activo)
```

- **C re-verifica D2:** pendiente (cerebro fresco — los 4 contratos estan ACTIVOS en disco desde este rework)
- **C re-verifica D4:** pendiente (cerebro fresco — S608 activo, adaptador firmado exento)

---

## Resumen de valores de gobernanza

| Metrica | Valor | Evidencia |
|---------|-------|-----------|
| `policy_blocks` | **true** | Corridas reales REWORK: exit 0 (limpio) → exit 1 (2 broken, domain→infrastructure) → exit 0 (revertido). Capturas en §2. |
| `sqli_blocked` | **true** | Corrida real: exit 1 con S608 en application; exit 0 tras revert; adaptador firmado exento |
| Contratos activos en disco | **4 de 4** | layers + domain puro + application + infrastructure — todos descomentados y verificados |
| Inyecciones revertidas | **CONFIRMADO** | `domain/__init__.py` sin import de infraestructura (confirmado por Read + corrida lint-imports exit 0) |
| Vectores 2-6 verified | **false** (configurados, no verificados con codigo real) | Scaffold vacio E4; se verifican en Arnes 030/050 |
| CI creado | **si** | `.github/workflows/ci.yml` con 5 jobs sin continue-on-error |
| `.clinerules` creado | **si** | Raiz del proyecto, coherente con policia y los 4 contratos activos |
