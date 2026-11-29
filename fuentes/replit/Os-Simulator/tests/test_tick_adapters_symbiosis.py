"""Tests para SymbiosisPulseTickAdapter (UnifiedTick C1.1-C-4B).

Cubre:
- Import limpio (no Flask/DB/sockets).
- isinstance(adapter, TickSource).
- Declaraciones (name/dimension/deterministic/is_observer).
- tick(ctx) → TickResult, traceability.
- phase_before/after en mismo dominio (rhythm).
- measurement con claves reales (bpm/strength/resonance/
  pulse_history_count/rhythm_irregular).
- state_delta refleja cambio en pulse_history.
- side_effects con append/mutation respaldado por diff.
- dry_run NO muta pulse_history ni state_history.
- Test contractual: GET-mutador denunciado por is_observer=False.
- Snapshot/restore de pulse_history para aislamiento.
"""
from __future__ import annotations

import importlib
import sys
import unittest
import uuid
from datetime import datetime, timezone

from aeth3r_core.tick.protocol import TickContext, TickResult, TickSource


def _make_ctx(*, dry_run: bool = False) -> TickContext:
    return TickContext(
        tick_id=uuid.uuid4().hex,
        timestamp=datetime.now(timezone.utc),
        source="symbiosis_pulse",
        correlation_id="corr-symbiosis-test",
        dry_run=dry_run,
        inputs={},
    )


class _GrammarSnapshot:
    """Snapshot/restore del singleton grammar+symbiosis para aislar
    los tests del estado global."""
    def __init__(self):
        from aeth3r_core.L0_physical.hardware_symbiosis import get_grammar
        self.grammar = get_grammar()
        self._pulse_history = list(self.grammar.pulse_history)
        self._intent_buffer = list(self.grammar.intent_buffer)
        sym = self.grammar.symbiosis
        self._state_history = list(sym.state_history)
        self._last_state = sym.last_state

    def restore(self):
        self.grammar.pulse_history = list(self._pulse_history)
        self.grammar.intent_buffer = list(self._intent_buffer)
        sym = self.grammar.symbiosis
        sym.state_history = list(self._state_history)
        sym.last_state = self._last_state


class TestSymbiosisAdapterImportClean(unittest.TestCase):
    def test_no_flask_or_db_pulled(self):
        mod_name = "aeth3r_core.tick.adapters.symbiosis"
        if mod_name in sys.modules:
            del sys.modules[mod_name]
        before = set(sys.modules.keys())
        importlib.import_module(mod_name)
        new = set(sys.modules.keys()) - before
        forbidden = ("flask_socketio", "socketio", "psycopg2")
        offenders = [m for m in new if any(s in m for s in forbidden)]
        self.assertEqual(offenders, [])


class TestSymbiosisAdapter(unittest.TestCase):
    def setUp(self):
        from aeth3r_core.tick.adapters.symbiosis import (
            SymbiosisPulseTickAdapter,
        )
        self.AdapterCls = SymbiosisPulseTickAdapter
        self.adapter = SymbiosisPulseTickAdapter()
        self.snap = _GrammarSnapshot()

    def tearDown(self):
        self.snap.restore()

    def test_isinstance_ticksource(self):
        self.assertIsInstance(self.adapter, TickSource)

    def test_declarations(self):
        self.assertEqual(self.adapter.name, "symbiosis_pulse")
        self.assertEqual(self.adapter.dimension, "symbiotic_signal")
        self.assertFalse(self.adapter.deterministic)
        self.assertFalse(self.adapter.is_observer)

    def test_tick_returns_tickresult(self):
        res = self.adapter.tick(_make_ctx())
        self.assertIsInstance(res, TickResult)

    def test_traceability_preserved(self):
        ctx = _make_ctx()
        res = self.adapter.tick(ctx)
        self.assertEqual(res.tick_id, ctx.tick_id)
        self.assertEqual(res.correlation_id, ctx.correlation_id)
        self.assertEqual(res.source, "symbiosis_pulse")

    def test_phase_uses_rhythm_domain(self):
        """phase_before/after deben ser None | 'regular' | 'irregular'."""
        valid = {None, "regular", "irregular"}
        res = self.adapter.tick(_make_ctx())
        self.assertIn(res.phase_before, valid)
        self.assertIn(res.phase_after, valid)

    def test_phase_before_none_if_no_prior_state(self):
        """Si last_state es None pre-tick, phase_before debe ser None."""
        self.snap.grammar.symbiosis.last_state = None
        res = self.adapter.tick(_make_ctx())
        self.assertIsNone(res.phase_before)
        # post-tick, last_state existe → phase_after debe ser str
        self.assertIn(res.phase_after, {"regular", "irregular"})

    def test_measurement_has_real_keys(self):
        res = self.adapter.tick(_make_ctx())
        # Estas claves SIEMPRE deben estar (read_pulse las garantiza
        # en su payload + pulse_history_count del snapshot).
        for k in ("bpm", "strength", "resonance",
                  "pulse_history_count", "rhythm_irregular"):
            self.assertIn(k, res.measurement, f"falta {k}")
            self.assertIsInstance(res.measurement[k], float)
        self.assertIn(res.measurement["rhythm_irregular"], (0.0, 1.0))

    def test_state_delta_reflects_pulse_history_growth(self):
        # Pre-condición: limpiar pulse_history para forzar count=0 → 1.
        self.snap.grammar.pulse_history = []
        res = self.adapter.tick(_make_ctx())
        self.assertEqual(
            res.state_delta.get("pulse_history_count_before"), 0
        )
        self.assertEqual(
            res.state_delta.get("pulse_history_count_after"), 1
        )
        self.assertIn("last_pulse_timestamp_after", res.state_delta)
        self.assertIsNotNone(res.state_delta["last_pulse_timestamp_after"])

    def test_side_effects_includes_pulse_history_append(self):
        self.snap.grammar.pulse_history = []
        res = self.adapter.tick(_make_ctx())
        self.assertIn(
            "appended: grammar.pulse_history", res.side_effects
        )
        # sentir_cuerpo siempre añade a state_history y reemplaza
        # last_state.
        self.assertIn(
            "appended: symbiosis.state_history", res.side_effects
        )
        self.assertIn(
            "mutated: symbiosis.last_state", res.side_effects
        )

    def test_side_effects_trim_when_history_at_max(self):
        """Cuando pulse_history ya está en el límite (60), append +
        trim deja count == 60 → side_effects debe declarar tanto
        append como mutated (trim activo)."""
        self.snap.grammar.pulse_history = [0.0] * 60
        res = self.adapter.tick(_make_ctx())
        self.assertEqual(
            res.state_delta.get("pulse_history_count_before"), 60,
        ) if "pulse_history_count_before" in res.state_delta else None
        # Aunque el count no cambia (60→60), declaramos ambos efectos.
        self.assertIn(
            "appended: grammar.pulse_history", res.side_effects
        )
        self.assertIn(
            "mutated: grammar.pulse_history", res.side_effects
        )

    def test_dry_run_does_not_mutate(self):
        ph_before = list(self.snap.grammar.pulse_history)
        sh_before = list(self.snap.grammar.symbiosis.state_history)
        ls_before = self.snap.grammar.symbiosis.last_state

        res = self.adapter.tick(_make_ctx(dry_run=True))

        self.assertEqual(
            self.snap.grammar.pulse_history, ph_before,
            "dry_run NO debe mutar pulse_history"
        )
        self.assertEqual(
            self.snap.grammar.symbiosis.state_history, sh_before,
            "dry_run NO debe mutar state_history"
        )
        self.assertIs(
            self.snap.grammar.symbiosis.last_state, ls_before,
            "dry_run NO debe reemplazar last_state"
        )
        self.assertIn("dry_run_not_supported_yet", res.warnings)
        self.assertEqual(res.side_effects, [])
        self.assertEqual(res.state_delta, {})

    def test_pulse_read_event_present(self):
        res = self.adapter.tick(_make_ctx())
        pulse_events = [
            e for e in res.events if e.get("type") == "PULSE_READ"
        ]
        self.assertEqual(len(pulse_events), 1)
        ev = pulse_events[0]
        self.assertEqual(ev["source"], "symbiosis_pulse")
        for k in ("bpm", "strength", "rhythm", "resonance"):
            self.assertIn(k, ev["payload"])
        import json
        json.dumps(ev)  # serializable

    def test_current_phase_does_not_mutate(self):
        ph_before = list(self.snap.grammar.pulse_history)
        sh_before = list(self.snap.grammar.symbiosis.state_history)
        _ = self.adapter.current_phase()
        self.assertEqual(self.snap.grammar.pulse_history, ph_before)
        self.assertEqual(
            self.snap.grammar.symbiosis.state_history, sh_before
        )


class TestSymbiosisForensicHardeningSaturation(unittest.TestCase):
    """Hardening del code review C-4B: en saturación (pre_count==60 o
    state_history_count==100), el diff de count no distingue trim real
    vs no-op silencioso. El adapter cruza count con last_pulse_timestamp
    y last_state_history_id para evitar falso positivo forense.
    """

    def setUp(self):
        from aeth3r_core.tick.adapters.symbiosis import (
            SymbiosisPulseTickAdapter,
        )
        self.adapter = SymbiosisPulseTickAdapter()
        self.snap = _GrammarSnapshot()

    def tearDown(self):
        self.snap.restore()

    def test_silent_failure_at_pulse_history_saturation_no_false_positive(self):
        """Si pre_count==60 y un read_pulse falso (no-op) deja count==60
        Y last_pulse_timestamp idéntico → adapter NO declara
        appended/mutated y emite warning."""
        from unittest import mock
        # Pre-condición: saturado y con timestamp conocido.
        self.snap.grammar.pulse_history = [123.0] * 60
        self.assertEqual(len(self.snap.grammar.pulse_history), 60)

        # Mock: read_pulse retorna payload pero NO toca pulse_history
        # ni dispara sentir_cuerpo. Simula bug aguas abajo.
        fake_payload = {
            "bpm": 60.0, "strength": 0.5,
            "rhythm": "regular", "resonance": 0.5,
        }
        with mock.patch.object(
            self.snap.grammar, "read_pulse",
            return_value=fake_payload,
        ):
            res = self.adapter.tick(_make_ctx())

        self.assertNotIn(
            "appended: grammar.pulse_history", res.side_effects,
            "saturación + no-op silencioso NO debe declarar append"
        )
        self.assertNotIn(
            "mutated: grammar.pulse_history", res.side_effects,
            "saturación + no-op silencioso NO debe declarar mutated"
        )
        self.assertIn(
            "symbiosis_pulse_history_unchanged", res.warnings,
            "warning forense debe emitirse en saturación silenciosa"
        )

    def test_real_tick_at_saturation_declares_append_and_mutated(self):
        """Si pre_count==60 y el tick real ocurre, last_pulse_timestamp
        cambia → adapter declara append + mutated honestamente."""
        self.snap.grammar.pulse_history = [123.0] * 60
        res = self.adapter.tick(_make_ctx())
        self.assertIn(
            "appended: grammar.pulse_history", res.side_effects
        )
        self.assertIn(
            "mutated: grammar.pulse_history", res.side_effects
        )
        self.assertNotIn(
            "symbiosis_pulse_history_unchanged", res.warnings
        )

    def test_state_history_saturated_uses_last_id(self):
        """Cuando state_history==100, el diff de count no detecta
        append+trim. El adapter usa id() del último elemento para
        confirmar el cambio."""
        sym = self.snap.grammar.symbiosis
        # Llenar a 100 con instancias distintas.
        from aeth3r_core.L0_physical.hardware_symbiosis import BiometricState
        sym.state_history = [BiometricState() for _ in range(100)]
        self.assertEqual(len(sym.state_history), 100)
        old_last_id = id(sym.state_history[-1])

        res = self.adapter.tick(_make_ctx())

        # Tras el tick: count sigue 100 pero last id cambió.
        self.assertEqual(len(sym.state_history), 100)
        self.assertNotEqual(id(sym.state_history[-1]), old_last_id)
        # Adapter debe haber declarado append + mutated.
        self.assertIn(
            "appended: symbiosis.state_history", res.side_effects
        )
        self.assertIn(
            "mutated: symbiosis.state_history", res.side_effects
        )


class TestSymbiosisGetMutatorAnomaly(unittest.TestCase):
    """Test contractual: GET /api/symbiosis/pulse parece lectura pero
    muta. El adapter denuncia esto declarando is_observer=False y
    con side_effects no vacíos cuando ocurre el tick real.
    """

    def setUp(self):
        from aeth3r_core.tick.adapters.symbiosis import (
            SymbiosisPulseTickAdapter,
        )
        self.adapter = SymbiosisPulseTickAdapter()
        self.snap = _GrammarSnapshot()

    def tearDown(self):
        self.snap.restore()

    def test_get_mutator_denounced(self):
        self.assertFalse(self.adapter.is_observer)
        self.snap.grammar.pulse_history = []
        res = self.adapter.tick(_make_ctx())
        # Real tick debe tener side_effects que respalden la denuncia.
        self.assertGreater(
            len(res.side_effects), 0,
            "GET-mutador debe declarar side_effects reales tras tick"
        )
        self.assertIn(
            "appended: grammar.pulse_history", res.side_effects,
            "el side_effect canónico del GET-mutador debe estar"
        )


if __name__ == "__main__":
    unittest.main()
