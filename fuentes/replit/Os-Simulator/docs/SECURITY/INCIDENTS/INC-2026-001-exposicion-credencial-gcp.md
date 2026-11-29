# INC-2026-001 — Exposición de credencial GCP en texto plano

- **ID:** INC-2026-001
- **Estado:** Mitigado (con un ítem residual abierto → RISK-001)
- **Severidad:** Crítico
- **Descubierta por:** X4-0Z (revisión durante el trabajo del puente L0/GCS)
- **Fecha:** 2026-07 (sesión del puente GCS)

## Impacto
Una clave de service account de GCP quedó en texto plano fuera del gestor de secretos.
Una clave de SA permite autenticarse contra los recursos GCP asociados; combinada con
una SA sobre-privilegiada (ver RISK-001), el impacto potencial era acceso de
escritura a GCS.

## Contención
- Se rechazó explícitamente materializar la clave en un archivo `.json` versionable.
- Se eliminó el material en texto plano del árbol de trabajo.
- La clave antigua fue **revocada**.

## Erradicación
- **Rotación:** clave nueva generada y colocada **solo** en el gestor de secretos
  (`GOOGLE_APPLICATION_CREDENTIALS_JSON`), nunca en archivo.
- `.gitignore` endurecido para credenciales.
- Los scripts GCS cargan la credencial desde el Secret, nunca desde archivo, y no
  imprimen clave/token.

## Recuperación
- Prueba de vida OAuth2 con la clave nueva: PASÓ.
- Autorización GCS verificada (list/create/upload) y luego bucket de prueba limpiado.
- Se demostró mínimo privilegio vía scope `read_only` (write bloqueado).

## Evidencia de cierre
- Revocación + rotación de la clave (nueva solo en el gestor de secretos).
- Prueba de vida OAuth2 con la clave nueva: PASÓ (ver `docs/L0_GCS_BRIDGE.md`).
- Verificación de autorización GCS (list/create/upload) y limpieza del bucket de prueba.
- Scope `read_only` confirmado bloqueando write.
- **Brecha de evidencia:** no hay test automatizado que reafirme "sin credencial en
  texto plano" en CI; la verificación fue manual. Registrado como higiene pendiente.

## Estado residual / abierto
- **RISK-001:** la service account sigue **sobre-privilegiada** en IAM. El recorte del
  rol queda pendiente lado GCP (consola); no se hace por API por riesgo de
  autobloqueo. Ver `docs/L0_GCS_BRIDGE.md`.
- La clave antigua revocada permanece como ruido en el historial git (decisión del
  usuario: revocada ya no da acceso; reescribir historia se consideró peor).

## Lecciones aprendidas
- Los secretos SIEMPRE vía gestor de secretos; nunca materializar en archivo, aunque
  sea "temporal".
- Autenticar != autorizar; una clave válida contra una SA sobre-privilegiada es doble
  riesgo. Mínimo privilegio debe **aplicarse** en IAM, no solo demostrarse.
