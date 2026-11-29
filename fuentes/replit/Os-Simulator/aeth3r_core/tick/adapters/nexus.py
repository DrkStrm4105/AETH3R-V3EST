"""
NexusTickAdapter — envuelve `TemporalNexus.execute_tick()` bajo `TickSource`.

Dimensión: `layer_synchrony` (sincronía entre órganos cuánticos vía
redistribución de energía y emisión de TimeCrystals).

Mapeo Física ↔ Economía ↔ Salud (explícito en `measurement`):
    - Física:   `energy_generated` (output del NX=0 clock).
    - Economía: `total_energy_reserve_before/after`, `total_energy_delta`
                (redistribución entre órganos), `crystals_created`
                (emisión de divisa-NFT de soberanía).
    - Salud:    `health_proxy` = promedio de `resonance_factor` de los
                órganos. **NO es salud clínica**: es proxy de resonancia /
                activación relacional inter-órgano. `resonance_factor`
                crece monótonamente por diseño de
                `QuantumOrgan.receive_compassionate_energy`
                (`*= 1 + energy*0.01`), así que este índice es
                acumulativo y nunca decrece dentro del modelo actual.
                Si no hay órganos, no se reporta (no se inventa).

NO modifica `server.nexus_temporal`. Solo envuelve.

Inputs soportados (`ctx.inputs`):
    compassion_factor: float|int|str-convertible, default 0.5.
    Validación:
        - convertible → se usa.
        - no convertible → fallback 0.5 + warning `compassion_factor_invalid`.
        - fuera de [0.0, 1.0] → clampeado + warning
          `compassion_factor_out_of_range`. El endpoint legacy
          (`/api/nexus-temporal/tick`) NO clampea — divergencia
          documentada igual que en C1.1-A para crystal.

Determinismo:
    `CompassionateNX0Clock.tick()` usa `np.random.random()`. El TimeCrystal
    se firma con `hashlib.sha3_512(json.dumps(clock_state))` y su id
    deriva del clock_state. Por eso `deterministic=False` siempre.

Singleton:
    `server.nexus_temporal` expone `get_temporal_nexus()` que crea/retorna
    un singleton lazy. El adapter acepta `nexus` inyectado o lo resuelve
    via `get_temporal_nexus()` en cada `tick()` (lazy import, no rompe
    hygiene del módulo).

dry_run:
    `execute_tick()` muta `nx0_clock`, todos los `organs[*]`, y appendea
    al `time_crystal_vault`. Sin modo simulación nativo. C1.1-B paso 2:
    warning explícito `dry_run_not_supported_yet`, sin mutar. Sí reporta
    `phase_before=phase_after=clock.phase` (lectura no es mutación).
"""

from __future__ import annotations

import time
from typing import Any, Dict, List, Optional

from aeth3r_core.tick.protocol import TickContext, TickResult


_COMPASSION_DEFAULT = 0.5
_COMPASSION_MIN = 0.0
_COMPASSION_MAX = 1.0


def _resolve_compassion(inputs: Dict[str, Any]) -> tuple:
    """
    Devuelve `(value, warnings)`. Convierte int/float/string convertible
    a float, clampea a [0, 1]. Inválido → 0.5.
    """
    warnings: List[str] = []
    raw = inputs.get("compassion_factor", _COMPASSION_DEFAULT)
    try:
        value = float(raw)
    except (TypeError, ValueError):
        warnings.append(f"compassion_factor_invalid: type={type(raw).__name__}")
        return _COMPASSION_DEFAULT, warnings
    if value < _COMPASSION_MIN:
        warnings.append(
            f"compassion_factor_out_of_range: {value} < {_COMPASSION_MIN}"
        )
        return _COMPASSION_MIN, warnings
    if value > _COMPASSION_MAX:
        warnings.append(
            f"compassion_factor_out_of_range: {value} > {_COMPASSION_MAX}"
        )
        return _COMPASSION_MAX, warnings
    return value, warnings


def _safe_float(v: Any, default: float = 0.0) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def _safe_clock_phase(nexus: Any) -> Optional[float]:
    try:
        clock = getattr(nexus, "nx0_clock", None)
        if clock is None:
            return None
        return float(getattr(clock, "phase", 0.0))
    except Exception:
        return None


def _format_phase(phase: Optional[float]) -> Optional[str]:
    if phase is None:
        return None
    return f"clock_phase={phase:.6f}"


def _snapshot_organs(nexus: Any) -> Dict[str, Dict[str, float]]:
    """Snapshot por órgano: energy_reserve, phase, resonance_factor."""
    snapshot: Dict[str, Dict[str, float]] = {}
    organs = getattr(nexus, "organs", {}) or {}
    for organ_id, organ in organs.items():
        snapshot[organ_id] = {
            "energy_reserve": _safe_float(getattr(organ, "energy_reserve", 0.0)),
            "phase": _safe_float(getattr(organ, "phase", 0.0)),
            "resonance": _safe_float(getattr(organ, "resonance_factor", 0.0)),
        }
    return snapshot


def _diff_organs(
    before: Dict[str, Dict[str, float]],
    after: Dict[str, Dict[str, float]],
) -> Dict[str, Dict[str, Dict[str, float]]]:
    """Diff por órgano. Solo incluye órganos con al menos un cambio."""
    diff: Dict[str, Dict[str, Dict[str, float]]] = {}
    for organ_id in after.keys():
        if organ_id not in before:
            diff[organ_id] = {
                "energy_reserve": {"before": 0.0, "after": after[organ_id]["energy_reserve"], "diff": after[organ_id]["energy_reserve"]},
                "phase": {"before": 0.0, "after": after[organ_id]["phase"]},
                "resonance": {"before": 0.0, "after": after[organ_id]["resonance"]},
            }
            continue
        organ_diff: Dict[str, Dict[str, float]] = {}
        b = before[organ_id]
        a = after[organ_id]
        if b["energy_reserve"] != a["energy_reserve"]:
            organ_diff["energy_reserve"] = {
                "before": b["energy_reserve"],
                "after": a["energy_reserve"],
                "diff": a["energy_reserve"] - b["energy_reserve"],
            }
        if b["phase"] != a["phase"]:
            organ_diff["phase"] = {"before": b["phase"], "after": a["phase"]}
        if b["resonance"] != a["resonance"]:
            organ_diff["resonance"] = {"before": b["resonance"], "after": a["resonance"]}
        if organ_diff:
            diff[organ_id] = organ_diff
    return diff


def _total_energy_reserve(snap: Dict[str, Dict[str, float]]) -> float:
    return sum(v.get("energy_reserve", 0.0) for v in snap.values())


def _avg_resonance(snap: Dict[str, Dict[str, float]]) -> Optional[float]:
    if not snap:
        return None
    values = [v.get("resonance", 0.0) for v in snap.values()]
    return sum(values) / len(values)


class NexusTickAdapter:
    """Adapter del Temporal Nexus a la interfaz `TickSource`."""

    name: str = "nexus"
    dimension: str = "layer_synchrony"
    deterministic: bool = False
    is_observer: bool = False

    def __init__(self, nexus: Any = None) -> None:
        """
        Args:
            nexus: instancia de `TemporalNexus`. Si es None, se resuelve
                   perezosamente via `get_temporal_nexus()` en cada tick.
        """
        self._nexus = nexus

    def _resolve(self) -> Any:
        if self._nexus is not None:
            return self._nexus
        from server.nexus_temporal import get_temporal_nexus
        return get_temporal_nexus()

    def tick(self, ctx: TickContext) -> TickResult:
        if ctx.dry_run:
            try:
                nexus = self._resolve()
                phase = _format_phase(_safe_clock_phase(nexus))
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

        compassion, warnings = _resolve_compassion(ctx.inputs)
        nexus = self._resolve()

        # Snapshots before
        organs_before = _snapshot_organs(nexus)
        clock = getattr(nexus, "nx0_clock", None)
        clock_tick_before = int(getattr(clock, "tick_count", 0)) if clock else 0
        clock_phase_before = _safe_clock_phase(nexus)
        vault_before = len(getattr(nexus, "time_crystal_vault", []) or [])
        total_energy_before = _total_energy_reserve(organs_before)

        t0 = time.perf_counter()
        try:
            tick_result = nexus.execute_tick(compassion)
        except Exception as exc:
            duration_ms = (time.perf_counter() - t0) * 1000.0
            return TickResult(
                source=self.name,
                phase_before=_format_phase(clock_phase_before),
                phase_after=_format_phase(_safe_clock_phase(nexus)),
                state_delta={},
                warnings=warnings,
                errors=[f"execute_tick_failed: {type(exc).__name__}: {exc}"],
                duration_ms=duration_ms,
                deterministic=False,
                tick_id=ctx.tick_id,
                correlation_id=ctx.correlation_id,
                side_effects=[],
                measurement={},
            )
        duration_ms = (time.perf_counter() - t0) * 1000.0

        if not isinstance(tick_result, dict):
            tick_result = {}
            warnings.append("execute_tick_returned_non_dict")

        # Snapshots after
        organs_after = _snapshot_organs(nexus)
        clock_tick_after = int(getattr(clock, "tick_count", 0)) if clock else 0
        clock_phase_after = _safe_clock_phase(nexus)
        vault_after = len(getattr(nexus, "time_crystal_vault", []) or [])
        total_energy_after = _total_energy_reserve(organs_after)

        # state_delta
        state_delta: Dict[str, Any] = {}
        if clock_tick_before != clock_tick_after:
            state_delta["clock_tick"] = {
                "before": clock_tick_before,
                "after": clock_tick_after,
            }
        if clock_phase_before != clock_phase_after:
            state_delta["phase"] = {
                "before": clock_phase_before,
                "after": clock_phase_after,
            }
        if vault_before != vault_after:
            state_delta["time_crystal_vault_count"] = {
                "before": vault_before,
                "after": vault_after,
            }
        organs_diff = _diff_organs(organs_before, organs_after)
        if organs_diff:
            state_delta["organs"] = organs_diff

        # events: el TimeCrystal recién creado (si vino en el resultado).
        events: List[Dict[str, Any]] = []
        crystal_dict = tick_result.get("crystal")
        if isinstance(crystal_dict, dict):
            events.append({"type": "TIME_CRYSTAL_CREATED", **crystal_dict})

        # side_effects
        side_effects = ["mutated: nexus.clock", "mutated: nexus.organs"]
        if vault_after > vault_before:
            side_effects.append("appended: nexus.time_crystal_vault")
        if total_energy_before != total_energy_after:
            side_effects.append("redistributed: nexus.energy_reserves")

        # measurement: Física-Economía-Salud explícito.
        measurement: Dict[str, float] = {
            "energy_generated": _safe_float(tick_result.get("energy_generated", 0.0)),
            "compassion_factor": float(compassion),
            "organs_count": float(len(organs_after)),
            "total_energy_reserve_before": float(total_energy_before),
            "total_energy_reserve_after": float(total_energy_after),
            "total_energy_delta": float(total_energy_after - total_energy_before),
            "crystals_created": float(1 if isinstance(crystal_dict, dict) else 0),
        }
        health = _avg_resonance(organs_after)
        if health is not None:
            measurement["health_proxy"] = float(health)

        return TickResult(
            source=self.name,
            phase_before=_format_phase(clock_phase_before),
            phase_after=_format_phase(clock_phase_after),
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
            return _format_phase(_safe_clock_phase(self._resolve()))
        except Exception:
            return None

    def supports_dry_run(self) -> bool:
        """C1.1-B paso 2: no soporta dry-run real."""
        return False
