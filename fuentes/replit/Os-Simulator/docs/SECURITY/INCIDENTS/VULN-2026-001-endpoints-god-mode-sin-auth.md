# VULN-2026-001 — Endpoints GOD MODE del Architect sin autenticación

- **ID:** VULN-2026-001
- **Estado:** Mitigado
- **Severidad:** Alto
- **Fecha de mitigación:** 2026-06-05

## Impacto
En GOD MODE, los endpoints `POST /api/architect/write` y `POST /api/architect/delete`
quedaban expuestos sin autenticación, permitiendo escritura/borrado del sustrato
`aeth3r_os/` (código congelado, directiva D3) a un actor no autorizado.

## Contención / Erradicación / Recuperación
Mitigado el 2026-06-05 junto con el resto de escritores del sustrato. El detalle
técnico (gating, gate `allow_substrate=True`) es fuente de verdad en `docs/GOTCHAS.md`
(sección de auditoría de escritores de `aeth3r_os/`); aquí no se duplica (Regla 5).

## Evidencia de cierre
- Mitigación aplicada 2026-06-05 (checkpoint del entorno de esa fecha).
- Detalle técnico del gating: `docs/GOTCHAS.md`, auditoría de escritores de `aeth3r_os/`.
- **Brecha de evidencia:** conviene un test que afirme "endpoint rechaza escritura no
  autenticada". Si no existe aún, es higiene pendiente (anti-falso-verde).

## Estado residual
- **Advertencia de restauración:** NO restaurar `aeth3r_os/` al commit anterior a la
  mitigación: borraría estas protecciones. Documentado en `docs/GOTCHAS.md` y en el
  gotcha crítico de `replit.md`.

## Lecciones aprendidas
- Toda superficie de máximo privilegio (GOD MODE, escritura al sustrato) exige
  autenticación server-side; la integridad hash (Regla #0) NO autentica.
