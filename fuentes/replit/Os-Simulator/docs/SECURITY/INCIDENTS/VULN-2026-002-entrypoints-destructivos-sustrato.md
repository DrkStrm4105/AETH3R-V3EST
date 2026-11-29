# VULN-2026-002 — Entrypoints capaces de sobrescribir el sustrato `aeth3r_os/`

- **ID:** VULN-2026-002
- **Estado:** Mitigado
- **Severidad:** Alto
- **Fecha de mitigación:** 2026-06-05

## Impacto
Tres entrypoints podían pisar o borrar `aeth3r_os/` (sustrato congelado, directiva
D3): `bootstrap_aeth3r.py`, `aeth3r_os/boot.py` y `aeth3r_os/GENESIS/architect.py`.
Una ejecución accidental o maliciosa destruía código real y sus mitigaciones.

## Contención / Erradicación / Recuperación
Mitigado el 2026-06-05: cada entrypoint exige ahora un gate explícito
(`--force` / `--run` / `allow_substrate=True`). Detalle técnico completo y auditoría
de escritores: `docs/GOTCHAS.md` (fuente de verdad; no se duplica — Regla 5).

## Evidencia de cierre
- Mitigación aplicada 2026-06-05 (checkpoint del entorno de esa fecha).
- Gates verificables por inspección: `bootstrap_aeth3r.py` (`--force`),
  `aeth3r_os/boot.py` (`--run`), `aeth3r_os/GENESIS/architect.py` (`allow_substrate`).
- Detalle técnico y auditoría de escritores: `docs/GOTCHAS.md`.
- **Brecha de evidencia:** sin test que afirme "entrypoint falla cerrado sin gate";
  higiene pendiente.

## Estado residual
- Los 7 `__init__.py` vacíos que el bootstrap recrea por diseño se versionan a
  propósito (decisión 2026-06-05); NO borrarlos.
- **NO restaurar `aeth3r_os/` al commit exacto anterior:** borraría estas
  mitigaciones.

## Lecciones aprendidas
- Un entrypoint capaz de destruir estado debe fallar cerrado (gate explícito) por
  defecto. La ausencia de gate es, en sí, la vulnerabilidad.
