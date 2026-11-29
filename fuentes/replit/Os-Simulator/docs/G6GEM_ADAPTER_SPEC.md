# G6Gem → NodePacket Adapter — Spec (G6GEM-Φ-001)

**Estado:** spec congelada · código: no implementado · runtime: no vivo · indexación operativa: diferida.
**Indexación en `replit.md`:** se indexa SOLO cuando existan (1) módulo `aeth3r_core/ingress/g6gem_adapter.py`, (2) tests F1–F9, (3) al menos una ejecución passing.
**Regla de pared (proceso):** una spec congelada se cita como contrato; no se anuncia como infraestructura.
**Alcance:** traducir un sobre externo G6Gem en un `NodePacket` canónico y emitirlo al bus interno existente. Nada más.
**No deroga:** Protocol C1 del UnifiedTick, `NodePacket` frozen, Ley Anti-Burocracia.

---

## 0. Frase de pared

> El canal trae el paquete; el adaptador lo traduce; solo el bus ejecuta.

> G6Gem no ejecuta. G6Gem ingresa. NodePacket transporta. El bus decide.

El adaptador es **traductor puro**, no actor. No decide, no persiste, no ejecuta la intención.

---

## 1. Principio (por qué existe)

G6Gem es un sobre externo (llega por Gmail, Replit, VS Code u otro canal). El error a evitar —ya diagnosticado en el script suelto v1/v2— es crear un **cuarto territorio** (`storage/protocols/...`) y **duplicar la identidad** del transporte. El repo ya tiene transporte canónico: `aeth3r_core/node_packet.py`. El adaptador **traduce sin duplicar sistema**:

```
G6Gem externo → G6GemAdapter → NodePacket canónico → event_bus (server/event_bus.py) → _event_log existente
```

NO:

```
G6Gem → carpeta paralela nueva (storage/)
```

---

## 2. Contrato de entrada (G6Gem v0.1)

Sobre JSON con la forma observada en el material de referencia:

```
protocol, version, packet_type, root_id,
origin{system,node,timestamp},
intent{verb,domain,target,priority},
payload{...},
context{project,module,mode},
validation{signature_mode,checksum},
return{expected_output,log_required}
```

### 2.1 Validación (rechazo limpio, nunca excepción cruda)

El adaptador devuelve `{"ok": False, "error": "<código>"}` —no lanza— ante:

| Comprobación | Código de error |
|---|---|
| `protocol ∈ ALLOWED_PROTOCOLS = {"G6Gem"}` | `protocolo_no_permitido` |
| `version ∈ ALLOWED_VERSIONS` (decisión §7) | `version_no_permitida` |
| `root_id` presente y no vacío | `falta_root_id` |
| `intent` es `dict` (`isinstance`) | `intent_no_dict` |
| `context` es `dict` | `context_no_dict` |
| `payload` es `dict` | `payload_no_dict` |
| JSON malformado | `json_invalido` |

**Corrige v2:** v2 no validaba que `intent`/`context` fueran `dict` antes de `.get()` → `AttributeError` opaco. Aquí es rechazo tipificado.

### 2.2 Saneo defensivo

Reutiliza el `safe_name()` de v2 (`re.sub(r"[^a-zA-Z0-9_\-]", "_")[:64]`) **solo** para valores que aparezcan como claves de evento o entradas de log (p. ej. `root_id` en el `source`/tipo de evento). Ya **no** hay rutas de fichero que sanear: no se escribe a disco.

---

## 3. Mapeo G6Gem → NodePacket (campos REALES)

`NodePacket` canónico solo tiene: `layer`, `payload` (dict libre), `source_module`, `packet_id`, `timestamp_iso`, `correlation_id`. **No existen** `NodePacket.context` ni `NodePacket.metadata` (corrección al borrador). Por tanto:

| G6Gem | NodePacket | Nota |
|---|---|---|
| `root_id` | `correlation_id` | agrupa la raíz; **entra** al `packet_id` invariante |
| `intent` (dict) | `payload["intent"]` | contenido semántico; entra al id |
| `context` (dict) | `payload["context"]` | contenido semántico; entra al id |
| `payload` (dict) | `payload["content"]` | renombrado para evitar `payload["payload"]`; entra al id |
| `origin` (dict) | `payload["origin"]` | **metadata de canal; NO entra al id** |
| `validation` (dict) | `payload["validation"]` | metadata; NO entra al id |
| `version` | `payload["g6gem_version"]` | metadata; NO entra al id |
| `packet_type` | `payload["packet_type"]` | metadata (p.ej. "embajada"); NO entra al id |
| `return` | `payload["return"]` | metadata (expected_output, log_required); NO entra al id |
| — | `payload["received_at"]` | ISO-8601 UTC de recepción; NO entra al id |
| (fijo) | `source_module = "g6gem_adapter"` | honesto: quién creó el NodePacket aquí |
| `L5_API` (fijo, §7.1) | `layer` | ingreso de canal externo; cerrado por restricción técnica |
| recepción | `timestamp_iso` | por diseño del canónico ya queda fuera del id |

**Preservación lossless (regla, corrección architect):** TODO campo del sobre G6Gem se preserva dentro de `payload` — ningún campo se descarta. La única distinción es si **además** entra al cómputo de identidad (§4). `packet_type` y `return` son metadata: se preservan pero NO afectan `packet_id`. Subscribers que necesiten esos campos los encuentran en `payload`.

---

## 4. `packet_id` determinista invariante (decisión clave)

**Problema:** el `packet_id` automático del canónico (cuando se pasa vacío) hace BLAKE2b sobre `{layer, source_module, payload, correlation_id}` — es decir, **incluye `origin`** si `origin` vive en `payload`. Como `origin.system` cambia por canal ("replit" vs "gmail"), el id auto **diferiría por canal** → rompería el falsador del usuario.

**Resolución:** el adaptador **calcula el `packet_id` él mismo** y lo pasa explícito (el canónico respeta `packet_id` no vacío). La huella se computa **solo sobre el contenido invariante**:

```
packet_id = BLAKE2b-16( json.dumps(
    {"root_id": root_id,
     "intent": intent,
     "context": context,
     "content": g6gem.payload},
    sort_keys=True, separators=(",",":") ))   # JSON estricto, SIN default=str
```

Excluye: `origin`, `validation`, `version`, `packet_type`, `return`, `received_at`, `timestamp`, canal. Resultado: **mismo contenido semántico ⇒ mismo `packet_id`, venga de donde venga.**

**Serialización estricta (corrección architect):** el cómputo de identidad usa JSON canónico **sin `default=str`**. Si un campo invariante contiene un tipo no serializable a JSON, el adaptador rechaza con `{"ok": False, "error": "contenido_no_serializable"}` en vez de coercer a string (evita colisiones y no-canonicalidad por stringify). El contrato de entrada ya es JSON, así que esto solo ataja sobres malformados.

**Divergencia consciente** (patrón del proyecto, cf. `vault._is_json_like`): el adaptador NO usa el `packet_id` auto del canónico; usa identidad por subconjunto invariante. Debe documentarse como tal en el módulo y vigilarse con test (§6 F1/F4/F7). **Prohibido `uuid4`** (v2 lo usaba → id aleatorio, sin idempotencia).

**Caveat de colisión (firma del usuario):** cuantos más campos se excluyan del id, mayor el riesgo de que dos sobres semánticamente distintos colapsen al mismo `packet_id`. Por eso **F7 anti-colapso es obligatorio, no decorativo**: cada campo que se mueva a "excluidos" debe justificar que NO altera la raíz semántica. Si la lista de excluidos crece, re-auditar F7 antes de ampliarla.

---

## 5. Salida (qué hace el adaptador con el NodePacket)

Construye el `NodePacket` y lo **emite al bus existente**, envuelto en el `data` del `Event` (como manda el docstring del propio NodePacket):

```
event_bus.emit(
    event_type = <decisión §7>,          # p.ej. "ingress.g6gem"
    data = {"node_packet": np.to_dict(), "root_id": root_id},
    source = "g6gem_adapter")
```

- El **log existente** es `event_bus._event_log` (cap 500, en memoria): emitir **ya** registra. No se crea log nuevo ni se escribe a disco.
- La **ejecución de la intención** la hace —si acaso— un *subscriber* del bus, NO el adaptador. El adaptador termina en `emit`.

Retorno del adaptador (para el llamante/canal): `{"ok": True, "packet_id", "root_id", "intent", "emitted_event": <event_type>}`. **Sin `path`** (no hay fichero).

**Bus inyectable (corrección architect, patrón #9 del proyecto):** el adaptador recibe el bus por **inyección opcional** (`adapter(raw, *, bus=None)`); si `bus is None`, lazy-import del singleton `server.event_bus.event_bus`. Mantiene `aeth3r_core` como módulo hoja real (sin import top-level de `server`) y permite test con bus falso / snapshot-restore sin tocar el singleton.

---

## 6. Falsadores (futuros tests, no prosa)

| # | Invariante | Falla si |
|---|---|---|
| **F1** | Identidad invariante al canal | el mismo G6Gem semántico desde Gmail/Replit/VS Code produce distinto `packet_id` |
| **F2** | No territorio paralelo | el adaptador hace `open(...,'w')`/`makedirs`/toca `storage/` |
| **F3** | No ejecuta intención | invocar el adaptador produce efecto distinto de validar + construir + 1 `emit` |
| **F4** | `origin` preservado pero neutro | cambiar `origin` altera el `packet_id` (debe preservarse en `payload["origin"]` sin afectar id) |
| **F5** | Rechazo limpio | `intent`/`context`/`payload` no-dict lanzan excepción en vez de `{"ok": False, "error": ...}` |
| **F6** | Sin `uuid4` | el `packet_id` no es reproducible a partir del contenido invariante |
| **F7** | Anti-colapso semántico | cambiar `root_id`/`intent`/`context`/`content` NO cambia el `packet_id` |
| **F8** | Preservación lossless | algún campo del sobre (`packet_type`/`return`/`origin`/`validation`/`version`) se pierde y no queda en `payload` |
| **F9** | Invariancia por orden de claves | reordenar claves de dicts anidados cambia el `packet_id` |

F1 es el falsador original del usuario; F2–F9 lo blindan. **F1+F7 son el par dual:** misma semántica ⇒ mismo id (F1); distinta semántica ⇒ distinto id (F7). Sin F7, F1 se satisface trivialmente colapsando todo al mismo id.

---

## 7. Decisiones FIRMADAS (usuario, congeladas)

1. **`layer` = `L5_API`.** Frontera de transporte, no núcleo. `L7_METAKERNEL` rompería la jerarquía de abstracción exponiendo el núcleo a sintaxis cruda externa.
2. **`event_type` = `"ingress.g6gem"`.** Convención de 2 segmentos del bus existente (cf. `ecosystem.step`, `crystal.tick`). Se descarta `"protocol.g6gem.received"` (3 segmentos) por no seguir el patrón real del bus. Solo se añade el nombre; NO se toca `event_bus.py`.
3. **`ALLOWED_VERSIONS` = `{"0.1"}`.** Estrecho mejor que ambiguo. Se **RECHAZA `"0.1-B"`**: verificado que ningún sobre lo declara (el script G6Gem real declara `version: "0.1"`) y que NO existe adaptador implementado → cero paquetes transportados → cero compatibilidad retroactiva que preservar. Ampliar el set por paquetes inexistentes es burocracia anticipada. Cuando exista un emisor real con otra versión, se amplía **con evidencia**.
4. **`version` FUERA de la identidad** (metadata en `payload`). La versión describe el sobre, no la raíz semántica; meterla al id rompería la idempotencia cross-canal si un emisor actualiza versión antes que otro.
5. **Persistencia durable: DIFERIDA.** Por ahora bus + `_event_log` (memoria, cap 500). Cuando exista almacenamiento canónico del sistema se delega ahí — NUNCA al adaptador, NUNCA `storage/` paralelo. El adaptador hace su trabajo y se disuelve.

---

## 8. Lo que el adaptador NO hace (frontera dura)

- No escribe en `storage/` ni crea rutas paralelas.
- No inventa bus (usa `server/event_bus.py`).
- No inventa log (usa `_event_log` vía `emit`).
- No ejecuta la intención (eso es de un subscriber).
- No usa `uuid4` ni identidad por canal.
- No mezcla narrativa del núcleo D en el operacional (la "embajada/raíz X4-0Z" es lore; el adaptador es traducción).

---

## 9. Ubicación prevista del código (cuando se autorice)

- Módulo: `aeth3r_core/ingress/g6gem_adapter.py` (módulo **hoja**: importa `node_packet` y `server.event_bus`; no al revés).
- Tests: `tests/test_g6gem_adapter.py` (cubre F1–F6).
- Cierre formal con code review architect al implementar (disciplina del proyecto).
