# Etheria — Constitución v1.0 (ETHERIA-Φ-001)

**Estado:** implementada (capa declarativa) · **Sello:** `declarativo_no_forense`
**Postura cripto (Regla #0):** `CRYPTOGRAPHICALLY_SECURE = False`
**Código:** `aeth3r_core/etheria/{constitution.py, evidence.py}` (módulos hoja, solo stdlib)
**Falsadores:** `tests/test_etheria_constitution.py`, `tests/test_evidence_quality.py`

## 1. Qué es (y qué NO es)

Etheria es un **contrato constitucional**: un conjunto de axiomas que un sistema
**declara** cumplir, más un validador que comprueba **esa declaración**.

- **NO** es un auditor forense. `validar_sistema()` no inspecciona el comportamiento
  real del sistema; confía en lo declarado y lo marca como tal (`sello=declarativo_no_forense`).
- **NO** es criptográficamente segura. Cualquier "hash de constitución" es un
  identificador de versión, no una garantía. Declarar "Etheria ya es real" o
  "validada 100%" con solo el validador declarativo está **prohibido** (directiva).
- Convertir el validador en auditor real exige **contrato explícito** (Regla 8) y
  queda fuera de v1.0.

## 2. Axiomas (Artículos 0-8)

| # | Axioma | Significado operativo |
|---|---|---|
| 0 | `CLIMA_NUNCA_MIENTE` | incertidumbre honesta vs. evidencia verificada |
| 1 | `TODA_AFIRMACION_PUEDE_SER_REVISADA` | `revisable=True` por defecto |
| 2 | `TODA_REPUTACION_PUEDE_DISMINUIR` | el score nunca es final |
| 3 | `TODA_MODIFICACION_DEJA_TRAZABILIDAD` | hash_anterior + timestamp + firmante |
| 4 | `NINGUN_ACTOR_PUEDE_COMPRAR_AUTORIDAD` | el pago no compra autoridad |
| 5 | `PUBLICIDAD_MODIFICA_SOLO_VISIBILIDAD` | el boost de visibilidad no toca el score |
| 6 | `TODA_EVIDENCIA_DEBE_REPRODUCIRSE` | reproducibilidad exigible |
| 7 | `INCERTIDUMBRE_ES_INFORMACION_SAGRADA` | la incertidumbre no se oculta |
| 8 | `FORK_PERMITIDO_SI_RESPETA_0_7` | fork-friendly bajo axiomas 0-7 |

## 3. Contrato de `validar_sistema(config)`

`config` es `{axioma: bool}` con la **autodeclaración** del sistema. Devuelve:

```
{
  "estado": "ETHEREA_DECLARADA" | "RECHAZADO_DECLARATIVO",
  "violaciones": [<axiomas no declarados>],
  "calidad": <float declarativo>,
  "sello": "declarativo_no_forense",
  "crypto_secure": False,
  "nota": "Validacion DECLARATIVA: ... NOT CRYPTOGRAPHICALLY SECURE."
}
```

El verde significa **"el sistema declara cumplir"**, nunca "se demostró que cumple".

## 4. Evidencia y clima

`calcular_calidad_evidencia(reproducibilidad, trazabilidad, verificacion_externa, claridad_logica)`
es una media ponderada (0.35 / 0.25 / 0.25 / 0.15 → suman 1.0). Caso de referencia
("david"): `(1.0, 0.9, 0.8, 1.0) = 0.925`.

`clima(quality)` → labels **ASCII** (sin emojis, preferencia del proyecto):
`SOL_ACEPTADO` (≥0.85) · `PARCIAL` (≥0.60) · `TORMENTA_REVISAR` (resto).

## 5. Anti-Goodhart: frontera dura con el UnifiedTick

El escalar `calidad` de Etheria es **declarativo** y vive **solo** en esta capa
constitucional, para comunicar confianza humana. **NO es —ni sustituye, ni se
promociona a— el `health_metric` del UnifiedTick**, que es un **vector de 7
componentes** y donde el escalar único está **PROHIBIDO** (C2.2.3). Colapsar el
health del tick a un escalar sería deriva Goodhart; el escalar de Etheria no toca
el tick. Dos ejes, no mezclar.

## 6. Pendientes / no implementado

- Auditor real (no declarativo): requiere contrato explícito (Regla 8).
- Persistencia / registro de declaraciones: fuera de v1.0 (no PostgreSQL todavía, Regla 6).
- Integración con HoloMemory (sellar declaraciones como HoloNodes): posible, sin contrato aún.
