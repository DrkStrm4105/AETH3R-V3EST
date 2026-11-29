"""
Tests del wiring runtime camino C: TriadicDispatcher ↔ RadikalState (Fase 2).

Cubre el cableado opt-in en `app.py` (NO el dispatcher en si — eso ya esta
cubierto por `tests/test_dispatcher_radikal_integration.py`):

  - Flag OFF (default): init no attachea nada, accesor devuelve None,
    el dispatcher singleton mantiene radikal_state = None.
  - Flag ON: init crea RadikalState con state ONE inicial, lo attachea al
    singleton, accesor lo expone, umbral configurable.
  - Idempotencia: llamar init dos veces NO duplica el wiring.
  - Umbral invalido cae al default 2.0.
  - Tras dispatch real con wiring ON, el historial del wrapper crece y la
    coherencia es float en [0,1].
  - Aislamiento entre tests: setUp/tearDown reinicia el singleton del
    dispatcher y la global _radikal_state_global para evitar fuga de estado.
"""
import unittest

from aeth3r_core.radikal_algebra import Radikal
from aeth3r_core.radikal_state import RadikalState
from server.ontological_core import (
    OntologicalNode, Phase, Layer,
)
import server.ontological_core as oc

import app as app_module


def _reset_singletons():
    """Limpia el singleton del dispatcher y la global de wiring para aislamiento."""
    oc._dispatcher_instance = None
    oc._seed_agent_instance = None
    app_module._radikal_state_global = None


def _make_packet(polarity: int = 0) -> OntologicalNode:
    return OntologicalNode(polarity=polarity, layer=Layer.L4_STATE,
                      phase=Phase.AXIOM, intent="test")


class FlagOffTests(unittest.TestCase):
    def setUp(self):
        _reset_singletons()

    def tearDown(self):
        _reset_singletons()

    def test_init_returns_none_when_flag_off(self):
        rs = app_module.init_radikal_projection(enabled=False)
        self.assertIsNone(rs)

    def test_accessor_returns_none_when_flag_off(self):
        app_module.init_radikal_projection(enabled=False)
        self.assertIsNone(app_module.get_radikal_state_global())

    def test_dispatcher_unaffected_when_flag_off(self):
        app_module.init_radikal_projection(enabled=False)
        self.assertIsNone(oc.get_triadic_dispatcher().radikal_state)


class FlagOnTests(unittest.TestCase):
    def setUp(self):
        _reset_singletons()

    def tearDown(self):
        # Detach explicito por si algo quedo cableado al singleton compartido.
        try:
            oc.get_triadic_dispatcher().detach_radikal_state()
        except Exception:
            pass
        _reset_singletons()

    def test_init_attaches_radikal_state(self):
        rs = app_module.init_radikal_projection(enabled=True, umbral=1.5)
        self.assertIsInstance(rs, RadikalState)
        self.assertIs(oc.get_triadic_dispatcher().radikal_state, rs)

    def test_initial_state_is_one_not_void(self):
        # Debe arrancar en ONE para que la primera transicion mida torsion real,
        # no quede silenciada por la heuristica de bootstrap (prev=void → 0.0).
        rs = app_module.init_radikal_projection(enabled=True)
        self.assertEqual(rs.state, Radikal(1.0, 0.0, 0.0, 0.0))

    def test_umbral_propagated_to_dispatcher(self):
        app_module.init_radikal_projection(enabled=True, umbral=0.7)
        self.assertEqual(oc.get_triadic_dispatcher().colapso_umbral, 0.7)

    def test_idempotent_init(self):
        rs1 = app_module.init_radikal_projection(enabled=True)
        rs2 = app_module.init_radikal_projection(enabled=True)
        # Segunda llamada devuelve la MISMA instancia, no crea otra.
        self.assertIs(rs1, rs2)

    def test_etiqueta_default(self):
        rs = app_module.init_radikal_projection(enabled=True)
        self.assertEqual(rs.etiqueta, "global")

    def test_etiqueta_custom(self):
        rs = app_module.init_radikal_projection(enabled=True, etiqueta="test-runtime")
        self.assertEqual(rs.etiqueta, "test-runtime")

    def test_dispatch_grows_history_with_wiring_on(self):
        rs = app_module.init_radikal_projection(enabled=True)
        d = oc.get_triadic_dispatcher()
        for i in range(3):
            d.dispatch(_make_packet(polarity=(i - 1)))
        # Tres dispatches → tres entradas (state inicial NO es void).
        self.assertEqual(len(rs.historial_torsion), 3)

    def test_coherencia_in_unit_interval_after_dispatch(self):
        rs = app_module.init_radikal_projection(enabled=True)
        d = oc.get_triadic_dispatcher()
        for _ in range(5):
            d.dispatch(_make_packet(polarity=1))
        c = rs.coherencia()
        self.assertIsInstance(c, float)
        self.assertGreaterEqual(c, 0.0)
        self.assertLessEqual(c, 1.0)


class UmbralEnvParsingTests(unittest.TestCase):
    """El parsing del umbral desde env debe ser robusto (default 2.0 si invalido)."""

    def test_default_umbral_is_2(self):
        # En proceso normal sin override, RADIKAL_PROJECTION_UMBRAL = 2.0
        self.assertEqual(app_module.RADIKAL_PROJECTION_UMBRAL, 2.0)

    def test_invalid_umbral_falls_back_to_default(self):
        # Replicamos el bloque try/except de app.py con valores invalidos
        # para garantizar que el fallback es 2.0 (no crashea, no usa 0/-).
        import os as _os
        for bad in ("not-a-float", "", "0", "-1.5", "nan_str"):
            with self.subTest(bad=bad):
                _os.environ["__TMP_RADIKAL_UMBRAL"] = bad
                try:
                    val = float(_os.environ.get("__TMP_RADIKAL_UMBRAL", "2.0"))
                    if val <= 0:
                        raise ValueError("debe ser >0")
                    parsed = val
                except (ValueError, TypeError):
                    parsed = 2.0
                finally:
                    _os.environ.pop("__TMP_RADIKAL_UMBRAL", None)
                self.assertEqual(parsed, 2.0, f"input {bad!r} no cayó al default")

    def test_valid_umbral_is_used(self):
        import os as _os
        _os.environ["__TMP_RADIKAL_UMBRAL"] = "0.75"
        try:
            val = float(_os.environ.get("__TMP_RADIKAL_UMBRAL", "2.0"))
            if val <= 0:
                raise ValueError("debe ser >0")
            parsed = val
        except (ValueError, TypeError):
            parsed = 2.0
        finally:
            _os.environ.pop("__TMP_RADIKAL_UMBRAL", None)
        self.assertEqual(parsed, 0.75)


class EndpointStructureTests(unittest.TestCase):
    """Tests de la forma de los endpoints sin levantar Flask: invocan la
    funcion view directamente dentro del request_context para validar shape.
    """

    def setUp(self):
        _reset_singletons()

    def tearDown(self):
        try:
            oc.get_triadic_dispatcher().detach_radikal_state()
        except Exception:
            pass
        _reset_singletons()

    def _get_json(self, view_func, path):
        with app_module.app.test_request_context(path):
            resp = view_func()
            # Flask jsonify devuelve Response; extraer json
            if hasattr(resp, "get_json"):
                return resp.get_json()
            # Caso (resp, status) tuple
            if isinstance(resp, tuple):
                return resp[0].get_json()
            return resp

    def test_health_when_not_attached(self):
        body = self._get_json(app_module.radikal_health, "/api/radikal/health")
        self.assertTrue(body["success"])
        m = body["metrics"]
        self.assertIn("enabled", m)
        self.assertIn("attached", m)
        self.assertIn("umbral", m)
        self.assertFalse(m["attached"])
        self.assertNotIn("coherencia", m)  # solo aparece si attached

    def test_health_when_attached(self):
        app_module.init_radikal_projection(enabled=True, umbral=2.5, etiqueta="probe")
        body = self._get_json(app_module.radikal_health, "/api/radikal/health")
        m = body["metrics"]
        self.assertTrue(m["attached"])
        self.assertEqual(m["etiqueta"], "probe")
        for k in ("state", "hist_len", "max_history", "coherencia",
                  "last_torsion", "colapso_inminente"):
            self.assertIn(k, m)
        for k in ("a", "b", "c", "d"):
            self.assertIn(k, m["state"])

    def test_coherence_when_not_attached(self):
        body = self._get_json(app_module.radikal_coherence, "/api/radikal/coherence")
        m = body["metrics"]
        self.assertFalse(m["attached"])
        self.assertIsNone(m["coherencia"])
        self.assertEqual(m["hist_len"], 0)

    def test_coherence_after_dispatches(self):
        app_module.init_radikal_projection(enabled=True)
        d = oc.get_triadic_dispatcher()
        for _ in range(4):
            d.dispatch(_make_packet(polarity=1))
        body = self._get_json(app_module.radikal_coherence, "/api/radikal/coherence")
        m = body["metrics"]
        self.assertTrue(m["attached"])
        self.assertEqual(m["hist_len"], 4)
        self.assertIsNotNone(m["last_torsion"])
        self.assertIsInstance(m["coherencia"], float)


# ------------------------------------------------ Fase 3: cierre del anillo

class _FakeOkult:
    """Doble minimal de OkultSocket para tests del callback de colapso.
    Solo necesitamos: enabled, list_sids(), emit_vital(sid, event, data)."""
    def __init__(self, enabled=True, sids=None):
        self.enabled = enabled
        self._sids = list(sids or [])
        self.emitted = []  # lista de (sid, event, data)

    def list_sids(self, state=None):
        return list(self._sids)

    def emit_vital(self, sid, event, data):
        self.emitted.append((sid, event, data))


class _FakeOkultBroken(_FakeOkult):
    """Variante que rompe en emit_vital para verificar resiliencia del broadcast."""
    def __init__(self, enabled=True, sids=None, fail_on=None):
        super().__init__(enabled=enabled, sids=sids)
        self._fail_on = fail_on or set()

    def emit_vital(self, sid, event, data):
        if sid in self._fail_on:
            raise RuntimeError(f"boom on {sid}")
        super().emit_vital(sid, event, data)


class RingClosureTests(unittest.TestCase):
    """Camino C + OkultSocket: callback de colapso difunde por la red."""

    def setUp(self):
        _reset_singletons()

    def tearDown(self):
        _reset_singletons()

    def test_no_callback_when_okult_none(self):
        app_module.init_radikal_projection(enabled=True)
        d = oc.get_triadic_dispatcher()
        self.assertIsNone(d.colapso_callback)

    def test_no_callback_when_okult_disabled(self):
        fake = _FakeOkult(enabled=False, sids=["s1"])
        app_module.init_radikal_projection(enabled=True, okult=fake)
        d = oc.get_triadic_dispatcher()
        self.assertIsNone(d.colapso_callback)

    def test_callback_attached_when_okult_enabled(self):
        fake = _FakeOkult(enabled=True, sids=[])
        app_module.init_radikal_projection(enabled=True, okult=fake)
        d = oc.get_triadic_dispatcher()
        self.assertIsNotNone(d.colapso_callback)
        self.assertTrue(callable(d.colapso_callback))

    def test_callback_broadcasts_to_all_sids_on_colapso(self):
        """Umbral muy bajo + dispatches reales → callback emite a TODOS los sids."""
        fake = _FakeOkult(enabled=True, sids=["sid-A", "sid-B", "sid-C"])
        app_module.init_radikal_projection(enabled=True, umbral=0.0001, okult=fake)
        d = oc.get_triadic_dispatcher()
        for pol in (1, -1, 1, 0, 1):
            d.dispatch(_make_packet(polarity=pol))
        self.assertGreater(len(fake.emitted), 0,
                           "callback debería haber emitido al menos un colapso_inminente")
        events = {e for (_, e, _) in fake.emitted}
        self.assertEqual(events, {"colapso_inminente"})
        sids_hit = {sid for (sid, _, _) in fake.emitted}
        self.assertEqual(sids_hit, {"sid-A", "sid-B", "sid-C"})

    def test_callback_payload_shape(self):
        fake = _FakeOkult(enabled=True, sids=["sid-A"])
        app_module.init_radikal_projection(enabled=True, umbral=0.0001, okult=fake)
        d = oc.get_triadic_dispatcher()
        for pol in (1, -1, 1):
            d.dispatch(_make_packet(polarity=pol))
        self.assertGreater(len(fake.emitted), 0)
        _, _, payload = fake.emitted[0]
        for k in ("kind", "torsion", "umbral", "coherencia",
                  "packet_id", "phase", "polarity", "timestamp"):
            self.assertIn(k, payload)
        self.assertEqual(payload["kind"], "colapso_inminente")

    def test_broken_emit_does_not_abort_other_sids(self):
        """Si emit_vital falla en un sid, los demás siguen recibiendo."""
        fake = _FakeOkultBroken(enabled=True,
                                sids=["sid-A", "sid-B", "sid-C"],
                                fail_on={"sid-B"})
        app_module.init_radikal_projection(enabled=True, umbral=0.0001, okult=fake)
        d = oc.get_triadic_dispatcher()
        for pol in (1, -1, 1):
            d.dispatch(_make_packet(polarity=pol))
        sids_hit = {sid for (sid, _, _) in fake.emitted}
        self.assertIn("sid-A", sids_hit)
        self.assertIn("sid-C", sids_hit)
        self.assertNotIn("sid-B", sids_hit)

    def test_broken_callback_does_not_break_dispatch(self):
        """Blindaje del dispatcher: callback que rompe entero NO aborta dispatch."""
        class TotallyBroken:
            enabled = True
            def list_sids(self, state=None):
                raise RuntimeError("explota")
            def emit_vital(self, *a, **kw):
                pass
        bad = TotallyBroken()
        app_module.init_radikal_projection(enabled=True, umbral=0.0001, okult=bad)
        d = oc.get_triadic_dispatcher()
        result = None
        for pol in (1, -1, 1):
            result = d.dispatch(_make_packet(polarity=pol))
        self.assertIsNotNone(result, "dispatch debe sobrevivir a callback roto")

    def test_broken_callback_logs_observable_event(self):
        """Observabilidad: callback que rompe entero DEBE dejar evento estructurado."""
        class TotallyBroken:
            enabled = True
            def list_sids(self, state=None):
                raise RuntimeError("explota desde list_sids")
            def emit_vital(self, *a, **kw):
                pass
        bad = TotallyBroken()
        app_module.init_radikal_projection(enabled=True, umbral=0.0001, okult=bad)
        d = oc.get_triadic_dispatcher()
        for pol in (1, -1, 1, 0, 1):
            d.dispatch(_make_packet(polarity=pol))
        callback_errors = [e for e in d.event_log
                           if e.get("kind") == "colapso_callback_error"]
        self.assertGreater(len(callback_errors), 0,
                           "callback roto debe quedar registrado, no silenciado")
        e0 = callback_errors[0]
        self.assertEqual(e0["error_class"], "RuntimeError")
        self.assertIn("explota", e0["error_message"])

    def test_broken_per_sid_emit_logs_broadcast_error(self):
        """Observabilidad: emit_vital roto en un sid DEBE quedar en event_log."""
        fake = _FakeOkultBroken(enabled=True,
                                sids=["sid-A", "sid-B"],
                                fail_on={"sid-B"})
        app_module.init_radikal_projection(enabled=True, umbral=0.0001, okult=fake)
        d = oc.get_triadic_dispatcher()
        for pol in (1, -1, 1):
            d.dispatch(_make_packet(polarity=pol))
        broadcast_errors = [e for e in d.event_log
                            if e.get("kind") == "colapso_broadcast_error"]
        self.assertGreater(len(broadcast_errors), 0,
                           "emit_vital roto en un sid debe quedar registrado")
        sids_with_error = {e["sid"] for e in broadcast_errors}
        self.assertEqual(sids_with_error, {"sid-B"},
                         "solo el sid roto debe aparecer en el log de errores")
        self.assertEqual(broadcast_errors[0]["error_class"], "RuntimeError")

    def test_no_emissions_when_no_colapso(self):
        """Umbral alto: NO se dispara colapso, callback NO emite nada."""
        fake = _FakeOkult(enabled=True, sids=["sid-A"])
        app_module.init_radikal_projection(enabled=True, umbral=999.0, okult=fake)
        d = oc.get_triadic_dispatcher()
        for pol in (1, -1, 1, 0):
            d.dispatch(_make_packet(polarity=pol))
        self.assertEqual(fake.emitted, [])


if __name__ == "__main__":
    unittest.main()
