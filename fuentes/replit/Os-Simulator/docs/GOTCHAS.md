# AETH3R-OS — Gotchas vivos

> Trampas, anomalías conocidas y mitigaciones del sistema. Movido fuera de `replit.md` para aligerar el índice operativo. `replit.md` mantiene solo un puntero + los 3 gotchas más críticos de seguridad.
> Prioridad de docs: STELE > replit.md; UNIFIED_TICK_SPEC manda en conflictos de tick/adapter/protocol.

## Identidad / cycles
- **`NodePacket` ≠ `OntologicalNode`**: transporte canónico frozen vs. grafo mutable. NO unificar.
- **`core.genesis` ↔ `core.nucleo`**: ciclo roto vía lazy import. NO añadir `from core.genesis import …` top-level en `core/nucleo.py`. Test `test_compression_invariants.test_no_circular_import_genesis_nucleo` lo bloquea.
- **`/api/self-network/status`**: única fuente es el blueprint `modules_bp`. NO añadir otra `@app.route` en `app.py`.
- **`HolographicMapper` no implementa `HoloNode`; no asumir equivalencia** (Φ-GEN-001): `holomemory.py` mapea texto→esfera vibracional; `HoloNode`/Mn3m051n3 es memoria estructurada (firma radical, pivote, régimen Kaprekar, confianza, links, falsadores). Detalle: `docs/GENESIS_SPEC.md`.

## Anomalías REST (queda para C2.7)
- **`GET /api/kronos/tick` muta**: internamente `Kr0noSync.get_state()` llama `self.tick()`. Documentada en UTS §C1.1-C-1.
- **`GET /api/symbiosis/pulse` muta**: `read_pulse()` muta `pulse_history` + `state_history` + `last_state`. Documentada en UTS §C1.1-C-4B.

## Bus forense
- **`event_bus.emit()` guarda SNAPSHOT en `_event_log`, NO referencia (G6Gem-02)**: `_forensic_snapshot` (deepcopy → JSON `default=str` → shallow + métrica `snapshot_degraded`) congela la evidencia. Ni mutación posterior del emisor ni un subscriber mutador reescriben `_event_log`. Subscribers/cascadas siguen recibiendo el `Event` vivo (sin regresión). Degradación a shallow se DECLARA en `get_metrics()['snapshot_degraded']`. Spec: `docs/G6GEM_02_BUS_HARDENING_SPEC.md`. Regresión en `tests/test_event_bus_forensic.py` (FB1–FB4).
  - **Deuda abierta (cascadas):** los eventos de cascada NO entran a `_event_log` (se enrutan por `_deliver()`) → sin evidencia forense persistida de la causalidad en cascada. Relevante para la trazabilidad causal del meta-sistema ético-económico-físico-financiero; NO es deuda menor. Decisión de spec futura (¿registrar cascadas?).
  - **Deuda abierta (emisores):** auditar los 16 emisores reales para confirmar que ningún payload cae a `snapshot_degraded` (shallow) en producción.

## Adapters / shape
- **`trinity-fuga/tick` shape anidado**: `saturation/phase/division_triggered` viven en `modules.banach`, NO a nivel raíz.
- **`SpherePhase.RESONANT` CORREGIDO**: `core/physics/trinity_fuga.py:40` ahora define `RESONANT = "resonant"`. `POST /api/trinity-fuga/tick` con `memory_usage in (0.5, 0.85]` ya no rompe. El `except AttributeError` del adapter queda como red de seguridad.
- **`trinity-fuga` `update_saturation` quirk**: el dict de retorno reporta `phase` snapshoteado PRE-asignación. La fase POST-tick correcta vive en `t.banach.phase.value`. NO corregir — rompería API pública.
- **`SELFNetwork._lock` no reentrante**: el adapter NO puede tomarlo alrededor de tick() (deadlock). Snapshots pre/post quedan fuera del lock; attribution estricta `delta==1` cierra el caso crítico.

## Entrypoints generadores / destructivos (directiva D3: congelar aeth3r_os/)
- **`bootstrap_aeth3r.py` REGENERA `aeth3r_os/`**: escribe plantillas pobres "v2.0" encima del sustrato versionado rico. Ya causó pérdida real (13 archivos pisados + 7 stubs vacíos), revertida a mano contra `b017708`. **Mitigado 2026-06-05**: `_write_file` y `_gen_init_files` son ahora idempotentes (solo crean lo AUSENTE, nunca pisan ni vacían). Sobrescribir exige flag explícito `python bootstrap_aeth3r.py --force`. SIN `--force` es seguro.
- **`aeth3r_os/boot.py` es entrypoint CONGELADO**: NO regenera código (solo append a `crystal_tape.log`), pero importa el sustrato rico y arranca un daemon `heartbeat` con efectos colaterales. **Mitigado 2026-06-05**: arranque accidental bloqueado; requiere flag explícito `python aeth3r_os/boot.py --run`.
- **`aeth3r_os/GENESIS/architect.py` (`GenesisArchitect`) puede pisar/borrar el sustrato**: `write_file`/`delete_file` ("capacidad divina") escriben/borran cualquier ruta dentro del root salvo `protected_paths` (`.git`, `node_modules`, `__pycache__`, `.replit`, `replit.nix`), que NO incluían `aeth3r_os/`. Expuesto en GOD MODE **sin auth** vía `POST /api/architect/write` y `POST /api/architect/delete`. **Mitigado 2026-06-05**: `_is_substrate()` bloquea write/delete dentro de `aeth3r_os/` salvo flag explícito `allow_substrate=True` (REST: `{"allow_substrate": true}`). Read/list siguen abiertos (no se añadió a `protected_paths` para no ocultar el árbol). Regresión congelada en `tests/test_architect_substrate_guard.py` (7 tests).

## Auditoría escritores de `aeth3r_os/` (2026-06-05)
Inventario completo de scripts que escriben archivos (búsqueda `open(...,'w')` / `write_text` / `shutil` / `makedirs`+plantilla). Clasificación:
- **Generadores de CÓDIGO que NO tocan el sustrato (SEGUROS):** `aeth3r_os/GENESIS/coder.py` (escribe solo a `STAGING_AREA/`), `aeth3r_os/GENESIS/evolution.py` (`assimilate_patch` → `client/`/`server/`/`core/extensions/`, con backup propio), `core/dynamic_loader.py` + `core/genesis.py` (escriben solo a `core/extensions/`). Ninguno apunta dentro de `aeth3r_os/`.
- **Módulos del sustrato que escriben DATOS de runtime (no fuente, SEGUROS):** logs/json/ledger a `aeth3r_os/LOGS/`, `aeth3r_os/DATA/`, `aeth3r_os/.akashic/`, `data/`, `client/public/` (`boot.py`, `karma_ledger.py`, `autopoiesis.py`, `lazarus.py`, `chaos_engineer.py`, `heartbeat.py`, `holomemory.py`, `dimensional_scaler.py`, `memory.py`, `akasha.py`, `safety.py`, `.seventh_seal.py`, `dream.py`, `tokenizer.py`, `hypernav.py`, `syntoneikos.py`). Escriben payloads de datos, NO código fuente del sustrato.
- **REQUERÍAN salvaguarda:** `bootstrap_aeth3r.py` (ya `--force`), `aeth3r_os/boot.py` (ya `--run`), `aeth3r_os/GENESIS/architect.py` (ahora `allow_substrate=True`). Los tres entrypoints capaces de pisar el sustrato quedan bajo la misma política de flag explícito.
- **Estado del sustrato vs `b017708` (verificado)**: el único diff `b017708 → HEAD` en `aeth3r_os/` son las salvaguardas anteriores + los 7 `__init__.py` stub versionados; `heartbeat.py` = 220 líneas (sano). NO hay daño pendiente; restaurar a `b017708` exacto BORRARÍA estas mitigaciones — no hacerlo.

## Sistema / runtime
- **`OkultSocket` is Optional**: feature flag `OKULT_SOCKET_ENABLED`, default OFF.
- **`numpy` Lazy Import**: dentro de `_transform_logic` para CLI.
- **System Invariant**: `implementado ∧ apagado ∧ activable ∧ observable ∧ reversible ∧ depurable`.
- **AGI Disclaimer**: AETH3R-OS focuses on ontological discipline, structural observability, process ethics, reversibility — not closing AGI gaps.
- **Auth Gating**: endpoints mutadores de `quantum-market` y `vortex` protegidos; read-only abiertos. Fail-closed (503).
- **`numpy` requiere `LD_LIBRARY_PATH` (NO se hereda solo)**: verificado 2026-06-05 — la suite completa falla con `libstdc++.so.6: cannot open shared object file` si no se exporta; los workflows que pasan sin él (radikal_algebra, node_packet_radikal) es porque sus tests no importan numpy. Cualquier workflow o shell que ejecute numpy debe exportarlo: `export LD_LIBRARY_PATH=$(gcc --print-file-name=libstdc++.so.6 | xargs dirname)`. En workflow: envolver el comando en `bash -lc '...'` (ver workflow `suite_completa`). NO modificar `.replit`.

## Helpers duplicados conscientemente (anti-drift documentado)
- **`vault._is_json_like` vs `measurement_structured._is_json_like`**: duplicación intencional para preservar `vault` como módulo HOJA. 2 divergencias conscientes: vault rechaza NaN/inf (RFC 8259 estricto), vault acepta tuples (compat json.dumps). Test de paridad en `tests/test_tick_vault.py::TestJsonLikeHelperParity` rompe si alguien modifica uno sin el otro.
