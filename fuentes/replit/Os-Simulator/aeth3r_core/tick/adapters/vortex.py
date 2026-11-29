"""
VortexTickAdapter — envuelve `VortexOrchestrator.advance_tick()` bajo `TickSource`.

Dimensión: `agent_coordination` (orquestación SSB → HERMES → PATENTS → CRYSTALS).

NO modifica `server.ssb_hermes_orchestrator`. Solo envuelve.

Determinismo:
    `advance_tick()` NO es determinista: invoca `_create_value_flow()` y
    `generate_sovereignty_credit()` que generan IDs con
    `hashlib.sha256(f'...{time.time()}'.encode())`. Por eso:
        - `VortexTickAdapter.deterministic = False`
        - `TickResult.deterministic = False` por invocación.
    El delta de `current_tick` ES determinista (incremento `(t+1) % total`),
    pero los IDs/timestamps de los flujos generados no lo son.

Singleton:
    El módulo declara `VORTEX = VortexOrchestrator()` top-level (viola
    invariante #5 del spec C0 §6, documentado allí). El adapter acepta
    cualquier orchestrator vía constructor para tests aislados; default
    None usa el singleton vía `advance_vortex()` lazy import.

dry_run:
    `advance_tick()` muta `current_tick`, `value_flows`, `ssb.*`. No
    soporta simulación nativa. C1.1-B paso 1: warning explícito
    `dry_run_not_supported_yet` sin mutar (igual que C1.1-A).
"""

from __future__ import annotations

import time
from typing import Any, Dict, Optional

from aeth3r_core.tick.protocol import TickContext, TickResult


def _safe_phase(orchestrator: Any) -> Optional[str]:
    """Lectura defensiva de la fase actual del vortex."""
    try:
        phase = orchestrator.get_current_phase()
        return getattr(phase, "value", str(phase) if phase is not None else None)
    except Exception:
        return None


def _safe_int(value: Any, default: int = 0) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _safe_float(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


class VortexTickAdapter:
    """Adapter del Vortex Orchestrator a la interfaz `TickSource`."""

    name: str = "vortex"
    dimension: str = "agent_coordination"
    deterministic: bool = False
    is_observer: bool = False

    def __init__(self, orchestrator: Any = None) -> None:
        """
        Args:
            orchestrator: instancia de `VortexOrchestrator`. Si es None,
                          se resuelve perezosamente al singleton `VORTEX`
                          en cada `tick()`. Acoplamiento débil: no se
                          valida tipo (igual que en C1.1-A).
        """
        self._orchestrator = orchestrator

    def _resolve(self) -> Any:
        if self._orchestrator is not None:
            return self._orchestrator
        # Lazy import del singleton para no romper hygiene de imports.
        from server.ssb_hermes_orchestrator import VORTEX
        return VORTEX

    def _snapshot(self, orch: Any) -> Dict[str, Any]:
        """Captura del estado mutable relevante para diff."""
        ssb = getattr(orch, "ssb", None)
        return {
            "current_tick": _safe_int(getattr(orch, "current_tick", 0)),
            "phase": _safe_phase(orch),
            "ssb_balance": _safe_float(getattr(ssb, "vault_balance", 0.0))
                if ssb is not None else 0.0,
            "active_flows_count": len(getattr(orch, "value_flows", []) or []),
            "sovereignty_credits_count": len(
                getattr(ssb, "sovereignty_credits", []) or []
            ) if ssb is not None else 0,
            "dirac_sacrifices_count": len(
                getattr(orch, "dirac_sacrifices", []) or []
            ),
        }

    def _build_measurement(self, orch: Any, status: Dict[str, Any]) -> Dict[str, float]:
        """
        Construye `measurement` solo con las claves del spec C1.1-B
        que efectivamente existan en el status devuelto.
        """
        keys_map = {
            "tick": "tick",
            "total_ticks": "total_ticks",
            "phase_progress": "phase_progress",
            "ssb_balance": "ssb_balance",
            "total_flow_value": "total_flow_value",
            "sovereignty_credits": "sovereignty_credits",
            "klein_factor": "klein_factor",
        }
        measurement: Dict[str, float] = {}
        for spec_key, status_key in keys_map.items():
            if status_key in status:
                measurement[spec_key] = _safe_float(status[status_key])
        # active_flows_count no viene en status (status usa "active_flows"
        # como conteo, lo mapeamos explícito al nombre del spec).
        if "active_flows" in status:
            measurement["active_flows_count"] = _safe_float(status["active_flows"])
        return measurement

    def tick(self, ctx: TickContext) -> TickResult:
        if ctx.dry_run:
            try:
                orch = self._resolve()
                phase = _safe_phase(orch)
            except Exception:
                phase = None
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

        orch = self._resolve()
        before = self._snapshot(orch)
        warnings = []

        t0 = time.perf_counter()
        try:
            tick_result = orch.advance_tick()
        except Exception as exc:
            duration_ms = (time.perf_counter() - t0) * 1000.0
            return TickResult(
                source=self.name,
                phase_before=before.get("phase"),
                phase_after=_safe_phase(orch),
                state_delta={},
                warnings=warnings,
                errors=[f"advance_tick_failed: {type(exc).__name__}: {exc}"],
                duration_ms=duration_ms,
                deterministic=False,
                tick_id=ctx.tick_id,
                correlation_id=ctx.correlation_id,
                side_effects=[],
                measurement={},
            )
        duration_ms = (time.perf_counter() - t0) * 1000.0

        after = self._snapshot(orch)

        # Status enriquecido para measurement (read-only, no muta).
        try:
            status = orch.get_orchestration_status()
            if not isinstance(status, dict):
                status = {}
                warnings.append("status_unavailable: get_orchestration_status returned non-dict")
        except Exception as exc:
            status = {}
            warnings.append(f"status_unavailable: {type(exc).__name__}")

        # state_delta: solo los campos que cambiaron, con before/after.
        delta_fields = (
            "current_tick", "phase", "ssb_balance",
            "active_flows_count", "sovereignty_credits_count",
            "dirac_sacrifices_count",
        )
        state_delta: Dict[str, Any] = {}
        for f in delta_fields:
            if before.get(f) != after.get(f):
                state_delta[f] = {"before": before.get(f), "after": after.get(f)}

        # Acciones del tick van a events (vienen en advance_tick result).
        events = []
        actions = tick_result.get("actions", []) if isinstance(tick_result, dict) else []
        for action in actions or []:
            if isinstance(action, dict):
                events.append(action)

        # side_effects con la convención canónica.
        side_effects = ["mutated: vortex.current_tick"]
        if before.get("phase") != after.get("phase"):
            side_effects.append("mutated: vortex.phase")
        if after.get("active_flows_count", 0) > before.get("active_flows_count", 0):
            side_effects.append("appended: vortex.value_flows")
        if after.get("sovereignty_credits_count", 0) > before.get("sovereignty_credits_count", 0):
            side_effects.append("appended: ssb.sovereignty_credits")
        if before.get("ssb_balance") != after.get("ssb_balance"):
            side_effects.append("mutated: ssb.vault_balance")
        if after.get("dirac_sacrifices_count", 0) > before.get("dirac_sacrifices_count", 0):
            side_effects.append("appended: vortex.dirac_sacrifices")

        measurement = self._build_measurement(orch, status)

        return TickResult(
            source=self.name,
            phase_before=before.get("phase"),
            phase_after=after.get("phase"),
            state_delta=state_delta,
            events=events,
            warnings=warnings,
            errors=[],
            duration_ms=duration_ms,
            deterministic=False,
            tick_id=ctx.tick_id,
            correlation_id=ctx.correlation_id,
            side_effects=side_effects,
            measurement=measurement,
        )

    def current_phase(self) -> Optional[str]:
        try:
            return _safe_phase(self._resolve())
        except Exception:
            return None

    def supports_dry_run(self) -> bool:
        """C1.1-B paso 1: no soporta dry-run real."""
        return False
