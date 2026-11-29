# Kaprekar → P_K, pivote de convergencia — Spec (G6GEM-KAP-Φ-001)

**Estado:** provisional (congelable). Código HOJA materializado (`aeth3r_core/kaprekar.py` + `tests/test_kaprekar.py`, 20/20 OK). Contrato §2 reconciliado con el código por decisión §7 (**spec→código**). Falsadores F1–F5 implementados.
**Indexación en `replit.md`:** procede e indexada. Se cumplen (1) contrato reconciliado, (2) F1–F5 como tests, (3) ejecución passing (suite global OK).
**Regla de pared (proceso):** una spec en lápiz se cita como borrador; no se anuncia como infraestructura.
**Alcance:** formalizar Kaprekar como **pivote de convergencia acotado**. Clasificar régimen y distancia al atractor. Nada más. NO secreto, NO cifrado, NO firma.
**No deroga:** Protocol C1 del UnifiedTick, `NodePacket` frozen, módulos hoja sin ciclos, Ley Anti-Burocracia.

---

## Regla #0 (raíz, vinculante)

> Cryptographic security is never presumed. It must be demonstrated.

`CRYPTOGRAPHICALLY_SECURE = False`, por defecto y sin excepción en esta capa. Kaprekar es determinista, sin clave, sin dureza computacional: **NO es cifrado, NO es confidencialidad, NO es firma, NO es secreto.** Usos legítimos: clasificación, partición, sensibilidad, convergencia, descentralización de responsabilidad.

---

## 0. Frases de pared

> Kaprekar no cifra. Clasifica convergencia.

> La defensa no está en ocultar el camino; está en declarar qué régimen atraviesa.

---

## 1. Principio (por qué existe)

Tercer pivote del marco de tres conservaciones. Cada pivote conserva algo distinto y **pierde** algo distinto:

```
P_T = NodePacket          transporte   (conserva contenido lógico)
P_R = radical_signature   valor         (conserva orientación; pierde magnitud)
P_K = Kaprekar route/classify  convergencia  (conserva la cuenca; pierde la trayectoria individual al colapsar al atractor)
```

P_K responde: *¿a qué régimen converge un estado, y a qué distancia acotada está de su atractor?* No responde *qué vale* ni *cómo se transporta*.

---

## 2. Contrato mínimo (canónico propuesto)

Firma canónica reconciliada (orden `(x, d, base=10)`, base-10 por defecto):

```
normalize(x, d, base=10)   -> int               valida y devuelve x en [0, base**d), o KaprekarError
step(x, d, base=10)        -> int               una iteración: (cifras desc) - (cifras asc)
route(x, d, base=10)       -> (ciclo_terminal_canónico, n)     ciclo rotado al mínimo + pasos
classify(x, d, base=10)    -> (mod, n, atractor)               primitivo escalar
coordinate(x, d, base=10)  -> NodeCoordinate{estado, n, trayectoria, atractor, mod, d, base}
survey(d, base=10)         -> dict{regimen, basins, poligonos, constantes_unicas, n_max, ...}
```

`coordinate()` es la **forma rica oficial** (el "dict canónico" `{mod, n, attractor_or_cycle, trajectory}` del contrato original). `classify()` queda como primitivo escalar; `route()` separa ciclo/pasos. Toda función rechaza fuera de dominio con error tipificado (`KaprekarError`), nunca excepción cruda ni fallback silencioso.

---

## 3. Clases (`mod`)

| Clase | Significado |
|---|---|
| `mod:0` | ya está en el ciclo terminal / atractor (0 pasos). |
| `mod:1` | a un paso del atractor. |
| `mod:n` | a `n` pasos del atractor. |
| `mod:l` | límite / degenerado: repdigit→0, ciclo múltiple (k>1), o no-clasificable limpio. |

`n` es una pseudo-valuación **acotada**: `n ∈ [0, n_máx(base, d)]`. Análogo operativo de la distancia al orden; NO es la valuación p-ádica genuina.

---

## 4. Dominio (explícito, anti-universalismo)

- `base` y `d` **siempre explícitos**. No hay base ni longitud por defecto ocultas en la semántica.
- **6174 vale como atractor único SOLO para `base=10, d=4`.** No se vende como universal.
- La topología es **ternaria por dominio**, no binaria:
  - `punto_fijo` — 1 cuenca, ciclo de longitud 1 (ej. (10,3)→495, (10,4)→6174, (8,3)→252).
  - `ciclo_unico` — 1 cuenca, ciclo k>1 (polígono regular; ej. (10,2)→pentágono).
  - `multicuenca` — >1 cuenca terminal (mosaico; ej. (10,5), (8,2), (8,4)).

---

## 5. Falsadores (preregistrados)

| ID | Enunciado | Falsable si… |
|---|---|---|
| **F1** | `route` es determinista: mismo input → misma trayectoria. | la órbita diverge de un golden preregistrado. |
| **F2** | `base=10, d=4` reconoce 6174 como atractor único y `n` está acotado por un máximo conocido. | aparece otro atractor o `n` excede la cota tight. |
| **F3** | repdigits caen a `mod:l`. | un repdigit clasifica distinto de `mod:l`. |
| **F4** | con múltiples ciclos, `mod:0` NO se vende como punto único: el atractor devuelto es el **ciclo terminal completo** (tuple de k elementos). | un estado en ciclo k>1 devuelve `mod:0` o un atractor escalar. |
| **F5** | ningún claim criptográfico sobrevive: `CRYPTOGRAPHICALLY_SECURE is False` y todo intento de afirmar seguridad **dispara fallo documental** (test rojo). | el flag es `True`, falta el disclaimer, o existe un claim de cifrado/secreto/firma sin demostración. |

---

## 6. Estado de implementación (confrontación honesta)

El código HOJA materializado pasa 20/20. Divergencias respecto del contrato original §2, **ya reconciliadas** (spec→código):

| §2 contrato canónico | Código real (`kaprekar.py`) | Decisión Fase 2 |
|---|---|---|
| `normalize(x, ...)` | **resuelto**: `normalize(x, d, base=10)` público añadido (valida + devuelve x; fail-loud) | ✅ |
| orden de args | **resuelto**: se conserva `(x, d, base=10)`. Reordenar era churn sin ganancia y rompía los tests. | ✅ |
| `route` / trayectoria | **resuelto**: se mantiene `route → (ciclo, n)`; la trayectoria vive en `coordinate()`. | ✅ |
| dict canónico | **resuelto**: `coordinate()`/`NodeCoordinate` ES el dict oficial; `classify()` queda como primitivo escalar. | ✅ |
| F5 = fallo documental | **resuelto**: dos capas reales (ver §5 / abajo). | ✅ |

Lo que YA cumplía sin cambios: Regla #0 (flag + `security_note`), clases `mod:0/1/n/l`, dominio acotado fail-loud, 6174 no-universal, régimen ternario (`survey` con campo `regimen`), F1–F4.

**F5 materializado (test rojo ante claim cripto), dos capas:**
1. `test_ningun_claim_criptografico_positivo` — escanea `inspect.getsource(kap)` y falla si aparece cualquier frase positiva de seguridad (`es criptográficamente seguro`, `proporciona confidencialidad`, `garantiza secreto`, `es un cifrado`, …). El módulo solo usa negaciones (`NUNCA confidencialidad`, `no se presume`) → pasa; un claim positivo lo pone rojo.
2. `test_monkeypatch_no_habilita_ruta_de_secreto` — pone `CRYPTOGRAPHICALLY_SECURE=True` en `try/finally` y verifica que la API pública NO expone `encrypt/decrypt/cipher/secret/seal/sign`. Documenta que no hay ruta de secreto que habilitar.

**Límite declarado (forensic-honesty):** F5 es control de **honestidad documental/contractual**, NO prueba criptográfica — verifica que el módulo no AFIRMA seguridad, no que sea seguro (no hay seguridad que probar bajo la Regla #0). Ambas capas son lexicales/estructurales superficiales: detectan claims explícitos y la ausencia de API obvia de secreto; pueden tener falsos negativos ante redacción no listada. Es exactamente lo que debe ser: refuerza la postura, no la sustituye por un teatro de blindaje.

---

## 7. Decisiones (gate — CERRADO)

1. **Reconciliación de firma**: **spec→código**. Firma canónica `(x, d, base=10)`; `coordinate()` = dict oficial; `normalize` expuesto público. (Resuelto §2 / §6.)
2. **F5 fallo documental**: dos capas (lint de claims positivos + guard de monkey-patch). (Resuelto §5 / §6.)

Gate cerrado → spec provisional (congelable), indexada en `replit.md`. Pivotes en `docs/G6GEM_PIVOTS_SPEC.md` (G6GEM-PIVOTS-Φ-001).
