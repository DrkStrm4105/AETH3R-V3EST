```
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║   C2.2 — MEASUREMENT CANONICALIZATION                                        ║
║   Spec autorizada del sub-paso C2.2 del UnifiedTick                          ║
║   Barcode: C2.2-Φ-001                                                        ║
║   Estado: spec congelada, implementación NO iniciada                         ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
```

> **Pre-requisitos cumplidos:**
> - `docs/STELE_MEMORY.md §2` (marco monetario externo) ✅
> - `docs/TRANSFORMATIVE_EVIDENCE_ECONOMY.md` (eje trinitario + health_metric) ✅
> - Decisiones del usuario sobre BRICS FX / oficinas / stablecoins / vault ✅ (este documento)
>
> **Cómo encaja:** este documento es la **spec autorizada de C2.2**. Sustituye el roadmap parcial de `UNIFIED_TICK_SPEC.md §C2.Z` y de `TEE §10` para todo lo relativo a este sub-paso. Si C2_2_SPEC y otros docs entran en contradicción, manda este.
>
> **Reglas absolutas heredadas (manifiesto §C2.X):**
> - NO romper Protocol C1.
> - NO master clock, NO measurement como fuente de control.
> - Preservar forensic-honesty + soberanía local + explicitud de mutación.

---

## §0. Regla rectora

**C2.2 NO debe decidir valor. C2.2 debe crear lenguaje común para expresar valor observable.**

El sistema no dice *"esto vale X"*. El sistema dice *"esta transición produjo esta evidencia bajo estas dimensiones, expresada en esta unidad, con este nivel de auditabilidad"*. La interpretación de valor (qué importa, qué se prioriza, qué se recompensa) NO vive en measurement — vive en Policy (C2.4.5) y en consenso humano externo.

Si en cualquier sub-paso C2.2 se introduce algo que **decide** en lugar de **describir**, ese algo no entra. Test de no-deriva (manifiesto §C2.X) aplicado a C2.2:
- ¿La nueva clave fuerza un comportamiento?
- ¿La nueva clave sustituye una decisión del adapter?
- ¿La nueva clave convierte telemetría en control?
- ¿La nueva clave asume causalidad sin evidencia?

Si SÍ a cualquiera → no entra.

---

## §1. Decisiones de marco (input usuario, congeladas)

### 1.1 BRICS / FX

**Añadir a `forex_table.py` con `simulation_mode=True` y disclaimer:**

| Divisa | Banco central | Tipo |
|---|---|---|
| CNY | PBoC | fiat simulada |
| RUB | CBR | fiat simulada |
| INR | RBI | fiat simulada |
| ZAR | SARB | fiat simulada |

**Disclaimer obligatorio en `forex_table.py`:**
> *valores estáticos / simulados, no FX live, no fuente financiera operativa.*

**Añadir como `digital_currency_reference` (NO divisa líquida directa):**

| Referencia | Emisor | Estado real |
|---|---|---|
| e-CNY | PBoC | producción retail+wholesale |
| digital ruble | CBR | piloto |
| digital rupee | RBI | piloto retail+wholesale |
| Drex | BCB (Brasil) | piloto wholesale |

Estas no entran en lookup FX. Entran en una tabla separada `digital_currency_references` con metadata de estado, NO con tipo de cambio.

### 1.2 Oficinas BRICS

**Añadir como `real_patent_office`:**

| Oficina | Jurisdicción |
|---|---|
| CNIPA | China |
| Rospatent | Rusia |
| IP India (CGPDTM) | India |
| INPI | Brasil |
| CIPC | Sudáfrica |

**Mantener fuera del bloque BRICS pero relevante:**
- KIPO (South Korea) — tag `asia_pacific_strategic`, NO `brics`.

**Taxonomía obligatoria de tipos de registro (no mezclar):**

```python
class RegistryType(Enum):
    REAL_PATENT_OFFICE          = "real_patent_office"          # USPTO, EPO, CNIPA, ...
    DEFENSIVE_PUBLICATION_REGISTRY = "defensive_publication_registry"  # IP.com, journal of defensive publications, ...
    VIRTUAL_VAULT_REGISTRY      = "virtual_vault_registry"      # end_of_universal_info_vault
```

**Regla:** un mismo `patent_id` puede aparecer en más de un registro (ej: REAL_PATENT_OFFICE + VIRTUAL_VAULT_REGISTRY tras liberación), pero cada entry declara explícitamente su tipo. Los queries de L4 que cuentan "patentes vivas" filtran por `REAL_PATENT_OFFICE ∧ status=GRANTED`.

### 1.3 Stablecoins

**Excluir por defecto del catálogo operativo:**
- stablecoins algorítmicas no colateralizadas.

**Permitir solo como `historical_risk_case`:**
- ejemplo: Terra/Luna como caso de colapso estudiado, NO como modelo operativo.

**Incluir como estudio (categoría `tokenized_money_study`):**
- USDC, USDT, DAI, tokenized deposits, tokenized reserves.

Categoría va en `monetary_corpus/04_defi_tradfi_policy/stablecoins/` — NO entra en lookup FX, entra en biblioteca de referencia.

### 1.4 `end_of_universal_info_vault`

**Decisión:** el vault SE ESPECIFICA en C2.2 (schema documental + estados + campos + relaciones). El vault NO SE IMPLEMENTA en C2.2 como módulo completo — eso queda diferido a sub-paso posterior (probablemente post-C2 cierre).

**Estados mínimos (8):**

```python
class VaultState(Enum):
    OPEN                      = "open"                       # registro abierto, sin restricción declarada
    OPEN_LICENSED             = "open_licensed"              # accesible bajo licencia explícita
    DEFENSIVE_PUBLICATION     = "defensive_publication"      # publicado defensivamente, no patentado
    PUBLIC_DOMAIN             = "public_domain"              # dominio público total (sin licencia)
    PATENT_PENDING            = "patent_pending"             # solicitud presentada, no resuelta
    PATENT_GRANTED            = "patent_granted"             # patente concedida (cruza con L4)
    RESTRICTED                = "restricted"                 # acceso restringido, razón declarada
    DEPRECATED                = "deprecated"                 # entrada obsoleta, conservada por trazabilidad
```

**Transiciones permitidas (a especificar en sub-paso de implementación):**
- la transición a `PATENT_GRANTED` exige cross-check con L4 QuantumMarket por `patent_id`.
- `PUBLIC_DOMAIN` es **terminal-irreversible** (settlement finality del conocimiento liberado).
- `DEPRECATED` es soft-delete observable, NO hard-delete (compresión ≠ borrado, §3.7 STELE).

**Campos mínimos (14):**

```python
@dataclass(frozen=True)
class VaultEntry:
    asset_id: str                              # id canónico del activo
    title: str                                 # título humano-legible
    hash: str                                  # BLAKE2b del contenido para identidad por contenido
    author_source: str                         # autor / fuente
    release_mode: str                          # expiration | defensive_publication | oss_license | explicit_dedication | patent_pool | court_ruling
    license_tag: str                           # CC0 | MIT | Apache-2.0 | GPL-3.0 | public_domain | patent_left | ...
    public_access: bool                        # true ⇒ acceso público garantizado
    defensive_publication_url: Optional[str]   # link al registro de publicación defensiva si aplica
    linked_patent_office: Optional[str]        # nombre de oficina REAL_PATENT_OFFICE si cruza con L4
    linked_quantum_market_asset: Optional[str] # asset_id en L4 QuantumMarket si existe
    evidence_quality: str                      # self_attested | tested | reproduced_independently | cryptographically_signed | datakai_verified
    health_metric_delta: Dict[str, float]      # vector componente_a_componente del aporte sistémico declarado
    economic_value_delta: Dict[str, float]     # cambio de valor declarado (interno + external_anchor)
    physical_cost_reference: Dict[str, float]  # coste físico de mantener/publicar/auditar la entrada
```

**Relación con L4 QuantumMarket:** cruzados por `linked_quantum_market_asset`. NO se duplica info — se enlaza.

**Relación con Defensive Publication:** un activo puede entrar al vault directamente como `DEFENSIVE_PUBLICATION` sin pasar por patente. Esto es **camino R0 alternativo** del roadmap real-world: en lugar de invención → contrato → patente → liberación, el camino es invención → publicación defensiva → vault. Más rápido, más barato, irreversiblemente público.

**Doble contabilidad:** el vault NO sustituye L4 ni L7. Coexiste:
- L4 QuantumMarket = patentes vivas con contabilidad externa real.
- L7 IntellectualPortfolio = catálogo narrativo con tasación proyectada.
- Vault = registro de liberaciones + publicaciones defensivas + entradas a dominio público.

Los tres pueden compartir `asset_id` y se cruzan vía joins explícitos cuando se necesita view agregada.

---

## §2. Sub-pasos C2.2

### C2.2.0 — Measurement Philosophy

**Output:** documento dentro de este spec (§§0 + esta sub-sección).

**Definición canónica:**

> `measurement` es **telemetría observable** producida por un adapter al ejecutar un tick. NO es:
> - precio (no fija valor de mercado),
> - score absoluto (no impone ranking),
> - fuente de control (no dispara comportamiento),
> - decisión de Policy (no autoriza ni veta).

**Naturaleza de measurement:** descripción cuantitativa **observable, comparable y auditable** de un fenómeno medido. Su valor reside en permitir **agregación honesta** entre adapters, no en imponer interpretación.

**Tres garantías mínimas que toda clave de measurement debe cumplir:**

1. **Unidad declarada** — cada clave tiene unidad explícita (kWh, ms, count, ratio∈[0,1], score∈[0,1], ...). Sufijo en el nombre cuando ayuda (`physical_cost_kwh`, `health_stability_ratio`).
2. **Modo de medición declarado** — cada adapter documenta cómo calcula sus claves (en el docstring del adapter o en spec de su dimension).
3. **Reproducibilidad declarada** — `deterministic` ya cubre el caso binario; `measurement_reproducibility` opcional cuando hay matices (ej: depende de wall-clock vs solo ctx.now).

### C2.2.1 — Scalar canonical keys ✅ CERRADO

> **Implementación:** `aeth3r_core/tick/measurement.py` (módulo puro: no Flask, no DB, no adapters, no numpy). 29 claves canónicas en 6 grupos + 4 helpers + `HEALTH_VECTOR_KEYS` con 7 componentes. **22 tests** en `tests/test_tick_measurement_catalog.py`. Cero cambios en Protocol/adapters/registry/validator.
>
> Diferencias con la spec inicial abajo (que se mantiene como referencia conceptual):
> - **Catálogo más amplio:** la spec listaba claves "ejemplo"; la implementación cerró 29 claves agrupadas en 6 grupos (physical, economic, health, transformation, transition, network) absorbiendo las claves del catálogo inyectado por el usuario.
> - **`physical_cost_*` obligatorio NO se enforce en C2.2.1** — el catálogo solo declara la convención. El enforcement (al menos una clave `physical_cost_*` por tick) se mueve a **C2.2.5** validator integration.
> - **Helpers exportados:** `is_canonical_measurement_key`, `measurement_group`, `unknown_measurement_keys`, `has_health_vector_component`. Todos puros, ordenados deterministamente.
> - **Anti-Goodhart preservado:** `health_metric` escalar único NO está en el catálogo (test explícito); solo HEALTH_VECTOR_KEYS (7 componentes descompuestos).


**Mantener:** `TickResult.measurement: Dict[str, float]` SIN cambios al Protocol.

**Añadir convención de claves canónicas planas (sufijo de unidad/componente):**

```text
# Físico (al menos UNA clave physical_cost_* obligatoria por adapter)
physical_cost_kwh                  # energía estimada
physical_cost_compute_ms           # tiempo de cómputo en milisegundos
physical_cost_memory_bytes         # memoria pico
physical_cost_io_bytes             # I/O bytes movidos

# Económico (delta respecto al estado anterior)
economic_value_delta               # delta valor agregado en numerario interno (AIR=1.0)
economic_value_delta_air           # explícito por divisa
economic_value_delta_pulse
economic_value_delta_glow
economic_value_delta_klein
economic_value_delta_root
economic_value_delta_link
external_anchor_usd                # bajo simulation_mode=True (declarado en metadata)

# Salud sistémica (vector descompuesto en escalares)
health_stability                   # ratio∈[0,1]
health_resilience                  # ratio∈[0,1]
health_recovery                    # ratio∈[0,1]
health_stress                      # ratio∈[0,1]
health_damage_reduction            # delta∈[-1,1]
health_functional_improvement      # delta∈[-1,1]
health_maintenance_cost            # coste∈[0,∞)

# Composite scores (todos en [0,1])
transformation_score
circularity_score
auditability_score
evidence_quality
```

**Regla de obligatoriedad:**
- Al menos **UNA** clave con prefijo `physical_cost_*` por tick.
- TODO lo demás es **opcional**. Un adapter solo declara claves que aplican a su dimension.

**Regla de adición:**
- Cada adapter PUEDE añadir claves locales con prefijo de dimension (ej: `wallet_klein_spillover`, `trinity_fuga_branch_count`). El validator emite warning si una clave no cumple convención canónica NI prefijo de dimension reconocido — pero NO bloquea (forensic-honesty: declarar es mejor que ocultar).

### C2.2.2 — `measurement_structured` experimental

**Decisión del usuario:** NO tocar Protocol todavía. Usar **convención experimental** sobre `state_delta`, paralelo al patrón ya canonizado §C2.X #6 para `__branch_events__` de trinity-fuga.

**Convención:**

```python
state_delta["__measurement_structured__"] = {
    "economic_value": {
        "internal": {"AIR": 1.5, "PULSE": 0.3, ...},
        "external_anchor": {"USD": 12.5, "simulation_mode": True}
    },
    "health_delta_vector": {
        "stability": 0.92, "resilience": 0.85, ...
    },
    "transformation_evidence": {  # esquema TEE §9 si se declara
        ...
    },
    "anchor_metadata": {
        "simulation_mode": True,
        "source": "forex_table.py",
        "timestamp": "..."
    }
}
```

**Reglas:**
1. Prefijo `__` señala **campo candidato a promoción al Protocol** (igual que `__branch_events__`).
2. Default ausente — adapters existentes no lo declaran y siguen pasando.
3. Si se declara, el validator C2.2 (sub-paso C2.2.5) verifica forma básica.
4. Coherencia con escalares: si `state_delta["__measurement_structured__"]["health_delta_vector"]["stability"]=0.9`, entonces `measurement["health_stability"]=0.9` (validator emite warning si divergen).
5. **Decisión de promoción al Protocol** se difiere — solo se promueve cuando ≥2 adapters lo usan establemente y la spec de campos está firme.

**Si en el futuro se decide tocar Protocol:** la adición es aditiva y opcional:

```python
@dataclass(frozen=True)
class TickResult:
    ...
    measurement: Dict[str, float] = field(default_factory=dict)
    measurement_structured: Dict[str, Any] = field(default_factory=dict)  # NUEVO, opcional
```

Pero mientras tanto: spec primero, implementación experimental vía `state_delta`, promoción solo cuando hay evidencia de uso.

### C2.2.3 — Health metric vector

**Regla absoluta:** `health_metric` **NUNCA** es escalar único. Es vector multidimensional auditable.

**Componentes mínimos (7):**

```text
stability               # mantenimiento de invariantes bajo carga
resilience              # tolerancia a fallo parcial
recovery                # capacidad de volver a estado estable
stress                  # saturación cercana a límites
damage_reduction        # reducción activa de daño existente
functional_improvement  # capacidad nueva auditable
maintenance_cost        # coste de mantener vivo el sistema
```

**Anti-patterns bloqueados por validator:**
- `health_metric = 0.95` sin descomposición → REJECT.
- `health_*` mejorando mientras `health_damage_reduction` no se mide → WARNING (false positive sospechoso).
- Optimización de cualquier `health_*` como objetivo → no es decisión del validator pero DEBE estar bloqueada por Policy (C2.4.5) — Goodhart's Law.

**Disclaimer obligatorio en docstring del módulo y en TEE §1.3:**

> *salud sistémica, NO salud clínica. Esta métrica NO es asistencia sanitaria, NO da consejo médico, NO sustituye juicio clínico. Es métrica operacional de estabilidad/resiliencia/recuperación de un sistema computacional.*

### C2.2.4 — Fiat / Crypto / DeFi mapping

**Crear mapping** (vive en `aeth3r_core/tick/transition_semantics.py` o en doc — decisión final en sub-paso de implementación):

```text
settlement_finality      # irrevocable | reversible_window | reversible
reversibility            # full | partial | none
collateralization        # full | fractional | algorithmic | none
liquidity                # tier_1 | tier_2 | tier_3 | illiquid
identity_requirement     # kyc_full | kyc_basic | pseudonymous | anonymous
policy_constraint        # heavy_regulated | light_regulated | self_regulated | none
auditability             # public_ledger | private_audit | self_attested | opaque
permissioning            # permissioned | semi_permissioned | permissionless
```

**Uso:** cada adapter que produce `economic_value_delta` puede declarar metadata sobre QUÉ tipo de transición es (settlement_finality, etc.). Esto es **lenguaje común** para describir, no para imponer. El mismo movimiento entre wallets internas se puede describir como `(reversible, full collateralization, pseudonymous, self_regulated, public_ledger, permissioned)`. Esto facilita comparación con sistemas externos sin pretender equivalencia.

### C2.2.2 — `__measurement_structured__` convención ✅ CERRADO

> **Implementación:** `aeth3r_core/tick/measurement_structured.py` puro. Validator `_check_measurement_structured` reemplazado para delegar (lazy import). Cero cambios en Protocol/adapters/registry/measurement catalog/health module. **51 tests** (47 funcionales + 4 hardening por code review) en `tests/test_tick_measurement_structured.py`.
>
> **Constantes:**
> - `MEASUREMENT_STRUCTURED_KEY = "__measurement_structured__"` (paralelo a `__branch_events__` §C2.X #6).
> - `STRUCTURED_SUBKEYS = ("health_metric", "transformation_evidence", "transition_semantics")` — solo 3 subkeys aceptadas; cualquier otra → ERROR (decisión usuario).
> - `TRANSITION_SEMANTICS_KNOWN_KEYS = ("finality", "reversibility", "permissioning", "settlement_layer", "policy_constraint", "auditability")` — opcionales; otras → warning.
>
> **API funcional:**
> - `extract_structured(state_delta)` → `Optional[Any]`: devuelve `None` si state_delta no es Mapping o falta la clave; devuelve el valor crudo (incluso no-dict) para que validator lo detecte. NO muta.
> - `embed_structured(state_delta, **subkeys)` → `dict`: puro, devuelve nuevo dict. Rechaza subkeys desconocidas con `ValueError`. Si ya existía structured, fusiona; en colisión, sobreescribe (decisión: el caller asume responsabilidad de valor reciente).
> - `validate_structured(structured)` → `StructuredMeasurementReport` (frozen). Validación completa.
>
> **Reglas de validación:**
>
> | Caso | Severidad | Label |
> |---|---|---|
> | `structured` no dict | error | `measurement_structured_not_dict` |
> | `structured` vacío | error | `measurement_structured_empty` |
> | subkey no en `STRUCTURED_SUBKEYS` | error | `unknown_structured_subkey:<k>` |
> | subkey con clave no-string | error | `structured_subkey_not_string` |
> | `health_metric` no dict | error | `health_metric_structured_not_dict` |
> | `health_metric` con clave no-string | error | `structured_health_key_not_string` |
> | `health_metric` con componente no canónico | warning | `structured_health_unknown_component:<k>` |
> | `health_metric` con NaN/inf/escalar/etc | error | `structured_health:<delegated>` |
> | `health_metric` parcial | warning | `structured_health:incomplete_health_vector:<k>` |
> | `transformation_evidence` no dict | error | `transformation_evidence_not_dict` |
> | `transformation_evidence` vacío | error | `transformation_evidence_empty` |
> | `transformation_evidence` clave no-string | error | `transformation_evidence_key_not_string` |
> | `transformation_evidence` valor no JSON-like | error | `transformation_evidence_value_not_json_like:<k>` |
> | `transition_semantics` no dict | error | `transition_semantics_not_dict` |
> | `transition_semantics` vacío | error | `transition_semantics_empty` |
> | `transition_semantics` clave desconocida | warning | `transition_semantics_unknown_key:<k>` |
> | `transition_semantics` valor no JSON-like | error | `transition_semantics_value_not_json_like:<k>` |
>
> **JSON-like primitivos aceptados:** `str`, `int`, `float`, `bool`, `None`, `list` (recursivo), `dict` (recursivo, keys string). NO acepta `set`, `tuple`, `bytes`, custom objects. **Hardening post code-review:** detección real de ciclos vía `_seen: set[id]` (rechaza self-referential dicts/lists) + profundidad máxima subida a **16** (era 6, falsos negativos en payloads legítimos profundos). Garantiza terminación incluso en grafos cíclicos.
>
> **Decisiones aplicadas (criterio usuario):**
> - **Subkeys limitadas a 3** (no todos los grupos del catálogo). `physical/economic/network` siguen en `measurement` plano.
> - **`health_metric` delega a `validate_health_vector(strict=False)`**: NO duplica semántica; mantiene anti-Goodhart vivo. Errors/warnings prefijados con `structured_health:` para trazabilidad.
> - **`transformation_evidence` schema libre**: solo forma mínima (dict no vacío, keys string, valores JSON-like). Schema fuerte queda para C2.2.4.
> - **`transition_semantics` warning para keys desconocidas** (NO error): la spec del usuario "preferencia error" aplicaba SOLO a subkeys top-level, no a sub-claves de `transition_semantics`.
> - **Subkey desconocida top-level → ERROR**: alinea con preferencia explícita.
> - **Lazy import en validator.py**: previene ciclo potencial si `measurement_structured` añadiera helpers del validator en el futuro.
>
> **Integración con validator C2.2.5:** `_check_measurement_structured` ya no contiene lógica propia; delega 100% a `validate_structured`. Labels reutilizados exactamente para no romper los 26 tests legacy de C2.2.5. UN test legacy (`test_valid_structured_dict_passes`) fue actualizado: usaba `economic_value` como subkey (ya no válida; ahora ERROR `unknown_structured_subkey:economic_value`).

### C2.2.4 — Fiat/Crypto/DeFi Value Mapping 8-D ✅ CERRADO

> **Implementación:** `aeth3r_core/tick/value_mapping.py` puro (solo `__future__/dataclasses/typing`). Integrado como 4ª subkey en `STRUCTURED_SUBKEYS`. Cero cambios en Protocol/adapters/registry/measurement catalog/health/forex/vault. **47 tests** (45 funcionales + 2 hardening por code review) en `tests/test_tick_value_mapping.py` + 5 tests de integración en `tests/test_tick_measurement_structured.py`.
>
> **Hardening post code-review:** `unknown_value_mapping_dimensions` filtra a `isinstance(k, str)` ANTES de `sorted(...)`. Sin esto, un mapping con claves mezcladas (`{42: 'x', 'zzz_extra': 'y'}`) hacía que `sorted` lanzara `TypeError` por comparar `int` vs `str`, rompiendo el contrato de `validate_value_mapping` (debe devolver `ValueMappingReport`, no excepcionar). Las claves no-string siguen siendo reportadas como error `value_mapping_key_not_string`.
>
> **Constantes:**
> - `VALUE_MAPPING_KEY = "value_mapping"` (4ª subkey de `__measurement_structured__`).
> - `VALUE_MAPPING_DIMENSIONS = (settlement_finality, reversibility, collateralization, counterparty_risk, liquidity_model, permissioning, policy_constraint, auditability)` — 8 dimensiones, orden estable.
> - `VALUE_MAPPING_VOCABULARY`: dict de vocabularios cerrados por dimensión. **Cada vocabulario incluye `unknown`** (clasificación honesta cuando se desconoce).
>
> **Vocabularios:**
>
> | Dimensión | Valores |
> |---|---|
> | `settlement_finality` | instant / deferred / probabilistic / conditional / unknown |
> | `reversibility` | irreversible / reversible / disputable / forkable / unknown |
> | `collateralization` | central_bank_liability / commercial_bank_liability / asset_backed / crypto_native / algorithmic / uncollateralized / unknown |
> | `counterparty_risk` | none / low / medium / high / systemic / unknown |
> | `liquidity_model` | central_bank / bank_intermediated / market_based / amm_pool / orderbook / peer_to_peer / unknown |
> | `permissioning` | permissioned / permissionless / hybrid / whitelisted / unknown |
> | `policy_constraint` | aml_kyc / capital_controls / sanctions / smart_contract / protocol_rules / none / unknown |
> | `auditability` | public_ledger / permissioned_audit / regulator_only / internal_only / opaque / unknown |
>
> **API funcional:**
> - `ValueMapping` (frozen dataclass): 8 fields obligatorios + `to_dict()` ordenado canónicamente.
> - `ValueMappingReport` (frozen dataclass): `valid` + `errors` + `warnings`.
> - `validate_value_mapping(mapping)` → reporte; valida shape, dimensiones, valores.
> - `is_valid_value_mapping(mapping)` → bool predicate.
> - `unknown_value_mapping_dimensions(mapping)` → tuple ordenado de extras.
> - `invalid_value_mapping_values(mapping)` → tuple de dimensiones con valor fuera de vocabulario.
> - `to_structured_value_mapping(vm)` → dict canónico ordenado; rechaza no-`ValueMapping` con `TypeError`.
> - `from_structured_value_mapping(mapping)` → `ValueMapping` estricto; rechaza inválido con `ValueError`.
>
> **Reglas de validación:**
>
> | Caso | Severidad | Label |
> |---|---|---|
> | no Mapping | error | `value_mapping_not_dict` |
> | vacío | error | `value_mapping_empty` |
> | dimensión faltante | error | `value_mapping_missing_dimension:<d>` |
> | dimensión extra | error | `value_mapping_unknown_dimension:<d>` |
> | valor no en vocabulario | error | `value_mapping_invalid_value:<dim>=<v>` |
> | clave no string | error | `value_mapping_key_not_string` |
> | valor `unknown` | (sin warning) | clasificación honesta |
>
> **Integración con `measurement_structured`:** `_validate_value_mapping_subkey` delega 100% a `validate_value_mapping` vía **lazy import** (preserva la dirección: `value_mapping` NO importa `measurement_structured`, solo al revés). Errors/warnings prefijados con `structured_value_mapping:`.
>
> **Decisiones aplicadas (criterio usuario):**
> - **8 dimensiones cerradas**: lo mínimo necesario para comparar fiat / CBDC / stablecoin / cripto / DeFi como máquinas de transición autorizada. NO incluye `privacy_model`, `programmability`, `bridge_dependency`, `regulatory_status` (extensiones C2.4+/C2.Y).
> - **4ª subkey `value_mapping`** (NO dentro de `transformation_evidence`): `value_mapping` es clasificación estructural del tipo de valor participante, NO evidencia de transición concreta.
> - **NO catálogo monetario hardcoded**: USD/BTC/USDC solo en fixtures internos de test. Catálogo real queda para `monetary_corpus/` (espera PDFs) y C2.2.X (forex BRICS).
> - **`unknown` en cada vocabulario**: declarar "no lo sé" es honesto, no degradado. NO genera warning.
> - **Anti-Goodhart preservado**: `algorithmic` collateralization, `opaque` auditability, `uncollateralized` y `systemic` counterparty_risk son **clasificaciones válidas**, NO recomendaciones. C2.2.4 describe; vault/policy juzgan.
> - **`from_structured_value_mapping` estricto**: exige las 8 dimensiones y valores válidos, raise ValueError en caso contrario. Para validación tolerante usar `validate_value_mapping`.
> - **Lazy import en validator**: previene ciclos potenciales y mantiene la independencia direccional.

### C2.2.Y — Vault schema (end_of_universal_info_vault) ✅ CERRADO

> **Implementación:** `aeth3r_core/tick/vault.py` puro (solo `__future__/dataclasses/math/re/typing`). **60 tests** en `tests/test_tick_vault.py` (16 secciones). Cero cambios en Protocol/adapters/registry/validator/forex/value_mapping/measurement/endpoints. **Cierra C2.2 código.**
>
> **ADVERTENCIA:** El vault NO es oficina legal real. NO concede patentes. NO sustituye registros oficiales. Es registro **interno/defensivo/auditable**.
>
> **NO incluye:** DB, endpoints, QuantumMarket integration real, patent registration, hashing de archivos, filesystem, red, pricing, token. Solo esquema + validación.
>
> **Constantes canónicas:**
> - `VAULT_STATUSES` (8): `OPEN` / `OPEN_LICENSED` / `DEFENSIVE_PUBLICATION` / `PUBLIC_DOMAIN` / `PATENT_PENDING` / `PATENT_GRANTED` / `RESTRICTED` / `DEPRECATED`.
> - `VAULT_REGISTRY_TYPES` (5): `real_patent_office` / `defensive_publication_registry` / `virtual_vault_registry` / `open_license_registry` / `research_archive`.
> - `OPEN_STATUSES = frozenset({OPEN, OPEN_LICENSED, DEFENSIVE_PUBLICATION, PUBLIC_DOMAIN})` — exigen `public_access=True`.
> - `TERMINAL_PUBLIC_STATUSES = frozenset({PUBLIC_DOMAIN, DEFENSIVE_PUBLICATION})` — públicos irreversibles.
> - `_HASH_PATTERN`: `sha256:<hex64>` | `blake2b:<hex32-128>`.
>
> **Dataclasses frozen:**
> - `VaultEntry` (19 campos): asset_id / title / content_hash / release_mode / license_tag / registry_type / status / public_access / author_or_source / linked_quantum_market_asset (Optional) / linked_patent_office (Optional) / defensive_publication_url (Optional) / evidence_quality / health_metric_delta / economic_value_delta / physical_cost_reference / created_at / updated_at / metadata.
> - `VaultValidationReport`: valid / errors / warnings.
>
> **Reglas de validación (`validate_vault_entry`):**
>
> | # | Regla | Severidad | Label |
> |---|---|---|---|
> | 1 | content_hash matches regex | error | `content_hash_empty` / `content_hash_format_invalid` |
> | 2 | status in canónicos | error | `status_not_canonical` |
> | 3 | registry_type in canónicos | error | `registry_type_not_canonical` |
> | 4a | TERMINAL_PUBLIC + public_access=False | error | `public_access_required_for_terminal_status` |
> | 4b | OPEN/OPEN_LICENSED + public_access=False | error | `public_access_required_for_open_status` (decisión usuario: error, NO warning) |
> | 4c | public_access not bool | error | `public_access_not_bool` |
> | 5 | OPEN_LICENSED → license_tag non-empty | error | `license_tag_required_for_open_licensed` |
> | 6 | DEFENSIVE_PUBLICATION → URL | error | `defensive_publication_url_required` |
> | 7 | real_patent_office → linked_patent_office | error | `linked_patent_office_required_for_real_office` |
> | 8 | evidence_quality finito en [0.0, 1.0] | error | `evidence_quality_not_finite` / `evidence_quality_out_of_range` |
> | 9 | health_metric_delta dict; valores `health_*` finitos en [0.0, 1.0] | error | `health_metric_delta_not_dict` / `health_metric_delta_value_*` |
> | 10 | physical_cost_reference dict con ≥1 clave `physical_cost_*` y valores finitos | error | `physical_cost_reference_*` |
> | 11 | economic_value_delta finito (cero/negativo OK) | error | `economic_value_delta_not_finite` |
> | 12 | created_at/updated_at strings no vacíos | error | `<ts>_empty_or_not_string` |
> | 13 | metadata dict JSON-like | error | `metadata_not_dict` / `metadata_not_json_like` |
> | aux | DEPRECATED + public_access=True | warning | `deprecated_entry_still_public_access_true` |
>
> **Decisiones aplicadas (criterio usuario):**
> - 8 estados, 5 tipos exactos.
> - Hash regex: solo sha256/blake2b (formatos canónicos del proyecto). Otros hash schemes requieren extensión explícita.
> - OPEN/OPEN_LICENSED + public_access=False es **ERROR** (no warning) — decisión usuario.
> - Vector de salud parcial permitido; NO se exige vector completo (vault registra deltas, no estados absolutos).
> - physical_cost_reference exige al menos una clave `physical_cost_*` (vincula con eje Físico:Económico:Médico de TEE-Φ-001).
> - economic_value_delta acepta cero y negativos (un asset puede tener valor económico negativo: e.g., costo de mantenimiento sin retorno).
> - Helper JSON-like local (mini versión) en vez de lazy-import de `measurement_structured`. Razón: vault es módulo HOJA y debe poder validar sin haber tocado nunca measurement_structured. Coste: duplicación mínima del predicado (con cycle detection + depth 16, idénticos a measurement_structured). Beneficio: independencia direccional absoluta.
> - Helpers `is_open_status` / `is_terminal_public_status` exportan reglas para uso por callers (e.g., scheduler C2.3 podría consultarlos).
> - `vault_entry_to_dict` deep-copia los Mappings internos: mutar el dict serializado NO afecta al entry original.
> - `vault_entry_from_dict` ESTRICTO: raise `ValueError` si falta un campo o sobra uno (`vault_entry_from_dict_missing_fields:[...]` / `..._unexpected_fields:[...]` / `..._not_mapping`).
>
> **Hardening por code review architect (post-PASS, +8 tests):**
> 1. **Deep copy mutation-safe**: `vault_entry_to_dict()` originalmente usaba `asdict()` (que deep-copia dicts/list/tuple) pero LUEGO sobreescribía `health_metric_delta`/`physical_cost_reference`/`metadata` con `dict(...)` shallow → reintroducía aliasing en sub-dicts. Fix: construcción manual del dict campo a campo + `copy.deepcopy(dict(...))` para los 3 campos Mapping. Bonus: ahora soporta `MappingProxyType` en construcción del entry (asdict revienta en Mapping no-dict). +3 tests (mutación anidada en metadata/health/physical, MappingProxyType round-trip).
> 2. **Test de paridad JSON-like helper**: vault duplica `_is_json_like` localmente (en vez de lazy-import de measurement_structured) para preservar a vault como módulo HOJA. Riesgo: drift entre dos implementaciones. Mitigación: clase `TestJsonLikeHelperParity` con (a) test sobre 14 casos JSON bien formados que ambos helpers tratan idénticamente; (b) test que documenta divergencia consciente #1 (vault rechaza NaN/inf por RFC 8259 estricto, ms los acepta); (c) test que documenta divergencia consciente #2 (vault acepta tuples compatible con json.dumps, ms solo list); (d) test que verifica rechazo de sets, detección de ciclos y enforcement de depth limit 16 (idénticos a ms). +5 tests.
>
> **Bug bloqueante medio detectado y corregido (forensic note):** el override `dict(...)` shallow después de `asdict()` no era visible en el test inicial `test_to_dict_independent_of_source` porque solo mutaba claves de nivel raíz. El test reforzado `test_to_dict_deep_copy_nested_mutation_safe` (mutación a `d["metadata"]["nested"]["inner"].append(99)`) lo expuso. Lección: tests de mutation-safety deben mutar al menos 2 niveles de profundidad para validar deep copy real.
>
> **Cierra C2.2 código.** Queda C2.3 (scheduler real) como siguiente fase.

### C2.2.X — Forex BRICS+ simulación ✅ CERRADO

> **Implementación:** `aeth3r_core/tick/forex.py` puro (solo `__future__/math/dataclasses/typing/sys`; **NO** `requests/urllib/httpx/aiohttp/pandas/yfinance`). Tabla simbólica para pruebas/corpus/futuros mappings. **49 tests** en `tests/test_tick_forex.py`. Cero cambios en Protocol/adapters/registry/validator/measurement catalog/value_mapping/vault/endpoints.
>
> **ADVERTENCIA:** esto NO es FX live. NO es dato financiero operativo. NO debe usarse para decisiones reales. Las tasas son arbitrarias, internamente consistentes, simbólicas.
>
> **Constantes:**
> - `SIMULATION_MODE = True` (hard-coded; `convert()` chequea identity, no truthy).
> - `SIMULATION_DISCLAIMER = "NO REAL — SIMULATION ONLY"`.
> - `SUPPORTED_CURRENCIES = (USD, EUR, CNY, RUB, INR, ZAR, BRL, JPY, GBP)` — orden estable; USD numéraire.
> - `SYMBOLIC_RATES_TO_USD`: tasas simbólicas; USD=1.0; valores arbitrarios consistentes.
> - `DIGITAL_CURRENCY_REFERENCES`: e-CNY / digital_ruble / digital_rupee / Drex; `convertible_in_forex_table=False`.
> - `REVERSIBILITY_TOLERANCE = 1e-9`.
>
> **Metadata por divisa:** `code` / `name` / `jurisdiction` / `monetary_pole` (`western_reserve` / `brics_core` / `asia_pacific_strategic`) / `is_brics` / `is_simulated`.
>
> **API funcional:**
> - `ForexConversion` (frozen dataclass): amount / from_currency / to_currency / converted_amount / rate / simulation_mode / disclaimer.
> - `supported_currencies()` → tuple.
> - `is_supported_currency(code)` → bool (no-string → False).
> - `currency_metadata(code)` → dict copia; raise `currency_not_supported` si desconocido.
> - `digital_currency_references()` → dict copia profunda (los inner dicts también copiados).
> - `convert(amount, from_currency, to_currency)` → `ForexConversion`.
>
> **Validación de `convert()`:**
>
> | Caso | Severidad | Label |
> |---|---|---|
> | `SIMULATION_MODE is not True` | error | `simulation_mode_disabled` |
> | amount `bool` o no `(int\|float)` | error | `amount_not_numeric` |
> | amount NaN/inf | error | `amount_not_numeric` |
> | amount < 0 | error | `amount_negative` |
> | from_currency desconocida | error | `currency_not_supported:<code>` |
> | to_currency desconocida | error | `currency_not_supported:<code>` |
> | CBDC como divisa | error | `currency_not_supported:<code>` |
>
> **Reversibilidad:** `A → B → A ≈ A` dentro de `REVERSIBILITY_TOLERANCE` para los 81 pares. Conversión vía USD numéraire: `rate = from_to_usd / to_to_usd`.
>
> **Decisiones aplicadas (criterio usuario):**
> - **9 divisas exactas**: USD/EUR + BRICS (CNY/RUB/INR/ZAR/BRL) + JPY/GBP. Orden fijo.
> - **`SIMULATION_MODE` hard-coded**: bajarlo desde fuera del módulo provoca `simulation_mode_disabled` (identity check, no truthy).
> - **NO APIs reales**: prohibido vía AST audit + `sys.modules` audit.
> - **Tasas simbólicas**: NO datos de mercado; valores arbitrarios pero consistentes (no se pretende equivalencia real).
> - **CBDCs separadas**: `DIGITAL_CURRENCY_REFERENCES` con `convertible_in_forex_table=False`; `convert()` las rechaza.
> - **Cada divisa tiene 6 metadata fields** auditables.
> - **Errores como `ValueError` con prefijo** (no jerarquía de excepciones nueva): `simulation_mode_disabled` / `amount_not_numeric` / `amount_negative` / `currency_not_supported:<code>`.
> - **Disclaimer obligatorio** en cada `ForexConversion`; verificable por test.
>
> **Hardening por code review (post-PASS):**
> 1. **Vocabulario cerrado de polos monetarios**: añadida constante `MONETARY_POLES = frozenset({"western_reserve", "brics_core", "asia_pacific_strategic"})` con tests que rompen si alguien añade un polo no declarado a la metadata. Anti-Goodhart antes de C2.2.Y.
> 2. **Guard defensivo `sys.modules`**: `convert()` ahora usa `sys.modules.get(__name__)` con fallback a `False`. Si por corrupción de namespace `sys.modules[__name__]` desaparece, devuelve `simulation_mode_disabled` tipificado en vez de `KeyError`.
> 3. **Tests de robustez numérica**: 1e15 no overflow (todas las divisas), 1e-15 preserva no-negatividad, par patológico RUB↔GBP reversible en 3 magnitudes (1e-9, 1.0, 1e9). Documenta límites float antes de integrar con vault schema C2.2.Y.
>
> **Bug corregido durante implementación (forensic note):** el test de hygiene hacía `del sys.modules["aeth3r_core.tick.forex"]` y re-importaba — eso creaba una NUEVA instancia del módulo, pero `forex_mod` y `convert` importados al top del test file apuntaban a la VIEJA. Cuando otros tests mutaban `forex_mod.SIMULATION_MODE`, `convert()` (leyendo `sys.modules[__name__]`) veía la NUEVA con `SIMULATION_MODE=True`. Fix: `try/finally` restaura el módulo original a `sys.modules`. Lección: tests que mutan `sys.modules` deben restaurarlo o causarán falsos negativos en otros tests del mismo módulo.

### C2.2.3 — Health vector module ✅ CERRADO

> **Implementación:** `aeth3r_core/tick/health.py` puro. Cero cambios en Protocol/adapters/registry/validator/measurement catalog. **49 tests** en `tests/test_tick_health_vector.py` (42 funcionales + 7 hardening por code review architect: `math.isfinite()` rechaza NaN/+inf/-inf, sin esto `nan < 0 or nan > 1` evalúa `False` y burla la garantía de rango `[0,1]`).
>
> **`HealthVector` frozen dataclass** con 7 componentes en `[0.0, 1.0]`:
>
> | Atributo | Clave canónica | Semántica | Tipo |
> |---|---|---|---|
> | `stability` | `health_stability` | estabilidad observada | positivo |
> | `resilience` | `health_resilience` | absorción de perturbación | positivo |
> | `recovery` | `health_recovery` | velocidad de retorno a baseline | positivo |
> | `stress` | `health_stress` | carga sistémica acumulada | **carga (alto = MALO)** |
> | `damage_reduction` | `health_damage_reduction` | reducción de daño vs baseline | positivo |
> | `functional_improvement` | `health_functional_improvement` | mejora funcional vs baseline | positivo |
> | `maintenance_cost` | `health_maintenance_cost` | coste continuo de operación | **carga (alto = MALO)** |
>
> `LOAD_COMPONENTS = frozenset({"stress", "maintenance_cost"})` — NO se invierten ni se "normalizan a positivo". El consumidor decide cómo interpretar; este módulo solo preserva.
>
> **API funcional:**
> - `HealthVector(...)` constructor estricto (kwargs obligatorios; `__post_init__` valida rango y tipo).
> - `HealthVector.from_measurement(dict)` exige las 7 claves canónicas; rechaza `health_metric` escalar (anti-Goodhart); rechaza `bool` como componente.
> - `vector.to_measurement()` → dict con 7 claves canónicas (`health_*`).
> - `available_components(m)` / `missing_components(m)` / `is_complete_health_vector(m)` — helpers funcionales.
> - `validate_health_vector(m, strict=False)` → `HealthVectorValidationReport` (frozen). Strict=False: faltantes son warning; Strict=True: faltantes son error. SIEMPRE error: `forbidden_scalar_health_metric`, `component_not_numeric:<k>`, `component_out_of_range:<k>`. SIEMPRE warning: `non_canonical_health_component:<k>`.
>
> **Anti-Goodhart hard (constraint estructural):** `FORBIDDEN_AGGREGATION_HELPERS = ("health_score", "health_metric_scalar", "overall_health", "average_health", "mean_health", "sum_health", "aggregate_health", "compose_health_metric")`. Tests verifican que NINGUNO existe en el módulo; `HealthVector` tampoco tiene métodos `mean`/`sum`/`aggregate`/`score`/`scalar`. Si alguien intenta añadir un colapso a escalar, los tests rompen estructuralmente.
>
> **Decisiones aplicadas:**
> - **NO `merge`** entre vectores en C2.2.3: la semántica (¿promedio, mínimo, peor componente?) requiere decisión arquitectónica que afecta semántica de transición — diferida a C2.4+.
> - **Todos los componentes en `[0.0, 1.0]`** sin excepción en C2.2.3. Si futura métrica requiere escala distinta, queda para C2.4+.
> - **`from_measurement` rechaza `bool`**: salud no es booleano. `_validate_value` filtra `bool` antes de `numbers.Real` (porque `bool` es subtipo de `int`).
> - **NO integración con `__measurement_structured__` en C2.2.3**: ese sub-paso es C2.2.2. El módulo health solo construye/valida; quien decida emitir el vector dentro de `state_delta["__measurement_structured__"]["health_metric"]` es el adapter, no este módulo.
>
> **Relación con validator:** validator C2.2.5 ya prohíbe `health_metric` escalar duro y warna por componentes no canónicos. C2.2.3 NO modifica validator; ofrece la semántica del vector. Integración más profunda (ej: `validator` consumiendo `validate_health_vector` directamente) queda para C2.9 forensic pass.

### C2.2.5 — Validator integration ✅ CERRADO

> **Implementación:** `aeth3r_core/tick/validator.py` extendido con dos checks nuevos. Consume directamente `aeth3r_core.tick.measurement` (no duplica catálogo). Cero cambios en Protocol/adapters/registry. **26 tests** en `tests/test_tick_validator_measurement.py` (24 funcionales + 2 hardening por code review: claves no-string no crashean el validator).
>
> **`_check_measurement_canon` (regla escalar):**
> - `forbidden_scalar_health_metric` → **ERROR** (única regla dura del paquete; anti-Goodhart C2.2.3).
> - `non_canonical_measurement_key:<k>` → warning (claves locales de adapters C1 toleradas).
> - `non_canonical_health_component:<k>` → warning (clave `health_*` no en HEALTH_VECTOR_KEYS).
> - `missing_physical_cost_measurement` → warning (todo cómputo cuesta físicamente, pero adapters C1 no fueron diseñados con esta métrica; gate C2.9).
>
> **`_check_measurement_structured` (regla estructural):**
> - `measurement_structured_not_dict` → error.
> - `measurement_structured_empty` → error.
> - `transformation_evidence_not_dict` → error.
> - `health_metric_structured_not_dict` → error (DENTRO del structured, `health_metric` debe ser dict vectorial; distinto del error duro de la regla escalar #3).
> - `structured_health_unknown_component:<k>` → warning.
>
> **Forensic-honesty preservado:** validator NO muta input (tests explícitos de purity sobre `measurement` y `state_delta`); NO decide control; NO normaliza precios; NO usa measurement para policy. La cláusula sigue siendo doc + test, NO se promueve a constraint del Protocol en C2.2.
>
> **Regression check:** wallet/kronos/trinity-fuga (con `__branch_events__`) siguen validando sin errors tras la extensión.


**Extender `aeth3r_core/tick/validator.py`** con:

1. **Numérico plano forzado:** todos los valores de `measurement` deben ser `int | float | bool` (bool acepta como `0/1`). Si encuentra dict/list anidado → ERROR (alinea con contrato C1).
2. **Warnings por claves no canónicas:** si una clave no está en el catálogo §C2.2.1 ni tiene prefijo de dimension reconocido → WARNING `non_canonical_measurement_key:<key>`.
3. **Permitir claves locales con prefijo de dimension:** si un adapter `wallet` declara `wallet_klein_spillover`, NO es warning.
4. **Validar `__measurement_structured__` cuando esté presente:** verificar forma básica (es dict, claves esperadas son dicts, no listas profundas), pero NO exigir completitud.
5. **Coherencia escalar↔structured:** si ambos declaran lo mismo (ej: `health_stability` en `measurement` y `health_delta_vector["stability"]` en structured), deben coincidir → WARNING si divergen (no error, porque structured aún es experimental).
6. **NO convertir measurement en control:** el validator NUNCA toma decisiones operacionales basadas en valores de measurement. Solo valida forma + emite warnings de coherencia. Reglas absolutas C2 §C2.X aplican.

**Tests nuevos previstos (estimado preliminar):**
- ~15 tests sobre claves canónicas (presence, types, units).
- ~8 tests sobre `__measurement_structured__` (forma + coherencia con scalars).
- ~5 tests sobre warnings (no canónica permitida, divergencia detectada).
- Total estimado: **~28 tests nuevos**, sumando a los 58 existentes del validator.

**Criterio de no-deriva del validator:**
- Validator emite warnings → OK.
- Validator emite errors por forma → OK.
- Validator decide si una transición "vale más" → NO ENTRA.
- Validator filtra ticks por threshold de health → NO ENTRA.
- Validator agrega measurements de varios adapters → NO ENTRA (eso es trabajo de C2.3 Scheduler o de capa de observabilidad externa).

---

## §3. Cobertura de las 6 capas transversales (§C2.Y)

C2.2 declara cobertura o ausencia justificada de cada capa:

| Capa | Cobertura en C2.2 | Justificación |
|---|---|---|
| **1. Meta-invariantes** | Parcial | Validator §C2.2.5 #5 enforce coherencia scalar↔structured. Otras meta-invariantes (deterministic ∧ observer, etc.) ya cubiertas por validator C2.1. |
| **2. Causalidad parcial explícita** | Ausente justificada | Causalidad es C2.4. C2.2 no introduce `causal_confidence` ni similar — solo telemetría. |
| **3. Semántica de transición** | Parcial | Mapping §C2.2.4 introduce vocabulario (settlement_finality, reversibility, etc.) pero NO impone taxonomía obligatoria. La semántica plena (STABILIZING/DESTABILIZING/etc.) queda para C2.4. |
| **4. Policy layer** | Ausente justificada | Policy es C2.4.5. C2.2 explícitamente NO toma decisiones policy — solo describe. |
| **5. Failure topology** | Ausente justificada | Failure topology es C2.3 + C2.5. C2.2 no cambia comportamiento de fallo. |
| **6. Economía computacional** | **Plena** | `physical_cost_*` obligatorio por adapter cubre `transition_cost` + `observation_cost`. `economic_value_delta` cubre `economic_cost`. `coordination_cost` queda para C2.3 cuando exista scheduler real. |

**Deuda declarada:** `economic_baseline.json` (mencionado en §C2.Y.6) NO se genera en C2.2 — se genera tras C2.2.5 cuando los 11 adapters hayan migrado a claves canónicas. Spec de cómo se genera vive en C2.10 cierre formal.

---

## §4. Compatibilidad con Protocol C1

**Cambios al Protocol en C2.2: NINGUNO.**

- `TickResult.measurement: Dict[str, float]` permanece intacto.
- Ningún campo nuevo añadido al dataclass.
- Convención `state_delta["__measurement_structured__"]` reutiliza campo existente del Protocol con prefijo `__` (ya canonizado como patrón §C2.X #6).
- Validator extendido es aditivo — checks nuevos, ningún check anterior eliminado.

**Si tras C2.2.5 hay evidencia fuerte de uso de `__measurement_structured__` en ≥2 adapters:** considerar promoción a `measurement_structured: Dict[str, Any]` campo del Protocol en C2.6 (sub-paso de promoción genérica de campos `__*__`). Decisión NO se toma en C2.2.

---

## §5. Tests ejecutables previstos

| Categoría | Tests estimados | Cobertura |
|---|---|---|
| Claves canónicas (forma + presencia + obligatoriedad de `physical_cost_*`) | ~15 | C2.2.1 |
| `__measurement_structured__` forma | ~5 | C2.2.2 |
| Coherencia scalar↔structured | ~3 | C2.2.2 + C2.2.5 |
| Health vector (componentes presentes, vector NO escalar único) | ~5 | C2.2.3 |
| Mapping fiat/crypto/defi (vocabulario presente, valores válidos) | ~4 | C2.2.4 |
| Warnings (no canónica permitida, divergencia detectada) | ~5 | C2.2.5 |
| **Anti-Goodhart** (rechazar `health_metric` escalar, detectar self_attested + improvement claim) | ~4 | C2.2.3 + C2.2.5 |
| BRICS FX simulation_mode flag | ~3 | §1.1 |
| VaultEntry schema dataclass | ~5 | §1.4 |
| RegistryType taxonomía | ~3 | §1.2 |
| **TOTAL estimado** | **~52 tests** | C2.2 completo |

Sumando a 616 actuales → suite proyectada ~668 tests al cierre C2.2.

---

## §6. Roadmap interno C2.2

```
C2.2.0  Philosophy doc           ← este documento, §0+§2.0
C2.2.1  Catálogo claves          ← §2.1 + tests forma + obligatoriedad physical_cost_*
C2.2.2  __measurement_structured__ ← §2.2 convención experimental + tests forma
C2.2.3  Health vector            ← §2.3 + 7 componentes + anti-escalar test
C2.2.4  Fiat/crypto/defi mapping ← §2.4 vocabulario + 8 dimensiones
C2.2.5  Validator integration    ← §2.5 + ~28 tests nuevos
C2.2.X  forex_table.py           ← §1.1 BRICS + simulation_mode + digital_currency_reference table
C2.2.Y  RegistryType + VaultEntry ← §1.2 + §1.4 schema (NO módulo, solo dataclasses + tests)
```

**Orden recomendado de implementación:**
1. C2.2.1 (catálogo) — sin esto los demás no tienen referencia.
2. C2.2.5 (validator scalar enforcement) — define la base de validación.
3. C2.2.3 (health vector) — descomposición canónica.
4. C2.2.2 (`__measurement_structured__`) — convención experimental.
5. C2.2.4 (mapping) — vocabulario adicional.
6. C2.2.X (`forex_table.py`) — independiente, puede paralelizarse.
7. C2.2.Y (vault schema dataclasses) — independiente, puede paralelizarse.

**Migración de los 11 adapters existentes:** NO se obliga en C2.2. Cada adapter migra cuando convenga, validator emite warnings hasta migración. Gate de promoción a error se programa en C2.9 Forensic Integrity Pass.

---

## §7. Criterio de cierre C2.2

C2.2 se declara cerrado cuando:

- [ ] Spec C2.2 (este documento) firmada y referenciada desde `UNIFIED_TICK_SPEC.md` y `replit.md`.
- [ ] Catálogo de claves canónicas implementado en `aeth3r_core/tick/canonical_keys.py` (o equivalente).
- [ ] Validator extendido con scalar enforcement + warnings + coherencia scalar↔structured.
- [ ] Convención `__measurement_structured__` documentada en validator y testada.
- [ ] Health vector con 7 componentes + anti-escalar test.
- [ ] Mapping fiat/crypto/defi con 8 dimensiones documentado (módulo o doc — decisión del implementador).
- [ ] `forex_table.py` extendido con BRICS + `simulation_mode=True` flag global + `digital_currency_references` tabla separada.
- [ ] `RegistryType` enum + `VaultEntry` frozen dataclass implementados (módulo o doc — schema mínimo).
- [ ] ~52 tests nuevos pasando.
- [ ] Suite global pasa (~668 tests).
- [ ] Bitácora STELE actualizada.

---

## §8. Reglas absolutas C2.2 (recordatorio)

- ❌ NO romper Protocol C1.
- ❌ NO modificar `dimension` de adapters existentes.
- ❌ NO master clock, NO measurement como fuente de control.
- ❌ NO obligar migración de los 11 adapters en C2.2.
- ❌ NO crear `health_metric` escalar único.
- ❌ NO confundir vault con oficina real de patentes.
- ❌ NO entrar stablecoin algorítmica como modelo operativo.
- ✅ Preservar forensic-honesty + soberanía local + explicitud de mutación.
- ✅ Spec primero, implementación después.

---

**Document Version**: C2.2-Φ-001  
**Status**: spec congelada, implementación NO iniciada  
**Última revisión**: 2026-05-08  
**Autorizado por**: usuario (corpus de decisiones inyectado 2026-05-08)
