# G6Gem-02 — Forensic Bus Hardening (G6GEM-02-Φ-001)

**Estado:** borrador → CONGELAR al cerrar con architect.
**Alcance:** un solo fix en `server/event_bus.py::emit()`. NADA más.
**No deroga:** Protocol C1, NodePacket frozen, Ley Anti-Burocracia.

---

## 0. Frase de pared

> Si el bus recuerda por referencia, no recuerda: queda vulnerable al presente.

---

## 1. Problema (forense, código real)

`emit()` construye `Event(data=data or {})` con **referencia directa** al dict del
llamante, y ese mismo objeto se guarda en `_event_log` y se entrega a subscribers.
Dos vectores de tamper sobre la evidencia (`_event_log`):

- **(a) mutación posterior:** el emisor muta `data` DESPUÉS del `emit` → la entrada
  ya registrada en `_event_log` cambia retroactivamente.
- **(b) subscriber mutador:** un subscriber muta `event.data` durante la entrega →
  contamina `_event_log` y a los subscribers posteriores.

`get_recent_events` solo expone `data_keys`, pero `_event_log` retiene el `data`
completo: la evidencia interna es reescribible. Eso no es memoria; es presente vivo.

## 2. Objetivo único

`_event_log` debe ser **inmune** a (a) y (b): una vez emitido, lo registrado no se
reescribe ni por el emisor ni por un subscriber.

## 3. Decisión de diseño

- En `emit()`, `_event_log` recibe un **snapshot independiente** del `data`, NO la
  referencia viva.
- Los subscribers y las cascadas siguen recibiendo el `Event` **vivo** (data
  original): el comportamiento observable hacia subscribers NO cambia. El blindaje
  es exclusivamente sobre el registro forense.
- `get_recent_events` no cambia su contrato (sigue devolviendo `data_keys`).

### Estrategia de snapshot (`_forensic_snapshot`)

Degradación honesta, en orden:
1. `copy.deepcopy(data)` — caso normal (data JSON-like de los 16 emisores).
2. si lanza → `json.loads(json.dumps(data, default=str))` — congela anidados;
   objetos exóticos se representan como str (mejor que referencia viva).
3. si lanza → `dict(data)` (shallow) **+ `_metrics['snapshot_degraded'] += 1`**:
   no se pudo congelar del todo; se declara, no se finge.

**Forensic-honesty:** `snapshot_degraded` es observable vía `get_metrics()`. Si > 0,
hay payloads que el bus no pudo congelar completamente; es una señal, no un silencio.

## 4. No-objetivos (frontera dura)

- NO proteger la mutación **entre subscribers** del `Event` vivo (comportamiento
  actual; fuera de alcance — el objetivo es el registro, no el canal en vuelo).
- NO abrir ningún subscriber de `ingress.g6gem` todavía. Primero el suelo.
- NO tocar `node_packet.py` ni el contrato de `get_recent_events`.
- NO master clock, NO measurement como control.

## 5. Falsadores

| # | Falsador | Esperado |
|---|----------|----------|
| FB1 | `emit(data)`; mutar `data` (anidado y raíz) después | la entrada de `_event_log` NO cambia |
| FB2 | subscriber que muta `event.data` | la entrada de `_event_log` NO cambia |
| FB3 | (regresión) `data_keys` de la evidencia = claves al momento del emit | estable |

Test de no-deriva: ¿el fix reduce soberanía de algún adapter? ¿convierte telemetría
en control? ¿asume causalidad? NO → entra. Solo congela el registro.
