"""
SymbiosisPulseTickAdapter — UnifiedTick C1.1-C-4B

Envuelve `UniversalGrammar.read_pulse()` (aeth3r_core/L0_physical/
hardware_symbiosis.py:281), función real de `GET /api/symbiosis/pulse`.

ANOMALÍA REST DENUNCIADA: el endpoint es `GET` pero la función muta.
Análoga a `GET /api/kronos/tick`. Mutaciones encadenadas:
- `grammar.pulse_history.append(time.time())` + trim a 60.
- `grammar.symbiosis.sentir_cuerpo()` invoca `_record_state` que
  añade a `symbiosis.state_history` y actualiza `symbiosis.last_state`.

Por tanto `is_observer=False` (denuncia honesta). Para C2: cuando se
añada `POST /api/tick/symbiosis`, el GET puede degradarse a alias o
deprecarse.

Decisiones cerradas:
- `name = "symbiosis_pulse"`
- `dimension = "symbiotic_signal"` (biométrico L0; único en el sistema)
- `deterministic = False` (random + time en BiometricState.timestamp)
- `is_observer = False` (cadena de mutación encadenada)
- `phase = rhythm` enum-like ("regular" | "irregular") derivable
  pre-tick desde `last_state.calculate_stress()` si existe.
- Verbo nuevo NO añadido — sentir_cuerpo muta, así que se declara
  como `appended/mutated`, no como `read:`.

Cero modificación a hardware_symbiosis.py. Cero modificación al
endpoint. Cero scheduler.
"""
from __future__ import annotations

import time
from typing import Any, Dict, List, Optional, Tuple

from aeth3r_core.tick.protocol import TickContext, TickResult


def _resolve_grammar() -> Optional[Any]:
    """Lazy resolve del singleton UniversalGrammar."""
    try:
        from aeth3r_core.L0_physical.hardware_symbiosis import get_grammar
        return get_grammar()
    except Exception:
        return None


def _derive_rhythm_from_state(state: Any) -> Optional[str]:
    """Espejo de la lógica de `read_pulse` (líneas 286-291 del módulo):
    rhythm = 'regular' si stress < 0.5 else 'irregular'.
    Devuelve None si state no es derivable.
    """
    if state is None:
        return None
    try:
        stress = state.calculate_stress()
        return "regular" if stress < 0.5 else "irregular"
    except Exception:
        return None


def _snapshot_grammar(grammar: Any) -> Dict[str, Any]:
    """Snapshot pre/post-tick para diff. Solo lectura."""
    snap: Dict[str, Any] = {
        "pulse_history_count": 0,
        "last_pulse_timestamp": None,
        "state_history_count": 0,
        "last_state_id": None,
        "rhythm": None,
    }
    if grammar is None:
        return snap
    try:
        ph = getattr(grammar, "pulse_history", None) or []
        snap["pulse_history_count"] = len(ph)
        snap["last_pulse_timestamp"] = ph[-1] if ph else None
    except Exception:
        pass
    sym = getattr(grammar, "symbiosis", None)
    if sym is not None:
        try:
            sh = getattr(sym, "state_history", None) or []
            snap["state_history_count"] = len(sh)
            # last_state_history_id permite detectar append+trim en
            # saturación (100→100) sin depender solo del count.
            snap["last_state_history_id"] = id(sh[-1]) if sh else None
        except Exception:
            snap["last_state_history_id"] = None
        try:
            ls = getattr(sym, "last_state", None)
            # id() del objeto identifica si last_state cambió de instancia.
            snap["last_state_id"] = id(ls) if ls is not None else None
            snap["rhythm"] = _derive_rhythm_from_state(ls)
        except Exception:
            pass
    else:
        snap["last_state_history_id"] = None
    return snap


def _build_measurement(
    pulse_payload: Optional[Dict[str, Any]],
    post_snap: Dict[str, Any],
) -> Dict[str, float]:
    """measurement con claves reales. NO inventar."""
    measurement: Dict[str, float] = {}
    if pulse_payload:
        for key in ("bpm", "strength", "resonance"):
            if key in pulse_payload:
                try:
                    measurement[key] = float(pulse_payload[key])
                except (TypeError, ValueError):
                    pass
        if "rhythm" in pulse_payload:
            measurement["rhythm_irregular"] = float(
                1 if pulse_payload["rhythm"] == "irregular" else 0
            )
    measurement["pulse_history_count"] = float(
        post_snap.get("pulse_history_count", 0)
    )
    return measurement


def _build_state_delta(
    pre: Dict[str, Any], post: Dict[str, Any]
) -> Dict[str, Any]:
    """Diff observable. Solo claves que realmente cambiaron + claves
    cuyo valor "after" no se podría reconstruir sin el snapshot
    (status_after-style explícito según spec §6).
    """
    delta: Dict[str, Any] = {}
    if pre.get("pulse_history_count") != post.get("pulse_history_count"):
        delta["pulse_history_count_before"] = pre.get("pulse_history_count")
        delta["pulse_history_count_after"] = post.get("pulse_history_count")
    if pre.get("last_pulse_timestamp") != post.get("last_pulse_timestamp"):
        delta["last_pulse_timestamp_after"] = post.get("last_pulse_timestamp")
    if pre.get("rhythm") != post.get("rhythm"):
        delta["rhythm_before"] = pre.get("rhythm")
        delta["rhythm_after"] = post.get("rhythm")
    # state_history del symbiosis subyacente puede crecer o trim a 100.
    if pre.get("state_history_count") != post.get("state_history_count"):
        delta["symbiosis_state_history_count_before"] = pre.get(
            "state_history_count"
        )
        delta["symbiosis_state_history_count_after"] = post.get(
            "state_history_count"
        )
    # last_state es nueva instancia tras sentir_cuerpo.
    if pre.get("last_state_id") != post.get("last_state_id"):
        delta["symbiosis_last_state_replaced"] = True
    return delta


def _build_side_effects(
    pre: Dict[str, Any],
    post: Dict[str, Any],
    pulse_emitted: bool,
) -> List[str]:
    """Solo declarar efectos respaldados por el diff REAL.

    Hardening del code review C-4B: en saturación (count==60 o 100),
    el simple diff de count no distingue trim real vs no-op silencioso.
    Solución: cruzar count con `last_pulse_timestamp` (para
    pulse_history) y `last_state_history_id` (para state_history).
    Solo se declara append/mutated si la evidencia secundaria
    confirma el cambio.
    """
    effects: List[str] = []
    if not pulse_emitted:
        return effects
    pre_count = pre.get("pulse_history_count", 0) or 0
    post_count = post.get("pulse_history_count", 0) or 0
    pre_ts = pre.get("last_pulse_timestamp")
    post_ts = post.get("last_pulse_timestamp")

    if post_count > pre_count:
        effects.append("appended: grammar.pulse_history")
    elif post_count == pre_count and pre_count >= 60:
        # Saturación: append + drop dejaría count igual. Verificar
        # con timestamp para evitar falso positivo silencioso.
        if pre_ts != post_ts and post_ts is not None:
            effects.append("appended: grammar.pulse_history")
            effects.append("mutated: grammar.pulse_history")
        # else: no-op silencioso — NO declarar nada (warning lo
        # emite el caller).

    pre_sh_count = pre.get("state_history_count", 0) or 0
    post_sh_count = post.get("state_history_count", 0) or 0
    pre_sh_id = pre.get("last_state_history_id")
    post_sh_id = post.get("last_state_history_id")

    if post_sh_count > pre_sh_count:
        effects.append("appended: symbiosis.state_history")
    elif (post_sh_count == pre_sh_count and pre_sh_count >= 100
          and pre_sh_id != post_sh_id and post_sh_id is not None):
        # Saturación 100→100: detectado por id del último elemento.
        effects.append("appended: symbiosis.state_history")
        effects.append("mutated: symbiosis.state_history")

    if pre.get("last_state_id") != post.get("last_state_id"):
        effects.append("mutated: symbiosis.last_state")
    return effects


class SymbiosisPulseTickAdapter:
    """TickSource para GET /api/symbiosis/pulse (anomalía REST)."""

    name: str = "symbiosis_pulse"
    dimension: str = "symbiotic_signal"
    deterministic: bool = False
    is_observer: bool = False

    def current_phase(self) -> Optional[str]:
        """Fase actual derivada de last_state si existe.
        Read-only puro: no llama read_pulse ni sentir_cuerpo.
        """
        grammar = _resolve_grammar()
        if grammar is None:
            return None
        sym = getattr(grammar, "symbiosis", None)
        if sym is None:
            return None
        return _derive_rhythm_from_state(getattr(sym, "last_state", None))

    def supports_dry_run(self) -> bool:
        return True

    def tick(self, ctx: TickContext) -> TickResult:
        t0 = time.perf_counter()
        warnings: List[str] = []
        errors: List[str] = []

        grammar = _resolve_grammar()
        if grammar is None:
            duration_ms = (time.perf_counter() - t0) * 1000.0
            errors.append("symbiosis_grammar_not_resolvable")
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

        pre_snap = _snapshot_grammar(grammar)
        phase_before = pre_snap.get("rhythm")

        if ctx.dry_run:
            warnings.append("dry_run_not_supported_yet")
            # measurement parcial: solo lo derivable de last_state SIN
            # llamar read_pulse ni sentir_cuerpo.
            partial_measurement: Dict[str, float] = {}
            partial_measurement["pulse_history_count"] = float(
                pre_snap.get("pulse_history_count", 0)
            )
            duration_ms = (time.perf_counter() - t0) * 1000.0
            return TickResult(
                source=self.name,
                phase_before=phase_before,
                phase_after=phase_before,  # sin tick, no cambia
                state_delta={},
                measurement=partial_measurement,
                events=[],
                warnings=warnings,
                errors=errors,
                duration_ms=duration_ms,
                deterministic=self.deterministic,
                tick_id=ctx.tick_id,
                correlation_id=ctx.correlation_id,
                side_effects=[],
            )

        pulse_payload: Optional[Dict[str, Any]] = None
        pulse_emitted = False
        try:
            pulse_payload = grammar.read_pulse()
            pulse_emitted = True
        except Exception as exc:
            errors.append(
                f"symbiosis_read_pulse_failed: "
                f"{type(exc).__name__}: {exc}"
            )

        post_snap = _snapshot_grammar(grammar)
        phase_after = post_snap.get("rhythm")

        # Verificación forense: si read_pulse no levantó pero el bus
        # interno (pulse_history) no muestra evidencia de cambio,
        # denunciarlo. Cubre AMBOS casos:
        # (a) sub-saturación: count debería subir.
        # (b) saturación: count se queda en 60 pero last_pulse_timestamp
        #     debería cambiar tras append+trim.
        if pulse_emitted:
            pre_count = pre_snap.get("pulse_history_count", 0) or 0
            post_count = post_snap.get("pulse_history_count", 0) or 0
            pre_ts = pre_snap.get("last_pulse_timestamp")
            post_ts = post_snap.get("last_pulse_timestamp")
            unchanged = False
            if post_count > pre_count:
                unchanged = False
            elif pre_count < 60:
                unchanged = (post_count == pre_count)
            else:
                # Saturación: solo cambio de timestamp confirma el tick.
                unchanged = (pre_ts == post_ts)
            if unchanged:
                warnings.append("symbiosis_pulse_history_unchanged")

        measurement = _build_measurement(pulse_payload, post_snap)
        state_delta = _build_state_delta(pre_snap, post_snap)
        side_effects = _build_side_effects(
            pre_snap, post_snap, pulse_emitted
        )

        events: List[Dict[str, Any]] = []
        if pulse_payload and pulse_emitted:
            # PULSE_READ: hecho observable, no acto en bus externo.
            ev_payload: Dict[str, Any] = {}
            for key in ("bpm", "strength", "rhythm", "resonance"):
                if key in pulse_payload:
                    ev_payload[key] = pulse_payload[key]
            events.append({
                "type": "PULSE_READ",
                "source": "symbiosis_pulse",
                "payload": ev_payload,
            })
        if phase_before != phase_after and phase_after is not None:
            events.append({
                "type": "PHASE_REPORT",
                "source": "symbiosis_pulse",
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
