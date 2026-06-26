# Decisions Library — Conocimiento del motor sobre el producto del cliente

> Conocimiento TRANSVERSAL (los 6 arneses) que el motor acumula sobre **este producto**
> (Reservas Sala Comunitaria). Lo consolida A (Governor) a lo largo de las fases.

## Índice

| ID | Fase | Decisión (1 línea) | Estado |
|----|------|--------------------|--------|
| DL-001 | `010_discovery` | "El mes" del tope de 4 = mes calendario, contado por la fecha del bloque reservado | FIRME |
| DL-002 | `010_discovery` | Ventana de reserva a futuro = máx. 30 días de anticipación; mín. el mismo día si el bloque no empezó | FIRME |
| DL-003 | `010_discovery` | Baja/mudanza/cambio de apartamento cancela las reservas a futuro y libera franjas; nunca se arrastran entre apartamentos | FIRME |
| DL-004 | `010_discovery` | La identidad de reserva y de topes es el **apartamento**, no la persona | FIRME |
| DL-005 | `010_discovery` | Cancelación y transición a COMPLETADA se modelan como una sola slice (stab-04) por compartir ciclo de vida | FIRME |
| DL-006 | `020_architecture` | Autenticación = JWT propio del backend con factor de acceso magic-link/OTP (sin contraseña); proveedor gestionado descartado | FIRME |
| DL-007 | `020_architecture` | Configuración efectiva: estilo Clean/Hexagonal 4 capas **estricto**, ORM **estricto**, topología **plana**; RLS de Postgres rechazado (scoping de filas en el repositorio) | FIRME |
| DL-008 | `020_architecture` | Stack efectivo recorta 6 piezas no usadas (pagos+webhook, pgvector, FTS, redis, arq/celery, sentry); correo real y background-jobs **diferidos** a evol-03 (solo puerto de notificación abstracto) | FIRME |

---

## DL-001 — Definición de "el mes" para el tope mensual
**Fase:** `010_discovery` · **Fecha:** 2026-06-25T12:42:29Z · **Estado:** FIRME
**Contexto:** El scope fijaba "no más de 4 reservas en el mes" sin definir "el mes" (hueco UNRESOLVED levantado por el behavior-questioner). Resuelto por el cliente en el gate vía `/caden-review`.
**Decisión:** "El mes" = **mes calendario** (día 1 al último del mes). El tope se cuenta por la **fecha del bloque reservado**, no por la fecha en que se hace la reserva. Se descartó explícitamente la ventana móvil de 30 días por ser difícil de entender para los vecinos.
**Consecuencias:** Regla aterrizada en `stab-02` (topes por apartamento). El modelo de datos (Arnés 020+) debe contar reservas agrupando por mes calendario de la fecha del bloque.

## DL-002 — Ventana de reserva a futuro
**Fase:** `010_discovery` · **Fecha:** 2026-06-25T12:42:29Z · **Estado:** FIRME
**Contexto:** El scope no acotaba el horizonte temporal de reserva (hueco UNRESOLVED). Resuelto en el gate.
**Decisión:** Máximo **30 días** de anticipación (de hoy a hoy+30 inclusive); mínimo el **mismo día** mientras el bloque no haya empezado. Razón del cliente: evitar que los mismos "aparten" todo el calendario (refuerza la justicia, ver [[DL-001]]).
**Consecuencias:** Regla aterrizada en `stab-01` (validar bloque y día). La disponibilidad del calendario nunca ofrece días > hoy+30.

## DL-003 — Altas, bajas y mudanzas de vecinos
**Fase:** `010_discovery` · **Fecha:** 2026-06-25T12:42:29Z · **Estado:** FIRME
**Contexto:** No estaba definido qué pasa con las reservas activas ante baja o cambio de apartamento (hueco UNRESOLVED). Resuelto en el gate.
**Decisión:** Baja/mudanza → cancela las reservas activas a futuro y libera sus franjas de inmediato; las COMPLETADAS se conservan en historial. Cambio de apartamento → las reservas a futuro quedan atadas al apto anterior y se cancelan/liberan (no se arrastran, para no enredar el conteo de topes); el vecino re-reserva desde el nuevo. Alta nueva → topes en cero para el mes en curso.
**Consecuencias:** Reglas aterrizadas en `final-01` (gestión administrativa). Acopla la gestión de padrón con el ciclo de vida de reservas ([[DL-004]]).

## DL-004 — La identidad de reserva es el apartamento, no la persona
**Fase:** `010_discovery` · **Fecha:** 2026-06-25T12:28:07Z · **Estado:** FIRME
**Contexto:** Varias personas pueden compartir un apartamento (pareja, padre/hijo). El cliente fue explícito en el cuestionario.
**Decisión:** Lo que cuenta para reservas y topes es el **apartamento**. Varias personas del mismo apartamento comparten contador de topes y operan como la misma unidad. Padrón fijo de 48 apartamentos (torres A/B, 101–802); sin auto-registro (alta solo por administración).
**Consecuencias:** Constraint transversal al modelo de datos y a la autenticación (Arnés 020+). Atraviesa `stab-02` (topes por apartamento) y `final-01` (altas).

## DL-005 — Cancelación + COMPLETADA como una sola slice
**Fase:** `010_discovery` · **Fecha:** 2026-06-25T12:30:25Z · **Estado:** FIRME
**Contexto:** Decisión de slicing del epic-slicer al triturar la Épica "reglas de reserva".
**Decisión:** La cancelación (hasta el día anterior; mismo día no) y la transición automática a COMPLETADA al pasar el bloque se modelan juntas en `stab-04` por compartir el mismo ciclo de vida de la reserva (MECE: un solo concern de "ciclo de vida").
**Consecuencias:** `stab-04` cubre ambos disparadores; `evol-04` (historial) depende de las COMPLETADAS persistidas aquí.

## DL-006 — Autenticación: JWT propio + magic-link/OTP
**Fase:** `020_architecture` · **Fecha:** 2026-06-25T22:56:08Z · **Estado:** FIRME
**Contexto:** Decisión abierta D-A del `architecture-adapter`, cerrada por el cliente en el gate de decisión (CP-01g). El factor de login (DEC-01) venía UNRESOLVED del 010.
**Decisión:** Auth = **JWT emitido por el propio backend** (`jwt_backend`), con factor de acceso **magic-link / OTP** (sin contraseña persistida). Se descartó proveedor gestionado (Auth.js / managed). El puerto de identidad vive en `domain`; rol/scope vía `Depends()` en application/interface.
**Consecuencias:** Aterriza en el wiring de los Arneses 030/050. Acopla con la identidad por apartamento ([[DL-004]]).

## DL-007 — Estilo estricto, ORM estricto, topología plana; RLS rechazado
**Fase:** `020_architecture` · **Fecha:** 2026-06-25T22:56:08Z · **Estado:** FIRME
**Contexto:** Decisiones D-G (orm_mode), D-N (topology) y ESC-1 (RLS) del adapter, cerradas en CP-01g.
**Decisión:** Clean/Hexagonal de **4 capas estricto** (domain puro, sin frameworks); **ORM estricto** (mapeo explícito, dominio en dataclasses); **topología plana** (`src/{capas}`, sin módulos) por no haber señales de partición; **RLS de Postgres rechazado** — el scoping de filas por apartamento se resuelve en el repositorio, no en la base. Sin escapes del estilo.
**Consecuencias:** Define las 4 reglas del policía import-linter (la disciplina de capas es verificable y bloquea el build, ver [[LL-002]]).

## DL-008 — Recorte del stack efectivo y diferidos a evol-03
**Fase:** `020_architecture` · **Fecha:** 2026-06-25T22:53:42Z · **Estado:** FIRME
**Contexto:** El `architecture-adapter` ajustó la base del stack al alcance real del roadmap (E4: no fabricar lo que no se usa).
**Decisión:** Se **descartan** 6 piezas sin demanda en el roadmap (pagos+webhook, pgvector, full-text-search, redis, arq/celery, sentry). Correo (proveedor real) y background-jobs quedan **diferidos** a la slice `evol-03`: hoy solo se prevé un **puerto de notificación abstracto** (DEC-02), el adaptador real se construye al planificar evol-03.
**Consecuencias:** El scaffold queda intencionalmente vacío de esas piezas; los vectores de seguridad 2-6 quedan `verified=false` hasta tener código real (Arneses 030/050).
