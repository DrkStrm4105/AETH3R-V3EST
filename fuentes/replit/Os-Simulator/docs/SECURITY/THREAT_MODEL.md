# Modelo de Amenazas (STRIDE)

> **Tipo:** REFERENCE (declarativo) · **Estado:** PARCIALMENTE IMPLEMENTADO (arranque) · **Rev:** 2026-07-06
> Arranque de modelo de amenazas. Puede profundizarse con el proceso formal de threat
> modeling. Recordatorio Regla #0: el sistema NO es criptográficamente seguro por
> diseño (ver `/SECURITY.md`).

## Visión del sistema

Metakernel simbólico experimental. Backend Flask + PostgreSQL (Psycopg2), frontend
React/Vite (Drizzle). Integraciones IA (OpenAI, Gemini, OpenRouter) y GCP (GCS, Capa
L0) vía credenciales gestionadas. Mantenedor único. No es producción con usuarios
finales.

## Activos

- **Secretos de integración:** clave de service account GCP, claves de IA, cadena de
  conexión de PostgreSQL. Compromiso = acceso/gasto no autorizado.
- **Sustrato `aeth3r_os/`:** código congelado (directiva D3). Su sobrescritura/borrado
  destruye estado y mitigaciones.
- **Integridad del registro:** cadenas hash de `mn3m051n3`, sellos de nodos. Dan
  tamper-evidence, NO autenticidad (Regla #0).
- **Datos en PostgreSQL:** estado de QuantumMarket, nodos, recomendaciones Hermes.

## Fronteras de confianza

- Cliente (React) <-> Backend (Flask): el cliente es no confiable.
- Backend <-> PostgreSQL.
- Backend <-> Servicios externos (GCP, proveedores IA).
- Público <-> Autenticado <-> **GOD MODE** (superficie de mayor privilegio).
- Runtime <-> Sustrato congelado `aeth3r_os/` (entrypoints destructivos).

## Categorías STRIDE relevantes

### Spoofing / Autenticación
Los endpoints de alto privilegio (GOD MODE, escritura al sustrato) deben exigir
autenticación server-side. La integridad hash NO autentica (Regla #0): no confiar en
ella como prueba de identidad. Falla histórica mitigada: VULN-2026-001.

### Tampering / Integridad
El sustrato `aeth3r_os/` no debe poder sobrescribirse sin gating explícito
(`--force`/`--run`/`allow_substrate`). Ver VULN-2026-002. La poda en `mn3m051n3` queda
FUERA del sello (lifecycle) → NO es tamper-evidente; asumirlo sería un error.

### Information Disclosure / Fuga
Los secretos NUNCA deben aparecer en texto plano, logs ni respuestas. Gestionarlos
siempre vía el gestor de secretos, nunca en archivos versionados. Falla histórica
mitigada: INC-2026-001. `pii_guard` reduce fugas de PII pero es heurístico.

### Elevation of Privilege
La service account GCP está sobre-privilegiada (RISK-001): mínimo privilegio
demostrado pero no aplicado en IAM. El recorte queda pendiente lado GCP.

### Denial of Service
Sin rate limiting formal en endpoints. Riesgo acotado por no ser producción abierta;
revisar antes de cualquier exposición pública.

### Repudiation
Fortaleza del proyecto: trazabilidad y registro de decisiones (DEC/OBS/FAL/ANOM,
HoloMemory). La brecha es la ausencia de protección de integridad *autenticada* del
log (Regla #0).

## Scan Anchors

- Entradas de producción: `app.py`, `server/` (Flask), blueprints en `server/blueprints/`.
- Mayor riesgo: `aeth3r_os/GENESIS/architect.py` (GOD MODE), `bootstrap_aeth3r.py`,
  `aeth3r_os/boot.py` (entrypoints al sustrato); scripts GCP en raíz (`*_funtor*.py`,
  `ping_funtor_gcs.py`, `least_priv_y_cleanup.py`).
- Superficies: público vs autenticado vs GOD MODE.
- Detalle técnico de gotchas de seguridad: `docs/GOTCHAS.md`.
