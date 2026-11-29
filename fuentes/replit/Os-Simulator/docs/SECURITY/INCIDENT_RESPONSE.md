# Plan de Respuesta a Incidentes (IR)

> **Tipo:** PROCEDURE (declarativo) · **Estado:** PARCIALMENTE IMPLEMENTADO · **Rev:** 2026-07-06
> Define la clasificación de severidad y el flujo de respuesta. Fuente canónica de
> severidades para `/SECURITY.md` y `RISK_REGISTER.md`. La ejecución real de cada
> incidente vive en `INCIDENTS/`.

## Clasificación de severidad

| Nivel | Definición operativa | Ejemplo en este proyecto |
|---|---|---|
| Informativo | Sin impacto de seguridad; nota de higiene. | Ruido de una clave ya revocada en el historial git. |
| Bajo | Impacto mínimo, requiere condiciones improbables. | Log demasiado verboso sin PII. |
| Medio | Impacto acotado o requiere acceso previo. | Endpoint interno sin rate limiting. |
| Alto | Compromiso de datos/integridad plausible. | Escritura no autorizada al sustrato `aeth3r_os/`. |
| Crítico | Fuga de secretos o control total. | Credencial de service account expuesta en texto plano. |

**Antes de "¿está solucionado?" se pregunta "¿qué tipo de incidente es?"** — misma
disciplina que el resto del Lab: primero el tipo, luego la verificación.

## Flujo de respuesta

```
Detección
    v
Clasificación   (tipo + severidad)
    v
Contención      (parar el sangrado: revocar, cortar acceso, aislar)
    v
Erradicación    (eliminar la causa raíz, no solo el síntoma)
    v
Recuperación    (restaurar estado confiable, verificar)
    v
Lecciones aprendidas  (registrar en INCIDENTS/ + memoria/GOTCHAS si es durable)
```

## Registro obligatorio

Todo incidente de severidad Medio o superior genera un archivo en `INCIDENTS/` con
el esquema de `INCIDENTS/README.md`. Los de severidad Alta/Crítica, además, deben
dejar rastro en `docs/GOTCHAS.md` y/o `.agents/memory/` si la lección es durable.

## Brechas conocidas del propio plan (honestidad)

- No hay monitorización/alerta automatizada de "detección"; la detección es manual.
- Un solo responsable (sin rotación ni cobertura fuera de horario).
- No hay simulacros (tabletop) que validen el flujo.
