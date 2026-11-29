# SPEC — CONSOLIDACIÓN DE SUSTRATOS (Frente 1)

> **Código:** TRS-Φ-001 (Tri-Substrate) · **Estado:** BORRADOR ABIERTO · **Fecha:** 2026-06-05
> **Regla:** spec primero, **código después**. **Sin código ni reorganización de carpetas hasta cierre de las decisiones §6.**
> **Insumo forense:** `docs/MAPA_REAL_REPO.md` (MRR-001). Toda afirmación de esta spec se apoya en su matriz verificada.
> **Disclaimer:** esta spec planifica estructura de código, NO toca la frontera simbólico/real de los claims (eso es otro frente).

---

## 1. Problema

Existen tres árboles de código que organizan el MISMO sistema con responsabilidades solapadas:

- **`aeth3r_core/`** — kernel formal: álgebra (`radikal_algebra`, `node_packet`), `tick/` (adapters, registry, validator, vault, forex…), specs y ~937 tests. Disciplina forensic.
- **`core/` + `server/`** — runtime web vivo: `core.nucleo` (DeterministicAgent), `core.qml` (QuantumCircuit), sockets, physics; `server/` blueprints Flask, persistence. Sirve la UI.
- **`aeth3r_os/`** — tercera organización (LEVELS L0-L6 mayúsculas, OS_KERNEL, DAEMON, INTUITION, BRIDGE, QML). Casi aislada como dependencia.

Cosidos por `app.py` (6850 LOC, importa los tres) y expuestos por **ocho entrypoints**.

## 2. Hallazgos forenses que condicionan el diseño

1. **CICLO `aeth3r_core ↔ server` (16 ↔ 38).** El kernel importa el servidor 16 veces y el servidor importa el kernel 38. Mientras exista el ciclo, "kernel puro" es ficción y cualquier extracción/test de aislamiento falla.
2. **`aeth3r_os` casi aislado** (1 import saliente). Es el candidato más barato a deprecar O a promover, según decisión.
3. **`core → aeth3r_os` (5).** Si se deprecara `aeth3r_os`, hay que resolver estos 5 puntos en `core` primero.
4. **`app.py` es el único integrador.** Tocar la topología sin desmontar antes su maraña de imports rompe el arranque.
5. **Puente Node→Flask no localizado** (ver MRR §4). Antes de mover entrypoints hay que encontrarlo, o se rompe el runtime sin saber por qué.

## 3. Principios rectores (manifiesto C2.X aplicado a estructura)

- **NO romper Protocol C1** ni la suite (~937 tests es la red de seguridad; verde antes y después de cada paso).
- **Reversibilidad**: cada paso con checkpoint y rollback. Nada irreversible sin autorización.
- **Soberanía local**: no fusionar módulos que pierden su frontera de responsabilidad solo por estética.
- **Dirección de dependencias sana**: el núcleo NO debe depender de la periferia. El ciclo se rompe invirtiendo, no añadiendo.
- **Ley de Ablación**: lo que se borre debe demostrar que su eliminación no cambia comportamiento observable (test antes/después).

## 4. Opciones de consolidación (tradeoffs)

**Opción A — Dos capas: KERNEL + RUNTIME (recomendada como hipótesis).**
`aeth3r_core` = núcleo puro (sin importar `server`). `server`+`core` = runtime que depende del núcleo en UNA dirección. `aeth3r_os` se absorbe o archiva.
- Pro: rompe el ciclo, frontera nítida, testeable en aislamiento.
- Contra: invertir 16 imports `aeth3r_core→server` es trabajo fino; hay que reubicar lo que el kernel "robaba" del servidor.

**Opción B — Tres sustratos con fronteras estrictas (sin fusionar).**
Se mantienen los tres pero se define un contrato de import unidireccional y se rompe el ciclo.
- Pro: menos movimiento de archivos.
- Contra: mantiene tres `qml`, tres `heartbeat`, dos `glyph_engine`; la duplicación conceptual persiste.

**Opción C — Colapso total a un árbol.**
Todo bajo `aeth3r_core` con `server/` como subpaquete.
- Pro: un solo trono.
- Contra: el más destructivo; máximo riesgo para la suite y el runtime; difícil de revertir.

## 5. Roadmap del día (tu secuencia, ordenada)

1. **TRS-Φ-001 (esta spec)** — cerrar decisiones §6. *[en curso]*
2. **Test de fuego "laboratorio apocalíptico"** — definir contrato (ver D6) y ejecutarlo como línea base ANTES de mover nada.
3. **Frente 2 — ocho entrypoints** — spec aparte (reducir a 1 canónico + deploy; localizar puente Node→Flask).
4. **Implementación** del frente elegido (solo tras cierre), por pasos reversibles.
5. **Test** tras cada paso (suite completa, no solo los 2 workflows).
6. **Revisión de código** por separado y en paralelo (code review architect).
7. **Informe forense final** (verdad/mentira por afirmación, cobertura por capa).

## 6. DECISIONES DEL USUARIO (sin código hasta cierre)

- **D1 — Destino canónico:** ✅ **CERRADA (2026-06-05) = Opción A** (dos capas KERNEL+RUNTIME: `aeth3r_core` puro + `server`/`core` como runtime unidireccional, romper el ciclo, absorber/archivar `aeth3r_os`).
- **D2 — Romper el acoplamiento `aeth3r_core → server`:** ✅ **CERRADA = gradual.** Empezar por el único top-level (`fit_gml_audit.py:23`), luego sustituir las 15 lazy por inyección/interfaz. No es ciclo de import (§9).
- **D3 — `aeth3r_os` (79 py):** ✅ **CERRADA = ruta en dos tiempos.** (1) Congelar como legacy observable; (2) probar ablación (Ley de Ablación); (3) si la ablación demuestra que es prescindible o promovible, **promover a canónico** en KERNEL/RUNTIME. No se borra a ciegas.
- **D4 — Entrypoints:** ✅ **CERRADA (condicionada).** Se autoriza marcar legacy `ael.py`, `main.py` raíz, `wsgi.py`, `bootstrap_aeth3r.py` **solo tras FB-2** confirme que están muertos. **BLOQUEADA: FB-2 pospuesto por el usuario.**
- **D5 — Red de seguridad:** ✅ **CERRADA = sí** (parte de FB-3 autorizado): promover la suite completa (~937) a workflow/validación como línea base/semáforo.
- **FB-2 — POSPUESTO** por el usuario (no arrancar los 8 entrypoints todavía). Mientras siga pospuesto, D4 no se ejecuta y el puente Node→Flask queda como incógnita provisional.
- **D6 — "Test de fuego de laboratorio apocalíptico":** ✅ **estándar adoptado = K@m1nO Z3r0 (traducido a software)** — material del Lab Æth3RÍA aportado por el usuario (vive en `attached_assets/*.txt`, NO en el código). Pendiente de confirmar alcance de ejecución (FB-2/FB-4 tienen efectos). Contrato en §8.

## 7. Estándar de revisión hostil K@m1nO Z3r0 → software (contrato del test de fuego)

| K@m1nO Z3r0 (Lab Æth3RÍA) | Equivalente en consolidación de sustratos |
|---|---|
| Hipótesis mínima falsable + falsador declarado | "Tras Opción A el grafo de imports es acíclico y la suite sigue 937/937" — falsador: cualquier ciclo residual o test roto |
| Régimen declarado | conjunto exacto de módulos/entrypoints bajo prueba (332 `.py`, 8 entrypoints) |
| Trayectoria determinista reproducible bit-a-bit | corrida fijada (orden de import, sin red, sin seed PRNG) |
| Evidencia fuerte vs débil | separar "ciclo/import roto verificado" de "sospecha de acoplamiento" |
| Pruebas destructivas | ablación real: quitar candidato a legacy y verificar que nada vivo cae |
| Inflación conceptual prohibida | no declarar un módulo "muerto" sin probar su ablación (Ley de Ablación) |
| Cementerio de predicciones fallidas | registrar cada predicción mía que resulte falsa (ej. ya ocurrió: "server no usa aeth3r_core" era falso) |
| Sello tinta firme / provisional | cada conclusión marcada como verificada (firme) o pendiente (provisional) |

## 8. Batería del test de fuego (FB-*)

- **FB-1 — Import-graph estático (AST):** parsear los 332 `.py` sin ejecutarlos, construir grafo módulo→módulo, detectar TODOS los ciclos (SCC) y aristas cruza-sustrato. **No destructivo, read-only.** *[ejecutable ya / en curso]*
- **FB-2 — Arranque de los 8 entrypoints:** ✅ **HECHO (2026-06-05).** Veredictos:
  - `server/index.ts` → **VIVO** (runtime real :5000, proxy a Flask).
  - `app.py` → **VIVO** (Flask :5001 subproceso, carga OK, sirviendo 200s).
  - `main.py` (raíz) → **CODE-ALIVE pero redundante**: 2º Flask que colisiona en :5000 (`Address already in use`).
  - `wsgi.py` → **MUERTO**: `ModuleNotFoundError: aeth3r_os.BRIDGE.api`.
  - `bootstrap_aeth3r.py` → **VIVO** (generador one-shot de `aeth3r_os`).
  - `ael.py` → **VIVO pero NO-OP** (exit 0, sin output, no importa sustratos).
  - `aeth3r_core/main.py` → **VIVO** (demo del kernel).
  - `aeth3r_os/boot.py` → **VIVO** (boot one-shot tercera org).
  - **Puente Node→Flask localizado** en `server/index.ts` (`startFlask()` spawn + proxy :5000→:5001). Ver MRR-001 §4.
  - **D4 candidatos legacy:** `wsgi.py` (roto), `main.py` (redundante), `ael.py` (no-op). Los scripts demo (`bootstrap_aeth3r.py`, `aeth3r_os/boot.py`, `aeth3r_core/main.py`) quedan atados a D3 (aeth3r_os congelado).
- **FB-3 — Suite completa (~937) como línea base verde** antes de mover nada. ✅ **HECHO (2026-06-05):** `Ran 937 tests OK (skipped=1)`, 0 FAIL/ERROR. Promovida a workflow `suite_completa` (D5). Sello: tinta firme.
- **FB-4 — Ablación / chaos controlado:** quitar candidatos a legacy y confirmar que la suite no cambia. **Destructivo controlado, reversible por checkpoint: requiere OK por paso.**

Todo FB-* se reporta en formato K@m1nO Z3r0 (§7): falsador, evidencia fuerte/débil, sellos.

## 9. Cementerio de predicciones (forensic-honesty, estándar K@m1nO Z3r0)

- **"CICLO `aeth3r_core↔server`"** (MRR-001 v1) → **FALSADA.** AST a nivel de módulo: no hay bucle. Real: acoplamiento bidireccional (16↔38); de las 16 aristas kernel→server **15 son lazy** y 1 top-level (`fit_gml_audit.py:23`). Único ciclo real: `core.genesis↔core.nucleo` (conocido, mitigado).
- **"`aeth3r_os` ~40 `.py`"** (MRR-001 v1) → **CORREGIDA.** Real: **79 `.py`** (2º árbol más grande). Absorber/archivar bajo Opción A es más trabajo del estimado.
- **Inventario incompleto** (MRR-001 v1) → **CORREGIDA.** Faltaban `data/` (2), `drivers/` (1), `tools/` (1), `attached_assets/` (1), `STAGING_AREA/` (2, con un `.py` de nombre corrupto).
- **"Puente Node→Flask no localizado"** → sigue **provisional** (pendiente FB-2).
- **Gotcha `replit.md` "workflows heredan `LD_LIBRARY_PATH` auto"** → **IMPRECISO.** El workflow `suite_completa` falló sin él (`libstdc++.so.6` no carga → numpy → 23 errores). Los 3 workflows previos pasan solo porque no tocan numpy. Fix aplicado: el comando del workflow exporta el path vía `bash -lc`, sin tocar `.replit`. Corregido en `replit.md` (2026-06-05, autorizado).
- **"Puente Node→Flask no localizado"** (MRR-001 v1) → **FALSADA (FB-2).** Estaba en `server/index.ts` (`startFlask()` spawn + `createProxyMiddleware`); el grep previo no lo halló.
- **`wsgi.py` "deploy alternativo" funcional** (MRR-001 v1) → **FALSADO (FB-2).** `wsgi.py` está roto (`ModuleNotFoundError: aeth3r_os.BRIDGE.api`); no es un deploy alternativo vivo.

## 10. Lo que NO se hará sin cierre

No se moverá ni borrará ningún archivo, no se reorganizará ninguna carpeta, no se romperá ningún import del runtime vivo, y no se tocará `app.py` hasta que D1-D6 estén decididas y la suite completa esté verde como línea base.
