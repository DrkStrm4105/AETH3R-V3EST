"""
OmegaHeartbeatTickAdapter — UnifiedTick C1.1-C-4C

Envuelve `OMEGA.heartbeat()` (server/omega_vortex.py:440), invocada
por `omega_heartbeat()` (línea 780), expuesta vía endpoint
`POST /api/omega/heartbeat` (server/blueprints/omega_bp.py:23).

Adapter complejo: el método muta MUCHO en cascada por fase
(ORDER/TRANSITION/CHAOS):
- siempre: heartbeat_count, value_gradients (cap 500), action_log
  (cap 200)
- ORDER: patent.base_value (×1.02), total_value_generated
- TRANSITION: system_fund (++), total_value_generated, market.active_licenses
- CHAOS: system_fund (--, posibles ++), market

Aplica el patrón forense generalizado del C-4B: evidencia secundaria
(id() del último elemento) para colecciones con cap.

Decisiones cerradas:
- `name = "omega_heartbeat"`
- `dimension = "omega_network_vitality"`
- `deterministic = False` (time.time() + tick basado en wall clock)
- `is_observer = False` (cascada masiva de mutaciones)
- `phase = OmegaPhase.value` ∈ {"order", "transition", "chaos"}
- `current_phase()` lee `chrono.get_state().phase` — mayormente
  read-only con caveat documentado: `chrono.cycle_count` puede
  incrementar cuando tick==0 al cierre de ciclo (cada 367s wall).

Cero modificación a omega_vortex.py. Cero modificación al endpoint.
Cero scheduler.
"""
from __future__ import annotations

import time
from typing import Any, Dict, List, Optional

from aeth3r_core.tick.protocol import TickContext, TickResult


def _resolve_omega() -> Optional[Any]:
    """Lazy resolve del singleton OMEGA."""
    try:
        from server.omega_vortex import get_omega_vortex
        return get_omega_vortex()
    except Exception:
        return None


def _safe_phase_value(omega: Any) -> Optional[str]:
    """Lectura de la fase actual sin invocar heartbeat()."""
    if omega is None:
        return None
    try:
        state = omega.chrono.get_state()
        return state.phase.value
    except Exception:
        return None


def _snapshot_omega(omega: Any) -> Dict[str, Any]:
    """Snapshot pre/post-tick para diff. Solo lectura.

    Incluye:
    - heartbeat_count (escalar)
    - system_fund, total_value_generated (escalares mutables)
    - value_gradients: count + id del último (evidencia secundaria
      para saturación 500)
    - action_log: count + id del último (evidencia secundaria para
      saturación 200)
    - portfolio_value_sum: suma de base_values (detecta CRYSTALLIZE
      sin necesidad de deep-copy)
    - ip_portfolio_size
    - phase + tick + phase_progress (de chrono read-only)
    """
    snap: Dict[str, Any] = {
        "heartbeat_count": 0,
        "system_fund": 0.0,
        "total_value_generated": 0.0,
        "value_gradients_count": 0,
        "last_value_gradient_id": None,
        "action_log_count": 0,
        "last_action_log_id": None,
        # Hardening C-4C: 3 evidencias del estado del portfolio.
        # Cada CRYSTALLIZE / LICENSE / ROYALTY / REINVEST muta al
        # menos una de estas tres firmas, así que el OR detecta
        # cualquier mutación real (sin necesidad de deep-copy).
        "portfolio_value_sum": 0.0,           # CRYSTALLIZE / REINVEST
        "portfolio_revenue_sum": 0.0,         # ROYALTY
        "portfolio_status_signature": "",     # LICENSE (status FILED→LICENSED u otros)
        "portfolio_size": 0,
        # Hardening C-4C: market.active_licenses como bus aparte.
        "active_licenses_count": 0,
        "last_active_license_id": None,
        "phase": None,
        "tick": None,
        "phase_progress": None,
        "gradient_last": None,
    }
    if omega is None:
        return snap
    try:
        snap["heartbeat_count"] = int(getattr(omega, "heartbeat_count", 0))
    except Exception:
        pass
    try:
        snap["system_fund"] = float(getattr(omega, "system_fund", 0.0))
    except Exception:
        pass
    try:
        snap["total_value_generated"] = float(
            getattr(omega, "total_value_generated", 0.0)
        )
    except Exception:
        pass
    try:
        vg = getattr(omega, "value_gradients", None) or []
        snap["value_gradients_count"] = len(vg)
        if vg:
            snap["last_value_gradient_id"] = id(vg[-1])
            try:
                snap["gradient_last"] = float(vg[-1].get("gradient", 0.0))
            except Exception:
                pass
    except Exception:
        pass
    try:
        al = getattr(omega, "action_log", None) or []
        snap["action_log_count"] = len(al)
        if al:
            snap["last_action_log_id"] = id(al[-1])
    except Exception:
        pass
    try:
        portfolio = getattr(omega, "ip_portfolio", None) or {}
        snap["portfolio_size"] = len(portfolio)
        # 3 evidencias paralelas del estado del portfolio.
        bv_sum = 0.0
        rev_sum = 0.0
        status_parts: List[str] = []
        for pid in sorted(portfolio.keys()):
            p = portfolio[pid]
            try:
                bv_sum += float(getattr(p, "base_value", 0.0))
            except Exception:
                pass
            try:
                rev_sum += float(getattr(p, "license_revenue", 0.0))
            except Exception:
                pass
            try:
                st = getattr(p, "status", None)
                st_v = st.value if hasattr(st, "value") else str(st)
                status_parts.append(f"{pid}:{st_v}")
            except Exception:
                pass
        snap["portfolio_value_sum"] = bv_sum
        snap["portfolio_revenue_sum"] = rev_sum
        snap["portfolio_status_signature"] = "|".join(status_parts)
    except Exception:
        pass
    # market.active_licenses: bus separado del portfolio.
    try:
        market = getattr(omega, "market", None)
        if market is not None:
            al = getattr(market, "active_licenses", None) or []
            snap["active_licenses_count"] = len(al)
            if al:
                last = al[-1]
                # license_id es estable y comparable; fallback a id().
                lid = getattr(last, "license_id", None)
                snap["last_active_license_id"] = (
                    lid if lid is not None else id(last)
                )
    except Exception:
        pass
    try:
        state = omega.chrono.get_state()
        snap["phase"] = state.phase.value
        snap["tick"] = int(state.tick)
        snap["phase_progress"] = float(state.phase_progress)
    except Exception:
        pass
    return snap


def _build_measurement(
    payload: Optional[Dict[str, Any]],
    post_snap: Dict[str, Any],
) -> Dict[str, float]:
    """measurement con claves reales. NO inventar."""
    m: Dict[str, float] = {}
    if payload:
        for k in ("heartbeat", "gradient", "fund_balance",
                  "total_value_generated"):
            if k in payload:
                try:
                    m[k] = float(payload[k])
                except (TypeError, ValueError):
                    pass
        chrono = payload.get("chrono") or {}
        for k in ("tick", "phase_progress"):
            if k in chrono:
                try:
                    m[k] = float(chrono[k])
                except (TypeError, ValueError):
                    pass
        actions = payload.get("actions")
        if isinstance(actions, list):
            m["actions_emitted_count"] = float(len(actions))
    # Del snapshot post-tick (evidencia directa).
    m["heartbeat_count"] = float(post_snap.get("heartbeat_count", 0))
    m["portfolio_size"] = float(post_snap.get("portfolio_size", 0))
    m["value_gradients_count"] = float(
        post_snap.get("value_gradients_count", 0)
    )
    m["action_log_count"] = float(post_snap.get("action_log_count", 0))
    return m


def _build_state_delta(
    pre: Dict[str, Any], post: Dict[str, Any]
) -> Dict[str, Any]:
    """Diff observable. Solo claves que cambiaron (con before/after) o
    status_after-style donde el valor es solo derivable post-tick.
    """
    d: Dict[str, Any] = {}

    if pre.get("heartbeat_count") != post.get("heartbeat_count"):
        d["heartbeat_count_before"] = pre.get("heartbeat_count")
        d["heartbeat_count_after"] = post.get("heartbeat_count")

    if pre.get("system_fund") != post.get("system_fund"):
        d["system_fund_before"] = pre.get("system_fund")
        d["system_fund_after"] = post.get("system_fund")

    if pre.get("total_value_generated") != post.get(
        "total_value_generated"
    ):
        d["total_value_generated_before"] = pre.get(
            "total_value_generated"
        )
        d["total_value_generated_after"] = post.get(
            "total_value_generated"
        )

    if pre.get("value_gradients_count") != post.get(
        "value_gradients_count"
    ):
        d["value_gradients_count_before"] = pre.get(
            "value_gradients_count"
        )
        d["value_gradients_count_after"] = post.get(
            "value_gradients_count"
        )

    if pre.get("action_log_count") != post.get("action_log_count"):
        d["action_log_count_before"] = pre.get("action_log_count")
        d["action_log_count_after"] = post.get("action_log_count")

    if pre.get("portfolio_value_sum") != post.get(
        "portfolio_value_sum"
    ):
        d["portfolio_value_sum_before"] = pre.get("portfolio_value_sum")
        d["portfolio_value_sum_after"] = post.get("portfolio_value_sum")

    if pre.get("portfolio_revenue_sum") != post.get(
        "portfolio_revenue_sum"
    ):
        d["portfolio_revenue_sum_before"] = pre.get(
            "portfolio_revenue_sum"
        )
        d["portfolio_revenue_sum_after"] = post.get(
            "portfolio_revenue_sum"
        )

    if pre.get("portfolio_status_signature") != post.get(
        "portfolio_status_signature"
    ):
        # No copiar la firma completa al delta (puede ser larga);
        # señal booleana es suficiente para forense.
        d["portfolio_status_changed"] = True

    if pre.get("active_licenses_count") != post.get(
        "active_licenses_count"
    ):
        d["active_licenses_count_before"] = pre.get(
            "active_licenses_count"
        )
        d["active_licenses_count_after"] = post.get(
            "active_licenses_count"
        )

    if pre.get("phase") != post.get("phase"):
        d["phase_before"] = pre.get("phase")
        d["phase_after"] = post.get("phase")

    return d


def _build_side_effects(
    pre: Dict[str, Any],
    post: Dict[str, Any],
    heartbeat_invoked: bool,
) -> List[str]:
    """Solo declarar efectos respaldados por evidencia.

    Patrón forense generalizado del C-4B: para colecciones con cap,
    cruzar diff de count con evidencia secundaria (id del último).
    """
    effects: List[str] = []
    if not heartbeat_invoked:
        return effects

    # heartbeat_count: si subió, declarar.
    if (post.get("heartbeat_count", 0) or 0) > (
        pre.get("heartbeat_count", 0) or 0
    ):
        effects.append("mutated: omega.heartbeat_count")

    # value_gradients (cap 500).
    pre_vg = pre.get("value_gradients_count", 0) or 0
    post_vg = post.get("value_gradients_count", 0) or 0
    pre_vg_id = pre.get("last_value_gradient_id")
    post_vg_id = post.get("last_value_gradient_id")
    if post_vg > pre_vg:
        effects.append("appended: omega.value_gradients")
    elif (post_vg == pre_vg and pre_vg >= 500
          and pre_vg_id != post_vg_id and post_vg_id is not None):
        effects.append("appended: omega.value_gradients")
        effects.append("mutated: omega.value_gradients")

    # action_log (cap 200).
    pre_al = pre.get("action_log_count", 0) or 0
    post_al = post.get("action_log_count", 0) or 0
    pre_al_id = pre.get("last_action_log_id")
    post_al_id = post.get("last_action_log_id")
    if post_al > pre_al:
        effects.append("appended: omega.action_log")
    elif (post_al == pre_al and pre_al >= 200
          and pre_al_id != post_al_id and post_al_id is not None):
        effects.append("appended: omega.action_log")
        effects.append("mutated: omega.action_log")

    # system_fund.
    if pre.get("system_fund") != post.get("system_fund"):
        effects.append("mutated: omega.system_fund")

    # total_value_generated.
    if pre.get("total_value_generated") != post.get(
        "total_value_generated"
    ):
        effects.append("mutated: omega.total_value_generated")

    # ip_portfolio: 3 evidencias paralelas (OR lógico).
    # - portfolio_value_sum cambia: CRYSTALLIZE o REINVEST mutó base_value.
    # - portfolio_revenue_sum cambia: ROYALTY mutó license_revenue.
    # - portfolio_status_signature cambia: LICENSE u otra acción mutó status.
    # Cualquiera de las tres denuncia mutación real del portfolio,
    # incluido el caso TRANSITION→LICENSE que solo toca status sin
    # tocar base_value (cerrando el falso negativo del code review).
    if (pre.get("portfolio_value_sum") != post.get("portfolio_value_sum")
            or pre.get("portfolio_revenue_sum") != post.get("portfolio_revenue_sum")
            or pre.get("portfolio_status_signature") != post.get("portfolio_status_signature")):
        effects.append("mutated: omega.ip_portfolio")

    # market.active_licenses: bus separado, declaración explícita.
    pre_al_cnt = pre.get("active_licenses_count", 0) or 0
    post_al_cnt = post.get("active_licenses_count", 0) or 0
    pre_al_id = pre.get("last_active_license_id")
    post_al_id = post.get("last_active_license_id")
    if post_al_cnt > pre_al_cnt:
        effects.append("appended: omega.market.active_licenses")
        effects.append("mutated: omega.market.active_licenses")
    elif (post_al_cnt == pre_al_cnt and post_al_cnt > 0
          and pre_al_id != post_al_id):
        # Reemplazo (count igual pero last id distinto) — denuncia.
        effects.append("mutated: omega.market.active_licenses")

    return effects


def _action_to_event(
    action: Dict[str, Any], source: str
) -> Dict[str, Any]:
    """Convierte una action del payload en evento serializable."""
    ev_type = str(action.get("type", "OMEGA_ACTION"))
    payload: Dict[str, Any] = {}
    for k, v in action.items():
        if k == "type":
            continue
        try:
            import json
            json.dumps(v)
            payload[k] = v
        except (TypeError, ValueError):
            payload[k] = str(v)
    return {
        "type": ev_type,
        "source": source,
        "payload": payload,
    }


class OmegaHeartbeatTickAdapter:
    """TickSource para POST /api/omega/heartbeat."""

    name: str = "omega_heartbeat"
    dimension: str = "omega_network_vitality"
    deterministic: bool = False
    is_observer: bool = False

    def current_phase(self) -> Optional[str]:
        """Read-only: lee chrono.get_state().phase sin invocar
        heartbeat. Caveat documentado: chrono.cycle_count puede
        incrementarse al cierre de ciclo (cada 367s wall) — efecto
        muy esporádico, no lineal a la invocación.
        """
        return _safe_phase_value(_resolve_omega())

    def supports_dry_run(self) -> bool:
        return True

    def tick(self, ctx: TickContext) -> TickResult:
        t0 = time.perf_counter()
        warnings: List[str] = []
        errors: List[str] = []

        omega = _resolve_omega()
        if omega is None:
            duration_ms = (time.perf_counter() - t0) * 1000.0
            errors.append("omega_vortex_not_resolvable")
            return TickResult(
                source=self.name,
                phase_before=None,
                phase_after=None,
                state_delta={},
                measurement={},
                events=[],
                warnings=warnings,
                errors=errors,
                duration_ms=duration_ms,
                deterministic=self.deterministic,
                tick_id=ctx.tick_id,
                correlation_id=ctx.correlation_id,
                side_effects=[],
            )

        pre_snap = _snapshot_omega(omega)
        phase_before = pre_snap.get("phase")

        if ctx.dry_run:
            warnings.append("dry_run_not_supported_yet")
            partial: Dict[str, float] = {}
            for k in ("heartbeat_count", "portfolio_size",
                      "value_gradients_count", "action_log_count"):
                v = pre_snap.get(k)
                if v is not None:
                    partial[k] = float(v)
            for k in ("system_fund", "total_value_generated"):
                v = pre_snap.get(k)
                if v is not None:
                    partial["fund_balance" if k == "system_fund"
                            else k] = float(v)
            tick = pre_snap.get("tick")
            if tick is not None:
                partial["tick"] = float(tick)
            pp = pre_snap.get("phase_progress")
            if pp is not None:
                partial["phase_progress"] = float(pp)
            duration_ms = (time.perf_counter() - t0) * 1000.0
            return TickResult(
                source=self.name,
                phase_before=phase_before,
                phase_after=phase_before,
                state_delta={},
                measurement=partial,
                events=[],
                warnings=warnings,
                errors=errors,
                duration_ms=duration_ms,
                deterministic=self.deterministic,
                tick_id=ctx.tick_id,
                correlation_id=ctx.correlation_id,
                side_effects=[],
            )

        payload: Optional[Dict[str, Any]] = None
        heartbeat_invoked = False
        try:
            payload = omega.heartbeat()
            heartbeat_invoked = True
        except Exception as exc:
            errors.append(
                f"omega_heartbeat_failed: "
                f"{type(exc).__name__}: {exc}"
            )

        post_snap = _snapshot_omega(omega)
        phase_after = post_snap.get("phase")

        # Verificación forense: heartbeat_count DEBE haber subido si
        # heartbeat_invoked y no hubo error. Si no, denunciar.
        if heartbeat_invoked and not errors:
            if (post_snap.get("heartbeat_count", 0)
                    <= pre_snap.get("heartbeat_count", 0)):
                warnings.append("omega_heartbeat_count_unchanged")

        measurement = _build_measurement(payload, post_snap)
        state_delta = _build_state_delta(pre_snap, post_snap)
        side_effects = _build_side_effects(
            pre_snap, post_snap, heartbeat_invoked
        )

        events: List[Dict[str, Any]] = []
        if payload and heartbeat_invoked:
            actions = payload.get("actions") or []
            for action in actions:
                if isinstance(action, dict):
                    events.append(_action_to_event(action, self.name))
        if (phase_before != phase_after
                and phase_after is not None):
            events.append({
                "type": "PHASE_REPORT",
                "source": self.name,
                "payload": {
                    "phase_before": phase_before,
                    "phase_after": phase_after,
                },
            })

        duration_ms = (time.perf_counter() - t0) * 1000.0

        return TickResult(
            source=self.name,
            phase_before=phase_before,
            phase_after=phase_after,
            state_delta=state_delta,
            measurement=measurement,
            events=events,
            warnings=warnings,
            errors=errors,
            duration_ms=duration_ms,
            deterministic=self.deterministic,
            tick_id=ctx.tick_id,
            correlation_id=ctx.correlation_id,
            side_effects=side_effects,
        )
