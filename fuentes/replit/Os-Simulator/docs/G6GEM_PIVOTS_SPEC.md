# Pivotes de conservación P_T / P_R / P_K — Spec (G6GEM-PIVOTS-Φ-001)

**Estado:** provisional · **acta de integración G6Gem-PIVOTS-01**. NO sellada firme. NO promovida a SPECS. Tabla canónica de los tres pivotes ya existentes en código. NO abre teoría nueva: indexa lo demostrado.
**Alcance:** declarar, en una tabla seca, qué conserva y qué pierde cada pivote, con qué falsador se sostiene y qué régimen BR proyecta. Nada más.
**No deroga:** `NodePacket` frozen, A_∅ Radikal Algebra frozen, Kaprekar hoja, Ley Anti-Burocracia.

**Sincronización Replit (verificada en código, no reportada):** P_K cerrado — `aeth3r_core/kaprekar.py`, firma canónica `(x, d, base=10)` (NO `(x, base, d)`), API `route/classify/coordinate/survey/normalize`, **20/20 tests Kaprekar**, suite global **1005 OK / 1 skipped**, architect PASS.

---

## 0. Frases de pared

> El pivote no es único; depende de la conservación exigida.

> Kaprekar no cifra. Clasifica convergencia.

> La defensa no está en ocultar el camino; está en declarar qué régimen atraviesa.

---

## 1. Tabla canónica

| Pivote | Qué es | Módulo / API | **Conserva** | **Pierde** | Clave de identidad | Falsador |
|---|---|---|---|---|---|---|
| **P_T** | transporte | `aeth3r_core/node_packet.py` (`NodePacket`) | el contenido lógico inter-capa (transporte auditable) | nada: frozen, round-trip exacto | `packet_id` | round-trip BR2/BR-3 (4001 enteros, 0 fallos) |
| **P_R** | valor / orientación | `aeth3r_core/node_packet.py` (`radical_signature()`, `is_singular()`) · A_∅ en `radikal_algebra.py` | la orientación / firma radical (clase de valor) | la magnitud: proyección **con pérdida** | firma radical (singular vs no) | singularidad A_∅ (`e1² = 1`, auto-inverso no trivial) |
| **P_K** | convergencia | `aeth3r_core/kaprekar.py` (`route()`, `classify()`, `coordinate()`) | la **cuenca de atracción** y el régimen (`mod`, atractor) | la trayectoria individual: colapsa al atractor | `mod` + atractor/ciclo terminal | F1–F5 (G6GEM-KAP-Φ-001 §5) |

---

## 2. Lectura

Cada pivote responde **una** pregunta y paga **un** precio:

- **P_T** — *¿cómo viaja?* No pierde nada (frozen), pero no dice nada del valor ni de la convergencia.
- **P_R** — *¿cuánto vale / cómo se orienta?* Gana clase de valor a costa de la magnitud (proyección con pérdida).
- **P_K** — *¿a qué régimen converge y a qué distancia acotada?* Gana clasificación de convergencia a costa de la trayectoria individual.

Ningún pivote es universal. La elección de pivote **es** la elección de qué se conserva y qué se sacrifica.

---

## 3. Régimen BR que proyecta cada pivote

| Pivote | Régimen BR proyectado | Estado |
|---|---|---|
| **P_T** | — (transporte: no clasifica régimen, conserva contenido) | n/a |
| **P_R** | orientación radical (singular / no-singular) — sin mapeo a `{-1,0,+1}` definido | no definido |
| **P_K** | `punto_fijo → 0` · `ciclo_unico → +1` · `multicuenca → -1` | **CANDIDATO, NO implementado** |

**Caveat forensic (P_K):** el código (`kaprekar.py`) computa los tres regímenes (`punto_fijo`/`ciclo_unico`/`multicuenca`) y un booleano `reloj_z` (= `regimen == punto_fijo`), pero **no** existe en código un mapeo a ternario balanceado `{-1,0,+1}`. El mapeo BR de arriba es propuesta del chief, no verificación interna. No sellar como implementado.

---

## 4. Línea de control F.4 (presencia de código primario)

**Regla:** si falta código primario, sellar como *"referencia externa reportada por chief"*, NO como verificación interna del Lab.

**Determinación Replit (verificada por inspección de código):**

| Pivote | Código primario | Veredicto F.4 |
|---|---|---|
| **P_T** | `aeth3r_core/node_packet.py` (`NodePacket`) | presente → **verificación interna** |
| **P_R** | `aeth3r_core/node_packet.py` (`radical_signature()`) + `radikal_algebra.py` | presente → **verificación interna** |
| **P_K** | `aeth3r_core/kaprekar.py` (20/20 tests) | presente → **verificación interna** |

**Conclusión:** F.4 **no se dispara** para ninguno de los tres pivotes en esta acta. Los tres califican como verificación interna del Lab. El único elemento aún NO verificado en código es el **mapeo BR de P_K** (§3), que queda explícitamente como candidato del chief.
