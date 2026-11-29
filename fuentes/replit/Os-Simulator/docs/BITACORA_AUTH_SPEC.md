# BITACORA_AUTH_SPEC — BITACORA-AUTH-Φ-001 (BORRADOR — sin código)

**Estado:** BORRADOR. Sin implementación. Bloqueado por **una decisión del usuario**
(modelo de claves, §6). Spec-primero: no recibe código hasta cierre.

**Alcance:** dar **autenticidad opcional** a la bitácora/estela (`docs/STELE_MEMORY.md`,
o cualquier `.md` derivado de `PLANTILLA_ESTELA.md`). NADA más. NO toca `mn3m051n3.py`,
NO toca Etheria, NO toca PostgreSQL, NO toca el tick.

---

## 1. Problema (verdad externa)

Hoy la bitácora `.md` no tiene **ninguna** protección: un actor con acceso de escritura
reescribe el pasado y nadie lo detecta. `mn3m051n3.py` **no resuelve esto**: es
**integridad, NO autenticidad** (SHA256 sin clave, `CRYPTOGRAPHICALLY_SECURE=False`,
F_HOLO-2 demuestra que un atacante con escritura recompone la cadena y `verify` da PASS).
Git mitiga, pero un admin reescribe la historia con force-push.

Esta spec define una capa **separada, opt-in** que hace **detectable** la falsificación.

## 2. Lo que esta capa SÍ garantizaría

- Que una entrada **firmada** no fue alterada desde que se firmó (asumiendo clave privada
  no filtrada).
- Que la firma proviene de la clave declarada (autenticidad de origen).

## 3. Lo que NO garantiza (límites declarados, anti-sobreventa)

- **NO impide el borrado.** Una entrada completa puede ser eliminada; la firma sola no lo
  detecta salvo que se añada encadenamiento entre entradas (decisión §6).
- **NO garantiza que el contenido sea verdadero**, solo que lo firmó esa clave.
- **Si la clave privada se filtra, toda la garantía cae.** No hay magia.
- **NO da prueba temporal** por sí sola (necesita timestamp authority externa — opción C).

## 4. Postura criptográfica — EXCEPCIÓN EXPLÍCITA a la Regla #0

Esta sería la **primera capa con criptografía REAL** del proyecto (firma asimétrica).
Cruza, de forma **acotada y declarada**, la Regla #0 "NOT CRYPTOGRAPHICALLY SECURE":
- La excepción aplica **solo a la bitácora**. `mn3m051n3` y el resto del sistema siguen
  `CRYPTOGRAPHICALLY_SECURE=False` sin cambio.
- **Es una decisión filosófica del usuario, no técnica del agente.** Introduce gestión de
  claves y un modelo de confianza nuevo. Por eso esta spec está **bloqueada** (§6).

## 5. Modelo de amenaza explícito

| Actor | ¿Protege contra él? |
|---|---|
| Editor descuidado (cambio torpe) | Sí — la firma rompe |
| Falsificador SIN la clave privada | Sí — no puede producir firma válida |
| Poseedor de la clave privada | **No** — puede firmar lo que quiera |
| Admin con force-push y sin anclaje externo | **No** (salvo opción C) |
| Borrado puro de una entrada | **No** (salvo encadenamiento, §6) |

## 6. DECISIÓN BLOQUEANTE DEL USUARIO — modelo de claves/anclaje

Hay que elegir UNA (o combinación). Cada una conserva algo y cuesta algo:

- **A. Firma local Ed25519 por entrada.** Detecta falsificación sin la clave.
  *Coste:* gestionar la clave privada; no impide borrado; sin timestamp confiable.
- **B. Firma de commits de git (GPG/SSH) sobre la bitácora.** Reusa infraestructura
  existente. *Coste:* confianza en el host git; el admin reescribe historia; verificación
  fuera de banda.
- **C. Notarización externa / timestamp authority (RFC 3161) o anclaje en un tercero.**
  Da prueba temporal independiente. *Coste:* dependencia externa, posible costo monetario,
  latencia.

Decisión adicional: **¿encadenar entradas** (cada firma cubre `prev_signature`) para hacer
detectable el borrado? Sí/No.

## 7. Falsadores propuestos (cuando/si se implemente)

- **F_AUTH-1:** entrada firmada → `verify` OK.
- **F_AUTH-2:** entrada alterada tras firmar → `verify` FAIL.
- **F_AUTH-3:** falsificación sin la clave → `verify` FAIL.
- **F_AUTH-4:** borrado de una entrada → detectable **solo si** hay encadenamiento; sin él,
  declarar la limitación (ancla a verdad externa, no fingir detección).
- **F_AUTH-5:** clave comprometida → toda garantía cae (test que documenta el límite).

## 8. No-objetivos

- No re-firmar ni "asegurar" `mn3m051n3` (sigue integridad-no-autenticidad por diseño).
- No convertir Etheria en auditor forense (sigue `declarativo_no_forense`).
- No prometer inmutabilidad ni "100%/verificado/seguro".

---

**Cierre:** esta spec queda abierta hasta que el usuario resuelva §6. Antes de cualquier
línea de código: cerrar §6 + architect review de la spec.
