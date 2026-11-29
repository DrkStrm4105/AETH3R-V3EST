# AETH3R-OS

AETH3R-OS is a symbolic ternary metakernel designed to revolutionize computing and enable ethical, compassionate information processing for users.

## Run & Operate
- **Arranque**: `npm run dev` (workflow `Start application`) → Express/TS en `:5000` lanza Flask + PostgreSQL.
- **Suite completa**: workflow `suite_completa` (envuelve el comando en `bash -lc` para exportar `LD_LIBRARY_PATH`, requerido por numpy — ver Gotchas). Estado actual: **1145 OK, 1 skipped** (medición 2026-08-15).
- **Suites parciales**: workflows `hermes_unified`, `radikal_algebra`, `node_packet_radikal`.

## Stack
- **Frontend**: React, Vite, Framer Motion, Shadcn/ui, Recharts, Zustand, Three.js, Socket.IO client
- **Backend**: Flask, Flask-CORS, Flask-SocketIO
- **ORM**: Drizzle ORM (frontend), Psycopg2 (backend)
- **Database**: PostgreSQL
- **AI Integrations**: OpenAI (GPT-4o), Google Gemini (2.0 Flash), OpenRouter (DeepSeek V3, Grok-3)
- **Build Tool**: Vite
- **Core Libraries**: SymPy, mido, mpmath, NumPy, cbor2, blake3

## Documentation topology

| Doc | Rol | Cuándo leerlo |
|---|---|---|
| `replit.md` (este) | **Índice operativo, mapa, estado global, roadmap resumido** (gotchas: solo los 3 críticos + puntero) | Onboarding rápido, navegación |
| `docs/GOTCHAS.md` | **Catálogo completo de gotchas vivos** (identidad/cycles, REST, bus forense, adapters, entrypoints destructivos, auditoría `aeth3r_os/`, runtime, helpers) | Antes de tocar tick/adapters/bus/sustrato |
| `docs/STELE_MEMORY.md` | **Memoria conceptual entre sesiones** (continuidad histórica, tesis, invariantes vivos) | PRIMERO al abrir sesión nueva (5-10 min) |
| `docs/UNIFIED_TICK_SPEC.md` | **Autoridad técnica del UnifiedTick** — tabla maestra forense por adapter, hardenings, decisiones, caveats, patrones | Al tocar tick/adapter/registry/validator/vault |
| `docs/C2_2_SPEC.md` (C2.2-Φ-001) | Spec congelada del paso C2.2 (philosophy + 7 sub-pasos cerrados) | Referencia C2.2 |
| `docs/C2_3_SPEC.md` (C2.3-Φ-001) | Spec borrador del scheduler C2.3 (manifiesto, 6 capas transversales, roadmap, 15 decisiones usuario §11, alcance §12). Sin código hasta cierre | Al planificar C2.3+ |
| `docs/TRANSFORMATIVE_EVIDENCE_ECONOMY.md` (TEE-Φ-001) | Filosofía / economía transformativa (eje Físico:Económico:Médico, health_metric, vault diseño) | Junto a STELE §2 antes de C2.3 |
| `docs/VALUE_MONITOR_SPEC.md` (VMON-Φ-001) | Spec borrador del AETH3R Value Monitor: vista observabilidad **read-only** que agrega señales reales (health vector, falsadores, mn3m051n3, integraciones); clasifica métricas A/B/C, proxies falsables tipo B, capa cripto honesta (Regla #0). Reusa `BioMonitor.tsx`, NO duplica health/measurement (Regla 5). 6 decisiones §8. Sin código | Al planificar el monitor de valor/vitales del sistema |
| `monetary_corpus/` | Referencia externa (23 fuentes monetarias semilla) | Contraste vs sistemas reales |
| `docs/G6GEM_ADAPTER_SPEC.md` (G6GEM-Φ-001) | Spec congelada del adaptador de ingreso G6Gem→NodePacket (implementado, 32 tests F1–F9) | Al tocar ingress / adaptadores externos |
| `docs/G6GEM_02_BUS_HARDENING_SPEC.md` (G6GEM-02-Φ-001) | Spec congelada del forensic hardening de `event_bus.emit()` (snapshot independiente en `_event_log`, 4 falsadores FB1–FB4) | Al tocar `server/event_bus.py` / evidencia forense del bus |
| `docs/G6GEM_KAPREKAR_SPEC.md` (G6GEM-KAP-Φ-001) | Spec provisional del pivote de convergencia P_K (Kaprekar): contrato `(x,d,base=10)`, clases `mod`, dominio acotado, F1–F5, postura NO-cripto | Al tocar `aeth3r_core/kaprekar.py` / clasificación de convergencia |
| `docs/G6GEM_PIVOTS_SPEC.md` (G6GEM-PIVOTS-Φ-001) | Tabla canónica seca de los tres pivotes P_T/P_R/P_K: qué conserva, qué pierde, falsador | Al razonar sobre conservación / elección de pivote |
| `docs/GENESIS_SPEC.md` (Φ-GEN-001) | Spec borrador de Génesis: IA como operador, arquitectura híbrida, HoloNode/Mn3m051n3, superficie de observabilidad, Regla #0 NOT CRYPTOGRAPHICALLY SECURE. Sin código | Al planificar arquitectura Génesis / memoria holográfica |
| `docs/ETHERIA_CONSTITUTION_v1.0.md` (ETHERIA-Φ-001) | Capa constitucional **declarativa** (9 axiomas, `validar_sistema` autodeclarado, sello `declarativo_no_forense`, escalar calidad ≠ health vector del tick). Implementada | Al tocar `aeth3r_core/etheria/` / contratos constitucionales |
| `docs/HOLOMEMORY_v0.1_SPEC.md` (HOLOMEMORY-Φ-001) | Reconciliación: HoloMemory = `mn3m051n3.py` existente (NO duplicar, Regla 5); mapeo `annotations≡navigation`, PII guard nuevo, Kaprekar diferido | Al razonar HoloMemory / antes de crear módulos de memoria |
| `docs/G6GEM_LOCAL_CENTER.md` (G6GEM-LOCAL-Φ-001) | Directiva operativa: VS Code centro, Replit/STELE valida no reinventa; 8 reglas heredadas. No es código | Al coordinar entornos local↔Replit |
| `docs/KAMINO_Z3R0_REPLICATION_SPEC.md` (KAMINO-Z3R0-Φ-001) | Spec de replicación, sello `spec_replicable`, estado `pendiente_de_materializacion`. NO producción, sin Dockerfile/ZIP | Al replicar K@m1nO Z3r0 externamente |
| `docs/L0_GCS_BRIDGE.md` (L0-GCS-Φ-001) | Nota forense del cruce autenticación→autorización del Funtor P_T (`hermes-pt`) contra GCS real: prueba de vida OAuth2, escritura en L0, scope≠role, SA over-privileged, recorte IAM pendiente lado GCP | Al tocar credenciales GCP / scripts `*_funtor*.py` / ingreso a Capa 0 |
| `docs/EXTERNAL_DOCS_RECONCILED.md` (EXT-RECON-001) | **Reconciliación forense de documentos EXTERNOS** (investor brief, paper b2R 4-estados, ÆTH3R_CORE v5.0, RDF/SPARQL): qué claim mapea a realidad del repo, qué es inflado/narrativo/distinto-linaje. Cuarentena auditable; complementa v7.2_RECONCILED (interno) | Al recibir docs externos o evaluar claims (b2R≠BR-3, métricas brief≠repo) |
| `docs/PROMPT_MAESTRO_REPLICACION.md` (BLACKOUT-Φ-001) | **Prompt maestro de replicación** ante blackout masivo: ontología, disciplina, invariantes, catálogo de specs, orden de reconstrucción, prueba de legitimidad (7 puntos). NO replica código: replica el método. Si el repo sobrevive, el repo manda | Ante pérdida total del repo, o para sembrar una réplica externa |
| `SECURITY.md` + `docs/SECURITY/` | **Espacio SECURITY** (disciplina que protege a los demás, no genera/enseña/preserva). Política + divulgación responsable + IR (severidad/flujo) + risk register + threat model STRIDE + `INCIDENTS/`. Estado **PARCIALMENTE IMPLEMENTADO** (gap analysis ISO 27001 / NIST CSF 2.0 / CIS / CRA). Regla #0 al frente. Detalle técnico de gotchas de seguridad NO se duplica → `docs/GOTCHAS.md` | Al reportar/gestionar vulnerabilidades o incidentes, o al evaluar postura de seguridad |

**Reglas de prioridad si docs se contradicen:**
- STELE > replit.md (capa ontológica > capa técnica).
- C2_2_SPEC > UNIFIED_TICK_SPEC > TEE para temas C2.2.
- UNIFIED_TICK_SPEC manda en cualquier conflicto sobre tick/adapter/protocol.

## Where things live
- `server/`: Backend Flask application.
- `client/`: Frontend React application.
- `aeth3r_core/`: Core ontológico y algebraico.
  - `node_packet.py`: `NodePacket` canónico (transporte frozen).
  - `ingress/g6gem_adapter.py`: adaptador G6Gem→NodePacket (G6GEM-Φ-001), módulo hoja → `event_bus`. Spec: `docs/G6GEM_ADAPTER_SPEC.md`.
  - `radikal_algebra.py`: A_∅ Radikal Algebra (frozen, source-of-truth).
  - `kaprekar.py`: **P_K** pivote de CONVERGENCIA (hoja, solo stdlib). `route/classify/coordinate/survey/normalize`, régimen ternario punto_fijo/ciclo_unico/multicuenca, `CRYPTOGRAPHICALLY_SECURE=False`. Spec: `docs/G6GEM_KAPREKAR_SPEC.md`.
  - `mn3m051n3.py`: **capa de integridad del HoloNode v0.3** (hoja; stdlib + `pii_guard` hoja, dependencia HOJA→HOJA sin ciclo; `SCHEMA_VERSION="0.3"` tras sync controlado HoloMemory v0.3 — bump de etiqueta sin cambio de forma; `navigation`≡`annotations`, `lifecycle.payload_state`≡`payload_state`). `canonical_digest/build_node/prune_payload/verify_node/verify_chain`, sello sobre header, poda auditable (lifecycle fuera del sello → NO tamper-evidente), ingesta PII en `build_node` (ver `pii_guard`), `CRYPTOGRAPHICALLY_SECURE=False`. Capa de navegación NO computada (sigue borrador). **ES la HoloMemory** (no duplicar en `holomemory/`, Regla 5; `annotations≡navigation`). Spec: `docs/GENESIS_SPEC.md` §10 (Φ-GEN-001-IMPL-1) + `docs/HOLOMEMORY_v0.1_SPEC.md`. Falsadores: `tests/test_mn3m051n3.py` (35: 33 F_HOLO-* + 2 anclas de `SCHEMA_VERSION`).
  - `etheria/{constitution.py,evidence.py}`: **capa constitucional Etheria DECLARATIVA** (hoja, solo stdlib). 9 axiomas, `validar_sistema` valida autodeclaración (NO cumplimiento real, sello `declarativo_no_forense`), `calcular_calidad_evidencia`/`clima` (ASCII, sin emojis). Escalar calidad es declarativo, NO el health vector del tick (anti-Goodhart). `CRYPTOGRAPHICALLY_SECURE=False`. Spec: `docs/ETHERIA_CONSTITUTION_v1.0.md`. Falsadores: `tests/test_etheria_constitution.py`, `tests/test_evidence_quality.py`.
  - `pii_guard.py`: **guardia de ingesta PII básico** (hoja, solo stdlib `re`). `scan/contains_pii`, hallazgos redactados, heurístico (NO exhaustivo, no garantiza ausencia). **CONECTADO a la ingesta**: `mn3m051n3.build_node` lo invoca antes de sellar (`scan_pii=True` defecto); PII → `PiiRejectedError` (subclase de `ValueError`), nodo NO sellado; `scan_pii=False` opt-out auditable. Falsadores: `tests/test_pii_guard.py` + `TestPiiIngestaConectada` en `tests/test_mn3m051n3.py` (F_HOLO-5).
  - `radikal_state.py`: Wrapper RadikalState.
  - `L4_swarm/quantum_market.py`: `QuantumMarket` operacional (DB-backed).
  - `L4_swarm/hermes_agent.py`: **Hermes** — arbitraje divisas internas (AIR/PULSE/GLOW…) ↔ externas, Ley de Klein (derrame 23% en montos >100). OPERACIONAL (simulado: `_simulate_market_data`; intenta `real_market_data.py`). El workflow `hermes_unified` valida la vía única de creación de nodos 'recommendation' en `app.py` (no audita este módulo).
  - `datakai.py`: **Datakai** — framework ético de filtrado semántico (ClavEskl4 + Meredith Masks), emite `ContratoEtico` + compensación AIR. OPERACIONAL (motor de lógica).
  - `L4_swarm/shadow_banking.py`: **SSB = Self-Shadow Banking** — bóveda oculta / "trading onírico" (taskbar frontend `SSB-HERMES`). NARRATIVO/stub (sin persistencia DB real).
  - `L7_state/intellectual_portfolio.py`: `IntellectualPortfolio` narrativo (in-memory).
  - `tick/protocol.py`: **UnifiedTick C1.0** Protocol + `TickContext`/`TickResult` frozen.
  - `tick/adapters/*.py`: 11 adapters reales (tabla maestra forense en UTS).
  - `tick/registry.py`, `validator.py`, `measurement.py`, `measurement_structured.py`, `health.py`, `value_mapping.py`, `forex.py`, `vault.py`: módulos C2.0-C2.2.
- `server/ontological_core.py`: `OntologicalNode` (grafo mutable) + `TriadicDispatcher` + `SeedAgent`. NO confundir con `NodePacket` canónico.
- `tests/`: suite global **1145 OK**, 1 skipped esperado; incluye smoke tests de imports (`test_app_imports.py`, `test_blueprint_imports.py`) — sistema inmune surgido del refactor `data/` → `core/data/`.
- `docs/`: ver Documentation topology arriba.

## UnifiedTick — estado global

**C1 cerrado · C2.0/C2.1/C2.2 cerrados · C2.3 en spec (sin código).** Suite global 1145 OK, 1 skipped.

**Tesis + manifiesto C2:** C1 unificó representación; C2 unifica coordinación. El scheduler **NO es** reloj, **NO** autoridad temporal/semántica/causal, **NO** fuente de verdad ni árbitro ontológico total. **Es** coordinador, validador parcial, registrador de causalidad observada, mediador de soberanía y auditor de coherencia. **Test de no-deriva:** si una capacidad reduce soberanía local, sustituye una decisión del adapter, convierte telemetría en control, o asume causalidad sin evidencia → NO entra.

**Detalle forense por fase/adapter** (C1.0 → C1.1-C-4D, C2.0/.1, C2.2.1–C2.2.Y, tests por componente): tabla maestra en `docs/UNIFIED_TICK_SPEC.md`; sub-pasos C2.2 en `docs/C2_2_SPEC.md`.

**Reglas absolutas C2:** NO romper Protocol C1 · NO modificar adapters salvo hardening justificado · NO master clock · NO measurement como fuente de control · preservar forensic-honesty + soberanía local + explicitud de mutación.

### Patrones canonizados (→ C2.3+)
1. Evidencia secundaria con `id()` o timestamp en colecciones con cap/trim.
2. OR lógico de evidencias paralelas para mutaciones distintas.
3. Bus separado por owner cuando una operación muta colecciones de dueños distintos.
4. Attribution estricta `(post - pre) == 1` bajo concurrencia parcial.
5. Observer invariant `is_observer=True ⇒ state_delta={} ∧ side_effects=[]` (helper de test; promoción a Protocol opcional en C2).
6. `__branch_events__` experimental (prefijo `__` → candidato a Protocol en C2.6).
7. `dry_run` honesto con warning explícito si no se puede simular sin invocar.
8. **Forensic-honesty antes que false-positive**: si la evidencia no permite afirmar un side_effect, NO declararlo.
9. Lazy resolve + injection opcional + snapshot/restore en tests con singleton.
10. Verbos canónicos de side_effects: `mutated/appended/pruned/persisted/emitted/triggered/invoked/redistributed/read`. Enforcement C2.1: verbo no canónico → error; sin `:` → error; sin namespace → warning hasta C2.9.

### Roadmap C2 (resumen — detalle en `docs/C2_3_SPEC.md`)
- **Cerrados:** C2.0, C2.1, C2.2 (7 sub-pasos).
- **Pendiente inmediato:** **C2.3 Scheduler** — spec borrador abierta `docs/C2_3_SPEC.md` (C2.3-Φ-001), bloqueada por **15 decisiones del usuario §11** + directiva de alcance §12 (5 sub-pasos C2.3.0-C2.3.4). Sin código hasta cierre. Incluye `RCA-Core-1` (Recovery Anchor experimental, axioma "derecho a un 0 absoluto").
- **Siguientes:** C2.4 Causal trace → C2.4.5 Policy layer → C2.5 `POST /api/tick/<source>` → C2.6 (`__branch_events__`) → C2.7 Observer/Mutator review → C2.8 concurrency policy → C2.9 Forensic Integrity Pass → C2.10 cierre formal (`economic_baseline.json`).
- **Seis capas transversales** que cada sub-paso C2.1+ debe declarar (cobertura o ausencia justificada): Meta-invariantes · Causalidad parcial explícita · Semántica de transición · Policy layer · Failure topology (fallo como topología, no excepción) · Economía computacional. Detalle en `docs/C2_3_SPEC.md`.
- **Criterio de cierre C2:** scheduler funcional + cada capa con cobertura declarada o ausencia justificada + manifiesto aplicado como test (no solo prosa) + forensic-honesty extendida a causalidad + `economic_baseline.json`. Hasta entonces, C2 está **operativo pero no cerrado**.

### Filosofía transversal (anti-deriva)
- **Anti-Goodhart**: `health_metric` escalar único **prohibido** (C2.2.3). Vector de 7 componentes obligatorio. `algorithmic` collateralization y `opaque` auditability son clasificaciones válidas, NO aprobaciones (C2.2.4). Juicio de riesgo queda para vault/policy.
- **`simulation_mode=True` philosophy** (C2.2.X): tasas forex son simbólicas, no-reales. Disclaimer obligatorio en cada conversión. Si alguien monkey-patchea a False → error tipificado `simulation_mode_disabled`. CBDCs separadas como `digital_currency_references`, NO convertibles en spot.
- **Vault NO es oficina legal real** (C2.2.Y). Registro interno/defensivo/auditable. NO concede patentes. NO sustituye registros oficiales.
- **C2.2 regla rectora**: *"no decide valor, crea lenguaje común para expresar valor observable"*.

## Architecture decisions

- **8-Layer Ontological Model**: METAKERNEL (L7) → ASSETS (L0).
- **Triadic Flow Architecture**: ternary polarity (-1, 0, +1).
- **`NodePacket` as Canonical Unit**: universal inter-layer transport, auditable.
- **Tres pivotes de conservación (P_T / P_R / P_K)**: cada pivote conserva una cosa y pierde otra — P_T transporte (conserva contenido, frozen), P_R valor/orientación (pierde magnitud), P_K convergencia (`kaprekar.py`; pierde la trayectoria al colapsar al atractor). El pivote no es único; depende de la conservación exigida. Kaprekar **no cifra, clasifica convergencia**. Tabla canónica: `docs/G6GEM_PIVOTS_SPEC.md`.
- **Separation of Concerns for `RadikalState`**: wrapper sobre A_∅ frozen.
- **Ring Closure (Camino C ↔ OkultSocket)**: opcional, observable.
- **`TriadicDispatcher` ↔ `RadikalState` (Camino C)**: opt-in, backward-compatible.
- **Resilient Network (`OkultSocket`)**: capa opcional sobre Flask-SocketIO.
- **Tick modules como leaf nodes**: módulos puros (vault, forex, value_mapping, health, measurement) NO importan otros módulos del kernel para evitar ciclos. Helpers locales preferidos sobre lazy-imports cruzados cuando el predicado es estable (patrón canonizado en C2.2.Y vault `_is_json_like`).

## Génesis — Directiva arquitectónica (Φ-GEN-001, BORRADOR / sin implementar)

Dirección declarada por el usuario (IA como **operador** dentro del sistema, no como el sistema; arquitectura híbrida simbólica+estadística; modelos pequeños como navegadores de memoria; HoloMemory/HoloNode/Mn3m051n3; superficie de observabilidad; Regla #0 NOT CRYPTOGRAPHICALLY SECURE). **BORRADOR a nivel global** (operadores IA, HoloMemory, unificación con `HolographicMapper`, cómputo de navegación: sin código). **EXCEPCIÓN IMPLEMENTADA (2026-06-15, Φ-GEN-001-IMPL-1):** capa de integridad del HoloNode en `aeth3r_core/mn3m051n3.py` (D-HOLO-1..6, 33 falsadores, 1063 OK). Detalle completo: `docs/GENESIS_SPEC.md` §10.

## Product

- **Ethical AI**: ethical and compassionate information processing.
- **Digital Sovereignty**: control individual/organizacional sobre activos digitales.
- **QuantumMarket**: catálogo, registro, licencias e intercambio de tecnologías patentables.
- **FractalInventory UI**: gestión de wallet.
- **Universal Translator (BASE RADIKAL)**: bases enteras / ternario balanceado / phi-base + Shamir.
- **Experimental Labs**: FIT-GML + MPQC.
- **Multi-AI Gateway (GENESIS-LM)**: GPT-4o, Gemini 2.0 Flash, DeepSeek V3, Grok-3.
- **Interactive Tour System**: tours guiados con economía de créditos.

## User preferences
- Estilo de comunicación: Lenguaje simple y cotidiano, crítico, sin emojis.
- Idioma preferido: Español.
- Estética: Cyberpunk, terminal verde sobre negro, efectos glitch.
- Disciplina: spec primero, código después. Cierres formales con code review architect. Forensic-honesty obligatoria.

## Gotchas

**Catálogo completo movido a `docs/GOTCHAS.md`** (identidad/cycles, anomalías REST, bus forense, adapters/shape, entrypoints destructivos, auditoría escritores de `aeth3r_os/`, sistema/runtime, helpers duplicados). Léelo antes de tocar tick/adapters/bus/sustrato. Aquí quedan solo los 3 gotchas críticos (seguridad + operación + invariantes):

- **`aeth3r_os/` es SUSTRATO CONGELADO (directiva D3)**: tres entrypoints pueden pisarlo/borrarlo — `bootstrap_aeth3r.py` (exige `--force`), `aeth3r_os/boot.py` (exige `--run`), `aeth3r_os/GENESIS/architect.py` (exige `allow_substrate=True`, expuesto sin auth en GOD MODE vía `POST /api/architect/write|delete`). Todos mitigados 2026-06-05. **No restaurar `aeth3r_os/` a `b017708` exacto: BORRARÍA estas mitigaciones.** Detalle + auditoría completa de escritores en `docs/GOTCHAS.md`.
- **`numpy` requiere `LD_LIBRARY_PATH` (NO se hereda solo)**: cualquier workflow/shell que ejecute numpy debe exportar `export LD_LIBRARY_PATH=$(gcc --print-file-name=libstdc++.so.6 | xargs dirname)` (envolver en `bash -lc '...'`, ver workflow `suite_completa`). NO modificar `.replit`.
- **`NodePacket` ≠ `OntologicalNode`** (transporte frozen vs. grafo mutable) y **`HolographicMapper` ≠ `HoloNode`/Mn3m051n3** (esfera vibracional vs. memoria estructurada): NO unificar ninguno. Resto de invariantes de identidad/ciclos en `docs/GOTCHAS.md`.

## Pointers
- **DVi Universal Value Function**: _Populate with link to documentation_
- **SELF Network Protocol**: _Populate with link to documentation_
- **AI Layer Registry**: _Populate with link to documentation_
- **Time Crystal Cycles**: _Populate with link to documentation_
- **PostgreSQL**: https://www.postgresql.org/docs/
- **Flask Documentation**: https://flask.palletsprojects.com/
- **React Documentation**: https://react.dev/
- **A_∅ Radikal Algebra Formalism**: `aeth3r_core/radikal_algebra.py`
- **`RadikalState` Bug Regression Analysis**: `docs/responses/RESPUESTA_X4_GROK_BORRADOR_BUG.md`
