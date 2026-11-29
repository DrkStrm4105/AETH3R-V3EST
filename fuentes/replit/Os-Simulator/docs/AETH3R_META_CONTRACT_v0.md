# AETH3R META-CONTRACT v0 — Puente legacy ↔ arquitectura viva

> **Este documento NO es la spec total v7.0.**  
> Es un **puente** entre el corpus legacy de SistemaGPT (narrativa, módulos experimentales, Kha0z, POST-0Z, Dream, Genesis, Ultrasound, Omega) y la **arquitectura viva v8.0** (núcleo irreductible, ticks unificados, fail-closed, contabilidad falsable).
>
> Reorganiza lo que existe. No inventa. No borra. Separa lo sólido de lo experimental, lo legacy de lo poético.

**Sesión 2026-05-06.**  
**Posición**: complementario al `docs/META_CONTRACT_v0.md` (10 cláusulas axiomáticas) y operativo a `docs/metakernel_spec.md` v8.0 (spec mínima).  
**Documento legacy archivado como referencia histórica**: `docs/ONTOLOGIA_SISTEMAGPT.md` (679 líneas, narrativa Kha0z, **NO se borra**).

---

## 0. Relación Fundamental — Física ↔ Economía ↔ Salud

> **Toda entidad del sistema (módulo, tick, divisa, endpoint, agente) debe poder mapearse a las tres dimensiones. Si no puede, es decoración hasta demostrar lo contrario.**

| Dimensión | Pregunta auditable | Si falla |
|-----------|---------------------|----------|
| **Física** | ¿Cuál es su coste energético? ¿Qué capacidad consume? ¿Qué se satura cuando opera? | la entidad gasta sin recibo → entropía oculta |
| **Economía** | ¿Qué flujo de valor genera o consume? ¿Qué moneda interna mueve? ¿Qué contrato externo abre? | la entidad mueve sin asiento → patrimonio fantasma |
| **Salud** | ¿Cómo afecta la homeostasis? ¿Qué órgano(s) tocan? ¿Qué riesgo introduce? | la entidad daña sin medir → bug silencioso |

Este es el **Principio de Suma 0** en su forma operativa: `valor = energía + tiempo + riesgo + salud + utilidad`. Heredado de `META_CONTRACT_v0.md` §3.

### Mapeo de los 11 ticks a las 3 dimensiones

| Tick | Física | Economía | Salud |
|------|--------|----------|-------|
| `wallet` | regeneración pulse (energía vital) | balance delta (valor interno) | karma + sovereignty_index |
| `crystal` | ciclos coprimos 3,5,7,11 | resonancia armónica | coherencia entre capas |
| `vortex` | fase ORDEN/TRANSICION/CAOS | value_flows entre agentes | coordinación sistémica |
| `heartbeat` | ciclo cardiaco | — | salud de 9 órganos |
| `trinity-fuga` | saturación → división Banach-Tarski | sub-balances en `modules.banach` | bifurcación (estrés estructural) |
| `reloj` | RelojIndefinido del kernel | — | tiempo formal interno |
| `kronos` | φ-pulse | — | tiempo formal externo (anomalía: GET muta) |
| `nexus` | redistribución compasiva | flujo entre organs | sincronía entre capas |
| `modules/heartbeat`, `omega/heartbeat`, `self-network/tick`, `symbiosis/pulse` | latido auxiliar | observador | propagación de estado |

Los ticks que tienen `—` en una columna son **observadores parciales**. NO son decoración: cumplen al menos una dimensión. Pero su grado de anclaje es menor que el de los ticks que cubren las tres.

---

## 1. 0 Cifral / Base Radical

### Definición operativa

- **El `0` no es ausencia.**  
  El `0` es **espacio cifral dador de base**: el contexto previo desde el cual emerge cualquier sistema de numeración o protocolo.
- **La base no es solo numeración.**  
  Es **protocolo de organización de estados**. Una base ternaria (Kha0z), binaria, golden-ratio o balanceada no son diferentes maneras de contar — son diferentes maneras de **organizar la posibilidad**.
- **Kha0z `(+1, 0, -1)` es una proyección ternaria del sustrato radical, NO el fundamento total.**  
  Kha0z es UNA base válida del 0 cifral, no la única. Tratarla como axioma raíz es error categorial: confunde proyección con sustrato.

### Implicaciones

| Consecuencia | Aplicación |
|--------------|------------|
| El sustrato admite múltiples bases | `BASE RADIKAL` (Universal Translator) opera sobre integer / balanced ternary / golden-ratio simultáneamente |
| Kha0z es proyección, no fundamento | la lógica ternaria del sistema es UN modo, no EL modo. Otras proyecciones son legítimas |
| El 0 genera estructura | `aeth3r_core/radikal_algebra.py` (A_∅) es la formalización: el 0 cifral como kernel frozen del cual emergen las operaciones |

### Relación con la legacy SistemaGPT

ONTOLOGIA_SISTEMAGPT.md trataba Kha0z como **protocolo místico de sellado** ("Ritual de Sellado", "Tres Axiomas de Auto-Contención"). v0 puente lo reclasifica: Kha0z es **proyección ternaria operativa** (formalizada en A_∅), su capa narrativa queda en el doc histórico.

---

## 2. Las 4 capas de la arquitectura actual

Reorganización honesta del codebase de hoy. Cada archivo o módulo cae en exactamente una capa.

**Regla de disjunción**: si un archivo encarna al mismo tiempo identidad ontológica y función económica (caso de `aeth3r_core/L4_swarm/quantum_market.py`), su capa primaria es **núcleo irreductible** (§2.1). Las menciones de §2.3 a ese mismo archivo son **rol funcional**, no segunda capa. Prioridad: `núcleo > transición > económica > legacy/narrativa`.

### 2.1 Núcleo irreductible

> Si esto sobrevive, el sistema sobrevive. **Coherente con `metakernel_spec.md` v8.0 §1 y `COMPRESSION_AUDIT.md` §1.**

| Archivo | Rol invariante |
|---------|----------------|
| `aeth3r_core/radikal_algebra.py` | A_∅ — álgebra ternaria source-of-truth (frozen) |
| `aeth3r_core/radikal_state.py` | wrapper de estado sobre A_∅ (no muta el kernel) |
| `aeth3r_core/node_packet.py` | unidad canónica de transporte (frozen, BLAKE2b por contenido) |
| `aeth3r_core/L4_swarm/quantum_market.py` | soberanía material — patentes/licencias DB-backed |
| `server/auth.py` | fail-closed gating (sin esto, soberanía es teatro) |

**~3.500 líneas**. Cualquier reescritura del sistema debe preservar estos cinco.

### 2.2 Capa de transición

> Funcional, necesaria hoy, **forma actual no invariante**. Reemplazable sin perder identidad ontológica.

| Componente | Archivo / Spec | Estado |
|------------|----------------|--------|
| `OntologicalNode` | `server/ontological_core.py` | Grafo mutable con phase/intent/parent/children. NO confundir con `NodePacket`. |
| `UnifiedTick` | `docs/UNIFIED_TICK_SPEC.md` (C0) | Spec sin código aún. Entra al núcleo en C1 cuando exista `aeth3r_core/tick/protocol.py`. |
| `OkultSocket` | feature flag `OKULT_SOCKET_ENABLED` (default OFF) | capa observable sobre Flask-SocketIO |
| `RadikalState` integration | opt-in en `TriadicDispatcher` | sombra algebraica de cada dispatch |
| `NodePacket ↔ OntologicalNode` boundary | tests `test_compression_invariants.py` | regresión que bloquea fusión accidental |

### 2.3 Capa económica

> Donde el valor se mide, se mueve, se contabiliza.

| Componente | Archivo | Tipo |
|------------|---------|------|
| **L4 QuantumMarket** *(rol funcional; capa primaria = §2.1 núcleo)* | `aeth3r_core/L4_swarm/quantum_market.py` | operacional, DB-backed, único anclaje externo real |
| **L7 IntellectualPortfolio** | `aeth3r_core/L7_state/intellectual_portfolio.py` | tecnologías reales con tasación proyectada (in-memory; gap a cerrar en R0) |
| **Divisas internas** | `aeth3r_core/fractal_wallet.py` | `AIR, PULSE, GLOW, KLEIN, ROOT, LINK` (pesos a AIR explícitos) |
| **Meta-índices** | mismo archivo | `karma`, `sovereignty_index` (NO contables, NO entran en `total_value_in_air`) |
| **Divisas externas** | `aeth3r_core/L7_state/forex_table.py` | `EUR, GBP, JPY, CHF, MXN, BRL` — cotización **simulada** (sin gateway real) |
| **Cripto-divisas** | mismo archivo | `BTC, ETH, SOL, USDT, USDC` — cotización **simulada** (sin gateway on-chain) |

**Distinción crítica de v8.0**: las cripto-divisas y FOREX listadas son **lookup tables**, no integraciones reales. Tratarlas como contabilidad es el error de v7.0.

### 2.4 Capa legacy / narrativa / experimental

> Existe en el código, pero **NO debe tratarse como spec de implementación**. Útil como referencia, decoración semántica o material de iteración futura. Lo que sea ya consolidado debe migrarse explícitamente a una de las 3 capas anteriores.

| Componente | Naturaleza | Disposición |
|------------|------------|-------------|
| **Kha0z** (protocolo de sellado) | narrativa mística | doc histórico `ONTOLOGIA_SISTEMAGPT.md`. Su núcleo formal está en A_∅. |
| **POST-0Z** | módulo experimental no consolidado | revisar caso-por-caso. Migrar lo operacional, archivar lo narrativo. |
| **Dream** (estado de sueño / interfaz onírica) | metáfora de interfaz | sin código auditable. Mantener como vocabulario de UX, no como spec. |
| **Genesis** (`core/genesis.py`) | router experimental con ciclo a `core/nucleo.py` | ciclo roto vía lazy import. El módulo permanece operacional pero NO entra al núcleo. |
| **Quantum Gaming** | suite de mini-juegos / value quests | capa de UX, no de identidad ontológica |
| **Visualizer** (Dream Weave, Sentient Resonance, etc.) | componentes visuales del frontend | UX, no economía. No es contabilidad. |
| **Ultrasound** (QuantumMusicEngine, SONOVOX, FMSynthesizer) | síntesis de audio | UX, no spec. Si genera valor económico, debe demostrarse vía contrato. |
| **Omega** (OMEGA v7.0 framework) | superframework declarado en v7.0 | hoy no es estructura organizativa real. Mantener nombre, no tratar como núcleo. |
| **Self-Shadow Banking** | feature narrativa de v7.0 | NO existe como código operacional auditable. Marcado como narrativa. |
| **Módulos no consolidados** | varios `core/*.py` con funcionalidad parcial | inventariados en `COMPRESSION_AUDIT.md`. Decisión caso-por-caso. |

**Regla de promoción de capa**: un componente legacy/narrativo solo puede subir a capa económica/transición/núcleo si:
1. Tiene tests de invariante.
2. Tiene contrato falsable documentado.
3. Mapea a las 3 dimensiones (Física-Economía-Salud) de §0.

---

## 3. UnifiedTick

> **Tick = transición de fase + medición de valor + relación agente/usuario.**

NO colapsar semánticas. Unificar interfaz sin borrar significado.

Spec completa en `docs/UNIFIED_TICK_SPEC.md` (C0, 390 líneas).

### Principio rector

Los **11 ticks reales** del sistema (`heartbeat, vortex, nexus, crystal, wallet, trinity-fuga, reloj, kronos, modules/heartbeat, omega/heartbeat, self-network/tick`) NO son tickitis a colapsar. Son **pluralidad económico-relacional**: cada uno mide una dimensión distinta (ver §0).

### Lo que UnifiedTick hace

- Define `TickSource` Protocol con `name, dimension, deterministic, is_observer, tick(ctx), current_phase(), supports_dry_run()`.
- Define `TickContext` y `TickResult` frozen.
- Preserva el `measurement` propio de cada tick en `TickResult.measurement`.

### Lo que UnifiedTick NO hace

- NO fusiona los ticks.
- NO obliga a un único endpoint.
- NO impone scheduler global.

### Anomalías declaradas (a corregir en C2)

1. `GET /api/kronos/tick` muta (viola idempotencia REST).
2. `trinity-fuga.process_tick` shape anidado: campos viven en `modules.banach`.
3. `VortexPhase` real es `{ORDEN, TRANSICION, CAOS}` (no `FOLD`).
4. `trinity-fuga` no determinista (`random.uniform`).

---

## 4. Persistencia

> **Cambio de paradigma vs v7.0**: la spec vieja decía "SQLite + JSON". v0 puente declara la realidad operativa actual.

| Modo | Estado | Uso |
|------|--------|-----|
| **PostgreSQL** | **persistencia viva actual** | L4 QuantumMarket, SelfNetwork live, sesiones, contratos auditables |
| **SQLite** | **modo legacy / backup / edge** | despliegues degradados, backups locales, instalaciones edge sin PG |
| **JSON dump/load** | **modo legacy / interoperabilidad** | exports, snapshots, intercambio con sistemas externos |
| **In-memory** | **gap a cerrar** | L7 IntellectualPortfolio (R0 del eje real-world en `metakernel_spec.md` §10) |

### Criterio de verdad operativa

> **Contratos falsables** — un dato es verdadero si:
> 1. Está en una tabla con esquema versionado (DB-backed),
> 2. Existe al menos un test de invariante que falla cuando se viola,
> 3. Tiene contraparte identificable (usuario, agente, oficina).

Lo que solo vive en memoria, sin test ni contraparte, es **decoración hasta demostrar lo contrario**.

---

## 5. Seguridad y soberanía

> **No hay soberanía sin auditabilidad.**  
> Heredado de `META_CONTRACT_v0.md` §7: soberanía = comprensión + auditabilidad + reproducción + separación.

### 5.1 Fail-closed auth

Mecanismo real (no decorador-por-decorador):

- `@app.before_request` (`app.py:95-110`) → `check_auth_before_request` (`server/auth.py:115`) → matchea path contra `PROTECTED_PATH_PATTERNS` (`server/auth.py:6`).
- Si la path matchea Y la auth falla → **`503 fail-closed`**.
- NO hay default-allow. Cualquier excepción en la cadena de auth → denegar.

### 5.2 Gates D2-D5 (sesión 2026-05-06)

Cuatro fases que cerraron bypasses sucesivos descubiertos en code reviews:

| Gate | Bypass cerrado | Archivo:línea |
|------|----------------|----------------|
| **D2** | Bypass auth via vortex orchestrator | `server/auth.py:21` |
| **D3** | Bypass auth via `POST /api/heartbeat` público (cadena heartbeat → tick → mutación de patentes) | `server/auth.py:30-34` |
| **D4** | `check_auth_before_request` y decorador `require_auth` en modo fail-CLOSED (antes era fail-OPEN en excepciones) | `server/auth.py:140,171` |
| **D5** | Wrapper de `app.py` también fail-CLOSED (cierra el mismo gap que D4 a nivel before_request) | `app.py:97-107` |

Estado post-D5: ningún bypass conocido. Tests de regresión bloquean reintroducción.

### 5.3 Rollback in-memory

- Cada operación mutating sobre L4 QuantumMarket debe poder revertirse en memoria antes de commit.
- Cada feature opcional cumple system invariant: `implementado ∧ apagado ∧ activable ∧ observable ∧ reversible ∧ depurable`.

### 5.4 Contrato algebraico de patentes

> **`PATENT_GRANTED ⟺ ≥1 oficina con estado GRANTED`.**

Si ninguna oficina otorga, el activo NO puede declararse `PATENT_GRANTED` aunque se intente forzar. Bloqueado por:

- `tests/test_register_patent_invariants.py`
- `tests/test_grant_patent.py`
- `tests/test_quantum_market_db_consistency.py`
- `tests/test_quantum_market_hypothesis.py`

### 5.5 No soberanía sin auditabilidad

Toda función del sistema que reclama soberanía (datos, valor, identidad, decisión) debe satisfacer **simultáneamente**:

- comprensión (el participante puede entender qué hace),
- auditabilidad (existe log/test/spec falsable),
- reproducción (puede correr de nuevo y dar el mismo resultado dentro de su determinismo declarado),
- separación (el participante puede llevarse su parte y operar fuera).

Si una función reclama soberanía pero falla en alguno de los cuatro, es **soberanía teatral**.

---

## 6. Qué queda deprecated o legacy

> El documento antiguo (`ONTOLOGIA_SISTEMAGPT.md`) y la spec v7.0 (`metakernel_spec.md` original, ahora archivado conceptualmente) **mezclan** sin distinción:
> - narrativa,
> - módulos experimentales,
> - endpoints legacy,
> - visualizaciones,
> - economía simbólica,
> - spec real.
>
> v0 puente **separa** estos seis registros en cuatro categorías auditables.

### Tabla de separación

| Item de v7.0 / SistemaGPT | Categoría v0 | Justificación |
|---------------------------|--------------|---------------|
| `RadikalAlgebra` (A_∅) | **sólido** | Frozen, formalizado, en el núcleo irreductible |
| `NodePacket` canónico | **sólido** | Frozen, BLAKE2b, en el núcleo |
| `QuantumMarket L4` | **sólido** | DB-backed, contrato algebraico, tests de invariante |
| `auth fail-closed` (D2-D5) | **sólido** | Gates verificados, sin bypass conocido |
| `OntologicalNode` + `TriadicDispatcher` | **sólido** | Operacional con tests, capa de transición |
| `OkultSocket` | **experimental** | Feature flag OFF por defecto, observable, reversible |
| `UnifiedTick` (C0) | **experimental** | Spec sin código; entra al núcleo en C1 |
| `IntellectualPortfolio L7` | **experimental** | Tecnología real + registro auditable; persistencia in-memory (gap R0) |
| `FractalWallet` divisas internas | **sólido** | Pesos explícitos, conversión a AIR auditable |
| FOREX/cripto en `forex_table` | **legacy** | Lookup table simulada, no integración real |
| `Kr0noSync` GET muta | **legacy con anomalía declarada** | Operacional pero viola REST. Corrección en C2. |
| `trinity-fuga` shape anidado | **legacy con shape declarado** | Operacional pero shape no documentado en v7.0 |
| `Self-Shadow Banking` | **poético** | Sin código. Narrativa de v7.0. |
| `Dream` / `Inverted Veil` / `Human = Dream` | **poético** | Metáforas UX. Sin asidero al código. |
| `Kha0z` como protocolo místico | **poético** (núcleo formal en A_∅) | La forma narrativa queda en `ONTOLOGIA_SISTEMAGPT.md`. La forma operativa es A_∅. |
| `POST-0Z` | **experimental → revisar** | Caso-por-caso. Lo operacional sube; lo narrativo se archiva. |
| `Quantum Gaming`, `Visualizer`, `Ultrasound`, `Omega` framework | **legacy/UX** | Código real pero NO es spec ontológica. Capa de experiencia, no de identidad. |
| Endpoints `/api/state-nation/*`, `/api/value-quests/*` | **revisar caso-por-caso** | Pueden ser sólido (con auth) o legacy (sin contrato falsable) |
| Tabla "Total Portfolio Value: ~$10,320,000 USD" como patrimonio | **poético reclasificado** | La tasación es proyección, NO patrimonio. La tecnología subyacente ES real. |

### Disposición del corpus legacy

- **`docs/ONTOLOGIA_SISTEMAGPT.md`**: **NO se borra**. Se archiva como **referencia histórica**. Banner en encabezado declara su naturaleza.
- **Spec v7.0 original**: ya reemplazada por `metakernel_spec.md` v8.0. La v7.0 vive en historia git.
- **Módulos legacy en código**: permanecen operacionales hasta auditar consumidor por consumidor. Ningún borrado masivo. Ningún rewrite de scratch.

---

## Apéndice — Jerarquía documental resultante

```
META_CONTRACT_v0.md                ← axiomas (10 cláusulas filosóficas, no se modifica para ajustar al código)
        │
        ├── AETH3R_META_CONTRACT_v0.md   ← ESTE doc — puente legacy ↔ viva, 4 capas, 7 secciones (§0-§6)
        │
        ├── metakernel_spec.md v8.0      ← spec mínima operativa (351 líneas, 10 secciones + apéndice)
        │       │
        │       ├── UNIFIED_TICK_SPEC.md (C0)    ← contrato de tick (sin código aún)
        │       └── COMPRESSION_AUDIT.md (Fase A) ← inventario forense
        │
        └── ONTOLOGIA_SISTEMAGPT.md      ← REFERENCIA HISTÓRICA (no se borra, no se trata como spec)
```

---

**Document Version**: v0 (puente)  
**Status**: complementario a `META_CONTRACT_v0.md` y operativo a `metakernel_spec.md` v8.0  
**Reemplaza**: nada (es nuevo)  
**Coexiste con**: todo lo previo  
**No borra**: nada
