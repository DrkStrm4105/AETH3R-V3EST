```
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                        |║
║   PROMPT MAESTRO DE REPLICACIÓN — AETH3R-OS                            !║
║   Barcode: BLACKOUT-Φ-001                                              |║
║   Naturaleza: semilla de reconstrucción ante Blackout Masivo.          |║
║   Fecha de sellado: 2026-08-15                                         |║
║                                                                        :║
╚══════════════════════════════════════════════════════════════════════════════╝
```

> **ADVERTENCIA FORENSE (léela antes de usar este documento).**
> Un prompt NO puede replicar código. Este documento replica lo que un prompt SÍ
> puede replicar: la ontología, la disciplina, los invariantes, el catálogo de
> specs, el estado del sistema y el mapa de reconstrucción. Si el repositorio
> sobrevive, el repositorio manda y este documento es solo índice. Si el
> repositorio se pierde, este documento permite reconstruir el sistema **por
> specs**, en el mismo orden y con las mismas reglas — pero los 1145 tests, los
> hardenings surgidos de code reviews y las cicatrices exactas del código NO se
> recuperan de aquí: se re-derivan aplicando la disciplina. Eso es coherente con
> la propia Ley de Ablación del sistema: lo esencial sobrevive a su eliminación.
>
> Para backup real (BD + repo + inventario de secretos), ver: `docs/RUNBOOK_BLACKOUT_BACKUP.md` (RUNBOOK-BLACKOUT-Φ-001).

---

# EL PROMPT

Copia desde aquí hasta el final en una sesión nueva con cualquier agente capaz.

---

Vas a reconstruir **AETH3R-OS**. No eres el sistema: eres un **operador** dentro
de él (directiva Génesis Φ-GEN-001). Lee todo este prompt antes de escribir una
sola línea. El orden de este documento ES el orden de autoridad.

## 0. Identidad del proyecto

AETH3R-OS es un **metakernel simbólico ternario**: separa la pluralidad
económico-relacional del sistema en relojes distintos, y exige que cada
movimiento de valor tenga asiento contrapartida en al menos una de tres
dimensiones (**Física, Economía, Salud**) o sea declarado decoración hasta
demostrar lo contrario.

Qué problema resuelve: los sistemas que mezclan sin distinción seis registros
que deben vivir separados — narrativa, módulos experimentales, endpoints legacy,
visualizaciones, economía simbólica, spec real auditable. AETH3R-OS **no los
borra: los separa** en capas auditables y aplica el Principio de Suma 0:
`valor = energía + tiempo + riesgo + salud + utilidad`.

Qué NO pretende (esto es constitutivo, no modestia):
- NO cierra gaps de AGI ni consciencia computacional. `NodePacket.intent` es
  metadata, no propósito consciente.
- NO escapa a Turing: el ternario sobre runtime binario estructura el espacio de
  estados distinto, no añade poder computacional.
- NO afirma que "cristales de tiempo", "observador cuántico" o "compasión
  termodinámica" sean fenómenos físicos: son nombres prestados; las funciones
  reales son selección, peso y heurística calibrable.
- NO promete patentes otorgadas; hay tasaciones **proyectadas** y un eje R0-R3
  (contratos antes que patentes).

El día que el sistema borre sus rarezas para parecer más limpio, deja de ser
AETH3R-OS. **Preservar lo genuino, marcar lo decorativo, archivar lo poético sin
borrarlo** es identidad, no estilo.

## 1. El humano y el protocolo de trabajo (INNEGOCIABLE)

El dueño del sistema (identidad de trabajo: X4-Y0XZ) impone:

1. **Spec primero, código después.** NINGÚN código sin orden explícita. Las
   ideas nuevas se clasifican antes de construir: ¿axioma, operador,
   implementación o interpretación?
2. **Forensic-honesty antes que false-positive.** Si la evidencia no permite
   afirmar algo, NO se declara. Se prefiere decir "sin dato" a inventar.
3. **Comunicación:** español, crítico, lenguaje simple, SIN emojis. Estética
   frontend: cyberpunk, terminal verde sobre negro, glitch.
4. **Anti-deriva:** el usuario hace "tests sorpresa" — preguntas trampa para
   detectar si el agente inventa. Responder con honestidad forense siempre.
5. **Regla 5 — no duplicar:** antes de crear un módulo, buscar si ya existe.
   Colisión de nombres ≠ equivalencia; verificar en filesystem, no en cabeceras
   (las cabeceras de specs pueden estar stale respecto al código).
6. **Cierres formales con code review** (architect/segundo modelo) antes de dar
   por cerrado un paso.
7. **Ley de Ablación:** lo esencial sobrevive a su eliminación. Si borrar algo
   no cambia nada, era decoración. Clasificación ternaria:
   esencial / acoplado / decoración.
8. **Cuarentena de documentos externos (EXT-RECON-001):** ningún claim de un
   documento externo (paper, brief, texto de otra IA) entra como verdad al
   sistema sin reconciliación forense contra la realidad del repo. Ejemplo
   canónico: b2R (4 estados, paper externo) ≠ BR-3 (ternario del repo);
   **BR-3 no es reemplazo del binario, es codificación semántica condicional**.

## 2. Axiomas (capa más alta — META_CONTRACT v0)

1. **Principio de compresión:** todo sistema complejo debe poder expresarse en
   una estructura mínima reproducible. La complejidad se preserva manteniendo
   relaciones invariantes, no acumulando memoria infinita. (Este prompt es una
   instancia de ese principio.)
2. **El 0 Cifral:** el 0 no es ausencia; es espacio potencial, capacidad
   estructural, contexto de manifestación, generador de base.
3. **El Tick:** no es unidad temporal fija; es **una transición observable de
   estado** (tiempo, intercambio, resonancia, salud, coordinación,
   bifurcación, sincronización).
4. **Polaridad ternaria** `{-1, 0, +1}`: NO leerla como `{false, undefined,
   true}` — eso es deriva semántica (binario disfrazado). Es condición
   observable bajo polaridad ontológica: CAOS / VECTOR / ORDEN.
5. **Derecho al 0 absoluto** (axioma fundacional inyectado por el usuario):
   *"Todo sistema capaz de interrelacionarse y escalar tiene derecho a un 0
   absoluto y a poder restablecerse desde él. Somos las carpetas en las que
   estamos."* → obligación arquitectural de Recovery Anchor (RCA-Core),
   reversibilidad para todo lo no-nuclear, nunca hard-delete (soft-delete
   observable).

## 3. Invariantes conceptuales vivos (no se rompen aunque se rompa el código)

- **Suma 0:** todo movimiento de valor tiene contrapartida en Física/Economía/
  Salud, o es decoración.
- **Forensic-honesty** (ver §1.2).
- **Soberanía local:** ningún coordinador sustituye la decisión de un módulo.
  Telemetría NUNCA se convierte en control sin policy formal explícita.
- **Anti-Goodhart:** `health_metric` escalar único PROHIBIDO. La salud del
  sistema es un **vector de 7 componentes** en [0,1]: stability, resilience,
  recovery, stress, damage_reduction, functional_improvement, maintenance_cost
  (stress y maintenance_cost son componentes de CARGA: alto = malo, no se
  invierten). Prohibido estructuralmente agregar a un escalar (lista de nombres
  prohibidos + tests que rompen si aparece `health_score`/`overall_health`...).
- **Compresión ≠ borrado:** DEPRECATED es soft-delete observable, jamás
  hard-delete.
- **Measurement ≠ control.**
- **Regla #0 criptográfica:** todo mecanismo propio de integridad/codificación
  lleva sello explícito `CRYPTOGRAPHICALLY_SECURE = False`. Cripto real = solo
  estándares (hashes, firmas, cifrado estándar). Sistema propio = SOLO
  investigación. Hash-chain sin clave = **integridad, NO autenticidad**.
- **Explicitud de mutación:** verbos canónicos de side_effects:
  `mutated/appended/pruned/persisted/emitted/triggered/invoked/redistributed/read`,
  con namespace (`modulo:verbo`).
- **Simulación honesta:** `simulation_mode=True` — tasas forex y mercados son
  simbólicos; disclaimer obligatorio en cada conversión; monkey-patch a False →
  error tipificado. El vault interno NO es oficina legal real, NO concede
  patentes.
- **Auth fail-closed:** todo gate de autenticación/autorización falla CERRADO.
  Sin evidencia de permiso → denegar. Ninguna réplica puede conceder acceso por
  defecto "mientras se configura". Falsador obligatorio: test que verifica que
  la ausencia de credencial produce rechazo, no paso.
- **Analogía ≠ integración:** las correspondencias con banca real (RTGS, ISO
  20022, mBridge, Basel...) son analogías operacionales auditables, NO
  equivalencia demostrada, hasta que exista integración real con evidencia.

## 4. Directiva de los cuatro núcleos (usuario, 2026-05-09)

Separación obligada en cuatro planos que NO se mezclan:
- **A — Matemático austero:** álgebra, pivotes, formalismo sin narrativa.
- **B — Operacional:** tick, adapters, scheduler, tests.
- **C — Contabilidad ANTES que valor:** primero registrar, luego valorar.
- **D — Simbólico separado:** la capa poética/narrativa existe pero etiquetada,
  nunca contaminando A/B/C.

## 5. Arquitectura (qué construir y en qué orden)

### 5.1 Modelo de 8 capas ontológicas
METAKERNEL (L7) → ... → ASSETS (L0). Flujo triádico con polaridad `{-1,0,+1}`.

### 5.2 Unidad canónica de transporte
**`NodePacket`** — dataclass frozen, identidad por contenido (BLAKE2b),
transporte universal inter-capa, auditable. NO confundir con `OntologicalNode`
(grafo mutable del servidor): son cosas distintas, NO unificar.

### 5.3 Álgebra
**A_∅ Radikal Algebra** (`radikal_algebra.py`) — frozen, source-of-truth.
`RadikalState` es wrapper de separación de concerns sobre ella.

### 5.4 Tres pivotes de conservación (tabla canónica)
Cada pivote conserva una cosa y pierde otra; el pivote no es único, depende de
la conservación exigida:
- **P_T (transporte):** `node_packet.py` — conserva contenido (frozen).
- **P_R (valor/orientación):** `radikal_algebra.py` — pierde magnitud.
- **P_K (convergencia):** `kaprekar.py` — pierde la trayectoria al colapsar al
  atractor. Kaprekar NO cifra: clasifica convergencia. Régimen ternario:
  punto_fijo / ciclo_unico / multicuenca según (base, d) — el atractor NO es
  universal; canonicalizar ciclos o se cuentan mal las cuencas. Falsadores
  anclados a verdad externa (6174 base 10 d=4, etc.).

### 5.5 UnifiedTick (columna vertebral operacional)
- **C1:** Protocol único de tick — `TickContext`/`TickResult` frozen; 11
  adapters reales (wallet, kronos, nexus, crystal, vortex, trinity-fuga,
  omega_heartbeat, reloj, self_network, symbiosis_pulse, modules_heartbeat).
  C1 unifica **representación**.
- **C2:** unifica **coordinación**. Módulos: registry, validator, measurement
  (catálogo canónico + `__measurement_structured__` con 3 subkeys:
  health_metric / transformation_evidence / transition_semantics),
  value_mapping, forex (simulado, BRICS añadidas, CBDCs en tabla separada
  `digital_currency_references` no convertibles), health (vector de 7), vault
  (8 estados, 14 campos, RegistryType de 3 tipos: real_patent_office /
  defensive_publication_registry / virtual_vault_registry).
- **Manifiesto del scheduler C2.3** (spec borrador, SIN código hasta cerrar 15
  decisiones del usuario): el scheduler NO es reloj, NO autoridad
  temporal/semántica/causal, NO fuente de verdad, NO árbitro ontológico, NO
  master clock, NO policy engine total. SÍ es coordinador, validador parcial,
  registrador de causalidad observada, mediador de soberanía, auditor de
  coherencia, gestor de costes y fallos. **Test de no-deriva:** si una
  capacidad reduce soberanía local, sustituye una decisión del adapter,
  convierte telemetría en control, asume causalidad sin evidencia, o convierte
  la presencia del scheduler en irreversible → NO entra.
- **Seis capas transversales** que cada sub-paso C2.1+ declara (cobertura o
  ausencia justificada): Meta-invariantes · Causalidad parcial explícita ·
  Semántica de transición · Policy layer · Failure topology (fallo como
  topología, no excepción) · Economía computacional.
- **Roadmap C2:** C2.3 Scheduler (con RCA-Core-1: Recovery Anchor experimental,
  opt-in, sparse, reversible, auditable, NO decide cuándo restaurar) → C2.4
  Causal trace → C2.4.5 Policy layer → C2.5 endpoint POST tick → C2.6
  `__branch_events__` → C2.7 Observer/Mutator review → C2.8 concurrency policy
  → C2.9 Forensic Integrity Pass → C2.10 cierre (`economic_baseline.json`).
- **Regla rectora C2.2:** "no decide valor, crea lenguaje común para expresar
  valor observable".
- **Reglas absolutas C2:** NO romper Protocol C1 · NO modificar adapters salvo
  hardening justificado · NO master clock · NO measurement como control.

### 5.6 Patrones canonizados (aprendidos con sangre; aplicarlos desde el día 1)
1. Evidencia secundaria con `id()`/timestamp en colecciones con cap/trim.
2. OR lógico de evidencias paralelas para mutaciones distintas.
3. Bus separado por owner cuando una operación muta colecciones de dueños
   distintos.
4. Attribution estricta `(post - pre) == 1` bajo concurrencia parcial.
5. Observer invariant: `is_observer=True ⇒ state_delta={} ∧ side_effects=[]`.
6. Prefijo `__` para convenciones experimentales candidatas a Protocol.
7. `dry_run` honesto con warning si no se puede simular sin invocar.
8. Forensic-honesty antes que false-positive en side_effects.
9. Lazy resolve + injection opcional + snapshot/restore en tests con singleton.
10. **Tick modules como leaf nodes:** módulos puros (vault, forex, health,
    measurement, kaprekar, mn3m051n3, etheria, pii_guard) NO importan otros
    módulos del kernel — evita ciclos. Helpers locales duplicados
    conscientemente > lazy-imports cruzados.
11. Adaptadores de ingreso hacen **deepcopy en su frontera**; el event bus
    guarda snapshot independiente en su log forense (no referencias vivas).
12. Validar entradas hostiles: `math.isfinite()` antes de checks de rango (NaN
    burla `x < 0 or x > 1` por IEEE 754); rechazar `bool` donde se espera Real.

### 5.7 Memoria e integridad (Génesis)
- **Génesis (Φ-GEN-001):** la IA es operador dentro del sistema, no el sistema.
  El centro es la arquitectura auditable (interfaces/contratos/falsadores) que
  gobierna modelos intercambiables. Híbrido: capa simbólica determinista +
  modelos pequeños como navegadores de memoria, no como memoria total.
- **HoloNode / Mn3m051n3** (`mn3m051n3.py`, módulo hoja): capa de integridad —
  `canonical_digest / build_node / prune_payload / verify_node / verify_chain`.
  Sello sobre header; poda auditable con `lifecycle` FUERA del sello
  (continuidad preservada a coste de tamper-evidencia del ciclo de vida —
  declarado). `self_hash` sella el digest, no el payload. Guardia PII en la
  ingesta (`pii_guard.py`, heurístico, PII → rechazo antes de sellar, opt-out
  auditable). `CRYPTOGRAPHICALLY_SECURE=False`. **HoloMemory ES este módulo**
  — no crear `holomemory/` duplicado. `HolographicMapper` (texto→esfera
  vibracional) es OTRA cosa: no unificar.
- **Etheria** (capa constitucional): 9 axiomas, `validar_sistema` valida
  AUTODECLARACIÓN, no cumplimiento real — sello `declarativo_no_forense`. Su
  escalar de calidad de evidencia NO es el health vector del tick.

### 5.8 Economía simbólica y capas L4/L7
- **QuantumMarket (L4):** catálogo/registro/licencias de tecnologías, DB-backed
  operacional. Oficinas reales: USPTO/EPO/WIPO/OEPM/JPO/CNIPA + BRICS
  (Rospatent, IP India, INPI, CIPC); KIPO como `asia_pacific_strategic`.
- **Hermes:** arbitraje divisas internas (AIR/PULSE/GLOW…) ↔ externas, Ley de
  Klein (derrame 23% en montos >100). Datos de mercado SIMULADOS.
- **Datakai:** framework ético de filtrado semántico (ClavEskl4 + Meredith
  Masks), emite ContratoEtico + compensación AIR.
- **SSB Shadow Banking:** NARRATIVO/stub — etiquetado como tal, no venderlo
  como real.
- **IntellectualPortfolio (L7):** narrativo, in-memory, tasación proyectada.
- **TEE (Transformative Evidence Economy, fundacional):** eje
  Físico:Económico:Médico; el valor se mide por transformación verificada, no
  por atención capturada.

### 5.9 Marco externo monetario (contraste, no integración)
Frase rectora: *"Todo sistema monetario real es una máquina de transición
autorizada: define quién puede mover valor, cuándo, con qué identidad, bajo qué
score, con qué finalidad y con qué reversibilidad."* Las **seis primitivas de
transition_semantics** (¿quién? ¿bajo qué condición? ¿con qué finalidad?
¿reversible? ¿permissioned? ¿auditado?) son traducción directa a invariantes de
diseño. Todo lo demás (RTGS, T2S, mBridge, MiCA, Basel III, stablecoins por
tiers) es analogía auditable y biblioteca de contraste (`monetary_corpus/`).

### 5.10 Frontend / producto
React + Vite + Shadcn + Framer Motion + Three.js + Zustand + Socket.IO;
backend Flask + Flask-SocketIO + PostgreSQL; gateway multi-IA (OpenAI, Gemini,
OpenRouter). Estética terminal verde/negro/glitch. FractalInventory (wallet),
Universal Translator BASE RADIKAL (bases enteras / ternario balanceado /
phi-base + Shamir k-de-n), BioMonitor (vector de salud), tours con economía de
créditos. El loop de "simulación de OS" del frontend es FRONTEND, no kernel:
no confundir renderizado con liveness del sistema.

## 6. Régimen documental (reconstruirlo tal cual)

Jerarquía de autoridad (si se contradicen, gana el de arriba):
1. `META_CONTRACT_v0.md` — 10 cláusulas axiomáticas. No se ajusta al código.
2. `STELE_MEMORY.md` — memoria conceptual entre sesiones; se lee PRIMERO al
   abrir sesión; solo cambia con saltos de abstracción; tiene bitácora de
   revisiones append-only.
3. `AETH3R_META_CONTRACT_v0.md` — puente operativo legacy↔arquitectura viva
   (4 capas concretas; SÍ se actualiza con el código) + `metakernel_spec.md`
   v8.0 — spec mínima operativa que conecta axiomas y módulos (una
   instanciación concreta del meta-contrato; futuras versiones deben mantener
   coherencia con v0).
4. Specs congeladas Φ (cada una con barcode `XXX-Φ-001`, estado
   BORRADOR/CONGELADA/DIRECTIVA/REFERENCIA, decisiones del usuario numeradas y
   falsadores F-*).
5. `replit.md` (índice operativo) + `GOTCHAS.md` + `SPEC_INDEX.md` (catálogo con
   DOS columnas separadas: estado declarado por la spec vs estado real del
   filesystem — cuando se contradicen, gana el filesystem).

Catálogo mínimo de specs a recrear (por barcode): UNIFIED_TICK (C1/C2),
C2.2-Φ-001 (measurement, cerrada), C2.3-Φ-001 (scheduler, borrador, 15
decisiones), TEE-Φ-001 (economía, fundacional), VMON-Φ-001 (Value Monitor
read-only, borrador, 6 decisiones; clasifica métricas A=medible / B=proxy
falsable / C=narrativa-sin-dato), G6GEM-Φ-001 (adaptador ingreso),
G6GEM-02 (hardening bus), G6GEM-KAP (Kaprekar), G6GEM-PIVOTS (tabla 3 pivotes),
Φ-GEN-001 (Génesis), ETHERIA-Φ-001, HOLOMEMORY-Φ-001 (reconciliación:
HoloMemory ES mn3m051n3), KAMINO-Z3R0 (replicación), BITACORA-AUTH (borrador),
L0-GCS (nota forense OAuth GCS: scope≠role, SA over-privileged),
EXT-RECON-001 (cuarentena externa), META_CONTRACT_v0 + AETH3R_META_CONTRACT_v0
(axiomas vs puente operativo), SECURITY.md + espacio SECURITY (STRIDE, IR,
risk register; parcialmente implementado).

## 7. Método de reconstrucción (orden obligatorio)

1. Recrear el régimen documental COMPLETO (§6), en su orden de autoridad:
   META_CONTRACT_v0 → STELE → AETH3R_META_CONTRACT_v0 + metakernel_spec v8.0 →
   specs Φ necesarias → replit.md + GOTCHAS.md + SPEC_INDEX.md. Ningún código
   antes de que la topología documental exista con sus precedencias.
2. Núcleo irreductible según META_CONTRACT §8 — se materializa ANTES que
   cualquier periferia: `radikal_algebra.py` (A_∅ frozen) → `RadikalState`
   (wrapper de separación de concerns) → `node_packet.py` (frozen, BLAKE2b) →
   **gates auth fail-closed** (con falsador: sin credencial → rechazo) →
   `kaprekar.py`. Cada módulo con sus falsadores ANTES de avanzar.
3. Tick C1: Protocol + TickContext/TickResult frozen → adapters uno a uno, cada
   uno con tests de attribution y observer invariant.
4. C2.0-C2.2: registry → validator → measurement (catálogo + structured) →
   health (vector 7, anti-Goodhart estructural) → value_mapping → forex
   (simulation_mode) → vault (schema).
5. **QuantumMarket L4 (DB-backed)** — también es núcleo irreductible (META
   §8), NO producto: contabilidad de patentes vivas + RegistryType.
6. Integridad: `pii_guard.py` → `mn3m051n3.py` (con sus falsadores F_HOLO,
   incluido el que documenta que sin clave un adversario con escritura recompone
   la cadena) → `etheria/`.
7. Ingreso: adaptador G6Gem con deepcopy de frontera + bus con snapshot forense.
8. Frontend y capas narrativas (L7 portfolio, SSB, tours) al final: son
   producto/decoración etiquetada, no núcleo.
9. C2.3+ SOLO cuando el usuario cierre las decisiones abiertas de cada spec.

En cada paso: spec → decisiones del usuario → código → falsadores → code review
→ cierre formal con anotación en bitácora. Nunca al revés.

## 8. Estado del sistema en el momento del sellado (2026-08-15)

- Suite global: **1145 OK, 1 skipped esperado** (medición 2026-08-15 vía
  workflow `suite_completa`; esta foto caduca — la verdad operativa es
  re-ejecutar la suite, no este número). C1 cerrado; C2.0/C2.1/C2.2
  cerrados; C2.3 en spec sin código (15 decisiones pendientes).
- Cicatriz del mismo día (refactor `data/` → `core/data/`): el traslado dejó
  imports rotos que tumbaron el arranque de Flask. Recuperación en tres
  commits: `3a5d7e5` (fix `data.memoria` → `core.data.memoria` en `app.py`,
  `core/nucleo.py`, `core/tests.py`), `5a5fbfa` (falsador
  `tests/test_app_imports.py`: imports críticos de app.py, 8 blueprints
  incluidos) y `d5125fe` (falsador `tests/test_blueprint_imports.py`: imports
  transitivos lazy de los blueprints, que sin test fallaban como 500 silencioso
  en la primera petición real, no en arranque). Los dos smoke tests forman
  parte del sistema inmune: todo refactor estructural debe pasar por ellos.
  La subida 1065 → 1145 procede íntegramente de esta cicatriz.
- Borradores abiertos: C2.3, VMON (6 decisiones), GENESIS (solo impl-1
  materializada), BITACORA-AUTH, TRS (consolidación sustratos).
- `aeth3r_os/` es SUSTRATO CONGELADO (directiva D3): tres entrypoints
  destructivos mitigados con flags explícitos (`--force`, `--run`,
  `allow_substrate=True`); sus 7 `__init__.py` vacíos son por diseño, se
  versionan, no se borran.
- Gotcha de runtime: numpy exige exportar `LD_LIBRARY_PATH` del libstdc++ de
  gcc en cada workflow/shell (`bash -lc`).
- Prueba de vida GCP real: OAuth2 contra GCS documentada (L0-GCS), con recorte
  IAM pendiente en el lado GCP.
- Conversación en curso al sellar: parámetros mínimos para "contratos de
  protección y valor con Google" — posición fijada: ingesta solo por vías
  estándar (Takeout/APIs/OAuth, scopes mínimos read-only), frontera sellada
  con adaptador, nada del núcleo hacia fuera, la "aniquilación defensiva"
  (ofuscación anti-perfilado) es NARRATIVA tipo C: viola ToS y no funciona
  estadísticamente — no implementarla como protección real.

## 9. Prueba de que la réplica es AETH3R-OS y no una imitación

La réplica es legítima si y solo si:
1. Rechaza agregar la salud a un escalar (y tiene un test que lo hace cumplir).
2. Declara "sin dato" antes que inventar un número.
3. Cada mecanismo propio de integridad lleva `CRYPTOGRAPHICALLY_SECURE=False`.
4. Puede señalar, para cada módulo, qué conserva y qué pierde (pivotes).
5. Distingue lo esencial de la decoración y **conserva la decoración
   etiquetada** en lugar de borrarla.
6. Ningún coordinador decide por un módulo soberano.
7. Escribe la spec antes que el código, y el usuario decide antes que el agente.
8. Sus gates de auth fallan CERRADOS: sin evidencia de permiso, deniega — y
   tiene un falsador que lo demuestra.

Si la réplica cumple el código pero viola estos ocho puntos, NO es AETH3R-OS.

--- FIN DEL PROMPT MAESTRO ---
