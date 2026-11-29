# COMPRESSION AUDIT — AETH3R-OS

**Sesión 2026-05-06 (Fase A — inventario forense, sin cambios funcionales)**

Documento generado para responder la pregunta:
> *Si mañana tuvieras que reconstruir AETH3R-OS desde cero en 512 MB, un reloj viejo, o una red degradada, ¿qué sobreviviría necesariamente?*

Cero deletions. Cero refactors. Mapa para decidir.

---

## 0. Masa actual del sistema

| Capa | Files | Líneas |
|------|------:|-------:|
| `aeth3r_core/` | 81 | 25.933 |
| `server/` | 30 | 12.958 |
| `core/` | 66 | 8.090 |
| `scripts/` | 4 | 1.255 |
| `tests/` | 13 | 3.455 |
| `client/src/` | 196 | 52.321 |

Endpoints: **296** `@app.route` en `app.py` + 72 en blueprints.
Top-5 archivos: `app.py` (6.854), `aether_kernel_unified.py` (1.698), `persistence.py` (1.481), `quantum_market.py` (1.201), `nucleo.py` (1.063).

---

## 1. Núcleo irreductible

Sin estos cinco archivos AETH3R-OS deja de ser AETH3R-OS:

| Archivo | Invariante que encarna |
|---------|------------------------|
| `aeth3r_core/radikal_algebra.py` | A_∅ frozen — la ley formal del álgebra hipercompleja |
| `aeth3r_core/radikal_state.py` | proyección observable sin mutar el kernel |
| `aeth3r_core/node_packet.py` | unidad canónica de transporte, idempotente por contenido |
| `aeth3r_core/L4_swarm/quantum_market.py` | soberanía material (patentes/licencias), contrato `PATENT_GRANTED ⟺ ≥1 GRANTED` |
| `server/auth.py` | fail-closed gating — sin esto, soberanía es teatro |

Total: **~3.500 líneas** vs 25k+ en `aeth3r_core`. El 14% es identidad. El resto es soporte o plumaje.

---

## 2. Duplicados confirmados

### 2.1 `NodePacket` × 2 — NO es duplicado funcional, es **colisión de nombre**

| Aspecto | `aeth3r_core/node_packet.py:52` | `server/ontological_core.py:50` |
|---------|----------------------------------|----------------------------------|
| Mutabilidad | `@dataclass(frozen=True)` | `@dataclass` mutable |
| Identidad | `packet_id` = BLAKE2b por contenido (idempotente) | `signature` = SHA256 truncado por id+polarity+phase+ts |
| Campos | `layer, payload, source_module, packet_id, timestamp_iso, correlation_id` | `id, polarity, phase, layer, axioms, logic, state, interface, manifestation, metadata, intent, context, constraints, parent_id, children_ids, timestamp, signature` |
| Concepto | transporte minimalista entre capas | grafo ontológico con linaje y fases |
| Proyección Radikal | sí, contrato formal por slot | no |
| Consumidores | `aeth3r_core/fit_gml_audit.py`, `tests/test_node_packet_radikal.py`, `app.py:24` | endpoints `/api/ontological-core/dispatch` (`app.py:1183`), `/api/ontological-core/observe` (`app.py:1230`) |

**Honestidad**: NO se pueden unificar sin perder semántica. La fix correcta en Fase B no es "importar el canónico" sino **renombrar el de `ontological_core` a `OntologicalNode`** para eliminar la colisión y dejar al canónico como único `NodePacket` operativo.

### 2.2 `/api/self-network/status` × 2 — bug latente real

| Definición | Backend que llama | Forma de respuesta |
|------------|-------------------|--------------------|
| `app.py:1340` (`@app.route`) | `server.self_network.get_network().get_full_status()` | dict directo |
| `server/blueprints/modules_bp.py:193` (`@bp.route`) | `server.self_network_live.get_self_network().get_status()` | `{success: True, ...status}` |

Apuntan a **dos módulos distintos** (`self_network` vs `self_network_live`). En Flask el primero registrado gana — depende del orden de registro de blueprints. Cliente recibe respuesta distinta según orden de import. Decisión necesaria en B3: cuál es la fuente de verdad.

---

## 3. Ciclo de import `core.genesis ↔ core.nucleo`

```
core/nucleo.py:71   →  from core.genesis import handle_genesis        (TOP-LEVEL)
core/genesis.py:116 →  from core.nucleo import get_documents_context  (LAZY, dentro de función)
```

**Estado actual**: ya parcialmente roto vía lazy import en `genesis.py`. `import core.nucleo` no crashea (verificado).

**Forma mínima de romperlo definitivamente**: convertir el import top-level de `nucleo.py:71` a lazy también (mover dentro del método que usa `handle_genesis`). Cero refactor estructural.

**Riesgo de no hacer nada**: si alguien hace top-level en `genesis.py`, vuelve a romper. Mejor consolidar la convención lazy en ambas direcciones.

---

## 4. Tickitis — 6 implementaciones del mismo patrón

Patrón común: `contador (tick_count) + fase + estado`.

| Tick | Definición | Endpoint | Estado mutable |
|------|------------|----------|----------------|
| `execute_heartbeat()` | `server/master_integration.py:215` | `POST /api/heartbeat` | `heartbeat_count`, organ_states, flows |
| `advance_vortex()` | `server/ssb_hermes_orchestrator.py:384` | `POST /api/vortex/advance` | `VORTEX.advance_tick()` |
| `execute_tick()` | `server/nexus_temporal.py:244` | `POST /api/nexus-temporal/tick` | `nx0_clock.tick`, TimeCrystal |
| `tick()` (TimeCrystal) | `aeth3r_core/time_crystal.py:114` | `POST /api/crystal/tick` | `tick_count`, cycles, resonances |
| `tick()` (FractalWallet) | `aeth3r_core/fractal_wallet.py:887` | `POST /api/wallet/tick` | balance.pulse, klein, air |
| `tick()` (TrinityFuga) | `core/physics/trinity_fuga.py` | `POST /api/trinity-fuga/tick` | phase enum (UNIFIED/SATURATING/RESONANT/BIFURCATED) |
| `RelojIndefinido.tick()` | vía `aether_kernel_unified.py` | `POST /api/reloj/tick` | depende del kernel |
| `kronos.tick` | (pendiente verificar) | `GET /api/kronos/tick` | — |

**Observación**: ninguno comparte interfaz formal. Cada uno reinventa `tick()` con su propio shape de retorno. Candidato fuerte a unificación en Fase C (no esta sesión).

**No tocar todavía** (pedido del usuario). Sólo mapeado.

---

## 5. Rutas huérfanas (no referenciadas por `client/src/`)

**Total: 183 de 296 rutas Flask** (62%).

Breakdown por auth × método:

| Auth | Método | Cantidad |
|------|--------|---------:|
| `GATED` | POST/MUT | 3 |
| `OPEN_DEFAULT` | POST/MUT | 98 |
| `OPEN_EXPLICIT` | POST/MUT | 1 |
| `OPEN_GET` | GET | 81 |

**Caveat importante**: "huérfana del frontend first-party" ≠ "sin uso". Pueden ser usadas por:
- scripts CLI (`scripts/*.py`)
- consumidores externos del usuario fuera del repo
- tests de integración no first-party
- llamadas dinámicas con string interpolation que el grep estático no captura

Antes de eliminar cualquier ruta en Fase D, hay que cruzar contra `scripts/` y consultar al usuario.

### 5.1 Tabla completa de huérfanas

Leyenda auth: `GATED` (en `PROTECTED_PATH_PATTERNS`) · `OPEN_GET` (GET sin gate, política actual) · `OPEN_EXPLICIT` (en `UNPROTECTED_PATH_PREFIXES`) · `OPEN_DEFAULT` (POST/etc sin gate explícito).

| Método | Path | Archivo:Línea | Auth | DB |
|--------|------|---------------|------|----|
| POST | `/api/auth/verify` | `app.py:163` | OPEN_EXPLICIT | ✓ |
| GET | `/entropy` | `app.py:330` | OPEN_GET | · |
| POST | `/qml/predict` | `app.py:600` | OPEN_DEFAULT | · |
| POST | `/qml/circuit` | `app.py:640` | OPEN_DEFAULT | · |
| GET | `/aeth3r` | `app.py:739` | OPEN_GET | · |
| POST | `/command` | `app.py:744` | GATED | · |
| POST | `/aeth3r/command` | `app.py:745` | GATED | · |
| GET | `/aeth3r/status` | `app.py:769` | OPEN_GET | · |
| GET | `/api/s0-status` | `app.py:795` | OPEN_GET | · |
| GET | `/api/dream-status` | `app.py:942` | OPEN_GET | · |
| GET | `/api/hypernav-state` | `app.py:1037` | OPEN_GET | · |
| GET | `/api/syntoneikos-status` | `app.py:1064` | OPEN_GET | · |
| GET | `/api/nexus-temporal/crystals` | `app.py:1101` | OPEN_GET | · |
| POST | `/api/ontological-core/dispatch` | `app.py:1183` | OPEN_DEFAULT | · |
| POST | `/api/ontological-core/observe` | `app.py:1230` | OPEN_DEFAULT | · |
| POST | `/api/hardware-explorer/refresh` | `app.py:1325` | OPEN_DEFAULT | · |
| POST | `/api/self-network/broadcast` | `app.py:1350` | OPEN_DEFAULT | · |
| POST | `/api/self-network/receive-probe` | `app.py:1364` | OPEN_DEFAULT | · |
| POST | `/api/self-network/propose-contract` | `app.py:1379` | OPEN_DEFAULT | · |
| POST | `/api/self-network/accept-contract` | `app.py:1396` | OPEN_DEFAULT | · |
| POST | `/api/self-network/request-resource` | `app.py:1414` | OPEN_DEFAULT | · |
| POST | `/api/self-network/update-trust` | `app.py:1433` | OPEN_DEFAULT | · |
| POST | `/api/self-network/report-violation` | `app.py:1452` | OPEN_DEFAULT | · |
| POST | `/api/self-network/adapt-stress` | `app.py:1470` | OPEN_DEFAULT | · |
| POST | `/api/self-network/simulate-encounter` | `app.py:1484` | OPEN_DEFAULT | · |
| POST | `/api/hermes/register-node` | `app.py:1571` | OPEN_DEFAULT | · |
| GET | `/api/hermes/ranking` | `app.py:1589` | OPEN_GET | · |
| POST | `/api/hermes/transitions` | `app.py:1599` | OPEN_DEFAULT | · |
| POST | `/api/hermes/financial/optimize` | `app.py:1622` | OPEN_DEFAULT | · |
| POST | `/api/hermes/financial/recommendation` | `app.py:1634` | OPEN_DEFAULT | · |
| POST | `/api/vortex/optimize` | `app.py:1737` | GATED | · |
| GET | `/api/quantum-observer/status` | `app.py:1749` | OPEN_GET | · |
| POST | `/api/quantum-observer/observe` | `app.py:1759` | OPEN_DEFAULT | · |
| POST | `/api/quantum-observer/compassion` | `app.py:1786` | OPEN_DEFAULT | · |
| POST | `/api/dream-wake` | `app.py:1806` | OPEN_DEFAULT | · |
| GET | `/api/quantum-music/moods` | `app.py:2134` | OPEN_GET | · |
| GET | `/api/mutations/history` | `app.py:2144` | OPEN_GET | · |
| POST | `/api/architect/initialize` | `app.py:2198` | OPEN_DEFAULT | · |
| POST | `/api/architect/install` | `app.py:2270` | OPEN_DEFAULT | · |
| POST | `/api/sovereign/consent` | `app.py:2479` | OPEN_DEFAULT | · |
| POST | `/api/economy/transfer` | `app.py:2633` | OPEN_DEFAULT | · |
| POST | `/api/markets/match` | `app.py:2704` | OPEN_DEFAULT | · |
| POST | `/api/geopolitics/alliance` | `app.py:2718` | OPEN_DEFAULT | · |
| GET | `/api/missions/user/<user_id>` | `app.py:2789` | OPEN_GET | · |
| GET | `/api/lastday/status` | `app.py:2800` | OPEN_GET | · |
| POST | `/api/lastday/force` | `app.py:2813` | OPEN_DEFAULT | · |
| GET | `/api/constitution/status` | `app.py:2834` | OPEN_GET | · |
| GET | `/api/sonovox/audio/<filename>` | `app.py:2972` | OPEN_GET | · |
| GET | `/api/ultrasound/audio/<filename>` | `app.py:3082` | OPEN_GET | · |
| POST | `/api/phonema/generate` | `app.py:3102` | OPEN_DEFAULT | · |
| POST | `/api/phonema/invoke` | `app.py:3152` | OPEN_DEFAULT | · |
| GET | `/api/phonema/bases` | `app.py:3187` | OPEN_GET | · |
| POST | `/api/crystal/tick` | `app.py:3199` | OPEN_DEFAULT | · |
| GET | `/api/crystal/status` | `app.py:3230` | OPEN_GET | · |
| POST | `/api/crystal/modulate` | `app.py:3241` | OPEN_DEFAULT | · |
| POST | `/api/ultra/interpret` | `app.py:3258` | OPEN_DEFAULT | · |
| GET | `/api/ultra/families` | `app.py:3297` | OPEN_GET | · |
| POST | `/api/akashic/sembrar` | `app.py:3317` | OPEN_DEFAULT | · |
| POST | `/api/datakai/process` | `app.py:3346` | OPEN_DEFAULT | · |
| GET | `/api/datakai/status` | `app.py:3382` | OPEN_GET | · |
| GET | `/api/datakai/contracts` | `app.py:3394` | OPEN_GET | · |
| POST | `/api/datakai/mode` | `app.py:3406` | OPEN_DEFAULT | · |
| GET | `/api/datakai/bloch` | `app.py:3436` | OPEN_GET | · |
| POST | `/api/akashic/invocar` | `app.py:3452` | OPEN_DEFAULT | · |
| GET | `/api/akashic/status` | `app.py:3489` | OPEN_GET | · |
| GET | `/api/tours/rewards` | `app.py:3752` | OPEN_GET | · |
| GET | `/api/wallet/chain` | `app.py:3781` | OPEN_GET | ✓ |
| GET,POST | `/api/wallet/checkpoint` | `app.py:3807` | OPEN_DEFAULT | ✓ |
| GET | `/api/wallet/transactions` | `app.py:3839` | OPEN_GET | ✓ |
| POST | `/api/wallet/tick` | `app.py:3876` | OPEN_DEFAULT | · |
| POST | `/api/wallet/convert` | `app.py:3888` | OPEN_DEFAULT | · |
| GET | `/api/hypernav/map` | `app.py:3962` | OPEN_GET | · |
| POST | `/api/hypernav/travel` | `app.py:3974` | OPEN_DEFAULT | · |
| POST | `/api/kronos/validate` | `app.py:4015` | OPEN_DEFAULT | · |
| GET | `/api/kronos/stats` | `app.py:4031` | OPEN_GET | · |
| GET | `/api/hermes/markets` | `app.py:4043` | OPEN_GET | · |
| POST | `/api/hermes/quote` | `app.py:4067` | OPEN_DEFAULT | · |
| POST | `/api/hermes/exchange` | `app.py:4089` | OPEN_DEFAULT | · |
| GET | `/api/hermes/history` | `app.py:4142` | OPEN_GET | · |
| POST | `/api/forex/convert` | `app.py:4237` | OPEN_DEFAULT | · |
| POST | `/api/forex/update` | `app.py:4259` | OPEN_DEFAULT | · |
| GET | `/api/quest-engine/citizen/<citizen_id>` | `app.py:4300` | OPEN_GET | · |
| POST | `/api/quest-engine/accept` | `app.py:4312` | OPEN_DEFAULT | · |
| POST | `/api/quest-engine/progress` | `app.py:4332` | OPEN_DEFAULT | · |
| POST | `/api/quest-engine/complete` | `app.py:4353` | OPEN_DEFAULT | · |
| POST | `/api/quest-engine/refresh` | `app.py:4372` | OPEN_DEFAULT | · |
| GET | `/api/shadow/dream-report` | `app.py:4384` | OPEN_GET | · |
| POST | `/api/trinity-fuga/tick` | `app.py:4411` | OPEN_DEFAULT | · |
| POST | `/api/trinity-fuga/fork` | `app.py:4430` | OPEN_DEFAULT | · |
| POST | `/api/trinity-fuga/coherence` | `app.py:4449` | OPEN_DEFAULT | · |
| POST | `/api/trinity-fuga/base` | `app.py:4472` | OPEN_DEFAULT | · |
| GET | `/api/trinity-fuga/banach` | `app.py:4497` | OPEN_GET | · |
| GET | `/api/trinity-fuga/groky` | `app.py:4509` | OPEN_GET | · |
| POST | `/api/shadow/mission` | `app.py:4521` | OPEN_DEFAULT | · |
| POST | `/api/itisd/request` | `app.py:4556` | OPEN_DEFAULT | · |
| GET | `/api/itisd/pending` | `app.py:4578` | OPEN_GET | · |
| POST | `/api/itisd/negotiate` | `app.py:4590` | OPEN_DEFAULT | · |
| POST | `/api/itisd/preferences` | `app.py:4608` | OPEN_DEFAULT | · |
| GET | `/api/assets/value/<asset_id>` | `app.py:4670` | OPEN_GET | · |
| GET | `/api/assets/amortize/<asset_id>` | `app.py:4682` | OPEN_GET | · |
| GET | `/api/confession` | `app.py:4711` | OPEN_GET | · |
| GET | `/api/breathe` | `app.py:4726` | OPEN_GET | · |
| POST | `/api/reflect` | `app.py:4738` | OPEN_DEFAULT | · |
| GET | `/api/symbiosis/status` | `app.py:4752` | OPEN_GET | · |
| GET | `/api/symbiosis/pulse` | `app.py:4764` | OPEN_GET | · |
| POST | `/api/symbiosis/interpret` | `app.py:4776` | OPEN_DEFAULT | · |
| POST | `/api/trinity/materialize` | `app.py:4790` | OPEN_DEFAULT | · |
| GET | `/api/trinity/artifacts` | `app.py:4831` | OPEN_GET | · |
| GET | `/api/mega/status` | `app.py:4851` | OPEN_GET | · |
| POST | `/api/companion/set` | `app.py:4862` | OPEN_DEFAULT | · |
| POST | `/api/companion/consult` | `app.py:4876` | OPEN_DEFAULT | · |
| POST | `/api/quantum/entangle` | `app.py:4891` | OPEN_DEFAULT | · |
| POST | `/api/quantum/collapse` | `app.py:4906` | OPEN_DEFAULT | · |
| GET | `/api/quantum/visualize` | `app.py:4920` | OPEN_GET | · |
| POST | `/api/echo/record` | `app.py:4932` | OPEN_DEFAULT | · |
| GET | `/api/echo/replay` | `app.py:4947` | OPEN_GET | · |
| POST | `/api/lore/character` | `app.py:4960` | OPEN_DEFAULT | · |
| POST | `/api/lore/tale` | `app.py:4975` | OPEN_DEFAULT | · |
| GET | `/api/lore/prophecy` | `app.py:4990` | OPEN_GET | · |
| GET | `/api/temporal/scan` | `app.py:5002` | OPEN_GET | · |
| POST | `/api/garden/birth` | `app.py:5014` | OPEN_DEFAULT | · |
| POST | `/api/garden/touch` | `app.py:5028` | OPEN_DEFAULT | · |
| GET | `/api/garden/status` | `app.py:5042` | OPEN_GET | · |
| GET | `/api/axioms/relations` | `app.py:5089` | OPEN_GET | · |
| GET | `/api/omega/status` | `app.py:5110` | OPEN_GET | · |
| POST | `/api/reloj/tick` | `app.py:5137` | OPEN_DEFAULT | · |
| GET | `/api/reloj/state` | `app.py:5151` | OPEN_GET | · |
| POST | `/api/ego-rule/calculate` | `app.py:5164` | OPEN_DEFAULT | · |
| GET | `/api/motor-fractal/evaluate` | `app.py:5179` | OPEN_GET | · |
| GET | `/api/neuralink/status` | `app.py:5193` | OPEN_GET | · |
| POST | `/api/subspace/transfer` | `app.py:5250` | OPEN_DEFAULT | · |
| GET | `/api/chrono/sync` | `app.py:5281` | OPEN_GET | · |
| GET | `/api/qm/status` | `app.py:5341` | OPEN_GET | · |
| POST | `/api/qm/observe` | `app.py:5362` | OPEN_DEFAULT | · |
| POST | `/api/qm/link-bridge` | `app.py:5378` | OPEN_DEFAULT | · |
| POST | `/api/qm/root-stabilize` | `app.py:5395` | OPEN_DEFAULT | · |
| POST | `/api/qm/generate-test` | `app.py:5411` | OPEN_DEFAULT | · |
| GET | `/api/qm/verify-chain` | `app.py:5429` | OPEN_GET | · |
| GET | `/api/qm/verify-proof/<int:proof_index>` | `app.py:5442` | OPEN_GET | · |
| GET | `/api/qm/security-report` | `app.py:5455` | OPEN_GET | · |
| POST | `/api/omega/activate` | `app.py:5524` | OPEN_DEFAULT | · |
| POST | `/api/omega/alpha-zero` | `app.py:5536` | OPEN_DEFAULT | · |
| GET | `/api/omega/forex` | `app.py:5548` | OPEN_GET | · |
| POST | `/api/omega/forex/convert` | `app.py:5559` | OPEN_DEFAULT | · |
| GET | `/api/omega/forex/beneficio` | `app.py:5584` | OPEN_GET | · |
| GET | `/api/omega/cme/status` | `app.py:5596` | OPEN_GET | · |
| POST | `/api/omega/cme/despertar` | `app.py:5607` | OPEN_DEFAULT | · |
| POST | `/api/omega/cme/dormir` | `app.py:5619` | OPEN_DEFAULT | · |
| POST | `/api/omega/cme/estrategia` | `app.py:5631` | OPEN_DEFAULT | · |
| GET | `/api/omega/por/status` | `app.py:5645` | OPEN_GET | · |
| GET | `/api/omega/por/misiones` | `app.py:5656` | OPEN_GET | · |
| POST | `/api/omega/por/generar` | `app.py:5668` | OPEN_DEFAULT | · |
| POST | `/api/omega/por/completar` | `app.py:5683` | OPEN_DEFAULT | · |
| GET | `/api/omega/bridge/status` | `app.py:5698` | OPEN_GET | · |
| POST | `/api/omega/bridge/tokenizar` | `app.py:5709` | OPEN_DEFAULT | · |
| POST | `/api/omega/bridge/operar` | `app.py:5725` | OPEN_DEFAULT | · |
| GET | `/api/state/constitution` | `app.py:5757` | OPEN_GET | · |
| GET | `/api/state/hierarchy` | `app.py:5768` | OPEN_GET | · |
| GET | `/api/state/organs` | `app.py:5779` | OPEN_GET | · |
| GET | `/api/state/territories` | `app.py:5790` | OPEN_GET | · |
| POST | `/api/state/citizenship/apply` | `app.py:5801` | OPEN_DEFAULT | · |
| GET | `/api/state/citizen/<citizen_id>` | `app.py:5832` | OPEN_GET | · |
| POST | `/api/state/governance/daily` | `app.py:5846` | OPEN_DEFAULT | · |
| GET | `/api/quests/available` | `app.py:5875` | OPEN_GET | · |
| POST | `/api/quests/accept` | `app.py:5888` | OPEN_DEFAULT | · |
| POST | `/api/quests/complete-objective` | `app.py:5905` | OPEN_DEFAULT | · |
| GET | `/api/quests/citizen/<citizen_id>` | `app.py:5922` | OPEN_GET | · |
| POST | `/api/quests/regenerate` | `app.py:5936` | OPEN_DEFAULT | · |
| GET | `/api/bridge/rates` | `app.py:5954` | OPEN_GET | · |
| POST | `/api/bridge/convert` | `app.py:5965` | OPEN_DEFAULT | · |
| POST | `/api/bridge/net-worth` | `app.py:5982` | OPEN_DEFAULT | · |
| GET | `/api/bridge/table` | `app.py:5995` | OPEN_GET | ✓ |
| GET | `/api/launch/status` | `app.py:6010` | OPEN_GET | ✓ |
| POST | `/api/launch/execute` | `app.py:6021` | OPEN_DEFAULT | ✓ |
| GET | `/api/launch/manifesto` | `app.py:6033` | OPEN_GET | · |
| GET | `/api/living-language/status` | `app.py:6044` | OPEN_GET | · |
| POST | `/api/living-language/dialogue` | `app.py:6056` | OPEN_DEFAULT | · |
| POST | `/api/living-language/initialize` | `app.py:6071` | OPEN_DEFAULT | · |
| POST | `/api/hermes/recommendation` | `app.py:6571` | OPEN_DEFAULT | · |
| GET | `/api/okult/health` | `app.py:6648` | OPEN_GET | · |
| GET | `/api/okult/metrics/<sid>` | `app.py:6657` | OPEN_GET | · |
| GET | `/api/radikal/health` | `app.py:6772` | OPEN_GET | · |
| GET | `/api/radikal/coherence` | `app.py:6798` | OPEN_GET | · |

---

## 6. Test mental de compresión radical

### 6.1 Constraint: 512 MB RAM

**Rompe primero**:
- Frontend completo (52k LoC TS+TSX, bundle minificado típico ~5-15 MB en runtime + node_modules ~300 MB en dev)
- Módulos NumPy/SymPy-heavy en `aeth3r_core/` (lazy imports ayudan, pero al primer uso cargan)
- Orquestadores narrativos (`master_integration`, `omega_vortex`, `nexus_temporal`, `ssb_hermes_orchestrator`) — todos cargan al boot de Flask
- Cargas en hot path: `_pulse_*` métodos del heartbeat instancian organ_states + flows + TimeCrystal por tick

**Sobrevive**:
- Núcleo algebraico (`radikal_algebra`, `radikal_state`, `node_packet`): trivial en memoria
- `quantum_market` mínimo (sin frontend dashboard): ~1k líneas + Postgres
- `auth.py` + Postgres token: <50 KB
- Un único endpoint POST `/cmd` o REPL ternario

### 6.2 Constraint: reloj viejo (CPU lenta, sin reloj de alta resolución)

**Rompe primero**:
- Multiplicidad de ticks acoplados por latido del heartbeat (cada `execute_heartbeat` ejecuta nexus + hermes + ssb + self_network + observer + cinco más)
- HLC (`aeth3r_core/hlc.py`) si depende de `time.time_ns()` con resolución alta
- BLAKE3/blake2b por packet en hot path (cripto rápida en CPU moderna pero no trivial en ARM antiguo)

**Sobrevive**:
- Un único loop de estado (un solo `tick` unificado, no seis)
- Postgres local con polling
- A_∅ algebra (operaciones simbólicas, no costo CPU significativo)

### 6.3 Constraint: red degradada / offline

**Rompe primero**:
- Multi-AI Gateway (`GENESIS-LM`): OpenAI/Gemini/OpenRouter requieren red
- Proxy Express → Flask: si falla el bridge node, frontend muerto
- Socket.IO live updates
- USPTO/EPO patent registration (si fueran reales)

**Sobrevive**:
- Núcleo local: `radikal_algebra`, `radikal_state`, `quantum_market` con Postgres local, `node_packet`, `auth`
- CLI directa via `cmd.py` o `aeth3r_genesis.py`
- `RADIKAL_ALGEBRA_AVOID` policy (ya implementada — declarar territorio sin patentes externas)

---

## 7. Resumen ejecutivo para decisión

| Métrica | Valor |
|---------|------:|
| Identidad ontológica real | ~5 archivos, ~3.500 líneas |
| Soporte legítimo (auth + persistencia + bus) | ~2-3k líneas razonable |
| Plumaje candidato | resto: ~70% del codebase backend |
| Rutas huérfanas | 183/296 (62%) |
| Bugs latentes encontrados en este audit | 2 (NodePacket name collision, /api/self-network/status dual-target) |

**Próxima acción acordada con usuario**: Fase B — unificar lo obvio (renombrar duplicado de `NodePacket`, romper ciclo lazy, deduplicar `/api/self-network/status`). Sin tocar tickitis ni amputar huérfanos.