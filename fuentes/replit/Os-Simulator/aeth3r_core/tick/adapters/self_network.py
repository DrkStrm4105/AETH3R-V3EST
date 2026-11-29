"""SelfNetworkTickAdapter — UnifiedTick C1.1-C-4D (subgrupo C-4 paso D).

Envuelve `SELFNetwork.tick()` (`server/self_network_live.py:538`),
invocado por `POST /api/self-network/tick` (`server/blueprints/modules_bp.py:231`).

Mutaciones reales auditadas (cada llamada, dentro de `_lock`):
  - `_tick_counter += 1` siempre.
  - Por cada peer en `self.peers`:
      * `peer.energy = min(100, energy + uniform(0.1, 0.5))`  → crece, clamp 100.
      * `peer.resonance += uniform(-0.01, 0.01)`              → clamp [0.01, 1.0].
      * `encounter_state==COLLAPSE`  → `trust.predictability += 0.005` (clamp 1.0).
      * `encounter_state==SEED`      → `trust.cooperation -= 0.002`   (clamp 0.1).
  - `del self.contracts[cid]` para todo `c` con `not c.is_valid()`
    (filtro evaluado dentro del loop de peers; en práctica solo aplica 1
    vez por contrato porque al 2da iter ya está borrado).
  - Si `_tick_counter % PERSIST_EVERY_N_TICKS == 0` y `_db_ok`:
      `self._persist_all()` → escritura a PostgreSQL vía
      `SELFNetworkPersistence` (con try/except interno).

Determinismo: NO. Cuatro fuentes de aleatoriedad (`random.uniform`).
Observer: NO. `tick()` muta cinco buses (`_tick_counter`, `peers`,
`trust_vectors`, `contracts`, opcionalmente DB).

Patrones aplicados (canonizados en C-4B y C-4C):
  - C-4B: evidencia secundaria (sin caps con trim aquí, así que NO aplica).
  - C-4C: OR lógico de evidencias paralelas para `mutated: peers` y
    `mutated: trust_vectors`. Necesario porque `tick()` cambia múltiples
    campos por peer y porque el clamp de `energy` en 100 puede neutralizar
    la suma cuando el grupo está saturado (los acumuladores `state`/
    `resonance` mantienen evidencia).

Caveat sobre persistencia:
  `_persist_all()` tiene try/except silencioso. El adapter declara
  `persisted: db.self_network` solo si las TRES condiciones se cumplen
  post-tick: `_db_ok=True` Y `tick_counter % 10 == 0` Y
  `(post_tc - pre_tc) == 1` (attribution estricta del code review C-4D).
  Si `_db_ok=False`, declara warning `self_network_persistence_inactive`.
  No verifica que la escritura realmente haya pasado a disco — eso
  requeriría inspección de la conexión, fuera del alcance del adapter.

Caveat sobre concurrencia:
  `SELFNetwork._lock` es `threading.Lock()` NO reentrante. El adapter
  NO puede tomarlo alrededor del par snapshot+tick+snapshot porque
  `tick()` lo toma internamente (deadlock). Esto deja una ventana
  pequeña entre `pre = _snapshot_net()` y `net.tick()` (y entre `tick()`
  y `post`) donde otro hilo podría tickear. La attribution estricta
  `(post_tc - pre_tc) == 1` cierra el caso crítico de la persistencia
  (el efecto más caro). Para el resto de evidencias el riesgo es
  documentado: en el flujo real (Flask request handler single-threaded
  por request) la ventana es prácticamente inexistente. Resolución
  total requiere helper read-only en el módulo o un Lock reentrante,
  fuera del alcance del adapter.
"""

from __future__ import annotations

import hashlib
import time
import uuid
from typing import Any, Dict, List, Optional

from aeth3r_core.tick.protocol import (
    TickContext,
    TickResult,
    TickSource,
)


def _peer_state_signature(net: Any) -> str:
    """Firma estable del estado encounter por peer.
    
    Se usa como evidencia paralela: cualquier transición SEED→FIELD,
    FIELD→COLLAPSE, etc. la denuncia sin necesidad de deep-copy.
    """
    parts: List[str] = []
    try:
        peers = getattr(net, "peers", None) or {}
        for pid in sorted(peers.keys()):
            p = peers[pid]
            try:
                st = getattr(p, "encounter_state", None)
                st_v = st.value if hasattr(st, "value") else str(st)
                parts.append(f"{pid}:{st_v}")
            except Exception:
                pass
    except Exception:
        pass
    return hashlib.sha1("|".join(parts).encode()).hexdigest()[:16]


def _contract_signature(net: Any) -> str:
    """Firma de los contract_id activos. Cualquier prune la cambia."""
    parts: List[str] = []
    try:
        contracts = getattr(net, "contracts", None) or {}
        for cid in sorted(contracts.keys()):
            parts.append(cid)
    except Exception:
        pass
    return hashlib.sha1("|".join(parts).encode()).hexdigest()[:16]


def _snapshot_net(net: Any) -> Dict[str, Any]:
    """Snapshot read-only del SELFNetwork (NO invoca get_status() para
    evitar el efecto colateral de mutar local_instance.last_heartbeat).

    Captura agregados verificables:
      - tick_counter
      - peer_count, contract_count, trust_vector_count
      - peers_energy_sum, peers_resonance_sum (cambian por peer)
      - peers_state_signature (cambia con encounter_state)
      - trust_predictability_sum, trust_cooperation_sum
      - contract_signature
      - db_ok, persistence_active
      - network_health (vía _network_health(), read-only puro)
    """
    snap: Dict[str, Any] = {
        "tick_counter": 0,
        "peer_count": 0,
        "contract_count": 0,
        "trust_vector_count": 0,
        "peers_energy_sum": 0.0,
        "peers_resonance_sum": 0.0,
        "peers_state_signature": "",
        "trust_predictability_sum": 0.0,
        "trust_cooperation_sum": 0.0,
        "contract_signature": "",
        "db_ok": False,
        "network_health_score": 0.0,
        "avg_trust": 0.0,
        "diversity": 0.0,
        "cohesion": 0.0,
    }
    if net is None:
        return snap
    try:
        snap["tick_counter"] = int(getattr(net, "_tick_counter", 0))
    except Exception:
        pass
    try:
        peers = getattr(net, "peers", None) or {}
        snap["peer_count"] = len(peers)
        e_sum = 0.0
        r_sum = 0.0
        for p in peers.values():
            try:
                e_sum += float(getattr(p, "energy", 0.0))
            except Exception:
                pass
            try:
                r_sum += float(getattr(p, "resonance", 0.0))
            except Exception:
                pass
        snap["peers_energy_sum"] = e_sum
        snap["peers_resonance_sum"] = r_sum
        snap["peers_state_signature"] = _peer_state_signature(net)
    except Exception:
        pass
    try:
        contracts = getattr(net, "contracts", None) or {}
        snap["contract_count"] = len(contracts)
        snap["contract_signature"] = _contract_signature(net)
    except Exception:
        pass
    try:
        tvs = getattr(net, "trust_vectors", None) or {}
        snap["trust_vector_count"] = len(tvs)
        p_sum = 0.0
        c_sum = 0.0
        for tv in tvs.values():
            try:
                p_sum += float(getattr(tv, "predictability", 0.0))
            except Exception:
                pass
            try:
                c_sum += float(getattr(tv, "cooperation", 0.0))
            except Exception:
                pass
        snap["trust_predictability_sum"] = p_sum
        snap["trust_cooperation_sum"] = c_sum
    except Exception:
        pass
    try:
        snap["db_ok"] = bool(getattr(net, "_db_ok", False))
    except Exception:
        pass
    try:
        # _network_health() es read-only puro (no muta nada).
        nh = net._network_health()
        snap["network_health_score"] = float(nh.get("score", 0.0))
        snap["avg_trust"] = float(nh.get("avg_trust", 0.0))
        snap["diversity"] = float(nh.get("diversity", 0.0))
        snap["cohesion"] = float(nh.get("cohesion", 0.0))
    except Exception:
        pass
    return snap


def _diff_state(
    pre: Dict[str, Any], post: Dict[str, Any]
) -> Dict[str, Any]:
    d: Dict[str, Any] = {}
    for k in (
        "tick_counter",
        "peer_count",
        "contract_count",
        "trust_vector_count",
    ):
        if pre.get(k) != post.get(k):
            d[f"{k}_before"] = pre.get(k)
            d[f"{k}_after"] = post.get(k)
    for k in (
        "peers_energy_sum",
        "peers_resonance_sum",
        "trust_predictability_sum",
        "trust_cooperation_sum",
        "network_health_score",
    ):
        if pre.get(k) != post.get(k):
            d[f"{k}_before"] = pre.get(k)
            d[f"{k}_after"] = post.get(k)
    if pre.get("peers_state_signature") != post.get(
        "peers_state_signature"
    ):
        d["peers_state_changed"] = True
    if pre.get("contract_signature") != post.get("contract_signature"):
        d["contract_signature_changed"] = True
    return d


def _derive_side_effects(
    pre: Dict[str, Any], post: Dict[str, Any]
) -> List[str]:
    """side_effects derivados de evidencia OR-paralela. Patrón C-4C."""
    effects: List[str] = []

    if pre.get("tick_counter") != post.get("tick_counter"):
        effects.append("mutated: self_network.tick_counter")

    # peers: 3 evidencias paralelas (energy / resonance / state).
    if (pre.get("peers_energy_sum") != post.get("peers_energy_sum")
            or pre.get("peers_resonance_sum") != post.get("peers_resonance_sum")
            or pre.get("peers_state_signature") != post.get("peers_state_signature")):
        effects.append("mutated: self_network.peers")

    # trust_vectors: 2 evidencias (predictability / cooperation).
    if (pre.get("trust_predictability_sum") != post.get("trust_predictability_sum")
            or pre.get("trust_cooperation_sum") != post.get("trust_cooperation_sum")):
        effects.append("mutated: self_network.trust_vectors")

    # contracts: detección por count Y firma. La firma cubre el caso
    # raro de "se borró uno y se añadió otro con mismo count".
    pre_cnt = pre.get("contract_count", 0) or 0
    post_cnt = post.get("contract_count", 0) or 0
    if post_cnt < pre_cnt:
        effects.append("pruned: self_network.contracts")
    elif (pre.get("contract_signature") != post.get("contract_signature")
          and pre_cnt == post_cnt):
        # Firma cambió sin cambio de count: reemplazo, denuncia.
        effects.append("mutated: self_network.contracts")

    # network_health: derivado de peers/trust, declaración informativa.
    if pre.get("network_health_score") != post.get(
        "network_health_score"
    ):
        effects.append("mutated: self_network.network_health")

    return effects


def _detect_persistence(
    pre: Dict[str, Any], post: Dict[str, Any], persist_every_n: int
) -> tuple[bool, str]:
    """Detecta si tick() gatilló _persist_all().

    Devuelve (declared, warning_or_empty):
      - declared True si _db_ok=True y post.tick_counter % N == 0
        Y tick_counter aumentó (lo que prueba que tick() corrió y no
        estamos solo leyendo un estado pre-existente).
      - warning_or_empty: warning si _db_ok=False, vacío en el resto.
    """
    pre_tc = pre.get("tick_counter", 0) or 0
    post_tc = post.get("tick_counter", 0) or 0
    # Hardening C-4D del code review: attribution ESTRICTA.
    # Solo aceptamos delta == 1 (este tick exacto). Si delta > 1 hubo
    # tick concurrente entre snapshots y NO podemos atribuir la
    # persistencia a esta invocación con certeza forense.
    advanced_exactly_one = (post_tc - pre_tc) == 1
    if not post.get("db_ok", False):
        if advanced_exactly_one:
            return False, "self_network_persistence_inactive"
        return False, ""
    if (advanced_exactly_one and persist_every_n > 0
            and post_tc % persist_every_n == 0):
        return True, ""
    return False, ""


class SelfNetworkTickAdapter:
    """Adapter para `SELFNetwork.tick()`.

    Cumple `TickSource` Protocol (UnifiedTick C1.0).
    """

    name = "self_network"
    dimension = "self_protocol_progress"
    deterministic = False
    is_observer = False

    def __init__(self, net: Optional[Any] = None) -> None:
        # Lazy resolve singleton (patrón canonizado del subgrupo).
        self._net = net

    def _resolve(self) -> Any:
        if self._net is not None:
            return self._net
        from server.self_network_live import get_self_network
        return get_self_network()

    def current_phase(self) -> Optional[str]:
        # SELFNetwork no tiene fase enum persistente entre ticks.
        return None

    def supports_dry_run(self) -> bool:
        # Honesto: el adapter respeta dry_run (no muta), pero no puede
        # simular la transición sin invocar tick() real. Devolvemos
        # True porque la rama dry_run NO muta y emite warning explícito.
        return True

    def tick(self, ctx: TickContext) -> TickResult:
        started = time.perf_counter()
        warnings: List[str] = []
        errors: List[str] = []
        events: List[Dict[str, Any]] = []
        side_effects: List[str] = []
        state_delta: Dict[str, Any] = {}
        measurement: Dict[str, Any] = {}
        tick_id = ctx.tick_id or uuid.uuid4().hex
        correlation_id = ctx.correlation_id

        try:
            net = self._resolve()
        except Exception as e:
            errors.append(f"resolve_failed: {e}")
            duration_ms = (time.perf_counter() - started) * 1000.0
            return TickResult(
                source=self.name,
                tick_id=tick_id,
                correlation_id=correlation_id,
                phase_before=None,
                phase_after=None,
                state_delta={},
                measurement={},
                events=[],
                warnings=warnings,
                errors=errors,
                duration_ms=duration_ms,
                deterministic=self.deterministic,
                side_effects=[],
            )

        # dry_run honesto: no muta, warning explícito, measurement parcial
        # vía snapshot read-only.
        if ctx.dry_run:
            warnings.append("dry_run_not_supported_yet")
            snap = _snapshot_net(net)
            measurement = {
                "tick_counter": snap["tick_counter"],
                "peer_count": snap["peer_count"],
                "contract_count": snap["contract_count"],
                "network_health_score": snap["network_health_score"],
                "avg_trust": snap["avg_trust"],
                "diversity": snap["diversity"],
                "cohesion": snap["cohesion"],
                "persistence_active": snap["db_ok"],
            }
            duration_ms = (time.perf_counter() - started) * 1000.0
            return TickResult(
                source=self.name,
                tick_id=tick_id,
                correlation_id=correlation_id,
                phase_before=None,
                phase_after=None,
                state_delta={},
                measurement=measurement,
                events=[],
                warnings=warnings,
                errors=errors,
                duration_ms=duration_ms,
                deterministic=self.deterministic,
                side_effects=[],
            )

        # Tick real.
        pre = _snapshot_net(net)
        try:
            net.tick()
        except Exception as e:
            errors.append(f"tick_failed: {e}")
            duration_ms = (time.perf_counter() - started) * 1000.0
            return TickResult(
                source=self.name,
                tick_id=tick_id,
                correlation_id=correlation_id,
                phase_before=None,
                phase_after=None,
                state_delta={},
                measurement={},
                events=[],
                warnings=warnings,
                errors=errors,
                duration_ms=duration_ms,
                deterministic=self.deterministic,
                side_effects=[],
            )
        post = _snapshot_net(net)

        state_delta = _diff_state(pre, post)
        side_effects = _derive_side_effects(pre, post)

        # Persistencia: detección con doble condición.
        persist_every_n = int(
            getattr(
                type(net), "PERSIST_EVERY_N_TICKS", 10
            )
        )
        declared, warn = _detect_persistence(pre, post, persist_every_n)
        if declared:
            side_effects.append("persisted: db.self_network")
            events.append({
                "type": "SELF_NETWORK_PERSISTED",
                "source": self.name,
                "tick_counter": post["tick_counter"],
            })
        if warn:
            warnings.append(warn)

        # Eventos: contratos pruned con count real.
        pre_cc = pre.get("contract_count", 0) or 0
        post_cc = post.get("contract_count", 0) or 0
        if post_cc < pre_cc:
            events.append({
                "type": "CONTRACTS_PRUNED",
                "source": self.name,
                "count": pre_cc - post_cc,
            })

        measurement = {
            "tick_counter": post["tick_counter"],
            "peer_count": post["peer_count"],
            "contract_count": post["contract_count"],
            "network_health_score": post["network_health_score"],
            "avg_trust": post["avg_trust"],
            "diversity": post["diversity"],
            "cohesion": post["cohesion"],
            "persistence_active": post["db_ok"],
        }

        duration_ms = (time.perf_counter() - started) * 1000.0
        return TickResult(
            source=self.name,
            tick_id=tick_id,
            correlation_id=correlation_id,
            phase_before=None,
            phase_after=None,
            state_delta=state_delta,
            measurement=measurement,
            events=events,
            warnings=warnings,
            errors=errors,
            duration_ms=duration_ms,
            deterministic=self.deterministic,
            side_effects=side_effects,
        )
