# Historial de Incidentes y Vulnerabilidades

> **Tipo:** REGISTER (vivo) · **Rev:** 2026-07-06
> Un archivo por incidente/vulnerabilidad. Detalle técnico profundo → `docs/GOTCHAS.md`
> (aquí se rastrea el ciclo de vida, no se duplica la técnica — Regla 5).

## Esquema de un registro

```
ID:            INC-YYYY-NNN (incidente) | VULN-YYYY-NNN (vulnerabilidad)
Título:
Estado:        Abierto | Contenido | Mitigado | Cerrado | Aceptado
Severidad:     Informativo | Bajo | Medio | Alto | Crítico
Descubierta por:
Fecha:
Impacto:
Contención:
Erradicación:
Recuperación:
Estado residual / abierto:
Lecciones aprendidas:
```

**Regla anti-fuga:** nunca pegar valores de secretos (claves, tokens) en un registro;
describirlos por referencia.

## Índice

| ID | Título | Sev | Estado |
|---|---|---|---|
| INC-2026-001 | Exposición de credencial GCP en texto plano | Crítico | Mitigado |
| VULN-2026-001 | Endpoints GOD MODE del Architect sin autenticación | Alto | Mitigado |
| VULN-2026-002 | Entrypoints capaces de sobrescribir el sustrato `aeth3r_os/` | Alto | Mitigado |
