"""
Tests del invariante observer del UnifiedTick (cierre formal de
decisión §C1.1-C-A).

Formaliza la regla del Protocol §6 invariante #8:

    is_observer=True  ⇒  state_delta == {} ∧ side_effects == []

NO toca adapters reales. Usa dos dummies:

- DummyObserverAdapter: declara is_observer=True; valida la invariante.
- DummyMutatorAdapter:  declara is_observer=False; valida que la
  variante mutadora SÍ puede declarar state_delta y side_effects.

Un tercer test confirma que `KronosTickAdapter.is_observer is False`
sigue capturado (regresión viva).
"""

import unittest
from datetime import datetime, timezone
from typing import Optional

from aeth3r_core.tick import TickContext, TickResult, TickSource


def _ctx(source: str, *, dry_run: bool = False) -> TickContext:
    return TickContext(
        tick_id=f"test-{source}-001",
        timestamp=datetime.now(timezone.utc),
        source=source,
        dry_run=dry_run,
    )


class DummyObserverAdapter:
    """Adapter mínimo que respeta la invariante observer."""

    name: str = "dummy_observer"
    dimension: str = "test_observation"
    deterministic: bool = True
    is_observer: bool = True

    def __init__(self, *, with_event: bool = False) -> None:
        self._with_event = with_event

    def tick(self, ctx: TickContext) -> TickResult:
        events = []
        if self._with_event:
            events.append({
                "type": "PHASE_REPORT",
                "source": self.name,
                "phase_before": "STABLE",
                "phase_after": "STABLE",
            })
        return TickResult(
            source=self.name,
            phase_before="STABLE",
            phase_after="STABLE",
            state_delta={},
            side_effects=[],
            measurement={"observed_value": 42.0},
            events=events,
            tick_id=ctx.tick_id,
            correlation_id=ctx.correlation_id,
            deterministic=True,
        )

    def current_phase(self) -> Optional[str]:
        return "STABLE"

    def supports_dry_run(self) -> bool:
        return True


class DummyMutatorAdapter:
    """Adapter mínimo mutador que cumple la variante is_observer=False."""

    name: str = "dummy_mutator"
    dimension: str = "test_mutation"
    deterministic: bool = False
    is_observer: bool = False

    def __init__(self) -> None:
        self._counter = 0

    def tick(self, ctx: TickContext) -> TickResult:
        before = self._counter
        if not ctx.dry_run:
            self._counter += 1
        after = self._counter
        return TickResult(
            source=self.name,
            phase_before=f"count_{before}",
            phase_after=f"count_{after}",
            state_delta=(
                {} if ctx.dry_run
                else {"counter": {"before": before, "after": after}}
            ),
            side_effects=(
                [] if ctx.dry_run
                else ["mutated: dummy_mutator.counter"]
            ),
            measurement={"counter": float(after)},
            warnings=["dry_run_not_supported_yet"] if ctx.dry_run else [],
            tick_id=ctx.tick_id,
            correlation_id=ctx.correlation_id,
            deterministic=False,
        )

    def current_phase(self) -> Optional[str]:
        return f"count_{self._counter}"

    def supports_dry_run(self) -> bool:
        return False


def _assert_observer_invariant(test_case: unittest.TestCase, adapter, ctx):
    """
    Helper de enforcement: si adapter.is_observer es True, su TickResult
    DEBE cumplir state_delta={} y side_effects=[].
    """
    res = adapter.tick(ctx)
    test_case.assertIsInstance(res, TickResult)
    if getattr(adapter, "is_observer", False):
        test_case.assertEqual(
            res.state_delta, {},
            f"{adapter.name}: is_observer=True pero state_delta no vacío: "
            f"{res.state_delta}",
        )
        test_case.assertEqual(
            res.side_effects, [],
            f"{adapter.name}: is_observer=True pero side_effects no vacíos: "
            f"{res.side_effects}",
        )
    return res


class TestObserverInvariantDummyObserver(unittest.TestCase):

    def test_dummy_observer_satisfies_protocol(self):
        adapter = DummyObserverAdapter()
        self.assertIsInstance(adapter, TickSource)

    def test_observer_state_delta_is_empty(self):
        adapter = DummyObserverAdapter()
        res = _assert_observer_invariant(self, adapter, _ctx("dummy_observer"))
        self.assertEqual(res.state_delta, {})

    def test_observer_side_effects_are_empty(self):
        adapter = DummyObserverAdapter()
        res = _assert_observer_invariant(self, adapter, _ctx("dummy_observer"))
        self.assertEqual(res.side_effects, [])

    def test_observer_can_return_measurement(self):
        adapter = DummyObserverAdapter()
        res = adapter.tick(_ctx("dummy_observer"))
        self.assertIn("observed_value", res.measurement)
        self.assertEqual(res.measurement["observed_value"], 42.0)

    def test_observer_can_emit_phase_report_event(self):
        adapter = DummyObserverAdapter(with_event=True)
        res = _assert_observer_invariant(self, adapter, _ctx("dummy_observer"))
        phase_reports = [e for e in res.events if e.get("type") == "PHASE_REPORT"]
        self.assertEqual(len(phase_reports), 1)
        self.assertEqual(phase_reports[0]["source"], "dummy_observer")

    def test_observer_invariant_violation_is_caught_by_helper(self):
        """
        Sanity: si fabricamos un adapter mentiroso (is_observer=True con
        state_delta no vacío), el helper detecta la violación.
        """

        class LiarObserver(DummyObserverAdapter):
            def tick(self, ctx):
                return TickResult(
                    source=self.name,
                    phase_before="STABLE",
                    phase_after="STABLE",
                    state_delta={"forbidden": 1},
                    side_effects=["mutated: forbidden"],
                    tick_id=ctx.tick_id,
                )

        with self.assertRaises(AssertionError):
            _assert_observer_invariant(self, LiarObserver(), _ctx("liar"))


class TestObserverInvariantDummyMutator(unittest.TestCase):

    def test_dummy_mutator_satisfies_protocol(self):
        adapter = DummyMutatorAdapter()
        self.assertIsInstance(adapter, TickSource)

    def test_mutator_can_declare_state_delta_and_side_effects(self):
        adapter = DummyMutatorAdapter()
        res = adapter.tick(_ctx("dummy_mutator"))
        self.assertNotEqual(res.state_delta, {})
        self.assertGreater(len(res.side_effects), 0)
        self.assertIn("counter", res.state_delta)
        self.assertIn("mutated: dummy_mutator.counter", res.side_effects)

    def test_mutator_invariant_helper_does_not_block_mutator(self):
        """is_observer=False: la invariante no aplica, todo permitido."""
        adapter = DummyMutatorAdapter()
        res = _assert_observer_invariant(self, adapter, _ctx("dummy_mutator"))
        self.assertNotEqual(res.state_delta, {})


class TestKronosObserverDeclarationRegression(unittest.TestCase):
    """
    Regresión viva: KronosTickAdapter NO debe declararse observer
    mientras envuelva `KronoSync.get_state()` que muta.
    """

    def test_kronos_adapter_is_not_observer(self):
        from aeth3r_core.tick.adapters import KronosTickAdapter
        adapter = KronosTickAdapter()
        self.assertFalse(
            adapter.is_observer,
            "KronosTickAdapter.is_observer DEBE ser False mientras "
            "envuelva get_state() que muta. Cambiar a True sin separar "
            "KronosPhaseObserver violaría la invariante observer.",
        )


if __name__ == "__main__":
    unittest.main()
