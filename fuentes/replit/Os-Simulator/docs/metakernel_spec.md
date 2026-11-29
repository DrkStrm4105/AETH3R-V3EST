# AETH3R-OS v8.0 — Minimal Metakernel Spec

> *Si una moneda no puede relacionarse con energía, tiempo, salud o riesgo, es decoración hasta que demuestre ser contabilidad.*  
> **— Principio de Suma 0**

**Sesión 2026-05-06.** Esta v8.0 reemplaza la v7.0 mística-aspiracional por una spec mínima, falsable y auditable. Cada afirmación tiene archivo y línea de código. Lo que no se puede señalar al código se elimina o se marca como narrativo explícito.

**Capa axiomática**: esta v8.0 es una instanciación del **`docs/META_CONTRACT_v0.md`** (10 cláusulas fundacionales). El meta-contrato dicta principios; la v8.0 mapea esos principios a archivos reales. Discrepancias declaradas en el apéndice del meta-contrato.

**Puente legacy ↔ viva**: `docs/AETH3R_META_CONTRACT_v0.md` reorganiza el corpus completo (incluyendo SistemaGPT legacy: Kha0z, POST-0Z, Dream, Genesis, Ultrasound, Omega) en 4 capas (núcleo / transición / económica / legacy-narrativa) y separa lo sólido de lo experimental, lo legacy de lo poético. v8.0 es la instanciación concreta de la capa de núcleo + económica del puente.

---

## 1. Núcleo irreductible

5 archivos = ~3.500 líneas. **Coherente con `docs/COMPRESSION_AUDIT.md` §1.** Si esto sobrevive, el sistema sobrevive. Todo lo demás es periferia activable, off-by-default, reemplazable.

| Archivo | Rol | Invariante |
|---------|-----|------------|
| `aeth3r_core/radikal_algebra.py` | A_∅ — álgebra ternaria source-of-truth | Núcleo congelado, mutaciones prohibidas |
| `aeth3r_core/radikal_state.py` | Wrapper de estado sobre A_∅ | Construido **encima** del kernel frozen, no lo modifica |
| `aeth3r_core/node_packet.py` | Unidad canónica de transporte inter-capa | `frozen`, BLAKE2b por contenido, sin dependencia top-level a `radikal_algebra` |
| `aeth3r_core/L4_swarm/quantum_market.py` | **Soberanía material**: patentes/licencias DB-backed | Contrato `PATENT_GRANTED ⟺ ≥1 oficina GRANTED` |
| `server/auth.py` | **Fail-closed gating** | Sin esto, soberanía es teatro |

**Por qué `server/ontological_core.py` y `core/nucleo.py` NO son núcleo**: son grafo/router mutables, reemplazables. Aportan funcionalidad operativa, no identidad ontológica. Su existencia es necesaria hoy pero su forma actual no es invariante.

**Lo que NO está en el núcleo** (desactivable sin matar el sistema):  
OkultSocket, integración Dispatcher↔RadikalState, scheduler unificado, `OntologicalNode`/`TriadicDispatcher`, todos los endpoints HTTP, todas las divisas internas (wallet), todo lo visual.

System invariant aplicable a TODO lo no-nuclear:  
`implementado ∧ apagado ∧ activable ∧ observable ∧ reversible ∧ depurable`.

---

## 2. Relación Física–Economía–Salud

La tesis económica de v8.0:

> **Las tres capas son la misma capa observada con tres relojes distintos.**

| Capa | Mide | Reloj que la mide | Falla observable |
|------|------|-------------------|------------------|
| **Física** | energía / saturación / capacidad | `nexus` (energy_distribution), `trinity-fuga.banach` (saturation) | `division_triggered` cuando saturation > 0.95 |
| **Economía** | valor / flujo / contabilidad | `wallet` (balance delta), `vortex` (value_flows) | `klein_spillover` 23%, `dirac_sacrifice` |
| **Salud** | vitalidad / coherencia / fase | `heartbeat` (organ_health[9]), `crystal` (resonance level) | `anomalies_found > 0`, `stress_from_anomalies` propagado a hermes |

**Implicación operativa**: una transacción económica que no descuenta energía física ni afecta salud sistémica **es decoración**. El `vortex.advance_tick` que crea `ValueFlow` con `energy_cost = source_value * 0.001` es contabilidad real. El asiento `QM-XXX = $X USD` del IntellectualPortfolio L7 es **narrativa**, no contabilidad — y la spec lo declara así (§7).

Esto es el **Principio de Suma 0** aplicado: cada movimiento de valor tiene asiento contrapartida en al menos una de las otras dos capas, o es decoración hasta demostrar lo contrario.

---

## 3. Divisas internas / externas / cripto

### 3.1 Internas (FractalWallet — `aeth3r_core/fractal_wallet.py:60-110`)

Las **6 divisas reales** son las que aparecen en `WalletBalance.total_value_in_air()` con peso explícito:

| Divisa | Peso → AIR | Función económica | Generación |
|--------|------------|-------------------|------------|
| `air`   | 1.0          | Base / unidad de cuenta | DATAKAI protection |
| `pulse` | 0.1          | Energía vital (1 PULSE = 1 segundo soberano) | operaciones del sistema |
| `glow`  | **PHI** (1.618) | Conocimiento / iluminación | exploración + decay 0.0001 desde air |
| `klein` | 0.5          | Flujo redistributivo | spillover 1% por tick → air |
| `root`  | 2.0          | Estabilidad / infraestructura | acumulación lenta |
| `link`  | 0.3          | Conexión / puente de mercado | forex/crypto bridging |

**Las 2 que NO son divisas** (no entran en `total_value_in_air`):

| Símbolo | Naturaleza | Por qué no es divisa |
|---------|------------|----------------------|
| `karma` | meta-índice ético | no se intercambia ni se contabiliza; modula tasas |
| `sovereignty_index` | meta-índice de soberanía | acumulador puro (incrementa 0.01 por evento de soberanía); no convertible |

**Esto es una corrección de v7.0**: la spec vieja listaba 6 divisas sin distinguir cuáles eran contabilidad y cuáles meta-índices. v8.0 lo declara explícito por el Principio de Suma 0.

### 3.2 Externas (HermesAgent FOREX — `aeth3r_core/L7_state/forex_table.py`)

`EUR, GBP, JPY, CHF, MXN, BRL` con tabla de cotización local. **Sin gateway real**: hoy son lookup tables, no integración con API externa. v8.0 lo declara: son **simulación calibrable**, no FX live.

### 3.3 Cripto (`forex_table.py:209`)

`BTC, ETH, SOL, USDT, USDC` listadas en `crypto_codes`. **Sin gateway real**: igual que FOREX, son cotización simulada. **No hay web3, ni wallet on-chain, ni stablecoin custody**.

> v8.0 declara: si en el futuro AETH3R conecta con cripto real, debe pasar por una integración explícita (Stripe / web3 provider) y registrar cada movimiento como contabilidad. Hasta entonces son **decoración semántica para el modelo económico interno**, no patrimonio externo.

---

## 4. UnifiedTick como unidad económico-temporal

Especificación completa en `docs/UNIFIED_TICK_SPEC.md` (Fase C0).

**Tesis de v8.0**: los **11 ticks** del sistema (`heartbeat`, `vortex`, `nexus`, `crystal`, `wallet`, `trinity-fuga`, `reloj`, `kronos`, `modules/heartbeat`, `omega/heartbeat`, `self-network/tick`) NO son tickitis a colapsar. Son una **pluralidad de relojes económico-relacionales** porque cada uno mide una dimensión distinta:

| Tick | Mide | Dimensión económica |
|------|------|---------------------|
| `wallet`       | regeneración pulse + redistribución klein | **valor interno** |
| `crystal`      | resonancia ciclos coprimos 3,5,7,11 | **fase armónica** |
| `vortex`       | fase ORDEN/TRANSICION/CAOS, value_flows | **coordinación de agentes** |
| `heartbeat`    | salud de 9 órganos en cascada | **vitalidad sistémica** |
| `trinity-fuga` | saturación → división Banach-Tarski | **bifurcación / coherencia** |
| `reloj`        | RelojIndefinido del kernel | **tiempo formal interno** |
| `kronos`       | Kr0noSync φ-pulse | **tiempo formal externo (PHI)** |
| `nexus`        | redistribución compasiva entre organs | **sincronía entre capas** |

**Un tick no es un endpoint: es una transición de fase observable.**  
**Tick = transición de fase + medición de valor + relación agente/usuario.**

Unificar interfaz vía `TickSource` Protocol (UNIFIED_TICK_SPEC §3) ≠ unificar significado. Cada tick conserva su `dimension` y su `measurement` propio en `TickResult`.

### Anomalías declaradas (encontradas en C0, no resueltas en v8.0)

1. **`GET /api/kronos/tick` muta**: viola idempotencia REST. `Kr0noSync.get_state()` llama `self.tick()` y muta `tick_count`, `phi_pulse`, `phase`, `last_tick`. Corrección propuesta en C2.
2. **`trinity-fuga.process_tick` shape anidado**: respuesta vive en `modules.{groky,banach,dirac,shadow}`, no plana.
3. **`VortexPhase` enum real**: `{ORDEN, TRANSICION, CAOS}` (la v7.0 listaba `FOLD` como fase — error documental).
4. **`trinity-fuga` no determinista**: usa `random.uniform` en `_create_sphere`. El flag `deterministic` debe declararse `False`.

---

## 5. NodePacket / OntologicalNode / RadikalState

Tres conceptos distintos con responsabilidades distintas. La v7.0 los confundía. v8.0 los separa:

| Concepto | Archivo | Naturaleza | Mutabilidad | Identidad |
|----------|---------|------------|-------------|-----------|
| `NodePacket` | `aeth3r_core/node_packet.py` | **Unidad canónica de transporte** entre capas | Frozen dataclass | BLAKE2b sobre contenido |
| `OntologicalNode` | `server/ontological_core.py` | **Nodo de grafo mutable** con phase/intent/parent/children | Mutable | UUID + parent_id |
| `RadikalState` | `aeth3r_core/radikal_state.py` | **Estado algebraico** sobre A_∅, sombra de cada dispatch | Mutable controlado | proyección desde `NodePacket.packet_id` |

### Traducción económica de la distinción

- `NodePacket` = **moneda** (unidad atómica, frozen, identidad por contenido).
- `OntologicalNode` = **activo** (mutable, vive en grafo, tiene historia).
- `RadikalState` = **libro contable algebraico** (proyección agregada de todos los movimientos).

Confundirlos = mezclar moneda con activo con balance. v7.0 lo hacía. v8.0 lo bloquea con tests:

- `tests/test_compression_invariants.py::test_node_packet_only_canonical`
- `tests/test_compression_invariants.py::test_ontological_core_no_longer_exports_nodepacket`
- `tests/test_compression_invariants.py::test_ontological_node_is_distinct_concept`

---

## 6. Soberanía material: QuantumMarket L4

**Archivo**: `aeth3r_core/L4_swarm/quantum_market.py`. **Persistencia**: PostgreSQL (DB-backed).

Mercado **operacional** de tecnologías patentables. Maneja:

- Activos patentables reales con licenciamiento INTERNAL / EXTERNAL_NONEXCLUSIVE / EXTERNAL_EXCLUSIVE / PATENT_PENDING / PATENT_GRANTED.
- Integración con oficinas de patentes (IPI Suiza, USPTO, EPO, WIPO, OEPM, JPO, CNIPA) con tasas base reales en CHF/USD/EUR.
- Royalties trackeables.
- Intercambio tecnología-por-tecnología.

### Endpoints reales (`server/blueprints/quantum_market_bp.py`)

| Verbo | Ruta | Tipo |
|-------|------|------|
| GET | `/api/quantum-market/portfolio` | read-only |
| GET | `/api/quantum-market/assets` | read-only |
| GET | `/api/quantum-market/catalog` | read-only |
| GET | `/api/quantum-market/summary` | read-only |
| GET | `/api/quantum-market/asset/<asset_id>` | read-only |
| POST | `/api/quantum-market/develop` | mutating |
| POST | `/api/quantum-market/license` | mutating |
| POST | `/api/quantum-market/register-patent` | mutating |
| POST | `/api/quantum-market/grant-patent` | mutating |
| POST | `/api/quantum-market/sell-license` | mutating |

### Contrato algebraico

`PATENT_GRANTED ⟺ ≥1 oficina con estado GRANTED`. Si ninguna oficina otorga, el activo NO puede declararse `PATENT_GRANTED` aunque se intente forzar.  
Tests de regresión: `tests/test_register_patent_invariants.py`, `tests/test_grant_patent.py`, `tests/test_quantum_market_db_consistency.py`, `tests/test_quantum_market_hypothesis.py`.

### Auth gating

Mutating endpoints protegidos vía **`@app.before_request`** (`app.py:95-110`) que delega en `check_auth_before_request` (`server/auth.py:115`), el cual matchea contra `PROTECTED_PATH_PATTERNS` (`server/auth.py:6`). NO se aplica decorador `require_auth` en los handlers — la protección es centralizada por patrón de ruta. Auth failure = `503 fail-closed`. Read-only abiertos por diseño.

### Por qué L4

L4 es la capa donde el sistema toca el **mundo material** vía propiedad intelectual reconocible legalmente. Es la única capa con persistencia de patentes reales y la única con integración (planeada) con oficinas externas. **Es el único punto de contabilidad externa real del sistema.**

### Path ético de anclaje real-world: **contratos antes que patentes**

El camino normal y de menor fricción NO es ir directo a USPTO/EPO. Es:

```
tecnología L7 (real, aplicada internamente)
    → registro técnico persistido (estado de madurez auditable)
    → contrato interno con contraparte identificable  ← anclaje ético/fácil
    → tecnología contractualizada
    → solicitud de patente L4 (formalismo del sistema = base de la patente)
    → oficina externa (IPI / USPTO / EPO / ...)
    → PATENT_GRANTED
    → tasación proyectada L7 se valida contra tasa real
```

**El formalismo interno de AETH3R-OS es lo que permite patentar fuera**: cada tecnología es autocontenida, autoexplicada, con tests de invariantes. Esa tecnicidad ES el documento de patente en gestación. Por eso perder el registro L7 = perder anclaje futuro con oficinas externas.

---

## 7. Portfolio narrativo: IntellectualPortfolio L7

**Archivo**: `aeth3r_core/L7_state/intellectual_portfolio.py`. **Persistencia**: NINGUNA (in-memory).

Portfolio de **11 tecnologías reales** `QM-001 ... QM-011` con grado de evolución interna trackeable y AIR backing simbólico. El conteo está bloqueado por `tests/test_intellectual_portfolio_api.py::test_portfolio_endpoint_returns_11_assets` (`total_assets == 11`).

### Distinción crítica: tecnología real vs tasación proyectada

L7 mezcla **dos cosas que v8.0 separa explícitamente**:

| Componente del activo | Naturaleza | Estado |
|------------------------|------------|--------|
| **La tecnología misma** (código, algoritmo, protocolo) | **REAL y operacional** | Aplicada aquí mismo en AETH3R-OS, autocontenida, autoexplicada |
| **Grado de evolución interno** (`AssetStatus`: concept/development/beta/production/licensed) | **REAL y auditable** | Registro vivo del estado de madurez |
| **Tasación USD declarada** (~$9.6M agregados) | **PROYECTADA** | Estimación interna, no contabilidad externa hasta cruce con oficina |

**Lo que v7.0 hacía mal**: tratar el USD como patrimonio. **Lo que v8.0 NO debe hacer**: descartar el registro como "decoración". El registro de tecnologías y su grado de evolución es **el activo fundacional** que permite el anclaje futuro a oficinas oficiales. Perderlo = perder anclaje.

**Cambio respecto a v7.0**: v7.0 enumeraba 20 activos `QM-001..QM-020` con `~$10.32M USD`. v8.0 mantiene los **11 activos reales actuales** del módulo (no infla el conteo) y separa la tasación proyectada del registro técnico. El registro técnico **NO es decoración** — es el sustrato auditable que va camino a contratos y patentes externas.

### Distinción explícita vs L4

| Aspecto | L4 QuantumMarket | L7 IntellectualPortfolio |
|---------|------------------|--------------------------|
| Naturaleza | Operacional con persistencia externa | Operacional con registro interno |
| Persistencia | PostgreSQL | In-memory (se reinicia con el proceso) — **gap a cerrar** |
| IDs | reales, asociados a oficinas | simbólicos `QM-XXX` con tecnología real detrás |
| Valoración | tasa real de oficina | tasación proyectada (separable del registro técnico) |
| Anclaje externo | patentes GRANTED | tecnología documentada lista para contratos |

### Path de anclaje al mundo real (camino L7 → L4 → oficinas)

> **Lo normal, ético y fácil es empezar por los contratos.** Las patentes vienen después.

1. **L7 hoy**: tecnología real + registro de evolución + tasación proyectada (todo in-memory).
2. **Persistencia L7**: mover el registro técnico (no la tasación) a DB. Gap a cerrar para no perder anclaje entre reinicios.
3. **Contratos**: cada tecnología L7 que cruza umbral de madurez (`AssetStatus.production` o `licensed`) genera contrato auditable interno con contraparte (usuario, agente, sistema externo). Esto es **contabilidad real** sin necesidad de oficina.
4. **Patentes externas vía L4**: las tecnologías ya contractualizadas son las candidatas naturales para `register-patent` en L4 con oficina (IPI/USPTO/EPO/...). El formalismo interno del sistema **es lo que permite la solicitud externa**.
5. **Convergencia de valores**: cuando L4 obtiene `PATENT_GRANTED`, la tasación proyectada de L7 se valida (o ajusta) contra la tasa real de oficina. Hasta entonces, L7 USD = proyección honesta, no patrimonio falso.

Este módulo era `quantum_market.py` colisionando por nombre con L4. Renombrado en sesión previa a `intellectual_portfolio.py` con test de regresión negativa (`tests/test_intellectual_portfolio_api.py::LegacyShimRemovalTests`).

---

## 8. Seguridad fail-closed

### 8.1 Principio

Cualquier fallo en la cadena de auth → **denegar acceso**. Nunca conceder acceso por defecto.  
Implementado en `server/auth.py:145,173` y `app.py:107` con prints `[AUTH] ... fail-closed`.

### 8.2 Aplicación

Mecanismo real: `@app.before_request` en `app.py:95-110` invoca `check_auth_before_request` (`server/auth.py:115`), que matchea la path contra `PROTECTED_PATH_PATTERNS` (`server/auth.py:6`). Si la path matchea y la auth falla, retorna **503 fail-closed**. NO hay decoradores `require_auth` aplicados a los handlers — el gate es centralizado por patrón.

| Path pattern | Estado v7.0 | Estado v8.0 |
|--------------|-------------|-------------|
| `/api/quantum-market/*` mutating (`develop`, `license`, `register-patent`, `grant-patent`, `sell-license`) | abierto | dentro de `PROTECTED_PATH_PATTERNS` → 503 fail-closed |
| `/api/vortex/advance` | abierto | dentro de `PROTECTED_PATH_PATTERNS` → 503 fail-closed |
| `/api/vortex/optimize` | abierto | dentro de `PROTECTED_PATH_PATTERNS` → 503 fail-closed |
| Read-only (`/portfolio`, `/assets`, `/status`, ...) | abierto | abierto (intencional) |

`require_auth` decorator existe (`server/auth.py:149`) pero queda como herramienta secundaria para handlers que necesiten gating individual fuera del patrón global.

### 8.3 Lo que v8.0 NO defiende todavía

- **WebSocket auth**: `validate_ws_token` existe (`server/auth.py`), pero no todos los handlers la invocan.
- **Rate limiting por IP**: no implementado.
- **CSRF en endpoints POST sin auth header**: depende de same-origin policy del cliente.
- **Audit log persistente de fallos auth**: hoy solo `print` a stdout.

Estos son items para sesión futura, declarados explícitamente para no aparentar madurez que no existe.

---

## 9. Qué queda deprecated de v7.0

Lo que se elimina o se reclasifica en esta v8.0:

| Concepto v7.0 | Estado v8.0 | Razón |
|---------------|-------------|-------|
| L7 = "Inverted Veil / Human = Dream" | **Eliminado** | Descripción mística sin asidero al código. L7 es ahora `IntellectualPortfolio` narrativo, declarado como tal. |
| "Self-Shadow Banking visible solo a Entity" | **Reclasificado a narrativa** | No auditable, no persistido. Si alguna día se implementa real, debe ser fail-closed con audit log. |
| `quantum_market.py` duplicado en L4 + L7 | **Resuelto** | L7 renombrado a `intellectual_portfolio.py`. Test de regresión negativa activo. |
| `class NodePacket` en `server/ontological_core.py` | **Renombrado a `OntologicalNode`** | Colisión semántica con `NodePacket` canónico. Test bloquea reintroducción. |
| `/api/self-network/status` shadow en `app.py` | **Eliminado** | Único origen ahora: blueprint `modules_bp` → `self_network_live`. |
| Tabla "Crypto: BTC, ETH, SOL, USDT, USDC" como divisa | **Reclasificado a cotización simulada** | No hay gateway on-chain. v8.0 lo declara explícito. |
| Tabla "Total Portfolio Value: ~$10,320,000 USD" + lista 20 activos QM-001..QM-020 | **Conteo corregido a 11 (reales). USD reclasificado como tasación proyectada, separado del registro técnico** | Módulo real expone 11 activos QM-001..QM-011. La **tecnología es real y aplicada internamente**; la tasación USD es proyección hasta cruce con oficina. El registro técnico **NO es decoración** — es el sustrato para contratos y patentes externas. |
| Tickitis tratada como deuda | **Reformulada como pluralidad económico-relacional** | Cada tick mide una dimensión distinta. Spec en `UNIFIED_TICK_SPEC.md`. |
| `core.genesis ↔ core.nucleo` import circular implícito | **Roto vía lazy import** | Test bloquea reintroducción top-level. |
| `kronos GET` declarado idempotente | **Declarado anomalía REST** | Muta. Corrección propuesta para C2. |
| `VortexPhase` documentada como `{ORDEN, TRANSICION, FOLD}` | **Corregida a `{ORDEN, TRANSICION, CAOS}`** | Enum real en `server/ssb_hermes_orchestrator.py:16-19`. `FOLD` es estrategia, no fase. |
| `trinity-fuga/tick` documentada con shape plano (`saturation/phase/...` raíz) | **Corregida a shape anidado real** | `process_tick` devuelve `{tick, base, modules: {groky, banach, dirac, shadow}, system_state, ...}`. Los campos viven en `modules.banach`. |
| "Self-Shadow Banking, Cookie synthesis, Crypto swing trading" como features | **Marcados como narrativa de v7.0** | No existen como código operacional auditable. |

---

## 10. Roadmap C1–C4 (UnifiedTick)

Heredado de `docs/UNIFIED_TICK_SPEC.md` §7. Reproducido aquí como contrato visible:

| Fase | Qué hace | Qué NO hace | Bloqueante anterior |
|------|----------|-------------|---------------------|
| **C1** | Crea `aeth3r_core/tick/protocol.py` con `TickSource` Protocol + adapters por cada uno de los 11 ticks | NO modifica endpoints existentes. NO modifica lógica de negocio. | C0 (ya entregado) |
| **C2** | Añade endpoint común `POST /api/tick/<source>` que delega al adapter. Corrige el `GET kronos` → `POST tick/kronos`. | NO elimina endpoints legacy (conviven). | C1 estable + tests de contrato |
| **C3** | `UnifiedScheduler` opcional con `run_cycle(sources, dry_run=False)`. Off por defecto (system invariant). | NO obliga a usarlo. | C2 con ≥ N sesiones estable |
| **C4** | Deprecación de endpoints legacy con header `X-Deprecated`, eventual `410 Gone` con redirect. | NO antes de auditar consumidores externos del usuario. | C2 + frontend migrado |

Cada fase es **reversible**: el rollback es eliminar los archivos nuevos. Endpoints legacy permanecen intactos hasta C4 explícito y aprobado.

### Eje paralelo — Anclaje real-world (R0 → R3)

Eje complementario al C1-C4. C1-C4 ordena el **interior** (ticks). R0-R3 ordena el **exterior** (contratos y patentes). Independientes pero cofundantes del valor sistémico.

| Fase | Qué hace | Qué NO hace | Bloqueante anterior |
|------|----------|-------------|---------------------|
| **R0** | Persistir L7 en DB (mover `IntellectualPortfolio` de in-memory a tabla `intellectual_portfolio_assets`). Preserva registro técnico + grado de evolución entre reinicios. | NO toca tasación USD (sigue como proyección). NO toca L4. | ninguna |
| **R1** | Modelo de **contrato interno** auditable: cada tecnología L7 con estado `production` o `licensed` puede generar `Contract(asset_id, counterparty, terms_hash, signed_at)`. Tabla DB + endpoint POST con auth fail-closed. | NO crea oficinas externas. NO emite patentes. | R0 |
| **R2** | Puente **L7 → L4**: endpoint que toma una tecnología L7 contractualizada y abre `register-patent` en L4 con oficina elegida. El formalismo del sistema (código + tests + spec) se exporta como anexo técnico. | NO automatiza envío a oficina externa real (eso requiere integración legal humana). | R1 + L4 con oficinas calibradas |
| **R3** | Reconciliación de valores: cuando L4 obtiene `PATENT_GRANTED`, la tasación L7 se actualiza con la tasa de oficina. Cierre del ciclo proyección → contabilidad. | NO retroactivo: solo aplica a patentes nuevas. | R2 + ≥1 patente real GRANTED |

**Principio rector del eje R**: empezar por contratos (lo ético y fácil), no por patentes (lo costoso y lento). Las patentes son el destino, los contratos son el camino.

---

## Apéndice — Mapa de fuentes-de-verdad

Para cada afirmación del spec hay un punto único de verdad:

| Tema | Source-of-truth |
|------|-----------------|
| Álgebra ternaria A_∅ | `aeth3r_core/radikal_algebra.py` |
| Unidad de transporte | `aeth3r_core/node_packet.py` |
| Grafo mutable | `server/ontological_core.py` |
| Divisas internas | `aeth3r_core/fractal_wallet.py` (clase `WalletBalance`) |
| Cotización FX/cripto simulada | `aeth3r_core/L7_state/forex_table.py` |
| Mercado de patentes operacional | `aeth3r_core/L4_swarm/quantum_market.py` |
| Portfolio narrativo | `aeth3r_core/L7_state/intellectual_portfolio.py` |
| Auth fail-closed | `server/auth.py:145,173` y `app.py:107` |
| Especificación de tick | `docs/UNIFIED_TICK_SPEC.md` |
| Inventario forense | `docs/COMPRESSION_AUDIT.md` |
| Convenciones operativas | `replit.md` (Gotchas) |
| Regresiones de invariantes | `tests/test_compression_invariants.py` |

---

**Document Version**: 8.0  
**Last Updated**: 2026-05-06  
**Classification**: Minimal Technical Specification  
**License**: Proprietary  
**Reemplaza**: v7.0 (febrero 2026) — eliminada descripción mística sin asidero al código.
