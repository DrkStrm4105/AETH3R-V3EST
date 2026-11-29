# Política de Divulgación Responsable

> **Tipo:** POLICY (declarativa) · **Estado:** PARCIALMENTE IMPLEMENTADO · **Rev:** 2026-07-06
> Complementa `/SECURITY.md`. Describe cómo se reciben, tratan y divulgan las
> vulnerabilidades. Es un procedimiento declarado; su ejecución real se registra en
> `INCIDENTS/`.

## Principios

1. **Reporte privado primero.** No divulgar públicamente el detalle explotable antes
   de que exista una mitigación.
2. **Buena fe.** Quien reporta de buena fe no será perseguido; se agradece la
   colaboración.
3. **Forensic-honesty.** El estado real (abierto/mitigado/aceptado) se documenta sin
   maquillar. Una mitigación parcial se marca como parcial.

## Cómo reportar

- Contacto privado con el responsable del proyecto (X4-0Z).
- Incluir, si es posible: componente afectado, pasos de reproducción, impacto
  estimado y una clasificación tentativa de severidad (ver INCIDENT_RESPONSE.md).
- **NO** incluir secretos reales (claves, tokens) en el reporte; describirlos por
  referencia, nunca pegar su valor.

## Brecha conocida (honestidad)

No existe todavía un canal formal dedicado (buzón de seguridad + clave PGP para
cifrar reportes). Hasta que exista, el canal es el contacto directo con el
responsable. Registrado como riesgo en `RISK_REGISTER.md`.

## Alcance y límites

- El repositorio, su configuración y sus credenciales de integración están en
  alcance.
- **Recordatorio Regla #0:** reportar "el sistema no usa cifrado fuerte" NO es una
  vulnerabilidad; es una postura declarada de diseño (ver `/SECURITY.md`). Lo que sí
  es reportable: una fuga de secretos, un endpoint que rompe su propia guardia de
  autenticación, o una escritura no autorizada al sustrato.

## Plazos de divulgación

Objetivos (best-effort, proyecto unipersonal): coordinar la divulgación pública tras
la mitigación, o a los 90 días del reporte, lo que ocurra primero. Negociable caso a
caso con quien reporta.

## Reconocimiento

Se puede acreditar a quien reporta en el registro del incidente, salvo que prefiera
el anonimato.
