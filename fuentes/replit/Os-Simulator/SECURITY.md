# AETH3R-OS — Política de Seguridad

> **Tipo:** POLICY (declarativa) · **Estado:** PARCIALMENTE IMPLEMENTADO · **Última revisión:** 2026-07-06
>
> Este documento describe **procesos**. No es un certificado de cumplimiento ni una
> afirmación de madurez operativa. Marca explícitamente lo que existe y lo que es
> una brecha abierta (gap). Alineado con la disciplina del proyecto: cada afirmación
> tiene un tipo, un procedimiento y trazabilidad.

## Regla #0 — postura criptográfica (LEER PRIMERO)

**AETH3R-OS NO ES CRIPTOGRÁFICAMENTE SEGURO.** Es una decisión de diseño explícita,
no una omisión. En consecuencia:

- Las cadenas hash (`mn3m051n3`, sellos de nodos) dan **integridad tamper-evident,
  NO autenticidad**. Sin clave secreta, un atacante que controle la cadena puede
  re-sellar. No sustituyen una firma criptográfica.
- El `pii_guard` es **heurístico y NO exhaustivo**: reduce fugas obvias de PII, no
  garantiza ausencia de PII.
- El `vault` (C2.2.Y) es un **registro interno/defensivo**, NO una oficina legal ni
  una autoridad de patentes; el registro de patentes de QuantumMarket es **simulado**.
- `CRYPTOGRAPHICALLY_SECURE=False` es el valor honesto en los módulos afectados;
  monkey-patchearlo a `True` no cambia la realidad, solo miente.

Cualquier evaluación de seguridad debe partir de esta postura. Un lector que asuma
garantías criptográficas está equivocado por diseño.

## Alcance

Este proyecto es un **metakernel simbólico experimental** mantenido por una sola
persona. No es un producto en producción con usuarios finales bajo SLA contractual.
La política aplica al repositorio, sus credenciales de integración (GCP, claves de
IA) y su sustrato (`aeth3r_os/`).

## Cómo reportar una vulnerabilidad

- **Canal actual:** a través del responsable del proyecto (X4-0Z). Reporte privado,
  no abrir un issue público con el detalle explotable.
- **Brecha abierta (gap):** aún NO hay canal formal dedicado (buzón/PGP) ni
  formulario. Marcado como pendiente en `docs/SECURITY/RISK_REGISTER.md`.
- **Divulgación responsable:** ver `docs/SECURITY/DISCLOSURE_POLICY.md`.

## Roles

Proyecto de un solo mantenedor. Los roles existen como **función**, no como personas
distintas:

| Rol | Titular |
|---|---|
| Responsable del proyecto | X4-0Z |
| Responsable de incidentes | X4-0Z |
| Responsable de revisión | X4-0Z |

Se declara así por honestidad: la separación de funciones (SoD) es una **brecha
conocida** inherente a un proyecto unipersonal, no un descuido oculto.

## Versiones soportadas

No hay versionado formal de releases. Se soporta el `HEAD` de `main`. Los
checkpoints del entorno actúan como historial recuperable.

## Clasificación de severidad y flujo de respuesta

Definidos canónicamente en `docs/SECURITY/INCIDENT_RESPONSE.md` (Informativo / Bajo /
Medio / Alto / Crítico; flujo Detección → Clasificación → Contención → Erradicación →
Recuperación → Lecciones aprendidas).

## SLA (aspiracional, best-effort)

Al ser un proyecto unipersonal, los plazos son **objetivos, no compromisos
contractuales**:

| Severidad | Primer acuse (objetivo) | Mitigación (objetivo) |
|---|---|---|
| Crítico | 48 h | lo antes posible |
| Alto | 5 días | según impacto |
| Medio/Bajo | best-effort | best-effort |

## Estado frente a marcos externos (gap analysis)

Autoevaluación **no auditada ni certificada**, con miras a ISO/IEC 27001, NIST CSF
2.0, CIS Controls y el Cyber Resilience Act (CRA):

**Ya existe (fortalezas):** trazabilidad documental, registro de decisiones,
auditorías internas/externas (code review architect), procedencia (HoloMemory/
`mn3m051n3`), control de integridad (hashes, validadores), reproducibilidad,
separación dato/interpretación, gestión disciplinada del cambio (checkpoints).

**Brechas abiertas:** canal formal de reporte, política de divulgación probada en la
práctica, separación de funciones, gestión de dependencias/CVEs formal, threat model
mantenido, y recorte de privilegios de la service account GCP (ver RISK_REGISTER).

**Veredicto honesto:** **Parcialmente Implementado.** Hay cultura y metodología de
seguridad fuertes; falta el procedimiento organizativo completo.

## Documentos de este espacio

- `docs/SECURITY/DISCLOSURE_POLICY.md` — divulgación responsable (detalle).
- `docs/SECURITY/INCIDENT_RESPONSE.md` — flujo de respuesta + severidades.
- `docs/SECURITY/RISK_REGISTER.md` — registro de riesgos abiertos.
- `docs/SECURITY/THREAT_MODEL.md` — modelo de amenazas (STRIDE).
- `docs/SECURITY/INCIDENTS/` — historial de incidentes/vulnerabilidades.
- Detalle técnico de gotchas de seguridad: `docs/GOTCHAS.md` (fuente de verdad; aquí
  no se duplica, se referencia — Regla 5).
