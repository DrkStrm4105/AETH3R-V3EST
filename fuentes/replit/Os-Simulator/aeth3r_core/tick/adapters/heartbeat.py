"""
HeartbeatTickAdapter — envuelve `MasterIntegration.execute_heartbeat()`.

**Meta-tick**: a diferencia de los adapters previos (wallet, crystal,
vortex, nexus), este NO mide una sola dimensión local. Es un meta-tick
que pulsa 10 sub-órganos del sistema en cascada (`_pulse_nexus_temporal`,
`_pulse_quantum_observer`, ..., `_pulse_genesis_lm`). Cada sub-pulso
puede a su vez tocar singletons distintos.

Por eso declaramos `meta_tick = True` como atributo del adapter
(extensión informal del `TickSource` Protocol; cuando C2 formalice
`TickSource.meta_tick`, este atributo se vuelve oficial sin cambios
de implementación).

Dimensión: `system_vitality` (vitalidad sistémica medida por
heartbeat_count, energía consumida acumulada, valor generado acumulado,
salud por órgano, anomalías detectadas, flujos activos).

NO modifica `server.master_integration`. Solo envuelve.

Inputs (`ctx.inputs`): no acepta inputs (heartbeat es no-paramétrico
por diseño). Cualquier input se ignora silenciosamente.

Determinismo:
    `execute_heartbeat` invoca `_pulse_nexus_temporal` que invoca
    `nexus.execute_tick()` (no determinista) entre otros sub-pulsos
    también no deterministas. Por eso `deterministic=False` siempre.

dry_run:
    `execute_heartbeat` muta heartbeat_count, organ_health,
    total_energy_consumed, total_value_generated, active_flows,
    flow_history, MÁS los singletons que cada sub-pulso toca
    (nexus, observer, etc.). Sin modo simulación nativo.
    Devuelve warning explícito `dry_run_not_supported_yet`,
    `state_delta={}`, `side_effects=[]`, sin mutar. Sí reporta
    `phase_before=phase_after` leyendo `_safe_current_phase()`
    (lectura, no mutación).
"""

from __future__ import annotations

import time
from typing import Any, Dict, List, Optional

from aeth3r_core.tick.protocol import TickContext, TickResult


def _safe_int(v: Any, default: int = 0) -> int:
    try:
        return int(v)
    except (TypeError, ValueError):
        return default


def _safe_float(v: Any, default: float = 0.0) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def _snapshot_organ_health(master: Any) -> Dict[str, float]:
    """Copia defensiva del dict organ_health."""
    raw = getattr(master, "organ_health", {}) or {}
    return {k: _safe_float(v) for k, v in raw.items()}


def _diff_organ_health(
    before: Dict[str, float],
    after: Dict[str, float],
) -> Dict[str, Dict[str, float]]:
    """Diff por órgano. Solo órganos cuyo health cambió."""
    diff: Dict[str, Dict[str, float]] = {}
    keys = set(before.keys()) | set(after.keys())
    for k in keys:
        b = before.get(k)
        a = after.get(k)
        if b != a:
            entry: Dict[str, float] = {}
            if b is not None:
                entry["before"] = b
            if a is not None:
                entry["after"] = a
                if b is not None:
                    entry["diff"] = a - b
            diff[k] = entry
    return diff


def _count_healthy(health_dict: Dict[str, float], threshold: float = 0.5) -> int:
    return sum(1 for v in health_dict.values() if v >= threshold)


def _safe_current_phase(master: Any) -> Optional[str]:
    """
    Lectura de fase 'segura'. heartbeat no expone fase persistente, así que
    leemos del nexus singleton si ya está inicializado. Defensivo.
    """
    try:
        from server.nexus_temporal import get_temporal_nexus
        nexus = get_temporal_nexus()
        clock = getattr(nexus, "nx0_clock", None)
        if clock is None:
            return None
        return f"clock_phase={float(getattr(clock, 'phase', 0.0)):.6f}"
    except Exception:
        return None


def _result_to_dict(result: Any) -> Dict[str, Any]:
    """
    HeartbeatResult es @dataclass; soportamos también dict por defensa.
    """
    if isinstance(result, dict):
        return dict(result)
    out: Dict[str, Any] = {}
    for field in (
        "tick", "phase", "timestamp", "organ_states", "flows", "anomalies",
        "hermes_summary", "financial_impact", "sovereignty_delta",
        "total_energy_consumed", "total_value_generated",
    ):
        if hasattr(result, field):
            out[field] = getattr(result, field)
    return out


class HeartbeatTickAdapter:
    """Adapter del meta-heartbeat a la interfaz `TickSource`."""

    name: str = "heartbeat"
    dimension: str = "system_vitality"
    deterministic: bool = False
    is_observer: bool = False
    # Atributo informal hasta que TickSource formalice meta_tick en C2.
    meta_tick: bool = True

    def __init__(self, master: Any = None) -> None:
        """
        Args:
            master: instancia de `MasterIntegration`. Si es None, se
                    resuelve perezosamente via `MASTER` singleton en
                    cada `tick()`.
        """
        self._master = master

    def _resolve(self) -> Any:
        if self._master is not None:
            return self._master
        from server.master_integration import MASTER
        return MASTER

    def tick(self, ctx: TickContext) -> TickResult:
        if ctx.dry_run:
            phase = _safe_current_phase(None)
            return TickResult(
                source=self.name,
                phase_before=phase,
                phase_after=phase,
                state_delta={},
                warnings=["dry_run_not_supported_yet"],
                duration_ms=0.0,
                deterministic=False,
                tick_id=ctx.tick_id,
                correlation_id=ctx.correlation_id,
                side_effects=[],
                measurement={},
            )

        master = self._resolve()

        # Snapshots before
        hb_before = _safe_int(getattr(master, "heartbeat_count", 0))
        energy_before = _safe_float(getattr(master, "total_energy_consumed", 0.0))
        value_before = _safe_float(getattr(master, "total_value_generated", 0.0))
        active_flows_before = len(getattr(master, "active_flows", []) or [])
        flow_history_before = len(getattr(master, "flow_history", []) or [])
        organ_health_before = _snapshot_organ_health(master)
        phase_before = _safe_current_phase(master)

        warnings: List[str] = []
        errors: List[str] = []

        t0 = time.perf_counter()
        try:
            raw_result = master.execute_heartbeat()
        except Exception as exc:
            duration_ms = (time.perf_counter() - t0) * 1000.0
            return TickResult(
                source=self.name,
                phase_before=phase_before,
                phase_after=_safe_current_phase(master),
                state_delta={},
                warnings=warnings,
                errors=[f"execute_heartbeat_failed: {type(exc).__name__}: {exc}"],
                duration_ms=duration_ms,
                deterministic=False,
                tick_id=ctx.tick_id,
                correlation_id=ctx.correlation_id,
                side_effects=[],
                measurement={},
            )
        duration_ms = (time.perf_counter() - t0) * 1000.0

        result = _result_to_dict(raw_result)
        if not result:
            warnings.append("execute_heartbeat_returned_unrecognized_shape")

        # Snapshots after
        hb_after = _safe_int(getattr(master, "heartbeat_count", 0))
        energy_after = _safe_float(getattr(master, "total_energy_consumed", 0.0))
        value_after = _safe_float(getattr(master, "total_value_generated", 0.0))
        active_flows_after = len(getattr(master, "active_flows", []) or [])
        flow_history_after = len(getattr(master, "flow_history", []) or [])
        organ_health_after = _snapshot_organ_health(master)
        # phase_after debe estar en el mismo dominio que phase_before para
        # que la transición sea auditable. phase_before es proxy nexus
        # (`clock_phase=...`), así que phase_after también: releemos del
        # nexus tras el tick. La fase enum (`ORDEN/TRANSICION/CAOS`) que
        # devuelve `execute_heartbeat` se preserva como evento explícito
        # en `events` (type=PHASE_REPORT) para no perder esa información.
        phase_after = _safe_current_phase(master)
        result_phase_enum = result.get("phase")

        # state_delta
        state_delta: Dict[str, Any] = {}
        if hb_before != hb_after:
            state_delta["heartbeat_count"] = {"before": hb_before, "after": hb_after}
        if energy_before != energy_after:
            state_delta["total_energy_consumed"] = {
                "before": energy_before, "after": energy_after,
                "diff": energy_after - energy_before,
            }
        if value_before != value_after:
            state_delta["total_value_generated"] = {
                "before": value_before, "after": value_after,
                "diff": value_after - value_before,
            }
        if active_flows_before != active_flows_after:
            state_delta["active_flows_count"] = {
                "before": active_flows_before, "after": active_flows_after,
            }
        if flow_history_before != flow_history_after:
            state_delta["flow_history_count"] = {
                "before": flow_history_before, "after": flow_history_after,
            }
        organs_diff = _diff_organ_health(organ_health_before, organ_health_after)
        if organs_diff:
            state_delta["organ_health"] = organs_diff
        else:
            # Sin diff (ej. primer tick con healths idénticos): exponer
            # status_after explícito para que el observador igual vea el
            # estado, como pide la spec.
            state_delta["organ_health_status_after"] = dict(organ_health_after)

        # events: phase report + anomalies + flows.
        events: List[Dict[str, Any]] = []
        if result_phase_enum is not None:
            events.append({
                "type": "PHASE_REPORT",
                "phase_enum": str(result_phase_enum),
                "tick": _safe_int(result.get("tick", hb_after)),
            })
        for anom in result.get("anomalies", []) or []:
            if isinstance(anom, dict):
                events.append({"type": "ANOMALY_DETECTED", **anom})
            else:
                events.append({"type": "ANOMALY_DETECTED", "value": str(anom)})
        for flow in result.get("flows", []) or []:
            if isinstance(flow, dict):
                events.append({"type": "VALUE_FLOW", **flow})

        # measurement
        organ_states = result.get("organ_states", {}) or {}
        measurement: Dict[str, float] = {
            "heartbeat_count": float(hb_after),
            "total_energy_consumed": float(energy_after),
            "total_value_generated": float(value_after),
            "energy_consumed_delta": float(_safe_float(
                result.get("total_energy_consumed", energy_after - energy_before)
            )),
            "value_generated_delta": float(_safe_float(
                result.get("total_value_generated", value_after - value_before)
            )),
            # organs_count: usamos organ_health (inventario canónico de
            # MasterIntegration: 12 órganos del enum SystemOrgan) en
            # lugar de organ_states (10 pulsados en este tick: excluye
            # LIVING_LANGUAGE y OMEGA_VORTEX). Garantiza
            # healthy_organs_count <= organs_count.
            "organs_count": float(len(organ_health_after)),
            "pulsed_organs_count": float(len(organ_states)),
            "healthy_organs_count": float(_count_healthy(organ_health_after)),
            "anomalies_found_count": float(len(result.get("anomalies", []) or [])),
            "active_flows_count": float(active_flows_after),
        }

        # side_effects
        side_effects: List[str] = []
        if hb_before != hb_after:
            side_effects.append("mutated: heartbeat.heartbeat_count")
        if organs_diff:
            side_effects.append("mutated: heartbeat.organ_health")
        if energy_before != energy_after:
            side_effects.append("mutated: heartbeat.total_energy_consumed")
        if value_before != value_after:
            side_effects.append("mutated: heartbeat.total_value_generated")
        if flow_history_after > flow_history_before:
            side_effects.append("appended: heartbeat.flow_history")
        # Cascada de sub-pulsos: execute_heartbeat invoca SIEMPRE 10 órganos.
        side_effects.append("invoked: heartbeat.sub_pulses")

        return TickResult(
            source=self.name,
            phase_before=phase_before,
            phase_after=phase_after,
            state_delta=state_delta,
            events=events,
            warnings=warnings,
            errors=errors,
            duration_ms=duration_ms,
            deterministic=False,
            tick_id=ctx.tick_id,
            correlation_id=ctx.correlation_id,
            side_effects=side_effects,
            measurement=measurement,
        )

    def current_phase(self) -> Optional[str]:
        try:
            return _safe_current_phase(self._resolve())
        except Exception:
            return None

    def supports_dry_run(self) -> bool:
        """C1.1-B paso 3: no soporta dry-run real."""
        return False
