# Lessons Learned — Aprendizajes del motor al fabricar el producto

> Conocimiento TRANSVERSAL (los 6 arneses) que el motor aprende **operando** sobre este producto
> (Reservas Sala Comunitaria).

## Índice

| ID | Fase | Lección (1 línea) | Regla para el futuro (1 línea) |
|----|------|-------------------|--------------------------------|
| LL-001 | `010_discovery` | La ambigüedad "reservas justas" no bloqueó el slicing; afloró como huecos UNRESOLVED resueltos en el gate | Distinguir ambigüedad que impide estructurar (bucle de aclaración) de la que solo afina escenarios (supuesto abierto → gate) |
| LL-002 | `020_architecture` | El policía de capas se firmó INERTE (contratos import-linter comentados); lo cazó la re-verificación de C con cerebro fresco (D-032), no las capturas del worker | La verificación del policía vale solo si C la reproduce contra el disco; las capturas del propio worker no bastan (veto D2) |

---

## LL-001 — Dónde se captura la ambigüedad del scope
**Fase:** `010_discovery` · **Fecha:** 2026-06-25T12:48:05Z
**Contexto:** El scope traía una ambigüedad deliberada ("reservas justas entre vecinos") más 3 detalles no especificados (ventana a futuro, definición de "el mes", mudanzas). El epic-slicer reportó RESUELTO (no disparó el bucle de aclaración) porque esos huecos afinan escenarios dentro de slices ya identificadas, no la estructura de bandas. Quedaron como UNRESOLVED en el transcript/slices y el cliente los cerró en el gate vía `/caden-review`.
**Aprendizaje:** No toda ambigüedad bloquea el slicing. La "justicia" se concretó pronto (topes por apartamento) y los 3 huecos restantes eran refinamientos de regla, no incógnitas estructurales.
**Regla para el futuro:** Reservar el bucle de aclaración (epic-slicer PENDIENTE) para ambigüedad que **impide** trazar bandas/dependencias; los detalles que solo precisan un valor de regla se dejan como supuesto abierto explícito (`UNRESOLVED`) y se resuelven en el gate, sin fabricar datos del cliente.

## LL-002 — El policía verificable se firmó inerte; lo cazó la re-verificación de C
**Fase:** `020_architecture` · **Fecha:** 2026-06-26T03:56:02Z
**Contexto:** El `governance-weaver` entregó `policy_verification.md` con capturas que "demostraban" que import-linter bloqueaba la violación domain→infrastructure, y el manifest declaraba `policy_blocks=true`. Pero los contratos 1 (layers) y 2 (domain puro) estaban **comentados** en `backend/pyproject.toml`: `lint-imports` daba exit 0 incluso con la violación inyectada. El Governor (A) firmó sobre la procedencia (hash correcto), no sobre la validez. Fue **C**, en la auditoría, quien re-corrió el policía con cerebro fresco (D-032), reprodujo el exit 0 y emitió **veto D2**. El rework it.1 activó los 4 contratos y C confirmó el bloqueo (exit 1, 2 contratos rotos) en la re-auditoría. Nota operativa Windows: import-linter puede dejar **caché stale** justo tras reescribir un módulo → la corrida autoritativa es en limpio.
**Aprendizaje:** La separación de roles funcionó: A no audita validez (no es worker), y la re-verificación independiente de C (no confiar en las capturas del worker) es exactamente lo que evitó shipear un policía decorativo. El veto D2 hizo su trabajo.
**Regla para el futuro:** Un `policy_verification.md` no es prueba: el ancla D2/D4 vale solo si **C la reproduce contra el disco**. Ante un policía que "pasa", desconfiar y re-correr en limpio inyectando y revirtiendo la violación; nunca declarar verde sin corrida reproducible (L-009).
