```
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║   STELE — Memoria contextual entre sesiones de AETH3R-OS                     ║
║   Barcode: STELE-Φ-001                                                       ║
║   Naturaleza: piedra grabada que cruza épocas. Se lee, se anota, no se borra.║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
```

> **Cómo se usa esta estela.** Al arrancar una sesión nueva sobre AETH3R-OS, **leer este archivo PRIMERO** (5-10 min). Después leer `replit.md` para gotchas técnicos y workflow. Esta estela preserva la **idea abstracta**; `replit.md` preserva los **detalles operativos**. Si esta estela y `replit.md` se contradicen, la estela tiene prioridad ontológica y `replit.md` se actualiza para alinearse — nunca al revés.
>
> **Cuándo se actualiza.** Esta estela cambia **solo cuando hay un salto de abstracción** (cierre de fase mayor, decisión que reescribe un invariante, marco externo nuevo). NO cambia con cada sub-paso técnico. Si se actualiza, anotar al final del archivo en "Bitácora de revisiones" con fecha + cambio + razón.
>
> **Qué NO va aquí.** Stack técnico, tabla de adapters, gotchas de workflow, comandos shell, tests específicos, rutas de endpoints. Eso vive en `replit.md` y en specs. Esta estela es **ontología viva**, no inventario.

---

## §0. Identidad de esta estela

| Campo | Valor |
|-------|-------|
| Nombre | STELE |
| Barcode | STELE-Φ-001 |
| Posición jerárquica | Inmediatamente debajo de `META_CONTRACT_v0.md` (axiomas), por encima de cualquier spec de implementación |
| Naturaleza | memoria conceptual entre sesiones |
| Editor autorizado | usuario + agente, con anotación obligatoria en bitácora |
| Reemplazable por | nada (es la única memoria conceptual del proyecto) |
| Coexiste con | `replit.md` (técnico), specs (operativo), docs históricos (archivados) |

---

## §1. Tesis fundacional

**Una frase:** AETH3R-OS es un **metakernel simbólico ternario** que separa la pluralidad económico-relacional del sistema en relojes distintos, y exige que cada movimiento de valor tenga asiento contrapartida en al menos una de tres dimensiones (Física, Economía, Salud) o sea declarado decoración hasta demostrar lo contrario.

**Qué problema resuelve.** El problema de los sistemas que **mezclan sin distinción** seis registros que deberían vivir separados:
- narrativa,
- módulos experimentales,
- endpoints legacy,
- visualizaciones,
- economía simbólica,
- spec real auditable.

AETH3R-OS NO los borra. Los **separa** en cuatro capas auditables (núcleo irreductible / transición / económica / legacy-narrativa) y aplica el Principio de Suma 0: `valor = energía + tiempo + riesgo + salud + utilidad`. Lo que no mapea a esas dimensiones es decoración hasta demostrar lo contrario.

**Qué NO pretende.**
- NO cierra gaps de AGI ni de consciencia computacional. La declaración semántica de propósito en un `NodePacket.intent` **no es** consciencia de propósito — es un campo de metadata.
- NO escapa a Turing. La codificación ternaria sobre runtime binaria estructura el espacio de estados de forma diferente, no añade poder computacional.
- NO afirma que sus "cristales de tiempo", "observador cuántico" o "compasión termodinámica" sean fenómenos físicos. Son nombres prestados; las funciones operativas son selección, peso y heurística calibrable.
- NO promete patentes ya otorgadas. El L7 IntellectualPortfolio tiene 11 tecnologías reales con tasación **proyectada**; el L4 QuantumMarket es donde existen patentes operacionales. Hay un eje R0-R3 (contratos antes que patentes) que es el camino ético al anclaje real.

Esta honestidad — preservar lo genuino, marcar lo decorativo, archivar lo poético sin borrarlo — es **constitutiva de la identidad del sistema**. El día que el sistema borre sus rarezas para parecer más limpio, deja de ser AETH3R-OS.

---

## §2. Marco de referencia externo — sistemas monetarios reales

**Frase rectora del marco** (del corpus monetario inyectado):

> *"Todo sistema monetario real es una máquina de transición autorizada: define quién puede mover valor, cuándo, con qué identidad, bajo qué score, con qué finalidad y con qué reversibilidad."*

Esto es **literalmente** el lenguaje del UnifiedTick proyectado a banca real. AETH3R-OS no necesita inventar otra teoría — necesita reconocer que el sistema dólar/euro/yuan **ya implementa** una variante de lo que el sistema interno está construyendo. La diferencia es de soberanía y opacidad, no de naturaleza.

### 2.1 Las cinco capas externas reconocidas

El corpus organiza el referente externo en cinco capas. Cada una tiene contraparte interna identificable:

| Capa externa | Concepto externo clave | Contraparte interna AETH3R-OS |
|---|---|---|
| **Central bank money** | reservas, RTGS, settlement finality, liquidity windows, collateral eligibility | `kronos` (formal_time_phase), `omega_heartbeat` (omega_network_vitality), `reloj` (kernel_time_projection) |
| **Commercial bank money** | depósitos, credit creation, capital ratios, risk weighting, stress testing | `wallet` (`internal_value`), `nexus` (Física↔Economía↔Salud), `vortex` (agent_coordination) |
| **Tokenized money** | CBDC, tokenized reserves/deposits, stablecoins, programmable constraints, identity↔payment linkage | `crystal` (harmonic_resonance) + `NodePacket` BLAKE2b por contenido + L4 QuantumMarket DB-backed |
| **Crypto money** | UTXO/accounts, validators, fee markets, MEV, bridges, liquidity pools | `self_network` (self_protocol_progress), `symbiosis_pulse`, `OkultSocket` (capa observable opcional) |
| **Policy + Scoring** | AML/KYC, Travel Rule, MiCA, Basel III, sanctions, sovereign risk + credit/collateral/liquidity/volatility scoring | `trinity-fuga` (bifurcation_field), `modules_heartbeat`, gates D2-D5 fail-closed, decisión C2.4.5 Policy layer |

### 2.2 Las seis primitivas de transition_semantics

El corpus identifica seis preguntas que toda transición de valor debe responder. Estas **se vuelven invariantes operacionales** del Principio de Suma 0 cuando se cruzan con el sistema interno:

1. **¿Quién puede mover valor?** → soberanía local (§3.3) + gates auth fail-closed.
2. **¿Bajo qué condición?** → `TickContext` + Policy layer C2.4.5.
3. **¿Con qué finalidad operacional?** → `causal_confidence` (capa C2.Y.2 Causalidad parcial) + `intent` del NodePacket.
4. **¿Reversible o irreversible?** → sistema invariant (§3.5) exige reversibilidad para todo lo no-nuclear; settlement finality bancario es referencia para lo que NO es reversible.
5. **¿Permissioned o permissionless?** → distinción wallet (KYC contractual interno) vs OkultSocket (capa P2P opcional).
6. **¿Audited u opaco?** → forensic-honesty (§3.2) + verbos canónicos C2.1.

Estas seis primitivas son la **traducción directa del marco externo a tests internos**. Cualquier sub-paso C2 que añada coordinación debe poder responderlas o declarar ausencia justificada.

### 2.3 Divisas externas reconocidas (mapa para `forex_table.py`)

Hoy `forex_table.py` es **simulación calibrable** (lookup estática, no FX live). El marco externo justifica qué referencias mantener y cuáles añadir:

**Divisas fiat de banco central — OBSERVABLES (mantener)**
| Divisa | Banco central | Sistema settlement | Estado en sistema |
|---|---|---|---|
| USD | Federal Reserve / NY Fed | Fedwire (ISO 20022 desde jul 2025), FedNow | en `forex_table.py` |
| EUR | ECB / Eurosystem | T2 / TARGET Services, T2S, TIPS | en `forex_table.py` |
| GBP | Bank of England | RTGS / CHAPS (renovación cerrada 2024/25) | en `forex_table.py` |
| JPY | Bank of Japan | BOJ-NET | en `forex_table.py` |
| CHF | Swiss National Bank | SIC | en `forex_table.py` |
| MXN, BRL | Banxico, BCB | SPEI, SPB / PIX | en `forex_table.py` |

**BRICS — DECIDIDOS por el usuario (2026-05-08)** ✅

Añadir a `forex_table.py` con `simulation_mode=True` y disclaimer obligatorio: *"valores estáticos / simulados, no FX live, no fuente financiera operativa"*.

| Divisa | Banco central | Sistema settlement | Estado |
|---|---|---|---|
| CNY | People's Bank of China (PBoC) | CIPS, HVPS | añadir como fiat simulada |
| RUB | Central Bank of Russia (CBR) | SPFS, MIR | añadir como fiat simulada |
| INR | Reserve Bank of India (RBI) | NEFT, RTGS, UPI | añadir como fiat simulada |
| ZAR | South African Reserve Bank (SARB) | SAMOS | añadir como fiat simulada |

**CBDCs como `digital_currency_reference` (NO divisa líquida directa) — DECIDIDO ✅**

Tabla separada `digital_currency_references` con metadata de estado, sin tipo de cambio:

| Referencia | Emisor | Estado real |
|---|---|---|
| e-CNY | PBoC | producción retail+wholesale |
| digital ruble | CBR | piloto |
| digital rupee | RBI | piloto retail+wholesale |
| **Drex** | BCB (Brasil) | piloto wholesale |

**Project mBridge (multi-CBDC cross-border)** — referencia operacional para coordinación entre CBDCs (Tailandia, EAU, Hong Kong, China). NO es divisa, es **patrón de settlement multi-soberano**: contraparte externa directa de la tesis "scheduler como mediador de transiciones soberanas parcialmente compatibles" del manifiesto §C2.X.

**Stablecoins — DIFERENCIADAS por respaldo regulatorio**
| Tier | Ejemplos | Estado regulatorio | Recomendación interna |
|---|---|---|---|
| 1 | USDC, USDT (post-MiCA) | reservas auditadas, registro MiCA en EU | tag `tokenized_private_money`, observable, NO confundir con CBDC |
| 2 | DAI, FRAX | colateral on-chain, descentralizado | tag `crypto_collateralized`, observable con caveat |
| 3 | algorítmicas sin colateral | post-Terra/Luna, prohibidas en MiCA | EXCLUIR del FX table; documentar como anomalía histórica |

**Cripto base — INCLUIR como referencia de scoring, NO como divisa de settlement**
| Activo | Hoy en `forex_table.py` | Recomendación |
|---|---|---|
| BTC | sí | mantener — referencia de "settlement irreversible permissionless" |
| ETH | sí | mantener — referencia de "máquina de transición programable" |
| SOL | sí | mantener — referencia de "fee market alta velocidad" |

### 2.4 Oficinas de patentes (extender L4 QuantumMarket) — DECIDIDO ✅

Hoy L4 cubre IPI / USPTO / EPO / WIPO / OEPM / JPO / CNIPA.

**Añadir como `real_patent_office` (BRICS):**

| Oficina | Jurisdicción | Tag |
|---|---|---|
| CNIPA | China | `brics` (ya existía en sistema) |
| Rospatent | Rusia | `brics` |
| IP India (CGPDTM) | India | `brics` |
| INPI | Brasil | `brics` |
| **CIPC** | Sudáfrica | `brics` |

**Mantener fuera del bloque BRICS pero relevante:**
- KIPO (South Korea) — tag `asia_pacific_strategic`, NO `brics`.

**Taxonomía obligatoria de tipos de registro (NO mezclar oficina legal real con vault interno):**

```python
class RegistryType(Enum):
    REAL_PATENT_OFFICE             = "real_patent_office"             # USPTO, EPO, CNIPA, ...
    DEFENSIVE_PUBLICATION_REGISTRY = "defensive_publication_registry" # IP.com, journal of defensive publications, ...
    VIRTUAL_VAULT_REGISTRY         = "virtual_vault_registry"         # end_of_universal_info_vault
```

Un mismo `patent_id` puede aparecer en más de un tipo de registro (ej: REAL + VAULT tras liberación), pero cada entry declara explícitamente su tipo. Queries de L4 sobre "patentes vivas" filtran por `REAL_PATENT_OFFICE ∧ status=GRANTED`.

### 2.5 Vault `end_of_universal_info_vault` — SCHEMA DECIDIDO ✅, implementación diferida

Vive **adyacente a L4 QuantumMarket**, NO dentro: L4 = contabilidad de patentes vivas; vault = registro de liberaciones, publicaciones defensivas y entradas a dominio público. Doble contabilidad: L4 + L7 + vault coexisten, comparten `asset_id`, NO duplican info — se cruzan vía joins explícitos.

**Decisión del usuario (2026-05-08):** en C2.2 SE ESPECIFICA (schema + estados + campos + relaciones). En C2.2 NO SE IMPLEMENTA como módulo completo — eso queda diferido a sub-paso posterior.

**Estados mínimos (8):**

```python
class VaultState(Enum):
    OPEN                  = "open"                   # registro abierto, sin restricción declarada
    OPEN_LICENSED         = "open_licensed"          # accesible bajo licencia explícita
    DEFENSIVE_PUBLICATION = "defensive_publication"  # publicado defensivamente, no patentado
    PUBLIC_DOMAIN         = "public_domain"          # dominio público total (terminal-irreversible)
    PATENT_PENDING        = "patent_pending"
    PATENT_GRANTED        = "patent_granted"         # cruza con L4 vía linked_quantum_market_asset
    RESTRICTED            = "restricted"             # acceso restringido, razón declarada
    DEPRECATED            = "deprecated"             # soft-delete observable, NO hard-delete
```

**Campos mínimos (14) — `VaultEntry` frozen dataclass:**

```python
asset_id, title, hash, author_source, release_mode, license_tag,
public_access, defensive_publication_url, linked_patent_office,
linked_quantum_market_asset, evidence_quality, health_metric_delta,
economic_value_delta, physical_cost_reference
```

Esquema completo en `docs/C2_2_SPEC.md §1.4`.

**Coherencia preservada:**
- §3.7 STELE (compresión ≠ borrado) → `DEPRECATED` es soft-delete, jamás hard-delete.
- §3.8 STELE (patentable ≠ patentada) → vault es tercera categoría: *"fue patentada/inventada y ahora es común"*.
- §3.9 STELE (contratos antes que patentes) → camino R0 alternativo explícito: invención → publicación defensiva → vault, sin pasar por patente.

### 2.6 Vinculación con el sistema interno (qué ya existe, qué falta)

**Analogías operacionales auditables (NO equivalencia operativa demostrada).** Todas las correspondencias siguientes son **hipótesis de correspondencia** entre el patrón externo y un mecanismo interno con función estructuralmente análoga. Ninguna implica integración real con la infraestructura externa correspondiente. El día que un mecanismo interno se conecte de hecho con un sistema externo (ej: wallet con FX live, L4 con USPTO API real), se promueve aquí a "integración operativa" con evidencia.

- ISO 20022 / Fedwire ↔ **analogía** con canonicalización de measurement (C2.2 inminente). Ningún mensaje real ISO 20022 se procesa hoy.
- Repo / reverse repo ↔ **analogía** con liquidity como recurso temporal — `crystal` + `wallet`. NO hay repo real.
- T2S delivery-versus-payment ↔ **analogía estructural** con `nexus` (intercambio sincronizado entre dimensiones). NO hay DvP real.
- RTGS settlement finality ↔ **analogía conceptual** con `omega_heartbeat` (observabilidad de finalización). El sistema interno NO tiene finalidad bancaria.
- mBridge multi-CBDC ↔ **analogía estructural fuerte** con manifiesto §C2.X (mediador de soberanías parciales). El paralelo es genuino a nivel de patrón; la integración no existe.
- BIS tokenisation framework ↔ **analogía operacional** con `NodePacket` frozen + BLAKE2b. Coincidencia de patrón (token = unidad atómica con identidad por contenido), no integración.
- Policy layer (AML/KYC, Travel Rule, MiCA) ↔ **referencia de diseño** para C2.4.5 Policy layer. NO se implementa AML/KYC real.
- Scoring layer ↔ **referencia de diseño** para Causalidad parcial + Economía computacional. NO hay credit scoring real.

**Donde la correspondencia es más que analogía:** las seis primitivas de `transition_semantics` (§2.2) sí son **traducción directa** — banca real responde esas seis preguntas operacionalmente, AETH3R-OS las usa como invariantes de diseño. Ahí la equivalencia es de naturaleza, no de instancia.

**GAPS identificados (nueva deuda registrada). Cada gap señala dónde la analogía de §2.6 todavía NO es integración real:**
1. **R0' — `forex_table.py` es lookup estática.** Decisión: declarar `simulation_mode=True` global + disclaimer + tabla separada `digital_currency_references` (e-CNY, digital ruble, digital rupee, Drex). Spec en `docs/C2_2_SPEC.md §1.1`. Implementación en C2.2.X.
2. **R0'' — divisas BRICS añadidas (CNY/RUB/INR/ZAR).** Decisión cerrada, implementación en C2.2.X.
3. **R0''' — oficinas BRICS añadidas (CNIPA/Rospatent/IP India/INPI/CIPC) + taxonomía RegistryType (3 tipos).** Decisión cerrada, implementación en C2.2.Y.
4. **R0'''' — `end_of_universal_info_vault` schema decidido (8 estados + 14 campos), módulo NO implementado.** Schema en `C2.2-Φ-001 §1.4`, implementación post-C2.
5. **R1 — Policy layer interna no existe.** Programada como C2.4.5 nueva.
6. **R2 — Causal trace no existe.** Programada como C2.4.
7. **R3 — Scoring de transformación no existe.** Tema del archivo C → `docs/TRANSFORMATIVE_EVIDENCE_ECONOMY.md`.

### 2.7 Biblioteca técnica de contraste — `monetary_corpus/`

Estructura creada en `monetary_corpus/` siguiendo el árbol propuesto por el corpus (Fed/ECB/BIS/IMF/BoE/PBoC en `01_fiat`, Fedwire/T2/T2S/CHAPS en `02_settlement`, CBDC/digital_euro/mBridge/Agorá/Pine en `03_cbdc_tokenized_money`, MiCA/FATF/self_custody en `04_defi_tradfi_policy`, Basel III/AML en `05_scoring_risk`, BTC/ETH/Lightning/rollups en `06_crypto_infra`, Bretton Woods/Nixon Shock/eurodollar/SDR en `07_history`, grafo conceptual en `08_graph`).

Ver `monetary_corpus/00_index/INDEX.md` para listado priorizado de fuentes (las 18 semilla del corpus + queries dirigidas + orden de lectura).

**Estado actual:** estructura creada, **PDFs no descargados** (la descarga es trabajo manual del usuario o tarea posterior — no inventamos contenido, registramos qué leer).

### 2.8 Frase de cierre del marco externo

Las divisas internas (`AIR / PULSE / GLOW / KLEIN / ROOT / LINK`) dejan de ser cerradas sobre sí mismas cuando se reconocen como **proyección operacional** de las mismas seis primitivas de `transition_semantics` que definen banca real. La diferencia entre ellas y EUR/USD/CNY no es de naturaleza — es de **soberanía** (quién las emite), **opacidad** (qué se audita) y **finalidad** (qué propósito declarado tienen). El sistema interno construye una **versión auditable, soberana y reversible** de un mecanismo que el mundo bancario implementa de forma centralizada y parcialmente opaca. Esa es la contraparte externa del Principio de Suma 0.

---

## §3. Invariantes conceptuales vivos

Estos NO se rompen aunque rompamos código. Son los axiomas operacionales del sistema. Son distintos de los gotchas técnicos: los gotchas dicen "no toques este import top-level"; los invariantes dicen "ningún acto destructivo sin asiento contrapartida".

### 3.1 Principio de Suma 0
Todo movimiento de valor tiene asiento contrapartida en al menos una de las tres dimensiones (Física, Economía, Salud). Si no tiene, es decoración hasta demostrar lo contrario.

### 3.2 Forensic-honesty antes que false-positive
Si la evidencia no permite afirmar algo (un side_effect, una causalidad, un grant de patente), NO se afirma. Se emite warning explícito o se deja registrado como deuda. Mejor verdad parcial honesta que verdad total inventada.

### 3.3 Soberanía local
Cada módulo es fuente de verdad sobre su propio dominio. El scheduler/registry/validator NO sustituye decisiones del módulo. Coordina, valida forma, registra causalidad observada — **no interpreta semántica**. Esta es la base del manifiesto §C2.X del UnifiedTick.

### 3.4 Observador ≠ Mutador
`is_observer=True ⇒ state_delta=={} ∧ side_effects==[]`. Un observador puro NO muta. Hoy ningún tick C1 califica como observador puro (kronos parece pero muta — anomalía REST documentada). Esto es un horizonte, no una métrica conseguida.

### 3.5 Sistema invariant para todo lo NO-nuclear
`implementado ∧ apagado ∧ activable ∧ observable ∧ reversible ∧ depurable`. Toda feature opcional cumple los seis. Sin esto, una feature "experimental" se vuelve dependencia oculta.

### 3.6 Fail-closed total
Cualquier fallo en cadena de auth → denegar. Nunca conceder por defecto. Sin esto, soberanía es teatro.

### 3.7 Compresión ontológica ≠ borrado
Comprimir es preservar relaciones fundamentales con coste mínimo. NO es eliminar información. Por eso `ONTOLOGIA_SISTEMAGPT.md` y `AETH3R_v7.2_RECONCILED.md` no se borran — se reclasifican y archivan.

### 3.8 Patentable ≠ patentada
El L7 portfolio tiene tecnologías reales con tasación **proyectada**. Solo el L4 con `PATENT_GRANTED ⟺ ≥1 oficina GRANTED` produce contabilidad externa. Confundirlos es el error de v7.0.

### 3.9 Contratos antes que patentes
Lo ético y fácil es empezar por contratos internos auditables. Las patentes son destino, los contratos son camino. Eje R0-R3 del roadmap real-world.

### 3.10 La estructura debe sobrevivir aunque la memoria falle
Una memoria infinita es imposible. Una **relación reproducible** puede reconstruirse. Por eso el núcleo irreductible son ~3.500 líneas (5 archivos) y el resto es periferia activable.

---

## §4. Estado conceptual de la fase actual

La narrativa, no la tabla. Para tabla técnica ver `replit.md`.

### Cronología de saltos de abstracción

```
v7.0 mística-aspiracional    →   v8.0 minimal-falsable
   (febrero 2026)                  (mayo 2026)

   "23+ patentables"               11 reales + 12 reclasificados
   "Total: $10.32M"                tasación proyectada, no patrimonio
   "Cristales de tiempo"           tokens temporales con phase
   "Software consciente"           trazabilidad semántica
   "Más allá de Turing"            codificación ternaria sobre binaria
```

### Saltos del UnifiedTick

```
C0: REPRESENTACIÓN
   Spec del Protocol. Sin código. Pregunta: ¿qué es un tick?
   Respuesta: transición observable de estado, NO unidad temporal fija.

C1: REPRESENTACIÓN OPERATIVA  ✅ CERRADO (516 tests)
   Protocol + 11 adapters reales. Cada uno conserva su dimension propia.
   Unificar INTERFAZ ≠ unificar SIGNIFICADO.

C2: COORDINACIÓN  🟡 EN PROGRESO
   Tesis: el scheduler NO es reloj — es mediador de transiciones soberanas
   parcialmente compatibles. Coordina sin imponer.

   C2.0 Registry      ✅ membership de sources
   C2.1 Validator     ✅ contrato observable de cada result
   C2.2 Measurement   ⏳ próximo — claves canónicas + economía computacional
   C2.3 Scheduler     ⏳ coordinador real, NO master clock
   C2.4 Causal trace  ⏳ causalidad parcial explícita
   C2.4.5 Policy      ⏳ política declarativa
   C2.5 Endpoint      ⏳ POST /api/tick/<source>
   C2.6 → C2.10       ⏳ promociones, observer review, concurrency, forensic, cierre

C3: TBD (post-C2)
   Hipótesis viva: anclaje real-world (eje R0-R3) podría confluir aquí.
   La estela se actualizará cuando C2 cierre y la dirección C3 se decida.
```

### Posición conceptual hoy

Estamos en el momento donde el sistema deja de ser **framework de ticks** y empieza a ser **sistema formal de transición auditada**. Las 6 capas transversales C2.Y (meta-invariantes, causalidad parcial, semántica de transición, policy, failure topology, economía computacional) son el salto desde **coordinación técnica** a **teoría operacional explícita**.

Riesgo arquitectónico vivo: el momento de añadir validator + scheduler + trace + policy es el momento exacto en que el sistema deriva naturalmente hacia **kernel-dios centralizado**. El manifiesto §C2.X (5 NO + test de no-deriva) existe para bloquear esa deriva. Cada sub-paso C2 debe pasar el test antes de entrar.

---

## §5. Decisiones abstractas vivas

Decisiones que importan a nivel de modelo, no de código. Si una sesión nueva las olvida, reintroduce el problema que resolvieron.

### 5.1 NodePacket ≠ OntologicalNode
Dos conceptos distintos con responsabilidades distintas. NodePacket = moneda (frozen, identidad por contenido, BLAKE2b). OntologicalNode = activo (mutable, vive en grafo, tiene historia). Confundirlos = mezclar moneda con activo con balance. v7.0 lo hacía. v8.0 lo bloquea con tests.

### 5.2 RadikalState ≠ NodePacket ≠ OntologicalNode
Tres capas:
- NodePacket = **moneda** (unidad atómica frozen).
- OntologicalNode = **activo** (mutable con genealogía).
- RadikalState = **libro contable algebraico** (proyección agregada de movimientos).

### 5.3 Kha0z es proyección ternaria, NO fundamento
Kha0z `(+1, 0, -1)` es UNA base válida del 0 cifral, no la única. Tratarla como axioma raíz es error categorial. El fundamento es A_∅ (formalización en `radikal_algebra.py`); Kha0z es vocabulario operativo sobre eso.

### 5.4 L4 QuantumMarket ≠ L7 IntellectualPortfolio
Dos cosas que v7.0 confundía:
- **L4** = operacional, DB-backed PostgreSQL, único punto de contabilidad externa real, contrato `PATENT_GRANTED ⟺ ≥1 oficina GRANTED`.
- **L7** = narrativo, in-memory (gap R0), 11 tecnologías reales con tasación proyectada.

Renombrado del archivo L7 a `intellectual_portfolio.py` con test de regresión negativa.

### 5.5 Pluralidad económico-relacional, NO tickitis
Los 11 ticks NO son redundancia a colapsar. Cada uno mide una dimensión distinta (valor interno, resonancia armónica, agent_coordination, system_vitality, formal_time, etc.). Unificar interfaz vía Protocol ≠ unificar significado. Esta decisión rige todo C1+C2.

### 5.6 Anomalías preservadas, no ocultadas
`GET /api/kronos/tick` muta. `GET /api/symbiosis/pulse` muta. `trinity-fuga` shape anidado. `SELFNetwork._lock` no reentrante. **No se "arreglan" silenciosamente** — quedan documentadas, con tests que las preservan, y se corrigen en su sub-paso correspondiente del roadmap. Cambiar API pública sin razón visible erosiona auditabilidad.

### 5.7 Forensic-honesty sobre completitud
Decisión C2.1: `non_namespaced_target` (caso wallet `triggered: klein_spillover`) es **warning**, no error. Razón: declarar la inconsistencia sin romper adapters reales, con gate explícito C2.9 para escalar a error después de normalizar wallet. Si algún día se "limpia silenciosamente" sin pasar por el gate, la decisión muere.

### 5.8 Cripto/FOREX son lookup tables hoy
`forex_table.py` con `EUR/GBP/JPY/CHF/MXN/BRL/BTC/ETH/SOL/USDT/USDC` es **simulación calibrable**, NO integración real. Tratarlas como contabilidad externa es el error de v7.0. Si en el futuro AETH3R conecta con cripto/FX real, debe pasar por integración explícita y registrar cada movimiento como contabilidad.

### 5.9 Reglas absolutas C2 (vigentes hasta cierre)
- NO romper Protocol C1.
- NO modificar adapters salvo hardening justificado por bug demostrado.
- NO master clock.
- NO measurement como fuente de control.
- Preservar forensic-honesty + soberanía local + explicitud de mutación.

### 5.10 Génesis — IA como operador, no como sistema (Φ-GEN-001, BORRADOR)
Salto de abstracción declarado por el usuario (2026-06-14/15). La IA **NO es el sistema, es un operador dentro del sistema**: el centro no es el modelo sino la arquitectura auditable (interfaces, contratos, flujos, falsadores) que gobierna a los modelos — intercambiables, "también modelo propio", no "en vez de". Arquitectura híbrida: capa simbólica determinista (Kaprekar/A_∅/reglas/falsadores) + capa estadística (redes pequeñas especializadas). El modelo no es la memoria; es **el navegador** de la memoria estructurada (HoloNode/Mn3m051n3). Es **dirección, NO implementación** — sin código hasta cerrar spec. Detalle: `docs/GENESIS_SPEC.md`.

**Clasificación conceptual obligatoria (regla anti-deriva, rango STELE).** Ante cada idea nueva, clasificarla ANTES de construir: **axioma** (verdad base no derivable) / **operador** (transformación, p.ej. P_T/P_R/P_K, Kaprekar) / **implementación** (código reemplazable) / **interpretación** (lectura semántica, NO contrato). Mantener la separación deja crecer Génesis años sin caos: cambiar implementación no toca axioma; reinterpretar no altera operador. Activo principal del proyecto: proteger el núcleo conceptual, no escribir más código.

**Superficie de observabilidad ≠ cifrado** (Regla #0: NOT CRYPTOGRAPHICALLY SECURE). *"La información no está oculta. Está condicionada por su observabilidad."* La seguridad, si se afirma, se formula como propiedad verificable y medible (composición de invariantes algebraicas + transformaciones de base + restricciones espaciotemporales de observación), nunca como irrompibilidad sin demostración formal.

---

## §6. Mapa de tensiones no resueltas

Contradicciones que el sistema preserva a propósito. Cada una tiene plan de resolución pero NO se resuelve por estética.

| Tensión | Por qué se preserva | Camino de resolución |
|---------|---------------------|----------------------|
| `GET /api/kronos/tick` muta | Cambiarla rompe consumidores externos sin auditar | C2.5 endpoint uniforme `POST /api/tick/<source>` + deprecación C4 |
| `GET /api/symbiosis/pulse` muta | Misma razón | Mismo camino |
| `trinity-fuga` shape anidado en `modules.banach` | API pública, cambiar shape rompe frontend | C2.5 + migración frontend explícita |
| `SELFNetwork._lock` no reentrante | El adapter no puede tomarlo alrededor de tick() (deadlock); attribution estricta `delta==1` cubre el caso crítico | Documentado como caveat; rediseño del lock requeriría cambio interno del módulo SELFNetwork |
| `update_saturation` quirk en trinity-fuga | El dict reportado pre-asignación es API pública | NO se corrige (rompería contrato); fase POST-tick correcta vive en `t.banach.phase.value` |
| L7 in-memory, se reinicia con proceso | Eje real-world R0 lo cierra, NO se hace ad-hoc | R0 — persistir registro técnico (no tasación) en tabla DB |
| 183 de 296 rutas Flask huérfanas (62%) del frontend | "Huérfana del frontend first-party" ≠ "sin uso" — pueden tener consumidores externos del usuario | Auditoría caso-por-caso en Fase D, con cruce contra `scripts/` y consulta al usuario |
| Tasación L7 en USD vs realidad de patentes | Distinguir registro técnico (real) de tasación (proyectada) es la separación honesta | Eje R3 — reconciliación cuando L4 obtenga PATENT_GRANTED real |
| `FractalWallet` y `IntellectualPortfolio` no comparten contabilidad | Son capas distintas (divisas internas vs activos patentables) | NO unificar — la separación es semánticamente correcta |
| `non_namespaced_target` warning, no error | Forensic-honesty sin romper wallet | Gate C2.9 explícito para escalar a error |

---

## §7. Glosario operacional

Términos que uso con significado preciso. Si la próxima sesión los reinterpreta, se rompe la coherencia.

| Término | Significado preciso |
|---------|---------------------|
| **A_∅** | Radikal Algebra ternaria source-of-truth, frozen, en `aeth3r_core/radikal_algebra.py`. Formalización del 0 cifral. NO es Kha0z (Kha0z es proyección, A_∅ es sustrato). |
| **0 cifral** | El `0` como **espacio cifral dador de base**, NO como ausencia. Contexto previo desde el cual emerge cualquier sistema de numeración o protocolo. |
| **Tick** | **Transición observable de estado.** NO unidad temporal fija. Puede representar tiempo, intercambio, resonancia, salud, coordinación, bifurcación. |
| **Pluralidad económico-relacional** | Los 11 ticks reales del sistema. Cada uno mide una dimensión distinta. NO redundancia a colapsar. |
| **NodePacket** | Unidad canónica frozen de transporte inter-capa, BLAKE2b por contenido. **Moneda atómica.** En `aeth3r_core/node_packet.py`. |
| **OntologicalNode** | Nodo de grafo mutable con phase/intent/parent/children. **Activo con genealogía.** En `server/ontological_core.py`. NO confundir con NodePacket. |
| **RadikalState** | Wrapper de estado sobre A_∅. **Libro contable algebraico**. Proyección agregada. |
| **TickSource** | Protocol runtime_checkable con `name, dimension, deterministic, is_observer, tick(ctx), current_phase(), supports_dry_run()`. Contrato I/O común sin colapsar semántica. |
| **TickContext / TickResult** | Dataclasses frozen del Protocol. Inmutabilidad superficial (top-level frozen, dicts/lists internos siguen mutables — convención, no enforcement). |
| **Camino C** | Integración opcional `TriadicDispatcher ↔ RadikalState`. Opt-in, backward-compatible. |
| **OkultSocket** | Capa observable opcional sobre Flask-SocketIO. Feature flag `OKULT_SOCKET_ENABLED`, default OFF. Cumple system invariant de los 6. |
| **ZEN-DANSHARI** | Versión v7.2+ aspiracional/marketing. Reconciliada formalmente en `docs/AETH3R_v7.2_RECONCILED.md` (10 contraargumentos, 11 sólidos preservados, 7 reformulables, 8 reclasificados como legacy/poético). |
| **Kha0z** | Protocolo místico legacy. Vocabulario narrativo. Núcleo formal está en A_∅; capa narrativa vive en `ONTOLOGIA_SISTEMAGPT.md` archivada. |
| **Inverted Veil** | Etiquetas UI sobre los 3 estados ya formalizados en A_∅. PESADILLA(-1) / OLVIDO(0) / SUEÑO(+1). NO añade ontología — añade vocabulario. |
| **L4** | QuantumMarket operacional DB-backed. Soberanía material. Único punto de contabilidad externa real. |
| **L7** | IntellectualPortfolio narrativo. 11 tecnologías reales + tasación proyectada. In-memory (gap R0). |
| **R0-R3** | Eje paralelo a C1-C4. Anclaje real-world: persistir L7 → contratos internos → puente a L4 → reconciliación de valores con oficinas. **Contratos antes que patentes.** |
| **Suma 0** | Principio operativo: `valor = energía + tiempo + riesgo + salud + utilidad`. Cada movimiento tiene asiento contrapartida en al menos una de las tres dimensiones (Física-Economía-Salud) o es decoración. |
| **Sistema invariant** | `implementado ∧ apagado ∧ activable ∧ observable ∧ reversible ∧ depurable`. Aplica a todo lo no-nuclear. |
| **Fail-closed** | Cualquier fallo en cadena auth → denegar. Nunca default-allow. Gates D2-D5 cerrados sin bypass conocido. |
| **Forensic-honesty** | Si la evidencia no permite afirmar X, NO se afirma X. Mejor warning explícito que falso positivo. |
| **Soberanía local** | Cada módulo es fuente de verdad sobre su propio dominio. El scheduler coordina, no sustituye. |
| **Observador puro** | Source con `is_observer=True ∧ state_delta=={} ∧ side_effects==[]`. Hoy ningún tick C1 califica (kronos parece pero muta). Horizonte, no logro. |
| **Manifiesto §C2.X** | Los 5 NO del scheduler (no autoridad temporal/semántica/causal absoluta/fuente de verdad/árbitro ontológico) + test de no-deriva. Bloquea deriva a kernel-dios. |
| **6 capas transversales C2.Y** | Meta-invariantes, causalidad parcial explícita, semántica de transición, policy layer, failure topology, economía computacional. Cada sub-paso C2 declara cobertura o ausencia justificada. |
| **STELE** | Esta estela. STELE-Φ-001. Memoria conceptual entre sesiones. |
| **Génesis (Φ-GEN-001)** | Dirección arquitectónica BORRADOR: IA como operador dentro del sistema, no como el sistema. Arquitectura híbrida simbólica+estadística. Sin código hasta cerrar spec. En `docs/GENESIS_SPEC.md`. |
| **HoloNode / Mn3m051n3** | Unidad de memoria holográfica ESTRUCTURADA propuesta (id/content/summary/radical_signature/kaprekar_regime/pivot/confidence/links/falsadores). NO confundir con `HolographicMapper` (holomemory.py = texto→esfera vibracional, concepto distinto). |
| **Clasificación conceptual** | Rejilla anti-deriva: toda idea nueva es axioma / operador / implementación / interpretación antes de construir. P_T/P_R/P_K son operadores; kaprekar.py es implementación; "NOT CRYPTOGRAPHICALLY SECURE" es axioma. |
| **Superficie de observabilidad** | "La información no está oculta; está condicionada por su observabilidad." Eje conceptual ≠ cripto. Seguridad como propiedad verificable, nunca irrompibilidad presumida (Regla #0). |

---

## §8. Apéndice — Jerarquía documental con esta estela

```
META_CONTRACT_v0.md            ← axiomas (10 cláusulas filosóficas, no se modifica)
        │
        ├── STELE_MEMORY.md            ← ESTA ESTELA — memoria conceptual entre sesiones
        │
        ├── AETH3R_META_CONTRACT_v0.md ← puente legacy ↔ viva (4 capas, 7 secciones)
        │       │
        │       ├── AETH3R_v7.2_RECONCILED.md  ← reconciliación v7.2+ ZEN-DANSHARI
        │       │
        │       └── ONTOLOGIA_SISTEMAGPT.md    ← histórico SistemaGPT v2.0 (NO spec)
        │
        ├── metakernel_spec.md v8.0    ← spec mínima operativa
        │       ├── UNIFIED_TICK_SPEC.md (C0+C1+C2 vivo)
        │       └── COMPRESSION_AUDIT.md (Fase A inventario)
        │
        └── replit.md                  ← gotchas técnicos + workflows + tabla de adapters
```

**Diferencia clave entre `STELE_MEMORY.md` y `replit.md`:**

| `replit.md` | `STELE_MEMORY.md` |
|---|---|
| Estructural | Conceptual |
| "qué archivo hace qué" | "por qué existe ese archivo" |
| Gotchas técnicos | Invariantes filosóficos |
| Cambia con cada sub-paso | Cambia con cada salto de abstracción |
| Para no romper código | Para no romper la idea |
| Lectura 2 min al arrancar | Lectura 5-10 min al arrancar |

---

## §9. Bitácora de revisiones

| Fecha | Autor | Cambio | Razón |
|-------|-------|--------|-------|
| 2026-05-07 | agente, validado por usuario | Creación de la estela. §2 (Marco externo) queda STUB esperando texto del usuario sobre Divisas. | Punto crítico de la arquitectura: lo que viene es complejo y necesita preservar la idea abstracta entre sesiones. Los gotchas técnicos no bastaban. |
| 2026-05-08 | agente, autorizado por usuario | §2 inyectado: marco monetario externo (Fed/ECB/BIS/IMF/BoE + BRICS + tokenized money + transition semantics). 5 capas externas mapeadas a contraparte interna, 6 primitivas de transition_semantics, divisas externas reconocidas con recomendación BRICS, oficinas de patentes a extender, diseño de `end_of_universal_info_vault`, 7 gaps R0-R3 registrados. Creado `docs/TRANSFORMATIVE_EVIDENCE_ECONOMY.md` (TEE-Φ-001) con eje trinitario Físico:Económico:Médico, definición de `health_metric`, esquema `transformation_evidence`, roadmap C2.2 expandido. Estructura `monetary_corpus/` creada (esqueleto, sin PDFs). | Usuario inyectó CorpusVerbatose con tres bloques: (1) corpus monetario de 23 fuentes priorizadas, (2) preguntas sobre BRICS y `end_of_universal_info_vault`, (3) marco HEALTH-MEDICINE AXIS + TRANSFORMATIVE EVIDENCE ECONOMY. Decisiones operacionales registradas como pendientes (BRICS / oficinas / vault) — implementación NO iniciada por orden explícita. |
| 2026-05-08 (decisiones C2.2) | usuario, registrado por agente | Decisiones inyectadas para abrir C2.2: (1) BRICS FX → CNY/RUB/INR/ZAR con `simulation_mode=True` + disclaimer; (2) CBDCs como `digital_currency_reference` separada (e-CNY, digital ruble, digital rupee, **Drex**); (3) Oficinas BRICS → CNIPA/Rospatent/IP India/INPI/CIPC + KIPO como `asia_pacific_strategic`; taxonomía obligatoria de 3 tipos (`real_patent_office` / `defensive_publication_registry` / `virtual_vault_registry`); (4) Stablecoins algorítmicas excluidas, solo permitidas como `historical_risk_case`; (5) Vault schema decidido (8 estados, 14 campos), módulo NO implementado en C2.2; (6) C2.2 con 6 sub-pasos C2.2.0-C2.2.5 + C2.2.X forex + C2.2.Y vault schema; convención experimental `state_delta["__measurement_structured__"]` en lugar de tocar Protocol; health vector 7 componentes; mapping fiat/crypto/defi 8 dimensiones; (7) Regla rectora absoluta: *"C2.2 no decide valor, crea lenguaje común para expresar valor observable"*. Spec congelada en `docs/C2_2_SPEC.md` (C2.2-Φ-001). | Usuario decidió todo el bloque pendiente; pivota mi propuesta de añadir `measurement_structured` al Protocol hacia convención experimental sobre `state_delta` (más conservador, paralelo a patrón ya canonizado §C2.X #6 para `__branch_events__`). Implementación bloqueada hasta que la spec sea revisada. |
| 2026-05-08 (C2.2.1 cerrado) | agente, autorizado por usuario | Primer código de C2.2: `aeth3r_core/tick/measurement.py` puro (29 claves canónicas en 6 grupos + 4 helpers + `HEALTH_VECTOR_KEYS` 7 componentes). 22 tests verdes en `tests/test_tick_measurement_catalog.py`. Cero cambios en Protocol/adapters/registry/validator. `health_metric` escalar único explícitamente prohibido (anti-Goodhart C2.2.3). | Usuario autorizó abrir C2.2 código en orden: C2.2.1 → C2.2.5 → C2.2.3 → C2.2.2 → C2.2.4 → C2.2.X → C2.2.Y. C2.2.1 es la base referencial: sin catálogo, los siguientes sub-pasos no tienen vocabulario común. |
| 2026-05-08 (C2.2.Y hardening + cierre formal C2.2) | agente, code review architect | 2 hardenings post-PASS aplicados a vault.py: (1) **Deep copy mutation-safe**: `vault_entry_to_dict()` originalmente sobreescribía 3 campos Mapping con `dict(...)` shallow después de `asdict()` (que ya hacía deep copy), reintroduciendo aliasing en sub-dicts. Bug invisible al test inicial `test_to_dict_independent_of_source` (solo mutaba claves de nivel raíz); el test reforzado `test_to_dict_deep_copy_nested_mutation_safe` (mutación a `d["metadata"]["nested"]["inner"].append(99)`) lo expuso. Fix: construcción manual del dict campo a campo + `copy.deepcopy(dict(...))` para los 3 campos Mapping. Bonus: ahora soporta `MappingProxyType` en construcción del entry (asdict revienta en Mapping no-dict). +3 tests. (2) **Test de paridad JSON-like helper**: vault duplica `_is_json_like` localmente (en lugar de lazy-import de measurement_structured) para preservar a vault como módulo HOJA. Riesgo: drift semántico. Mitigación: `TestJsonLikeHelperParity` con paridad sobre 14 casos JSON bien formados + 2 divergencias CONSCIENTES documentadas: (a) vault rechaza NaN/inf por RFC 8259 estricto, ms los acepta; (b) vault acepta tuples como serializables compatible con json.dumps, ms solo list. Plus tests de rechazo de sets, cycle detection y depth limit 16 idénticos a ms. +5 tests. Total 68 tests vault. Suite global 937/937 OK + 1 skipped (era 869, +68). | Lección general canonizada: tests de mutation-safety deben mutar al menos 2 niveles de profundidad para validar deep copy real; mutar solo nivel raíz es falso negativo. Sobre divergencias paridad: NO unificar los helpers automáticamente — measurement_structured permite NaN/inf históricamente para no romper adapters de salud que pueden emitir indeterminación; vault es nuevo y debe ser RFC 8259 estricto. La divergencia es decisión de diseño, no bug. Patrón canonizado para módulos hoja con helpers duplicados: (i) helper local con docstring que justifique duplicación, (ii) test de paridad sobre casos comunes, (iii) tests de divergencia explícitos como contrato. **Con esto C2.2 queda formalmente cerrado en código.** Próxima fase: C2.3 (scheduler real con Meta-invariantes + Failure topology + Economía computacional). Compactación de `replit.md` ofrecida al usuario; pendiente autorización. |
| 2026-05-08 (C2.2.Y cerrado, C2.2 completo) | agente, autorizado por usuario | Séptimo y último código de C2.2: `aeth3r_core/tick/vault.py` puro (solo `__future__/dataclasses/math/re/typing`; **NO** DB/endpoints/QuantumMarket/patent registration/hashing files/filesystem/red/pricing/token). Esquema `end_of_universal_info_vault` con 8 estados canónicos (`VAULT_STATUSES`: OPEN/OPEN_LICENSED/DEFENSIVE_PUBLICATION/PUBLIC_DOMAIN/PATENT_PENDING/PATENT_GRANTED/RESTRICTED/DEPRECATED) y 5 tipos canónicos (`VAULT_REGISTRY_TYPES`: real_patent_office/defensive_publication_registry/virtual_vault_registry/open_license_registry/research_archive). `OPEN_STATUSES` y `TERMINAL_PUBLIC_STATUSES` como frozensets derivados (anti-deriva). `_HASH_PATTERN = sha256:<hex64> | blake2b:<hex32-128>`. `VaultEntry` frozen con 19 campos incluyendo 3 linkages opcionales (quantum_market/patent_office/defensive_publication_url) y eje trinitario (evidence_quality + health_metric_delta + physical_cost_reference + economic_value_delta). `VaultValidationReport` frozen. `validate_vault_entry()` aplica 13 reglas: hash regex, status canónico, registry canónico, coherencia status↔public_access (terminal/open=error por decisión usuario), OPEN_LICENSED→license_tag, DEFENSIVE_PUBLICATION→URL, real_patent_office→linked_patent_office, evidence_quality finito en [0,1], health_metric_delta parcial OK con prefix `health_*`, physical_cost_reference exige ≥1 clave `physical_cost_*`, economic_value_delta finito (negativo/cero OK), timestamps strings no vacíos, metadata dict JSON-like (helper local con cycle detection + depth 16, NO lazy-import de measurement_structured para preservar vault como módulo hoja). Warning aux: DEPRECATED + public_access=True. Helpers: `is_open_status`, `is_terminal_public_status`, `vault_entry_to_dict` (deep-copy Mappings), `vault_entry_from_dict` (estricto, raise on missing/extra/non-Mapping). 60 tests verdes en `tests/test_tick_vault.py` (16 secciones). Suite global 929/929 OK + 1 skipped (era 869, +60). Cero cambios en Protocol/adapters/registry/validator/forex/value_mapping/measurement catalog/endpoints. **C2.2 código completo: 7 sub-pasos (C2.2.1/.2/.3/.4/.5/.X/.Y) cerrados.** | Decisión clave: helper JSON-like local en vault.py vs lazy-import de measurement_structured. Elegimos local porque vault debe ser módulo HOJA (sin dependencia direccional vault → measurement_structured). Coste: ~30 LOC duplicadas con cycle detection y depth limit. Beneficio: vault valida sin tocar nunca measurement_structured; futura refactorización de measurement_structured no rompe vault. Patrón canonizado: módulos hoja del kernel (vault, futuros adapters de policy/scheduler) usan helpers locales en vez de cross-module lazy imports cuando el predicado es estable y simple. Otra decisión: economic_value_delta admite negativos (un asset puede tener valor económico negativo: costo de mantenimiento sin retorno). El vault NO juzga signo, solo registra. La decisión OPEN/OPEN_LICENSED + public_access=False = ERROR (no warning) refleja la postura del usuario: si declarás OPEN/OPEN_LICENSED no tiene sentido bloquear acceso público; es contradicción semántica. RESTRICTED/PATENT_PENDING/PATENT_GRANTED/DEPRECATED quedan libres porque ahí sí tiene sentido restringir. **C2.2 está completo a nivel código.** Próxima fase mayor: C2.3 (scheduler real con Meta-invariantes + Failure topology + Economía computacional). Antes, posible compactación de `replit.md` (autorización pendiente del usuario). |
| 2026-05-08 (C2.2.X hardening) | agente, code review architect | 3 hardenings post-PASS aplicados a forex.py: (1) `MONETARY_POLES = frozenset({"western_reserve","brics_core","asia_pacific_strategic"})` vocabulario cerrado anti-Goodhart con tests de schema (`_CURRENCY_METADATA` keys==SUPPORTED, rates keys==SUPPORTED, monetary_pole en vocab cerrado, MONETARY_POLES inmutable como frozenset); (2) Guard defensivo `sys.modules.get(__name__)` con fallback False en `convert()` → corrupción de namespace degrada a `simulation_mode_disabled` tipificado en vez de KeyError; (3) Tests de robustez numérica (1e15 no overflow, 1e-15 finito y >=0, par patológico RUB↔GBP reversible en 3 magnitudes 1e-9/1.0/1e9). +8 tests (4+1+3) en 3 clases nuevas: `TestMetadataSchemaInvariants`, `TestSimulationModeGuardDefensive`, `TestNumericalBoundaryRobustness`. Total 57/57 forex + 869/869 suite global. | Architect dictaminó PASS pero sugirió 3 hardenings de alto impacto antes de abrir C2.2.Y (vault schema). Aplicados todos: el vocab cerrado MONETARY_POLES previene deriva semántica futura cuando el vault clasifique value_anchor por polo monetario; el guard defensivo blinda contra escenarios anómalos de namespace destruido (improbable pero tipificado); los tests de frontera numérica documentan que reversibilidad y finitud se preservan en magnitudes extremas, dato útil para que el vault elija precisión interna apropiada. Patrón canonizado para C2.2.Y+: cualquier dimensión clasificatoria nueva debe nacer con `frozenset` inmutable + test de membresía. |
| 2026-05-08 (C2.2.X cerrado) | agente, autorizado por usuario | Sexto código de C2.2: `aeth3r_core/tick/forex.py` puro (solo `__future__/math/dataclasses/typing/sys`; **NO** `requests/urllib/httpx/aiohttp/pandas/yfinance`). Tabla simbólica de 9 divisas en orden estable (USD/EUR + BRICS CNY/RUB/INR/ZAR/BRL + JPY/GBP). `SIMULATION_MODE = True` hard-coded con identity check (`sim_mode is not True` → `simulation_mode_disabled`); cualquier intento de bajarlo a `False`/`1`/truthy desde fuera bloquea `convert()`. Disclaimer obligatorio `"NO REAL — SIMULATION ONLY"` en cada `ForexConversion` frozen. Tasas simbólicas con USD=1.0 numéraire; reversibilidad A→B→A garantizada para los 81 pares dentro de `1e-9`. Metadata por divisa: code/name/jurisdiction/monetary_pole (`western_reserve`/`brics_core`/`asia_pacific_strategic`)/is_brics/is_simulated. CBDCs (e-CNY/digital_ruble/digital_rupee/Drex) en `DIGITAL_CURRENCY_REFERENCES` SEPARADAS del spot; `convertible_in_forex_table=False`; `convert()` las rechaza como `currency_not_supported`. Errores como `ValueError` con prefijos canónicos. Helpers: supported_currencies / is_supported_currency / currency_metadata (copia) / digital_currency_references (copia profunda) / convert. 49 tests en `tests/test_tick_forex.py` (10 secciones). Suite global 861/861 OK + 1 skipped. Cero cambios en Protocol/adapters/registry/validator/measurement catalog/value_mapping/vault/endpoints. **Bug corregido durante implementación**: test de hygiene `del sys.modules[forex]` + re-import creaba nueva instancia que divergía de `forex_mod` local; `convert()` leyendo `sys.modules[__name__]` veía la nueva con SIMULATION_MODE=True aunque otros tests mutaran la vieja. Fix: `try/finally` restaura el módulo original. Documentado en spec como lección general. | Decisiones del usuario aplicadas literalmente: (1) 9 divisas exactas; (2) SIMULATION_MODE hard-coded; (3) NO APIs reales; (4) tabla simbólica arbitraria pero consistente; (5) CBDCs separadas y NO convertibles; (6) 6 campos de metadata por divisa; (7) errores tipados con prefijo, no jerarquía nueva. La regla rectora "C2.2 no decide valor, crea lenguaje común para expresar valor observable" se cumple: forex.py NO afirma equivalencias reales, solo proporciona sustrato simbólico para reversibilidad y metadata. El monetary_pole es taxonomía simbólica (no FMI/BIS oficial); is_brics es membresía documental, no juicio. CBDCs separadas evitan que alguien las trate como spot fiat por accidente. Bug del sys.modules es lección reusable para futuros módulos con SIMULATION/FEATURE flags mutables. |
| 2026-05-08 (C2.2.4 cerrado) | agente, autorizado por usuario | Quinto código de C2.2: `aeth3r_core/tick/value_mapping.py` puro (solo `__future__/dataclasses/typing`; NO importa measurement/health/structured). 8 dimensiones canónicas (`settlement_finality / reversibility / collateralization / counterparty_risk / liquidity_model / permissioning / policy_constraint / auditability`) con vocabularios cerrados (5-7 valores cada uno, `unknown` presente en todos). `ValueMapping` + `ValueMappingReport` frozen. Helpers: `validate_value_mapping` (errors estructurales, sin warnings semánticos), `is_valid_value_mapping`, `unknown_value_mapping_dimensions`, `invalid_value_mapping_values`, `to_structured_value_mapping`, `from_structured_value_mapping` (estricto). Integración: 4ª subkey `value_mapping` añadida a `STRUCTURED_SUBKEYS` en `measurement_structured.py`; `_validate_value_mapping_subkey` delega vía **lazy import** preservando dirección (value_mapping NO importa structured); errors/warnings prefijados `structured_value_mapping:`. NO hardcodea catálogo monetario (USD/BTC/USDC solo en fixtures de test); test forense bloquea binding top-level. Anti-Goodhart preservado: `algorithmic` collateralization, `opaque` auditability, `uncollateralized`+`systemic` counterparty_risk son clasificaciones válidas sin warning. NO incluye `privacy_model/programmability/bridge_dependency/regulatory_status` (quedan para C2.4+/C2.Y). 47 tests en `tests/test_tick_value_mapping.py` (45 funcionales + 2 hardening por architect review: `sorted()` sobre claves mixtas str+int lanzaba TypeError, fix filtra a strings antes de ordenar) + 5 tests integración en `test_tick_measurement_structured.py`. Suite global 812/812 OK. Cero cambios en Protocol/adapters/registry/measurement catalog/health/forex/vault. | Decisiones del usuario aplicadas literalmente: (1) 8 dimensiones EXACTAS sin las 4 extendidas; (2) 4ª subkey separada (NO dentro de transformation_evidence) porque value_mapping es clasificación del tipo de valor, no evidencia de transición concreta; (3) NO catálogo hardcoded; (4) `unknown` honesto sin warning; (5) `algorithmic`/`opaque` como clasificaciones, NO juicio. Lección clave: la regla rectora "C2.2 no decide valor, crea lenguaje común para expresar valor observable" se aplica también a value_mapping — describe categorías, NO recomienda. El juicio de riesgo (algorithmic stablecoins históricamente colapsadas, opaque auditability sospechosa) vive en otra capa (vault/policy/futuras). Lazy import + dirección estricta de dependencia (value_mapping puro, structured importa value_mapping) reduce superficie a futuras extensiones. |
| 2026-05-08 (C2.2.2 cerrado) | agente, autorizado por usuario | Cuarto código de C2.2: `aeth3r_core/tick/measurement_structured.py` puro (módulo nuevo). Convención experimental sobre `state_delta["__measurement_structured__"]` con 3 subkeys: `health_metric` (delega a `validate_health_vector(strict=False)`, errors/warnings con prefijo `structured_health:`), `transformation_evidence` (dict no vacío, keys string, valores JSON-like recursivo profundidad 6), `transition_semantics` (dict con keys conocidas opcionales: finality/reversibility/permissioning/settlement_layer/policy_constraint/auditability; otras → warning). Helpers: `extract_structured`, `embed_structured` (puro, rechaza subkeys desconocidas, merge+overwrite en colisión), `validate_structured`. `StructuredMeasurementReport` frozen. Subkey desconocida top-level → ERROR (decisión usuario). Validator `_check_measurement_structured` REEMPLAZADO para delegar 100% (lazy import); labels reutilizados para no romper los 26 tests legacy de C2.2.5. UN test legacy actualizado (`test_valid_structured_dict_passes` usaba `economic_value` como subkey, ya no válida). NO toca Protocol (paralelo a `__branch_events__` §C2.X #6). 51 tests verdes en `tests/test_tick_measurement_structured.py` (47 funcionales + 4 hardening JSON-like por code review: cycle detection real con `_seen: set[id]` + profundidad max subida de 6 a 16). | Decisiones del usuario aplicadas literalmente: (1) subkeys limitadas a las 3 que no caben bien en escalares; (2) `health_metric` delega al health validator para no duplicar anti-Goodhart; (3) `transformation_evidence` schema libre con forma mínima; (4) `transition_semantics` keys conocidas opcionales (la preferencia "error" aplicaba SOLO a subkeys top-level, no a sub-claves de transition_semantics); (5) NO modificar Protocol. Lección: integrar el validator delegando vs duplicando preserva un único punto de verdad por dominio. Lazy import en validator.py previene futuros ciclos si measurement_structured añade helpers cross-module. |
| 2026-05-08 (C2.2.3 cerrado) | agente, autorizado por usuario | Tercer código de C2.2: `aeth3r_core/tick/health.py` puro (módulo nuevo). `HealthVector` frozen dataclass con 7 componentes en `[0,1]` (stability/resilience/recovery/stress/damage_reduction/functional_improvement/maintenance_cost); `LOAD_COMPONENTS = {stress, maintenance_cost}` documentados como carga (alto = MALO, NO invertidos); round-trip exacto con prefijo canónico `health_*`. `validate_health_vector(strict=False/True)` con `HealthVectorValidationReport` frozen. Anti-Goodhart estructural: `FORBIDDEN_AGGREGATION_HELPERS` (8 nombres) + tests que rompen si alguien añade `health_score`/`overall_health`/etc. NO `merge` (semántica diferida a C2.4+). NO integración con validator (queda para C2.9). 49 tests verdes en `tests/test_tick_health_vector.py` (42 funcionales + 7 hardening surgidos del code review architect: `math.isfinite()` rechaza NaN/+inf/-inf antes del check de rango; sin esto `nan < 0 or nan > 1` evalúa `False` por IEEE 754 y un NaN burlaba la garantía `[0,1]` silenciosamente). Cero cambios en Protocol/adapters/registry/validator/measurement catalog. | Decisiones del agente con criterio conservador (autorizadas implícitamente al abrir el sub-paso): (1) NO implementar `merge` — la semántica de composición de salud (promedio vs min vs peor componente) requiere decisión arquitectónica que afecta semántica de transición C2.X #3, mejor diferir; (2) Todos los componentes en `[0,1]` para C2.2.3 — escalas distintas a C2.4+; (3) `bool` rechazado explícitamente (sería aceptado por `numbers.Real` por subtipado, pero salud sistémica nunca es binaria); (4) NO integración con `__measurement_structured__` — eso es C2.2.2. Lección: el constraint anti-Goodhart se hace cumplir mejor estructuralmente (lista de nombres prohibidos + tests) que documentalmente. |
| 2026-05-08 (C2.2.5 cerrado) | agente, autorizado por usuario | Segundo código de C2.2: validator extendido con `_check_measurement_canon` + `_check_measurement_structured` que consumen directamente el catálogo C2.2.1 (sin duplicar lógica). Una sola regla dura (`forbidden_scalar_health_metric` = ERROR por anti-Goodhart); resto son warnings tolerantes con adapters C1 (gate C2.9 para endurecer). 26 tests en `tests/test_tick_validator_measurement.py` (24 funcionales + 2 hardening surgidos del code review architect: validator no debe crashear con claves no-string; filtra a `str_keys` antes de invocar helpers del catálogo). Wallet/Kronos/TrinityFuga (con `__branch_events__`) siguen validando sin errors. Cero cambios en Protocol/adapters/registry/measurement catalog. | Lección: las suposiciones sobre paths (`core.fractal_wallet` vs `aeth3r_core.fractal_wallet`) y firmas de constructores sin verificar costaron 3 fallos iniciales — el patrón `tests/test_tick_validator.py` líneas 636-690 era la fuente de verdad. Forensic-honesty: validator preserva soberanía local de adapters; tolerancia escalonada (warning hoy → error en C2.9). |
| 2026-05-08 (hardening post-architect) ⚠️ **SUPERADO en parte por C2.2-Φ-001** | agente | Tres correcciones de forensic-honesty tras code review: (a) §2.6 pasa de "YA existe correspondencia operativa" a "analogías operacionales auditables, NO equivalencia demostrada"; gaps R0-R3 reformulados como "donde la analogía no es integración real". (b) ~~TEE §4.3 corrige incompatibilidad con Protocol C1 mediante nuevo campo `measurement_structured` opcional añadido al dataclass~~ → **superado por entrada siguiente "decisiones C2.2": el usuario pivota a convención experimental sobre `state_delta["__measurement_structured__"]`, sin tocar Protocol en absoluto. La hardening (a)+(c) se mantiene; la (b) queda como propuesta histórica descartada.** (c) TEE §10.2 vs §11 contradicción "opcional vs obligatorio" de `transformation_evidence` resuelta a regla única: opcional pero estructurada cuando se declara; `physical_cost_*` es lo único obligatorio por adapter. | Code review architect: FAIL parcial por contradicción técnica con C1 + sobre-afirmación de correspondencia + inconsistencia normativa interna. Vault y disclaimer médico aprobados sin cambios. |
| 2026-05-09 (anclaje ontológico BR-3) | usuario, registrado por agente | Usuario inyecta dos afirmaciones que cierran ambigüedad sobre BR-3: *"BR-3 is not replacement for binary. BR-3 is conditional semantic encoding."* Aplicado como anclaje en `docs/C2_3_SPEC.md` §12.1 fila BR-3 + esta bitácora. Sin más cambios solicitados ("Por lo pronto haz sólo"). | Implicación ontológica clave: BR-3 NO es ternario porque "binario es insuficiente con un bit más". BR-3 expresa **estados condicionales semánticos** donde el binario COLAPSARÍA matiz por su naturaleza booleana. Aplicación inmediata al spec: `cycle_polarity` (CAOS/VECTOR/ORDEN) NO debe leerse como "bool con valor neutro intermedio" — eso sería binario disfrazado. La distinción es: binario = decisión, ternario CVO = condición observable bajo polaridad ontológica. Este anclaje bloquea futuras reformulaciones que traten `{-1,0,+1}` como `{false, undefined, true}` (esa lectura es deriva semántica). Patrón canonizado: cuando un usuario inyecta una distinción ontológica con verbo copulativo ("X is Y / X is not Y"), tiene rango STELE inmediato y debe propagarse a TODOS los puntos del spec donde el concepto aparece. Posible siguiente paso (NO ejecutado por orden explícita): extender el anclaje a replit.md Architecture decisions sección Triadic Flow Architecture. |
| 2026-05-09 (directiva alcance C2.3 + §12) | usuario, registrado por agente, validado por architect | Usuario inyecta directiva críptica de alcance: *"NO implementar todavía: BR-φ completa, reinterpretación dimensional, semántica ontológica, ni RCA expandido. Sí implementar: BR-3 exacta, benchmarks, costes de transición, operadores ternarios, scheduling mínimo, fragmentación k-de-n."* Architect dictamina **PARCIALMENTE COHERENTE**: la directiva acelera utilidad pero requiere segmentación estricta o corrompe el manifiesto §1. Aplicado al spec como **§12 Directiva de alcance del usuario** con 4 sub-secciones: §12.1 mapeo SÍ/NO formal (10 items con sub-paso destino y justificación), §12.2 sub-pasos derivados (C2.3.0→C2.3.4 secuenciales con alcance acotado por sub-paso), §12.3 riesgos del architect (1 CRITICAL: scheduling mínimo ≠ ignorar dependencias; 1 HIGH: benchmarks como control = deriva; 1 MEDIUM: divergencia ternaria `(0,1,2)` `ternary_core.py` vs `(-1,0,+1)` `base_radikal.py`; 1 LOW: Shamir per-tick inviable, fragmentar solo al cierre), §12.4 reglas de no-deriva con tests forenses (5 reglas con grep/import enforcement). Añadidas 4 decisiones del usuario nuevas: §11.12 fragmentación k-de-n del RecoveryAnchorRef vía Shamir (existente en `base_radikal.py`); §11.13 polaridad ternaria CVO del `cycle_status` (`healthy→+1`, `degraded→0`, `collapsed→-1`) con sub-pregunta §11.13.1 sobre canonización balanceada `(-1,0,+1)`; §11.14 `uncalibrated_benchmark_score` synthetic en CostLedger (recomendación: sub-paso aparte C2.3.4 para no contaminar MVP); §11.15 dependencias declaradas obligatorias entre adapters (CRITICAL del architect: "mínimo de superficie ≠ mínimo de garantías"). Total ahora: **15 decisiones del usuario** pendientes en §11 antes de abrir C2.3.0. Cero código tocado. Suite 937/937 OK. | Apunte ontológico clave: la directiva del usuario es un acto de **disciplina anti-deriva por bajada de alcance**, no por subida. Distingue 3 capas: (a) lo que ya existe en codebase y solo hay que integrar (BR-3, operadores ternarios, Shamir → `base_radikal.py`); (b) lo que es synthetic/uncalibrated y honesto declararlo así (benchmarks); (c) lo que requiere capas posteriores (BR-φ → C2.4 causal trace; RCA expandido → C2.4.5 RecoveryManager; reinterpretación dimensional + semántica ontológica → C3+). El reuso de módulos existentes (`base_radikal.py` con Shamir y polaridad balanceada) honra el principio "tick modules como leaf nodes" del architecture decisions: el scheduler integra, NO reimplementa. Patrón canonizado: cuando una directiva del usuario menciona vocabulario ya canonizado en el repo, el agente debe BUSCAR primero (no asumir nuevo módulo). El architect detectó la divergencia ternaria entre módulos existentes — esto es deuda técnica preexistente que C2.3 NO resuelve (queda fuera de scope). Riesgo HIGH "benchmarks como control" es la versión ternaria del anti-Goodhart de health vector C2.2.3: telemetría no debe convertirse en input de decisión sin policy formal C2.4.5. La fragmentación Shamir del `RecoveryAnchorRef` es el primer caso donde el axioma fundacional "derecho a un 0 absoluto" se materializa con primitiva criptográfica concreta y no solo con prosa filosófica — paso del manifiesto al contrato. |
| 2026-05-09 (compactación replit.md + apertura C2.3 SPEC) | agente, autorizado por usuario | Dos eventos consecutivos. **(1) Compactación replit.md**: 28193→15789 bytes (-44%) sin pérdida semántica. Añadidas: tabla maestra unificada (22 filas C1.0→C2.2.Y), Documentation topology con reglas de prioridad inter-doc (STELE > replit.md, C2_2_SPEC > UNIFIED_TICK_SPEC > TEE para C2.2), Filosofía transversal (anti-Goodhart + simulation_mode + vault-no-es-oficina-legal consolidados), gotchas categorizados (5 categorías), helpers duplicados conscientemente (paridad vault/measurement_structured documentada como contrato). Architecture decisions extendidas con "tick modules como leaf nodes" canonizando el patrón vault. Suite re-verificada 937/937 OK. **(2) Apertura C2.3 SPEC**: usuario inyectó axioma fundacional *"Todo sistema capaz de interrelacionarse y escalar tiene derecho a un 0 absoluto y a poder restablecerse desde él. Somos las carpetas en las que estamos."* + instrucciones operacionales (8 tensiones obligatorias: soberanía local / causalidad parcial / tempo / economía computacional / failure topology / recovery / no-Goodhart / policy separation; RCA-Core-1 entra como Recovery Anchor experimental, NO como scheduler global, prohibición explícita de definir prioridad/policy/valor/verdad causal/motor universal). Spec creada en `docs/C2_3_SPEC.md` (C2.3-Φ-001) con 11 secciones + 2 apéndices. **Tensión añadida por agente sobre las 4 propuestas inicialmente por usuario**: 5ª tensión `Failure / degradación / interrupción` elevada como eje propio (no solo capa C2.Y #5) porque es donde colisionan las otras 4. **Decisiones congeladas a nivel spec**: scheduler NO es reloj absoluto/fuente de verdad/autoridad semántica/árbitro ontológico/banco central/policy engine total/master clock; SÍ es coordinador/mediador/registrador costes/gestor fallos/observador transiciones/preservador soberanía. Test de no-deriva con 5 preguntas (incluye "¿convierte la presencia del scheduler en irreversible?" derivada del axioma fundacional). RCA-Core-1: opt-in por adapter, sparse no continuo, reversibilidad absoluta, auditable con `recovery_anchor_id` opaco + `evidence_hash` sha256, no-borrado silencioso, no-decisión (provee punto, no decide cuándo restaurar). 8 decisiones del usuario pendientes en §11 bloquean apertura de C2.3.0 (primer código). Cero código tocado. Suite 937/937 sin cambios. Updates a UNIFIED_TICK_SPEC §C2.Z (fila C2.3) y replit.md §C2.Z (entrada Pendientes). | Apunte ontológico: el axioma fundacional del usuario tiene rango STELE (capa epistémica), NO solo replit.md. Eleva la reversibilidad de "invariante de sistema" (§3 STELE original) a "derecho estructural de todo sistema escalable". Esto reformula el Recovery Anchor de "feature opcional" a "obligación arquitectural", lo que justifica exponer `RecoveryAnchorRef` opaca desde C2.3 incluso sin implementar `recovery_anchor.py` aún. Coherencia inter-doc: la regla "C2_2_SPEC > UNIFIED_TICK_SPEC para C2.2" se replica como "C2_3_SPEC > UNIFIED_TICK_SPEC para C2.3 hasta cierre, después se promueve" (declarada en cabecera del nuevo doc). Patrón canonizado: las spec congeladas (Φ-001) tienen prioridad temporal sobre la autoridad técnica permanente, hasta que se cierran y se reabsorben. Próximo bloqueo: usuario debe responder §11 (8 decisiones) antes de cualquier código C2.3.0. |

| 2026-06-15 (directiva Génesis Φ-GEN-001) | usuario, registrado por agente | Salto de abstracción: arquitectura **Génesis = IA como operador, no como sistema**. Inyectada como §5.10 + 4 entradas de glosario. Tesis: el centro no es el modelo sino la arquitectura auditable que gobierna a los modelos (interfaces/contratos/flujos/falsadores); modelos intercambiables + "también modelo propio". Arquitectura híbrida: capa simbólica determinista + capa estadística (redes pequeñas especializadas como navegadores de memoria, no como memoria total). Memoria holográfica estructurada `HoloNode`/Mn3m051n3 (≠ `HolographicMapper` de holomemory.py, que es texto→esfera vibracional). Regla anti-deriva de rango STELE: **clasificar toda idea nueva como axioma/operador/implementación/interpretación antes de construir** ("proteger el núcleo conceptual, no escribir más código"). Eje "superficie de observabilidad" ≠ cifrado, bajo Regla #0 NOT CRYPTOGRAPHICALLY SECURE. Spec creada `docs/GENESIS_SPEC.md` (Φ-GEN-001, BORRADOR). replit.md reducido a puntero. **Dirección declarada, NO implementación — cero código tocado.** | Usuario inyectó la visión en 4 mensajes (IA-como-operador + arquitectura híbrida; memoria holográfica + HoloNode; superficie de observabilidad; clasificación conceptual + "proteger el núcleo"). Tiene rango STELE porque reescribe qué es el centro del sistema (arquitectura > modelo) y añade una rejilla de clasificación que gobierna toda decisión futura. Forensic-honesty: divergencias con sustrato existente (holomemory.py / GENESIS/model.py nano-transformer / aeth3r_genesis.py monolito) declaradas en la spec para no asumir equivalencia por colisión de nombres. |
| 2026-06-15 (Φ-GEN-001-IMPL-1) | agente, autorizado por usuario | Primer código de Génesis: **capa de integridad del HoloNode** materializada (`aeth3r_core/mn3m051n3.py`, módulo hoja). Orden explícita "pasar de BORRADOR a IMPLEMENTACIÓN". D-HOLO-1..6 aplicadas; verificación de dos niveles (bloque + continuidad); poda con `lifecycle` fuera del sello (continuidad preservada **a coste de** tamper-evidencia del ciclo de vida — declarado, no oculto). 23 falsadores por el verificador REAL; suite 1028 OK. Architect review de implementación dio FAIL inicial (sobreventa de "tombstone auditable" + verificador que lanzaba ante dicts malformados) → corregido antes del cierre. **Capa de NAVEGACIÓN sigue BORRADOR:** el módulo la acepta como datos no sellados pero NO computa `radical_signature`/`kaprekar_regime` (preservar condición de hoja). | Salto de fase declarado por el usuario: por primera vez Génesis recibe código, pero acotado a la pieza con spec cerrada. Tiene rango de bitácora STELE porque cruza el umbral spec→código de Génesis y fija el invariante honesto de la memoria holográfica: **integridad ≠ autenticidad** (sin clave, un adversario con escritura recompone la cadena — F_HOLO-2) y **verificar ≠ navegar** (un nodo íntegro puede quedar ciego sin la capa de navegación). |

---

**Document Version**: STELE-Φ-001  
**Status**: viva  
**Última revisión**: 2026-06-15  
**Próxima revisión obligatoria**: cuando llegue el texto sobre Divisas (rellenar §2)
