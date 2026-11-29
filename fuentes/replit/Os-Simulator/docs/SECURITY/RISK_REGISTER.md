# Registro de Riesgos (Risk Register)

> **Tipo:** REGISTER (vivo) · **Estado:** PARCIALMENTE IMPLEMENTADO · **Rev:** 2026-07-06
> Riesgos abiertos y aceptados. El detalle técnico de varios vive en `docs/GOTCHAS.md`
> (fuente de verdad); aquí se rastrea el riesgo, no se duplica la técnica (Regla 5).

## Abiertos

| ID | Riesgo | Sev | Estado | Notas / mitigación pendiente |
|---|---|---|---|---|
| RISK-001 | Service account GCP **sobre-privilegiada** (write en GCS). | Alto | Abierto | Demostrado mínimo privilegio vía scope read_only; el **recorte del rol IAM queda pendiente lado GCP (consola)**, no se hace por API por riesgo de autobloqueo. Ver `docs/L0_GCS_BRIDGE.md`. |
| RISK-002 | **Sin canal formal** de reporte de vulnerabilidades (buzón/PGP). | Medio | Abierto | Canal actual = contacto directo. Falta buzón dedicado + clave. |
| RISK-003 | **Sin separación de funciones** (proyecto unipersonal). | Medio | Aceptado | Inherente; declarado en `/SECURITY.md`. Revisar si el proyecto crece. |
| RISK-004 | **Gestión de dependencias/CVEs** no formalizada. | Medio | Abierto | No hay auditoría periódica de dependencias. Puede usarse el proceso de security scan. |
| RISK-005 | **Threat model** no mantenido de forma continua. | Bajo | Abierto | `THREAT_MODEL.md` es un arranque; requiere revisión ante cambios de arquitectura. |
| RISK-006 | Postura **NOT CRYPTOGRAPHICALLY SECURE** (Regla #0). | Informativo | Aceptado (por diseño) | No es un fallo; es una decisión declarada. Riesgo = que un tercero asuma garantías cripto. Mitigación = documentación explícita en `/SECURITY.md`. |

## Cerrados / mitigados (trazabilidad)

| ID | Riesgo | Sev | Estado | Referencia |
|---|---|---|---|---|
| RISK-007 | Credencial GCP expuesta en texto plano. | Crítico | Mitigado | `INCIDENTS/INC-2026-001-exposicion-credencial-gcp.md` |
| RISK-008 | Endpoints GOD MODE del Architect sin autenticación. | Alto | Mitigado (2026-06-05) | `INCIDENTS/VULN-2026-001-endpoints-god-mode-sin-auth.md` · `docs/GOTCHAS.md` |
| RISK-009 | Entrypoints capaces de sobrescribir/borrar el sustrato `aeth3r_os/`. | Alto | Mitigado (2026-06-05) | `INCIDENTS/VULN-2026-002-entrypoints-destructivos-sustrato.md` · `docs/GOTCHAS.md` |

## Regla de mantenimiento

Este registro es **vivo**: al abrir/cerrar un riesgo se actualiza aquí y, si procede,
en el incidente correspondiente. Un riesgo "aceptado" debe decir por qué se acepta.
