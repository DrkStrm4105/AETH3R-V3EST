"""
TrinityFugaTickAdapter — envuelve `TrinityFuga.process_tick()`.

C1.1-C paso 3 (subgrupo de anomalías). Es el primer `TickSource` donde
aparece explícitamente **bifurcación estructural**:

- División Banach-Tarski: 1 esfera → 2 esferas cuando `saturation > 0.95`
  y `base == 3`.
- Transición soberana de procesos a `ShadowChannel` (La Fuga, base 11).

Por la decisión §C1.1-C-C registrada en spec (cierre tomado en
sesión 2026-05-07): **opción 2 — `branch_events` como estructura
explícita separada de `events`**, NO opción 4 (`branches: List[TickResult]`
recursivo). Razón: hoy UnifiedTick NO modela causalidad multi-rama,
reconciliación, scheduling recursivo ni lineage formal entre
`TickResult`s. Introducir recursión antes de tener consumidor real
(scheduler C2) inflaría el contrato demasiado pronto.

Por tanto en este adapter:

- UN `TickResult`, UNA `phase_after`, UN `state_delta` principal.
- Las bifurcaciones viajan en `state_delta["__branch_events__"]`
  como lista de dicts: `{type, branch_id, phase, ..., selected}`.
  El prefijo `__branch_events__` señala campo **experimental**
  candidato a promoción al Protocol en C2 (cuando exista scheduler).
- NO modifica `aeth3r_core/tick/protocol.py`.

Naturaleza del módulo envuelto:

- `TrinityFuga.process_tick()` MUTA ampliamente: `tick_count`, `groky`
  (fear_history, global_fear, stasis_*), `banach` (saturation, phase,
  spheres, divisions, resonance_field), `dirac` (process_registry pop
  si fuga), `shadow` (shadow_processes, fuga_history).
- Caso STASIS (`fear ≤ 0.01`) → early return: shape devuelto NO incluye
  `modules.banach/dirac/shadow`. Adapter tolera ese shape.
- `get_full_status()` es lectura pura → adapter lo usa en `dry_run`.

Determinismo: NO (`random.uniform` + `datetime.now()` en
`BanachTarskiSphere._create_sphere`).

Observador: NO (`is_observer=False`) — `process_tick()` muta múltiples
estructuras. Coherente con la invariante observer del §6.
"""

from __future__ import annotations

import time
from decimal import Decimal
from typing import Any, Dict, List, Optional

from aeth3r_core.tick.protocol import TickContext, TickResult


def _safe_float(v: Any, default: float = 0.0) -> float:
    try:
        if isinstance(v, Decimal):
            return float(v)
        return float(v)
    except (TypeError, ValueError):
        return default


def _snapshot_trinity(trinity: Any) -> Dict[str, Any]:
    """Lectura pura de campos públicos de los sub-módulos. NO muta."""
    banach = trinity.banach
    groky = trinity.groky
    dirac = trinity.dirac
    shadow = trinity.shadow
    sphere_ids = [s.get("id") for s in (banach.spheres or [])]
    return {
        "tick_count": int(trinity.tick_count),
        "base": int(trinity.current_base),
        "banach": {
            "phase": banach.phase.value,
            "saturation": _safe_float(banach.saturation),
            "spheres_count": len(banach.spheres or []),
            "spheres_ids": sphere_ids,
            "divisions_count": int(banach.divisions_count),
            "total_memory_capacity": _safe_float(banach.total_memory_capacity),
        },
        "groky": {
            "stasis_active": bool(groky.stasis_active),
            "stasis_cycles": int(groky.stasis_cycles),
            "global_fear": _safe_float(groky.global_fear),
            "fear_history_length": len(groky.fear_history or []),
            "apathy_warnings_count": len(groky.apathy_warnings or []),
        },
        "dirac": {
            "active_processes": len(dirac.process_registry),
            "energy_pool": _safe_float(dirac.energy_pool),
            "total_opportunity_lost": _safe_float(dirac.total_opportunity_lost),
            "sacrifices_count": len(dirac.sacrifices or []),
        },
        "shadow": {
            "shadow_count": shadow.get_shadow_count(),
            "total_fuga_events": len(shadow.fuga_history or []),
        },
    }


def _diff(before: Dict[str, Any], after: Dict[str, Any]) -> Dict[str, Any]:
    """Diff superficial top-level + un nivel por sub-módulo."""
    delta: Dict[str, Any] = {}
    for key in ("tick_count", "base"):
        if before.get(key) != after.get(key):
            delta[key] = {"before": before.get(key), "after": after.get(key)}
    for module in ("banach", "groky", "dirac", "shadow"):
        b = before.get(module, {}) or {}
        a = after.get(module, {}) or {}
        sub_delta: Dict[str, Any] = {}
        for k in set(b) | set(a):
            if k == "spheres_ids":
                continue
            if b.get(k) != a.get(k):
                sub_delta[k] = {"before": b.get(k), "after": a.get(k)}
        if sub_delta:
            delta[module] = sub_delta
    return delta


def _build_branch_events(
    before: Dict[str, Any],
    after: Dict[str, Any],
    trinity: Any,
    tick_payload: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """
    Construye `branch_events` (estructura experimental).

    Tipos canónicos en este adapter:
    - `BIFURCATION`: una división Banach-Tarski real ocurrió. Una entrada
      por cada esfera nueva creada en este tick. `selected=True`.
    - `POTENTIAL_BRANCH`: transición de un proceso al ShadowChannel
      (La Fuga). `selected=True` (la rama se materializó).

    NO inventamos ramas potenciales no observadas. Solo lo que ocurrió.
    """
    events: List[Dict[str, Any]] = []

    # Bifurcación estructural: detectar esferas nuevas comparando ids.
    before_ids = set(before.get("banach", {}).get("spheres_ids", []) or [])
    after_ids = after.get("banach", {}).get("spheres_ids", []) or []
    new_ids = [sid for sid in after_ids if sid not in before_ids]

    division_triggered = False
    banach_module_payload = (tick_payload.get("modules", {}) or {}).get("banach", {})
    if banach_module_payload:
        division_triggered = bool(banach_module_payload.get("division_triggered"))

    if new_ids and (
        division_triggered
        or after["banach"]["spheres_count"] > before["banach"]["spheres_count"]
    ):
        # Encontrar esferas reales en banach.spheres por id.
        sphere_lookup = {s["id"]: s for s in trinity.banach.spheres}
        for sid in new_ids:
            sphere = sphere_lookup.get(sid, {})
            resonance = sphere.get("resonance", []) or []
            avg_res = (
                sum(resonance) / len(resonance) if resonance else 0.0
            )
            events.append({
                "type": "BIFURCATION",
                "branch_id": sid,
                "phase": after["banach"]["phase"],
                "sphere_count_after": after["banach"]["spheres_count"],
                "resonance_avg": avg_res,
                "selected": True,
            })

    # Fugas (transición soberana). Diff por shadow_count.
    fuga_delta = (
        after["shadow"]["shadow_count"] - before["shadow"]["shadow_count"]
    )
    if fuga_delta > 0:
        # Identificar pids nuevos en shadow.shadow_processes (heurística:
        # los últimos N en fuga_history). NO inventamos: leemos lo real.
        recent = (trinity.shadow.fuga_history or [])[-fuga_delta:]
        for fuga in recent:
            events.append({
                "type": "POTENTIAL_BRANCH",
                "branch_id": fuga.get("pid"),
                "phase": "NULL_SOVEREIGNTY",
                "coherence_at_fuga": fuga.get("coherence"),
                "selected": True,
            })

    return events


class TrinityFugaTickAdapter:
    """Adapter de `TrinityFuga.process_tick()` a la interfaz `TickSource`.

    Declarado `is_observer=False`, `deterministic=False`. Fase principal
    expuesta es `banach.phase` (estructura más estable y persistente del
    sistema).
    """

    name: str = "trinity-fuga"
    dimension: str = "bifurcation_field"
    deterministic: bool = False
    is_observer: bool = False

    def __init__(self, trinity: Any = None) -> None:
        """
        Args:
            trinity: instancia inyectada de `TrinityFuga`. Si es `None`,
                se resuelve perezosamente vía `get_trinity_fuga()` en
                cada `tick()`.
        """
        self._trinity = trinity

    def _resolve(self) -> Any:
        if self._trinity is not None:
            return self._trinity
        from core.physics.trinity_fuga import get_trinity_fuga
        return get_trinity_fuga()

    def _read_full_status_safely(self, trinity: Any) -> Dict[str, Any]:
        try:
            return dict(trinity.get_full_status())
        except Exception:
            return {}

    def _extract_inputs(self, ctx: TickContext) -> Dict[str, Any]:
        raw = ctx.inputs or {}
        warnings: List[str] = []

        try:
            memory_usage = float(raw.get("memory_usage", 0.5))
        except (TypeError, ValueError):
            memory_usage = 0.5
            warnings.append("invalid_memory_usage_defaulted")

        try:
            fear_signal = Decimal(str(raw.get("fear_signal", 0.5)))
        except Exception:
            fear_signal = Decimal("0.5")
            warnings.append("invalid_fear_signal_defaulted")

        semantic_input = str(raw.get("semantic_input", "") or "")

        return {
            "memory_usage": memory_usage,
            "fear_signal": fear_signal,
            "semantic_input": semantic_input,
            "_warnings": warnings,
        }

    def tick(self, ctx: TickContext) -> TickResult:
        if ctx.dry_run:
            measurement: Dict[str, float] = {}
            phase: Optional[str] = None
            try:
                trinity = self._resolve()
                status = self._read_full_status_safely(trinity)
                banach = status.get("banach", {}) or {}
                groky = status.get("groky", {}) or {}
                dirac = status.get("dirac", {}) or {}
                shadow = status.get("shadow", {}) or {}
                phase = banach.get("phase")
                measurement = {
                    "tick_count": float(status.get("tick", 0)),
                    "base": float(status.get("base", 0)),
                    "saturation": _safe_float(banach.get("saturation")),
                    "spheres_count": float(len(banach.get("spheres", []) or [])),
                    "divisions_count": float(banach.get("divisions", 0)),
                    "total_memory_capacity": _safe_float(
                        banach.get("total_capacity")
                    ),
                    "global_fear": _safe_float(groky.get("global_fear")),
                    "stasis_active": 1.0 if groky.get("stasis_active") else 0.0,
                    "stasis_cycles": float(groky.get("stasis_cycles", 0)),
                    "active_processes": float(dirac.get("active_processes", 0)),
                    "energy_pool": _safe_float(dirac.get("energy_pool")),
                    "shadow_count": float(shadow.get("shadow_count", 0)),
                    "total_fuga_events": float(
                        shadow.get("total_fuga_events", 0)
                    ),
                }
            except Exception:
                pass
            return TickResult(
                source=self.name,
                phase_before=phase,
                phase_after=phase,
                state_delta={"__branch_events__": []},
                warnings=["dry_run_not_supported_yet"],
                duration_ms=0.0,
                deterministic=False,
                tick_id=ctx.tick_id,
                correlation_id=ctx.correlation_id,
                side_effects=[],
                measurement=measurement,
            )

        trinity = self._resolve()
        inputs = self._extract_inputs(ctx)
        warnings: List[str] = list(inputs.pop("_warnings"))

        before_snap = _snapshot_trinity(trinity)

        t0 = time.perf_counter()
        try:
            tick_payload = dict(
                trinity.process_tick(
                    memory_usage=inputs["memory_usage"],
                    fear_signal=inputs["fear_signal"],
                    semantic_input=inputs["semantic_input"],
                ) or {}
            )
        except AttributeError as exc:
            # Bug pre-existente conocido del módulo envuelto:
            # `BanachTarskiSphere.update_saturation` referencia
            # `SpherePhase.RESONANT` que NO existe en el enum
            # `SpherePhase` (sí existe `FugaState.RESONANT` — confusión
            # de enums). Se dispara para `memory_usage in (0.5, 0.85]`.
            # NO se corrige aquí: el adapter NO debe modificar el
            # módulo envuelto. Se emite warning específico identificable
            # para que el scheduler/dashboard lo detecte.
            duration_ms = (time.perf_counter() - t0) * 1000.0
            err_str = str(exc)
            specific_warning = (
                "known_bug_trinity_fuga_resonant_undefined"
                if "RESONANT" in err_str else None
            )
            warnings_with_bug = list(warnings)
            if specific_warning:
                warnings_with_bug.append(specific_warning)
            return TickResult(
                source=self.name,
                phase_before=before_snap["banach"]["phase"],
                phase_after=before_snap["banach"]["phase"],
                state_delta={"__branch_events__": []},
                warnings=warnings_with_bug,
                errors=[
                    f"trinity_fuga_tick_failed: AttributeError: {exc}"
                ],
                duration_ms=duration_ms,
                deterministic=False,
                tick_id=ctx.tick_id,
                correlation_id=ctx.correlation_id,
                side_effects=[],
                measurement={},
            )
        except Exception as exc:
            duration_ms = (time.perf_counter() - t0) * 1000.0
            return TickResult(
                source=self.name,
                phase_before=before_snap["banach"]["phase"],
                phase_after=before_snap["banach"]["phase"],
                state_delta={"__branch_events__": []},
                warnings=warnings,
                errors=[
                    f"trinity_fuga_tick_failed: {type(exc).__name__}: {exc}"
                ],
                duration_ms=duration_ms,
                deterministic=False,
                tick_id=ctx.tick_id,
                correlation_id=ctx.correlation_id,
                side_effects=[],
                measurement={},
            )
        duration_ms = (time.perf_counter() - t0) * 1000.0

        after_snap = _snapshot_trinity(trinity)
        state_delta = _diff(before_snap, after_snap)

        # Branch events (decisión §C1.1-C-C opción 2): viaja como
        # estructura separada dentro de state_delta con prefijo
        # __branch_events__ (experimental, candidato a promoción C2).
        branch_events = _build_branch_events(
            before_snap, after_snap, trinity, tick_payload
        )
        state_delta["__branch_events__"] = branch_events

        # measurement: solo numéricos reales del estado real (post-tick).
        measurement = {
            "tick_count": float(after_snap["tick_count"]),
            "base": float(after_snap["base"]),
            "saturation": after_snap["banach"]["saturation"],
            "spheres_count": float(after_snap["banach"]["spheres_count"]),
            "divisions_count": float(after_snap["banach"]["divisions_count"]),
            "total_memory_capacity": after_snap["banach"]["total_memory_capacity"],
            "global_fear": after_snap["groky"]["global_fear"],
            "stasis_active": (
                1.0 if after_snap["groky"]["stasis_active"] else 0.0
            ),
            "stasis_cycles": float(after_snap["groky"]["stasis_cycles"]),
            "active_processes": float(after_snap["dirac"]["active_processes"]),
            "energy_pool": after_snap["dirac"]["energy_pool"],
            "shadow_count": float(after_snap["shadow"]["shadow_count"]),
            "total_fuga_events": float(after_snap["shadow"]["total_fuga_events"]),
            "branches_emitted": float(len(branch_events)),
        }

        # events: hechos observados (NO ramas estructurales — esos son
        # branch_events). Aquí van phase reports y system state.
        events: List[Dict[str, Any]] = []
        phase_before = before_snap["banach"]["phase"]
        phase_after = after_snap["banach"]["phase"]
        if phase_before != phase_after:
            events.append({
                "type": "PHASE_REPORT",
                "source": "trinity-fuga",
                "phase_before": phase_before,
                "phase_after": phase_after,
                "module": "banach",
            })

        system_state = tick_payload.get("system_state")
        if system_state == "STASIS":
            events.append({
                "type": "STASIS_ACTIVATED",
                "source": "trinity-fuga.groky",
                "stasis_cycles": after_snap["groky"]["stasis_cycles"],
                "global_fear": after_snap["groky"]["global_fear"],
            })

        # side_effects con verbos canónicos (§10).
        side_effects: List[str] = ["mutated: trinity.tick_count"]

        # groky siempre muta: fear_history append + global_fear
        side_effects.append("appended: groky.fear_history")
        side_effects.append("mutated: groky.global_fear")
        if before_snap["groky"]["stasis_active"] != after_snap["groky"]["stasis_active"]:
            side_effects.append("mutated: groky.stasis_active")

        # STASIS hardening (acción #3 code review): si `system_state`
        # falta o está corrupto pero el diff de stasis muestra que SÍ
        # entramos en stasis, no declarar mutaciones de banach/dirac/
        # shadow. La fuente de verdad es el diff real, NO el payload.
        stasis_by_diff = (
            after_snap["groky"]["stasis_active"]
            and not before_snap["groky"]["stasis_active"]
        )
        is_stasis = system_state == "STASIS" or (
            system_state is None and stasis_by_diff
        )
        # Reescribir flag local que controla las ramas de side_effects.
        if is_stasis and system_state != "STASIS":
            warnings.append("stasis_inferred_from_diff_payload_missing_state")
        system_state = "STASIS" if is_stasis else system_state
        if (
            after_snap["groky"]["apathy_warnings_count"]
            > before_snap["groky"]["apathy_warnings_count"]
        ):
            side_effects.append("appended: groky.apathy_warnings")

        # banach solo muta si NO STASIS (early return)
        if system_state != "STASIS":
            side_effects.append("mutated: banach.saturation")
            side_effects.append("mutated: banach.phase")
            side_effects.append("mutated: banach.resonance_field")
            if (
                after_snap["banach"]["spheres_count"]
                > before_snap["banach"]["spheres_count"]
            ):
                side_effects.append("triggered: banach.bifurcation")
                side_effects.append("appended: banach.spheres")
                side_effects.append("mutated: banach.divisions_count")
                side_effects.append("mutated: banach.total_memory_capacity")

            # Fuga(s) detectada(s) por diff de shadow_count
            fuga_delta = (
                after_snap["shadow"]["shadow_count"]
                - before_snap["shadow"]["shadow_count"]
            )
            if fuga_delta > 0:
                side_effects.append("triggered: shadow.fuga_initiation")
                side_effects.append("appended: shadow.shadow_processes")
                side_effects.append("appended: shadow.fuga_history")
                side_effects.append("mutated: dirac.process_registry")

        return TickResult(
            source=self.name,
            phase_before=phase_before,
            phase_after=phase_after,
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
        """Fase del Banach-Tarski como fase principal del sistema."""
        try:
            return self._resolve().banach.phase.value
        except Exception:
            return None

    def supports_dry_run(self) -> bool:
        """No simula sin mutar (random + datetime + side effects)."""
        return False
