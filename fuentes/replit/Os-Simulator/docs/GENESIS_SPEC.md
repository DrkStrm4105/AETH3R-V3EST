# GENESIS_SPEC — Φ-GEN-001 (BORRADOR — capa de integridad HoloNode IMPLEMENTADA)

**Estado:** BORRADOR a nivel arquitectónico global (operadores IA, HoloMemory, unificación con `HolographicMapper`: sin código). **EXCEPCIÓN IMPLEMENTADA:** la **capa de integridad del HoloNode v0.2** (sello, poda auditable, verificación de dos niveles) está materializada en `aeth3r_core/mn3m051n3.py` con D-HOLO-1..6 aplicadas y 33 falsadores en verde (ver §10). La capa de NAVEGACIÓN (cómputo de `radical_signature` vía A_∅, `kaprekar_regime` vía `kaprekar.py`, links) sigue en borrador: el módulo la acepta como datos no sellados pero NO la computa (preserva condición de módulo hoja). Spec-primero: el resto de Génesis no recibe código hasta cerrar este documento.

**Fuente:** directiva del usuario 2026-06-14/15 (`attached_assets/Pasted-Creo-que-ah-hay-un-cambio-de-nivel-...`, `attached_assets/Pasted-Si-la-seguridad-depende-...`). Marcada como cambio de nivel arquitectónico.

**Frase núcleo:** *"La red neuronal no debe contener la civilización. Debe saber entrar en la biblioteca."*

---

## Regla #0 — NOT CRYPTOGRAPHICALLY SECURE

Nada de lo descrito aquí (Kaprekar, firmas radicales, HoloNode, "superficie de observabilidad", operadores de acceso) es criptografía segura ni debe presentarse como irrompible. Postura idéntica a `kaprekar.py` (`CRYPTOGRAPHICALLY_SECURE=False`). Cualquier afirmación de seguridad se formula como propiedad **verificable y medible**, nunca como imposibilidad matemática sin demostración formal.

---

## Regla de disciplina — clasificación conceptual (antes de construir)

Activo principal del proyecto: **proteger el núcleo conceptual**, no escribir más código. Ante cada idea nueva, clasificarla ANTES de implementar:

- **Axioma** — verdad base no derivable; se asume, no se demuestra dentro del sistema.
- **Operador** — transformación/función que actúa sobre el sistema (p. ej. los pivotes P_T/P_R/P_K, Kaprekar).
- **Implementación** — código concreto que materializa un operador o axioma; reemplazable sin tocar la capa de arriba.
- **Interpretación** — lectura semántica/narrativa; NO es contrato. No mezclar con axioma ni operador.

Mantener esta separación permite que Génesis crezca durante años sin volverse caótico: cambiar una implementación no toca el axioma; reinterpretar no altera el operador.

---

## 1. Tesis rectora — IA como operador, no como sistema

La IA **NO es el sistema, es un operador dentro del sistema**. El centro no es el modelo; es la arquitectura auditable y verificable que gobierna a los modelos (interfaces, contratos, flujos, falsadores).

**Por qué:** si Génesis dependiera de un modelo concreto, un modelo futuro mejor obligaría a rehacer media arquitectura. Con interfaces/contratos/flujos, se cambia el operador y el resto sigue funcionando.

**Árbol objetivo:**

```
GENESIS = { Kernel · Scheduler · Memoria · NodePacket · RadicalSignature ·
            Kaprekar · DataKai · HermesBroker · Plugins · IA }
IA      = { GPT, Claude, Gemini, Llama, Mistral, …, también modelo propio }
```

El modelo propio es *además*, no *en vez de*. Operadores intercambiables bajo el mismo marco.

---

## 2. Arquitectura híbrida — dos capas

1. **Capa simbólica / determinista**: Kaprekar (P_K), A_∅ Radikal Algebra, BASE RADIKAL, reglas, contratos, falsadores, flujos. Verdad verificable. Es donde el conocimiento importante termina cristalizando (test, spec, paquete G6Gem).
2. **Capa estadística**: redes neuronales pequeñas especializadas (RadicalSignature, clasificación de NodePacket, recuperación de memoria, planificación de tareas, razonamiento algebraico). Millones / decenas de millones de params, entrenables y ejecutables localmente. NO competir entrenando un modelo gigante.

El conocimiento nunca queda solo en una red neuronal: siempre termina convertido en estructura verificable.

---

## 3. Modelos pequeños como navegadores de memoria

Fórmula: **modelo pequeño + memoria holográfica + álgebra de pivotes = inteligencia útil comprimida**.

El modelo no almacena la civilización; aprende a **navegar** una estructura matemática ya ordenada: recuperar, comprimir, asociar, priorizar, traducir entre pivotes. *El modelo no es la memoria; es el navegador de la memoria.*

---

## 4. HoloMemory / HoloNode (Mn3m051n3) — memoria estructurada

Memoria holográfica: cada fragmento es proyección del todo a distinta resolución. Unidad mínima propuesta `HoloNode` v0.2 (esquema enriquecido tras analizar el prototipo de integridad, §8):

```
HoloNode = {

  # --- CAPA DE INTEGRIDAD / PERSISTENCIA (la que cubre el prototipo) ---
  node_id,                    # identidad estable
  schema_version,             # evolución del contrato (p.ej. "0.2")
  created_at,                 # timestamp REAL UTC (no hardcodeado — ver §8 regresión v2)
  hash_algo,                  # "sha256" — declarado, no asumido
  canonicalization,          # "json/sort_keys/utf-8/RFC8259-strict" (rechaza NaN/inf)
  crypto_secure: false,       # Regla #0 explícita: integridad NO autenticidad
  prev_hash,                  # encadenamiento append-only
  payload_digest,             # huella canónica del contenido
  self_hash,                  # sello del header (NO del payload crudo — D-HOLO-1)
  sealed_fields,              # QUÉ cubre self_hash; explicitud de qué es mutable
  payload_state,              # full | pruned (D-HOLO-5)
  payload_size,               # bytes del contenido original (qué se purgó)
  pruned_at,                  # tombstone: cuándo/por qué se podó (si pruned)
  caused_by,                  # node_id/correlation_id — enlace causal mínimo (alinea con C2.4)
  payload,                    # MASA DESECHABLE (None si pruned)

  # --- CAPA DE NAVEGACIÓN (lo que convierte el bloque en HoloNode) ---
  summary,                    # proyección a baja resolución — navegable SIN payload
  radical_signature,          # [-1, 0, 1] (A_∅)
  kaprekar_regime,            # punto_fijo | ciclo_unico | multicuenca (COMPUTADO, no etiqueta libre)
  pivot,                      # P_T | P_R | P_K
  confidence,                 # 0.0..1.0
  links,                      # [node_ids] — grafo holográfico
  provenance,                 # origen (ingress/adapter) — trazabilidad
  falsadores                  # condiciones de verificación del nodo
}
```

Mapeo a los tres pivotes existentes: **P_T** dónde viaja · **P_R** qué valor/orientación tiene · **P_K** cómo converge.

**Falsadores:** cada salida del navegador se verifica contra tests, reglas, régimen y coherencia documental.

**Dos capas, una regla:** la capa de integridad permite **verificar y podar**; la capa de navegación permite **recuperar, asociar y comprimir**. Sin `summary`/`radical_signature`/`links`, el `payload_digest` deja un nodo **íntegro pero ciego**: verificable, no navegable. La tesis §3 ("modelo pequeño navega la memoria sin leer todo") vive en la capa de navegación, no en el digest.

---

## 5. Superficie de observabilidad (no "superficie criptográfica")

Formulación-eje: *"La información no está oculta. Está condicionada por su observabilidad."* No es lo mismo que cifrado — es más rico y conecta física, geometría, arte, memoria y teoría de la información. En lugar de una clave única, la información completa emerge solo cuando intersectan correctamente un conjunto de invariantes y restricciones (posición, orientación, instante temporal, espectro, operador algebraico, transformación de base, estado de ChronoSync, …). El espacio de búsqueda deja de ser un vector pequeño y pasa a ser una variedad de muchas dimensiones.

Formulación canónica (verificable, NO irrompible — ver Regla #0):

> "La seguridad emerge de la composición de invariantes algebraicas, transformaciones de base y restricciones espaciotemporales de observación."

Conexión con Mn3m051n3: cada `HoloNode` puede llevar asociada una **función de observación** — no solo datos, sino las condiciones bajo las que esos datos son plenamente observables. Conexión con ChronoSync: el tiempo deja de ser un contador y pasa a formar parte del operador de acceso ("leer el nodo bajo el estado temporal adecuado"). Es un eje de diseño futuro, no un contrato cerrado.

---

## 6. Torre de control (observabilidad)

Panel en tiempo real (dirección VS Code/Replit-like, sin coste de servicio externo): NodePackets en movimiento, módulos activos, llamadas entre agentes, memoria, tests pasando/fallando, coste estimado por operación, estado de cada IA conectada. Relación directa con la capa transversal "Economía computacional" de C2.

---

## 7. Divergencias con el sustrato EXISTENTE (forensic-honesty)

NO confundir nombres parecidos con equivalencia conceptual:

- **`aeth3r_os/OS_KERNEL/holomemory.py` (`HolographicMapper`) ≠ `HoloNode`/Mn3m051n3.** El módulo actual mapea texto→esfera vibracional (hash→frecuencia 432Hz→coords 3D). NO es el nodo de memoria estructurada de esta spec. El nombre colisiona; conceptos separados hasta unificar por spec.
- **`aeth3r_os/GENESIS/model.py` = nano-transformer existente (torch).** Punto de partida posible para "también modelo propio" / modelos pequeños. NO es la arquitectura completa.
- **`aeth3r_core/aeth3r_genesis.py` = monolito heredado** ("fusión monolítica" cuerpo/mente/espíritu). Concepción distinta a la arquitectura modular "IA como operador". NO es la arquitectura final; esta directiva apunta a modularizar, no a otra fusión.

---

## 8. Análisis del prototipo de integridad de Mn3m051n3 (hash-chain .jsonl, 2026-06-15)

El usuario aportó un prototipo (`append_node` / `verify_chain` / `run_falsadores` sobre `mn3m051n3_seed.jsonl`): una **hash-chain append-only** (SHA-256, `prev_hash` + `self_hash` + `digest` de payload) con escudo PII regex y 4 falsadores (F_HOLO-1/2/3/5; F_HOLO-4 suspendido). **NO integrado al repo.** Análisis forense con verificación empírica (sandbox aislado):

**Clasificación conceptual del prototipo:**
- **Operador** legítimo: *digest canónico* (`json.dumps(sort_keys, separators)` → SHA-256) — coincide con el patrón ya canónico del proyecto (`NodePacket` identidad por contenido). Rescatable tal cual.
- **Operador** legítimo: *encadenamiento append-only* (prev/self_hash) — detecta **corrupción accidental** y **tampering ingenuo** (modificar sin recomputar).
- **Interpretación sobrevendida** (no es lo que el código entrega): "Escudo PII L0", "memoria que sobrevive a la pérdida del payload", e implícitamente "inmutable/tamper-proof".

**Hallazgos verificados empíricamente:**
1. **NO es tamper-proof — confirma Regla #0.** Sin clave/firma/anclaje externo, un atacante con acceso al `.jsonl` recompone una cadena "íntegra" (recalcula digest+self_hash y propaga prev_hash): `verify_chain()` devuelve PASS sobre una historia **falsificada**. Es integridad (detección de alteración accidental), NO autenticidad. Debe declararse `NOT CRYPTOGRAPHICALLY SECURE` explícitamente.
2. **F_HOLO-1 es un falso verde.** Afirma "el core sobrevive a la pérdida del payload" pero solo compara `digest`/`annotations` en una copia en memoria — **nunca pasa por `verify_chain`**. Al descartar el payload (`payload=None`) y verificar de verdad, la cadena **ROMPE**: `self_hash` sella el payload crudo (vía inclusión directa en `core`), así que sin payload el hash no cuadra. **El diseño contradice la tesis holográfica** (§3.10 STELE: la estructura debe sobrevivir aunque el contenido se pierda).
3. **Branch de timestamp ISO es código muerto.** `datetime.now(...) if 'datetime' in globals() else str(time.time())` — `datetime` nunca se importa, así que el timestamp es **siempre** `str(time.time())`; el branch ISO no se ejecuta jamás.
4. **`annotations` no están selladas** (viven fuera de `core`): `pk_regimen`/`pivot`/etc. se mutan sin romper `verify_chain`. Puede ser correcto (capa interpretativa revisable) pero **debe declararse**, no quedar implícito — y F_HOLO-1 "annotations sobreviven" es trivial porque nadie las protege.

**Otros caveats (no bloqueantes):** escudo PII = 2 regex (falsos negativos masivos: teléfono/IBAN/SSN/nombre/dirección; falsos positivos: la regex de tarjeta marca cualquier 13-16 dígitos, p. ej. un ID o timestamp largo); sin manejo de claves int ni NaN/inf en `json.dumps` (divergencia con la postura RFC 8259 estricta del vault); append+lectura del último nodo no atómico (corrupción bajo concurrencia, sin lock).

**Decisiones de diseño que fija este análisis (para cuando se autorice código):**
- **D-HOLO-1:** `self_hash` debe sellar el **`digest`**, NO el payload crudo. Condición **necesaria, NO suficiente**: habilita podar el contenido pesado sin invalidar el sello, pero la propiedad holográfica completa exige además D-HOLO-5.
- **D-HOLO-2:** el módulo declara `CRYPTOGRAPHICALLY_SECURE = False` y documenta: detecta corrupción/tampering ingenuo, NO resiste adversario con acceso de escritura. Anclaje externo (firma/notarización) queda como eje aparte, no presumido.
- **D-HOLO-3:** decidir explícitamente si `annotations` se sellan o son capa mutable declarada; F_HOLO-1 debe pasar por `verify_chain` sobre el nodo con payload descartado (hoy es falso verde).
- **D-HOLO-4:** alinear con la postura del proyecto sobre claves int / NaN-inf, o declarar la divergencia (como hace el vault).
- **D-HOLO-5 (contrato de poda verificable):** estado explícito de payload (`payload_state: full | pruned`); `verify_chain` con verificación **condicional** (en `pruned` valida continuidad + sello del `digest`, NO recomputa `digest(payload)` desde un payload ausente); transición auditable `full → pruned` con evento/tombstone que registre cuándo y por qué se podó. Sin este contrato, D-HOLO-1 no basta: el `verify_chain` actual exige `digest(payload_actual)==digest` y rompería igual al podar. **Falsador a añadir:** "payload podado mantiene verificabilidad forense (continuidad + sello) SIN reclamo de autenticidad". **Coste honesto (revisión architect, implementación):** el `lifecycle` (payload_state/pruned_at) vive FUERA del sello — requisito para no romper la continuidad — luego el tombstone es **auditable pero NO tamper-evidente**: un adversario con acceso de escritura revierte `pruned→full` sin que `self_hash` lo delate. Tamper-evidencia del ciclo de vida exigiría firma externa (eje aparte, no presumido). Falsador F_HOLO-9 fija la limitación.
- **D-HOLO-6 (robustez del auditor):** `verify_chain` debe tipificar línea/JSON inválido como **fallo forense limpio** (reporte), no romper por excepción no controlada.

**Qué cubre y qué falta vs contrato `HoloNode` (§4):** el prototipo es la **capa de integridad/persistencia** (id, payload, digest, encadenamiento), no el `HoloNode` conceptual. Faltan: `radical_signature` (A_∅), `pivot`, `kaprekar_regime` (hoy solo etiqueta en annotations, sin computar — F_HOLO-4 suspendido), `confidence`, `links`, `summary`. Es **una pieza, no el nodo**.

### 8.1 Iteración v2 del prototipo (`append_node` rev, 2026-06-15) — verificado empíricamente

El usuario aportó una segunda versión que separa `header` (huella) de `payload` (masa) y define `self_hash = canonical_digest(header)`. Análisis empírico (sandbox aislado, `append_node` no escribe a disco):

**Lo que CERRÓ (verificado):**
- **D-HOLO-1 resuelto — pero SOLO para la integridad local del bloque podado**, NO para autenticidad ni para continuidad/causalidad de cadena. `self_hash` ahora sella el `header` (que contiene `payload_digest`), NO el payload crudo. F_HOLO-1 v2 **sí pasa por el camino de hash real** (`canonical_digest(header) == self_hash`): al purgar `payload=None`, el sello del bloque sobrevive y la huella sigue conocida. Esto es real, no el falso verde de v1. Avance genuino, de alcance acotado.

**Lo que SIGUE abierto / regresiones nuevas (forensic-honesty):**
- **D-HOLO-2 sin resolver, y AGRAVADO.** Verificado: un atacante reescribe `payload`, recalcula `payload_digest` y `self_hash`, y la verificación da PASS sobre contenido falsificado. Sigue siendo integridad NO autenticidad. Peor: los comentarios "VERIFICACIÓN CRIPTOGRÁFICA" y "matemáticamente válida" **reintroducen la sobreventa que la Regla #0 prohíbe**. Falta `crypto_secure=False` declarado.
- **D-HOLO-3 abierto; C) es falso verde trivial.** `annotations` siguen FUERA del header sellado. Verificado: mutar/inyectar annotations NO rompe `self_hash`. La aserción C) "las anotaciones sobreviven intactas" pasa porque **nadie las protege**, no porque haya garantía. "Sobreviven" ≠ "están selladas".
- **D-HOLO-4 abierto.** Verificado: `canonical_digest({"x": NaN, "y": inf})` produce digest sin error (json.dumps por defecto admite NaN/Infinity) → canonicidad cross-runtime rota, divergencia con la postura RFC 8259 del vault.
- **D-HOLO-5 solo parcial.** Purgar ya no rompe el sello, pero no hay `payload_state`, ni tombstone, ni verificador que distinga un nodo `pruned` legítimo de uno corrupto. La poda funciona pero **no es auditable**.
- **Regresión NUEVA — `timestamp` hardcodeado.** v2 fija `"2026-06-15T00:00:00Z"` literal (el comentario "Mapeado a UTC estricto" miente: no es la hora, es una constante). v1 al menos variaba (`str(time.time())`). Verificado: dos nodos distintos comparten timestamp → metadato temporal inútil, y como va dentro del header sellado, sella una mentira.
- **Regresión — `verify_chain` eliminado.** v2 ya no trae verificador de continuidad de cadena; F_HOLO-1 v2 valida UN nodo aislado, no la cadena. El print "La cadena no se rompe" sobre-afirma: prueba un bloque, no el encadenamiento `prev_hash`.

**Hueco arquitectónico mayor (responde a "qué dato/metadato falta según coherencia"):** v2 optimiza la **integridad de la poda** pero ignora la **navegabilidad post-poda**. El `payload_digest` sirve para *verificar*, no para *recuperar/asociar*. Al purgar el payload queda un nodo **íntegro pero ciego**. La tesis §3 (modelo pequeño que navega sin leer todo) exige la capa de navegación (`summary`, `radical_signature`, `links`, `kaprekar_regime` computado) — ver esquema enriquecido `HoloNode` v0.2 en §4. Sin ella, esto es un log con hashes, no memoria holográfica.

**Inventario de dato/metadato faltante (coherencia arquitectónica) — clasificado por necesidad:**
- *Esencial para honestidad/auditoría:* `crypto_secure=False` (D-HOLO-2/Regla #0), `sealed_fields` (qué cubre el sello), `created_at` real, `hash_algo` + `canonicalization` declarados (D-HOLO-4), `payload_state`+`pruned_at`+`payload_size` (D-HOLO-5), `schema_version`, `caused_by`/`correlation_id` (enlace causal mínimo — alineación temprana con C2.4 causal trace, no dejarlo para después).
- *Esencial para que sea HoloNode (navegación):* `summary`, `radical_signature` (A_∅), `kaprekar_regime` computado, `pivot`, `confidence`, `links`, `falsadores`, `provenance`.
- *Eje futuro (no bloqueante):* función de observación (§5 superficie de observabilidad).

**Contrato de verificación mínimo (v2+) — para que F_HOLO-1 no se lea como prueba de cadena:** un verificador honesto debe cubrir DOS niveles: (1) **bloque** — `canonical_digest(header) == self_hash` y, si `payload_state=full`, `canonical_digest(payload) == payload_digest`; (2) **continuidad** — `header.prev_hash == self_hash` del nodo anterior, recorriendo toda la cadena. F_HOLO-1 v2 solo ejerce (1) sobre un nodo: NO es prueba de cadena. Reintroducir `verify_chain` (eliminado en v2) con ambos niveles es requisito antes de cualquier código.

---

## 9. Próximo paso (no ejecutado)

Cerrar las decisiones abiertas de esta spec a nivel global (contrato de la capa de operadores IA, decisión sobre si `HoloNode` unifica o reemplaza a `HolographicMapper`, **cómputo** de la capa de navegación) antes de escribir el resto del código de Génesis. La capa de integridad ya está cerrada e implementada (§10).

---

## 10. Cierre de implementación — capa de integridad (Φ-GEN-001-IMPL-1)

**Autorización:** orden explícita del usuario "Haz Test y pasa por Fuego de Lab para pasar de BORRADOR a IMPLEMENTACIÓN" (2026-06-15).

**Entregado:** `aeth3r_core/mn3m051n3.py` (módulo HOJA, solo stdlib) + `tests/test_mn3m051n3.py` (33 falsadores). Materializa la **capa de integridad** del `HoloNode` v0.2 (§4).

**Decisiones aplicadas:**
- D-HOLO-1: `self_hash = canonical_digest(header)`; el header contiene `payload_digest`, no el payload crudo.
- D-HOLO-2: `CRYPTOGRAPHICALLY_SECURE=False` en módulo y dentro del header (`crypto_secure`); `security_note()`.
- D-HOLO-3: navegación NO sellada, declarada en `header.sealed_fields.unsealed_mutable`. "Mutable por diseño", no garantía.
- D-HOLO-4: `canonical_digest` rechaza NaN/Infinity (`allow_nan=False`) y claves no-string (fail-loud, postura RFC 8259 estricta como el vault).
- D-HOLO-5: estado de poda en `lifecycle` FUERA del sello → podar no rompe `self_hash` ni la continuidad. **Coste declarado:** tombstone auditable pero NO tamper-evidente (F_HOLO-9).
- D-HOLO-6: `verify_node`/`verify_chain` nunca lanzan ante entradas malformadas (líneas JSON inválidas → `parse_failures`; dicts no-canonicalizables → `block_failures` tipificados).
- Contrato de dos niveles: bloque (`digest(header)==self_hash` + `digest(payload)==payload_digest` si presente) + continuidad (`prev_hash` encadenado desde `GENESIS_PREV_HASH`).

**Falsadores (todos por el verificador REAL, anclados a verdad externa):** F_HOLO-1 poda verificable; F_HOLO-2 no-autenticidad (atacante recompone y verify PASS → integridad ≠ autenticidad); F_HOLO-3 tampering ingenuo detectado; F_HOLO-4 continuidad rota detectada; F_HOLO-5 NaN/inf/claves no-str rechazadas; F_HOLO-6 auditor robusto ante línea corrupta; F_HOLO-7 navegación no sellada y declarada; F_HOLO-8 timestamp real; F_HOLO-9 lifecycle no tamper-evidente (limitación fijada); F_HOLO-10 auditor robusto ante dict malformado.

**Estado de pruebas:** 33/33 falsadores OK; suite global **1063 OK**, 1 skipped, cero regresiones. Dos architect reviews de spec + un architect review de implementación (FAIL inicial por sobreventa de tombstone + robustez del verificador → corregido en esta entrega).

**Fuera de alcance (sigue BORRADOR):** cómputo de la capa de navegación (`radical_signature` A_∅, `kaprekar_regime`), capa de operadores IA, unificación con `HolographicMapper`, tamper-evidencia del ciclo de vida (exige firma externa).
