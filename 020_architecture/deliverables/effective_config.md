# Configuración Efectiva — 020 Architecture

> Proyecto: **Reservas Sala Comunitaria** · basado en `roadmap-manifest.json` v1 (11 slices, firmado 2026-06-25).
> Producido por `architecture-adapter` (Modo Inicio, CP-01). Propuesta de stack/estilo efectivo (base
> adaptable D-027) + decisiones abiertas a cerrar en CP-01g. No se andamia nada hasta cerrar el gate (P5).

## 1. Stack efectivo propuesto (base aplicable + adiciones − no aplicables)

| Pieza | Base (referencia) | Propuesta efectiva | Veredicto | Justificación |
|-------|-------------------|--------------------|-----------|---------------|
| Backend lenguaje/framework | python / fastapi | Python 3.13.x / FastAPI 0.137.1 / Uvicorn 0.49.0 | aplica | API de reservas con reglas de negocio reales (topes, ventanas, máquina de estados); tipado + OpenAPI. Piso estable (D-C). |
| Frontend | next / typescript | Next.js 15.5.19 / TypeScript 5.9.3 | aplica | Calendario, "mis reservas", flujo de reserva con normas; App Router + RSC. Piso estable (D-C). |
| DB | postgres 18.4 | PostgreSQL 18.4 (sin extensiones) | aplica | Persistencia de reservas + atomicidad (stab-03). PG18 load-bearing por `uuidv7()` nativo (D-H). |
| ORM / migraciones | SQLAlchemy / Alembic | SQLAlchemy 2.0.51 / Alembic 1.18.4 | aplica | Mapeo estricto ORM↔dominio (D-G estricto) + migraciones versionadas; Unit of Work para la atomicidad de stab-03. |
| Validación / settings | Pydantic / pydantic-settings | Pydantic 2.13.4 / pydantic-settings 2.14.2 | aplica | Schemas API en `interface` + config 12-factor (vector 3 de seguridad). |
| Estilos | Tailwind 4.x | Tailwind CSS 4.x | aplica | Load-bearing del design system (OKLCH + `@theme` CSS-first). |
| UI base | shadcn/ui · lucide-react | shadcn 4.11.0 · lucide-react 1.21.0 | aplica | Componentes accesibles (calendario, formularios, avisos). |
| Datos servidor | TanStack Query | @tanstack/react-query 5.101.0 | aplica | Estado de calendario/reservas, refresco tras conflicto (stab-03 "calendario actualizado sin recargar"). |
| Formularios + validación | React Hook Form + Zod | react-hook-form 7.80.0 / zod 4.4.3 | aplica | Aceptación de normas obligatoria (mvp-01), selección de bloque/recursos. |
| Entorno Python | uv | uv 0.11.21 | aplica | Reproducibilidad, lockfile. |
| Testing back | pytest + httpx | pytest 9.1.0 · httpx 0.28.1 | aplica | Unidad sobre dominio (topes, estados), integración API. |
| Testing E2E | Playwright | py 1.60.0 · @playwright/test 1.61.0 | aplica | Requerido por 060 sobre los BDD. |
| Lint/format/types | Ruff · mypy/pyright · ESLint+Prettier · tsc | Ruff 0.15.18 · mypy 2.1.0 · ESLint 10.5.0 · Prettier 3.8.4 | aplica | Calidad + materializa vectores de seguridad (Bandit S608 vía Ruff). |
| Policía | import-linter/deptry · dependency-cruiser | import-linter 2.11 · deptry 0.25.1 · dependency-cruiser 17.4.3 | aplica | Hace cumplir capas Clean/Hexagonal (§2.2) y fronteras de features (§3). |
| Secret-scan / dep-audit | gitleaks/detect-secrets · pip-audit/npm audit | en job CI `security` | aplica | Vectores 3 y 6 de la línea base de seguridad (§2.4). |
| Contenedores / CI | Docker + compose · GitHub Actions | aplica | aplica | Paridad dev/CI (Postgres) + jobs `policy`/`security`. |
| Observabilidad | structlog · Sentry (opcional) | structlog 26.1.0 · Sentry OFF | aplica (Sentry opcional) | Logging estructurado sí; Sentry no se activa (sin necesidad declarada). |
| **Auth** | JWT backend (D-A) | jwt_backend (passlib/bcrypt + rol/scope) | aplica | Identidad por correo+apartamento sobre padrón cerrado, rol admin; ver D-A en §4. |
| Pagos (Stripe/Wompi/MercadoPago) | pasarela + webhook | — | **descartada (E4)** | El producto **no cobra dinero** en ninguna slice. No hay flujo de pago. No se andamia puerto de pagos ni webhook. |
| pgvector | extensión DB | — | **descartada (E4)** | No hay búsqueda semántica/embeddings en ninguna slice. |
| Full-text search | extensión DB | — | **descartada (E4)** | "Mis reservas"/historial filtran por apartamento/mes, no búsqueda textual. |
| Redis | caché/sesiones/broker | — | **descartada (E4)** | Sin caché, sesiones server-side ni broker requeridos. La concurrencia (stab-03) se resuelve con constraint único + transacción en PG, no con Redis. |
| ARQ / Celery | background jobs | — | **descartada (E4) / diferida** | Solo el recordatorio (evol-03, diferido) podría necesitar background; al inicio basta `BackgroundTasks` si se activa. No se andamia ahora. |
| Correo transaccional (SES/Brevo/Resend) | adaptador correo | — | **diferida / condicional** | Solo evol-03 (diferido) y su **canal está UNRESOLVED** ("correo u otro"). No se andamia proveedor al inicio; ver DEC-02. |

- **`added[]`:** _(ninguna adición fuera de la base; `jwt_backend` ya es el default base D-A)_
- **`dropped[]`:** `pagos+webhook`, `pgvector`, `full-text-search`, `redis`, `arq/celery`, `sentry` (opcional OFF). **Diferidas/condicionales:** `correo` y `background-jobs` (solo si se planifica evol-03).
- **Versiones verificadas contra:** valores del `stack_tec.md` §12, verificados por el bloque de referencia contra **PyPI/npm el 2026-06-21/24**. No fueron re-consultadas en vivo en esta corrida → se **adoptan como piso estable (D-C)**; si A requiere re-verificación en vivo (E8), márquese como acción del gate. Todas las piezas propuestas son piso estable, **sin necesidad de filo** (ver D-C en §4).

## 2. Estilo efectivo propuesto

| Eje | Valor propuesto | Escape (si aplica) |
|-----|-----------------|--------------------|
| Capas | clean_hexagonal_4 (`domain/application/infrastructure/interface`) | — |
| Mapeo ORM (D-G) | **strict** | relaxed = escape; **rechazado** por checklist → ver §4 |
| Representación de dominio (D-F) | dataclasses puras | — |
| Clave primaria (D-H) | uuidv7 (nativo PG18) | — |
| Alcance de fila (D-I) | repository (scoping por apartamento/owner) | rls = escape; **rechazado** → ESC-1 |
| Topología (D-N) | **plano** (monolito en capas) | modular = firmable; **no propuesto** → ver §4 |

### Checklist modo ORM (D-G §5.1) — evidencia por casilla

| # | Casilla | Resultado | Evidencia |
|---|---------|-----------|-----------|
| 1 | Sin reglas de negocio no-CRUD | **NO cumplida** | Topes (2 activas a futuro / 4 por mes calendario contadas por fecha de bloque, stab-02); ventana de reserva (hoy..+30d, mínimo mismo día si el bloque no empezó, stab-01); ventana de cancelación (hasta el día anterior, stab-04). Son políticas, no CRUD. |
| 2 | Sin invariantes ni máquinas de estado | **NO cumplida** | Máquina de estados ACTIVA→COMPLETADA/CANCELADA (stab-04) + pendiente-de-aprobación→activa/rechazada (evol-02). Invariante "a lo sumo 1 reserva activa por bloque/día" (stab-03). |
| 3 | Sin workflows multi-paso / orquestación | **NO cumplida** | Cancelar libera franja (stab-04); baja/mudanza cancela reservas a futuro + libera franjas conservando COMPLETADAS (final-01); aprobación del admin ocupa la franja en firme (evol-02). |
| 4 | Un solo bounded context | cumplida | Dominio cohesivo único: reservas de la sala (la gestión de padrón es soporte del mismo dominio). |
| 5 | < 8 entidades de negocio | cumplida | ~5-7: Apartamento, Persona/Usuario, Reserva (+ Bloque y Día como value objects/lookup), RecursoExtra (evol-01), Administrador (rol). |
| 6 | Sin integraciones externas con lógica | **NO cumplida (en el roadmap completo)** | evol-03 introduce notificación/recordatorio (puerto con comportamiento). Diferido, pero presente en el roadmap firmado. |

> **Resultado D-G:** 4 de 6 casillas fallan ⇒ **estricto** (default). El dominio tiene reglas e invariantes
> reales; el mapper ORM↔dominio paga su costo. **No** se propone `orm_relaxed`.

### Criterio topología (D-N §2.5) — señales multi-dominio

| Señal | Resultado | Evidencia |
|-------|-----------|-----------|
| ≥3 bounded contexts separables | NO | Un solo dominio (reservas) + soporte de padrón/admin; sin familias temáticas con vocabulario propio separable. |
| >~20 entidades repartidas | NO | ~5-7 entidades, un solo grupo cohesivo. |
| Equipos/propiedad por dominio o evolución independiente | NO | Producto pequeño de comunidad (48 apartamentos), sin señales multi-equipo. |

> **Resultado D-N:** ninguna señal fuerte ⇒ **plano** (monolito en capas, default seguro). No se andamia
> estructura modular; el `governance-weaver` NO necesita contratos inter-módulo.

### Disposición front/back (T-045d)

- **Layout:** **subraíces `backend/` + `frontend/`** en la raíz del proyecto.
  - `backend/src/{domain,application,infrastructure,interface}` (Clean/Hexagonal, §2.1) + `backend/tests`, `backend/alembic`, `pyproject.toml`/`uv.lock`.
  - `frontend/app/` (App Router) + `frontend/src/features/<feature>` + `frontend/src/components/ui` + `frontend/src/lib` (§3).
  - Evita la colisión `src/` Python ↔ `src/features` TS al darle a cada stack su raíz. `docker-compose.yml` y CI en la raíz. El `scaffold-builder` andamia según esta convención.

## 3. Design system efectivo

| Campo | Valor | Nota |
|-------|-------|------|
| `source` | **default** | `900_documents/brand.md` está **sin tocar** (placeholders `<...>`) → L0 (design_system §6.2/§8). |
| `level` | **L0** | 100% default (tema sobrio neutro OKLCH). |
| Modos | claro + oscuro | siempre ambos (D-M). |
| Piso a11y | WCAG AA | invariante (design_system §4). |

## 4. Decisiones abiertas a cerrar en el gate de decisión (CP-01g)

> Sin cerrar estas decisiones no se andamia (P5). El humano las resuelve en lenguaje natural.

| # | Decisión | Opciones | Default adaptable | Recomendación del adapter |
|---|----------|----------|-------------------|---------------------------|
| D-A | **AuthN/Z** | jwt_backend · authjs · managed:`<provider>` | jwt_backend | **jwt_backend.** Padrón **cerrado y fijo** (48 apartamentos), **sin auto-registro**, alta/baja administrada (final-01) y **rol admin** (evol-02/final-01). No hay OAuth/social ni presión de time-to-market que justifique authjs o un proveedor gestionado. Control total, coherente con el stack Python, autorización por rol/scope vía `Depends()` en `application` (vector 4). La **identidad de negocio es el apartamento**, no la persona (varias personas = mismo apartamento). |
| D-G | **Modo ORM** | estricto · orm_relaxed | estricto | **estricto.** Checklist §5.1: 4/6 casillas fallan (reglas, invariantes/estados, workflows, integración evol-03). Mapper ORM↔dominio. |
| D-N | **Topología** | plano · modular | plano | **plano.** Sin señales multi-dominio (1 BC, ~6 entidades, sin multi-equipo). Microservicios fuera de alcance. |
| D-C | **Versión al filo** | piso estable · opt-in filo | piso estable | **piso estable.** Ninguna slice exige un major por encima del piso. Tailwind 4 y PG18 ya van por load-bearing (no son "filo"). No se recomienda opt-in. |
| ESC-1 | **Escape D-I → RLS** | aprobar / rechazar | rechazar (scoping en repo) | **rechazar.** Una sola comunidad (no multi-tenant duro), datos no altamente sensibles; el scoping por apartamento/owner en el repositorio cubre "mis reservas" (mvp-01) y "solo el dueño cancela" (stab-04). RLS añadiría complejidad operativa sin necesidad. |
| DEC-01 | **Factor de credencial del login** (UNRESOLVED) | password (passlib/bcrypt) · magic-link/OTP por correo · otro | password (default del stack jwt_backend) | **Marcar UNRESOLVED para el gate.** Los BDD dicen "entra con su correo" pero **no especifican contraseña** ni mecanismo de verificación. jwt_backend resuelve la **sesión/token**, pero el **primer factor** (¿password? ¿enlace mágico al correo dado de alta?) no es inferible del roadmap (L-021). Recomendación tentativa: magic-link/OTP encaja mejor con "alta administrada sin auto-registro", pero **lo decide el humano**; no inventar. Condiciona scaffold de auth y pruebas. |
| DEC-02 | **Canal de notificación de evol-03** (diferido) | correo (SES/Brevo/Resend) · otro | sin decidir (slice diferida) | **Diferir al planificar evol-03.** El canal está UNRESOLVED en la slice ("correo u otro"). No se andamia proveedor de correo al inicio; el diseño deja el **puerto de notificación** previsto pero el **adaptador real** entra cuando se planifique evol-03 (mock-first). Solo afecta si/ cuando esa evolution se activa. |

## 5. Aplicabilidad por el roadmap (E4 — andamiar solo lo necesario)

- **Activa (se andamia):** capas Clean/Hexagonal back (`domain/application/infrastructure/interface`) plano; repositorios SQLAlchemy + Alembic; **constraint único (bloque, día) sobre reservas activas + Unit of Work transaccional** para la atomicidad de stab-03; entidades dominio como dataclasses (Reserva con máquina de estados, Apartamento, Persona, Bloque/Día como VOs, RecursoExtra); puerto de identidad/auth (jwt_backend) con rol admin; frontend features (calendario, reserva+normas, mis-reservas, panel admin); policía import-linter + dependency-cruiser; vectores de seguridad 1-6; design system L0; CI `policy`+`security`.
- **No activa (no andamiar):** puerto/adaptador de **pagos** + webhook; **pgvector**; **full-text search**; **Redis**; **ARQ/Celery**; **proveedor de correo** (solo puerto de notificación previsto para evol-03, sin adaptador real); **Sentry**.

## 6. Notas para el humano

- Se propone el **stack base aplicable** (Python/FastAPI/PG18/Next/TS, piso estable) recortando lo que el
  producto no usa (pagos, pgvector, FTS, Redis, colas, correo): es un sistema de reservas sin cobros ni
  búsqueda semántica → no se arrastra de más (E4).
- **Estilo estricto + topología plana**: el dominio tiene reglas e invariantes reales (topes, ventanas,
  máquina de estados, atomicidad), pero es un solo dominio pequeño.
- **Riesgos a vigilar:** (1) **DEC-01** — el factor de login (password vs magic-link) no está en el roadmap;
  ciérralo en el gate antes de andamiar auth. (2) La **atomicidad de stab-03** debe resolverse con constraint
  único + transacción (no con Redis). (3) **evol-03** (correo) queda diferido con su canal sin decidir
  (DEC-02): no se compra/instala proveedor ahora.
