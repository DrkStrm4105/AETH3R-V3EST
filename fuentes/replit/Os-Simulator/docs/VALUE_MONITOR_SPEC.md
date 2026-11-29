```
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║   AETH3R VALUE MONITOR                                                       ║
║   "Medir capacidad de seguir existiendo, recordar, verificar, reconstruirse" ║
║   Barcode: VMON-Φ-001                                                        ║
║   Naturaleza: SPEC BORRADOR — solo documentación, SIN CÓDIGO                 ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
```

> **Estado:** SPEC borrador. Solo documentación. Implementación NO iniciada.
> **Disciplina:** spec primero, decisiones del usuario congeladas, después código.
> **Alcance elegido por el usuario (2026-07-06):** vista de observabilidad read-only
> que agrega SOLO señales ya reales + define proxies **falsables** para las métricas
> derivables (tipo B) ANTES de mostrarlas. Las métricas narrativas (tipo C) se marcan
> "sin dato / narrativo", NO se les inventa número.
> **Reglas de prioridad:** si contradice `TEE-Φ-001` o `UNIFIED_TICK_SPEC.md` en
> semántica de valor/health/measurement → mandan ellas (VMON solo observa, no redefine).
> Si contradice `STELE_MEMORY.md` → manda la STELE.

---

## §0. Frase rectora (citada del usuario, 2026-07-06)

> *"No medir solo dinero. Medir capacidad de seguir existiendo, recordar, verificar y
> reconstruirse. Eso SÍ es nuestro sistema de valor."*

Este eje mapea limpio a artefactos que YA existen:
- **verificar** → falsadores ejecutados (suite real).
- **recordar** → `mn3m051n3` (lifecycle `full`/`pruned`).
- **reconstruirse** → `health.recovery` (+ RCA-Core-1 de C2.3, sin código).
- **seguir existiendo** → `health.stability` / `health.resilience`.

El VALUE MONITOR **no crea** estas señales: las **agrega y expone**. Todo lo demás
que no tenga asiento en un artefacto real es narrativa hasta demostrar lo contrario
(Ley de Ablación).

---

## §1. Manifiesto

El VALUE MONITOR **ES**:
- una **vista de observabilidad read-only** sobre señales existentes.
- un **agregador** que LEE de `health.py`, `measurement.py`, `mn3m051n3`, la suite de
  tests y el inventario de integraciones.
- un **honesto declarador de ausencia**: lo que no se puede medir se marca "sin dato".

El VALUE MONITOR **NO ES**:
- un **motor de métricas nuevo** que recompute lo que ya computa el tick/health.
- una **fuente de control** (measurement ≠ control, invariante C2).
- un **escalar único de valor** (Anti-Goodhart, prohibido por C2.2.3).
- un **segundo health vector** (Regla 5: reusa `HealthVector`, no lo clona).
- un **oráculo económico** (con `forex.simulation_mode=True` las tasas son simbólicas).
- un **semáforo normativo** que decida qué es "bueno" (salvo binarios objetivos, §5).

### Test de no-deriva (aplicar a cada métrica candidata)
1. ¿Recomputa algo que ya computa health/measurement? → si sí, LEE en vez de duplicar.
2. ¿Colapsa el estado en un único número? → prohibido.
3. ¿Convierte la métrica en control/autoridad? → prohibido.
4. ¿Afirma un número sobre algo no medible? → márcalo "sin dato", no lo inventes.
5. ¿Si se elimina la métrica cambia alguna decisión real? → si no, es decoración; fuera.

---

## §2. Reconciliación con lo existente (Regla 5 — no duplicar)

| Señal del monitor | Fuente REAL (se lee, no se recomputa) |
|---|---|
| Vitales de salud | `aeth3r_core/tick/health.py` — `HealthVector` (7 componentes) |
| Catálogo de medida | `aeth3r_core/tick/measurement.py` (physical/economic/health/…) |
| Tipo de valor | `aeth3r_core/tick/value_mapping.py` (8 dimensiones) |
| Modelo de valor | `docs/TRANSFORMATIVE_EVIDENCE_ECONOMY.md` (TEE-Φ-001) |
| Memoria (recordar) | `aeth3r_core/mn3m051n3.py` (lifecycle `full`/`pruned`) |
| Verificación | suite de tests (`tests/`) — falsadores ejecutados |
| Superficie visual | REUSAR `client/src/components/os/BioMonitor.tsx`, NO crear otro |
| Monitor operativo red | `tools/health_monitor.py` (puertos/endpoints) — ya existe |

**Directiva:** el monitor es una **capa de lectura**. Si una señal ya vive en un
módulo, el monitor la referencia; no mantiene una segunda verdad.

---

## §3. Clasificación de métricas por TIPO (tipo antes que valor)

**A — Medible YA desde artefactos reales:**
| Métrica propuesta | Fuente real |
|---|---|
| Sistema inmune (falsadores ejecutados) | suite de tests (nº ejecutados / OK / skipped) |
| Memoria: preservado / podado | `mn3m051n3` lifecycle (`full` / `pruned`) |
| Resiliencia, recovery, maintenance_cost | `health.py` (ya son componentes del vector) |
| Dependencia externa / de terceros | inventario de integraciones (OpenAI, Gemini, OpenRouter, GCP, PostgreSQL) |

**B — Derivable, pero requiere proxy FALSABLE antes de mostrarse (ver §4):**
| Métrica | Estado |
|---|---|
| Pulso (ritmo de cambios trazables) | proxy definido §4.1 |
| Trazabilidad | proxy definido §4.2 |
| Deuda técnica | proxy definido §4.3 |
| Inflamación (anomalías/hipótesis abiertas) | **BLOQUEADA**: no existe registro enumerable con estado (§4.4) |

**C — Narrativa / sin dato → NO se muestra como número (se marca "narrativo"):**
| Métrica | Por qué es C |
|---|---|
| Riesgo reputacional | subjetivo, no observable desde el repo |
| Temperatura ("actividad experimental") | sin definición falsable |
| Saturación ("% conocimiento verificable") | "conocimiento" no es enumerable; el % sería inventado |
| Valor protegido | patentes simuladas; el vault NO concede valor (C2.2.Y) |
| Pérdida máxima probable (VaR) | `forex.simulation_mode=True`: tasas simbólicas → VaR falso |
| Memoria: "perdido conocido" | `mn3m051n3` no tiene estado "lost"; solo `full`/`pruned` |

---

## §4. Proxies falsables para las métricas tipo B

Regla común: cada proxy declara **qué mide, de dónde, su falsador, y qué NO afirma**.
Un proxy que no se puede falsar no entra.

### §4.1 Pulso → "ritmo de cambios trazables" (renombrado a propósito)
- **Mide:** frecuencia de cambios que dejan rastro verificable por ventana temporal.
- **Fuente candidata:** commits que tocan `*.py` o `tests/`, o docs con tag DEC/FAL.
- **Falsador:** una ráfaga de commits triviales (typos) que infle el pulso sin trabajo
  real → el proxy miente. Mitigación: contar solo cambios en código/tests o falsadores
  nuevos; declarar el sesgo.
- **NO afirma:** productividad ni "utilidad". "Útil" no es juzgable automáticamente;
  por eso se renombra a *ritmo de cambios trazables*, no "cambios útiles".
- **Decisión residual:** D-VMON-2 (fuente y ventana).

### §4.2 Trazabilidad → "% de decisiones con evidencia enlazada"
- **Mide:** proporción de decisiones (DEC) que enlazan a evidencia (FAL/test/commit).
- **Falsador:** muestrear N decisiones; una DEC sin evidencia baja el %. Verificable a mano.
- **NO afirma:** calidad ni acierto de la decisión; solo que está trazada.

### §4.3 Deuda técnica → índice ORDINAL compuesto (no cardinal)
- **Mide:** señales objetivas de deuda: tests skipped, cabeceras de spec **stale**
  (marcadas en `SPEC_INDEX.md`), TODO/FIXME, specs BORRADOR con código parcial.
- **Fórmula mínima (ordinal, a congelar en D-VMON-6):** vector de conteos enteros no
  negativos de fuente objetiva → `(skipped_tests, stale_spec_headers, todo_fixme,
  borrador_specs_con_código_parcial)`. Total ordinal = suma con pesos declarados = 1
  (iguales, ajustables por decisión). **Se reporta el VECTOR, no solo el total**
  (anti-Goodhart); el total sirve únicamente para comparar "más/menos deuda".
- **Falsador ejecutable:** cerrar deuda real (des-skippear un test, actualizar una
  cabecera stale) debe reducir al menos un componente; si no baja → el proxy es malo.
- **NO afirma:** un monto monetario. Es un índice ordinal (más/menos), no un número
  de dinero. Prohibido convertirlo a "coste €".

### §4.4 Inflamación → BLOQUEADA (prerequisito ausente)
- **Requiere:** un registro enumerable de anomalías/hipótesis con estado
  (abierta/cerrada). **HOY NO EXISTE**: ANOM son marcas forenses dispersas en código,
  no un registro vivo; las hipótesis se mencionan en docs sin registro.
- **Opciones (decisión D-VMON-3):**
  - (a) crear un registro estructurado (fuera del alcance de VMON v0.1), o
  - (b) proxy crudo = conteo de marcas ANOM en código/docs SIN distinción
    abierta/cerrada → **rechazado por deshonesto** (no baja al resolver la anomalía).
- **Hasta decidir:** inflamación se muestra "sin dato (falta registro)", no un número.

---

## §5. Capa criptográfica — reporte honesto (Regla #0)

El monitor reporta el estado real, no el deseado:
| Ítem | Estado honesto |
|---|---|
| Hashes estándar | presentes para **integridad, NO autenticidad** (`mn3m051n3`, blake3) |
| Firmas estándar | **AUSENTE** |
| Cifrado estándar | **AUSENTE** |
| Sistema propio | investigación, `CRYPTOGRAPHICALLY_SECURE=False` |

Esta es la **única capa donde el semáforo normativo es legítimo**: "firma estándar
ausente" es un rojo objetivo, no una opinión. Mostrarlo en rojo es el monitor haciendo
su trabajo; maquillarlo sería deriva. Cruza a `/SECURITY.md` (Regla #0) y no duplica
su detalle.

---

## §6. Invariantes (anti-deriva)

1. **Anti-Goodhart:** nunca un escalar único de "valor del sistema". Vector siempre.
2. **Ley de Ablación:** una métrica que, si se quita, no cambia ninguna decisión → es
   decoración → se elimina.
3. **Forensic-honesty:** "sin dato" es una respuesta válida y preferible a un número
   inventado. Un rojo honesto vale más que un verde falso.
4. **Read-only:** el monitor no muta estado ni emite control. Si algún día persiste
   histórico, es telemetría, no autoridad.
5. **Regla 5:** cero segundas verdades. El monitor lee de la fuente canónica.

---

## §7. Mapeo de las 4 capas propuestas

| Capa del usuario | Destino en esta spec |
|---|---|
| 1. Vitales | tipo A (health.py) + tipo B (trazabilidad, deuda) + tipo C (reputacional) |
| 2. Médicas | A (inmune, memoria) + B (pulso, inflamación-bloqueada) + C (temperatura, saturación) |
| 3. Económica | A (dependencia terceros) + health (coste mant., recovery) + C (valor protegido, VaR) |
| 4. Criptográfica | §5 — reporte honesto, mayormente AUSENTE |

---

## §8. Decisiones del usuario (bloquean el código)

- **D-VMON-1 (superficie):** ¿reusar `BioMonitor.tsx` como frontend del monitor, o
  solo backend (endpoint de agregación) en v0.1? (Regla 5 favorece reusar.)
- **D-VMON-2 (fuente del pulso):** ¿de dónde salen los "cambios"? git (fuera del
  runtime) vs eventos del sistema. Y ventana temporal.
- **D-VMON-3 (inflamación):** ¿crear registro enumerable de anomalías/hipótesis, o
  dejar inflamación como "sin dato" en v0.1?
- **D-VMON-4 (histórico):** ¿snapshot puntual o serie temporal persistida (DB)?
- **D-VMON-5 (semáforo):** ¿mostrar solo valor+dirección, reservando semáforo
  normativo únicamente a binarios objetivos (ausencia cripto)? (propuesta por defecto: sí).
- **D-VMON-6 (contrato de datos de los proxies):** congelar corpus y extractor de los
  proxies B antes de mostrarlos: qué cuenta como "decisión" (tags DEC válidos) y como
  "evidencia" (FAL/test/commit) para trazabilidad; ventana temporal y filtro de commits
  para el pulso; y la **fuente canónica del inventario de integraciones** (la métrica
  tipo A "dependencia de terceros" hoy no tiene extractor definido). Sin este contrato,
  los proxies B y la métrica de dependencias NO son ejecutables ni falsables.

---

## §9. Alcance v0.1 (lo que SÍ y lo que NO)

**SÍ:** agregar y exponer métricas tipo A + tipo B con proxy falsable (§4.1–§4.3) +
reporte cripto honesto (§5). Read-only.

**NO (fuera de v0.1):** métricas tipo C como números; VaR/valor protegido; registro de
anomalías (es prerequisito, no parte del monitor); cualquier escalar único; cualquier
capacidad de control.

---

## §10. Falsadores previstos (cuando haya código)

- F-VMON-1: el monitor NO expone `health_metric` escalar (reusa el guard de `health.py`).
- F-VMON-2: una métrica tipo C consultada devuelve "sin dato", nunca un número.
- F-VMON-3: el proxy de deuda técnica baja cuando se cierra deuda real (test dedicado).
- F-VMON-4: la capa cripto reporta "firma ausente / cifrado ausente" mientras no existan.
- F-VMON-5: el monitor no muta estado (read-only verificado).

---

## §11. Estado

BORRADOR. Sin código hasta cerrar §8. Al cerrar, actualizar `SPEC_INDEX.md`
(Estado impl) y `replit.md`.
