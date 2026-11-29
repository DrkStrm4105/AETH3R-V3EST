"""
Tests de integración opcional: TriadicDispatcher ↔ RadikalState (camino C).

Cubre:
  - Comportamiento por defecto (sin attach): dispatcher actúa como antes.
  - Attach: tras N dispatches el historial del wrapper crece.
  - Colapso inminente: se registra evento estructurado en event_log.
  - Callback: se invoca con el evento como dict.
  - Detach: desconecta sin error y posteriores dispatches no actualizan.
  - Validación de tipos en attach (TypeError si no es RadikalState).
  - Robustez: una excepción en la proyección NO rompe el dispatch.
  - Idempotencia API: el packet retornado es el mismo que sin integración.
"""
import unittest
from unittest.mock import patch

from aeth3r_core.radikal_state import RadikalState
from aeth3r_core.radikal_algebra import Radikal
from server.ontological_core import (
    TriadicDispatcher,
    OntologicalNode,
    Phase,
    Layer,
    _project_packet_to_radikal,
)


def _make_packet(polarity: int = 0, layer: Layer = Layer.L4_STATE,
                 phase: Phase = Phase.AXIOM) -> OntologicalNode:
    return OntologicalNode(polarity=polarity, layer=layer, phase=phase, intent="test")


class DispatcherDefaultBehaviorTests(unittest.TestCase):
    """Sin attach, el dispatcher se comporta exactamente como antes."""

    def test_no_radikal_state_by_default(self):
        d = TriadicDispatcher()
        self.assertIsNone(d.radikal_state)
        self.assertIsNone(d.colapso_callback)

    def test_dispatch_works_without_radikal_state(self):
        d = TriadicDispatcher()
        p = _make_packet()
        result = d.dispatch(p)
        # La fase debe haber avanzado una vez (AXIOM → LOGIC)
        self.assertEqual(result.phase, Phase.LOGIC)
        # Solo el evento de transición, no de colapso
        self.assertEqual(len(d.event_log), 1)
        self.assertNotIn("kind", d.event_log[0])  # eventos normales no tienen kind


class AttachDetachTests(unittest.TestCase):
    def test_attach_stores_state(self):
        d = TriadicDispatcher()
        rs = RadikalState(state=Radikal(1, 0, 0, 0))
        d.attach_radikal_state(rs)
        self.assertIs(d.radikal_state, rs)
        self.assertEqual(d.colapso_umbral, 2.0)  # default

    def test_attach_with_custom_umbral(self):
        d = TriadicDispatcher()
        rs = RadikalState(state=Radikal(1, 0, 0, 0))
        d.attach_radikal_state(rs, umbral=0.5)
        self.assertEqual(d.colapso_umbral, 0.5)

    def test_attach_rejects_non_radikalstate(self):
        d = TriadicDispatcher()
        with self.assertRaises(TypeError):
            d.attach_radikal_state("not a radikal state")
        with self.assertRaises(TypeError):
            d.attach_radikal_state(Radikal(1, 0, 0, 0))  # un Radikal, no un State

    def test_attach_rejects_non_positive_umbral(self):
        d = TriadicDispatcher()
        rs = RadikalState(state=Radikal(1, 0, 0, 0))
        with self.assertRaises(ValueError):
            d.attach_radikal_state(rs, umbral=0)
        with self.assertRaises(ValueError):
            d.attach_radikal_state(rs, umbral=-1.0)

    def test_detach_clears_state(self):
        d = TriadicDispatcher()
        rs = RadikalState(state=Radikal(1, 0, 0, 0))
        d.attach_radikal_state(rs, callback=lambda e: None)
        d.detach_radikal_state()
        self.assertIsNone(d.radikal_state)
        self.assertIsNone(d.colapso_callback)


class HistoryGrowthTests(unittest.TestCase):
    """Con attach, el historial de torsión del wrapper crece tras dispatches."""

    def test_history_grows_after_multiple_dispatches(self):
        d = TriadicDispatcher()
        rs = RadikalState(state=Radikal(1, 0, 0, 0))
        d.attach_radikal_state(rs)
        # Tres dispatches con packets distintos (signatures distintas → Radikals distintos)
        for i in range(3):
            d.dispatch(_make_packet(polarity=(i - 1)))
        # Los 3 dispatches deberían haber añadido torsión al historial
        # (state inicial NO es void, por lo que TODAS cuentan).
        self.assertEqual(len(rs.historial_torsion), 3)

    def test_packet_returned_unchanged_when_attached(self):
        # El returno del dispatch debe ser idéntico con o sin attach.
        d = TriadicDispatcher()
        rs = RadikalState(state=Radikal(1, 0, 0, 0))
        d.attach_radikal_state(rs)
        p = _make_packet(polarity=1, layer=Layer.L7_METAKERNEL)
        result = d.dispatch(p)
        self.assertEqual(result.id, p.id)
        self.assertEqual(result.phase, Phase.LOGIC)  # avanzó una fase
        self.assertEqual(result.polarity, 1)


class ColapsoEventTests(unittest.TestCase):
    """Cuando colapso_inminente=True, se registra evento estructurado."""

    def test_colapso_event_logged_with_low_umbral(self):
        d = TriadicDispatcher()
        rs = RadikalState(state=Radikal(1, 1, 1, 1))  # state no trivial
        d.attach_radikal_state(rs, umbral=0.0001)  # umbral micro → casi todo dispara
        d.dispatch(_make_packet(polarity=1))
        # Debe haber al menos un evento de colapso en el log.
        colapso_events = [e for e in d.event_log if e.get("kind") == "colapso_inminente"]
        self.assertGreaterEqual(len(colapso_events), 1)
        e = colapso_events[0]
        # Estructura del evento
        for k in ("packet_id", "phase", "polarity", "torsion",
                  "umbral", "coherencia", "timestamp"):
            self.assertIn(k, e)
        self.assertEqual(e["umbral"], 0.0001)

    def test_no_colapso_with_high_umbral(self):
        d = TriadicDispatcher()
        rs = RadikalState(state=Radikal(1, 0, 0, 0))
        d.attach_radikal_state(rs, umbral=1e9)  # umbral inalcanzable
        d.dispatch(_make_packet(polarity=1))
        colapso_events = [e for e in d.event_log if e.get("kind") == "colapso_inminente"]
        self.assertEqual(colapso_events, [])


class CallbackTests(unittest.TestCase):
    def test_callback_invoked_on_colapso(self):
        d = TriadicDispatcher()
        rs = RadikalState(state=Radikal(1, 1, 1, 1))
        captured = []

        def cb(evento):
            captured.append(evento)

        d.attach_radikal_state(rs, umbral=0.0001, callback=cb)
        d.dispatch(_make_packet(polarity=1))
        self.assertGreaterEqual(len(captured), 1)
        self.assertEqual(captured[0]["kind"], "colapso_inminente")

    def test_callback_exception_does_not_break_dispatch(self):
        d = TriadicDispatcher()
        rs = RadikalState(state=Radikal(1, 1, 1, 1))

        def cb(evento):
            raise RuntimeError("callback intencionalmente roto")

        d.attach_radikal_state(rs, umbral=0.0001, callback=cb)
        # No debe propagar la excepción del callback
        result = d.dispatch(_make_packet(polarity=1))
        self.assertEqual(result.phase, Phase.LOGIC)


class RobustnessTests(unittest.TestCase):
    """Una excepción en la proyección NO debe romper el dispatch."""

    def test_projection_failure_does_not_break_dispatch(self):
        d = TriadicDispatcher()
        rs = RadikalState(state=Radikal(1, 0, 0, 0))
        d.attach_radikal_state(rs)
        # Fuerza un fallo en la proyección monkey-patching el helper.
        with patch("server.ontological_core._project_packet_to_radikal",
                   side_effect=RuntimeError("proyección rota")):
            result = d.dispatch(_make_packet(polarity=1))
            # El dispatch terminó OK
            self.assertEqual(result.phase, Phase.LOGIC)
            # El historial NO creció (la actualización fue saltada)
            self.assertEqual(len(rs.historial_torsion), 0)

    def test_projection_failure_logs_observable_event(self):
        # Hardening del code review: el blindaje no debe ocultar bugs.
        # Cuando la proyección falla, debe quedar un evento estructurado
        # con kind='radikal_projection_error' en event_log.
        d = TriadicDispatcher()
        rs = RadikalState(state=Radikal(1, 0, 0, 0))
        d.attach_radikal_state(rs)
        with patch("server.ontological_core._project_packet_to_radikal",
                   side_effect=RuntimeError("proyección rota intencionalmente")):
            d.dispatch(_make_packet(polarity=1))
        errors = [e for e in d.event_log if e.get("kind") == "radikal_projection_error"]
        self.assertEqual(len(errors), 1)
        e = errors[0]
        self.assertEqual(e["error_class"], "RuntimeError")
        self.assertIn("proyección rota intencionalmente", e["error_message"])
        for k in ("packet_id", "phase", "timestamp"):
            self.assertIn(k, e)


class ProjectionAdapterTests(unittest.TestCase):
    """El adapter packet→Radikal debe ser determinista y consistente."""

    def test_projection_is_deterministic(self):
        # Mismo packet (mismo signature) → mismo Radikal exacto.
        p = _make_packet()
        r1 = _project_packet_to_radikal(p)
        r2 = _project_packet_to_radikal(p)
        self.assertEqual(r1, r2)

    def test_layer_maps_to_a_coordinate(self):
        for layer in Layer:
            p = _make_packet(layer=layer)
            r = _project_packet_to_radikal(p)
            self.assertEqual(r.a, float(layer.value))

    def test_b_c_d_in_unit_interval(self):
        p = _make_packet()
        r = _project_packet_to_radikal(p)
        for coord in (r.b, r.c, r.d):
            self.assertGreaterEqual(coord, -1.0)
            self.assertLessEqual(coord, 1.0)

    def test_invalid_signature_falls_back_to_zero_bytes(self):
        # signature no-hex: el adapter no debe crashear, usa b'\\x00'*8.
        p = _make_packet()
        p.signature = "not-hex-at-all-zzz"
        r = _project_packet_to_radikal(p)
        # Con bytes 0, _to_signed_unit(0,0) = -1.0
        self.assertAlmostEqual(r.b, -1.0, places=9)
        self.assertAlmostEqual(r.c, -1.0, places=9)
        self.assertAlmostEqual(r.d, -1.0, places=9)

    def test_none_signature_does_not_crash(self):
        # Defensa de tipo: aunque el contrato dice str, signature=None
        # no debe crashear (puede llegar de from_dict si alguien pasa None).
        p = _make_packet()
        p.signature = None  # type: ignore[assignment]
        r = _project_packet_to_radikal(p)
        # Cae a "" → bytes 0 → -1.0 en cada slot.
        self.assertAlmostEqual(r.b, -1.0, places=9)

    def test_short_signature_pads_with_zeros(self):
        # Signature de 2 chars hex (1 byte) se rellena con ceros.
        p = _make_packet()
        p.signature = "ff"  # 1 byte (0xff)
        r = _project_packet_to_radikal(p)
        # Primer byte 0xff, segundos byte rellenado a 0x00 → b = (0xff00/65535)*2-1
        expected_b = ((0xff << 8) | 0x00) / 65535.0 * 2.0 - 1.0
        self.assertAlmostEqual(r.b, expected_b, places=9)
        # Bytes 2..5 son ceros → c y d = -1.0
        self.assertAlmostEqual(r.c, -1.0, places=9)
        self.assertAlmostEqual(r.d, -1.0, places=9)


if __name__ == "__main__":
    unittest.main()
