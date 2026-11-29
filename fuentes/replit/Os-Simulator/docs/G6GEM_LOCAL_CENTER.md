# G6Gem — Centro operativo local (G6GEM-LOCAL-Φ-001)

**Estado:** directiva operativa (no es código). **Sello:** `operativo_declarado`.

## 1. Tesis

El **centro operativo es local (VS Code)**. Replit/STELE **valida, no reinventa**:
ejecuta la suite, hace de banco de pruebas hostil y registra el estado; no es la
fuente de verdad del diseño ni reescribe lo que se decide en local.

## 2. Reparto de roles

| Entorno | Rol | NO hace |
|---|---|---|
| VS Code (local) | centro de decisión y edición; spec-primero; commits | — |
| Replit / STELE | validación (suite), laboratorio hostil, registro de estado | no reinventa diseño, no añade épica, no presume seguridad |

## 3. Reglas heredadas (de la directiva)

1. No declarar "completo/seguro/validado 100%/producción" sin tests reales.
2. Todo claim con evidencia (archivo, test, hash, ejecución) o queda como lápiz tenue.
3. `NOT CRYPTOGRAPHICALLY SECURE` por defecto.
4. **VS Code es centro operativo; Replit/STELE valida, no reinventa.**
5. No crear módulos nuevos si una spec existente basta.
6. No implementar PostgreSQL todavía.
7. No integrar P_K/Kaprekar en HoloMemory hasta contrato explícito.
8. El validador de Etheria es contrato constitucional, no auditor completo.

## 4. Pivotes

La tabla canónica de los tres pivotes de conservación (P_T / P_R / P_K) vive en
`docs/G6GEM_PIVOTS_SPEC.md` (ya existente, no se recrea — Regla 4/5).

## 5. Qué NO entra aquí

Épica, sobreventa, claims sin evidencia, "deploy en N plataformas", hashes
presentados como inmutables. Forensic-honesty antes que false-positive.
