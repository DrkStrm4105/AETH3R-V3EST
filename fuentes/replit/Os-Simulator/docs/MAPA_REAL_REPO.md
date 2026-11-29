# MAPA REAL DEL REPO — AETH3R-OS

> **Código:** MRR-001 · **Fecha:** 2026-06-05 · **Naturaleza:** inventario forense verificado, read-only.
> **Método:** `find` + `sha256sum` sobre los 332 archivos `.py` del árbol (excluyendo `node_modules`, `.git`, `__pycache__`, `dist`, `.cache`, `.local`, `attached_assets`, `.pythonlibs`); grafo de imports con `rg` (top-level + lazy, anclado a `^\s*(from|import)`). Toda afirmación aquí es falsable repitiendo el comando indicado.
> **Disclaimer:** este documento describe estructura y relaciones, NO juzga valor económico ni concede validez a los claims simbólicos del runtime.

---

## 0. Inventario global (332 `.py` + frontend TS)

| Zona | `.py` | LOC py | ts/tsx | Rol |
|---|--:|--:|--:|---|
| `aeth3r_core/` | 104 | 33.396 | 0 | Kernel formal (álgebra, tick, specs, tests) |
| `core/` | 66 | 8.094 | 0 | Infraestructura runtime (nucleo, qml, sockets, physics, cognitive) |
| `aeth3r_os/` | 79 | (no medido) | 0 | **Tercera organización paralela** (LEVELS mayúsc., OS_KERNEL, DAEMON, BRIDGE) — 2º árbol más grande |
| `server/` | 30 | 12.958 | 18 | Backend Flask modular (blueprints, persistence) |
| `tests/` | 36 | 12.473 | 0 | Suite (~937 tests) |
| `client/` | 0 | 0 | 201 | Frontend React/Vite |
| `scripts/` | 4 | 1.255 | 0 | Validaciones / auditorías legacy |
| otros | 7 | (menor) | 0 | `data/` 2, `drivers/` 1, `tools/` 1, `attached_assets/` 1, `STAGING_AREA/` 2 (staging con basura: 1 `.py` de nombre corrupto) |
| raíz | 5 | ~7.600 | — | `app.py` (6850), `main.py` (342), `wsgi.py` (39), `ael.py` (179), `bootstrap_aeth3r.py` (217) |

Subárboles más pesados de `aeth3r_core/`: `L4_swarm/` 16py/6.788 · `tick/` 10py/3.524 · `L7_state/` 7py/2.268 · `topology/` 5py/1.177 · `L0_physical/` 5py/1.175.

Top archivos: `app.py` 6850 · `aether_kernel_unified.py` 1698 · `server/persistence.py` 1481 · `L4_swarm/quantum_market.py` 1201 · `core/nucleo.py` 1066 · `fractal_wallet.py` 1008.

---

## 1. Duplicados exactos por hash — VEREDICTO

**Cero duplicados byte-a-byte** en los 332 archivos (descontando 18-29 `__init__.py` vacíos, hash `e3b0c442…`, que son normales). La tesis de auditorías externas sobre "duplicados idénticos" es **falsa en todo el repo**.

---

## 2. Duplicidad CONCEPTUAL (mismo nombre, hash distinto, sustratos paralelos)

| Archivo | Rutas | Lectura |
|---|---|---|
| `trinity_fuga.py` | `core/physics/` ↔ `aeth3r_core/tick/adapters/` | Acoplamiento legítimo: el adapter envuelve la física |
| `heartbeat.py` | `aeth3r_os/OS_KERNEL/` ↔ `aeth3r_os/DAEMON/` ↔ `aeth3r_core/tick/adapters/` | **Tres** versiones; dos dentro del propio `aeth3r_os` |
| `glyph_engine.py` | `aeth3r_os/LEVELS/L2_LANGUAGE/` ↔ `aeth3r_core/L2_language/` | Reimplementación paralela |
| `trainer.py` | `core/qml/` ↔ `aeth3r_os/QML/` | Reimplementación paralela |
| `self_network.py` | `server/` ↔ `aeth3r_core/tick/adapters/` | Servicio vs adapter |
| `main.py` | `./` ↔ `aeth3r_core/` | Dos entrypoints homónimos |

No son copias: son **divergencias** entre tres encarnaciones del mismo sistema.

---

## 3. Los tres sustratos — matriz de dependencias (el hallazgo central)

```
src \ dst    aeth3r_core   core   aeth3r_os   server
aeth3r_core      —          1        0          16     <- el kernel importa el servidor
core             0          —        5          0
aeth3r_os        1          0        —          0
server          38          0        0          —      <- el servidor importa el kernel
```

**Hallazgos:** (la matriz cuenta imports a nivel de PAQUETE; el ciclo real se midió aparte con AST a nivel de módulo — ver §3.bis)
- **`aeth3r_core ↔ server` (16 ↔ 38): acoplamiento bidireccional fuerte, NO un ciclo de importación.** El kernel importa 16 módulos de `server` y `server` importa 38 de `aeth3r_core`, pero a nivel de módulo concreto no forman un bucle `A→…→A`. Aun así, las 16 aristas `aeth3r_core→server` son el blanco de la Opción A (el núcleo no debe importar la periferia). **Corrección forense:** una versión previa de este mapa lo llamó "ciclo" — era impreciso (ver cementerio en TRS-Φ-001).
- `core` es relativamente base (no importa a aeth3r_core ni a server), pero importa `aeth3r_os` 5 veces.
- `aeth3r_os` está casi aislado como dependencia (solo 1 import saliente, a aeth3r_core); lo consumen `app.py`, `wsgi.py`, `bootstrap_aeth3r.py` y `core/genesis.py`.
- `ifero_core`: 0 referencias. No existe.

### 3.bis — Ciclos reales (FB-1, AST a nivel de módulo · 332 `.py` · 823 aristas internas)

Análisis estático parseando imports (incluye lazy dentro de funciones), detección de SCC (Tarjan):

- **Un solo ciclo de importación real: `core.genesis ↔ core.nucleo`** — ya documentado en `replit.md` como roto vía lazy import. Sin sorpresas nuevas.
- `aeth3r_core ↔ server` **NO es ciclo** a nivel de módulo. De las **16** aristas `aeth3r_core→server`, **15 son lazy** (carga diferida deliberada) y **solo 1 es top-level**: `aeth3r_core/fit_gml_audit.py:23`.
- **Implicación para Opción A:** el único bloqueante de import-time es `fit_gml_audit.py`; el resto es sustituir 15 lazy-imports por inyección/interfaz. Más barato de lo estimado.

---

## 4. Entrypoints: ocho tronos

| Entrypoint | ac | core | os | srv | Estado |
|---|--:|--:|--:|--:|---|
| `server/index.ts` | — | — | — | — | **EL REAL** (`.replit` run = `npm run dev` = `tsx server/index.ts`, Express :5000) |
| `app.py` (6850 LOC) | 179 | 19 | 33 | 73 | Integrador monolítico: importa los tres sustratos |
| `wsgi.py` | 0 | 0 | 1 | 0 | → `aeth3r_os.BRIDGE.api` (deploy alternativo) |
| `main.py` (raíz) | 8 | 0 | 0 | 0 | Solo aeth3r_core |
| `bootstrap_aeth3r.py` | 0 | 0 | 4 | 0 | → `aeth3r_os` |
| `ael.py` | 0 | 0 | 0 | 0 | No importa ningún sustrato (¿legacy aislado?) |
| `aeth3r_core/main.py` | — | — | — | — | Entrypoint del kernel |
| `aeth3r_os/boot.py` | — | — | — | — | Boot de la tercera org |

Deploy: `npm run build` → `node dist/index.cjs`.

**Puente Node→Flask LOCALIZADO (FB-2, tinta firme):** vive en `server/index.ts`:
- `startFlask()` (~l.41): `spawn('bash', ['-c', 'export LD_LIBRARY_PATH=... && python app.py'])` lanza Flask en **:5001** como subproceso hijo del workflow Node.
- `createProxyMiddleware` (l.2) en Express **:5000** hace proxy hacia Flask :5001.
- Auto-restart de Flask si el proceso muere (~l.56-64).
- Nota frágil: la ruta de `LD_LIBRARY_PATH` está **hardcoded a un hash de nix store** (`/nix/store/xvzz97…-gcc-13.2.0-lib/lib`); si el store cambia, el puente rompe. (Confirma el gotcha corregido en `replit.md`.)
- *Corrección al cementerio:* la v1 de este mapa afirmó que el puente "no aparece con rg en server/*.ts" — era falso, el grep previo no lo encontró.

---

## 5. Frontera simbólico/real (claims sin disclaimer)

Limpia en el kernel (`tick/`, `docs/` llevan disclaimer / `simulation_mode`); floja en la capa económica del runtime. Claims SIN marca de simulación:

- **shadow / DATA_BIOMETRIC** → `L4_swarm/shadow_banking.py`, `itisd.py`, `asset_tracker.py`, `L7_state/state_nation.py`.
- **royalt / patent** → `L7_state/intellectual_portfolio.py`, `server/master_integration.py`, `omega_vortex.py`, `persistence.py`, `ssb_hermes_orchestrator.py`, varios `blueprints/`.
- Anomalía: `tick/vault.py` no lleva disclaimer inline pese a que el spec dice "no concede patentes".

`quantum_market.py` y `omega_engine.py` sí llevan disclaimer. El contaminante de credibilidad se concentra en `L4_swarm` / `L7_state` / `server/`, NO en el kernel.

---

## 6. Estado vivo

4 workflows: `Start application` corriendo; validaciones `hermes_unified` OK, `radikal_algebra` 46 OK, `node_packet_radikal` 24 OK. **Solo 2 de 36 archivos de test** corren como workflow; el resto de la suite (~937) es manual.

---

## 7. Síntesis

El problema **no son duplicados** (no hay) ni un repo falso. Es:
1. **Tres organizaciones paralelas** del mismo sistema (`aeth3r_core` formal / `core`+`server` runtime / `aeth3r_os` OS) con conceptos reimplementados.
2. **Acoplamiento bidireccional `aeth3r_core ↔ server`** (16↔38; 15 de 16 aristas del kernel ya son *lazy*) — enturbia la frontera, pero NO es ciclo de import (el único ciclo real es `core.genesis↔core.nucleo`, conocido y mitigado).
3. Un **monolito de 6850 LOC** (`app.py`) que cose los tres sustratos.
4. **Ocho entrypoints**.
5. **Frontera simbólico/real floja** en la capa económica.

El kernel disciplinado está conceptualmente sano pero **acoplado sucio** al servidor; el desorden vive en la periferia que lo rodea.
